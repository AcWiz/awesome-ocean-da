"""Read-only Athena standby. Run from a private deployment copy, never a developer checkout."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

import requests

REPO = 'AcWiz/awesome-ocean-da'
API = 'https://api.github.com/repos/' + REPO
ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT.parent


def fetch(url):
    response = requests.get(url, timeout=(8, 35))
    response.raise_for_status()
    return response.json()


def sync():
    runs = fetch(API + '/actions/workflows/collect.yml/runs?branch=master&per_page=12')['workflow_runs']
    cutoff = datetime.now(timezone.utc) - timedelta(hours=16)
    healthy = any(r['event'] in ('schedule', 'workflow_dispatch') and r['conclusion'] == 'success'
                  and datetime.fromisoformat(r['updated_at'].replace('Z', '+00:00')) > cutoff for r in runs)
    if not healthy:
        return False
    sha = fetch(API + '/commits/master')['sha']
    files = {name: fetch(f'https://raw.githubusercontent.com/{REPO}/{sha}/_data/{name}.json')
             for name in ('papers', 'review_decisions', 'radar')}
    if not files['papers']['papers'] or not isinstance(files['radar'], list):
        raise ValueError('Incomplete snapshot')
    for name, data in files.items():
        dest = ROOT / '_data' / (name + '.json')
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('Synced', sha)
    return True


def main():
    os.umask(0o077)
    if (ROOT / '.git').exists() or not (HOME / 'minimax.key').is_file():
        raise RuntimeError('Use a private exported copy with a separate secret file')
    try:
        healthy = sync()
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        print('Sync unavailable:', type(exc).__name__)
        healthy = False
    if not healthy:
        print('No recent successful collection; running the local backup')
        env = dict(os.environ, MINIMAX_API_KEY=(HOME / 'minimax.key').read_text().strip())
        subprocess.run([sys.executable, '-m', 'scripts.collection.radar', '--limit', '8', '--backfill'],
                       cwd=ROOT, env=env, check=True, timeout=2100)
        target = HOME / ('fallback-' + datetime.now(timezone.utc).strftime('%Y%m%d') + '.json')
        target.write_bytes((ROOT / '_data/radar.json').read_bytes())
    subprocess.run([sys.executable, 'scripts/site_generation/build_web.py'], cwd=ROOT, check=True)
    temp = HOME / 'index.tmp'
    temp.write_bytes((ROOT / '_site/index.html').read_bytes())
    temp.replace(HOME / 'index.html')
    (HOME / 'last-success.json').write_text(json.dumps({'time': datetime.now(timezone.utc).isoformat(),
                                                       'mode': 'mirror' if healthy else 'fallback'}))


if __name__ == '__main__':
    main()
