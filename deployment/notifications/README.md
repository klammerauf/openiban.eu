# OpenIBAN SMTP monitoring

Install with `sudo bash install.sh`. Enter the recipient address and SMTP password at the hidden password prompt.
The installer sends a test message to the configured recipient, then enables
checks every 30 minutes. SMTP: mail.lima-city.de:587, required STARTTLS with verified TLS, info@openiban.eu.
No extra Python dependencies. Configuration: /etc/openiban/notifications.json (0600).

Checks updater warnings (including data expiry and download freshness), failed jobs,
running API and timers, and a local backup less than 36 hours old.
For NL, PL, CH and AT, the monitor also checks the update service and timer,
active dataset, validity period and last successful check (48-hour warning).
AT also warns when the source snapshot date is more than seven days old.
The SQLite directory tables are queried read-only. This configuration expects
all five countries to be deployed; installations with fewer countries should
adjust DIRECTORIES to their enabled non-DE countries. Changed warnings
are sent immediately at the next check, unchanged warnings at most daily. A recovery
message follows a previously notified problem. No IBAN queries or logs are mailed.
Failed mail delivery does not mark the warning delivered, so the next check retries.

This runs on the same server: a server/network outage or SMTP outage cannot reliably
be notified this way. External uptime monitoring is a separate future step. SMTP
acceptance does not prove inbox delivery; check the test message and spam folder.

Status: `sudo journalctl -u openiban-notify.service -n 30 --no-pager`
Test: `sudo python3 /usr/local/sbin/openiban-notify.py test`
Change password: `sudo python3 /usr/local/sbin/openiban-notify.py setup`
Disable: `sudo systemctl disable --now openiban-notify.timer`

To update an existing installation without rerunning SMTP setup, back up the
installed script and preserve the local recipient configuration before replacing
it with the reviewed script. The production monitor may have local translations
or recipient customization; the repository uses the configurable recipient.
No SMTP credentials are stored in Git.
