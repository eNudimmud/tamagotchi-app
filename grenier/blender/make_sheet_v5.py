from PIL import Image, ImageDraw, ImageFont
import numpy as np
R = "/workspace/bender/apot/grenier"
def F(sz, b=True):
    try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", sz)
    except Exception: return ImageFont.load_default()
def st(im):
    a = np.asarray(im, dtype=float)/255; L = a@[0.2126, 0.7152, 0.0722]; return L.mean(), a[..., 2].mean()
CW, CH, pad, hdr = 620, 349, 10, 30
rows = [("salon_vue1.png", "salon", "SALON"), ("cuisine.png", "kitchen", "CUISINE"), ("salle_de_bain.png", "bath", "SALLE DE BAIN")]
sh = Image.new("RGB", (3*CW + 4*pad, 56 + 3*(CH + hdr + pad)), (22, 22, 26)); d = ImageDraw.Draw(sh)
d.text((pad, 14), "Apot, grenier chez Lou, step 2d: REF | v4 | v5   (lum = mean luminance, B = mean blue)", fill=(240, 240, 240), font=F(21))
y = 56
for rf, v, t in rows:
    ims = [Image.open(f"{R}/refs/{rf}").convert("RGB"), Image.open(f"{R}/renders/grenier_shell_v4_{v}.png").convert("RGB"),
           Image.open(f"{R}/renders/grenier_shell_v5_{v}.png").convert("RGB")]
    for i, (im, lab) in enumerate(zip(ims, (f"REF {rf}", f"v4 {t}", f"v5 {t}"))):
        m, b = st(im); x = pad + i*(CW + pad)
        d.text((x, y + 5), f"{lab}   lum {m:.2f}  B {b:.3f}", fill=(255, 210, 140) if i == 2 else (200, 200, 200), font=F(16))
        sh.paste(im.resize((CW, CH), Image.LANCZOS), (x, y + hdr))
    y += CH + hdr + pad
sh.save(f"{R}/renders/grenier_shell_v5_sheet.png"); print("sheet", sh.size)
cl = [("v5", "doorA", "Entry door, ledge face: 3 ledges + Z braces (low end on hinge side)"),
      ("v5", "doorB", "Entry door, board face: V-groove boards, rose-head nails, straps"),
      ("v5", "strap", "Forged strap hinge: eye on pintle, tapered strap, bolts"),
      ("v4", "doorhinge", "BEFORE (v4): bare barrel hinge, flat plank slab"),
      ("v5", "handleA", "Lever salon side, patinated brass, hand-polished grip"),
      ("v4", "handleA", "BEFORE (v4): same lever, pale brass"),
      ("v5", "handleB", "Lever hall side + strike, darker brass under the lamp"),
      ("v5", "cremone", "Kitchen window crémone + sash hinge, new brass"),
      ("v4", "winkitchen", "BEFORE (v4): kitchen window, pale brass"),
      ("v5", "winkitchen", "AFTER (v5): kitchen window, same view"),
      ("v5", "door60", "FUNCTION TEST: kitchen door swung 95 -> 60 deg (pivot)"),
      ("v5", "salon", "Salon v5 overall")]
W, H = 560, 350; cols = 3
sh2 = Image.new("RGB", (cols*W + (cols+1)*pad, 50 + 4*(H + hdr + pad)), (22, 22, 26)); d = ImageDraw.Draw(sh2)
d.text((pad, 12), "Grenier v5: ledged-and-braced chalet doors, forged strap hinges, aged brass (Cycles, denoised)", fill=(240, 240, 240), font=F(22))
for i, (ver, n, t) in enumerate(cl):
    x = pad + (i % cols)*(W + pad); y = 50 + (i//cols)*(H + hdr + pad)
    d.text((x, y + 7), f"{i+1}. {t}", fill=(255, 210, 140) if ver == "v5" else (170, 170, 170), font=F(14))
    im = Image.open(f"{R}/renders/grenier_shell_{ver}_{n}.png").convert("RGB")
    im.thumbnail((W, H), Image.LANCZOS); sh2.paste(im, (x + (W - im.size[0])//2, y + hdr + (H - im.size[1])//2))
sh2.save(f"{R}/renders/grenier_v5_closeups.png"); print("closeups", sh2.size)
