from PIL import Image, ImageDraw, ImageFont
import numpy as np
R = "/workspace/bender/apot/grenier"
def F(sz, bold=False):
    try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", sz)
    except Exception: return ImageFont.load_default()
def lum(im):
    a = np.asarray(im, dtype=float)/255; return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def hist(im, w, h, col):
    L = lum(im); hgram, _ = np.histogram(L, bins=48, range=(0, 1)); hgram = hgram/hgram.max()
    c = Image.new("RGBA", (w, h), (0, 0, 0, 150)); d = ImageDraw.Draw(c); bw = w/48
    for i, v in enumerate(hgram): d.rectangle((i*bw, h - v*h, (i+1)*bw - 1, h), fill=col)
    return c, L.mean(), np.median(L)
CW, CH = 800, 450; pad = 12; hdr = 34
rows = [("salon_vue1.png", "salon", "SALON, from the entry door"), ("cuisine.png", "kitchen", "CUISINE, from the hall door"),
        ("salle_de_bain.png", "bath", "SALLE DE BAIN, from the hall door")]
SW = 2*CW + 3*pad; SH = 64 + 4*(CH + hdr + pad) + 10
sh = Image.new("RGB", (SW, SH), (22, 22, 26)); sd = ImageDraw.Draw(sh)
sd.text((pad, 14), "Apot, grenier chez Lou, step 2: lighting + mood v2 (ref left, Cycles render right; inset = v1; histograms = luminance)",
        fill=(240, 240, 240), font=F(21, True))
y = 64
for rf, v, title in rows:
    a = Image.open(f"{R}/refs/{rf}").convert("RGB").resize((CW, CH), Image.LANCZOS)
    b = Image.open(f"{R}/renders/grenier_shell_v2_{v}.png").convert("RGB").resize((CW, CH), Image.LANCZOS)
    v1 = Image.open(f"{R}/renders/grenier_shell_v1_{v}.png").convert("RGB").resize((200, 112), Image.LANCZOS)
    ha, ma, mda = hist(a, 180, 60, (255, 255, 255, 220)); hb, mb, mdb = hist(b, 180, 60, (255, 200, 120, 230))
    sd.text((pad, y + 6), f"REF: {rf}   (mean lum {ma:.2f}, median {mda:.2f})", fill=(200, 200, 200), font=F(18, True))
    sd.text((2*pad + CW, y + 6), f"v2: {title}   (mean {mb:.2f}, median {mdb:.2f})", fill=(255, 210, 140), font=F(18, True))
    sh.paste(a, (pad, y + hdr)); sh.paste(b, (2*pad + CW, y + hdr))
    sh.paste(ha, (pad + CW - 188, y + hdr + CH - 68), ha); sh.paste(hb, (2*pad + 2*CW - 188, y + hdr + CH - 68), hb)
    bx, by = 2*pad + CW + 8, y + hdr + CH - 120
    sd.rectangle((bx - 2, by - 2, bx + 202, by + 114), outline=(200, 200, 200)); sh.paste(v1, (bx, by))
    sd.text((bx + 4, by + 2), "v1", fill=(255, 255, 255), font=F(15, True))
    y += CH + hdr + pad
sd.text((pad, y + 6), "Salon ref, lived-in variant (salon_vue2)", fill=(200, 200, 200), font=F(18, True))
sd.text((2*pad + CW, y + 6), "v2 cutaway overview (roof + beams hidden; eval sun)", fill=(255, 210, 140), font=F(18, True))
sh.paste(Image.open(f"{R}/refs/salon_vue2.png").convert("RGB").resize((CW, CH), Image.LANCZOS), (pad, y + hdr))
sh.paste(Image.open(f"{R}/renders/grenier_shell_v2_overview.png").convert("RGB").resize((CW, CH), Image.LANCZOS), (2*pad + CW, y + hdr))
sh.save(f"{R}/renders/grenier_shell_v2_sheet.png"); print(sh.size)
