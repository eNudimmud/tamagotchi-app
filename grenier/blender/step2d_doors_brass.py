# STEP 2d: Swiss/alpine ledged-and-braced doors (T&G V-groove boards, 3 ledges + Z braces, clenched nails,
# forged strap hinges on pintles), darker patinated brass (touch zones polished), rig update.  v4 -> v5.
# blender -b work/grenier_shell_v4.blend -P scripts/step2d_doors_brass.py      (GRENIER_OUT overrides output)
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
_c = open(ROOT + "/scripts/step2c_functional.py").read()
_pre = _c.split("# ============================ materials ============================")[0]
_hlp = _c.split("# ============================ geometry helpers (local frame M) ============================")[1].split("# ============================ remove old placeholder")[0]
exec(_pre); exec(_hlp)
random.seed(52)
assert "SM_Door_Entry_Leaf" in O, "run on v4 (after step2c_functional.py)"

# ============================ materials ============================
class _G:   # adapter so sphere_mask()/noiseF() can run on OBJECT coords (masks follow the leaf when it swings)
    def __init__(s, sock): s.outputs = {"Position": sock}
def obj_coords(nb):
    tc = nb.n("ShaderNodeTexCoord"); return _G(tc.outputs["Object"])

def brass(name, touch):
    """Aged brass. base ~(0.55,0.38,0.16) lin; mottled brown patina; dark grime in crevices (AO);
    polished where hands go (touch=True for levers / crémone handles). Roughness ~0.25-0.45."""
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]; g, s = pos_sep(nb); go = obj_coords(nb)
    base = (0.55, 0.38, 0.16); ox = (0.23, 0.155, 0.065); pol = (0.66, 0.47, 0.21); dirt = (0.045, 0.038, 0.026)
    big = noiseF(nb, go, 9.0, 4.0, 0.55); mid = noiseF(nb, go, 38.0, 6.0, 0.6); fine = noiseF(nb, go, 160.0, 4.0, 0.6)
    pat = nb.math("MULTIPLY", nb.math("SUBTRACT", big.outputs["Fac"], 0.38, clamp=True), 2.2, clamp=True)
    pat = nb.math("MULTIPLY", pat, nb.math("ADD", 0.55, nb.math("MULTIPLY", mid.outputs["Fac"], 0.6)), clamp=True)
    pat = nb.math("MULTIPLY", pat, 0.30 if touch else 0.75)
    em = edge_mask(nb, 0.003)
    ao = nb.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.008
    cav = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, ao.outputs["AO"]), 3.0, clamp=True)
    col = nb.mix(pat, base, ox)
    pw = nb.math("MULTIPLY", em, 0.85 if touch else 0.35)
    col = nb.mix(pw, col, pol)
    col = nb.mix(nb.math("MULTIPLY", cav, 0.85), col, dirt)
    r = nb.math("ADD", 0.24 if touch else 0.33, nb.math("MULTIPLY", fine.outputs["Fac"], 0.08))
    r = nb.math("ADD", r, nb.math("MULTIPLY", pat, 0.12))
    r = nb.math("SUBTRACT", r, nb.math("MULTIPLY", pw, 0.10))
    r = nb.math("ADD", r, nb.math("MULTIPLY", cav, 0.30))
    r = nb.math("MINIMUM", nb.math("MAXIMUM", r, 0.22), 0.62)
    nb.l(col, b.inputs["Base Color"]); nb.l(r, b.inputs["Roughness"]); b.inputs["Metallic"].default_value = 1.0
    if "Specular Tint" in b.inputs: b.inputs["Specular Tint"].default_value = (0.80, 0.62, 0.36, 1)   # F82 edge tint: no white grazing sheen
    bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.12; bump.inputs["Distance"].default_value = 0.0003
    nb.l(mid.outputs["Fac"], bump.inputs["Height"]); nb.l(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def forged(name):
    """Blackened hand-forged iron: hammer facets (voronoi bump), waxed black oxide, rubbed bright on arrises, rust in crevices."""
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]; g, s = pos_sep(nb); go = obj_coords(nb)
    vo = nb.n("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 140.0; nb.l(go.outputs["Position"], vo.inputs["Vector"])
    nz = noiseF(nb, go, 60.0, 6.0, 0.6); big = noiseF(nb, go, 7.0, 3.0, 0.5)
    em = edge_mask(nb, 0.0025)
    ao = nb.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.006
    cav = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, ao.outputs["AO"]), 3.0, clamp=True)
    col = nb.mix(nb.math("MULTIPLY", big.outputs["Fac"], 0.5), (0.075, 0.071, 0.066), (0.105, 0.096, 0.085))
    col = nb.mix(nb.math("MULTIPLY", em, 0.7), col, (0.30, 0.29, 0.27))
    rust = nb.math("MULTIPLY", cav, nb.math("MULTIPLY", nb.math("SUBTRACT", nz.outputs["Fac"], 0.45, clamp=True), 4.0, clamp=True))
    col = nb.mix(nb.math("MULTIPLY", rust, 0.8), col, (0.11, 0.050, 0.022))
    r = nb.math("ADD", 0.40, nb.math("MULTIPLY", nz.outputs["Fac"], 0.22))
    r = nb.math("SUBTRACT", r, nb.math("MULTIPLY", em, 0.22)); r = nb.math("ADD", r, nb.math("MULTIPLY", rust, 0.3), clamp=True)
    met = nb.math("ADD", 0.75, nb.math("MULTIPLY", em, 0.45), clamp=True)
    met = nb.math("SUBTRACT", met, nb.math("MULTIPLY", rust, 0.6), clamp=True)
    nb.l(col, b.inputs["Base Color"]); nb.l(r, b.inputs["Roughness"]); nb.l(met, b.inputs["Metallic"])
    bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.0006
    hh = nb.math("ADD", vo.outputs["Distance"], nb.math("MULTIPLY", nz.outputs["Fac"], 0.3))
    nb.l(hh, bump.inputs["Height"]); nb.l(bump.outputs["Normal"], b.inputs["Normal"])
    return m

BRASS_P = brass("MAT5_Metal_BrassPatina", touch=False)
BRASS_T = brass("MAT5_Metal_BrassTouch", touch=True)
IRONF = forged("MAT5_Metal_ForgedIron")
old_b = D.materials.get("MAT4_Metal_BrassAged"); nswap = 0
for ob in O:
    if ob.type != "MESH": continue
    for i, ms in enumerate(ob.material_slots):
        if ms.material == old_b:
            ob.material_slots[i].material = BRASS_T if ob.name.endswith(("_LeverA", "_LeverB", "_CremoneLever")) else BRASS_P; nswap += 1
print("BRASS SWAPPED", nswap)

# ---- door board wood: rough-sawn spruce/larch look, per-board tint from a colour attribute, wear masks in OBJECT space ----
KNOBS = []
WOOD = grain_mat("MAT5_Wood_DoorBoards", "rough_wood", 0.9, (0.98, 0.78, 0.60), "joinery", nstr=1.1, sat=0.95)
LEVERS_OBJ = []   # filled below (rest-pose lever pivots = object coords, since leaf matrix_world is identity)

def finish_wood(m, levers):
    nb = NB(m); b = nb.N["Principled BSDF"]
    lc = b.inputs["Base Color"].links[0].from_socket; lr = b.inputs["Roughness"].links[0].from_socket
    at = nb.n("ShaderNodeAttribute"); at.attribute_type = "GEOMETRY"; at.attribute_name = "board_var"
    col = nb.mix(1.0, lc, at.outputs["Color"], "MULTIPLY")
    go = obj_coords(nb); so = nb.n("ShaderNodeSeparateXYZ"); nb.l(go.outputs["Position"], so.inputs[0])
    brk = noiseF(nb, go, 18.0, 5.0, 0.65)
    # hand zone around the levers: darker greasy patina, a bit glossier
    touch = sphere_mask(nb, go, levers, 0.20, 1.4)
    touch = nb.math("MULTIPLY", touch, nb.math("ADD", 0.55, nb.math("MULTIPLY", brk.outputs["Fac"], 0.7)), clamp=True)
    col = nb.mix(nb.math("MULTIPLY", touch, 0.75), col, nb.mix(1.0, col, (0.52, 0.43, 0.35), "MULTIPLY"))
    r = nb.math("SUBTRACT", lr, nb.math("MULTIPLY", touch, 0.25), clamp=True)
    # bottom edge: kicked / mopped -> scuffed grey-brown, rougher, up to ~12 cm
    bot = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", nb.math("SUBTRACT", so.outputs["Z"], 0.006), 0.12), clamp=True)
    bot = nb.math("MULTIPLY", nb.math("POWER", bot, 1.6), nb.math("ADD", 0.35, nb.math("MULTIPLY", brk.outputs["Fac"], 0.9)), clamp=True)
    col = nb.mix(nb.math("MULTIPLY", bot, 0.7), col, nb.mix(1.0, col, (0.62, 0.56, 0.50), "MULTIPLY"))
    r = nb.math("ADD", r, nb.math("MULTIPLY", bot, 0.15), clamp=True)
    nb.l(col, b.inputs["Base Color"]); nb.l(r, b.inputs["Roughness"])

# ============================ DOORS ============================
L_, HW_, XP0, XP1, YH0, YH1 = 10.0, 3.5, 3.6, 3.72, 0.55, 0.65
DOORS = {"Entry": dict(org=Vector((XP1, 0.0, 0)), n=Vector((1, 0, 0)), a=Vector((0, 1, 0)), th=0.12, w=0.90, h=2.05, open=92),
         "Kitchen": dict(org=Vector((2.95, YH1, 0)), n=Vector((0, 1, 0)), a=Vector((1, 0, 0)), th=0.10, w=0.80, h=2.00, open=95),
         "Bath": dict(org=Vector((2.95, -YH1, 0)), n=Vector((0, -1, 0)), a=Vector((1, 0, 0)), th=0.10, w=0.80, h=2.00, open=95),
         "Stairs": dict(org=Vector((0.0, 0.0, 0)), n=Vector((1, 0, 0)), a=Vector((0, 1, 0)), th=0.20, w=0.80, h=2.00, open=0)}
LT_, BT_ = 0.024, 0.021            # ledge / brace thickness (proud of the A face)
RIG = {}; STATS = {}
for key, d in DOORS.items():
    org, n, a, w, h = d["org"], d["n"], d["a"], d["w"], d["h"]; jt, lt = 0.035, 0.042; lw = w - 2*jt - 0.006; lh = h - jt - 0.012
    hinge = org + a*(w/2 - jt) + Z*0.006; ang = math.radians(d["open"])
    ln = ((-a)*math.cos(ang) + n*math.sin(ang)).normalized(); thk = Z.cross(ln)
    tc = lt/2 if d["open"] else (-n*(lt/2 + 0.03)).dot(thk)
    t0, t1 = tc - lt/2, tc + lt/2
    ML = frameM(hinge, ln, thk)                       # local (l, t, z)
    he = O[f"EMPTY_Door_{key}_Hinge"]; leaf = O[f"SM_Door_{key}_Leaf"]
    assert (he.matrix_world.translation - hinge).length < 1e-4 and (leaf.matrix_world.translation).length < 1e-5
    zl = 1.024; bs = lw - 0.060
    levers_w = [tuple(O[f"EMPTY_Door_{key}_Lever{f}"].matrix_world.translation) for f in "AB"]
    LEVERS_OBJ += levers_w
    # ---------- boards (T&G, V-groove chamfers both faces), ledges, braces ----------
    bm = bmesh.new(); cl = bm.loops.layers.float_color.new("board_var")
    def tag(before, rgb):
        new = [f for f in bm.faces if f not in before]
        for f in new:
            for lo in f.loops: lo[cl] = (*rgb, 1.0)
    def var():
        v = random.uniform(0.86, 1.12); hue = random.uniform(-0.04, 0.04)
        return (v*(1 + hue), v, v*(1 - hue*1.5))
    nbd = max(5, round(lw/0.135)); ws = [random.uniform(0.92, 1.08) for _ in range(nbd)]; sw = sum(ws); ws = [x*lw/sw for x in ws]
    edges = [0.0]
    for x in ws: edges.append(edges[-1] + x)
    c = 0.0035; boards = []
    for i in range(nbd):
        la, lb = edges[i], edges[i+1]
        ga = 0.0 if i == 0 else random.uniform(0.0002, 0.0009); gb = 0.0 if i == nbd-1 else random.uniform(0.0002, 0.0009)
        la += ga/2; lb -= gb/2
        before = set(bm.faces)
        prism(bm, [(la+c, t0), (lb-c, t0), (lb, t0+c), (lb, t1-c), (lb-c, t1), (la+c, t1), (la, t1-c), (la, t0+c)], 0.0, lh, ML, "z")
        tag(before, var()); boards.append(((la+lb)/2, la, lb))
    for i in range(1, nbd):           # tongues hide the joint gaps (no see-through), buried mid-thickness
        e_ = edges[i]; before = set(bm.faces)
        box(bm, (e_-0.007, e_+0.007), (t0+0.015, t1-0.015), (0.004, lh-0.004), ML); tag(before, (0.8, 0.8, 0.8))
    lf, lo_ = (t1, 1) if d["open"] else (t0, -1)        # ledge face: A for swinging doors, B for the closed stairs door (its straps sit on A)
    def TR(x0, x1): u, v = lf + x0*lo_, lf + x1*lo_; return (min(u, v), max(u, v))
    zb = (0.12, 0.27); zm = (0.62, 0.77); zt = (lh-0.30, lh-0.15); e0, e1 = 0.030, lw - 0.030; cc = 0.005
    for z0_, z1_ in (zb, zm, zt):
        before = set(bm.faces)
        prism(bm, [(lf-0.001*lo_, z0_), (lf-0.001*lo_, z1_), (lf+(LT_-cc)*lo_, z1_), (lf+LT_*lo_, z1_-cc), (lf+LT_*lo_, z0_+cc), (lf+(LT_-cc)*lo_, z0_)][::lo_], e0, e1, ML, "x")
        tag(before, var())
    bw = 0.10; braces = []
    for (za, zb_) in ((zb[1], zm[0]), (zm[1], zt[0])):
        run = (e1 - e0); th_ = math.atan2(zb_ - za, run*0.85); wh = bw/math.sin(th_)
        ov = 0.004       # bury the brace ends 4 mm into the ledges (no coplanar contact)
        poly = [(e0, za-ov), (e0+wh, za-ov), (e1, zb_+ov), (e1-wh, zb_+ov)]
        before = set(bm.faces); prism(bm, poly, *TR(-0.001, BT_), ML, "y"); tag(before, var())
        braces.append(((e0 + wh/2, za), (e1 - wh/2, zb_)))
    me = D.meshes.new(f"SM_Door_{key}_Leaf_v5"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    old = leaf.data; leaf.data = me; me.materials.clear(); me.materials.append(WOOD)
    if old.users == 0: D.meshes.remove(old)
    activate(leaf); md = leaf.modifiers.new("bev", "BEVEL"); md.width = 0.0018; md.segments = 1
    md.limit_method = "ANGLE"; md.angle_limit = math.radians(50); bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    uv_longest(leaf)
    # per-board UV offsets so neighbouring boards never show the same grain
    bm = bmesh.new(); bm.from_mesh(leaf.data); uvl = bm.loops.layers.uv.active; cl = bm.loops.layers.float_color["board_var"]
    offs = {}
    for f in bm.faces:
        k_ = round(f.loops[0][cl][0], 4); o_ = offs.setdefault(k_, Vector((random.uniform(0, 3), random.uniform(0, 3))))
        for lo in f.loops: lo[uvl].uv += o_
    bm.to_mesh(leaf.data); bm.free()
    # ---------- clenched nails: rose heads on the B face, clenched tips on the ledge/brace face ----------
    sface = t0 if d["open"] else t1; sout = -1 if d["open"] else 1        # strap face = the face on the hinge-axis plane
    nface = t0 if d["open"] else t1; nout = sout                            # nail heads on the same (board) face
    nm = bmesh.new()
    SL = 0.52                                                               # strap length
    zs_list = ((zb[0]+zb[1])/2, (zt[0]+zt[1])/2)
    def head(l, z, r=0.0045):
        bmesh.ops.create_uvsphere(nm, u_segments=6, v_segments=4, radius=r,
            matrix=ML @ Matrix.Translation((l, nface, z)) @ Matrix.Diagonal((1, 0.42, 1, 1)))
    def clench(l, z, x):   # x = proud height of the ledge/brace the tip is bent over
        box(nm, (l-0.007, l+0.005), TR(x - 0.0006, x + 0.0016), (z-0.0013, z+0.0013), ML)
    nails = 0
    for (lc_, la, lb) in boards:
        for (z0_, z1_) in (zb, zm, zt):
            zc = (z0_ + z1_)/2
            if (z0_, z1_) != zm and la < SL + 0.02: continue                  # strap bolts instead of nails there
            for dz in (-0.035, 0.035):
                head(lc_ + random.uniform(-0.012, 0.012), zc + dz + random.uniform(-0.006, 0.006)); nails += 1
                clench(lc_, zc + dz, LT_)
        for (p0, p1) in braces:
            if not (p0[0] - 0.05 < lc_ < p1[0] + 0.05): continue
            zc = p0[1] + (p1[1] - p0[1]) * (lc_ - p0[0]) / (p1[0] - p0[0])
            head(lc_ + random.uniform(-0.01, 0.01), zc); nails += 1; clench(lc_, zc, BT_)
    # ---------- forged strap hinges (leaf half) ----------
    sbm = bmesh.new()
    for zs in zs_list:
        pts = []; hw0, hw1, R = 0.026, 0.012, 0.020
        for i in range(9): u = i/8; pts.append((u*(SL - 0.015), zs + hw0 + (hw1 - hw0)*u))
        for i in range(1, 12):
            aa = math.radians(110 - 220*i/12); pts.append((SL + R*math.cos(aa) - 0.004, zs + R*math.sin(aa)))
        for i in range(8, -1, -1): u = i/8; pts.append((u*(SL - 0.015), zs - hw0 - (hw1 - hw0)*u))
        st0, st1 = (sface - 0.0005*sout, sface + 0.006*sout); prism(sbm, pts, min(st0, st1), max(st0, st1), ML, "y")
        cyl(sbm, (0, 0, zs - hw0), (0, 0, zs + hw0), 0.0115, ML, 20)          # forged eye round the pintle (hinge axis)
        if abs(sface) > 0.004:                                               # cranked neck when the face is off the axis (stairs)
            box(sbm, (-0.003, 0.012), (min(-0.0015*sout, sface), max(-0.0015*sout, sface)), (zs - hw0, zs + hw0), ML)
        for lb_ in (0.09, 0.21, 0.33, 0.45):
            if lb_ > SL - 0.03: continue
            bmesh.ops.create_uvsphere(sbm, u_segments=10, v_segments=5, radius=0.0062,
                matrix=ML @ Matrix.Translation((lb_, sface + 0.006*sout, zs)) @ Matrix.Diagonal((1, 0.5, 1, 1)))
            box(nm, (lb_-0.006, lb_+0.006), TR(LT_ - 0.0005, LT_ + 0.004), (zs-0.006, zs+0.006), ML)   # square nut on the ledge
    for nmn, bm_ in ((f"SM_Door_{key}_StrapHinges", sbm), (f"SM_Door_{key}_Nails", nm)):
        if nmn in O: O.remove(O[nmn], do_unlink=True)
        ob = mk(bm_, nmn, [IRONF], bevel_w=0.0006 if "Strap" in nmn else 0.0, smooth_angle=40, uv=False); set_parent(ob, he)
    # ---------- pintles on the frame (static) ----------
    for nmn in (f"SM_Door_{key}_HingesLeaf", f"SM_Door_{key}_HingesFrame", f"SM_Door_{key}_Pintles"):
        if nmn in O: O.remove(O[nmn], do_unlink=True)
    pb = bmesh.new(); Mw = Matrix.Translation(hinge); dvec = (a - n).normalized()
    for zs in zs_list:
        cyl(pb, (0, 0, zs - 0.040), (0, 0, zs + 0.027), 0.0068, Mw, 16)                 # pin through the eye
        sph(pb, (0, 0, zs + 0.027), 0.0068, Mw, 12)
        cyl(pb, (0, 0, zs - 0.042), (0, 0, zs - 0.0235), 0.0118, Mw, 16)                # shoulder the eye rides on
        p0 = dvec*0.004 + Z*(zs - 0.033); p1 = dvec*0.075 + Z*(zs - 0.033)
        bmesh.ops.create_cone(pb, cap_ends=True, segments=4, radius1=0.0075, radius2=0.0035, depth=0.071,
            matrix=Mw @ Matrix.Translation((p0 + p1)/2) @ (p1 - p0).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4())  # spike driven into the jamb
    mk(pb, f"SM_Door_{key}_Pintles", [IRONF], smooth_angle=40, uv=False)
    # ---------- rig props ----------
    s_ = 1 if Z.cross(-a).dot(n) > 0 else -1
    he["rotate_axis"] = "world Z"; he["rest_open_deg"] = float(d["open"]); he["open_sign"] = s_
    he["closed_deg_offset"] = -d["open"] * s_   # fixed sign vs v4 (v4 assumed +1 for all doors)
    RIG[key] = dict(hinge_empty=he.name, hinge=list(hinge), axis="world Z", rest_open_deg=d["open"], open_sign=s_,
                    closed_deg_offset=-d["open"]*s_, note="rotation_euler.z += radians(target_deg - rest_open_deg) * open_sign",
                    leaf_children=sorted(c.name for c in he.children),
                    levers=[dict(empty=f"EMPTY_Door_{key}_Lever{f}", mesh=f"SM_Door_{key}_Lever{f}", axis="local Y",
                                 press_deg=O[f"EMPTY_Door_{key}_Lever{f}"]["press_deg"]) for f in "AB"],
                    static=[f"SM_Door_{key}", f"SM_Door_{key}_Strike", f"SM_Door_{key}_Pintles"],
                    leaf=dict(width=lw, height=lh, board_t=lt, ledge_t=LT_, brace_t=BT_, boards=nbd, ledges_z=[zb, zm, zt],
                              braces_from_hinge_bottom_to_latch_top=True, strap_len=SL, straps_z=list(zs_list), nails=nails))
    STATS[key] = dict(boards=nbd, nails=nails)
    print("DOOR", key, STATS[key], "open_sign", s_)

finish_wood(WOOD, LEVERS_OBJ)

# ============================ close-up cameras for step 2d ============================
C_CAM = D.collections["COL_Cameras"]
def newcam(name, loc, target, lens, ev, wb=None):
    if name in O: O.remove(O[name], do_unlink=True)
    cd = D.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 5000
    co = D.objects.new(name, cd); C_CAM.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); co["exposure"] = ev
    if wb: co["wb"] = wb
E = DOORS["Entry"]; hE = O["EMPTY_Door_Entry_Hinge"].matrix_world.translation
lnE = ((-E["a"])*math.cos(math.radians(92)) + E["n"]*math.sin(math.radians(92))).normalized(); thE = Z.cross(lnE)
mid = hE + lnE*0.41 + Z*1.0
newcam("CAM_Close_DoorFaceA", tuple(mid + thE*1.85 + lnE*0.62), tuple(mid + lnE*0.05), 20, 1.5)
newcam("CAM_Close_DoorFaceB", tuple(mid - thE*1.85 + lnE*0.62), tuple(mid + lnE*0.05), 20, 1.7)
newcam("CAM_Close_StrapHinge", tuple(hE + Z*0.50 + lnE*0.34 - thE*0.62), tuple(hE + lnE*0.25 + Z*0.18), 30, 2.2)
newcam("CAM_Close_Cremone", (0.34, 1.36, 1.47), (0.0, 1.62, 1.40), 40, 1.9, 4300)
newcam("CAM_Close_Door60", (2.25, -0.48, 1.75), (3.00, 1.05, 0.85), 18, 1.9)

OUT = os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_shell_v5.blend")
rig = json.load(open(ROOT + "/docs/rig_openings_v4.json")); rig["doors"] = RIG
rig["materials"] = dict(brass_plates_hinges="MAT5_Metal_BrassPatina", brass_touch="MAT5_Metal_BrassTouch", forged_iron="MAT5_Metal_ForgedIron", door_wood="MAT5_Wood_DoorBoards")
json.dump(rig, open(ROOT + "/docs/rig_openings_v5.json", "w"), indent=1)
for m in list(D.materials):
    if m.users == 0: D.materials.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED V5 OK", OUT, STATS)
