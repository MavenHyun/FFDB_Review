#!/usr/bin/env python3
"""probe.py -- one access-probe pass over a list of web addresses.

Usage:
    python3 -I probe.py <targets.tsv> <out.tsv> <pass-label> [--ipv4]

targets.tsv (tab-separated, header row) columns:
    resource   name of the resource (free text)
    role       landing | data | api | repo
    variant    primary | alt-http | alt-https | alt-www | alt-nowww | relocation | ... (free text)
    url        the address to request (empty = no public address; recorded as no_address)
    source     where the address comes from (card line, paper, README ...); copied to the log

For every target one HTTP GET is made with urllib (client string ffdb-review/1.0, 30 s timeout,
redirects followed and recorded, at most 64 kB of the body read).  Connection-level failures and
5xx answers are retried once (MAX_RETRIES, never more than twice), 2 s apart; 403, 404 and 429 are never retried.  For every
GitHub repository (role repo, host github.com/<owner>/<repo>) the public API record
https://api.github.com/repos/<owner>/<repo> is requested as well (unauthenticated, at most 50
calls per pass).  Nothing is spoofed, no cookies are kept, no login is attempted.

One output row per address tried (tab-separated):
    pass resource role variant url timestamp attempts elapsed_s outcome final_url redirects server
    content_type content_length bytes_read truncated title bot_markers note source

outcome is the HTTP status code (after redirects) or an error class: timeout, dns_failure,
connection_refused, connection_reset, empty_reply, tls_error, host_unreachable,
network_unreachable, bad_status_line, incomplete_read, no_address, unsupported_scheme, error:<Class>.
bot_markers lists bot-protection evidence found in headers, title or body (cloudflare challenge
page "Just a moment", "Access denied", "captcha", Cloudflare/Imperva/Akamai/DataDome markers).
"""
import csv
import datetime
import http.client
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = 'ffdb-review/1.0'
TIMEOUT = 30
MAX_BYTES = 65536
MAX_RETRIES = 1            # one retry (the rule allows at most two); keeps a pass under an hour
RETRY_WAIT = 2.0           # seconds between attempts
GITHUB_API_CAP = 50        # unauthenticated api.github.com calls per pass
PER_HOST_PAUSE = 1.5       # seconds between two requests to the same host

OUT_FIELDS = ['pass', 'resource', 'role', 'variant', 'url', 'timestamp', 'attempts', 'elapsed_s',
              'outcome', 'final_url', 'redirects', 'server', 'content_type', 'content_length',
              'bytes_read', 'truncated', 'title', 'bot_markers', 'note', 'source']

RETRY_OUTCOMES = {'timeout', 'dns_failure', 'connection_refused', 'connection_reset', 'empty_reply',
                  'bad_status_line', 'incomplete_read', 'host_unreachable', 'network_unreachable',
                  '500', '502', '503', '504'}

# (where, needle (lower case), label)
BOT_MARKERS = [
    ('title', 'just a moment', 'title:Just a moment (Cloudflare challenge)'),
    ('title', 'attention required', 'title:Attention Required (Cloudflare block)'),
    ('title', 'access denied', 'title:Access denied'),
    ('title', 'captcha', 'title:captcha'),
    ('title', 'verify you are human', 'title:verify you are human'),
    ('title', 'pardon our interruption', 'title:Pardon Our Interruption (Distil)'),
    ('title', 'request unsuccessful', 'title:Request unsuccessful (Incapsula)'),
    ('title', 'security checkpoint', 'title:Security Checkpoint (Vercel challenge)'),
    ('title', 'checking your browser', 'title:checking your browser'),
    ('body', 'cf-browser-verification', 'body:cf-browser-verification'),
    ('body', '__cf_chl', 'body:__cf_chl (Cloudflare challenge)'),
    ('body', 'challenge-platform', 'body:challenge-platform (Cloudflare)'),
    ('body', 'checking your browser', 'body:checking your browser'),
    ('body', 'enable javascript and cookies to continue', 'body:enable JavaScript and cookies (Cloudflare)'),
    ('body', '_incapsula_resource', 'body:_Incapsula_Resource (Imperva)'),
    ('body', 'datadome', 'body:DataDome'),
    ('body', 'px-captcha', 'body:px-captcha (PerimeterX)'),
    ('body', 'awswaf', 'body:awswaf (AWS WAF)'),
    ('body', 'captcha', 'body:captcha'),
    ('body', 'access denied', 'body:access denied'),
    ('body', 'unusual traffic', 'body:unusual traffic'),
    ('body', 'bot detection', 'body:bot detection'),
    ('header:server', 'cloudflare', 'server:cloudflare'),
    ('header:cf-ray', '', 'header:cf-ray (Cloudflare)'),
    ('header:cf-mitigated', '', 'header:cf-mitigated (Cloudflare challenge)'),
    ('header:x-iinfo', '', 'header:x-iinfo (Imperva/Incapsula)'),
    ('header:x-cdn', 'imperva', 'header:x-cdn Imperva'),
    ('header:x-datadome', '', 'header:x-datadome'),
    ('header:x-sucuri-id', '', 'header:x-sucuri-id (Sucuri)'),
    ('header:server', 'akamaighost', 'server:AkamaiGHost'),
    ('header:server', 'awselb', 'server:awselb (AWS)'),
    ('header:x-amzn-waf-action', '', 'header:x-amzn-waf-action (AWS WAF)'),
]

DATA_EXT = re.compile(r'\.(zip|tar\.gz|tgz|gz|csv|tsv|txt|sql|json|jsonl|xlsx|xls|owl|obo|sdf|rds|parquet|7z|rar)(\?|$)', re.I)
HREF_RE = re.compile(r'href\s*=\s*["\']([^"\'#>]+)["\']', re.I)
TITLE_RE = re.compile(r'<title[^>]*>(.*?)</title>', re.I | re.S)


class RecordingRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        super().__init__()
        self.hops = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.hops.append('%s->%s' % (code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def clean(s):
    if s is None:
        return ''
    return re.sub(r'[\t\r\n]+', ' ', str(s)).strip()


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


def classify_error(e):
    reason = getattr(e, 'reason', None)
    cands = [e] + ([reason] if reason is not None else [])
    for c in cands:
        if isinstance(c, (socket.timeout, TimeoutError)):
            return 'timeout'
    for c in cands:
        if isinstance(c, socket.gaierror):
            return 'dns_failure'
        if isinstance(c, ssl.SSLError):
            return 'tls_error'
        if isinstance(c, ConnectionRefusedError):
            return 'connection_refused'
        if isinstance(c, ConnectionResetError):
            return 'connection_reset'
        if isinstance(c, http.client.RemoteDisconnected):
            return 'empty_reply'
        if isinstance(c, http.client.BadStatusLine):
            return 'bad_status_line'
        if isinstance(c, http.client.IncompleteRead):
            return 'incomplete_read'
        if isinstance(c, OSError):
            if getattr(c, 'errno', None) == 113:
                return 'host_unreachable'
            if getattr(c, 'errno', None) == 101:
                return 'network_unreachable'
            if getattr(c, 'errno', None) == 111:
                return 'connection_refused'
            if getattr(c, 'errno', None) == 104:
                return 'connection_reset'
    text = str(e).lower()
    if 'timed out' in text:
        return 'timeout'
    if 'certificate' in text or 'ssl' in text or 'tls' in text:
        return 'tls_error'
    if 'name or service not known' in text or 'nodename nor servname' in text or 'getaddrinfo' in text:
        return 'dns_failure'
    if 'remote end closed' in text or 'empty reply' in text:
        return 'empty_reply'
    return 'error:' + type(e).__name__


GENERIC_BODY_NEEDLES = {'captcha', 'access denied', 'unusual traffic', 'bot detection', 'checking your browser', 'awswaf', 'datadome'}


def find_markers(headers, title, body_text, status=''):
    """Header and title markers count for every status. Generic body words ("captcha", "access
    denied") appear in the scripts of ordinary pages (GitHub, for one), so they count only when the
    status is 4xx or 5xx, where they describe the block itself."""
    found = []
    lt = (title or '').lower()
    lb = (body_text or '').lower()
    blocked = str(status)[:1] in ('4', '5')
    for where, needle, label in BOT_MARKERS:
        if where == 'title':
            if needle in lt:
                found.append(label)
        elif where == 'body':
            if needle in GENERIC_BODY_NEEDLES and not blocked:
                continue
            if needle in lb:
                found.append(label)
        elif where.startswith('header:'):
            hv = headers.get(where[7:])
            if hv is not None and (needle == '' or needle in hv.lower()):
                found.append(label)
    # a 'body:captcha' hit only on a generic page is weak evidence; keep it but never duplicate
    seen, out = set(), []
    for f in found:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def data_links(base_url, body_text, limit=8):
    out = []
    for href in HREF_RE.findall(body_text or ''):
        if DATA_EXT.search(href):
            full = urllib.parse.urljoin(base_url, href.strip())
            if full not in out:
                out.append(full)
            if len(out) >= limit:
                break
    return out


def one_request(url):
    """Make one GET. Returns a dict with outcome and details."""
    handler = RecordingRedirectHandler()
    opener = urllib.request.build_opener(handler)
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'}, method='GET')
    res = {'outcome': '', 'final_url': '', 'redirects': '', 'server': '', 'content_type': '',
           'content_length': '', 'bytes_read': '', 'truncated': '', 'title': '', 'bot_markers': '',
           'note': '', 'headers': {}, 'body': b''}
    t0 = time.monotonic()
    resp = None
    try:
        try:
            resp = opener.open(req, timeout=TIMEOUT)
            status = resp.status
            headers = resp.headers
            final_url = resp.geturl()
        except urllib.error.HTTPError as he:
            resp = he
            status = he.code
            headers = he.headers
            final_url = he.geturl() if hasattr(he, 'geturl') else url
        try:
            body = resp.read(MAX_BYTES)
            more = resp.read(1) if len(body) >= MAX_BYTES else b''
        except Exception as re_:  # read errors after a status line
            body = b''
            more = b''
            res['note'] = 'read error: ' + classify_error(re_)
        res['outcome'] = str(status)
        res['final_url'] = final_url
        res['redirects'] = '%d %s' % (len(handler.hops), ' | '.join(handler.hops)) if handler.hops else '0'
        res['server'] = clean(headers.get('Server', ''))
        res['content_type'] = clean(headers.get('Content-Type', ''))
        res['content_length'] = clean(headers.get('Content-Length', ''))
        res['bytes_read'] = str(len(body))
        res['truncated'] = 'yes' if more else 'no'
        res['headers'] = {k.lower(): v for k, v in headers.items()}
        res['body'] = body
    except Exception as e:
        res['outcome'] = classify_error(e)
        res['note'] = clean(str(e))[:200]
        res['redirects'] = '%d %s' % (len(handler.hops), ' | '.join(handler.hops)) if handler.hops else '0'
    finally:
        try:
            if resp is not None:
                resp.close()
        except Exception:
            pass
    res['elapsed'] = round(time.monotonic() - t0, 2)
    return res


def describe_body(url, role, res):
    """Fill title, bot_markers and note from headers and body."""
    ctype = res.get('content_type', '').lower()
    body = res.get('body', b'')
    headers = res.get('headers', {})
    text = ''
    if body:
        try:
            text = body.decode('utf-8', errors='replace')
        except Exception:
            text = ''
    title = ''
    if 'html' in ctype or (body[:512].lstrip().lower().startswith(b'<!doctype html') or b'<html' in body[:2048].lower()):
        m = TITLE_RE.search(text)
        if m:
            title = clean(re.sub(r'\s+', ' ', m.group(1)))[:120]
    res['title'] = title
    markers = find_markers(headers, title, text if ('html' in ctype or title) else '', res.get('outcome', ''))
    res['bot_markers'] = '; '.join(markers)
    notes = [res.get('note', '')] if res.get('note') else []
    if role in ('data', 'api') and text and ('html' in ctype or title):
        links = data_links(res.get('final_url') or url, text)
        if links:
            notes.append('data links on page: ' + ' ; '.join(links))
    if 'json' in ctype and text:
        try:
            j = json.loads(text) if res.get('truncated') != 'yes' else None
        except Exception:
            j = None
        if isinstance(j, dict):
            keys = list(j.keys())[:12]
            notes.append('json keys: ' + ', '.join(str(k) for k in keys))
        elif isinstance(j, list):
            notes.append('json array of %d' % len(j))
    try:
        final_host = urllib.parse.urlsplit(res.get('final_url') or url).netloc.lower()
    except Exception:
        final_host = ''
    if final_host == 'api.github.com':
        gh = github_api_note(res)
        if gh:
            notes.append(gh)
    if headers.get('x-ratelimit-remaining') is not None:
        notes.append('x-ratelimit-remaining=' + clean(headers.get('x-ratelimit-remaining')))
    if headers.get('retry-after') is not None:
        notes.append('retry-after=' + clean(headers.get('retry-after')))
    if headers.get('location') is not None and res.get('outcome', '').startswith('3'):
        notes.append('location=' + clean(headers.get('location')))
    res['note'] = ' | '.join(n for n in notes if n)


def github_api_url(url):
    try:
        p = urllib.parse.urlsplit(url)
    except Exception:
        return None
    if p.netloc.lower() not in ('github.com', 'www.github.com'):
        return None
    parts = [x for x in p.path.split('/') if x]
    if len(parts) < 2:
        return None
    owner, repo = parts[0], parts[1]
    if repo.endswith('.git'):
        repo = repo[:-4]
    return 'https://api.github.com/repos/%s/%s' % (owner, repo)


def github_api_note(res):
    body = res.get('body', b'')
    try:
        j = json.loads(body.decode('utf-8', errors='replace'))
    except Exception:
        return ''
    if not isinstance(j, dict):
        return ''
    if 'full_name' in j:
        return ('github api: full_name=%s pushed_at=%s updated_at=%s size_kb=%s archived=%s disabled=%s '
                'default_branch=%s stargazers=%s' % (
                    j.get('full_name'), j.get('pushed_at'), j.get('updated_at'), j.get('size'),
                    j.get('archived'), j.get('disabled'), j.get('default_branch'), j.get('stargazers_count')))
    if 'message' in j:
        return 'github api message: ' + clean(j.get('message'))[:160]
    return ''


class Prober:
    def __init__(self, pass_label, writer, fh):
        self.pass_label = pass_label
        self.writer = writer
        self.fh = fh
        self.last_hit = {}
        self.github_calls = 0

    def pause_for_host(self, url):
        try:
            host = urllib.parse.urlsplit(url).netloc.lower()
        except Exception:
            host = ''
        last = self.last_hit.get(host)
        if last is not None:
            wait = PER_HOST_PAUSE - (time.monotonic() - last)
            if wait > 0:
                time.sleep(wait)
        self.last_hit[host] = time.monotonic()

    def probe(self, resource, role, variant, url, source):
        row = {k: '' for k in OUT_FIELDS}
        row.update({'pass': self.pass_label, 'resource': resource, 'role': role, 'variant': variant,
                    'url': url, 'source': source, 'timestamp': now_iso()})
        if not url:
            row['outcome'] = 'no_address'
            row['attempts'] = '0'
            row['elapsed_s'] = '0'
            self.emit(row)
            return None
        scheme = urllib.parse.urlsplit(url).scheme.lower()
        if scheme not in ('http', 'https'):
            row['outcome'] = 'unsupported_scheme'
            row['attempts'] = '0'
            row['elapsed_s'] = '0'
            self.emit(row)
            return None
        outcomes = []
        res = None
        total = 0.0
        for attempt in range(1 + MAX_RETRIES):
            if attempt > 0:
                time.sleep(RETRY_WAIT)
            self.pause_for_host(url)
            res = one_request(url)
            total += res['elapsed']
            outcomes.append(res['outcome'])
            if res['outcome'] not in RETRY_OUTCOMES:
                break
        describe_body(url, role, res)
        row['attempts'] = '%d: %s' % (len(outcomes), '|'.join(outcomes))
        row['elapsed_s'] = str(round(total, 2))
        for k in ('outcome', 'final_url', 'redirects', 'server', 'content_type', 'content_length',
                  'bytes_read', 'truncated', 'title', 'bot_markers', 'note'):
            row[k] = clean(res.get(k, ''))
        self.emit(row)
        return res

    def probe_github_api(self, resource, variant, repo_url, source):
        api = github_api_url(repo_url)
        if api is None:
            return
        row_src = 'derived from ' + repo_url + ' (' + source + ')' if source else 'derived from ' + repo_url
        if self.github_calls >= GITHUB_API_CAP:
            row = {k: '' for k in OUT_FIELDS}
            row.update({'pass': self.pass_label, 'resource': resource, 'role': 'api', 'variant': 'github-api',
                        'url': api, 'source': row_src, 'timestamp': now_iso(), 'attempts': '0',
                        'elapsed_s': '0', 'outcome': 'not_tried',
                        'note': 'github api cap of %d calls reached' % GITHUB_API_CAP})
            self.emit(row)
            return
        self.github_calls += 1
        res = self.probe(resource, 'api', 'github-api', api, row_src)
        return res

    def emit(self, row):
        self.writer.writerow([clean(row.get(k, '')) for k in OUT_FIELDS])
        self.fh.flush()
        sys.stderr.write('%-28s %-8s %-14s %-22s %s\n' % (
            row.get('resource', '')[:28], row.get('role', ''), row.get('variant', '')[:14],
            row.get('outcome', '')[:22], row.get('url', '')))


def force_ipv4():
    """--ipv4: resolve names to IPv4 addresses only (this machine has no IPv6 route, so an AAAA
    record otherwise produces 'Network is unreachable' and hides the IPv4 outcome)."""
    orig = socket.getaddrinfo

    def v4only(host, port, family=0, type=0, proto=0, flags=0):
        res = orig(host, port, family, type, proto, flags)
        v4 = [r for r in res if r[0] == socket.AF_INET]
        return v4 or res
    socket.getaddrinfo = v4only


def main(argv):
    if '--ipv4' in argv:
        argv = [a for a in argv if a != '--ipv4']
        force_ipv4()
    if len(argv) != 4:
        sys.stderr.write(__doc__)
        return 2
    targets_path, out_path, pass_label = argv[1], argv[2], argv[3]
    with open(targets_path, encoding='utf-8', newline='') as fh:
        rd = csv.DictReader(fh, delimiter='\t')
        targets = [r for r in rd]
    for r in targets:
        for k in ('resource', 'role', 'variant', 'url', 'source'):
            r[k] = (r.get(k) or '').strip()
    explicit_api = {t['url'] for t in targets if t['role'] == 'api'}
    with open(out_path, 'w', encoding='utf-8', newline='') as fh:
        wr = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        wr.writerow(OUT_FIELDS)
        fh.flush()
        prober = Prober(pass_label, wr, fh)
        sys.stderr.write('pass %s: %d targets, started %s\n' % (pass_label, len(targets), now_iso()))
        for t in targets:
            if t['role'] == 'api' and 'api.github.com' in t['url']:
                if prober.github_calls >= GITHUB_API_CAP:
                    prober.probe(t['resource'], t['role'], t['variant'], '', t['source'] + ' (github api cap reached, not tried)')
                    continue
                prober.github_calls += 1
            res = prober.probe(t['resource'], t['role'], t['variant'], t['url'], t['source'])
            if t['role'] == 'repo':
                api = github_api_url(t['url'])
                if api and api not in explicit_api:
                    prober.probe_github_api(t['resource'], t['variant'], t['url'], t['source'])
        sys.stderr.write('pass %s: finished %s, %d github api calls\n' % (pass_label, now_iso(), prober.github_calls))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
