# STEP 2c: functional chalet casement windows, real lever door handles + hinges/locks, ceiling light-bug fix,
# photographic CC0 mountain backplates, kitchen/bath colour, natural limescale.  v3 -> v4.
# blender -b work/grenier_shell_v3.blend -P scripts/step2c_functional.py
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
sc = bpy.context.scene; D = bpy.data; O = D.objects; random.seed(31)
exec(open(ROOT + "/scripts/step2_lighting.py").read().split("# ======================= materials")[0].split("# ======================= helpers =======================")[1])
KNOBS = []
_b = open(ROOT + "/scripts/step2b_realism.py").read()
blk = _b.split("# ============================ shader building blocks ============================")[1].split("# ============================ materials v3")[0]
old_lime = '''        st = nb.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (30.0, 30.0, 2.0); nb.l(g.outputs["Position"], st.inputs["Vector"])
        sn = nb.n("ShaderNodeTexNoise", Scale=1.0, Detail=5.0); nb.l(st.outputs["Vector"], sn.inputs["Vector"])
        lime = nb.math("MULTIPLY", shower, nb.math("MULTIPLY", nb.math("SUBTRACT", sn.outputs["Fac"], 0.5, clamp=True), 2.2, clamp=True))'''
new_lime = '''        # natural limescale: wavy drip runs of random length/width broken up by noise, splash spots, heavier low down
        st = nb.n("ShaderNodeMapping"); st.inputs["Scale"].default_value = (9.0, 9.0, 1.1); nb.l(g.outputs["Position"], st.inputs["Vector"])
        wob = nb.n("ShaderNodeTexNoise", Scale=3.0, Detail=3.0); nb.l(g.outputs["Position"], wob.inputs["Vector"])
        st2 = nb.n("ShaderNodeVectorMath"); st2.operation = "MULTIPLY_ADD"; nb.l(wob.outputs["Color"], st2.inputs[0])
        st2.inputs[1].default_value = (0.9, 0.9, 0.2); nb.l(st.outputs["Vector"], st2.inputs[2])
        sn = nb.n("ShaderNodeTexNoise", Scale=1.0, Detail=9.0, Roughness=0.7, Distortion=0.5); nb.l(st2.outputs[0], sn.inputs["Vector"])
        runs = nb.math("MULTIPLY", nb.math("SUBTRACT", sn.outputs["Fac"], 0.55, clamp=True), 6.0, clamp=True)
        brk = nb.n("ShaderNodeTexNoise", Scale=5.0, Detail=5.0, Roughness=0.6); nb.l(g.outputs["Position"], brk.inputs["Vector"])
        runs = nb.math("MULTIPLY", runs, nb.math("MULTIPLY", nb.math("SUBTRACT", brk.outputs["Fac"], 0.45, clamp=True), 5.0, clamp=True))
        sp = nb.n("ShaderNodeTexVoronoi"); sp.inputs["Scale"].default_value = 70.0; sp.inputs["Randomness"].default_value = 1.0
        nb.l(g.outputs["Position"], sp.inputs["Vector"])
        spm = nb.n("ShaderNodeTexNoise", Scale=4.0, Detail=2.0); nb.l(g.outputs["Position"], spm.inputs["Vector"])
        spots = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", sp.outputs["Distance"], 0.22), clamp=True),
                        nb.math("MULTIPLY", nb.math("SUBTRACT", spm.outputs["Fac"], 0.55, clamp=True), 6.0, clamp=True))
        lowz = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", s.outputs["Z"], 2.4), clamp=True)
        lime = nb.math("MULTIPLY", nb.math("MULTIPLY", shower, nb.math("MAXIMUM", runs, nb.math("MULTIPLY", spots, 0.7))), nb.math("ADD", 0.35, lowz))'''
assert old_lime in blk; exec(blk.replace(old_lime, new_lime))

Z = Vector((0, 0, 1)); I3 = Matrix.Identity(4)
C_OPEN = D.collections["COL_Openings"]
# ============================ materials ============================
def metal(name, base, rough, patina, polish, paint=False):
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]; g, s = pos_sep(nb)
    nz = noiseF(nb, g, 45.0, 6.0, 0.6); big = noiseF(nb, g, 6.0, 3.0, 0.5)
    em = edge_mask(nb, 0.003)
    ao = nb.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = 0.010
    cav = nb.math("SUBTRACT", 1.0, ao.outputs["AO"])
    col = nb.mix(nb.math("MULTIPLY", big.outputs["Fac"], 0.6), base, tuple(c*0.65 for c in base))
    col = nb.mix(nb.math("MULTIPLY", cav, 2.5), col, patina)
    col = nb.mix(nb.math("MULTIPLY", em, 0.5), col, polish)
    r = nb.math("ADD", rough, nb.math("MULTIPLY", nz.outputs["Fac"], 0.18))
    r = nb.math("SUBTRACT", r, nb.math("MULTIPLY", em, 0.18)); r = nb.math("ADD", r, nb.math("MULTIPLY", cav, 0.35), clamp=True)
    nb.l(col, b.inputs["Base Color"]); nb.l(r, b.inputs["Roughness"])
    if paint: nb.l(nb.math("MULTIPLY", em, 0.9), b.inputs["Metallic"])
    else: b.inputs["Metallic"].default_value = 1.0
    bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15; bump.inputs["Distance"].default_value = 0.0004
    nb.l(nz.outputs["Fac"], bump.inputs["Height"]); nb.l(bump.outputs["Normal"], b.inputs["Normal"])
    return m
def plain(name, col, rough, metal_=0.0):
    m = fresh(name); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal_; return m
BRASS = metal("MAT4_Metal_BrassAged", (0.40, 0.28, 0.11), 0.34, (0.06, 0.055, 0.035), (0.62, 0.45, 0.22))
IRON = metal("MAT4_Metal_IronBlack", (0.030, 0.028, 0.027), 0.48, (0.07, 0.04, 0.025), (0.30, 0.29, 0.27), paint=True)
SPACER = plain("MAT4_GlazingSpacer", (0.035, 0.035, 0.037), 0.45, 0.4)
DARK = plain("MAT4_Recess_Dark", (0.008, 0.007, 0.007), 0.7)
JOIN = D.materials["MAT3_Wood_Joinery"]; GLASS = D.materials["MAT_Glass_Window"]
gb_ = GLASS.node_tree.nodes["Principled BSDF"]; gb_.inputs["Roughness"].default_value = 0.0
gb_.inputs["Base Color"].default_value = (0.90, 0.95, 0.93, 1); gb_.inputs["IOR"].default_value = 1.52

# ============================ geometry helpers (local frame M) ============================
def V(M, p): return M @ Vector(p)
def ring(bm, rect, prof, M):
    x0, x1, z0, z1 = rect; loops = []
    for s, y in prof:
        loops.append([bm.verts.new(V(M, p)) for p in ((x0+s, y, z0+s), (x1-s, y, z0+s), (x1-s, y, z1-s), (x0+s, y, z1-s))])
    n = len(loops)
    for i in range(n):
        A, B = loops[i], loops[(i+1) % n]
        for j in range(4): bm.faces.new((A[j], A[(j+1) % 4], B[(j+1) % 4], B[j]))
def prism(bm, prof, a0, a1, M, axis="x"):
    """prof: 2D polygon in the two other axes; axis x: prof=(y,z); axis z: prof=(x,y); axis y: prof=(x,z)"""
    def P(u, v, a): return {"x": (a, u, v), "z": (u, v, a), "y": (u, a, v)}[axis]
    A = [bm.verts.new(V(M, P(u, v, a0))) for u, v in prof]; B = [bm.verts.new(V(M, P(u, v, a1))) for u, v in prof]
    n = len(prof)
    for i in range(n): bm.faces.new((A[i], A[(i+1) % n], B[(i+1) % n], B[i]))
    bm.faces.new(A[::-1]); bm.faces.new(B)
def box(bm, x, y, z, M): prism(bm, [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z[0], z[1], M, "z")
def rrect(w, h, r, cx=0.0, cz=0.0, seg=4):
    pts = []
    for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        c = (cx + sx*(w/2 - r), cz + sz*(h/2 - r))
        for i in range(seg + 1):
            a = math.radians(a0 + 90*i/seg); pts.append((c[0] + r*math.cos(a), c[1] + r*math.sin(a)))
    return pts
def cyl(bm, p0, p1, r, M, seg=16):
    a, b = V(M, p0), V(M, p1); d = b - a
    q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length, matrix=Matrix.Translation((a+b)/2) @ q)
def sph(bm, p, r, M, seg=12):
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg//2), radius=r, matrix=Matrix.Translation(V(M, p)))
def tube_into(bm, pts, r, M):
    cu = D.curves.new("tmp_tube", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3
    cu.use_fill_caps = True; cu.resolution_u = 10
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = V(M, p); bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = D.objects.new("tmp_tube", cu); sc.collection.objects.link(ob)
    me = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    D.objects.remove(ob); D.curves.remove(cu)
    t = bmesh.new(); t.from_mesh(me); bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-6); t.to_mesh(me); t.free()   # weld caps to tube
    bm.from_mesh(me); D.meshes.remove(me)
def uv_longest(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.verify(); ro = Vector((random.uniform(0, 2), random.uniform(0, 2)))
    for f in bm.faces:
        e = max(f.edges, key=lambda e: e.calc_length()); t = (e.verts[1].co - e.verts[0].co).normalized()
        b = f.normal.cross(t).normalized()
        for l in f.loops: l[uvl].uv = (l.vert.co.dot(t) + ro.x, l.vert.co.dot(b) + ro.y)
    bm.to_mesh(ob.data); bm.free()
def activate(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
def mk(bm, name, mats, coll=C_OPEN, bevel_w=0.0, smooth_angle=None, uv=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = D.objects.new(name, me); coll.objects.link(ob)
    for m in mats: me.materials.append(m)
    if bevel_w > 0:
        activate(ob); md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel_w; md.segments = 1
        md.limit_method = "ANGLE"; md.angle_limit = math.radians(35); bpy.ops.object.modifier_apply(modifier=md.name)
    if smooth_angle is not None:
        activate(ob); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
    if uv: uv_longest(ob)
    return ob
def empty(name, mw, parent=None, size=0.05):
    e = D.objects.new(name, None); e.empty_display_type = "ARROWS"; e.empty_display_size = size; C_OPEN.objects.link(e)
    e.matrix_world = mw
    if parent is not None: set_parent(e, parent)
    return e
def set_parent(ob, par):
    mw = ob.matrix_world.copy(); ob.parent = par; ob.matrix_parent_inverse = par.matrix_world.inverted(); ob.matrix_world = mw
def bool_cut(ob, cutter_bm, mat):
    cme = D.meshes.new("cut"); bmesh.ops.recalc_face_normals(cutter_bm, faces=cutter_bm.faces); cutter_bm.to_mesh(cme); cutter_bm.free()
    co = D.objects.new("cutter_tmp", cme); sc.collection.objects.link(co); cme.materials.append(mat)
    activate(ob); md = ob.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.solver = "EXACT"; md.object = co
    md.material_mode = "TRANSFER"; md.use_self = True; md.use_hole_tolerant = True; bpy.ops.object.modifier_apply(modifier=md.name)
    D.objects.remove(co); D.meshes.remove(cme)
def frameM(origin, X, Y):
    Zc = X.cross(Y); M = Matrix((X, Y, Zc)).transposed().to_4x4(); M.translation = origin; return M

# ============================ remove old placeholder windows / knobs / rods ============================
for o in list(O):
    if o.name.startswith(("SM_Window_", "SM_Glass_", "SM_DoorKnobs_", "SM_CurtainRod_")): O.remove(o, do_unlink=True)
EXCL = D.collections["COL_LampExclGlass"]

# ============================ FUNCTIONAL WINDOWS ============================
WINS = {
  "Salon":   dict(org=Vector((10.0, 0.10, 0)), n=Vector((-1, 0, 0)), w=1.50, z0=0.86, h=1.30, sashes=2, vbar=False, rl=2.10, rz=2.30),
  "Kitchen": dict(org=Vector((0.0, 1.60, 0)),  n=Vector((1, 0, 0)),  w=0.80, z0=0.95, h=0.80, sashes=2, vbar=False, rl=1.10, rz=1.90),
  "Bath":    dict(org=Vector((0.0, -2.00, 0)), n=Vector((1, 0, 0)),  w=0.60, z0=1.00, h=0.62, sashes=1, vbar=True,  rl=0.90, rz=1.76),
}
P_ = 0.068   # sash face width (sash section 68 x 56 mm)
FR = [(0, 0.075), (0.044, 0.075), (0.044, 0.097), (0.058, 0.097), (0.058, 0.137), (0.052, 0.143), (0, 0.143)]          # dormant 58 x 68
SP = [(0, 0.041), (0.002, 0.039), (P_-0.010, 0.039), (P_, 0.049), (P_, 0.069), (P_-0.013, 0.069), (P_-0.013, 0.089),
      (P_-0.005, 0.089), (P_-0.013, 0.095), (0.014, 0.095), (0.014, 0.073), (0, 0.073)]                                     # ouvrant
WININFO = {}
for key, o in WINS.items():
    Y = -o["n"]; X = Y.cross(Z); M = frameM(o["org"], X, Y)
    w, z0, h = o["w"], o["z0"], o["h"]; zt = z0 + 0.028; zf = zt; ztop = z0 + h - 0.001; xh = w/2 - 0.001
    e = 0.13; cw, ct = 0.09, 0.025
    # --- interior: sill board (tablette) sits ON the opening floor (no coplanar faces with the wall cut), casing, apron, linings ---
    bm = bmesh.new()
    prism(bm, [(-w/2, 0.075), (w/2, 0.075), (w/2, 0), (w/2+e, 0), (w/2+e, -0.035), (-w/2-e, -0.035), (-w/2-e, 0), (-w/2, 0)], zt-0.028, zt, M, "z")
    for s in (-1, 1):
        box(bm, sorted((s*w/2, s*(w/2+cw))), (-ct, 0), (zt, z0+h), M)
        box(bm, sorted((s*(w/2-0.015), s*w/2)), (0, 0.075), (zt, z0+h-0.015), M)
    box(bm, (-w/2-cw, w/2+cw), (-ct, 0), (z0+h, z0+h+cw), M)
    box(bm, (-w/2, w/2), (0, 0.075), (z0+h-0.015, z0+h), M)
    if key != "Bath": box(bm, (-w/2-cw+0.02, w/2+cw-0.02), (-0.02, 0), (zt-0.028-0.075, zt-0.028), M)
    mk(bm, f"SM_Win_{key}_Casing", [JOIN], bevel_w=0.0015)
    # --- dormant (outer frame with rebate) + sloped exterior sill with drip groove ---
    bm = bmesh.new(); ring(bm, (-xh, xh, zf, ztop), FR, M)
    prism(bm, [(0.075, zf), (0.143, zf), (0.245, z0+0.003), (0.245, z0-0.020), (0.236, z0-0.020), (0.236, z0-0.015),
               (0.230, z0-0.015), (0.230, z0-0.020), (0.200, z0-0.020), (0.200, z0), (0.075, z0)], -xh, xh, M, "x")   # sloped appui + drip groove
    frame = mk(bm, f"SM_Win_{key}_Frame", [JOIN], bevel_w=0.0012)
    # --- sashes ---
    z0s, z1s = zf + 0.032, z0 + h - 0.032
    if o["sashes"] == 2: rects = {"L": (-(w/2-0.032), -0.001), "R": (0.001, w/2-0.032)}
    else: rects = {"L": (-(w/2-0.032), w/2-0.032)}
    main = "R" if o["sashes"] == 2 else "L"
    fbm = bmesh.new()   # frame hardware (fixed hinge halves, keepers)
    nh = 3 if h > 1.0 else 2
    info = {}
    for sid, (x0, x1) in rects.items():
        hinge_left = (sid == "L"); xp = x0 - 0.004 if hinge_left else x1 + 0.004; sg = 1 if hinge_left else -1
        piv = V(M, (xp, 0.035, (z0s+z1s)/2))
        he = empty(f"EMPTY_Win_{key}_Hinge{sid}", Matrix.Translation(piv))
        bm = bmesh.new(); ring(bm, (x0, x1, z0s, z1s), SP, M)
        zc = (z0s + z1s)/2
        # glazing bars (petits bois) room side + outside, coped into the moulding
        prism(bm, [(0.069, zc-0.013), (0.049, zc-0.013), (0.039, zc-0.005), (0.039, zc+0.005), (0.049, zc+0.013), (0.069, zc+0.013)],
              x0+P_-0.010, x1-P_+0.010, M, "x")
        prism(bm, [(0.089, zc-0.011), (0.095, zc-0.008), (0.095, zc+0.008), (0.089, zc+0.011)], x0+P_-0.013, x1-P_+0.013, M, "x")
        xc = (x0 + x1)/2
        if o["vbar"]:
            prism(bm, [(xc-0.013, 0.069), (xc-0.013, 0.049), (xc-0.005, 0.039), (xc+0.005, 0.039), (xc+0.013, 0.049), (xc+0.013, 0.069)],
                  z0s+P_-0.010, z1s-P_+0.010, M, "z")
            prism(bm, [(xc-0.011, 0.089), (xc+0.011, 0.089), (xc+0.008, 0.095), (xc-0.008, 0.095)], z0s+P_-0.013, z1s-P_+0.013, M, "z")
        # weather drip rail (jet d'eau) on the bottom rail, outside
        prism(bm, [(0.095, zf+0.062), (0.128, zf+0.062), (0.128, zf+0.068), (0.104, zf+0.094), (0.095, zf+0.094)], x0+0.014, x1-0.014, M, "x")
        if sid == main and o["sashes"] == 2:   # meeting stile cover strips (battements) room side + outside
            box(bm, (-0.020, 0.028), (0.029, 0.039), (z0s, z1s), M)
            box(bm, (-0.016, 0.030), (0.095, 0.103), (zf+0.096, z1s-0.014), M)
        sash = mk(bm, f"SM_Win_{key}_Sash{sid}", [JOIN], bevel_w=0.0012)
        # double glazing 4/12/4 + warm-edge spacer + internal spacer bar behind the glazing bars
        gi = P_ - 0.012; bm = bmesh.new()
        for (ya, yb) in ((0.069, 0.073), (0.085, 0.089)): box(bm, (x0+gi, x1-gi), (ya, yb), (z0s+gi, z1s-gi), M)
        gl = mk(bm, f"SM_Win_{key}_Glass{sid}", [GLASS], uv=False); gl.visible_shadow = False; EXCL.objects.link(gl)
        bm = bmesh.new(); ring(bm, (x0+gi, x1-gi, z0s+gi, z1s-gi), [(0, 0.073), (0.016, 0.073), (0.016, 0.085), (0, 0.085)], M)
        box(bm, (x0+gi+0.016, x1-gi-0.016), (0.0735, 0.0845), (zc-0.004, zc+0.004), M)
        if o["vbar"]: box(bm, (xc-0.004, xc+0.004), (0.0735, 0.0845), (z0s+gi+0.016, z1s-gi-0.016), M)
        spc = mk(bm, f"SM_Win_{key}_Spacer{sid}", [SPACER], uv=False)
        # hinges: fiches with brass knuckles (lower half on frame, upper half on sash), pin axis = pivot
        hbm = bmesh.new()
        zs = [z0s + 0.13, z1s - 0.13] + ([zc + 0.0] if nh == 3 else [])
        if nh == 3: zs[2] = (z0s + z1s)/2 + 0.20   # keep clear of the glazing-bar line
        for zk in zs:
            cyl(fbm, (xp, 0.035, zk-0.047), (xp, 0.035, zk-0.002), 0.0065, M); sph(fbm, (xp, 0.035, zk-0.049), 0.0052, M)
            box(fbm, (xp-0.0025, xp+0.0025), (0.035, 0.080), (zk-0.040, zk-0.010), M)
            cyl(hbm, (xp, 0.035, zk+0.002), (xp, 0.035, zk+0.047), 0.0065, M); sph(hbm, (xp, 0.035, zk+0.049), 0.0052, M)
            box(hbm, sorted((xp, xp + sg*0.012)), (0.032, 0.0395), (zk+0.010, zk+0.040), M)
        crem = None
        if sid == main:   # crémone: housing, rods to top/bottom keepers, guides; lever on its own pivot
            cx = 0.043 if o["sashes"] == 2 else x1 - 0.043; zh = zc + (0.0 if key != "Bath" else 0.0)
            zh = zc + 0.10 if key == "Salon" else zc + 0.06
            box(hbm, (cx-0.013, cx+0.013), (0.027, 0.039), (zh-0.07, zh+0.07), M)
            cyl(hbm, (cx, 0.032, zh+0.07), (cx, 0.032, z1s+0.012), 0.0055, M); cyl(hbm, (cx, 0.032, zh-0.07), (cx, 0.032, z0s-0.012), 0.0055, M)
            for zg in ((zh+0.07+z1s)/2, (zh-0.07+z0s)/2):
                box(hbm, (cx-0.009, cx+0.009), (0.024, 0.039), (zg-0.010, zg+0.010), M)
            box(fbm, (cx-0.010, cx+0.010), (0.025, 0.075), (z1s+0.002, z1s+0.020), M)     # keepers on the dormant
            box(fbm, (cx-0.010, cx+0.010), (0.025, 0.075), (z0s-0.020, z0s-0.002), M)
            lbm = bmesh.new()
            cyl(lbm, (cx, 0.027, zh), (cx, 0.017, zh), 0.011, M, 20)
            tube_into(lbm, [(cx, 0.021, zh), (cx, 0.013, zh-0.018), (cx, 0.011, zh-0.06), (cx, 0.015, zh-0.098)], 0.0055, M)
            sph(lbm, (cx, 0.015, zh-0.098), 0.0058, M)
            ce = empty(f"EMPTY_Win_{key}_CremoneLever", frameM(V(M, (cx, 0.027, zh)), X, Y), parent=he)
            ce["rotate_axis"] = "local Y"; ce["open_deg"] = 90.0
            crem = mk(lbm, f"SM_Win_{key}_CremoneLever", [BRASS], smooth_angle=40, uv=False); set_parent(crem, ce)
        hw = mk(hbm, f"SM_Win_{key}_Hardware{sid}", [BRASS], smooth_angle=40, uv=False)
        for ob in (sash, gl, spc, hw): set_parent(ob, he)
        # opening direction: sash must swing into the room (towards n)
        cpt = V(M, (xc, 0.06, zc)) - piv; rot = Matrix.Rotation(math.radians(30), 4, "Z") @ cpt
        sign = 1 if (rot - cpt).dot(o["n"]) > 0 else -1
        he["open_sign"] = sign; he["open_max_deg"] = 110.0; he["rotate_axis"] = "world Z"
        info[sid] = dict(empty=he.name, sign=sign, crem=crem.parent.name if crem else None)
    mk(fbm, f"SM_Win_{key}_FrameHardware", [BRASS], smooth_angle=40, uv=False)
    # --- curtain rod: round iron rod, ball finials, collars, round brackets with wall roses ---
    rbm = bmesh.new(); rl, rz = o["rl"], o["rz"]
    cyl(rbm, (-rl/2, -0.09, rz), (rl/2, -0.09, rz), 0.011, M, 20)
    for s in (-1, 1):
        sph(rbm, (s*(rl/2 + 0.019), -0.09, rz), 0.021, M, 16)
        cyl(rbm, (s*(rl/2 - 0.006), -0.09, rz), (s*(rl/2 + 0.002), -0.09, rz), 0.014, M, 20)
        bx = s*(rl/2 - 0.08)
        cyl(rbm, (bx, 0.0, rz), (bx, -0.088, rz), 0.006, M, 12)
        cyl(rbm, (bx, 0.0, rz), (bx, -0.007, rz), 0.020, M, 20)
        cyl(rbm, (bx - 0.008, -0.09, rz), (bx + 0.008, -0.09, rz), 0.0145, M, 20)
    mk(rbm, f"SM_CurtainRod_{key}", [IRON], smooth_angle=40, uv=False)
    WININFO[key] = dict(M=M, info=info, zc=(z0s+z1s)/2, w=w, z0=z0, h=h)

# ============================ REAL DOOR HARDWARE ============================
L_, HW_, XP0, XP1, YH0, YH1 = 10.0, 3.5, 3.6, 3.72, 0.55, 0.65
DOORS = {"Entry": dict(org=Vector((XP1, 0.0, 0)), n=Vector((1, 0, 0)), a=Vector((0, 1, 0)), th=0.12, w=0.90, h=2.05, open=92),
         "Kitchen": dict(org=Vector((2.95, YH1, 0)), n=Vector((0, 1, 0)), a=Vector((1, 0, 0)), th=0.10, w=0.80, h=2.00, open=95),
         "Bath": dict(org=Vector((2.95, -YH1, 0)), n=Vector((0, -1, 0)), a=Vector((1, 0, 0)), th=0.10, w=0.80, h=2.00, open=95),
         "Stairs": dict(org=Vector((0.0, 0.0, 0)), n=Vector((1, 0, 0)), a=Vector((0, 1, 0)), th=0.20, w=0.80, h=2.00, open=0)}
DOORINFO = {}
for key, d in DOORS.items():
    org, n, a, w, h = d["org"], d["n"], d["a"], d["w"], d["h"]; jt, lt = 0.035, 0.042; lw = w - 2*jt - 0.006; lh = h - jt - 0.012
    hinge = org + a*(w/2 - jt) + Z*0.006; ang = math.radians(d["open"])
    ln = ((-a)*math.cos(ang) + n*math.sin(ang)).normalized(); thk = Z.cross(ln)
    tc = lt/2 if d["open"] else (-n*(lt/2 + 0.03)).dot(thk)
    t0, t1 = tc - lt/2, tc + lt/2
    # split the leaf (material slot 1) out of the door/casing object
    dob = O[f"SM_Door_{key}"]; bm = bmesh.new(); bm.from_mesh(dob.data)
    lbm = bmesh.new(); lbm.from_mesh(dob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context="FACES")
    bmesh.ops.delete(lbm, geom=[f for f in lbm.faces if f.material_index != 1], context="FACES")
    bm.to_mesh(dob.data); bm.free()
    lme = D.meshes.new(f"SM_Door_{key}_Leaf"); lbm.to_mesh(lme); lbm.free()
    leaf = D.objects.new(f"SM_Door_{key}_Leaf", lme); C_OPEN.objects.link(leaf)
    for m in dob.data.materials: lme.materials.append(m)
    # sanity: leaf bbox vs formula
    vs = [v.co for v in lme.vertices]; ls_ = [(v - hinge).dot(ln) for v in vs]; ts_ = [(v - hinge).dot(thk) for v in vs]
    print("LEAF", key, "l", round(min(ls_), 4), round(max(ls_), 4), "t", round(min(ts_), 4), round(max(ts_), 4), "expect t", round(t0, 4), round(t1, 4))
    he = empty(f"EMPTY_Door_{key}_Hinge", Matrix.Translation(hinge)); he["rotate_axis"] = "world Z"; he["closed_deg_offset"] = -d["open"]
    set_parent(leaf, he)
    def LP(l, t, z): return hinge + ln*l + thk*t + Z*z
    zl = 1.024; zk = zl - 0.072; zpc = zl - 0.04; bs = lw - 0.060
    # backplates (long plaque 240 x 45 x 8, rounded) with keyhole recess, both faces
    pbm = bmesh.new(); cbm = bmesh.new(); levers = []
    for face, tt, out in (("A", t1, thk), ("B", t0, -thk)):
        Xf = ln if face == "A" else -ln; Mf = frameM(LP(bs, tt, 0), Xf, out); hd = -1 if face == "A" else 1
        prism(pbm, rrect(0.045, 0.240, 0.012, 0, zpc), 0.0, 0.008, Mf, "y")
        cyl(cbm, (0, 0.004, zk), (0, 0.012, zk), 0.0045, Mf, 16)
        box(cbm, (-0.0022, 0.0022), (0.004, 0.012), (zk-0.013, zk-0.001), Mf)
        # lever (béquille ~125 mm) on its own pivot so it can animate
        lv = bmesh.new()
        cyl(lv, (0, 0.007, zl), (0, 0.020, zl), 0.0135, Mf, 24)
        cyl(lv, (0, 0.019, zl), (0, 0.024, zl), 0.0105, Mf, 24)
        tube_into(lv, [(0, 0.018, zl), (0, 0.046, zl), (hd*0.028, 0.062, zl), (hd*0.105, 0.062, zl - 0.002), (hd*0.124, 0.054, zl - 0.004)], 0.0085, Mf)
        sph(lv, (hd*0.124, 0.054, zl - 0.004), 0.0086, Mf, 16)
        pe = empty(f"EMPTY_Door_{key}_Lever{face}", frameM(Mf @ Vector((0, 0.008, zl)), Xf, out), parent=he)
        pe["rotate_axis"] = "local Y"; pe["press_deg"] = -40.0 * hd
        lo = mk(lv, f"SM_Door_{key}_Lever{face}", [BRASS], smooth_angle=40, uv=False); set_parent(lo, pe)
        levers.append((face, pe.name, tuple(Mf @ Vector((0, 0.008, zl))), tuple(out), tuple(ln)))
    plates = mk(pbm, f"SM_Door_{key}_Plates", [BRASS], bevel_w=0.0015, uv=False)
    bool_cut(plates, cbm, DARK)
    activate(plates); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); set_parent(plates, he)
    # mortise lock faceplate (têtière) + latch on the leaf edge
    tb = bmesh.new(); Me = frameM(LP(lw, tc, 0), ln, thk)
    box(tb, (0, 0.0025), (-0.012, 0.012), (zl-0.130, zl+0.110), Me)
    if d["open"]:
        prism(tb, [(0.0025, -0.006), (0.011, -0.006), (0.011, 0.001), (0.0025, 0.006)], zl-0.009, zl+0.009, Me, "z")   # bevelled latch tongue
    box(tb, (0.0025, 0.0035), (-0.005, 0.005), (zk-0.015, zk+0.015), Me)   # dead-bolt face (retracted)
    tet = mk(tb, f"SM_Door_{key}_LockFace", [BRASS], bevel_w=0.0006, uv=False); set_parent(tet, he)
    # strike plate (gâche) on the latch-side jamb lining, with dark latch/bolt pockets
    nc = -0.016 if d["open"] else -(lt/2 + 0.03)
    Ms = frameM(org - a*(w/2 - jt) + n*nc + Z*0.006, a, Z.cross(a))   # X = out of the lining face, Z stays up
    sb = bmesh.new(); box(sb, (0, 0.002), (-0.012, 0.012), (zl-0.095, zl+0.075), Ms)
    st = mk(sb, f"SM_Door_{key}_Strike", [BRASS], bevel_w=0.0005, uv=False)
    kb = bmesh.new(); box(kb, (0.0008, 0.004), (-0.005, 0.006), (zl-0.011, zl+0.011), Ms); box(kb, (0.0008, 0.004), (-0.005, 0.005), (zk-0.017, zk+0.017), Ms)
    bool_cut(st, kb, DARK)
    # hinges (paumelles, black iron): frame half fixed, leaf half on the hinge pivot
    fh = bmesh.new(); lh_ = bmesh.new()
    for zz in (0.24, h - 0.26):
        cyl(fh, hinge + Z*(zz-0.075) - hinge, hinge + Z*(zz-0.002) - hinge, 0.0085, Matrix.Translation(hinge), 16)
        sph(fh, Z*(zz-0.078), 0.0062, Matrix.Translation(hinge))
        cyl(lh_, Z*(zz+0.002), Z*(zz+0.075), 0.0085, Matrix.Translation(hinge), 16)
        sph(lh_, Z*(zz+0.079), 0.0062, Matrix.Translation(hinge))
    mk(fh, f"SM_Door_{key}_HingesFrame", [IRON], smooth_angle=40, uv=False)
    hl = mk(lh_, f"SM_Door_{key}_HingesLeaf", [IRON], smooth_angle=40, uv=False); set_parent(hl, he)
    DOORINFO[key] = dict(hinge=tuple(hinge), ln=tuple(ln), thk=tuple(thk), levers=levers, t=(t0, t1), lw=lw)

# every glass entry in the lamp-exclusion receiver set must be EXCLUDE (default on link is INCLUDE)
for co in EXCL.collection_objects: co.light_linking.link_state = "EXCLUDE"

# ============================ LIGHT BUG: salon ceiling triangles ============================
# root cause (diag renders, see diag/): LGT_Salon_Bounce was a small area light sitting 0.5 m under the ridge, inside
# the rafter/purlin lattice -> hard, close-range shadows of each rafter on the next = bright triangular wedges.
O.remove(O["LGT_Salon_Bounce"], do_unlink=True)
ld = D.lights.new("LGT_Salon_FloorBounce", "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = 3.2, 2.6; ld.energy = 45
ld.color = O["LGT_Salon_BeamSpill"].data.color
lo = D.objects.new(ld.name, ld); D.collections["COL_Lights"].objects.link(lo); lo.location = (6.8, 0.0, 0.25); lo.rotation_euler = (math.pi, 0, 0)
lo.visible_camera = False; lo.visible_glossy = False
lo.light_linking.receiver_collection = EXCL

# ============================ PHOTOGRAPHIC BACKPLATES (CC0) ============================
for o in list(O):
    if o.name.startswith("BK_"): O.remove(o, do_unlink=True)
if "LGT_Alpenglow_BackdropOnly" in O: O.remove(O["LGT_Alpenglow_BackdropOnly"], do_unlink=True)
for m in ("MAT2_Backdrop_Alpine", "MAT2_Backdrop_Pine", "MAT2_Backdrop_SnowGround"):
    if m in D.materials and D.materials[m].users == 0: D.materials.remove(D.materials[m])
CB = D.collections["COL_Backdrop"]
def backplate(name, path, center, az0, span, ext, R, z_ref, v_ref, strength, tint, top_dark=0.6):
    imgd = D.images.load(path, check_existing=True); asp = imgd.size[0]/imgd.size[1]
    H = R*math.radians(span)/asp; zb = z_ref - v_ref*H; zmin, zmax = -80.0, 90.0
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); segs = 128; cols = []
    for i in range(segs + 1):
        az = math.radians(az0 - ext + 2*ext*i/segs); p = Vector(center) + Vector((math.cos(az), math.sin(az), 0))*R
        u = (az0 + span/2 - math.degrees(az))/span
        cols.append((bm.verts.new((p.x, p.y, zmin)), bm.verts.new((p.x, p.y, zmax)), u))
    for i in range(segs):
        (a0, a1, u0), (b0, b1, u1) = cols[i], cols[i+1]
        f = bm.faces.new((a0, b0, b1, a1))
        for l in f.loops:
            uu = u0 if l.vert in (a0, a1) else u1; zz = l.vert.co.z
            l[uvl].uv = (uu, (zz - zb)/H)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:    # face the centre
        if f.normal.dot(Vector(center) - f.calc_center_median()) < 0: f.normal_flip()
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); ob = D.objects.new(name, me); CB.objects.link(ob)
    m = fresh("MAT4_" + name); nb = NB(m); N = m.node_tree.nodes
    for nn in list(N):
        if nn.type == "BSDF_PRINCIPLED": N.remove(nn)
    out = [nn for nn in N if nn.type == "OUTPUT_MATERIAL"][0]
    tc = nb.n("ShaderNodeTexCoord"); sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(tc.outputs["UV"], sp.inputs[0])
    uu = nb.math("PINGPONG", sp.outputs["X"], 1.0); vv = nb.n("ShaderNodeClamp"); vv.inputs["Min"].default_value = 0.002; vv.inputs["Max"].default_value = 0.998
    nb.l(sp.outputs["Y"], vv.inputs["Value"])
    cmb = nb.n("ShaderNodeCombineXYZ"); nb.l(uu, cmb.inputs["X"]); nb.l(vv.outputs["Result"], cmb.inputs["Y"])
    t = nb.n("ShaderNodeTexImage"); t.image = imgd; t.extension = "EXTEND"; t.interpolation = "Cubic"; nb.l(cmb.outputs[0], t.inputs["Vector"])
    hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.85; nb.l(t.outputs["Color"], hsv.inputs["Color"])
    col = nb.mix(1.0, hsv.outputs["Color"], tint, "MULTIPLY")
    grad = nb.n("ShaderNodeMapRange"); nb.l(vv.outputs["Result"], grad.inputs["Value"]); grad.inputs["From Min"].default_value = v_ref + 0.15
    grad.inputs["From Max"].default_value = 1.0; grad.inputs["To Min"].default_value = 1.0; grad.inputs["To Max"].default_value = top_dark
    em = nb.n("ShaderNodeEmission"); nb.l(col, em.inputs["Color"])
    nb.l(nb.math("MULTIPLY", grad.outputs["Result"], strength), em.inputs["Strength"]); nb.l(em.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    ob.visible_diffuse = False; ob.visible_shadow = False; ob.visible_volume_scatter = False
    return ob
BP = TEX + "/backplates"
backplate("BK_Backplate_E_Postalm", BP + "/postalm_cc0.jpg", (10.0, 0.1, 0), 0.0, 50.0, 85.0, 70.0, 1.3 + 70*math.tan(math.radians(-4.0)), 0.30,
          0.12, (0.52, 0.66, 1.0), 0.55)
backplate("BK_Backplate_W_Ouray", BP + "/ouray_evening_cc0.jpg", (0.0, -0.2, 0), 185.0, 50.0, 85.0, 70.0, 1.3 + 70*math.tan(math.radians(3.0)), 0.68,
          0.12, (0.70, 0.80, 1.0), 0.8)

# window haze: was washing the photographic view out (forward-scattering of the blue fill light) -> much thinner
hz = [n for n in D.materials["MAT2_Haze_Window"].node_tree.nodes if n.type == "PRINCIPLED_VOLUME"][0]
hz.inputs["Density"].default_value = 0.0007; hz.inputs["Anisotropy"].default_value = 0.3
# ============================ bath limescale (natural) ============================
sage4 = tiles2("MAT4_Tile_Sage", 0.10, (0.11, 0.22, 0.18), (0.32, 0.31, 0.29), var=0.14, tilt=0.8, crackle=0.35, kind="sage")
O["SM_Tiles_Bath_Sage"].material_slots[0].material = sage4

# ============================ kitchen / bath colour ============================
# kitchen: sconce + fill less amber, window fill a bit stronger; per-camera white balance (render_views applies cam["wb"])
for nm, K in (("LGT_Kitchen_Sconce_Down", 3000), ("LGT_Kitchen_Sconce_ShadeGlow", 2900), ("LGT_Kitchen_Fill", 3300), ("LGT_Bath_Lamp", 3000), ("LGT_Bath_Fill", 3400)):
    t = K/100.0
    r = 1.0; g = (99.47*math.log(t) - 161.12)/255; b = (138.52*math.log(t - 10) - 305.04)/255 if t > 19 else 0
    O[nm].data.color = (r, max(0, min(1, g))**2.2, max(0, min(1, b))**2.2)
O["LGT_Kitchen_WindowBlueFill"].data.energy = 70; O["LGT_Bath_WindowBlueFill"].data.energy = 55
O["CAM_Kitchen_FromDoor"]["wb"] = 3900; O["CAM_Kitchen_FromDoor"]["exposure"] = 2.15
O["LGT_Bath_Lamp"].data.shadow_soft_size = 0.25; O["CAM_Bath_FromDoor"]["wb"] = 4600; O["CAM_Salon_FromEntry"]["wb"] = 5200

# ============================ close-up cameras for step 2c ============================
C_CAM = D.collections["COL_Cameras"]
def newcam(name, loc, target, lens, ev, wb=None):
    if name in O: O.remove(O[name], do_unlink=True)
    cd = D.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 5000
    co = D.objects.new(name, cd); C_CAM.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); co["exposure"] = ev
    if wb: co["wb"] = wb
newcam("CAM_Close_WinSalon", (8.35, -0.75, 1.42), (10.0, 0.10, 1.50), 28, 1.7)
newcam("CAM_Close_WinKitchen", (1.25, 1.10, 1.30), (0.0, 1.60, 1.33), 28, 1.9, 4300)
newcam("CAM_Close_WinBath", (1.15, -1.60, 1.32), (0.0, -2.00, 1.30), 28, 2.0, 4600)
newcam("CAM_Close_WinExterior", (11.55, -1.05, 1.10), (10.12, 0.10, 1.28), 32, 3.2)
newcam("CAM_Close_WinSalonOpen", (8.70, 1.05, 1.55), (9.95, -0.30, 1.42), 28, 1.7)
E = DOORINFO["Entry"]; fa = [l for l in E["levers"] if l[0] == "A"][0]; fb = [l for l in E["levers"] if l[0] == "B"][0]
pa, oa, lnv = Vector(fa[2]), Vector(fa[3]), Vector(fa[4]); pb, ob_ = Vector(fb[2]), Vector(fb[3])
newcam("CAM_Close_HandleA", tuple(pa + oa*0.34 + lnv*0.16 + Z*0.07), tuple(pa - lnv*0.03 - Z*0.035 + oa*0.02), 40, 1.5)
newcam("CAM_Close_HandleB", tuple(pb + ob_*0.36 + lnv*0.10 + Z*0.06), tuple(pb - lnv*0.035 - Z*0.035), 40, 1.6)
hp = Vector(E["hinge"]); thv = Vector(E["thk"])
newcam("CAM_Close_DoorHinge", tuple(hp + Z*1.70 + lnv*0.40 - thv*0.30), tuple(hp + Z*1.78), 40, 1.6)
OUT = os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_shell_v4.blend")
import json
json.dump(dict(windows={k: v["info"] for k, v in WININFO.items()}, doors={k: dict(hinge=v["hinge"], levers=[(l[0], l[1]) for l in v["levers"]]) for k, v in DOORINFO.items()}),
          open(ROOT + "/docs/rig_openings_v4.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED V4 OK", OUT)
