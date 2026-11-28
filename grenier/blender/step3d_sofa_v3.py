# STEP 3d: salon sofa v3 - JD t165u: "grand canape 3 places de salon, pas un canape pour Apot". Ref-solved: taller arms/back, deeper, nearer the entry camera.
# (was step3c v2:) Same construction as step3a (ochre corduroy,
# rolled arms, cloth-pressure-inflated loose cushions, piping, cloth-sim tartan plaid, 2 throw cushions) rebuilt with
# ref-derived proportions (refs/salon_vue1+2): 2.70 x 1.05 x 1.00 m, 0.30 m rolled arms, 0.20 m seat cushions, deep seat.
# Real-world sizes are kept for texel density, piping, legs, throw cushions and plaid (NOT a uniform scale).
# blender -b work/grenier_shell_v5.blend -P scripts/step3d_sofa_v3.py   -> work/grenier_v8_sofa.blend + work/assets/sofa_v3.blend
# then: scripts/step3a2_brass_f82.py on v8
import bpy, bmesh, math, random, os, json, time
from mathutils import Vector, Matrix, Euler
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
_c = open(ROOT + "/scripts/step2c_functional.py").read()
exec(_c.split("# ============================ materials ============================")[0])
exec(_c.split("# ============================ geometry helpers (local frame M) ============================")[1].split("# ============================ remove old placeholder")[0])
random.seed(63); T0 = time.time()
assert "SM_Door_Entry_StrapHinges" in O, "run on v5"

# ============================ step2e fixes ============================
# (a) backplate: below the photo's bottom edge the clamped V smeared the last pixel row into vertical streaks.
#     Now: below the edge the bottom band (forest) is mirrored (ping-pong, seamless) and darkened with depth.
for bk in ("MAT4_BK_Backplate_E_Postalm", "MAT4_BK_Backplate_W_Ouray"):
    m = D.materials[bk]; nb = NB(m); N = m.node_tree.nodes
    clp = [n for n in N if n.type == "CLAMP"][0]; src = clp.inputs["Value"].links[0].from_socket
    m.node_tree.links.remove(clp.inputs["Value"].links[0])
    neg = nb.math("MAXIMUM", nb.math("SUBTRACT", 0.004, src), 0.0)
    v2 = nb.math("ADD", nb.math("MAXIMUM", src, 0.004), nb.math("PINGPONG", neg, 0.20))
    nb.l(v2, clp.inputs["Value"])
    em = [n for n in N if n.type == "EMISSION"][0]; sl = em.inputs["Strength"].links[0].from_socket
    m.node_tree.links.remove(em.inputs["Strength"].links[0])
    nb.l(nb.math("MULTIPLY", sl, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", neg, 1.6), clamp=True)), em.inputs["Strength"])
# (b) lever brass yellower + a bit rougher
bt = D.materials["MAT5_Metal_BrassTouch"]; hits = 0
for n in bt.node_tree.nodes:
    if n.type == "MIX":
        for s in n.inputs:
            if s.type == "RGBA" and not s.is_linked:
                v = tuple(round(x, 3) for x in s.default_value[:3])
                if v == (0.55, 0.38, 0.16): s.default_value = (0.58, 0.43, 0.17, 1); hits += 1
                if v == (0.66, 0.47, 0.21): s.default_value = (0.68, 0.52, 0.22, 1); hits += 1
                if v == (0.23, 0.155, 0.065): s.default_value = (0.25, 0.18, 0.07, 1); hits += 1
    if n.type == "MATH" and n.operation == "ADD" and not n.inputs[0].is_linked and abs(n.inputs[0].default_value - 0.24) < 1e-6:
        n.inputs[0].default_value = 0.29; hits += 1
print("BRASS TOUCH edits", hits)

# ============================ placement ============================
# refs/salon_vue1+2: corduroy sofa on the LEFT of the entry view = along the north knee wall (+y), facing the room (-y),
# its near arm by the entry partition, the table lamp just beyond its far arm.
# v3 (ref re-solve with the near-arm floor contact, not assumed arm heights): near arm front-bottom at (5.75, 2.07, 0),
# near arm top 0.98 m above it, far arm top consistent with 0.75-0.85 m at y~1.8-2.0 -> arms ~0.8 m, back ~1.0-1.3, front y~2.0-2.1, length ~2.3-2.5.
W, DEP, ARMW = 2.50, 1.15, 0.34                      # v2: 2.70 x 1.05, arms 0.30 (long & low = toy read); v3 shorter, deeper, much taller
KNEE_IN_Y = 3.43                                       # knee-wall inner face; the wall plate (0.16 x 0.20, z 0.93-1.13) sticks out to y 3.34
BACK_WALL_Y = 3.32                                     # sofa back 2 cm in front of the wall plate (back cushions rise above it)
SOFA_O = Vector((5.75 + W/2, BACK_WALL_Y - DEP, 0.0))  # near arm front x 5.75 (ref floor contact), front y 2.17 (ref ~2.07)
LEG_H, DECK_T = 0.12, 0.24                             # bun feet 12 cm; deck 0.24: the pressure-inflated 0.20 cushion crowns ~0.10 higher -> crown ~0.54, ~0.45 sat on
SEAT_TH, SEAT_D, SEAT_Y0 = 0.20, 0.87, 0.015           # seat cushion thickness / depth / front -> nominal 0.44, crown ~0.54
SEAT_YC = SEAT_Y0 + SEAT_D/2
BACK_Y0, BACK_TOP = DEP - 0.24, 0.90                   # back frame 24 cm thick, 0.90 high (under the wall plate)
BC_TH, BC_H, BC_TILT = 0.30, 0.58, 12.0                # back cushions: thickness, height, recline (deg) -> top ~1.06 m
ROLL_R, ROLL_CZ = 0.165, 0.615                         # arm roll radius / centre height -> arm top 0.78 m
ROLL_CX = W/2 - 0.15
for ln_ in ("LGT_Salon_TableLamp_Shade", "LGT_Salon_TableLamp_Uplight"):   # side-table lamp just beyond the far arm (as in the refs)
    O[ln_].location.x = SOFA_O.x + W/2 + 0.32; O[ln_].location.y = KNEE_IN_Y - 0.40
C_S = D.collections.new("COL_Sofa"); sc.collection.children.link(C_S)
C_P = D.collections.new("COL_Collision_Sofa"); sc.collection.children.link(C_P)
root = D.objects.new("SOFA_Root", None); C_S.objects.link(root); root.location = SOFA_O; root.empty_display_size = 0.3
bpy.context.view_layer.update()
RW = root.matrix_world.copy()
def link(ob, coll=C_S):
    for c in ob.users_collection: c.objects.unlink(ob)
    coll.objects.link(ob); ob.parent = root; ob.matrix_parent_inverse = Matrix.Identity(4)

# ============================ materials ============================
def fabric(name, tex, tile, tint, sheen, rough=0.8, nstr=0.6, contrast=1.0, wear=False):
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    tc = nb.n("ShaderNodeTexCoord"); mp = nb.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/tile, 1/tile, 1)
    nb.l(tc.outputs["UV"], mp.inputs["Vector"]); V_ = mp.outputs["Vector"]
    d = img(nb, f"{TEX}/{tex}/diff.jpg", V_); r = img(nb, f"{TEX}/{tex}/rough.jpg", V_, True)
    nm = img(nb, f"{TEX}/{tex}/nor.jpg", V_, True); ao = img(nb, f"{TEX}/{tex}/ao.jpg", V_, True)
    go = tc.outputs["Object"]
    mac = nb.n("ShaderNodeTexNoise", Scale=2.5, Detail=3.0); nb.l(go, mac.inputs["Vector"])
    g_ = nb.n("ShaderNodeRGBToBW"); nb.l(d.outputs["Color"], g_.inputs[0])
    lum = nb.math("POWER", nb.math("MULTIPLY", g_.outputs[0], 1.7), contrast)
    cc = nb.n("ShaderNodeCombineXYZ"); nb.l(lum, cc.inputs[0]); nb.l(lum, cc.inputs[1]); nb.l(lum, cc.inputs[2])
    col = nb.mix(1.0, cc.outputs[0], tint, "MULTIPLY")
    col = nb.mix(nb.math("ADD", 0.85, nb.math("MULTIPLY", mac.outputs["Fac"], 0.3)), (0, 0, 0), col, "MIX")   # macro value drift
    col = nb.mix(0.7, col, ao.outputs["Color"], "MULTIPLY")
    rr = nb.math("ADD", nb.math("MULTIPLY", r.outputs["Color"], 0.3), rough - 0.15)
    if wear:   # crushed / faded pile on the arm fronts (object space of SM_Sofa_Body = sofa-local)
        sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(go, sp.inputs[0])
        wn = nb.n("ShaderNodeTexNoise", Scale=9.0, Detail=6.0, Roughness=0.7); nb.l(go, wn.inputs["Vector"])
        front = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", sp.outputs["Y"], 0.10), clamp=True)
        armx = nb.math("MULTIPLY", nb.math("SUBTRACT", nb.math("ABSOLUTE", sp.outputs["X"]), W/2 - ARMW - 0.01), 30.0, clamp=True)
        top = nb.math("MULTIPLY", nb.math("SUBTRACT", sp.outputs["Z"], ROLL_CZ - 0.12), 6.0, clamp=True)
        wm = nb.math("MULTIPLY", nb.math("MULTIPLY", front, armx), top)
        wm = nb.math("MULTIPLY", wm, nb.math("MULTIPLY", nb.math("SUBTRACT", wn.outputs["Fac"], 0.30, clamp=True), 2.2, clamp=True), clamp=True)
        col = nb.mix(nb.math("MULTIPLY", wm, 0.8), col, nb.mix(1.0, col, (1.35, 1.25, 1.12), "MULTIPLY"))
        col = nb.mix(nb.math("MULTIPLY", wm, 0.35), col, (0.16, 0.12, 0.08))     # hand grease
        rr = nb.math("SUBTRACT", rr, nb.math("MULTIPLY", wm, 0.2))
    nb.l(col, b.inputs["Base Color"]); nb.l(rr, b.inputs["Roughness"])
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.35
    b.inputs["Sheen Tint"].default_value = (*[min(1, c*1.3) for c in tint], 1)
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstr
    nb.l(nm.outputs["Color"], nmap.inputs["Color"]); nb.l(nmap.outputs["Normal"], b.inputs["Normal"])
    return m

CORD = fabric("MAT6_Fabric_CorduroyOchre", "ribbed_corduroy", 1.60, (0.34, 0.175, 0.060), 0.30, rough=0.82, nstr=0.9, contrast=1.15, wear=True)
WOOLC = fabric("MAT6_Fabric_WoolHerringbone_Sage", "poly_wool_herringbone", 0.30, (0.22, 0.26, 0.19), 0.35, rough=0.85, nstr=0.8)
LINEN = fabric("MAT6_Fabric_Linen_Rust", "rough_linen", 0.30, (0.15, 0.050, 0.024), 0.2, rough=0.85, nstr=0.7)
def tartan(name):
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    tc = nb.n("ShaderNodeTexCoord"); sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(tc.outputs["UV"], sp.inputs[0])
    sett = 0.26
    def band(sock):
        f = nb.math("FRACT", nb.math("DIVIDE", sock, sett))
        cr = nb.n("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; E = cr.color_ramp.elements
        stops = [(0.00, (0.17, 0.020, 0.016)), (0.22, (0.018, 0.028, 0.075)), (0.40, (0.17, 0.020, 0.016)), (0.47, (0.030, 0.075, 0.040)),
                 (0.62, (0.17, 0.020, 0.016)), (0.74, (0.36, 0.31, 0.22)), (0.765, (0.17, 0.020, 0.016)), (0.86, (0.018, 0.028, 0.075)),
                 (0.90, (0.17, 0.020, 0.016))]
        E[0].position, E[0].color = stops[0][0], (*stops[0][1], 1); E[1].position, E[1].color = stops[1][0], (*stops[1][1], 1)
        for p_, c_ in stops[2:]:
            e = E.new(p_); e.color = (*c_, 1)
        nb.l(f, cr.inputs[0]); return cr.outputs[0]
    warp, weft = band(sp.outputs["X"]), band(sp.outputs["Y"])
    tw = nb.math("GREATER_THAN", nb.math("FRACT", nb.math("DIVIDE", nb.math("ADD", sp.outputs["X"], sp.outputs["Y"]), 0.0032)), 0.5)
    col = nb.mix(nb.math("ADD", 0.2, nb.math("MULTIPLY", tw, 0.6)), warp, weft)
    V_ = nb.n("ShaderNodeMapping"); V_.inputs["Scale"].default_value = (1/0.20, 1/0.20, 1); nb.l(tc.outputs["UV"], V_.inputs["Vector"])
    nm = img(nb, f"{TEX}/rough_linen/nor.jpg", V_.outputs[0], True); ao = img(nb, f"{TEX}/rough_linen/ao.jpg", V_.outputs[0], True)
    mac = nb.n("ShaderNodeTexNoise", Scale=4.0, Detail=4.0); nb.l(tc.outputs["Object"], mac.inputs["Vector"])
    col = nb.mix(nb.math("ADD", 0.85, nb.math("MULTIPLY", mac.outputs["Fac"], 0.3)), (0, 0, 0), col)
    col = nb.mix(0.8, col, ao.outputs["Color"], "MULTIPLY")
    nb.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Sheen Weight"].default_value = 0.9; b.inputs["Sheen Roughness"].default_value = 0.5; b.inputs["Sheen Tint"].default_value = (0.8, 0.7, 0.65, 1)
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 1.2
    nb.l(nm.outputs["Color"], nmap.inputs["Color"]); nb.l(nmap.outputs["Normal"], b.inputs["Normal"])
    return m
PLAIDM = tartan("MAT6_Fabric_WoolTartan")
KNOBS = []
LEGW = grain_mat("MAT6_Wood_SofaLegs", "rough_wood", 0.5, (0.42, 0.29, 0.20), "trim", nstr=0.8, dust=False)

# ============================ helpers ============================
def uv_box(ob):
    """box projection in metres; corduroy wales run along V: vertical on sides/back/front, front-to-back on the seat"""
    bm = bmesh.new(); bm.from_mesh(ob.data); uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co; l[uvl].uv = {2: (c.x, c.y), 1: (c.x, c.z), 0: (c.y, c.z)}[ax]
    bm.to_mesh(ob.data); bm.free()
def gridbox(dims, h):
    """closed quad lattice box centred at 0, ~h spacing; returns bm and seam-ring lookup by lattice layer"""
    dx, dy, dz = dims; nx, ny, nz = max(2, round(dx/h)), max(2, round(dy/h)), max(2, round(dz/h))
    if nz % 2: nz += 1
    bm = bmesh.new(); V_ = {}
    def v(i, j, k):
        key = (i, j, k)
        if key not in V_: V_[key] = bm.verts.new((-dx/2 + dx*i/nx, -dy/2 + dy*j/ny, -dz/2 + dz*k/nz))
        return V_[key]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((v(i, j, 0), v(i, j+1, 0), v(i+1, j+1, 0), v(i+1, j, 0))); bm.faces.new((v(i, j, nz), v(i+1, j, nz), v(i+1, j+1, nz), v(i, j+1, nz)))
    for i in range(nx):
        for k in range(nz):
            bm.faces.new((v(i, 0, k), v(i+1, 0, k), v(i+1, 0, k+1), v(i, 0, k+1))); bm.faces.new((v(i, ny, k), v(i, ny, k+1), v(i+1, ny, k+1), v(i+1, ny, k)))
    for j in range(ny):
        for k in range(nz):
            bm.faces.new((v(0, j, k), v(0, j, k+1), v(0, j+1, k+1), v(0, j+1, k))); bm.faces.new((v(nx, j, k), v(nx, j+1, k), v(nx, j+1, k+1), v(nx, j, k+1)))
    bm.verts.index_update(); idx = {k_: vv.index for k_, vv in V_.items()}
    def ring(k):
        r = [(i, 0, k) for i in range(nx)] + [(nx, j, k) for j in range(ny)] + [(i, ny, k) for i in range(nx, 0, -1)] + [(0, j, k) for j in range(ny, 0, -1)]
        return [idx[x] for x in r]
    return bm, dict(n=(nx, ny, nz), ring=ring)
def run_cloth(ob, frames, setup):
    md = ob.modifiers.new("cloth", "CLOTH"); cs = md.settings; setup(md, cs)
    md.point_cache.frame_start = 1; md.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1): sc.frame_set(f)
    activate(ob); bpy.ops.object.modifier_apply(modifier=md.name); sc.frame_set(1)
def inflate(ob, pressure, frames=18, bend=1.0, tension=12.0):
    def s(md, cs):
        cs.quality = 6; cs.mass = 0.3; cs.tension_stiffness = cs.compression_stiffness = tension; cs.shear_stiffness = 6
        cs.bending_stiffness = bend; cs.use_pressure = True; cs.uniform_pressure_force = pressure; cs.effector_weights.gravity = 0.0
        cs.air_damping = 2.0; md.collision_settings.use_collision = False; md.collision_settings.use_self_collision = False
    run_cloth(ob, frames, s)
def pipe_ring(bm_out, pts, r=0.0042):
    cu = D.curves.new("tmp_pipe", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = False
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    ob = D.objects.new("tmp_pipe", cu); sc.collection.objects.link(ob)
    me = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(ob); D.curves.remove(cu)
    t = bmesh.new(); t.from_mesh(me); bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-6); t.to_mesh(me); t.free()
    bm_out.from_mesh(me); D.meshes.remove(me)
def smooth_pts(pts, it=2):
    for _ in range(it):
        pts = [(pts[i-1] + pts[i]*2 + pts[(i+1) % len(pts)])/4 for i in range(len(pts))]
    return pts

PARTS = {}
# ============================ frame / upholstered body ============================
bm = bmesh.new(); ML = Matrix.Identity(4)
ZB = LEG_H
XI = W/2 - ARMW
prism(bm, [(0.0, ZB), (BACK_Y0 + 0.02, ZB), (BACK_Y0 + 0.02, DECK_T), (0.03, DECK_T), (0.005, DECK_T - 0.03), (0.0, DECK_T - 0.07)], -XI - 0.005, XI + 0.005, ML, "x")
prism(bm, [(BACK_Y0, ZB), (DEP, ZB), (DEP, BACK_TOP - 0.06), (DEP - 0.03, BACK_TOP - 0.01), (DEP - 0.08, BACK_TOP), (BACK_Y0 + 0.08, BACK_TOP - 0.01),
           (BACK_Y0 + 0.04, BACK_TOP - 0.05), (BACK_Y0 + 0.02, ZB + 0.30)], -W/2 + 0.004, W/2 - 0.004, ML, "x")
def arm_prof(s):
    """(x, z) outline of a rolled arm, counter-clockwise for s=+1: inner panel up, roll over the top, outer side down"""
    cx, cz, R = s*ROLL_CX, ROLL_CZ, ROLL_R
    pts = [(s*XI, ZB), (s*XI, cz - 0.035)]
    for i in range(1, 14):
        a = math.radians(180 - 200*i/13); pts.append((cx + s*R*math.cos(a), cz + R*math.sin(a)))
    pts.append((s*(W/2 - 0.012), cz - 0.095)); pts.append((s*(W/2 - 0.012), ZB))
    return pts
for s in (-1, 1):
    pr = arm_prof(s)
    prism(bm, pr, 0.0, DEP - 0.02, ML, "y")
body = mk(bm, "SM_Sofa_Body", [CORD], coll=C_S, uv=False)
activate(body); md = body.modifiers.new("bev", "BEVEL"); md.width = 0.022; md.segments = 4; md.limit_method = "ANGLE"; md.angle_limit = math.radians(30)
bpy.ops.object.modifier_apply(modifier=md.name); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
uv_box(body); link(body)
PARTS[body.name] = dict(cls="rigid_frame", material="upholstered_frame")
pb = bmesh.new()
for s in (-1, 1):
    pr = arm_prof(s)
    outline = [Vector((x*0.985 + s*(W/2)*0.015, -0.004, max(z, ZB + 0.02))) for x, z in pr]
    pipe_ring(pb, smooth_pts(outline, 1), 0.0045)
pip = mk(pb, "SM_Sofa_Piping", [CORD], coll=C_S, smooth_angle=60, uv=False); uv_box(pip); link(pip)
PARTS[pip.name] = dict(cls="rigid_frame", material="upholstered_frame")
lb = bmesh.new()
for x in (-W/2 + 0.06, 0.0, W/2 - 0.06):
    for y in (0.06, DEP - 0.07):
        if x == 0.0 and y < 0.5: continue
        bmesh.ops.create_cone(lb, cap_ends=True, segments=4, radius1=0.026*1.414, radius2=0.033*1.414, depth=LEG_H + 0.004,
                              matrix=Matrix.Translation((x, y, (LEG_H + 0.004)/2)) @ Matrix.Rotation(math.pi/4, 4, "Z"))
legs = mk(lb, "SM_Sofa_Legs", [LEGW], coll=C_S, bevel_w=0.002, smooth_angle=30, uv=True); link(legs)
PARTS[legs.name] = dict(cls="rigid_frame", material="oak")

# ============================ cushions (lattice boxes inflated with a cloth-pressure sim) ============================
CUSH = []
def cushion(name, dims, loc, rot, mat, pressure, h=0.02, bend=1.0, seams=("top", "bot"), cls="soft", matkey="foam_cushion"):
    bm, info = gridbox(dims, h); nx, ny, nz = info["n"]
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); ob = D.objects.new(name, me); C_S.objects.link(ob)
    ob.location = RW @ Vector(loc); ob.rotation_euler = rot; me.materials.append(mat)
    bpy.context.view_layer.update()
    inflate(ob, pressure, bend=bend)
    rings = []
    if "top" in seams: rings.append(info["ring"](nz))
    if "bot" in seams: rings.append(info["ring"](0))
    if "mid" in seams: rings.append(info["ring"](nz//2))
    CUSH.append((ob, rings, dims, cls, matkey)); return ob
SEAT_W = (2*XI)/3
for i in range(3):
    cx = -XI + SEAT_W*(i + 0.5)
    cushion(f"SM_Sofa_SeatCushion_{i+1}", (SEAT_W - 0.006, SEAT_D, SEAT_TH), (cx, SEAT_YC, DECK_T + SEAT_TH/2 + 0.002), (0, 0, 0), CORD, 2.2, bend=2.0)
    cushion(f"SM_Sofa_BackCushion_{i+1}", (SEAT_W - 0.006, BC_TH, BC_H), (cx, BACK_Y0 + 0.005, DECK_T + SEAT_TH + BC_H/2 + 0.01), (math.radians(-BC_TILT), 0, 0), CORD, 3.0, bend=1.0,
            matkey="fibre_back")
cushion("SM_Sofa_ThrowCushion_Sage", (0.50, 0.50, 0.13), (-0.20, BACK_Y0 - 0.32, DECK_T + SEAT_TH + 0.26), (math.radians(-68), math.radians(-6), math.radians(14)), WOOLC, 6.0,
        h=0.018, bend=0.3, seams=("mid",), matkey="feather_pillow")
cushion("SM_Sofa_ThrowCushion_Rust", (0.48, 0.48, 0.13), (XI - 0.34, BACK_Y0 - 0.31, DECK_T + SEAT_TH + 0.25), (math.radians(-70), math.radians(5), math.radians(-18)), LINEN, 6.0,
        h=0.018, bend=0.3, seams=("mid",), matkey="feather_pillow")
bpy.context.view_layer.update()
for ob, rings, dims, cls, mk_ in CUSH:
    me = ob.data; mw = ob.matrix_world.copy(); inv = mw.inverted()
    for v in me.vertices:
        p = (mw @ v.co) - SOFA_O
        if "Seat" in ob.name:
            cx = ob.location.x - SOFA_O.x
            if p.z < DECK_T + 0.001: p.z = DECK_T + 0.001 + (p.z - DECK_T)*0.08
            u = (p.x - cx)/(dims[0]/2); w_ = (p.y - SEAT_YC)/(SEAT_D/2)
            if p.z > DECK_T + SEAT_TH*0.6: p.z -= 0.018*max(0.0, 1 - u*u)*max(0.0, 1 - w_*w_)
            p.z = max(p.z, DECK_T + 0.001)
        if "Back" in ob.name:
            ylim = BACK_Y0 + 0.012 + max(0.0, (p.z - (ZB + 0.30)))*(0.02/0.40)
            if p.y > ylim: p.y = ylim + (p.y - ylim)*0.08
        v.co = inv @ (p + SOFA_O)
    me.update()
for ob, rings, dims, cls, mk_ in CUSH:
    pbm = bmesh.new()
    for r in rings:
        pts = smooth_pts([ob.data.vertices[i].co.copy() for i in r], 2)
        pipe_ring(pbm, pts, 0.0040 if "Throw" not in ob.name else 0.0035)
    bm = bmesh.new(); bm.from_mesh(ob.data); tmp = D.meshes.new("tmp"); pbm.to_mesh(tmp); pbm.free(); bm.from_mesh(tmp); D.meshes.remove(tmp)
    bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True
    uv_box(ob)
    PARTS[ob.name] = dict(cls=cls, material=mk_)
for ob, *_ in CUSH:
    mw = ob.matrix_world.copy(); link(ob); ob.matrix_world = mw

# ============================ plaid: real cloth sim (wool, 1.30 x 1.70 m, 350 g/m2) ============================
pw, pl, h = 1.30, 1.70, 0.02
bm = bmesh.new(); nx_, ny_ = round(pw/h), round(pl/h)
grid = [[bm.verts.new((-pw/2 + pw*i/nx_, -pl/2 + pl*j/ny_, 0)) for j in range(ny_ + 1)] for i in range(nx_ + 1)]
uvl = bm.loops.layers.uv.new()
for i in range(nx_):
    for j in range(ny_):
        f = bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
        for l in f.loops: l[uvl].uv = (l.vert.co.x + pw/2, l.vert.co.y + pl/2)
for col_ in grid:
    for v in col_: v.co.z = 0.012*math.sin(v.co.x*7.0 + 0.6)*math.sin(v.co.y*5.0) + random.uniform(-0.002, 0.002)
me = D.meshes.new("SM_Sofa_Plaid"); bm.to_mesh(me); bm.free(); plaid = D.objects.new("SM_Sofa_Plaid", me); C_S.objects.link(plaid)
me.materials.append(PLAIDM)
plaid.location = RW @ Vector((-W/2 + 0.40, 0.0, 1.00))   # v3: start in front of the back cushions (y<2.82) and above the throw cushions (0.97); v2 started inside the back cushions and got shot up into the rafters   # v3: start clear of the rafters (their underside drops to 0.93 m at the knee wall); plaid.rotation_euler = (0.0, 0.0, math.radians(90 + 12))
bpy.context.view_layer.update()
helpers = []
def helper_plane(name, loc, rot, size):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot); p = bpy.context.active_object; p.name = name
    p.modifiers.new("col", "COLLISION"); helpers.append(p); return p
helper_plane("tmp_floor", (SOFA_O.x, 2.0, 0.0), (0, 0, 0), 6.0)
helper_plane("tmp_partition", (3.72, 2.5, 1.0), (0, math.radians(90), 0), 3.0)
helper_plane("tmp_wallplate", (SOFA_O.x, 3.335, 1.03), (math.radians(90), 0, 0), 4.0)   # v2 plaid poked into the knee-wall plate
helper_plane("tmp_kneewall", (SOFA_O.x, KNEE_IN_Y, 0.9), (math.radians(90), 0, 0), 4.0)
COLS = [body, pip, legs] + [c[0] for c in CUSH]
for ob in COLS:
    cm = ob.modifiers.new("col", "COLLISION"); cm.settings.thickness_outer = 0.004; cm.settings.cloth_friction = 12.0
def plaid_setup(md, cs):
    cs.quality = 8; cs.mass = 0.25; cs.tension_stiffness = cs.compression_stiffness = 18; cs.shear_stiffness = 8
    cs.bending_stiffness = 1.2; cs.air_damping = 1.5; cs.tension_damping = cs.compression_damping = 5
    md.collision_settings.use_collision = True; md.collision_settings.distance_min = 0.004; md.collision_settings.collision_quality = 4
    md.collision_settings.use_self_collision = True; md.collision_settings.self_distance_min = 0.003; md.collision_settings.self_friction = 8
t1 = time.time(); run_cloth(plaid, int(os.environ.get("PLAID_FRAMES", "70")), plaid_setup); T_PLAID = time.time() - t1
for ob in COLS: ob.modifiers.remove(ob.modifiers["col"])
for p in helpers: D.objects.remove(p, do_unlink=True)
activate(plaid); md = plaid.modifiers.new("thick", "SOLIDIFY"); md.thickness = 0.004; md.offset = 1.0; md.use_rim = True
bpy.ops.object.modifier_apply(modifier=md.name); bpy.ops.object.shade_smooth()
mw = plaid.matrix_world.copy(); link(plaid); plaid.matrix_world = mw
_mw = plaid.matrix_world; _inv = _mw.inverted(); _n = 0
for v in plaid.data.vertices:                       # safety: nothing behind the wall-plate face / knee wall
    p = _mw @ v.co
    lim = 3.330 if p.z > 0.925 else KNEE_IN_Y - 0.003
    if p.y > lim: p.y = lim; v.co = _inv @ p; _n += 1
print("PLAID CLAMPED VERTS", _n)
PARTS[plaid.name] = dict(cls="cloth", material="wool_plaid")
print("PLAID SIM", round(T_PLAID, 1), "s")

# ============================ collision proxies (manual convex decomposition, sharp corners kept) ============================
def proxy(name, verts_local):
    bm = bmesh.new()
    for p in verts_local: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); ob = D.objects.new(name, me); C_P.objects.link(ob)
    ob.parent = root; ob.display_type = "WIRE"; ob.hide_render = True; return ob
def boxv(x0, x1, y0, y1, z0, z1): return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
UCX = []
UCX.append(proxy("UCX_SM_Sofa_Body_01", boxv(-XI, XI, 0.0, BACK_Y0 + 0.02, 0.0, DECK_T)))
UCX.append(proxy("UCX_SM_Sofa_Body_02", boxv(-W/2, W/2, BACK_Y0, DEP, 0.0, BACK_TOP)))
for s, k in ((-1, 3), (1, 5)):
    x0, x1 = sorted((s*XI, s*(W/2)))
    UCX.append(proxy(f"UCX_SM_Sofa_Body_0{k}", boxv(x0, x1, 0.0, DEP - 0.02, 0.0, ROLL_CZ - 0.035)))
    pr = arm_prof(s); hull = [(x, y, z) for x, z in pr if z >= ROLL_CZ - 0.105 for y in (0.0, DEP - 0.02)]
    UCX.append(proxy(f"UCX_SM_Sofa_Body_0{k+1}", hull))
for ob, *_ in CUSH:
    vs = [(ob.matrix_world @ v.co) - SOFA_O for v in ob.data.vertices]
    UCX.append(proxy("UCX_" + ob.name + "_01", vs))
bpy.context.view_layer.update()

# ============================ masses / COM / physics data ============================
DENS = dict(upholstered_frame=60.0, oak=700.0, foam_cushion=45.0, fibre_back=22.0, feather_pillow=30.0)
PHYS = dict(spec="docs/physics_spec_v1.md", units="SI", sofa_origin_world=list(SOFA_O), parts={}, colliders=[u.name for u in UCX])
def vol_com(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(Matrix.Translation(-SOFA_O) @ ob.matrix_world)
    V_ = 0.0; C_ = Vector()
    for f in bm.faces:
        vs = [l.vert.co for l in f.loops]
        for i in range(1, len(vs) - 1):
            a, b_, c = vs[0], vs[i], vs[i+1]; v6 = a.dot(b_.cross(c))/6.0; V_ += v6; C_ += v6*(a + b_ + c)/4.0
    nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    return V_, (C_/V_ if abs(V_) > 1e-9 else Vector()), nm
TOT_M = 0.0; TOT_C = Vector()
for name, info in PARTS.items():
    ob = O[name]; V_, C_, nm = vol_com(ob); key = info["material"]
    if key == "wool_plaid":
        mass = 0.350*pw*pl; info.update(volume_m3=round(V_, 5), area_m2=round(pw*pl, 3), gsm=350, mass_kg=round(mass, 3))
    else:
        mass = V_*DENS[key]; info.update(volume_m3=round(V_, 5), density=DENS[key], mass_kg=round(mass, 3))
    info["com_sofa_local"] = [round(x, 4) for x in C_]; info["non_manifold_edges"] = nm
    TOT_M += mass; TOT_C += mass*C_
    ob["physics"] = json.dumps(info); PHYS["parts"][name] = info
PHYS["total_mass_kg"] = round(TOT_M, 2); PHYS["com_sofa_local"] = [round(x, 4) for x in TOT_C/TOT_M]
PHYS["density_notes"] = dict(upholstered_frame="composite: pine frame ~7 % vol x 520 + springs/webbing ~8 kg/m3 + fibre/foam wrap ~15 -> 60 kg/m3",
                             foam_cushion="HR foam 35 kg/m3 + corduroy cover/fibre wrap -> 45", fibre_back="polyester fibre fill 18 + cover -> 22",
                             feather_pillow="feathers/down 25 + cover -> 30", oak=700, wool_plaid="350 g/m2")
PHYS["contact"] = dict(fabric_vs_skin=dict(friction=0.8, restitution=0.05), fabric_vs_wood=dict(friction=0.55, restitution=0.05),
                       wood_legs_vs_floor=dict(friction=0.45, restitution=0.1), collision_margin_m=0.001)
PHYS["soft"] = {"seat_cushion": dict(model="FEM NeoHookean", young_kPa=25.0, note="HR foam core + fibre wrap; raised from 9 kPa after the 47.7 kg Apot ragdoll bottomed the 9 kPa cushion out", poisson=0.30, damping=0.6, blender_softbody=dict(goal_stiffness=0.75, goal_damping=0.35)),
                "back_cushion": dict(model="FEM NeoHookean", young_kPa=4.0, poisson=0.25, damping=0.7, blender_softbody=dict(goal_stiffness=0.45, goal_damping=0.45)),
                "throw_cushion": dict(model="FEM NeoHookean", young_kPa=2.5, poisson=0.20, damping=0.8, blender_softbody=dict(goal_stiffness=0.35, goal_damping=0.5))}
PHYS["cloth"] = {"plaid": dict(gsm=350, size_m=[pw, pl], blender=dict(quality=8, vertex_mass=0.25, tension=18, compression=18, shear=8, bending=1.2,
                 air_damping=1.5, self_collision=True, collision_distance=0.004), frames_settled=int(os.environ.get("PLAID_FRAMES", "70")), sim_seconds=round(T_PLAID, 1))}
PHYS["frame"] = dict(cls="rigid (static in the room; active if pushed)", proxies="UCX boxes + convex arm rolls, 1 mm margin, corners not rounded")
PHYS["bench_geometry"] = dict(deck_top=DECK_T, seat_cushion_dims=[SEAT_W - 0.006, SEAT_D, SEAT_TH], seat_cushion_centres_local=[[-XI + SEAT_W*(i + 0.5), SEAT_YC] for i in range(3)],
                              seat_y0=SEAT_Y0, seat_y1=SEAT_Y0 + SEAT_D, arm_inner_x=XI, width=W, depth=DEP, arm_top_z=ROLL_CZ + ROLL_R,
                              arm_roll_centre=[ROLL_CX, ROLL_CZ], arm_roll_r=ROLL_R, arm_block_top=ROLL_CZ, legs_h=LEG_H,
                              back_frame_y0=BACK_Y0, back_frame_top=BACK_TOP, back_cushion_centre=[0.0, BACK_Y0 + 0.005 - 0.012, DECK_T + SEAT_TH + BC_H/2 + 0.01],
                              back_cushion_half=[XI, BC_TH/2, BC_H/2], back_cushion_tilt_deg=BC_TILT, throw_cushion_dims=[0.50, 0.50, 0.13])
PHYS["dimensions_m"] = dict(overall_length=W, overall_depth=DEP, back_height=round(DECK_T + SEAT_TH + BC_H*math.cos(math.radians(BC_TILT)) + 0.01, 3),
                            arm_height=ROLL_CZ + ROLL_R, arm_width=ARMW, seat_height_uncompressed=DECK_T + SEAT_TH, seat_depth_usable=round(BACK_Y0 - BC_TH/2 - SEAT_Y0, 3),
                            seat_cushion=[round(SEAT_W - 0.006, 3), SEAT_D, SEAT_TH], legs=LEG_H, v2=dict(length=2.70, depth=1.05, back_height=0.97, arm_height=0.70, arm_width=0.30, seat_height=0.48, seat_cushion=[0.694, 0.83, 0.20], legs=0.10), v1=dict(length=2.10, depth=0.95, back_height=0.94, arm_height=0.64, arm_width=0.22, seat_height=0.49, seat_cushion=[0.55, 0.70, 0.15]))
json.dump(PHYS, open(ROOT + "/docs/physics/sofa_v3.json", "w"), indent=1)
print("MASS", PHYS["total_mass_kg"], "COM", PHYS["com_sofa_local"])

# ============================ cameras ============================
C_CAM = D.collections["COL_Cameras"]
def newcam(name, loc, target, lens, ev, wb=None):
    if name in O: O.remove(O[name], do_unlink=True)
    cd = D.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01; cd.clip_end = 5000
    co = D.objects.new(name, cd); C_CAM.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); co["exposure"] = ev
    if wb: co["wb"] = wb
newcam("CAM_Sofa_FromWindow", (9.55, -0.35, 1.40), (SOFA_O.x - 0.10, SOFA_O.y + 0.45, 0.60), 30, 1.6, 5000)
newcam("CAM_Sofa_Front", (SOFA_O.x + 0.15, SOFA_O.y - 3.30, 1.30), (SOFA_O.x, SOFA_O.y + 0.50, 0.60), 32, 1.6, 5000)   # v2: 26 mm from 1.10 m (low + wide = small read)
# ref-matched camera: solved from the window (1.50 x 1.32 m) position/size in refs/salon_vue1 -> same spot as CAM_Salon_FromEntry,
# yaw 17.2 deg further left, pitch -8 deg, 22 mm
_ce = O["CAM_Salon_FromEntry"]
if "CAM_Salon_RefMatch" in O: O.remove(O["CAM_Salon_RefMatch"], do_unlink=True)
_cd = D.cameras.new("CAM_Salon_RefMatch"); _cd.lens = 22; _cd.sensor_width = 36; _cd.clip_start = 0.01
_co = D.objects.new("CAM_Salon_RefMatch", _cd); C_CAM.objects.link(_co); _co.location = (3.8, -0.15, 1.22); _co.rotation_euler = (math.radians(82.0), 0, math.radians(-72.8))
for k_ in _ce.keys(): _co[k_] = _ce[k_]
newcam("CAM_Close_SofaArm", tuple(SOFA_O + Vector((W/2 + 0.50, -0.70, 0.86))), tuple(SOFA_O + Vector((W/2 - 0.20, 0.10, 0.55))), 38, 1.8, 5000)
newcam("CAM_Close_Plaid", tuple(SOFA_O + Vector((-W/2 + 1.05, -1.0, 1.12))), tuple(SOFA_O + Vector((-W/2 + 0.28, 0.40, 0.52))), 32, 1.8, 5000)

bpy.context.preferences.filepaths.save_version = 0
OUT = os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_v8_sofa.blend")
for m in list(D.materials):
    if m.users == 0: D.materials.remove(m)
sc.frame_start, sc.frame_end = 1, 250; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
ids = {root} | {o for o in O if o.parent == root}
for o in list(ids):
    if o.type == "MESH": ids |= {o.data} | {m for m in o.data.materials if m}
bpy.data.libraries.write(ROOT + "/work/assets/sofa_v3.blend", ids | {C_S, C_P}, path_remap="RELATIVE_ALL", compress=True)
print("SAVED OK", OUT, "in", round(time.time() - T0, 1), "s")
