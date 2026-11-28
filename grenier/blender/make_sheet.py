from PIL import Image, ImageDraw, ImageFont
import json
R = "/workspace/bender/apot/grenier"
def F(sz, bold=False):
    for p in (f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf",):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
plan = json.load(open(f"{R}/docs/grenier_plan_v1.json"))
im = Image.open(f"{R}/renders/grenier_shell_v1_plan.png").convert("RGB"); W, H = im.size
s = W/12.4; px = lambda x, y: (W/2 + (x-5.0)*s, H/2 - y*s)
d = ImageDraw.Draw(im)
def label(x, y, t, sub, col=(20, 20, 30)):
    cx, cy = px(x, y); f1, f2 = F(30, True), F(19)
    for txt, f, dy in ((t, f1, -18), (sub, f2, 18)):
        bb = d.textbbox((0, 0), txt, font=f); w = bb[2]-bb[0]
        d.text((cx - w/2, cy + dy - (bb[3]-bb[1])/2), txt, fill=col, font=f)
r = plan["rooms"]
label(6.86, 0.9, "SALON", f"6.28 x 7.00 m  ({r['salon']['area_m2']} m²)")
label(6.86, 0.35, "", "ridge 3.0 m / knee walls 1.1 m")
label(2.0, 2.75, "CUISINE", f"3.60 x 2.85 m  ({r['cuisine']['area_m2']} m²)")
label(2.3, 0.14, "PALIER / hall", "3.60 x 1.10 m")
label(2.1, -2.75, "SALLE DE BAIN", f"3.60 x 2.85 m  ({r['salle_de_bain']['area_m2']} m²)", (240, 240, 240))
small = F(17, True)
def tag(x, y, t, col=(150, 20, 20)):
    cx, cy = px(x, y); bb = d.textbbox((0, 0), t, font=small)
    d.rectangle((cx-4, cy-3, cx + bb[2]-bb[0] + 4, cy + bb[3]-bb[1] + 6), fill=(255, 255, 255))
    d.text((cx, cy), t, fill=col, font=small)
tag(8.0, 1.05, "Window 1.50 x 1.30", (20, 60, 150)); tag(8.0, 0.75, "sill 0.86 m", (20, 60, 150))
tag(0.15, 1.85, "Window 0.80 x 0.80", (20, 60, 150)); tag(0.15, -1.75, "Window 0.60 x 0.62", (20, 60, 150))
tag(0.12, -0.42, "Door to stairs 0.80 x 2.0 (closed)")
tag(3.85, -0.32, "Entry door 0.90 x 2.05 (camera)")
tag(2.25, 1.0, "Door 0.80 x 2.0"); tag(2.25, -1.25, "Door 0.80 x 2.0")
tag(0.15, -0.95, "Shower zone, tiled to 2.1 m", (30, 90, 40))
tag(0.3, 0.85, "Cream tile backsplash", (120, 90, 30))
tag(4.0, 1.95, "purlin above (underside 1.52 m)", (90, 60, 20)); tag(4.0, -1.85, "purlin above (underside 1.52 m)", (90, 60, 20))
# dimension lines
dc = (255, 230, 120)
x0, x1 = px(0, -3.95)[0], px(10, -3.95)[0]; yy = px(0, -3.95)[1]
d.line((x0, yy, x1, yy), fill=dc, width=3); d.line((x0, yy-10, x0, yy+10), fill=dc, width=3); d.line((x1, yy-10, x1, yy+10), fill=dc, width=3)
d.text(((x0+x1)/2 - 110, yy + 8), "10.00 m interior (ridge axis)", fill=dc, font=F(20, True))
xx = px(10.45, 0)[0]; y0, y1 = px(0, 3.5)[1], px(0, -3.5)[1]
d.line((xx, y0, xx, y1), fill=dc, width=3); d.line((xx-10, y0, xx+10, y0), fill=dc, width=3); d.line((xx-10, y1, xx+10, y1), fill=dc, width=3)
d.text((xx + 10, (y0+y1)/2 - 12), "7.00 m", fill=dc, font=F(20, True))
d.text((20, 14), "Grenier chez Lou, attic floor shell v1. Top view, roof and beams hidden. N = +y (top)", fill=(235, 235, 235), font=F(22, True))
im.save(f"{R}/renders/grenier_shell_v1_plan_labeled.png")

# contact sheet
CW, CH = 800, 450; pad = 12; hdr = 34
refs = [("salon_vue1.png", "salon"), ("cuisine.png", "kitchen"), ("salle_de_bain.png", "bath")]
names = dict(salon="SALON, from the entry door", kitchen="CUISINE, from the hall door", bath="SALLE DE BAIN, from the hall door")
rows = len(refs)
planim = Image.open(f"{R}/renders/grenier_shell_v1_plan_labeled.png").convert("RGB")
ph = int(CW * planim.size[1] / planim.size[0])
SW = 2*CW + 3*pad; SH = 70 + rows*(CH + hdr + pad) + (max(ph, CH) + hdr + pad) + 10
sh = Image.new("RGB", (SW, SH), (22, 22, 26)); sd = ImageDraw.Draw(sh)
sd.text((pad, 14), "Apot, grenier chez Lou. step 1, empty shell v1 (ref left, Cycles render right, eval lighting)", fill=(240, 240, 240), font=F(24, True))
y = 70
for rf, v in refs:
    sd.text((pad, y + 6), f"REF: {rf}", fill=(200, 200, 200), font=F(19, True))
    sd.text((2*pad + CW, y + 6), f"RENDER: {names[v]}", fill=(255, 210, 140), font=F(19, True))
    a = Image.open(f"{R}/refs/{rf}").convert("RGB").resize((CW, CH), Image.LANCZOS)
    b = Image.open(f"{R}/renders/grenier_shell_v1_{v}.png").convert("RGB").resize((CW, CH), Image.LANCZOS)
    sh.paste(a, (pad, y + hdr)); sh.paste(b, (2*pad + CW, y + hdr)); y += CH + hdr + pad
sd.text((pad, y + 6), "PLAN (labelled, metres)", fill=(255, 210, 140), font=F(19, True))
sd.text((2*pad + CW, y + 6), "CUTAWAY OVERVIEW (roof + beams hidden)", fill=(255, 210, 140), font=F(19, True))
sh.paste(planim.resize((CW, ph), Image.LANCZOS), (pad, y + hdr))
sh.paste(Image.open(f"{R}/renders/grenier_shell_v1_overview.png").convert("RGB").resize((CW, CH), Image.LANCZOS), (2*pad + CW, y + hdr))
sh.save(f"{R}/renders/grenier_shell_v1_sheet.png"); print(sh.size)
