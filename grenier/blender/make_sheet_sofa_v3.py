# renders/sofa_v3_sheet.png : REF | v2 | v3 (ref-matched camera, 1.75 m mannequins + Apot), eye-level v2 vs v3, v3 beauty x2, diagnosis, bench
import json
from PIL import Image, ImageDraw, ImageFont
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "/workspace/bender/apot/grenier"; RD = R + "/renders"; PH = RD + "/physics"
F = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
FB = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
FM = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", s)
S3 = json.load(open(R + "/docs/physics/sofa_v3.json")); B3 = json.load(open(R + "/docs/physics/sofa_bench_v3.json")); B2 = json.load(open(R + "/docs/physics/sofa_bench_v2.json"))
S2 = json.load(open(R + "/docs/physics/sofa_v2.json"))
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
D3 = S3["dimensions_m"]; M = D3["measured_after_inflation"]; m2, m3 = M["v2"], M["v3"]
header(f"SOFA v3  |  grenier_v8_sofa  |  {D3['overall_length']:.2f} x {D3['overall_depth']:.2f} m, arm {m3['arm_top']:.2f}, back {m3['back_cushion_top']:.2f} m  |  JD t165u: 'un grand canape 3 places de salon, pas un canape pour Apot'")
row([label(fit(R + "/refs/salon_vue1.png", 640, 360), "REF salon_vue1"),
     label(fit(RD + "/grenier_v7_sofa_scale_refmatch.png", 640, 360), "v2, ref-matched camera (22 mm)", "white: 1.75 m adult standing + seated; Apot 0.894 m"),
     label(fit(RD + "/grenier_v8_sofa_scale_refmatch.png", 640, 360), "v3, same camera", "near arm at the ref's floor contact (x 5.75, front y 2.17)")], 360)
row([label(fit(RD + "/grenier_v7_sofa_scale_eye.png", 960, 540), "v2 - adult eye level (1.60 m, 35 mm, 4.0 m)", f"arm only {m2['arm_above_seat']*100:.0f} cm above the seat crown, back {m2['back_above_seat']*100:.0f} cm: stubby, toy-like"),
     label(fit(RD + "/grenier_v8_sofa_scale_eye.png", 960, 540), "v3 - same camera", f"arm {m3['arm_above_seat']*100:.0f} cm above the seat, back {m3['back_above_seat']*100:.0f} cm, seat crown {m3['seat_crown']:.2f} m")], 540)
row([label(fit(RD + "/grenier_v8_sofa_sofa_win.png", 960, 540), "v3 beauty - from the window (30 mm)"), label(fit(RD + "/grenier_v8_sofa_sofa_front.png", 960, 540), "v3 beauty - front (32 mm, 1.30 m; v2 was 26 mm from 1.10 m)")], 540)
pan = Image.new("RGB", (960, 540), (28, 30, 36)); d = ImageDraw.Draw(pan); y = 12
d.text((16, y), "Measured (m)                 v2       v3", font=FB(19), fill=(255, 230, 170)); y += 32
for k, a, b in [("overall length", 2.70, D3["overall_length"]), ("overall depth", 1.05, D3["overall_depth"]), ("seat crown (inflated)", m2["seat_crown"], m3["seat_crown"]),
                ("arm top", m2["arm_top"], m3["arm_top"]), ("arm above seat", m2["arm_above_seat"], m3["arm_above_seat"]), ("back cushion top", m2["back_cushion_top"], m3["back_cushion_top"]),
                ("back above seat", m2["back_above_seat"], m3["back_above_seat"]), ("length / back height", 2.70/m2["back_cushion_top"], D3["overall_length"]/m3["back_cushion_top"]),
                ("arm width", 0.30, D3["arm_width"]), ("seat width / place", 0.694, D3["seat_cushion"][0]), ("front edge y / near arm x", m2["front_y"], m3["front_y"]),
                ("mass (kg)", S2["total_mass_kg"], S3["total_mass_kg"])]:
    d.text((16, y), f"{k:<26}{a:>7.2f}  {b:>7.2f}", font=FM(17), fill=(235, 235, 235)); y += 25
y += 8
for t in ["Cause: v2 was long and low with fat parts: the inflated seat crowns at 0.59",
          "so the 0.70 arm rose only 11 cm above it (adult sofas: 18-25) and the back",
          "42 cm (40-50); L/H 2.7. Fat arms + thick cushions + low rise = toy sofa.",
          "Ref re-solve (window-solved 22 mm cam, near-arm floor contact 5.75/2.07):",
          "arm ~0.8-1.0, back >1.1, front y ~2.05; v2 sat 0.3 m too far + too low.",
          "Room: ref gable ~4.6-5.2 m wide vs 7.0 m model (kept, per JD)."]:
    d.text((16, y), t, font=F(16), fill=(200, 210, 220)); y += 22
row([label(fit(RD + "/grenier_v8_sofa_scale_front.png", 960, 540), "v3 front camera with 1.75 m adults + Apot"), pan], 540)
header(f"BENCH v3 - Apot ragdoll ({B3['body']['mass_kg']:.1f} kg) dropped 0.30 m on the seat cushion vs the rolled arm (0.78 m)")
fr = json.load(open(PH + "/frames.json"))
def strip(tag, n, sub):
    fs = [f for f in fr if f["tag"] == tag][:n]; w = W//len(fs); out = []
    for f in fs: out.append(label(fit(f["file"], w, int(w*0.625)), f"{tag}  t = {f['t']:.2f} s", sub(f)))
    row(out, int(w*0.625))
S = B3["seat_drop"]; tS = S["series"]["t"]; cS = S["series"]["compression_cm"]
strip("seat", 6, lambda f: f"cushion sink {cS[min(range(len(tS)), key=lambda k: abs(tS[k] - f['t']))]:.1f} cm" + ("  (Apot lifted)" if f["t"] > 1.8 else ""))
A = B3["arm_drop"]; tA = A["series"]["t"]; zA = A["series"]["com_z"]
strip("arm", 5, lambda f: f"COM z {zA[min(range(len(tA)), key=lambda k: abs(tA[k] - f['t']))]:.2f} m")
S2b = B2["seat_drop"]; A2 = B2["arm_drop"]
fig, ax = plt.subplots(1, 2, figsize=(19.2, 3.6), dpi=100); fig.patch.set_facecolor("#16161a")
for a_ in ax: a_.set_facecolor("#202026"); a_.tick_params(colors="w"); [s_.set_color("#777") for s_ in a_.spines.values()]; a_.xaxis.label.set_color("w"); a_.yaxis.label.set_color("w"); a_.title.set_color("#ffe6aa")
ax[0].plot(S2b["series"]["t"], S2b["series"]["compression_cm"], color="#888", lw=1, label="v2"); ax[0].plot(tS, cS, color="#6cf", lw=2, label="v3")
ax[0].axvline(1.8, color="#f96", ls="--"); ax[0].legend(facecolor="#202026", labelcolor="w")
ax[0].set_title(f"Seat sink v3: max {S['max_compression_cm']:.1f}, settled {S['settled_compression_cm']:.1f} cm, peak {S['peak_contact_force_bodyweights']:.1f} BW, residual {S['residual_after_lift_cm']:.2f} cm"); ax[0].set_xlabel("t (s)   [dashed: Apot lifted]"); ax[0].set_ylabel("cm")
ax[1].plot(A2["series"]["t"], A2["series"]["com_z"], color="#888", lw=1, label="v2 arm (0.70 m)"); ax[1].plot(tA, zA, color="#fc6", lw=2, label="v3 arm (0.78 m)"); ax[1].legend(facecolor="#202026", labelcolor="w")
ax[1].set_title(f"Arm drop v3: COM height - peak {A['peak_contact_force_bodyweights']:.1f} BW, arm indent {max(A['max_penetration_cm'].values()):.1f} cm"); ax[1].set_xlabel("t (s)"); ax[1].set_ylabel("m")
fig.tight_layout(); fig.savefig("/tmp/s3/curves.png", facecolor=fig.get_facecolor()); rows.append(Image.open("/tmp/s3/curves.png").convert("RGB").resize((W, 360)))
H = sum(r.height for r in rows); out = Image.new("RGB", (W, H)); y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(RD + "/sofa_v3_sheet.png"); print("SHEET", out.size)
