"""Read-only Athena standby. Run from a private deployment copy, never a developer checkout."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

import requests

MIRROR = 'https://acwiz.github.io/awesome-ocean-da/mirror.json'
ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT.parent


def sync():
    response = requests.get(MIRROR, timeout=(15, 90))
    response.raise_for_status()
    files = response.json()
    collected = datetime.fromisoformat(files['collection']['collected_at'])
    if collected < datetime.now(timezone.utc) - timedelta(hours=16):
        return False
    if not files['papers']['papers'] or not isinstance(files['radar'], list):
        raise ValueError('Incomplete snapshot')
    for name in ('papers', 'radar', 'collection', 'review_decisions'):
        dest = ROOT / '_data' / (name + '.json')
        dest.write_text(json.dumps(files[name], ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print('Synced collection from', collected)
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
