# Browser checklist for a manual check from a second network

The scripted probes of 5 to 9 November and 30 November 2026 (`probe_*.tsv`) were made from one university network. On
10 December 2026 the eleven addresses that had failed them (items 4 to 6, 8 to 12 and 20 to 22 below) were opened in an
ordinary browser, first from the university campus network (`browser_check_2026-12-10.tsv`) and then from mobile data, a
network outside the university (`browser_check_2026-12-10_mobile.tsv`). From both, only NutriGenomeDB loaded, over plain HTTP,
except that the FIDEO ontology file, which had timed out on 30 November, was shown from the mobile network, and a scripted pass
from the university network shortly after 17:00 KST the same day (`probe_2026-12-10.tsv`, targets in `targets_2026-12-10.tsv`) retrieved
it as well, so its outage had ended. The table below is the protocol of the manual check: open each address in a browser on
another network (home broadband or mobile data), record the date, the time and what is shown. The other twelve items, hosts
that answered the scripted probes, were not re-checked in a browser.

| # | Resource | Click | Look for |
|---|---|---|---|
| 1 | FooDB | https://foodb.ca/downloads | A Cloudflare interstitial that clears, then the table of downloads. Note the "FooDB CSV" entry's date (expected 2020-04-07) and size, and start the download to confirm it begins. |
| 2 | NIH DSLD | https://dsld.od.nih.gov/api-guide then https://api.ods.od.nih.gov/dsld/v9/label/82118 | The API guide page renders; the second address shows a JSON label record in the browser. Note the bulk-download instructions on the guide. |
| 3 | FoodAtlas | https://www.foodatlas.ai/ | Whether the Vercel checkpoint clears and the site shows "Get an API key" and the food-composition-downloads page (key-gated). |
| 4 | AODB | https://aodb.idruglab.cn/ | A certificate warning (certificate issued for www.idruglab.cn, expired 31 May 2025). If you proceed, note whether the AODB application loads and whether a download page exists. |
| 5 | DFBP | http://www.cqudfbp.net/ and http://cqudfbp.net/ | Whether the site loads at all from your network (archived live on 17 July 2026). If it loads, open the Download menu the paper describes. |
| 6 | MFPPDB | http://124.223.195.214:9188/mfppdb/index | Whether port 9188 answers from your network; port 80 shows only the nginx default page. |
| 7 | IRACEMA | https://iracema.fcf.usp.br/ | Scroll to the footer and click the two full-database CSV downloads (all molecules, all activities). Record file sizes. |
| 8 | NutriChem 2.0 | http://sbb.hku.hk/services/NutriChem-2.0/ | Whether anything answers from your network (timeouts on three dates here, nothing archived since 2017). |
| 9 | TBC2health | http://camellia.ahau.edu.cn/TBC2health | Whether the 503 "Server Unavailiable" page is what you see too. |
| 10 | InterPAD | https://bddg.hznu.edu.cn/interpad/ | Whether the 502 persists; the host root shows an nginx default page. |
| 11 | NutriGenomeDB | http://nutrigenomedb.org (http) and https://nutrigenomedb.org | The portal over http; over https a warning that the certificate expired on 11 January 2026. Also open https://github.com/rmartin84/NutriGenomeDB and confirm the MySQL dump is listed. |
| 12 | FIDEO | http://purl.obolibrary.org/obo/fideo.owl | Whether the redirect to gitub.u-bordeaux.fr completes. Also https://bioportal.bioontology.org/ontologies/FIDEO for the latest submission date. |
| 13 | ChemFOnt | https://www.chemfont.ca/ then the Downloads menu entry | The real address of the downloads page (both /downloads and /download answered 404 to us) and the formats listed. |
| 14 | AI4FoodDB | https://bidalab.eps.uam.es/static/AI4FoodDB/AI4FoodDB.zip | Possibly a certificate warning; whether the zip downloads and its size. |
| 15 | Probio-Ichnos | https://probio-ichnos.streamlit.app/ | The app loads (it may need to wake up) and the Help page offers the JSON download. |
| 16 | eBASIS | https://ebasis.eurofir.org/Default.asp | What an anonymous visitor gets (we received a search page `scr_res.asp`); whether any result is shown without login. |
| 17 | DiaNat-DB-v2 | https://pubs.acs.org/doi/suppl/10.1021/acsomega.5c09685/suppl_file/ao5c09685_si_001.pdf | The PDF opens after the Cloudflare check; confirm it holds Figures S1 to S5 and Tables S1 and S2 but no compound table. |
| 18 | PhytoFooD | https://doi.org/10.64898/2026.03.10.26348068 | The medRxiv data-availability wording ("available upon reasonable request"); this is a contact-the-authors case. |
| 19 | FoodIE data | https://cs.ijs.si/repository/ | Whether a FoodIE folder exists anywhere under the repository root (the stated zip is 404). |
| 20 | FoodNER (FoodViz) | http://foodviz.env4health.finki.ukim.mk/ | Whether the service answers from your network (no route from ours, last archived March 2024). |
| 21 | SciFoodNER models | https://portal.ijs.si/nextcloud/s/C3jCDq84TBoE8gY | Whether the Nextcloud share opens (connection refused here, archived September 2024). |
| 22 | PeptideRanker | http://bioware.ucd.ie/ | Whether the server answers from your network (archived live 18 October 2026, timeouts here on 8 and 30 November). |
| 23 | NutriBench | https://huggingface.co/datasets/dongx1997/NutriBench | That the dataset card cites Hua et al. 2024 (arXiv 2407.12843) and which version is published; record the address for Table 5. |

## Re-running a probe pass

`probe.py` makes one plain HTTP GET per address of a target list (client string `ffdb-review/1.0`, 30 s time-out, redirects
followed and recorded, at most 64 kB of the body read, connection failures and 5xx answers retried once after two seconds,
403, 404 and 429 never retried; nothing is spoofed, no cookies are kept, no login is attempted) and writes one row per
address, with the columns described in its docstring:

    python3 -I probe.py <targets.tsv> <out.tsv> <pass-label> [--ipv4]

`targets.tsv` is the target list of the first pass of 30 November 2026 (`targets_2026-11-30a.tsv` is the same file),
`targets_2026-11-30b.tsv` the addresses retried in the second pass and `targets_2026-11-30b-ipv4.tsv` the addresses tried
over IPv4 alone in the third pass; their logs are `probe_2026-11-30a.tsv`, `probe_2026-11-30b.tsv` and
`probe_2026-11-30b-ipv4.tsv`. The name-resolution, certificate, Internet Archive, GitHub repository and Europe PMC checks of
the same day are `dns_2026-11-30.tsv`, `tls_2026-11-30.tsv`, `wayback_2026-11-30.tsv` with `wayback_2026-11-30_extra.tsv`
(targets in `targets_wayback_extra_2026-11-30.tsv`), `github_repos_2026-11-30.tsv` and `epmc_urls_2026-11-30.tsv`.
