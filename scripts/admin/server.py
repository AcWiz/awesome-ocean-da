"""Single-user local bridge. Git Credential Manager and SSH stay outside the browser."""
from concurrent.futures import ThreadPoolExecutor
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import webbrowser

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.admin.protocol import OWNER, OWNER_ID, REPO, select, version
from scripts.site_generation.taxonomy import TASK_CATEGORIES, METHOD_CATEGORIES, APPLICATION_CATEGORIES

ADDR = ('127.0.0.1', 8765)
HOST = '%s:%d' % ADDR
ORIGIN = 'http://' + HOST
WEB = Path(__file__).parent / 'web'
API = '/repos/' + REPO
WORKFLOW = API + '/actions/workflows/collect.yml'
F = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
LABELS = [{c.key: c.label for c in group} for group in (TASK_CATEGORIES, METHOD_CATEGORIES, APPLICATION_CATEGORIES)]
SUBJECT = {'approve':'收录', 'reject':'拒绝', 'edit':'编辑', 'restore':'恢复', 'feature':'关注',
           'unfeature':'取消关注', 'analyze':'重新分析', 'collect':'手动采集'}
DISPATCH_LOCK = threading.Lock()
LAST_DISPATCH = 0


def github(token, path, data=None, raw=False):
    req = Request('https://api.github.com' + path, headers={
        'Authorization': 'Bearer ' + token, 'User-Agent': 'Ocean-DA-Review',
        'Accept': 'application/vnd.github.raw+json' if raw else 'application/vnd.github+json',
        'Content-Type': 'application/json'}, data=None if data is None else json.dumps(data, ensure_ascii=False).encode())
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read() or b'{}')


def authorize(interactive=False):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='auto' if interactive else 'never')
    # Read the OS credential in memory. Do not pass it through command arguments or the console.
    proc = subprocess.run([shutil.which('git') or 'git', 'credential', 'fill'],
              input=f'protocol=https\nhost=github.com\nusername={OWNER}\n\n'.encode(), cwd=ROOT.parent,
              env=env, capture_output=True, timeout=160, creationflags=F)
    cred = next((ln[9:] for ln in proc.stdout.decode().splitlines() if ln.startswith('password=')), '')
    if proc.returncode or not cred:
        raise PermissionError('请使用 Git Credential Manager 登录 AcWiz，再重试。')
    with ThreadPoolExecutor(2) as pool:
        user, repo = pool.map(lambda path: github(cred, path), ['/user', API])
    if user.get('id') != OWNER_ID or user.get('login') != OWNER or not repo.get('permissions', {}).get('admin'):
        raise PermissionError('仅 AcWiz 仓库管理员可使用此工作台。')
    return cred


def load(token):
    ref = github(token, API + '/git/ref/heads/master')['object']['sha']
    def read(name):
        return github(token, API + '/contents/_data/' + name + '.json?ref=' + ref, raw=True)
    with ThreadPoolExecutor(3) as pool:
        rows, decisions, status = pool.map(read, ['radar','review_decisions','collection'])
    return rows, decisions['rejected'], status


def jobs(token):
    runs = github(token, WORKFLOW + '/runs?branch=master&per_page=20')['workflow_runs']
    return [dict(name=r['display_title'], url=r['html_url'], status=r['conclusion'] or r['status'],
                 created=r['created_at'], actor=r['actor']['login']) for r in runs]


def athena(row, analyze):
    request = {k: row[k] for k in ('arxiv', 'title', 'doi')}
    request['analyze'] = analyze
    proc = subprocess.run(['ssh', '-T', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', '-o',
        'StrictHostKeyChecking=yes', 'Athena',
        'cd ~/projects/ocean-da-live/service && ../venv/bin/python -m scripts.admin.athena'],
        input=json.dumps(request).encode(), capture_output=True, timeout=190, creationflags=F)
    if proc.returncode:
        raise ValueError('Athena 暂时无法连接。请确认内网和 SSH；仍可提交 GitHub 批量分析。')
    return json.loads(proc.stdout)


def dispatch(token, body):
    global LAST_DISPATCH
    action = body['action']
    if not DISPATCH_LOCK.acquire(blocking=False):
        raise ValueError('已有请求正在提交。')
    try:
        if time.monotonic() - LAST_DISPATCH < 12 or any(r['status'] in ('requested','pending','queued','waiting','in_progress') for r in jobs(token)):
            raise ValueError('已有发布任务，请等待任务完成后刷新再提交。')
        inputs = {}
        if action == 'collect':
            days, limit = int(body['days']), int(body['limit'])
            if not 1 <= days <= 730 or not 0 <= limit <= 40:
                raise ValueError('请检查采集参数。')
            inputs.update(days=str(days), limit=str(limit), backfill=str(body.get('backfill') is True).lower())
        else:
            rows, rejected, _ = load(token)
            select(body, rows, rejected)
            inputs['review'] = json.dumps({'action':action, 'items':body['items']}, ensure_ascii=False, separators=(',', ':'))
            if len(inputs['review'].encode()) > 50000:
                raise ValueError('本次内容过长，请拆分为两批。')
        name = SUBJECT[action] + ' ' + secrets.token_hex(5)
        inputs['request_id'] = name
        github(token, WORKFLOW + '/dispatches', {'ref':'master', 'inputs':inputs})
        LAST_DISPATCH = time.monotonic()
        return {'name':name}
    finally:
        DISPATCH_LOCK.release()


class Console(BaseHTTPRequestHandler):
    sessions = {}

    def log_message(self, *args):
        pass

    def send(self, data, code=200, mime='application/json', cookie=None):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")
        if cookie is not None:
            self.send_header('Set-Cookie', f'oda={cookie}; HttpOnly; Path=/; SameSite=Strict; Max-Age={14400 if cookie else 0}')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host') != HOST:
            return self.send({}, 403)
        assets = {'/':('index.html','text/html'), '/admin.js':('admin.js','text/javascript'), '/admin.css':('admin.css','text/css')}
        if self.path not in assets:
            return self.send({}, 404)
        filename, mime = assets[self.path]
        return self.send((WEB / filename).read_bytes(), mime=mime)

    def do_POST(self):
        if (self.headers.get('Host') != HOST or self.headers.get('Origin') != ORIGIN
                or self.headers.get('X-Ocean-DA') != 'console' or self.headers.get_content_type() != 'application/json'):
            return self.send({'error':'仅限本机工作台。'}, 403)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 65536:
                return self.send({}, 413)
            body = json.loads(self.rfile.read(size))
            jar = SimpleCookie(self.headers.get('Cookie',''))
            sid = jar['oda'].value if 'oda' in jar else ''
            if self.path == '/login':
                token = authorize(interactive=True)
                self.sessions.pop(sid, None)
                sid = secrets.token_urlsafe(32)
                self.sessions[sid] = (time.monotonic()+14400, token)
                return self.send({'owner': OWNER}, cookie=sid)
            if self.path == '/logout':
                self.sessions.pop(sid, None)
                return self.send({}, cookie='')
            expiry, token = self.sessions.get(sid, (0, ''))
            if expiry < time.monotonic():
                self.sessions.pop(sid, None)
                return self.send({'error':'请先使用 GitHub 登录。'}, 401)
            if self.path == '/session':
                return self.send({'owner':OWNER})
            if self.path == '/jobs':
                return self.send(jobs(token))
            if self.path == '/submit':
                return self.send(dispatch(authorize(), body))
            if self.path in ('/queue', '/abstract', '/preview'):
                rows, rejected, status = load(token)
                if self.path != '/queue':
                    match = select({'action':'analyze', 'items':[body]}, rows, rejected)[0][0]
                    return self.send(athena(match, self.path == '/preview'))
                for r in rows:
                    r['version'] = version(r)
                archived = [dict(r['record'], reason=r['reason'], rejected_at=r['decided_at'],
                                 version=version(r['record'])) for r in reversed(rejected) if r.get('record')]
                return self.send(dict(rows=rows, rejected=archived, labels=LABELS, collected=status['collected_at']))
            return self.send({}, 404)
        except PermissionError as exc:
            return self.send({'error':str(exc)}, 403)
        except HTTPError as exc:
            return self.send({'error':f'GitHub 返回 {exc.code}，请检查登录、权限和任务记录。'}, 502)
        except (URLError, OSError, subprocess.SubprocessError):
            return self.send({'error':'连接超时或服务不可用，请先检查任务记录再重试。'}, 502)
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            return self.send({'error':str(exc)[:160] if type(exc) is ValueError else '无效请求或响应。'}, 400)


def main():
    try:
        server = ThreadingHTTPServer(ADDR, Console)
    except OSError:
        if '--open' in sys.argv:
            webbrowser.open(ORIGIN)
            return
        raise
    if '--open' in sys.argv:
        webbrowser.open(ORIGIN)
    with server:
        server.serve_forever()


if __name__ == '__main__':
    main()
