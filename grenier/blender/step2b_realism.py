# STEP 2b: realism pass (trims/joinery, anti-repetition, wear, photoreal tuning). Input = v2-equivalent blend.
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
sc = bpy.context.scene; D = bpy.data; random.seed(23)
exec(open(ROOT + "/scripts/step2_lighting.py").read().split("# ======================= materials")[0].split("# ======================= helpers =======================")[1])  # NB, fresh, img, grime
L, HW, XP0, XP1, YH0, YH1 = 10.0, 3.5, 3.6, 3.72, 0.55, 0.65
k = 1.9/3.5
def ceil_z(y): return 3.0 - k*abs(y)
KNOBS = [tuple(o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)) for o in D.objects if o.name.startswith("SM_DoorKnobs")]

# ============================ door knobs: round knob + stem + rosette (were bevelled boxes) ============================
def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; isl = []
        while stack:
            x = stack.pop()
            if x.index in seen: continue
            seen.add(x.index); isl.append(x.co.copy()); stack += [e.other_vert(x) for e in x.link_edges]
        out.append(isl)
    bm.free(); return out
for ko in [o for o in D.objects if o.name.startswith("SM_DoorKnobs")]:
    parts = []
    for isl in islands(ko.data):
        lo = Vector([min(p[i] for p in isl) for i in range(3)]); hi = Vector([max(p[i] for p in isl) for i in range(3)])
        parts.append(((lo + hi)/2, hi - lo))
    knobs = [p for p in parts if max(p[1]) > 0.045]; stems = [p for p in parts if max(p[1]) <= 0.045]
    bm = bmesh.new()
    for kc, _ in knobs:
        st = min(stems, key=lambda q: (q[0] - kc).length); ax = (st[0] - kc).normalized()
        q = ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
        r = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.026)
        bmesh.ops.scale(bm, vec=(1, 1, 0.82), verts=r["verts"]); bmesh.ops.transform(bm, matrix=Matrix.Translation(kc) @ q, verts=r["verts"])
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.008, radius2=0.010, depth=0.045)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(kc + ax*0.035) @ q, verts=r["verts"])
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.032, radius2=0.028, depth=0.007)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(kc + ax*0.056) @ q, verts=r["verts"])
    for f in bm.faces: f.smooth = True
    me = D.meshes.new(ko.name + "_round"); bm.to_mesh(me); bm.free()
    mat = ko.data.materials[0]; ko.data = me; me.materials.append(mat)
    mb = mat.node_tree.nodes["Principled BSDF"]; mb.inputs["Roughness"].default_value = 0.28; mb.inputs["Base Color"].default_value = (0.62, 0.42, 0.18, 1)
KNOBS = [tuple(o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)) for o in D.objects if o.name.startswith("SM_DoorKnobs")]
# ============================ shader building blocks ============================
def pos_sep(nb):
    g = nb.n("ShaderNodeNewGeometry"); s = nb.n("ShaderNodeSeparateXYZ"); nb.l(g.outputs["Position"], s.inputs[0]); return g, s
def sphere_mask(nb, g, centers, radius, power=2.0):
    acc = None
    for c in centers:
        vd = nb.n("ShaderNodeVectorMath"); vd.operation = "DISTANCE"; nb.l(g.outputs["Position"], vd.inputs[0]); vd.inputs[1].default_value = c
        m = nb.math("POWER", nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", vd.outputs["Value"], radius), clamp=True), power)
        acc = m if acc is None else nb.math("MAXIMUM", acc, m)
    return acc
def seg_mask(nb, s, segs, width):
    """capsule distance in XY to line segments -> 1 on path centre, 0 at width"""
    acc = None
    for (ax, ay), (bx, by) in segs:
        dx, dy = bx-ax, by-ay; ll = dx*dx + dy*dy
        px = nb.math("SUBTRACT", s.outputs["X"], ax); py = nb.math("SUBTRACT", s.outputs["Y"], ay)
        t = nb.math("DIVIDE", nb.math("ADD", nb.math("MULTIPLY", px, dx), nb.math("MULTIPLY", py, dy)), ll, clamp=True)
        qx = nb.math("SUBTRACT", px, nb.math("MULTIPLY", t, dx)); qy = nb.math("SUBTRACT", py, nb.math("MULTIPLY", t, dy))
        dist = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", qx, qx), nb.math("MULTIPLY", qy, qy)))
        m = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", dist, width), clamp=True)
        m = nb.math("MULTIPLY", m, m)
        acc = m if acc is None else nb.math("MAXIMUM", acc, m)
    return acc
def edge_mask(nb, dist=0.012):
    """convex-edge mask via AO 'inside' (bakeable). 1 on arrises."""
    ao = nb.n("ShaderNodeAmbientOcclusion"); ao.inside = True; ao.samples = 6; ao.inputs["Distance"].default_value = dist
    return nb.math("MULTIPLY", nb.math("SUBTRACT", nb.math("POWER", ao.outputs["AO"], 1.0), 0.55), 3.0, clamp=True)
def up_mask(nb, g, thr=0.7):
    sn = nb.n("ShaderNodeSeparateXYZ"); nb.l(g.outputs["Normal"], sn.inputs[0])
    return nb.math("MULTIPLY", nb.math("SUBTRACT", sn.outputs["Z"], thr, clamp=True), 1/(1-thr), clamp=True)
def noiseF(nb, g, scale, detail=6.0, rough=0.6, dist=0.0, vec=None):
    n = nb.n("ShaderNodeTexNoise", Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
    nb.l(vec if vec is not None else g.outputs["Position"], n.inputs["Vector"]); return n

def wood2(name, tex, size, tint, rot90, nboards, boff, across, sat=1.0, rough_mul=1.0, var=0.2, hue_var=0.02,
          nstr=1.0, grime_s=0.5, kind="wall"):
    """Per-board texture bombing: every board strip gets a random offset along its length and a random
    integer board swap across -> no visible tiling. Macro variation + kind-specific wear."""
    m = fresh(name); nb = NB(m); bsdf = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord"); mp = nb.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1/size, 1/size, 1)
    if rot90: mp.inputs["Rotation"].default_value = (0, 0, math.pi/2)
    nb.l(uv.outputs["UV"], mp.inputs["Vector"]); V = mp.outputs["Vector"]
    sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(V, sp.inputs[0])
    A = sp.outputs["Y" if across == "v" else "X"]; Lc = sp.outputs["X" if across == "v" else "Y"]
    bid = nb.math("FLOOR", nb.math("ADD", nb.math("MULTIPLY", A, nboards), boff))
    def rnd(seed):
        w = nb.n("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "1D"; nb.l(nb.math("ADD", bid, seed), w.inputs["W"]); return w.outputs["Value"]
    r1, r2, r3, r4 = rnd(0.37), rnd(11.9), rnd(23.1), rnd(41.7)
    # board segments along the length (fake end joints every ~1.1-2.6 m with their own random offset)
    seglen = nb.math("ADD", nb.math("MULTIPLY", r4, 0.9/size), 1.4/size)
    sid = nb.math("FLOOR", nb.math("DIVIDE", nb.math("ADD", Lc, nb.math("MULTIPLY", r3, 3.0)), seglen))
    w5 = nb.n("ShaderNodeTexWhiteNoise"); w5.noise_dimensions = "2D"
    cv = nb.n("ShaderNodeCombineXYZ"); nb.l(bid, cv.inputs["X"]); nb.l(sid, cv.inputs["Y"]); nb.l(cv.outputs[0], w5.inputs["Vector"])
    r5 = w5.outputs["Value"]
    offL = nb.math("MULTIPLY", nb.math("ADD", r1, r5), 7.31)
    offA = nb.math("DIVIDE", nb.math("FLOOR", nb.math("MULTIPLY", r2, nboards)), nboards)
    newA = nb.math("ADD", A, offA); newL = nb.math("ADD", Lc, offL)
    cmb = nb.n("ShaderNodeCombineXYZ")
    nb.l(newL if across == "v" else newA, cmb.inputs["X"]); nb.l(newA if across == "v" else newL, cmb.inputs["Y"])
    V2 = cmb.outputs[0]
    d = img(nb, f"{TEX}/{tex}/diff.jpg", V2); r = img(nb, f"{TEX}/{tex}/rough.jpg", V2, True)
    nm = img(nb, f"{TEX}/{tex}/nor.jpg", V2, True); ao = img(nb, f"{TEX}/{tex}/ao.jpg", V2, True)
    # end-joint line between segments (dark hairline), only along length
    fr = nb.math("FRACT", nb.math("DIVIDE", nb.math("ADD", Lc, nb.math("MULTIPLY", r3, 3.0)), seglen))
    joint = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", nb.math("MINIMUM", fr, nb.math("SUBTRACT", 1.0, fr)), 0.004), clamp=True), 0.7)
    hsv = nb.n("ShaderNodeHueSaturation"); nb.l(d.outputs["Color"], hsv.inputs["Color"])
    g, s = pos_sep(nb)
    macro = noiseF(nb, g, 0.35, 3.0, 0.5)
    nb.l(nb.math("ADD", nb.math("MULTIPLY", nb.math("ADD", r5, r1), hue_var), 0.5 - hue_var), hsv.inputs["Hue"])
    val = nb.math("ADD", nb.math("MULTIPLY", nb.math("MULTIPLY", nb.math("ADD", r5, r2), 0.5), 2*var), 1.0 - var)
    val = nb.math("MULTIPLY", val, nb.math("ADD", nb.math("MULTIPLY", macro.outputs["Fac"], 0.3), 0.85))
    nb.l(val, hsv.inputs["Value"])
    nb.l(nb.math("MULTIPLY", nb.math("ADD", nb.math("MULTIPLY", r2, 0.25), 0.88), sat), hsv.inputs["Saturation"])
    col = nb.mix(1.0, hsv.outputs["Color"], tint, "MULTIPLY")
    col = nb.mix(0.6, col, ao.outputs["Color"], "MULTIPLY")
    col = nb.mix(joint, col, (0.03, 0.02, 0.015))
    rough = nb.math("MULTIPLY", r.outputs["Color"], rough_mul, clamp=True)
    rough = nb.math("ADD", rough, nb.math("MULTIPLY", nb.math("SUBTRACT", macro.outputs["Fac"], 0.5), 0.12), clamp=True)
    nstrength = nstr
    if kind == "floor":
        segs = [((0.3, 0.0), (3.7, 0.0)), ((3.7, 0.0), (9.4, 0.15)), ((2.95, 0.0), (2.95, 1.9)), ((2.95, 0.0), (2.95, -1.9)),
                ((5.0, 0.2), (6.6, 1.9)), ((2.95, 1.9), (1.2, 1.3))]
        path = seg_mask(nb, s, segs, 0.75)
        brk = noiseF(nb, g, 2.2, 6.0, 0.65)
        path = nb.math("MULTIPLY", path, nb.math("ADD", nb.math("MULTIPLY", brk.outputs["Fac"], 1.2), 0.2), clamp=True)
        # worn finish: lighter, drier wood, matte; scuffs = thin dark streaks across boards
        col = nb.mix(nb.math("MULTIPLY", path, 0.55), col, nb.mix(1.0, col, (1.30, 1.22, 1.10), "MULTIPLY"))
        sv = nb.n("ShaderNodeMapping"); sv.inputs["Scale"].default_value = (2.5, 40.0, 1.0); nb.l(g.outputs["Position"], sv.inputs["Vector"])
        sn = noiseF(nb, g, 6.0, 2.0, 0.5, vec=sv.outputs["Vector"])
        scuff = nb.math("MULTIPLY", nb.math("MULTIPLY", nb.math("SUBTRACT", sn.outputs["Fac"], 0.62, clamp=True), 6.0, clamp=True), path)
        col = nb.mix(nb.math("MULTIPLY", scuff, 0.5), col, (0.05, 0.035, 0.025))
        rough = nb.math("ADD", rough, nb.math("MULTIPLY", path, 0.18), clamp=True)
        # sun fading in front of the windows
        fade = sphere_mask(nb, g, [(9.3, 0.1, 0.0), (0.6, 1.6, 0.0), (0.6, -2.0, 0.0)], 1.6, 1.5)
        col = nb.mix(nb.math("MULTIPLY", fade, 0.35), col, nb.mix(1.0, col, (1.25, 1.15, 1.05), "MULTIPLY"))
        # dust along walls (low AO handled by grime) + slightly greyer near skirting
    if kind in ("wall", "ceiling"):
        fade = sphere_mask(nb, g, [(9.9, 0.1, 1.5), (0.1, 1.6, 1.35), (0.1, -2.0, 1.3)], 1.3, 1.5)
        col = nb.mix(nb.math("MULTIPLY", fade, 0.25), col, nb.mix(1.0, col, (1.2, 1.12, 1.05), "MULTIPLY"))
        # kitchen steam/grease darkening above the future stove (counter on hall wall, stove ~x=0.9)
        steam = sphere_mask(nb, g, [(0.9, 0.9, 2.3), (0.9, 0.75, 1.9)], 1.0, 1.4)
        col = nb.mix(nb.math("MULTIPLY", steam, 0.45), col, nb.mix(1.0, col, (0.55, 0.5, 0.42), "MULTIPLY"))
    if kind == "door":
        touch = sphere_mask(nb, g, KNOBS, 0.22, 1.5)
        col = nb.mix(nb.math("MULTIPLY", touch, 0.6), col, nb.mix(1.0, col, (0.45, 0.38, 0.32), "MULTIPLY"))
        rough = nb.math("SUBTRACT", rough, nb.math("MULTIPLY", touch, 0.35), clamp=True)
        em = edge_mask(nb, 0.01)
        col = nb.mix(nb.math("MULTIPLY", em, 0.5), col, nb.mix(1.0, col, (1.5, 1.35, 1.2), "MULTIPLY"))
    col, gm = grime(nb, col, dist=0.35, strength=grime_s)
    rough = nb.math("ADD", rough, nb.math("MULTIPLY", gm, 0.12), clamp=True)
    nb.l(col, bsdf.inputs["Base Color"]); nb.l(rough, bsdf.inputs["Roughness"])
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstrength
    nb.l(nm.outputs["Color"], nmap.inputs["Color"]); nb.l(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def grain_mat(name, tex, size, tint, kind, nstr=1.0, rough_mul=1.0, sat=1.0, dust=True):
    """Non-plank wood (timber, joinery, trims): grain along UV u (box UV length). Edge wear on arrises,
    dust on top faces, hand polish near knobs, AO grime."""
    m = fresh(name); nb = NB(m); bsdf = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord"); mp = nb.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1/size, 1/size, 1); mp.inputs["Rotation"].default_value = (0, 0, math.pi/2)
    nb.l(uv.outputs["UV"], mp.inputs["Vector"]); V = mp.outputs["Vector"]
    d = img(nb, f"{TEX}/{tex}/diff.jpg", V); r = img(nb, f"{TEX}/{tex}/rough.jpg", V, True)
    nm = img(nb, f"{TEX}/{tex}/nor.jpg", V, True); ao = img(nb, f"{TEX}/{tex}/ao.jpg", V, True)
    g, s = pos_sep(nb)
    macro = noiseF(nb, g, 0.6, 3.0, 0.5)
    hsv = nb.n("ShaderNodeHueSaturation"); nb.l(d.outputs["Color"], hsv.inputs["Color"]); hsv.inputs["Saturation"].default_value = sat
    nb.l(nb.math("ADD", nb.math("MULTIPLY", macro.outputs["Fac"], 0.35), 0.82), hsv.inputs["Value"])
    col = nb.mix(1.0, hsv.outputs["Color"], tint, "MULTIPLY")
    col = nb.mix(0.6, col, ao.outputs["Color"], "MULTIPLY")
    rough = nb.math("MULTIPLY", r.outputs["Color"], rough_mul, clamp=True)
    em = edge_mask(nb, 0.015 if kind == "timber" else 0.008)
    enz = noiseF(nb, g, 14.0, 4.0, 0.6)
    ew = nb.math("MULTIPLY", em, nb.math("MULTIPLY", nb.math("SUBTRACT", enz.outputs["Fac"], 0.35, clamp=True), 2.5, clamp=True))
    col = nb.mix(nb.math("MULTIPLY", ew, 0.55), col, nb.mix(1.0, col, (1.55, 1.4, 1.25), "MULTIPLY"))   # worn arrises: lighter, polished
    rough = nb.math("SUBTRACT", rough, nb.math("MULTIPLY", ew, 0.2), clamp=True)
    if kind == "joinery" and KNOBS:
        touch = sphere_mask(nb, g, KNOBS, 0.35, 1.6)
        col = nb.mix(nb.math("MULTIPLY", touch, 0.5), col, nb.mix(1.0, col, (0.5, 0.42, 0.36), "MULTIPLY"))
        rough = nb.math("SUBTRACT", rough, nb.math("MULTIPLY", touch, 0.3), clamp=True)
    if dust:
        up = up_mask(nb, g, 0.6)
        dn = noiseF(nb, g, 9.0, 6.0, 0.7)
        dm = nb.math("MULTIPLY", up, nb.math("ADD", nb.math("MULTIPLY", dn.outputs["Fac"], 0.6), 0.25), clamp=True)
        dm = nb.math("MULTIPLY", dm, 0.6 if kind == "timber" else 0.3)
        col = nb.mix(dm, col, (0.32, 0.29, 0.26)); rough = nb.math("ADD", rough, nb.math("MULTIPLY", dm, 0.4), clamp=True)
    col, gm = grime(nb, col, dist=0.3, strength=0.5)
    nb.l(col, bsdf.inputs["Base Color"]); nb.l(rough, bsdf.inputs["Roughness"])
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstr
    nb.l(nm.outputs["Color"], nmap.inputs["Color"]); nb.l(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def tiles2(name, size, col, grout, var=0.10, hue_var=0.015, rough=0.10, tilt=0.8, crackle=0.5, coat=0.3,
           kind="sage", cleft=0.0):
    m = fresh(name); nb = NB(m); bsdf = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord")
    sc_ = nb.n("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 1/size
    nb.l(uv.outputs["UV"], sc_.inputs[0]); P = sc_.outputs[0]
    cell = nb.n("ShaderNodeVectorMath"); cell.operation = "FLOOR"; nb.l(P, cell.inputs[0])
    loc = nb.n("ShaderNodeVectorMath"); loc.operation = "FRACTION"; nb.l(P, loc.inputs[0])
    ls = nb.n("ShaderNodeSeparateXYZ"); nb.l(loc.outputs[0], ls.inputs[0])
    w = nb.n("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "3D"; nb.l(cell.outputs[0], w.inputs["Vector"])
    ws = nb.n("ShaderNodeSeparateColor"); nb.l(w.outputs["Color"], ws.inputs[0])
    gw = 0.03 if size < 0.2 else 0.012
    def edge(c): return nb.math("DIVIDE", nb.math("MINIMUM", c, nb.math("SUBTRACT", 1.0, c)), gw)
    ex = nb.math("MINIMUM", edge(ls.outputs["X"]), edge(ls.outputs["Y"]))
    tile_f = nb.math("POWER", nb.math("MINIMUM", ex, 1.0), 0.6)
    hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Color"].default_value = (*col, 1)
    nb.l(nb.math("ADD", nb.math("MULTIPLY", ws.outputs["Red"], 2*hue_var), 0.5 - hue_var), hsv.inputs["Hue"])
    nb.l(nb.math("ADD", nb.math("MULTIPLY", ws.outputs["Green"], 2*var), 1 - var), hsv.inputs["Value"])
    crown = nb.math("POWER", nb.math("MINIMUM", nb.math("MULTIPLY", ex, 0.3), 1.0), 0.5)
    tcol = nb.mix(nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, crown), 0.3), hsv.outputs["Color"],
                  nb.mix(1.0, hsv.outputs["Color"], (0.72, 0.72, 0.72), "MULTIPLY"))
    g, s = pos_sep(nb)
    nz = nb.n("ShaderNodeTexNoise", Scale=9.0, Detail=8.0, Roughness=0.65); nb.l(P, nz.inputs["Vector"])
    tcol = nb.mix(0.15, tcol, nz.outputs["Color"], "OVERLAY")
    hextra = None
    if crackle > 0:    # glaze crackle: voronoi distance-to-edge, randomised per tile
        vo = nb.n("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 26.0 * size / 0.1
        vo.inputs["Randomness"].default_value = 1.0
        off = nb.n("ShaderNodeVectorMath"); off.operation = "ADD"; nb.l(P, off.inputs[0]); nb.l(w.outputs["Color"], off.inputs[1])
        nb.l(off.outputs[0], vo.inputs["Vector"])
        cr = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", vo.outputs["Distance"], 0.012), clamp=True)
        cm = nb.n("ShaderNodeTexNoise", Scale=4.0, Detail=2.0); nb.l(P, cm.inputs["Vector"])
        cr = nb.math("MULTIPLY", cr, nb.math("MULTIPLY", nb.math("SUBTRACT", cm.outputs["Fac"], 0.35, clamp=True), 2.0 * crackle, clamp=True))
        tcol = nb.mix(nb.math("MULTIPLY", cr, 0.45), tcol, nb.mix(1.0, tcol, (0.55, 0.5, 0.42), "MULTIPLY"))
        hextra = nb.math("MULTIPLY", cr, -0.02)
    if cleft > 0:      # slate cleft relief + cool grey-blue mottling
        c1 = nb.n("ShaderNodeTexNoise", Scale=3.0, Detail=10.0, Roughness=0.7, Distortion=0.4); nb.l(P, c1.inputs["Vector"])
        tcol = nb.mix(nb.math("MULTIPLY", c1.outputs["Fac"], 0.6), tcol, (0.055, 0.065, 0.085))
        hextra = nb.math("MULTIPLY", c1.outputs["Fac"], 0.25 * cleft)
    # grout: per-tile dirt variation + general dirt (lower rows dirtier)
    gd = nb.n("ShaderNodeTexNoise", Scale=1.5, Detail=4.0); nb.l(g.outputs["Position"], gd.inputs["Vector"])
    gcol = nb.mix(nb.math("MULTIPLY", gd.outputs["Fac"], 0.8), grout, nb.mix(1.0, grout, (0.55, 0.5, 0.45), "MULTIPLY"))
    if kind == "sage":   # bathroom: mildew-ish grout + limescale near the shower and lower rows
        low = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", s.outputs["Z"], 0.5), clamp=True)
        shower = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.15, s.outputs["X"], clamp=True), nb.math("MULTIPLY",
                         nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", nb.math("ABSOLUTE", nb.math("ADD", s.outputs["Y"], 1.1)), 0.6), clamp=True), 1.6), clamp=True)
        gcol = nb.mix(nb.math("MAXIMUM", low, nb.math("MULTIPLY", shower, 0.8)), gcol, (0.09, 0.09, 0.075))
        st = nb.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (30.0, 30.0, 2.0); nb.l(g.outputs["Position"], st.inputs["Vector"])
        sn = nb.n("ShaderNodeTexNoise", Scale=1.0, Detail=5.0); nb.l(st.outputs["Vector"], sn.inputs["Vector"])
        lime = nb.math("MULTIPLY", shower, nb.math("MULTIPLY", nb.math("SUBTRACT", sn.outputs["Fac"], 0.5, clamp=True), 2.2, clamp=True))
        tcol = nb.mix(nb.math("MULTIPLY", lime, 0.35), tcol, (0.55, 0.57, 0.53))
        rough = (rough, lime)
    if kind == "cream":  # grease/steam near the stove zone
        gz = sphere_mask(nb, g, [(0.9, 0.66, 1.05)], 0.75, 1.3)
        tcol = nb.mix(nb.math("MULTIPLY", gz, 0.5), tcol, nb.mix(1.0, tcol, (0.7, 0.6, 0.42), "MULTIPLY"))
        gcol = nb.mix(gz, gcol, (0.12, 0.1, 0.07))
    colr = nb.mix(tile_f, gcol, tcol)
    colr, gm = grime(nb, colr, dist=0.25, strength=0.35, col=(0.5, 0.45, 0.4))
    nb.l(colr, bsdf.inputs["Base Color"])
    rbase, rlime = (rough, None) if not isinstance(rough, tuple) else rough
    rr = nb.math("ADD", nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, tile_f), 0.75), rbase)
    rr = nb.math("ADD", rr, nb.math("MULTIPLY", nz.outputs["Fac"], 0.08))
    if rlime is not None: rr = nb.math("ADD", rr, nb.math("MULTIPLY", rlime, 0.4))
    nb.l(nb.math("MINIMUM", rr, 1.0), bsdf.inputs["Roughness"])
    tiltx = nb.math("MULTIPLY", nb.math("SUBTRACT", ws.outputs["Blue"], 0.5), nb.math("SUBTRACT", ls.outputs["X"], 0.5))
    tilty = nb.math("MULTIPLY", nb.math("SUBTRACT", ws.outputs["Red"], 0.5), nb.math("SUBTRACT", ls.outputs["Y"], 0.5))
    h = nb.math("ADD", tile_f, nb.math("MULTIPLY", nb.math("ADD", tiltx, tilty), tilt * 0.25))
    h = nb.math("ADD", h, nb.math("MULTIPLY", nz.outputs["Fac"], 0.05))
    h = nb.math("ADD", h, nb.math("MULTIPLY", crown, 0.06))
    if hextra is not None: h = nb.math("ADD", h, hextra)
    bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = 0.0025
    nb.l(h, bump.inputs["Height"]); nb.l(bump.outputs["Normal"], bsdf.inputs["Normal"])
    try:
        bsdf.inputs["Coat Weight"].default_value = coat; bsdf.inputs["Coat Roughness"].default_value = 0.08
        nb.l(bump.outputs["Normal"], bsdf.inputs["Coat Normal"])
    except Exception: pass
    return m

def ceramic_trim(name, col):
    m = fresh(name); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.12
    try: b.inputs["Coat Weight"].default_value = 0.3
    except Exception: pass
    return m

# ============================ materials v3 ============================
MAT = dict(
  floor = wood2("MAT3_Wood_FloorPlanks", "wood_floor_worn", 2.4, (0.50, 0.42, 0.36), False, 13, 0.46, "v", sat=0.55, rough_mul=0.85,
                var=0.22, kind="floor", grime_s=0.6),
  wallA = wood2("MAT3_Wood_WallPlanks_A", "weathered_brown_planks", 2.4, (1.12, 0.96, 0.84), True, 13, 0.51, "v", sat=0.72, var=0.2),
  wallB = wood2("MAT3_Wood_WallPlanks_B", "old_planks_02", 2.0, (1.30, 1.02, 0.80), False, 7, -0.10, "u", var=0.22),
  ceil  = wood2("MAT3_Wood_CeilingPlanks", "brown_planks_05", 1.6, (0.60, 0.50, 0.42), False, 9, 0.23, "v", sat=0.5, var=0.22,
                kind="ceiling", grime_s=0.65),
  door  = wood2("MAT3_Wood_DoorPlanks", "weathered_brown_planks", 1.4, (1.05, 0.85, 0.68), False, 13, 0.51, "v", sat=0.85, var=0.12, kind="door"),
  timber = grain_mat("MAT3_Wood_Timber", "rough_wood", 0.9, (0.88, 0.70, 0.56), "timber", nstr=1.3),
  join  = grain_mat("MAT3_Wood_Joinery", "fine_grained_wood", 0.6, (2.1, 1.65, 1.25), "joinery", nstr=0.8, sat=0.85),
  trim  = grain_mat("MAT3_Wood_Trim", "fine_grained_wood", 0.6, (2.0, 1.6, 1.25), "trim", nstr=0.8, sat=0.85),
  sage  = tiles2("MAT3_Tile_Sage", 0.10, (0.11, 0.22, 0.18), (0.32, 0.31, 0.29), var=0.14, tilt=0.8, crackle=0.35, kind="sage"),
  cream = tiles2("MAT3_Tile_Cream", 0.12, (0.70, 0.58, 0.41), (0.50, 0.46, 0.40), var=0.08, tilt=0.8, crackle=0.9, kind="cream"),
  slate = tiles2("MAT3_Tile_Slate", 0.30, (0.040, 0.046, 0.060), (0.020, 0.021, 0.024), var=0.30, hue_var=0.02, rough=0.38,
                 tilt=0.5, crackle=0.0, coat=0.0, kind="slate", cleft=1.0),
  trim_sage = ceramic_trim("MAT3_Tile_Sage_Bullnose", (0.11, 0.21, 0.17)),
  trim_cream = ceramic_trim("MAT3_Tile_Cream_Bullnose", (0.66, 0.55, 0.40)),
)
REMAP = {"MAT2_Wood_FloorPlanks_Old": "floor", "MAT2_Wood_WallPlanks_A": "wallA", "MAT2_Wood_WallPlanks_B": "wallB",
         "MAT2_Wood_CeilingPlanks": "ceil", "MAT2_Wood_Timber_RoughHewn": "timber", "MAT2_Wood_Joinery": "join",
         "MAT2_Tile_Sage_Glazed": "sage", "MAT2_Tile_Cream_Glazed": "cream", "MAT2_Tile_Slate": "slate",
         "MAT_Wood_DoorPlanks": "door", "MAT_Wood_Joinery": "join"}
for ob in D.objects:
    if ob.type != "MESH": continue
    for slot in ob.material_slots:
        if slot.material and slot.material.name in REMAP: slot.material = MAT[REMAP[slot.material.name]]

# ============================ tile UVs: setting-out like a tiler ============================
def tile_uv(ob, v0, size):
    """u starts at each face's own left edge (full tile at the corner), v rows start on the floor/counter line."""
    bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.verify(); Zv = Vector((0, 0, 1))
    for f in bm.faces:
        n = f.normal
        if abs(n.z) > 0.9: t, b = Vector((1, 0, 0)), Vector((0, 1, 0)); vo = 0.0
        else: t = Zv.cross(n).normalized(); b = n.cross(t).normalized(); vo = v0
        us = [l.vert.co.dot(t) for l in f.loops]
        # snap the face's start to the nearest corner-ish edge (its minimum along t)
        u0 = min(us) if abs(n.z) <= 0.9 else 0.0
        for l in f.loops: l[uvl].uv = (l.vert.co.dot(t) - u0, l.vert.co.dot(b) - vo)
    bm.to_mesh(ob.data); bm.free()
tile_uv(D.objects["SM_Tiles_Bath_Sage"], 0.015, 0.10)
tile_uv(D.objects["SM_Tiles_Kitchen_Cream"], 0.88, 0.12)
bmS = bmesh.new(); ob = D.objects["SM_Floor_BathSlate"]; bmS.from_mesh(ob.data); uvl = bmS.loops.layers.uv.verify()
for f in bmS.faces:
    for l in f.loops: l[uvl].uv = (l.vert.co.x - 0.0, l.vert.co.y + 0.65)   # tiles set out from the gable wall + hall wall
bmS.to_mesh(ob.data); bmS.free()

# ============================ trims & joinery geometry ============================
C_TRIM = D.collections.new("COL_Trims"); sc.collection.children.link(C_TRIM)
def boxes_obj(name, boxes, mat, bev=0.003, seg=1):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.verify()
    for (c, sz, R) in boxes:
        c = Vector(c); sx, sy, sz_ = (v/2 for v in sz); uvoff = Vector((random.uniform(0, 3), random.uniform(0, 3)))
        vs = [bm.verts.new(c + R @ Vector((x*sx, y*sy, z*sz_))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        idx = lambda x, y, z: (x > 0)*4 + (y > 0)*2 + (z > 0)
        for q, ax in (([idx(1,-1,-1), idx(1,1,-1), idx(1,1,1), idx(1,-1,1)], 0), ([idx(-1,-1,-1), idx(-1,-1,1), idx(-1,1,1), idx(-1,1,-1)], 0),
                      ([idx(-1,1,-1), idx(-1,1,1), idx(1,1,1), idx(1,1,-1)], 1), ([idx(-1,-1,-1), idx(1,-1,-1), idx(1,-1,1), idx(-1,-1,1)], 1),
                      ([idx(-1,-1,1), idx(1,-1,1), idx(1,1,1), idx(-1,1,1)], 2), ([idx(-1,-1,-1), idx(-1,1,-1), idx(1,1,-1), idx(1,-1,-1)], 2)):
            f = bm.faces.new([vs[i] for i in q]); others = [a for a in (0, 1, 2) if a != ax]
            ua = 0 if 0 in others else others[0]; va = [a for a in others if a != ua][0]
            for l in f.loops:
                p = R.transposed() @ (l.vert.co - c); l[uvl].uv = (p[ua] + uvoff.x, p[va] + uvoff.y)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); o = D.objects.new(name, me); C_TRIM.objects.link(o); me.materials.append(mat)
    if bev:
        mo = o.modifiers.new("bev", "BEVEL"); mo.width = bev; mo.segments = seg; mo.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=mo.name)
    return o
I3 = Matrix.Identity(3)
def Rx(a, b): a = Vector(a).normalized(); b = Vector(b).normalized(); return Matrix((a, b, a.cross(b))).transposed()
SKH, SKT = 0.10, 0.018      # skirting height / thickness
CW = 0.09                   # door casing width (casings stop skirting)
def run_x(y, inward, x0, x1, gaps=()):
    """skirting along a wall parallel to x; inward = +1/-1 room side in y. Returns boxes."""
    segs = [(x0, x1)]
    for g0, g1 in gaps:
        segs = [s for seg in segs for s in ((seg[0], min(seg[1], g0)), (max(seg[0], g1), seg[1])) if s[1] - s[0] > 0.04]
    return [(((a+b)/2, y + inward*SKT/2, SKH/2), (b - a, SKT, SKH), I3) for a, b in segs]
def run_y(x, inward, y0, y1, gaps=()):
    segs = [(y0, y1)]
    for g0, g1 in gaps:
        segs = [s for seg in segs for s in ((seg[0], min(seg[1], g0)), (max(seg[0], g1), seg[1])) if s[1] - s[0] > 0.04]
    return [((x + inward*SKT/2, (a+b)/2, SKH/2), (b - a, SKT, SKH), Rx((0, 1, 0), (1, 0, 0))) for a, b in segs]
sk = []
dK, dE = (2.95 - 0.4 - CW, 2.95 + 0.4 + CW), (-0.45 - CW, 0.45 + CW)
# salon: x-runs butt into the y-runs' faces
sk += run_y(XP1, 1, -HW, HW, [dE]); sk += run_y(L, -1, -HW, HW)
sk += run_x(HW, -1, XP1 + SKT, L - SKT); sk += run_x(-HW, 1, XP1 + SKT, L - SKT)
# kitchen
sk += run_y(0.0, 1, YH1, HW); sk += run_y(XP0, -1, YH1, HW)
sk += run_x(YH1, 1, SKT, XP0 - SKT, [dK]); sk += run_x(HW, -1, SKT, XP0 - SKT)
# hall
sk += run_x(YH0, -1, 0.0, XP0, [dK]); sk += run_x(-YH0, 1, 0.0, XP0, [dK])
skirt = boxes_obj("SM_Trim_Skirting", sk, MAT["trim"], 0.004, 2)
# corner battens (inside vertical corners, wood rooms) + wall/ceiling battens along gable/partition tops
bt = []; BS = 0.035
def vbat(x, y, sx, sy, ztop): bt.append(((x + sx*BS/2, y + sy*BS/2, (SKH + ztop)/2), (ztop - SKH, BS, BS), Rx((0, 0, 1), (1, 0, 0))))
for (x, y, sx, sy) in ((XP1, HW, 1, -1), (XP1, -HW, 1, 1), (L, HW, -1, -1), (L, -HW, -1, 1),
                       (0, YH1, 1, 1), (0, HW, 1, -1), (XP0, YH1, -1, 1), (XP0, HW, -1, -1),
                       (0, YH0, 1, -1), (0, -YH0, 1, 1)):   # hall/partition corners: entry casing fills them
    vbat(x, y, sx, sy, ceil_z(y + sy*BS) - 0.01)
cb = []
def slope_bat(x, sx, y0, y1):
    """batten under the ceiling line on a gable/partition face (in y-z), from y0 to y1 on one roof side."""
    za, zb = ceil_z(y0) - 0.03, ceil_z(y1) - 0.03
    a = Vector((0, y1 - y0, zb - za)); ln = a.length
    cb.append(((x + sx*0.012, (y0+y1)/2, (za+zb)/2), (ln, 0.06, 0.024), Rx(a, (1, 0, 0))))
for (x, sx) in ((XP1, 1), (L, -1)):
    for s_ in (1, -1):
        slope_bat(x, sx, s_*0.13, s_*(HW - 0.17))
for (x, sx) in ((0.0, 1), (XP0, -1)):
    slope_bat(x, sx, YH1, HW - 0.17); slope_bat(x, sx, -YH1, -(HW - 0.17))
    slope_bat(x, sx, -YH0 + 0.0, -0.13) if False else None
# hall: short slope battens between ridge beam and hall walls (both gable W and partition W faces)
for (x, sx) in ((0.0, 1), (XP0, -1)):
    slope_bat(x, sx, 0.13, YH0); slope_bat(x, sx, -0.13, -YH0)
# hall wall tops meet the sloped ceiling: horizontal battens on both faces
for yf, sy in ((YH1, 1), (YH0, -1), (-YH0, 1), (-YH1, -1)):
    zc = ceil_z(yf) - 0.03
    cb.append(((XP0/2, yf + sy*0.012, zc), (XP0, 0.024, 0.06), I3))
batt = boxes_obj("SM_Trim_Battens", bt + cb, MAT["trim"], 0.004, 1)
# tile bullnose / edge trims (bath) + backsplash trims (kitchen)
TT, TR = 0.012, 0.016
tr = []
def htrim(x0, x1, y0, y1, z):   # horizontal top trim on a tile slab
    tr.append((((x0+x1)/2, (y0+y1)/2, z + TR/2 - 0.002), (abs(x1-x0) or TT + 0.008, abs(y1-y0) or TT + 0.008, TR), I3))
WY0, WY1 = -2.0 - 0.3 - 0.13, -2.0 + 0.3 + 0.13       # bath window sill board span (skip trim there)
htrim(0.004, 0.004, -HW + TT, WY0, 1.0); htrim(0.004, 0.004, WY1, -1.55, 1.0)          # gable W wainscot (around sill)
htrim(0.004, 0.004, -1.55, -YH1 - TT, 2.10)                                              # shower top on gable
htrim(TT, 1.0, -YH1 - 0.004, -YH1 - 0.004, 2.10)                                         # shower top on hall wall
htrim(1.0, 2.95 - 0.4 - CW, -YH1 - 0.004, -YH1 - 0.004, 1.0)
htrim(2.95 + 0.4 + CW, XP0 - TT, -YH1 - 0.004, -YH1 - 0.004, 1.0)
htrim(XP0 - 0.004, XP0 - 0.004, -HW + TT, -YH1 - TT, 1.0)
htrim(TT, XP0 - TT, -HW + 0.004, -HW + 0.004, 1.0)
tr.append(((0.004, -1.55 + 0.002, 1.55), (TT + 0.008, 0.016, 1.10), I3))                 # vertical step edge (gable)
tr.append(((1.0 + 0.002, -YH1 - 0.004, 1.55), (0.016, TT + 0.008, 1.10), I3))             # vertical step edge (hall wall)
bath_trim = boxes_obj("SM_Trim_Tile_Bath", tr, MAT["trim_sage"], 0.006, 3)
tk = [((2.45/2, YH1 + 0.004, 1.62 + TR/2 - 0.002), (2.45, TT + 0.008, TR), I3),
      ((2.45 + 0.002, YH1 + 0.004, (0.88 + 1.62)/2), (0.016, TT + 0.008, 1.62 - 0.88), I3)]
kit_trim = boxes_obj("SM_Trim_Tile_Kitchen", tk, MAT["trim_cream"], 0.006, 3)

# ============================ lighting / camera / window view ============================
O = D.objects
def setE(n, W): O[n].data.energy = W
setE("LGT_Salon_Bounce", 30); setE("LGT_Salon_BeamSpill", 12); setE("LGT_Kitchen_Fill", 28); setE("LGT_Bath_Fill", 18)
setE("LGT_Salon_TableLamp_Shade", 70); setE("LGT_Salon_TableLamp_Uplight", 32); setE("LGT_Salon_ArchitectLamp", 190)
setE("LGT_Bath_Lamp", 60)
for k_, W in (("Salon", 140), ("Kitchen", 45), ("Bath", 35)): setE(f"LGT_{k_}_WindowBlueFill", W)
# kitchen sconce: shaded downlight (ref has a glass shade pointing down) instead of a bare point against the tiles
O.remove(O["LGT_Kitchen_Sconce"]); O.remove(O["LGT_Kitchen_Sconce_Up"])
ld = D.lights.new("LGT_Kitchen_Sconce_Down", "SPOT"); ld.energy = 140; ld.spot_size = math.radians(115); ld.spot_blend = 0.85
ld.shadow_soft_size = 0.07; ld.color = O["LGT_Bath_Lamp"].data.color
lo = D.objects.new(ld.name, ld); D.collections["COL_Lights"].objects.link(lo); lo.location = (1.35, 1.05, 1.80)
lo.rotation_euler = (Vector((1.35, 1.3, 0.9)) - lo.location).to_track_quat("-Z", "Y").to_euler()
lg = D.lights.new("LGT_Kitchen_Sconce_ShadeGlow", "POINT"); lg.energy = 6; lg.shadow_soft_size = 0.08; lg.color = ld.color
lo2 = D.objects.new(lg.name, lg); D.collections["COL_Lights"].objects.link(lo2); lo2.location = (1.35, 1.08, 1.84)
# alpenglow stronger; world: sky seen through glass darker/deeper than the sky used for lighting -> peaks read
setE("LGT_Alpenglow_BackdropOnly", 5.0)
wn = sc.world.node_tree; N = wn.nodes; bg = [n for n in N if n.type == "BACKGROUND"][0]
lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
wn.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); wn.links.new(lp.outputs["Is Transmission Ray"], mx.inputs[1])
mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.45
wn.links.new(mx.outputs[0], mr.inputs["Value"]); wn.links.new(mr.outputs["Result"], bg.inputs["Strength"])
# snowy ground outside: darker, mottled (was a flat bright plane that read as fog)
gm = D.materials["MAT2_Backdrop_SnowGround"]; gnb = NB(gm); gb_ = gnb.N["Principled BSDF"]
gg = gnb.n("ShaderNodeNewGeometry"); gn = gnb.n("ShaderNodeTexNoise", Scale=0.03, Detail=6.0, Roughness=0.65); gnb.l(gg.outputs["Position"], gn.inputs["Vector"])
gnb.l(gnb.mix(gn.outputs["Fac"], (0.10, 0.11, 0.14), (0.30, 0.32, 0.38)), gb_.inputs["Base Color"])
# denser forest belt 80-350 m out (fills the flat snow band seen through the windows)
pine = D.objects["BK_Pines"]; pbm = bmesh.new(); pbm.from_mesh(pine.data)
from mathutils import noise as _nz
for i in range(700):
    side = 1 if i % 2 else -1; d_ = 80 + random.random()**1.5 * 300
    x = (L if side > 0 else 0) + side*d_; y = random.uniform(-1, 1)*(120 + d_*1.4)
    if _nz.noise(Vector((x*0.01, y*0.01, 0))) < -0.25: continue      # clearings
    hgt = random.uniform(9, 19); rr_ = hgt*random.uniform(0.17, 0.22); z0 = -7.0
    for k_ in range(3):
        f_ = k_/3.0; zb = z0 + hgt*(0.18 + f_*0.27); ht = hgt*(0.55 - f_*0.08)
        r = bmesh.ops.create_cone(pbm, cap_ends=True, segments=7, radius1=rr_*(1 - f_*0.3), radius2=0, depth=ht)
        for v in r["verts"]: v.co += Vector((x, y, zb + ht/2))
pbm.to_mesh(pine.data); pbm.free()
# mountains: brighter snow, less haze so silhouettes separate from the sky
mm = D.materials["MAT2_Backdrop_Alpine"]
for n in mm.node_tree.nodes:
    if n.type == "MATH" and n.operation == "DIVIDE" and abs(n.inputs[1].default_value + 5000.0) < 1: n.inputs[1].default_value = -9000.0
    if n.type == "EMISSION": n.inputs["Color"].default_value = (0.035, 0.05, 0.10, 1)
# glass: thin architectural glass, slight green edge tint
gb = D.materials["MAT_Glass_Window"].node_tree.nodes["Principled BSDF"]; gb.inputs["Base Color"].default_value = (0.92, 0.96, 0.94, 1)
try: gb.inputs["Thin Film Thickness"].default_value = 0.0
except Exception: pass
# cameras 24 mm (refs ~24-28 mm look), re-aimed; exposures re-tuned
def cam(name, loc, target, lens, ev=None):
    c = O[name]; c.location = loc; c.data.lens = lens
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ev is not None: c["exposure"] = ev
cam("CAM_Salon_FromEntry", (3.80, -0.15, 1.22), (10.0, 0.35, 1.25), 22, 1.45)
cam("CAM_Kitchen_FromDoor", (3.25, 0.80, 1.32), (0.0, 1.95, 1.05), 22, 1.55)
cam("CAM_Bath_FromDoor", (3.25, -0.80, 1.34), (0.0, -1.60, 1.10), 22, 1.70)
C_CAM = D.collections["COL_Cameras"]
def newcam(name, loc, target, lens, ev):
    cd = D.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 5000
    co = D.objects.new(name, cd); C_CAM.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); co["exposure"] = ev
newcam("CAM_Close_BeamJoint", (9.05, 1.05, 1.15), (10.0, 1.95, 1.62), 30, 1.2)
newcam("CAM_Close_SkirtingCorner", (9.35, -2.85, 0.42), (10.0, -3.5, 0.05), 30, 1.3)
newcam("CAM_Close_DoorKnob", (4.25, -0.30, 1.15), (4.45, 0.42, 0.98), 35, 1.2)
newcam("CAM_Close_TileCorner", (1.05, -2.15, 1.35), (0.02, -1.45, 1.10), 30, 1.5)
newcam("CAM_Close_WindowReveal", (9.05, -0.95, 1.55), (10.0, 0.25, 1.45), 26, 1.1)
newcam("CAM_Close_FloorDistance", (3.95, -2.6, 0.32), (10.0, 1.2, 0.0), 24, 1.1)
# camera white balance ~5200 K (real camera under tungsten + blue hour): keeps warmth, restores blue
vs = sc.view_settings
try: vs.use_white_balance = True; vs.white_balance_temperature = 5200
except Exception as e: print("WB failed", e)
# render: frugal + clean
cy = sc.cycles; cy.samples = 96; cy.adaptive_threshold = 0.02; cy.sample_clamp_indirect = 3.0; cy.blur_glossy = 1.0
OUT = os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_shell_v3.blend")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED V3 OK", OUT, "knobs", len(KNOBS))
