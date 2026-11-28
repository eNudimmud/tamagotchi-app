from PIL import Image, ImageDraw, ImageFont
import numpy as np
R = "/workspace/bender/apot/grenier"
def F(sz, b=True):
    try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", sz)
    except Exception: return ImageFont.load_default()
def st(im):
    a = np.asarray(im, dtype=float)/255; L = a@[0.2126, 0.7152, 0.0722]; return L.mean(), a[..., 2].mean()
# ---- ref | v3 | v4 ----
CW, CH, pad, hdr = 620, 349, 10, 30
rows = [("salon_vue1.png", "salon", "SALON"), ("cuisine.png", "kitchen", "CUISINE"), ("salle_de_bain.png", "bath", "SALLE DE BAIN")]
sh = Image.new("RGB", (3*CW + 4*pad, 56 + 3*(CH + hdr + pad)), (22, 22, 26)); d = ImageDraw.Draw(sh)
d.text((pad, 14), "Apot, grenier chez Lou, step 2c: REF | v3 | v4   (lum = mean luminance, B = mean blue)", fill=(240, 240, 240), font=F(21))
y = 56
for rf, v, t in rows:
    ims = [Image.open(f"{R}/refs/{rf}").convert("RGB"), Image.open(f"{R}/renders/grenier_shell_v3_{v}.png").convert("RGB"),
           Image.open(f"{R}/renders/grenier_shell_v4_{v}.png").convert("RGB")]
    for i, (im, lab) in enumerate(zip(ims, (f"REF {rf}", f"v3 {t}", f"v4 {t}"))):
        m, b = st(im); x = pad + i*(CW + pad)
        d.text((x, y + 5), f"{lab}   lum {m:.2f}  B {b:.3f}", fill=(255, 210, 140) if i == 2 else (200, 200, 200), font=F(16))
        sh.paste(im.resize((CW, CH), Image.LANCZOS), (x, y + hdr))
    y += CH + hdr + pad
sh.save(f"{R}/renders/grenier_shell_v4_sheet.png"); print("sheet", sh.size)
# ---- close-ups ----
crop = (100, 0, 1280, 330)
b3 = Image.open(f"{R}/renders/grenier_shell_v3_salon.png").convert("RGB").crop(crop)
b4 = Image.open(f"{R}/renders/grenier_shell_v4_salon.png").convert("RGB").crop(crop)
dg = Image.open(f"{R}/diag/beam_only_Salon_Bounce.png").convert("RGB")
cl = [("winsalon", "Salon window closed (double casement)"),
      ("winsalonw_open", "FUNCTION TEST: right sash open 40 deg, crémone turned"),
      ("winsalon_open", "Same, oblique: open sash + view through the gap"),
      ("winkitchen", "Kitchen window closed (same type, 0.80 x 0.80)"),
      ("winbath", "Bath window: single sash, cross bars"),
      ("winext", "Outside: dormant, jet d'eau, sloped appui + drip"),
      ("handleA", "Entry door salon side: lever, plate, keyhole, lock face"),
      ("handleB", "Entry door hall side: 2nd lever, strike on jamb"),
      ("doorhinge", "Door hinge (paumelle, black iron)"),
      (b3, "Ceiling BEFORE (v3): bright wedges on rafters"),
      (b4, "Ceiling AFTER (v4): cause removed"),
      (dg, "Diagnosis: Salon_Bounce light alone = the wedges"),
      ("kitchen", "Kitchen view v4 (cooler, B 0.105 vs ref 0.112)"),
      ("tile_close", "Bath tiles: irregular limescale runs/spots (v4)")]
W, H = 560, 350; cols = 3
sh2 = Image.new("RGB", (cols*W + (cols+1)*pad, 50 + 5*(H + hdr + pad)), (22, 22, 26)); d = ImageDraw.Draw(sh2)
d.text((pad, 12), "Grenier v4: functional windows, real door handles, ceiling light fix (Cycles, denoised)", fill=(240, 240, 240), font=F(22))
for i, (n, t) in enumerate(cl):
    x = pad + (i % cols)*(W + pad); y = 50 + (i//cols)*(H + hdr + pad)
    d.text((x, y + 7), f"{i+1}. {t}", fill=(255, 210, 140), font=F(14))
    im = n if isinstance(n, Image.Image) else Image.open(f"{R}/renders/grenier_shell_v4_{n}.png").convert("RGB")
    im = im.copy(); im.thumbnail((W, H), Image.LANCZOS); sh2.paste(im, (x + (W - im.size[0])//2, y + hdr + (H - im.size[1])//2))
sh2.save(f"{R}/renders/grenier_v4_closeups.png"); print("closeups", sh2.size)
