# renders/sofa_v2_sheet.png : ref vs v1 vs v2 (ref-matched camera), beauty x2, Apot for scale + dimensions, bench frames + graphs
import json
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "/workspace/bender/apot/grenier"; RD = R + "/renders"; PH = RD + "/physics"
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
FB = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
S2 = json.load(open(R + "/docs/physics/sofa_v2.json")); B2 = json.load(open(R + "/docs/physics/sofa_bench_v2.json")); B1 = json.load(open(R + "/docs/physics/sofa_bench_v1.json"))
S1 = json.load(open(R + "/docs/physics/sofa_v1.json")); AP = json.load(open(R + "/docs/physics/apot_body_v1.json"))
W = 1920; rows = []
def fit(p, w, h):
    im = Image.open(p).convert("RGB"); r = max(w/im.width, h/im.height); im = im.resize((int(im.width*r + 0.5), int(im.height*r + 0.5)), Image.LANCZOS)
    x = (im.width - w)//2; y = (im.height - h)//2; return im.crop((x, y, x + w, y + h))
def label(im, txt, sub=None):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 30 if not sub else 52], fill=(0, 0, 0)); d.text((8, 5), txt, font=FB(18), fill=(255, 255, 255))
    if sub: d.text((8, 30), sub, font=F(15), fill=(210, 210, 210))
    return im
def row(tiles, h):
    r = Image.new("RGB", (W, h), (20, 20, 22)); x = 0
    for t in tiles: r.paste(t, (x, 0)); x += t.width
    rows.append(r)
def header(txt):
    r = Image.new("RGB", (W, 44), (40, 44, 52)); ImageDraw.Draw(r).text((12, 9), txt, font=FB(22), fill=(255, 230, 170)); rows.append(r)
D2 = S2["dimensions_m"]; D1 = D2["v1"]
header(f"SOFA v2  |  grenier_v7_sofa  |  {D2['overall_length']:.2f} x {D2['overall_depth']:.2f} x {D2['back_height']:.2f} m (v1 {D1['length']:.2f} x {D1['depth']:.2f} x {D1['back_height']:.2f})  |  JD: 'les proportions du canape sont trop petites'")
row([label(fit(R + "/refs/salon_vue1.png", 640, 360), "REF salon_vue1"), label(fit(RD + "/grenier_v6_sofa_refmatch.png", 640, 360), "v1 (v6 file), ref-matched camera", "sofa 2.10 m, by the partition: out of frame"),
     label(fit(RD + "/grenier_v7_sofa_refmatch.png", 640, 360), "v2 (v7 file), ref-matched camera", "camera solved from the window; entry door leaf hidden")], 360)
row([label(fit(RD + "/grenier_v7_sofa_sofa_win.png", 960, 540), "v2 beauty - from the window"), label(fit(RD + "/grenier_v7_sofa_sofa_front.png", 960, 540), "v2 beauty - front")], 540)
pan = Image.new("RGB", (960, 540), (28, 30, 36)); d = ImageDraw.Draw(pan); y = 14
d.text((16, y), "Dimensions (m)          v1        v2", font=FB(20), fill=(255, 230, 170)); y += 36
for k, a, b in [("overall length", D1["length"], D2["overall_length"]), ("overall depth", D1["depth"], D2["overall_depth"]), ("back height", D1["back_height"], D2["back_height"]),
                ("arm height", D1["arm_height"], D2["arm_height"]), ("arm width", D1["arm_width"], D2["arm_width"]), ("seat height (uncompr.)", D1["seat_height"], D2["seat_height_uncompressed"]),
                ("seat cushion thickness", D1["seat_cushion"][2], D2["seat_cushion"][2]), ("seat cushion depth", D1["seat_cushion"][1], D2["seat_cushion"][1]),
                ("usable seat depth", 0.62, D2["seat_depth_usable"]), ("legs", 0.085, D2["legs"]), ("mass (kg)", S1["total_mass_kg"], S2["total_mass_kg"])]:
    d.text((16, y), f"{k:<24}{a:>7.2f}   {b:>7.2f}", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 19), fill=(235, 235, 235)); y += 30
y += 10
for t in ["Ref estimate: camera solved from the 1.50 x 1.32 m window in salon_vue1", "(lands within 5 px) -> sofa arm fronts at x~6.1 and ~8.8-9.2 m:",
          "length 2.74-2.96 m (assumed arm height 0.72-0.68 m). Chosen 2.70 m.", "Depth/arms/cushions from the ref's ratios (deep seat, rolled",
          "~0.30 m arms, thick cushions); Apot 0.894 m for scale."]:
    d.text((16, y), t, font=F(17), fill=(200, 210, 220)); y += 24
row([label(fit(RD + "/grenier_v7_sofa_apot_scale.png", 960, 540), "Apot (0.894 m, unscaled) next to sofa v2"), pan], 540)
header(f"BENCH v2 - Apot ragdoll ({B2['body']['mass_kg']:.1f} kg) dropped 0.30 m on the soft seat cushion vs the hard rolled arm")
fr = json.load(open(PH + "/frames.json"))
def strip(tag, n, sub):
    fs = [f for f in fr if f["tag"] == tag][:n]; w = W//len(fs); out = []
    for f in fs: out.append(label(fit(f["file"], w, int(w*0.625)), f"{tag}  t = {f['t']:.2f} s", sub(f)))
    row(out, int(w*0.625))
S = B2["seat_drop"]; tS = S["series"]["t"]; cS = S["series"]["compression_cm"]
strip("seat", 6, lambda f: f"cushion sink {cS[min(range(len(tS)), key=lambda k: abs(tS[k] - f['t']))]:.1f} cm" + ("  (Apot lifted)" if f["t"] > 1.8 else ""))
A = B2["arm_drop"]; tA = A["series"]["t"]; zA = A["series"]["com_z"]
strip("arm", 5, lambda f: f"COM z {zA[min(range(len(tA)), key=lambda k: abs(tA[k] - f['t']))]:.2f} m")
S1b = B1["seat_drop"]; A1 = B1["arm_drop"]
fig, ax = plt.subplots(1, 2, figsize=(19.2, 3.6), dpi=100); fig.patch.set_facecolor("#16161a")
for a_ in ax: a_.set_facecolor("#202026"); a_.tick_params(colors="w"); [s_.set_color("#777") for s_ in a_.spines.values()]; a_.xaxis.label.set_color("w"); a_.yaxis.label.set_color("w"); a_.title.set_color("#ffe6aa")
ax[0].plot(S1b["series"]["t"], S1b["series"]["compression_cm"], color="#888", lw=1, label="v1 cushion (0.15 m)"); ax[0].plot(tS, cS, color="#6cf", lw=2, label="v2 cushion (0.20 m)")
ax[0].axvline(1.8, color="#f96", ls="--"); ax[0].legend(facecolor="#202026", labelcolor="w")
ax[0].set_title(f"Seat sink v2: max {S['max_compression_cm']:.1f}, settled {S['settled_compression_cm']:.1f} cm, peak {S['peak_contact_force_bodyweights']:.1f} BW, residual {S['residual_after_lift_cm']:.2f} cm"); ax[0].set_xlabel("t (s)   [dashed: Apot lifted]"); ax[0].set_ylabel("cm")
ax[1].plot(A1["series"]["t"], A1["series"]["com_z"], color="#888", lw=1, label="v1 arm (0.64 m)"); ax[1].plot(tA, zA, color="#fc6", lw=2, label="v2 arm (0.70 m)"); ax[1].legend(facecolor="#202026", labelcolor="w")
ax[1].set_title(f"Arm drop v2: COM height - peak {A['peak_contact_force_bodyweights']:.1f} BW, arm indent {max(A['max_penetration_cm'].values()):.1f} cm"); ax[1].set_xlabel("t (s)"); ax[1].set_ylabel("m")
fig.tight_layout(); fig.savefig("/tmp/sofa2_curves.png", facecolor=fig.get_facecolor()); rows.append(Image.open("/tmp/sofa2_curves.png").convert("RGB").resize((W, 360)))
H = sum(r.height for r in rows); out = Image.new("RGB", (W, H)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(RD + "/sofa_v2_sheet.png"); print("SHEET", out.size)
