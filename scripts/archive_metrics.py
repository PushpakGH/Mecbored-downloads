"""Archive aggregate GitHub download/traffic counts; never collect app telemetry."""
import csv
import datetime as dt
import io
import json
import os
from pathlib import Path
import urllib.error
import urllib.request


def merge_downloads(history, releases, now):
    assets = history.setdefault('assets', {})
    for release in releases:
        if release.get('draft'):
            continue
        for asset in release.get('assets', []):
            name = asset['name']
            if not name.startswith('Mecbored-Windows') or not name.endswith('.zip'):
                continue
            key = str(asset['id'])
            row = assets.setdefault(key, {'first_observed': now, 'highest_download_count': 0})
            row.update(name=name, release=release['tag_name'], last_observed=now,
                       highest_download_count=max(row['highest_download_count'], asset['download_count']))
    total = sum(row['highest_download_count'] for row in assets.values())
    history.setdefault('snapshots', {})[now[:10]] = {'observed_at': now, 'cumulative_downloads': total}
    return total


def merge_views(history, payload):
    for row in payload['views']:
        # Overwrite overlapping dates; adding the rolling 14-day totals would double-count.
        history[row['timestamp'][:10]] = {'views': row['count'], 'daily_unique_visitors': row['uniques']}


def get_json(path, token):
    headers = {'User-Agent': 'Mecbored-metrics', 'Accept': 'application/vnd.github+json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    request = urllib.request.Request('https://api.github.com' + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def load(path, default):
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def main():
    repo = os.environ.get('METRICS_REPOSITORY', 'PushpakGH/Mecbored-downloads')
    token = os.environ.get('GITHUB_TOKEN', '')
    traffic_token = os.environ.get('TRAFFIC_TOKEN', '')
    target = Path('metrics')
    target.mkdir(exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    releases, page = [], 1
    while True:
        batch = get_json(f'/repos/{repo}/releases?per_page=100&page={page}', token)
        releases.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    downloads = load(target / 'downloads.json', {'schema_version': 1, 'assets': {}, 'snapshots': {}})
    total = merge_downloads(downloads, releases, now)
    save(target / 'downloads.json', downloads)
    traffic = load(target / 'traffic-daily.json', {})
    status = 'Not enabled: configure TRAFFIC_TOKEN with repository Administration: read.'
    if traffic_token:
        try:
            merge_views(traffic, get_json(f'/repos/{repo}/traffic/views?per=day', traffic_token))
            status = 'Collected at ' + now
        except urllib.error.HTTPError as error:
            if error.code not in (401, 403, 404):
                raise
            status = f'Unavailable (HTTP {error.code}); previous visitor history preserved.'
    save(target / 'traffic-daily.json', traffic)
    save(target / 'status.json', {'updated_at': now, 'traffic_status': status, 'download_total': total,
                                 'active_users': None, 'unique_installs': None})
    buf = io.StringIO(newline='')
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(['snapshot_date_utc', 'observed_at_utc', 'cumulative_downloads'])
    for day, row in sorted(downloads['snapshots'].items()):
        writer.writerow([day, row['observed_at'], row['cumulative_downloads']])
    (target / 'downloads.csv').write_text(buf.getvalue(), encoding='utf-8')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="230" height="24" role="img" aria-label="Archived downloads: %s">'
           '<rect width="230" height="24" rx="4" fill="#25232c"/><text x="10" y="17" fill="#eeeaf5" font-family="Verdana,sans-serif" font-size="12">Archived downloads: %s</text></svg>') % (total, total)
    (target / 'downloads.svg').write_text(svg, encoding='utf-8')
    report = ['# Archived download and visitor history', '', f'Last snapshot: {now}', '',
              f'**Recorded package downloads: {total}**', '',
              'Downloads are cumulative counts per ZIP asset, including earlier releases. They include repeat downloads and automated checks. They are not installs or active users.', '',
              'The first snapshot includes existing cumulative downloads. It cannot reconstruct when earlier downloads happened. Snapshots are upserted by UTC day; Git commits retain earlier revisions.', '',
              '## Repository visitors', '', status, '',
              'These are visits to this public repository, not app users. GitHub only supplies a rolling 14-day window; daily archival preserves dates already observed. Daily unique visitors must not be summed as all-time unique people.', '',
              '| UTC date | Page views | Daily unique visitors |', '| --- | ---: | ---: |']
    for day, row in sorted(traffic.items(), reverse=True):
        report.append(f"| {day} | {row['views']} | {row['daily_unique_visitors']} |")
    (target / 'README.md').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print('Archived package downloads:', total)
    print('Visitor collection:', status)


if __name__ == '__main__':
    main()
