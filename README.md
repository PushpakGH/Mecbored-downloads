# Mecbored for Windows

[**Download the latest Windows preview**](https://github.com/PushpakGH/Mecbored-downloads/releases)

[![Archived package downloads](metrics/downloads.svg)](metrics/README.md)

Extract the ZIP and open **Mecbored.exe**. Choose a keyboard sound and output, then turn sound on. Closing the window keeps it in the tray; use **Quit Mecbored** to exit. Enable **Start with Windows** to launch at sign-in and restore the last sound setting. Requires Windows with .NET Framework 4.x and an unmuted audio output. This is an unsigned preview, not a Store-certified app.

## Long-term download history

The badge displays stored aggregate counts; it is not a tracking pixel. A scheduled GitHub Action archives package download counts daily, on new releases, and when manually run. History is committed to this repository instead of depending on expiring workflow artifacts.

- [Download history and visitor status](metrics/README.md)
- [CSV for charts and presentations](metrics/downloads.csv)
- [Raw asset counts and daily snapshots](metrics/downloads.json)
- [Archived daily repository visits](metrics/traffic-daily.json)
- [Monitor scheduled runs](https://github.com/PushpakGH/Mecbored-downloads/actions/workflows/archive-metrics.yml)

Counts include repeat downloads, bots, and validation downloads. They are not unique installs or active users. The app does not send usage data, so its number of users is unknown. The first snapshot includes downloads that happened before archival began; their earlier dates cannot be reconstructed. Do not delete release assets if you want a reliable record; the archive retains the last observed count of removed assets.

## Enable automatic visitor archival

Download archival works without an extra secret. GitHub's visitor API needs additional permission that the workflow's ordinary token does not provide. Until configured, visitor automation is explicitly marked unavailable and previously collected visitor history is preserved.

1. Create a fine-grained GitHub token scoped **only to this repository**, with **Administration: read-only**, an appropriate expiry, and no write permissions.
2. Under this repository's **Settings → Secrets and variables → Actions**, create a secret named `TRAFFIC_TOKEN` containing that token. Never put it in an issue, README, or chat.
3. Open **Actions → Archive download history → Run workflow**, then check the visitor status above. Renew the token before expiry.

GitHub supplies the most recent 14 days of daily repository page views and daily unique visitors. The archive replaces overlapping dates instead of double-counting them. Daily unique visitors cannot be summed into all-time unique people. These are repository visitors, not app users or necessarily README readers.

Check Actions periodically for failed or disabled schedules. A long interruption can lose visitor data older than GitHub's window. Historical files remain in Git as long as this repository and its history are retained. Source development is maintained separately; this repository distributes downloads and stores aggregate statistics only.
