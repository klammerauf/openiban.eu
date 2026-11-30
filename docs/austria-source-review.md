# Austria: OeNB SEPA directory

Source: https://www.oenb.at/daten-und-forschung/verzeichnisse/zahlungsverkehrsverzeichnis.html
CSV: https://www.oenb.at/docroot/downloads_observ/sepa-zv-vz_gesamt.csv

Live download on 30 November 2026: 207431 bytes, Windows-1252, semicolon,
three notice lines, blank line, dated snapshot heading, 22-column header and
875 distinct bank codes, 869 with a BIC. Two source codes (100 and 1000)
require left-padding to five digits (00100, 01000). No ETag or Last-Modified.
Include all unique bank codes, including additional codes without an institution
type; do not deduplicate by institution ID or BIC. Missing BICs remain null.
IBAN length 20; positions 5–9 identify the bank.

The source explicitly refers to OeNB copyright and terms. OeNB-owned data is
reusable under CC BY 4.0; third-party rights are excluded. See
https://www.oenb.at/serviceportal/impressum-und-haftung.html and
https://creativecommons.org/licenses/by/4.0/. API attributes OeNB and identifies
the field selection/normalization. Do not redistribute original CSV in Git.
No accuracy guarantee. Missing codes are inconclusive.

Daily complete download, SHA-256 deduplication, separate snapshot date and
successful check timestamp. The source date changes even when mappings do not;
byte-different snapshots can create new versions. Reject future dates, dates
older than seven days, backwards dates, counts outside 500–1500 and mapping
changes exceeding 10%. Prior active version remains unchanged on failure.
Freshness expires seven days after the source date or last successful check.

## Deployment

Back up production database, install reviewed release, run `openiban init-db`
as service user with production database URL, then `openiban update-at`.
Inspect output, restart API, test an AT IBAN and existing countries.
Install deployment/austria/openiban-at-update.{service,timer} in
/etc/systemd/system, daemon-reload, enable --now openiban-at-update.timer.
Check journalctl -u openiban-at-update.service. Configure existing monitoring
for failed units. Stop timer before rollback. No production changes made.
