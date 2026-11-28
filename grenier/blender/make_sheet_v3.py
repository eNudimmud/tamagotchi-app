from PIL import Image, ImageDraw, ImageFont
import numpy as np
R = "/workspace/bender/apot/grenier"
def F(sz, b=True):
    try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", sz)
    except Exception: return ImageFont.load_default()
def st(im):
    a = np.asarray(im, dtype=float)/255; L = 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]; return L.mean(), a[...,2].mean()
CW, CH, pad, hdr = 620, 349, 10, 30
rows = [("salon_vue1.png", "salon", "SALON"), ("cuisine.png", "kitchen", "CUISINE"), ("salle_de_bain.png", "bath", "SALLE DE BAIN")]
SW = 3*CW + 4*pad; SH = 56 + 3*(CH + hdr + pad)
sh = Image.new("RGB", (SW, SH), (22, 22, 26)); d = ImageDraw.Draw(sh)
d.text((pad, 14), "Apot, grenier chez Lou, step 2b realism pass: REF | v2 | v3   (lum = mean luminance, B = mean blue)", fill=(240, 240, 240), font=F(21))
y = 56
for rf, v, t in rows:
    ims = [Image.open(f"{R}/refs/{rf}").convert("RGB"), Image.open(f"{R}/renders/grenier_shell_v2_{v}.png").convert("RGB"),
           Image.open(f"{R}/renders/grenier_shell_v3_{v}.png").convert("RGB")]
    for i, (im, lab) in enumerate(zip(ims, (f"REF {rf}", f"v2 {t}", f"v3 {t}"))):
        m, b = st(im); x = pad + i*(CW + pad)
        d.text((x, y + 5), f"{lab}   lum {m:.2f}  B {b:.3f}", fill=(255, 210, 140) if i == 2 else (200, 200, 200), font=F(16))
        sh.paste(im.resize((CW, CH), Image.LANCZOS), (x, y + hdr))
    y += CH + hdr + pad
sh.save(f"{R}/renders/grenier_shell_v3_sheet.png"); print("sheet", sh.size)
cl = [("beam", "Beam-wall joint: purlin seated in east gable, slope batten, dust on top faces"),
      ("skirting", "Floor/skirting corner: butt-jointed skirting, corner batten, AO dust"),
      ("knob", "Door edge + knob: round brass knob, rosette, hand-polish/darkening around it"),
      ("tile", "Tile corner: bullnose trims, grout set out from floor line, limescale near shower"),
      ("reveal", "Window reveal: jamb linings, sill, casing butt joints, peaks + forest outside"),
      ("floor", "Floor at distance: per-board texture bombing, traffic wear, sun fade at window")]
W, H = 800, 500; sh2 = Image.new("RGB", (2*W + 3*pad, 50 + 3*(H + hdr + pad)), (22, 22, 26)); d = ImageDraw.Draw(sh2)
d.text((pad, 12), "Grenier v3: junction + wear close-ups (Cycles, 48 spp, denoised)", fill=(240, 240, 240), font=F(22))
for i, (n, t) in enumerate(cl):
    x = pad + (i % 2)*(W + pad); y = 50 + (i//2)*(H + hdr + pad)
    d.text((x, y + 6), f"{i+1}. {t}", fill=(255, 210, 140), font=F(15))
    sh2.paste(Image.open(f"{R}/renders/grenier_shell_v3_{n}_close.png").convert("RGB").resize((W, H), Image.LANCZOS), (x, y + hdr))
sh2.save(f"{R}/renders/grenier_v3_closeups.png"); print("closeups", sh2.size)
