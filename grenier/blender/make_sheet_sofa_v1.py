# renders/sofa_v1_sheet.png : beauty x2, fabric + plaid close-ups, Apot collision overlay, physics frames (seat / arm / throw),
# physics curves, step2e fixes (lever before/after, kitchen backplate before/after)
import json, glob, os, re
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "/workspace/bender/apot/grenier"; RD = R + "/renders"; PH = RD + "/physics"
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
FB = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
B = json.load(open(R + "/docs/physics/sofa_bench_v1.json")); AP = json.load(open(R + "/docs/physics/apot_body_v1.json"))
W = 1920; rows = []
def fit(p, w, h):
    im = Image.open(p).convert("RGB"); r = max(w/im.width, h/im.height); im = im.resize((int(im.width*r + 0.5), int(im.height*r + 0.5)), Image.LANCZOS)
    x = (im.width - w)//2; y = (im.height - h)//2; return im.crop((x, y, x + w, y + h))
def label(im, txt, sub=None):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 30 if not sub else 52], fill=(0, 0, 0))
    d.text((8, 5), txt, font=FB(18), fill=(255, 255, 255))
    if sub: d.text((8, 30), sub, font=F(15), fill=(210, 210, 210))
    return im
def row(tiles, h):
    r = Image.new("RGB", (W, h), (20, 20, 22)); x = 0
    for t in tiles: r.paste(t, (x, 0)); x += t.width
    rows.append(r)
def header(txt):
    r = Image.new("RGB", (W, 44), (40, 44, 52)); ImageDraw.Draw(r).text((12, 9), txt, font=FB(22), fill=(255, 230, 170)); rows.append(r)
header("SOFA v1  |  grenier_v6_sofa  |  corduroy 3-seat (2.10 m), cloth-sim wool plaid, 2 throw cushions  |  Cycles CPU, frugal samples")
row([label(fit(RD + "/grenier_v6_sofa_sofa_win.png", 960, 540), "Beauty - from the window"), label(fit(RD + "/grenier_v6_sofa_sofa_front.png", 960, 540), "Beauty - front")], 540)
ov = Image.new("RGB", (640, 420), (64, 66, 72)); a = fit(PH + "/apot_collision_front.png", 320, 420); b = fit(PH + "/apot_collision_side.png", 320, 420); ov.paste(a, (0, 0)); ov.paste(b, (320, 0))
row([label(fit(RD + "/grenier_v6_sofa_sofa_arm.png", 640, 420), "Close-up: corduroy, piping, arm-front wear"), label(fit(RD + "/grenier_v6_sofa_sofa_plaid.png", 640, 420), "Close-up: wool tartan plaid (cloth sim)"),
     label(ov, "Apot collision body (apot_body_v1)", f"{AP['total_mass_kg']:.1f} kg, {AP['proportions']['height_body_m']} m, 15 colliders, COM {AP['com'][2]:.2f} m (red)")], 420)
header("PHYSICS PROOF - Apot ragdoll ({:.1f} kg) dropped 0.30 m - soft seat cushion vs hard armrest; throw cushion dropped 1 m on the floor".format(B["body"]["mass_kg"]))
fr = json.load(open(PH + "/frames.json"))
def strip(tag, n, sub):
    fs = [f for f in fr if f["tag"] == tag][:n]; w = W//len(fs); out = []
    for f in fs: out.append(label(fit(f["file"], w, int(w*0.625)), f"{tag}  t = {f['t']:.2f} s", sub(f)))
    row(out, int(w*0.625))
S = B["seat_drop"]; tS = S["series"]["t"]; cS = S["series"]["compression_cm"]
def seat_sub(f):
    i = min(range(len(tS)), key=lambda k: abs(tS[k] - f["t"])); return f"cushion sink {cS[i]:.1f} cm" + ("  (Apot lifted)" if f["t"] > 1.8 else "")
strip("seat", 6, seat_sub)
A = B["arm_drop"]; tA = A["series"]["t"]; zA = A["series"]["com_z"]
strip("arm", 5, lambda f: f"COM z {zA[min(range(len(tA)), key=lambda k: abs(tA[k] - f['t']))]:.2f} m")
T = B["throw_drop"]; tT = T["series"]["t"]; thT = T["series"]["thickness_cm"]
strip("throw", 5, lambda f: f"thickness {thT[min(range(len(tT)), key=lambda k: abs(tT[k] - f['t']))]:.1f} cm")
# curves
fig, ax = plt.subplots(1, 3, figsize=(19.2, 3.4), dpi=100); fig.patch.set_facecolor("#16161a")
for a_ in ax: a_.set_facecolor("#202026"); a_.tick_params(colors="w"); [s_.set_color("#777") for s_ in a_.spines.values()]; a_.xaxis.label.set_color("w"); a_.yaxis.label.set_color("w"); a_.title.set_color("#ffe6aa")
ax[0].plot(tS, cS, color="#6cf"); ax[0].axvline(1.8, color="#f96", ls="--"); ax[0].set_title(f"Seat cushion sink (max {S['max_compression_cm']:.1f}, settled {S['settled_compression_cm']:.1f} cm, peak {S['peak_contact_force_bodyweights']:.1f} BW)")
ax[0].set_xlabel("t (s)   [dashed: Apot lifted -> foam recovers]"); ax[0].set_ylabel("cm")
ax[1].plot(tA, zA, color="#fc6"); ax[1].set_title(f"Arm drop: COM height (peak {A['peak_contact_force_bodyweights']:.1f} BW, arm indent {A['max_penetration_cm'].get('arm_roll+1', 0):.1f} cm)"); ax[1].set_xlabel("t (s)"); ax[1].set_ylabel("m")
ax[2].plot(tT, thT, color="#9f9"); ax[2].set_title(f"Throw cushion thickness (rest {T['rest_thickness_cm']:.1f}, min {T['min_thickness_cm']:.1f} cm)"); ax[2].set_xlabel("t (s)"); ax[2].set_ylabel("cm")
fig.tight_layout(); fig.savefig("/tmp/sofa_curves.png", facecolor=fig.get_facecolor()); rows.append(Image.open("/tmp/sofa_curves.png").convert("RGB").resize((W, 340)))
header("STEP 2e FIXES - lever brass (before | after)   and   kitchen-window backplate streaks (before | after)")
row([label(fit(RD + "/grenier_shell_v5_handleA_before.png", 480, 300), "lever v5 (coppery)"), label(fit(RD + "/grenier_v6_sofa_handleA_after.png", 480, 300), "lever v6 (yellower, F82 fixed)"),
     label(fit(RD + "/grenier_shell_v5_winkitchen_before.png", 480, 300), "kitchen backplate v5 (streaks)"), label(fit(RD + "/grenier_v6_sofa_winkitchen_after.png", 480, 300), "kitchen backplate v6")], 300)
H = sum(r.height for r in rows); out = Image.new("RGB", (W, H)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(RD + "/sofa_v1_sheet.png"); print("SHEET", out.size)
