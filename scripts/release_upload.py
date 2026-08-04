import pathlib, json, urllib.request

TOKEN = pathlib.Path('/opt/data/Token Enki GH.txt').read_text().strip()
REPO = 'eNudimmud/tamagotchi-app'
APK = '/opt/data/enki/apk_v31_out/app-debug.apk'
TAG = 'v0.1.0-debug'

def req(method, url, data=None, headers=None):
    h = {'Authorization': f'Bearer {TOKEN}', 'Accept': 'application/vnd.github+json'}
    if headers:
        h.update(headers)
    body = json.dumps(data).encode() if isinstance(data, dict) else data
    r = urllib.request.Request(url, data=body, method=method)
    for k, v in h.items():
        r.add_header(k, v)
    with urllib.request.urlopen(r, timeout=300) as resp:
        return resp.status, resp.read().decode()

# check existing releases for the tag
status, body = req('GET', f'https://api.github.com/repos/{REPO}/releases')
releases = json.loads(body)
existing = [r for r in releases if r.get('tag_name') == TAG]
if existing:
    rel = existing[0]
    print('reuse existing release', rel['id'])
else:
    status, body = req('POST', f'https://api.github.com/repos/{REPO}/releases', {
        'tag_name': TAG,
        'name': 'ENKI Tamagotchi - Debug APK (sideload)',
        'body': 'Debug build for Android sideload. Signed with debug keystore. Enable Unknown Sources to install.',
        'draft': False,
        'prerelease': True,
    })
    rel = json.loads(body)
    print('created release', rel['id'])

upload_url = rel['upload_url'].split('{')[0]
with open(APK, 'rb') as f:
    apk = f.read()
print('apk bytes', len(apk))
status, body = req('POST', upload_url + '?name=app-debug.apk', data=apk,
                   headers={'Content-Type': 'application/vnd.android.package-archive'})
print('upload status', status)
asset = json.loads(body)
print('ASSET_URL:', asset.get('browser_download_url'))
