import pathlib, os, json, urllib.request, urllib.error

TOK = pathlib.Path('/opt/data/Token Enki GH.txt').read_text().strip()
REPO = 'eNudimmud/tamagotchi-app'
APK = '/opt/data/enki/apk_v31_out/app-debug.apk'
TAG = 'v0.1.0-debug'
REL_URL = f'https://api.github.com/repos/{REPO}/releases/tags/{TAG}'

def req(method, url, data=None, headers=None):
    h = {'Authorization': f'Bearer {TOK}', 'Accept': 'application/vnd.github+json',
         'X-GitHub-Api-Version': '2022-11-28'}
    if headers: h.update(headers)
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r) as resp:
            return resp.getcode(), resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')

# 1) get release, delete old apk asset if present
code, body = req('GET', REL_URL)
rel = json.loads(body)
rel_id = rel['id']
for a in rel.get('assets', []):
    if a['name'] == 'app-debug.apk':
        print('deleting old asset', a['id'])
        req('DELETE', a['url'])
        break

# 2) upload new apk
upload_url = rel['upload_url'].split('{')[0] + '?name=app-debug.apk'
with open(APK, 'rb') as f:
    data = f.read()
code, body = req('POST', upload_url, data=data,
                 headers={'Content-Type': 'application/vnd.android.package-archive'})
print('upload', code, body[:120])

# 3) verify public download
url = f'https://github.com/{REPO}/releases/download/{TAG}/app-debug.apk'
req2 = urllib.request.Request(url, method='HEAD')
try:
    with urllib.request.urlopen(req2) as resp:
        print('public HEAD', resp.getcode(), 'len', resp.headers.get('Content-Length'))
except Exception as e:
    print('public check failed', e)
