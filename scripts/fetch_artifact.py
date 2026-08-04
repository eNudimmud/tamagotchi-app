import urllib.request, urllib.error, os

TOKEN = open('/opt/data/Token Enki GH.txt').read().strip()
ART_ID = "8435696274"
OUT = "/opt/data/enki/apk_v31_out/artifact.zip"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # do NOT follow -> lets HTTPError 302 surface

op = urllib.request.build_opener(NoRedirect())
hdr = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}
req = urllib.request.Request(
    f"https://api.github.com/repos/eNudimmud/tamagotchi-app/actions/artifacts/{ART_ID}/zip",
    headers=hdr,
)

try:
    op.open(req)
    raise RuntimeError("expected 302 from GitHub")
except urllib.error.HTTPError as e:
    if e.code != 302:
        raise
    signed = e.headers.get("Location")
    if not signed:
        raise RuntimeError("no Location in 302")

print("signed url len:", len(signed))
# fetch signed Azure URL WITHOUT GitHub auth header
data = urllib.request.urlopen(signed).read()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "wb").write(data)
print("zip bytes:", len(data))
