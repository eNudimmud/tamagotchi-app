# STEP 3e: salon sofa v4 - JD t170u: hyper-realistic ("un peu floppy avec legere memoire de forme, un vrai canape, pas ce truc des Sims").
# Same v3 dimensions/placement. Sewn-cover cloth sims (pressure + gravity + seam shrink + sitter dents), voxel-remeshed upholstered skin with
# gathered scroll-arm pleats, welt piping with twisted-cord UV, geometric double topstitching, true-scale Poly Haven scans with sheen/wear/fade/lint,
# twill wool plaid with fibre fuzz.  blender -b work/grenier_shell_v5.blend -P scripts/step3e_sofa_v4.py -> work/grenier_v9_sofa.blend + work/assets/sofa_v4.blend
# (v3 header:)
# (was step3c v2:) Same construction as step3a (ochre corduroy,
# rolled arms, cloth-pressure-inflated loose cushions, piping, cloth-sim tartan plaid, 2 throw cushions) rebuilt with
# ref-derived proportions (refs/salon_vue1+2): 2.70 x 1.05 x 1.00 m, 0.30 m rolled arms, 0.20 m seat cushions, deep seat.
# Real-world sizes are kept for texel density, piping, legs, throw cushions and plaid (NOT a uniform scale).
# blender -b work/grenier_shell_v5.blend -P scripts/step3d_sofa_v3.py   -> work/grenier_v8_sofa.blend + work/assets/sofa_v3.blend
# then: scripts/step3a2_brass_f82.py on v9
import bpy, bmesh, math, random, os, json, time
from mathutils import Vector, Matrix, Euler
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
_c = open(ROOT + "/scripts/step2c_functional.py").read()
exec(_c.split("# ============================ materials ============================")[0])
exec(_c.split("# ============================ geometry helpers (local frame M) ============================")[1].split("# ============================ remove old placeholder")[0])
random.seed(70); T0 = time.time()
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
SEAT_TH, SEAT_D, SEAT_Y0 = 0.20, 0.87, 0.005           # seat cushion thickness / depth / front -> nominal 0.44, crown ~0.54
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

# ============================ materials (v4: photoreal upholstery) ============================
# Poly Haven scans used at their TRUE size (ph_tex.json 'dimensions'): ribbed_corduroy 266 mm (~76 wales -> 3.5 mm wale;
# v1-v3 tiled it at 1.60 m = 21 mm wales, a big part of the 'Sims' read), poly_wool_herringbone 270 mm, rough_linen ~300 mm.
def comb(nb, s):
    c = nb.n("ShaderNodeCombineXYZ"); nb.l(s, c.inputs[0]); nb.l(s, c.inputs[1]); nb.l(s, c.inputs[2]); return c.outputs[0]
def attr(nb, name):
    a = nb.n("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = "GEOMETRY"; return a.outputs["Fac"]
def sstep(nb, x, e0, e1):
    return nb.math("SMOOTH_MIN", nb.math("MAXIMUM", nb.math("DIVIDE", nb.math("SUBTRACT", x, e0), e1 - e0), 0.0), 1.0, clamp=True) if False else \
           nb.math("MINIMUM", nb.math("MAXIMUM", nb.math("DIVIDE", nb.math("SUBTRACT", x, e0), e1 - e0), 0.0), 1.0)
def fabric4(name, tex, tile_m, tint, sheen, rough=0.86, nstr=1.0, contrast=1.15, wear=True, fade=True, lint=True, sheen_tint=None):
    """Upholstery: scan albedo luminance x dye tint, Principled sheen (pile fuzz), brushed-pile blotches (sheen + value),
    per-vertex 'wear' (crushed/pilled pile, grease) and 'fade' (sun from the east window) attributes, lint specks."""
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    tc = nb.n("ShaderNodeTexCoord"); mp = nb.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/tile_m, 1/tile_m, 1)
    nb.l(tc.outputs["UV"], mp.inputs["Vector"]); V_ = mp.outputs["Vector"]
    d = img(nb, f"{TEX}/{tex}/diff.jpg", V_); r = img(nb, f"{TEX}/{tex}/rough.jpg", V_, True)
    nm = img(nb, f"{TEX}/{tex}/nor.jpg", V_, True); ao = img(nb, f"{TEX}/{tex}/ao.jpg", V_, True)
    gp = nb.n("ShaderNodeNewGeometry").outputs["Position"]
    g_ = nb.n("ShaderNodeRGBToBW"); nb.l(d.outputs["Color"], g_.inputs[0])
    lum = nb.math("POWER", nb.math("MULTIPLY", g_.outputs[0], 1.7), contrast)
    col = nb.mix(1.0, comb(nb, lum), tint, "MULTIPLY")
    bp = nb.n("ShaderNodeTexNoise", Scale=5.0, Detail=4.0, Roughness=0.55, Distortion=0.8); nb.l(gp, bp.inputs["Vector"])
    pile = nb.math("MULTIPLY", nb.math("SUBTRACT", bp.outputs["Fac"], 0.5), 2.0)             # brushed pile -1..1 (~10-25 cm blotches)
    col = nb.mix(1.0, col, comb(nb, nb.math("ADD", 1.0, nb.math("MULTIPLY", pile, 0.09))), "MULTIPLY")
    mac = nb.n("ShaderNodeTexNoise", Scale=1.3, Detail=2.0); nb.l(gp, mac.inputs["Vector"])
    col = nb.mix(1.0, col, comb(nb, nb.math("ADD", 0.93, nb.math("MULTIPLY", mac.outputs["Fac"], 0.14))), "MULTIPLY")   # dye lot drift
    col = nb.mix(0.75, col, ao.outputs["Color"], "MULTIPLY")
    rr = nb.math("ADD", nb.math("MULTIPLY", r.outputs["Color"], 0.25), rough - 0.12)
    sw = nb.math("ADD", sheen, nb.math("MULTIPLY", pile, 0.22))
    bump_h = None
    if wear:
        wm = attr(nb, "wear")
        vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 620.0; nb.l(gp, vor.inputs["Vector"])   # ~1.6 mm pills
        pill = nb.math("MULTIPLY", nb.math("LESS_THAN", vor.outputs["Distance"], 0.23), nb.math("GREATER_THAN", vor.outputs["Color"], 0.35))
        pill = nb.math("MULTIPLY", pill, sstep(nb, wm, 0.25, 0.75))
        col = nb.mix(nb.math("MULTIPLY", wm, 0.75), col, nb.mix(1.0, col, (1.20, 1.13, 1.05), "MULTIPLY"))   # crushed pile reads lighter
        col = nb.mix(nb.math("MULTIPLY", pill, 0.85), col, nb.mix(1.0, col, (1.38, 1.30, 1.18), "MULTIPLY"))
        col = nb.mix(nb.math("MULTIPLY", wm, 0.16), col, (0.12, 0.09, 0.06))                                 # hand/skin grease
        sw = nb.math("SUBTRACT", sw, nb.math("MULTIPLY", wm, 0.30)); rr = nb.math("SUBTRACT", rr, nb.math("MULTIPLY", wm, 0.10))
        bump_h = nb.math("MULTIPLY", pill, 1.0)
    if fade:
        fm = attr(nb, "fade"); hs = nb.n("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.55; hs.inputs["Value"].default_value = 1.18
        nb.l(col, hs.inputs["Color"]); col = nb.mix(nb.math("MULTIPLY", fm, 0.9), col, hs.outputs["Color"])
    if lint:   # sparse lint / fluff specks and the odd pale hair-like fleck
        lv = nb.n("ShaderNodeTexVoronoi"); lv.inputs["Scale"].default_value = 140.0; nb.l(gp, lv.inputs["Vector"])
        sp = nb.math("MULTIPLY", nb.math("LESS_THAN", lv.outputs["Distance"], 0.045), nb.math("GREATER_THAN", lv.outputs["Color"], 0.93))
        col = nb.mix(nb.math("MULTIPLY", sp, 0.9), col, (0.62, 0.60, 0.56))
        bump_h = sp if bump_h is None else nb.math("ADD", bump_h, sp)
    nb.l(col, b.inputs["Base Color"]); nb.l(rr, b.inputs["Roughness"])
    nb.l(sw, b.inputs["Sheen Weight"]); b.inputs["Sheen Roughness"].default_value = 0.32
    b.inputs["Sheen Tint"].default_value = (*(sheen_tint or [min(1, c*1.6 + 0.1) for c in tint]), 1)
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstr; nb.l(nm.outputs["Color"], nmap.inputs["Color"])
    nrm = nmap.outputs["Normal"]
    if bump_h is not None:
        bu = nb.n("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.35; bu.inputs["Distance"].default_value = 0.0006
        nb.l(bump_h, bu.inputs["Height"]); nb.l(nrm, bu.inputs["Normal"]); nrm = bu.outputs["Normal"]
    nb.l(nrm, b.inputs["Normal"])
    return m
def piping_mat(name, tint):
    """bias-cut corduroy over a twisted cord: UV u runs along the pipe in twist pitches (4.5 mm), v around it"""
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord").outputs["UV"]; sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(uv, sp.inputs[0])
    tw = nb.math("FRACT", nb.math("ADD", sp.outputs["X"], nb.math("MULTIPLY", sp.outputs["Y"], 2.0)))
    ridge = nb.math("ABSOLUTE", nb.math("SUBTRACT", nb.math("MULTIPLY", tw, 2.0), 1.0))                       # 2 helical strands
    wl = nb.math("ABSOLUTE", nb.math("SINE", nb.math("MULTIPLY", nb.math("ADD", sp.outputs["X"], nb.math("MULTIPLY", sp.outputs["Y"], -6.0)), 6.283)))  # bias wales
    h = nb.math("ADD", nb.math("MULTIPLY", ridge, 0.7), nb.math("MULTIPLY", wl, 0.3))
    gp = nb.n("ShaderNodeNewGeometry").outputs["Position"]; mac = nb.n("ShaderNodeTexNoise", Scale=5.0, Detail=3.0); nb.l(gp, mac.inputs["Vector"])
    v = nb.math("ADD", 0.80, nb.math("MULTIPLY", h, 0.22)); v = nb.math("MULTIPLY", v, nb.math("ADD", 0.92, nb.math("MULTIPLY", mac.outputs["Fac"], 0.16)))
    col = nb.mix(1.0, comb(nb, v), tint, "MULTIPLY"); wm = attr(nb, "wear")
    col = nb.mix(nb.math("MULTIPLY", wm, 0.8), col, nb.mix(1.0, col, (1.3, 1.22, 1.1), "MULTIPLY"))
    nb.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.78
    b.inputs["Sheen Weight"].default_value = 0.55; b.inputs["Sheen Roughness"].default_value = 0.3; b.inputs["Sheen Tint"].default_value = (0.75, 0.55, 0.35, 1)
    bu = nb.n("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.6; bu.inputs["Distance"].default_value = 0.0008; nb.l(h, bu.inputs["Height"]); nb.l(bu.outputs["Normal"], b.inputs["Normal"])
    return m
def thread_mat(name, col):
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord").outputs["Generated"]; sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(uv, sp.inputs[0])
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.55
    b.inputs["Sheen Weight"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.0
    return m
CORD = fabric4("MAT7_Fabric_CorduroyOchre", "ribbed_corduroy", 0.266, (0.34, 0.175, 0.060), 0.65, rough=0.86, nstr=1.1, contrast=1.15)
PIPE = piping_mat("MAT7_Fabric_CorduroyPiping", (0.33, 0.168, 0.058))
THREAD = thread_mat("MAT7_Thread_Poly_Ochre", (0.30, 0.17, 0.07))
WOOLC = fabric4("MAT7_Fabric_WoolHerringbone_Sage", "poly_wool_herringbone", 0.270, (0.22, 0.26, 0.19), 0.5, rough=0.88, nstr=0.9, wear=False)
LINEN = fabric4("MAT7_Fabric_Linen_Rust", "rough_linen", 0.30, (0.15, 0.050, 0.024), 0.35, rough=0.86, nstr=0.8, wear=False)
def tartan4(name):
    """wool tartan, real 2/2 twill: yarn pitch 1.6 mm, warp/weft colour chosen by the twill float, raised yarn profile as bump,
    fibre fuzz from hair particles added on the mesh (same material via the emitter UV)"""
    m = fresh(name); nb = NB(m); b = nb.N["Principled BSDF"]
    tc = nb.n("ShaderNodeTexCoord"); sp = nb.n("ShaderNodeSeparateXYZ"); nb.l(tc.outputs["UV"], sp.inputs[0])
    sett = 0.26; yp = 0.0016
    def band(sock):
        f = nb.math("FRACT", nb.math("DIVIDE", sock, sett))
        cr = nb.n("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; E = cr.color_ramp.elements
        stops = [(0.00, (0.17, 0.020, 0.016)), (0.22, (0.018, 0.028, 0.075)), (0.40, (0.17, 0.020, 0.016)), (0.47, (0.030, 0.075, 0.040)),
                 (0.62, (0.17, 0.020, 0.016)), (0.74, (0.36, 0.31, 0.22)), (0.765, (0.17, 0.020, 0.016)), (0.86, (0.018, 0.028, 0.075)), (0.90, (0.17, 0.020, 0.016))]
        E[0].position, E[0].color = stops[0][0], (*stops[0][1], 1); E[1].position, E[1].color = stops[1][0], (*stops[1][1], 1)
        for p_, c_ in stops[2:]:
            e = E.new(p_); e.color = (*c_, 1)
        nb.l(f, cr.inputs[0]); return cr.outputs[0]
    U, Vv = sp.outputs["X"], sp.outputs["Y"]
    warp, weft = band(U), band(Vv)
    iu = nb.math("FLOOR", nb.math("DIVIDE", U, yp)); iv = nb.math("FLOOR", nb.math("DIVIDE", Vv, yp))
    tw = nb.math("LESS_THAN", nb.math("FLOORED_MODULO", nb.math("ADD", iu, iv), 4.0), 2.0)                 # 1 = warp float
    fu = nb.math("SINE", nb.math("MULTIPLY", nb.math("FRACT", nb.math("DIVIDE", U, yp)), 3.1416))
    fv = nb.math("SINE", nb.math("MULTIPLY", nb.math("FRACT", nb.math("DIVIDE", Vv, yp)), 3.1416))
    h = nb.mix(tw, comb(nb, fv), comb(nb, fu))                                                            # yarn crown
    col = nb.mix(tw, weft, warp)
    gp = nb.n("ShaderNodeNewGeometry").outputs["Position"]
    fz = nb.n("ShaderNodeTexNoise", Scale=900.0, Detail=6.0, Roughness=0.7); nb.l(gp, fz.inputs["Vector"])   # fibre-level fuzz
    mac = nb.n("ShaderNodeTexNoise", Scale=4.0, Detail=4.0); nb.l(gp, mac.inputs["Vector"])
    col = nb.mix(1.0, col, comb(nb, nb.math("ADD", 0.80, nb.math("MULTIPLY", fz.outputs["Fac"], 0.35))), "MULTIPLY")
    col = nb.mix(1.0, col, comb(nb, nb.math("ADD", 0.88, nb.math("MULTIPLY", mac.outputs["Fac"], 0.24))), "MULTIPLY")
    hb = nb.n("ShaderNodeRGBToBW"); nb.l(h, hb.inputs[0])
    hh = nb.math("ADD", hb.outputs[0], nb.math("MULTIPLY", fz.outputs["Fac"], 0.35))
    nb.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92
    b.inputs["Sheen Weight"].default_value = 1.0; b.inputs["Sheen Roughness"].default_value = 0.5; b.inputs["Sheen Tint"].default_value = (0.85, 0.75, 0.7, 1)
    bu = nb.n("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.8; bu.inputs["Distance"].default_value = 0.0007; nb.l(hh, bu.inputs["Height"]); nb.l(bu.outputs["Normal"], b.inputs["Normal"])
    return m
PLAIDM = tartan4("MAT7_Fabric_WoolTartan_Twill")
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
# ============================ v4 helpers ============================
from mathutils import noise as MN
from mathutils.bvhtree import BVHTree
def ss(x, a, b):
    t = min(max((x - a)/(b - a), 0.0), 1.0); return t*t*(3 - 2*t)
def sweep(bm_out, pts, r, seg=8, pitch=0.0045, cyclic=True):
    """closed tube along pts (parallel-transport frames, twist-corrected) with UV u = length/pitch, v = around"""
    n = len(pts); P = [Vector(p) for p in pts]
    T = [(P[(i+1) % n] - P[i-1]).normalized() for i in range(n)]
    N = [T[0].orthogonal().normalized()]
    for i in range(1, n):
        q = N[-1] - T[i]*N[-1].dot(T[i]); N.append(q.normalized() if q.length > 1e-9 else T[i].orthogonal().normalized())
    q = N[-1] - T[0]*N[-1].dot(T[0]); q.normalize(); ang = math.atan2(T[0].dot(q.cross(N[0])), q.dot(N[0]))   # residual twist
    uvl = bm_out.loops.layers.uv.verify(); rings = []; L = [0.0]
    for i in range(1, n): L.append(L[-1] + (P[i] - P[i-1]).length)
    Ltot = L[-1] + (P[0] - P[-1]).length
    for i in range(n):
        a0 = ang*i/n; Ni = Matrix.Rotation(a0, 3, T[i]) @ N[i]; Bi = T[i].cross(Ni)
        rings.append([bm_out.verts.new(P[i] + r*(math.cos(2*math.pi*k/seg)*Ni + math.sin(2*math.pi*k/seg)*Bi)) for k in range(seg)])
    for i in range(n):
        j = (i + 1) % n; u0, u1 = L[i]/pitch, (L[i] + (P[j] - P[i]).length)/pitch
        for k in range(seg):
            k1 = (k + 1) % seg
            f = bm_out.faces.new((rings[i][k], rings[j][k], rings[j][k1], rings[i][k1]))
            for l, uv in zip(f.loops, ((u0, k/seg), (u1, k/seg), (u1, (k+1)/seg), (u0, (k+1)/seg))): l[uvl].uv = uv
def resample(pts, step):
    P = [Vector(p) for p in pts]; P.append(P[0]); out = [P[0].copy()]; acc = 0.0
    for a, b in zip(P[:-1], P[1:]):
        seg_ = (b - a).length; t = step - acc
        while t <= seg_:
            out.append(a + (b - a)*(t/seg_)); t += step
        acc = (acc + seg_) % step
    return out[:-1] if (out[-1] - out[0]).length < step*0.5 else out
def spindle(bm_out, p, t, nrm, half=0.0016, rad=0.00042):
    """one stitch: thread spindle along t, flattened against the fabric (6 tris + 6 tris, closed)"""
    b = t.cross(nrm).normalized(); a = p - t*half; c = p + t*half
    ring = [bm_out.verts.new(p + rad*(math.cos(k*math.pi/3)*b*1.3 + math.sin(k*math.pi/3)*nrm*0.7)) for k in range(6)]
    va, vc = bm_out.verts.new(a), bm_out.verts.new(c)
    for k in range(6):
        k1 = (k + 1) % 6; bm_out.faces.new((va, ring[k1], ring[k])); bm_out.faces.new((vc, ring[k], ring[k1]))
def wear_fade(p, n, kind, idx=0):
    """sofa-local point/normal -> (wear 0..1, fade 0..1). Window (sun) is east = +x."""
    nz = MN.noise(Vector((p.x*9, p.y*9, p.z*9)) + Vector((3.1*idx, 0, 0)))*0.5 + 0.5
    w = 0.0
    if kind == "body":
        armx = ss(abs(p.x), XI - 0.03, XI + 0.02)
        w = max(w, armx*ss(-p.y, -0.10, -0.01)*ss(p.z, ROLL_CZ - 0.16, ROLL_CZ - 0.02))                 # arm fronts (hands)
        w = max(w, 0.55*armx*ss(p.z, ROLL_CZ + 0.06, ROLL_CZ + 0.15)*ss(-p.y, -0.75, -0.30))           # arm tops (forearms)
        w = max(w, 0.45*ss(-p.y, -0.05, 0.0)*ss(p.z, DECK_T - 0.06, DECK_T)*(1 - armx))                 # deck front lip (calves)
    elif kind == "seat":
        w = max(w, ss(-p.y, -SEAT_Y0 - 0.10, -SEAT_Y0 - 0.01)*ss(p.z, DECK_T + 0.12, DECK_T + 0.24))   # front top edge (legs)
        w = max(w, (0.42 if idx != 1 else 0.2)*ss(p.z, DECK_T + 0.20, DECK_T + 0.27)*ss(-abs(p.y - 0.40), -0.30, -0.05))   # sat-on zones
    elif kind == "back":
        w = max(w, 0.3*ss(p.z, 0.70, 0.80)*(1 - ss(p.z, 0.92, 1.0))*ss(-p.y, -0.80, -0.68))
    w = min(1.0, w*(0.55 + 0.9*nz))
    sun = ss(p.x, -0.6, W/2) * min(1.0, 0.25 + 0.75*max(n.x, 0.0) + 0.45*max(n.z, 0.0))
    return w, sun*0.85
def paint(ob, kind, idx=0):
    bpy.context.view_layer.update()
    me = ob.data; mw = ob.matrix_world; R = mw.to_3x3().normalized(); inv = RW.inverted()
    aw = me.attributes.new("wear", "FLOAT", "POINT"); af = me.attributes.new("fade", "FLOAT", "POINT")
    for v in me.vertices:
        p = inv @ (mw @ v.co); n = (R @ v.normal).normalized()
        w, f = wear_fade(p, n, kind, idx); aw.data[v.index].value = w; af.data[v.index].value = f
def add_col(objs, on=True):
    for o in objs:
        if on:
            if "col" not in o.modifiers:
                cm = o.modifiers.new("col", "COLLISION"); cm.settings.thickness_outer = 0.003; cm.settings.cloth_friction = 10.0
        elif "col" in o.modifiers: o.modifiers.remove(o.modifiers["col"])

PARTS = {}
# ============================ frame / upholstered body: one sewn skin, not bevelled boxes ============================
# blockout prisms (same v3 profile) -> voxel remesh 9 mm (one continuous skin, soft creases where panels meet) -> Laplacian-ish smoothing
# (wadding over the frame rounds every edge, no bevel facets) -> rescaled to the exact v3 bbox -> displacement: low-frequency
# unevenness, sparse tension wrinkles, and radial gathered pleats on the scroll-arm fronts (arm-front faces subdivided to ~3 mm first).
bm = bmesh.new(); ML = Matrix.Identity(4); ZB = LEG_H; XI = W/2 - ARMW
prism(bm, [(0.0, ZB), (BACK_Y0 + 0.02, ZB), (BACK_Y0 + 0.02, DECK_T), (0.03, DECK_T), (0.005, DECK_T - 0.03), (0.0, DECK_T - 0.07)], -XI - 0.005, XI + 0.005, ML, "x")
prism(bm, [(BACK_Y0, ZB), (DEP, ZB), (DEP, BACK_TOP - 0.06), (DEP - 0.03, BACK_TOP - 0.01), (DEP - 0.08, BACK_TOP), (BACK_Y0 + 0.08, BACK_TOP - 0.01),
           (BACK_Y0 + 0.04, BACK_TOP - 0.05), (BACK_Y0 + 0.02, ZB + 0.30)], -W/2 + 0.004, W/2 - 0.004, ML, "x")
def arm_prof(s):
    cx, cz, R = s*ROLL_CX, ROLL_CZ, ROLL_R
    pts = [(s*XI, ZB), (s*XI, cz - 0.035)]
    for i in range(1, 14):
        a = math.radians(180 - 200*i/13); pts.append((cx + s*R*math.cos(a), cz + R*math.sin(a)))
    pts.append((s*(W/2 - 0.012), cz - 0.095)); pts.append((s*(W/2 - 0.012), ZB))
    return pts
for s in (-1, 1): prism(bm, arm_prof(s), 0.0, DEP - 0.02, ML, "y")
body = mk(bm, "SM_Sofa_Body", [CORD], coll=C_S, uv=False)
activate(body)
md = body.modifiers.new("rm", "REMESH"); md.mode = "VOXEL"; md.voxel_size = 0.009; bpy.ops.object.modifier_apply(modifier=md.name)
md = body.modifiers.new("sm", "SMOOTH"); md.factor = 0.6; md.iterations = 16; bpy.ops.object.modifier_apply(modifier=md.name)
bm = bmesh.new(); bm.from_mesh(body.data)
lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
tlo, thi = Vector((-W/2, 0.0, ZB)), Vector((W/2, DEP, BACK_TOP))
for v in bm.verts:
    for a in range(3): v.co[a] = tlo[a] + (v.co[a] - lo[a])*(thi[a] - tlo[a])/(hi[a] - lo[a])
bm.normal_update()
reg = [f for f in bm.faces if abs(f.calc_center_median().x) > XI - 0.03 and f.calc_center_median().y < 0.05 and f.normal.y < -0.35 and f.calc_center_median().z > ROLL_CZ - ROLL_R - 0.10]
eds = list({e for f in reg for e in f.edges})
bmesh.ops.subdivide_edges(bm, edges=eds, cuts=2, use_grid_fill=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.normal_update()
random.seed(64); PH = [random.uniform(0, 6.28) for _ in range(2)]
for v in bm.verts:
    p = v.co; n = v.normal; d = 0.0
    d += 0.0022*MN.noise(p*2.4 + Vector((7.0, 1.0, 3.0)))                                          # wadding unevenness
    ax = max(range(3), key=lambda i: abs(n[i])); dr = {0: Vector((0.0, 0.35, 1.0)), 1: Vector((1.0, 0.0, 0.45)), 2: Vector((1.0, 0.6, 0.0))}[ax].normalized()
    wr = math.sin(2*math.pi*p.dot(dr)/0.038 + 2.6*MN.noise(p*5.0)); d += 0.0011*wr*ss(MN.noise(p*2.2 + Vector((2.0, 5.0, 1.0))), 0.05, 0.45)   # tension wrinkles
    if abs(p.x) > XI - 0.05 and p.y < 0.06 and n.y < -0.3:                                         # scroll-arm front: gathered pleats
        s = 1 if p.x > 0 else -1; rx, rz = p.x - s*ROLL_CX, p.z - ROLL_CZ; r = math.hypot(rx, rz); th = math.atan2(rz, rx*s)
        mf = ss(-n.y, 0.3, 0.85)
        mr = ss(r, 0.022, 0.06)*(1 - ss(r, ROLL_R - 0.015, ROLL_R + 0.025))*ss(rz, -ROLL_R*0.85, -ROLL_R*0.35)
        c = 0.5 + 0.5*math.cos(19*th + PH[s > 0] + 0.9*MN.noise(p*14.0))
        d -= mf*mr*0.0055*(0.75 + 0.5*MN.noise(p*6.0 + Vector((1, 1, 1))))*(1 - c**1.6)
        d -= mf*0.006*math.exp(-(r/0.028)**2)                                                       # gathered centre
    v.co += n*d
bm.normal_update(); bm.to_mesh(body.data); bm.free()
for p in body.data.polygons: p.use_smooth = True
uv_box(body); link(body); paint(body, "body")
PARTS[body.name] = dict(cls="rigid_frame", material="upholstered_frame")
# welt piping round each arm front, laid ON the final skin (BVH nearest), with a twisted-cord UV
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())   # body's mesh coords = sofa-local (parent = root, identity inverse)
pb = bmesh.new()
for s in (-1, 1):
    outline = [Vector((x*0.985 + s*(W/2)*0.015, -0.01, max(z, ZB + 0.02))) for x, z in arm_prof(s)]
    pts = resample(smooth_pts(outline, 1), 0.006); pts = smooth_pts(pts, 3); out = []
    for q in pts:
        loc, nrm, _, _ = bvh.find_nearest(q); out.append(loc + nrm*0.0045*0.55)
    sweep(pb, smooth_pts(out, 2), 0.0045, seg=10)
pip = mk(pb, "SM_Sofa_Piping", [PIPE], coll=C_S, smooth_angle=80, uv=False); link(pip); paint(pip, "body")
PARTS[pip.name] = dict(cls="rigid_frame", material="upholstered_frame")
lb = bmesh.new()
for x in (-W/2 + 0.06, 0.0, W/2 - 0.06):
    for y in (0.06, DEP - 0.07):
        if x == 0.0 and y < 0.5: continue
        bmesh.ops.create_cone(lb, cap_ends=True, segments=4, radius1=0.026*1.414, radius2=0.033*1.414, depth=LEG_H + 0.004,
                              matrix=Matrix.Translation((x, y, (LEG_H + 0.004)/2)) @ Matrix.Rotation(math.pi/4, 4, "Z"))
legs = mk(lb, "SM_Sofa_Legs", [LEGW], coll=C_S, bevel_w=0.002, smooth_angle=30, uv=True); link(legs)
PARTS[legs.name] = dict(cls="rigid_frame", material="oak")
print("BODY tris", sum(len(p.vertices) - 2 for p in body.data.polygons), round(time.time() - T0, 1))

# ============================ cushions: sewn covers, cloth sim with internal pressure + gravity ============================
# Each cover = closed quad lattice (12 mm). Seam rows shrink 5-8 % (shrink_max on vertex group SEAM) -> puckering / tension wrinkles at the
# piping; pressure is low enough that the bag sags under gravity (bellied, top-heavy, slight front overhang) instead of a balloon.
# Seats: a 'sitter' ellipsoid presses the outer seats ~4.5 cm (middle ~2 cm), lifts, and the cover is frozen 4 frames later
# -> body-shaped dents with radial compression wrinkles. Backs: weak pressure + gravity tilted 12 deg towards the frame -> they slump
# against it, unevenly (random tilt/yaw/pressure per cushion).
CUSH = []
def cushion4(name, dims, loc, rot, mat, pressure, seams, frames=62, cols=(), sitter=None, shrink=0.06, h=0.012, grav=(0, 0, -9.81), kind="seat", idx=0, bend=0.05):
    bm, info = gridbox(dims, h); nx, ny, nz = info["n"]
    me = D.meshes.new(name); bm.to_mesh(me); bm.free(); ob = D.objects.new(name, me); C_S.objects.link(ob)
    ob.location = RW @ Vector(loc); ob.rotation_euler = rot; me.materials.append(mat)
    vg = ob.vertex_groups.new(name="SEAM"); rings = []
    for k in seams:
        kk = {"top": nz, "bot": 0, "mid": nz//2}[k]; rr = info["ring"](kk); rings.append(rr); vg.add(rr, 1.0, "REPLACE")
        for k2 in (kk - 1, kk + 1):
            if 0 <= k2 <= nz: vg.add(info["ring"](k2), 0.45, "REPLACE")
    bpy.context.view_layer.update(); add_col(cols, True); st = None
    if sitter:
        sx, sy, depth, zt = sitter
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=RW @ Vector((sx, sy, zt + 0.25)))
        st = bpy.context.active_object; st.scale = (0.17, 0.15, 0.09)
        cm = st.modifiers.new("col", "COLLISION"); cm.settings.thickness_outer = 0.003; cm.settings.cloth_friction = 8.0
        zc = zt + 0.09 - depth
        for f, z in ((1, zt + 0.25), (30, zt + 0.25), (42, zc), (52, zc), (58, zt + 0.25)):
            st.location.z = (RW @ Vector((0, 0, z))).z; st.keyframe_insert("location", frame=f)
    g0 = tuple(sc.gravity); sc.gravity = grav
    def s_(md, cs):
        cs.quality = 7; cs.mass = 0.003; cs.tension_stiffness = cs.compression_stiffness = 15; cs.shear_stiffness = 5; cs.bending_stiffness = bend
        cs.use_pressure = True; cs.uniform_pressure_force = pressure; cs.air_damping = 1.0
        cs.vertex_group_shrink = "SEAM"; cs.shrink_min = 0.0; cs.shrink_max = shrink
        md.collision_settings.use_collision = True; md.collision_settings.distance_min = 0.003; md.collision_settings.collision_quality = 3
    t_ = time.time(); run_cloth(ob, frames, s_); sc.gravity = g0
    add_col(cols, False)
    if st: D.objects.remove(st, do_unlink=True)
    print("CUSHION", name, "verts", len(me.vertices), "sim", round(time.time() - t_, 1), "s")
    CUSH.append(dict(ob=ob, rings=rings, info=info, dims=dims, kind=kind, idx=idx)); return ob

SEAT_W = (2*XI)/3
seats, backs = [], []
for i in range(3):
    cx = -XI + SEAT_W*(i + 0.5) + random.uniform(-0.004, 0.004)
    P_ = 0.85*random.uniform(0.9, 1.1); dep = 0.045 if i != 1 else 0.02
    seats.append(cushion4(f"SM_Sofa_SeatCushion_{i+1}", (SEAT_W - 0.008, SEAT_D, SEAT_TH), (cx, SEAT_YC + random.uniform(-0.004, 0.004), DECK_T + SEAT_TH/2 + 0.012),
                          (0, 0, math.radians(random.uniform(-0.8, 0.8))), CORD, P_, ("top", "bot"), cols=[body],
                          sitter=(cx + random.uniform(-0.03, 0.03), SEAT_YC + 0.07, dep, DECK_T + 0.285), shrink=random.uniform(0.055, 0.075), kind="seat", idx=i))
for i in range(3):
    cx = -XI + SEAT_W*(i + 0.5)
    tilt = BC_TILT + random.uniform(-3.0, 3.0); yaw = random.uniform(-2.5, 2.5)
    backs.append(cushion4(f"SM_Sofa_BackCushion_{i+1}", (SEAT_W - 0.012, BC_H, BC_TH), (cx + random.uniform(-0.006, 0.006), BACK_Y0 - BC_TH/2 - 0.03, DECK_T + SEAT_TH + BC_H/2 + 0.10),
                          (math.radians(90 - tilt), 0, math.radians(yaw)), CORD, 0.55*random.uniform(0.85, 1.15), ("top", "bot"), frames=55, cols=[body] + seats,
                          grav=(0, 9.81*math.sin(math.radians(14)), -9.81*math.cos(math.radians(14))), shrink=random.uniform(0.05, 0.07), kind="back", idx=i, bend=0.03))
lean = (0, 9.81*math.sin(math.radians(22)), -9.81*math.cos(math.radians(22)))
cushion4("SM_Sofa_ThrowCushion_Sage", (0.50, 0.50, 0.13), (-0.20, BACK_Y0 - 0.36, DECK_T + SEAT_TH + 0.33), (math.radians(-68), math.radians(-6), math.radians(14)), WOOLC, 1.1,
         ("mid",), frames=50, cols=[body] + seats + backs, shrink=0.05, h=0.011, grav=lean, kind="throw", idx=0, bend=0.08)
cushion4("SM_Sofa_ThrowCushion_Rust", (0.48, 0.48, 0.13), (XI - 0.34, BACK_Y0 - 0.35, DECK_T + SEAT_TH + 0.32), (math.radians(-70), math.radians(5), math.radians(-18)), LINEN, 1.0,
         ("mid",), frames=50, cols=[body] + seats + backs, shrink=0.05, h=0.011, grav=lean, kind="throw", idx=1, bend=0.08)
# piping on every seam ring + double topstitch rows on the boxing strip under the front/top seams
sb = bmesh.new()
for c in CUSH:
    ob = c["ob"]; me = ob.data; mw = ob.matrix_world; inv = RW.inverted(); P = lambda ix: inv @ (mw @ me.vertices[ix].co)
    pbm = bmesh.new()
    for rr in c["rings"]:
        pts = smooth_pts([P(i) for i in rr], 2); sweep(pbm, pts, 0.0040 if c["kind"] != "throw" else 0.0035, seg=8)
    if c["kind"] in ("seat", "back"):
        nz = c["info"]["n"][2]; top = c["info"]["ring"](nz); nxt = c["info"]["ring"](nz - 1)
        A = [P(i) for i in top]; B = [P(i) for i in nxt]
        for fr in (0.50, 0.92):
            row = smooth_pts([a + (b - a)*fr for a, b in zip(A, B)], 2); row = resample(row, 0.0042)
            for k in range(len(row)):
                t = (row[(k + 1) % len(row)] - row[k - 1]).normalized(); dn = None
                j = min(range(len(A)), key=lambda q: (A[q] - row[k]).length_squared); dn = (B[j] - A[j]).normalized()
                nrm = t.cross(dn).normalized()
                ctr = sum(A, Vector())/len(A)
                if nrm.dot(row[k] - ctr) < 0: nrm = -nrm
                spindle(sb, row[k] + nrm*0.0003, t, nrm)
    pm = D.meshes.new(ob.name + "_pip"); pbm.to_mesh(pm); pbm.free()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(RW.inverted() @ mw)
    for p in me.polygons: p.use_smooth = True
    uv_box(ob)   # corduroy wales: box projection in local coords (seat: front-back on top; back: vertical)
    pob = D.objects.new(ob.name + "_Piping", pm); C_S.objects.link(pob); pm.materials.append(PIPE if c["kind"] != "throw" else ob.data.materials[0])
    for p in pm.polygons: p.use_smooth = True
    link(pob); paint(pob, c["kind"], c["idx"]); PARTS[pob.name] = dict(cls="trim", material="upholstered_frame")
    bm.free()
stm = D.meshes.new("SM_Sofa_Stitches"); sb.to_mesh(stm); sb.free(); stob = D.objects.new("SM_Sofa_Stitches", stm); C_S.objects.link(stob); stm.materials.append(THREAD); link(stob)
PARTS[stob.name] = dict(cls="trim", material="thread")
for c in CUSH:
    ob = c["ob"]; ob.vertex_groups.clear(); paint(ob, c["kind"], c["idx"])
    PARTS[ob.name] = dict(cls="soft", material={"seat": "foam_cushion", "back": "fibre_back", "throw": "feather_pillow"}[c["kind"]])
    mw = ob.matrix_world.copy(); link(ob); ob.matrix_world = mw
print("CUSHIONS done", round(time.time() - T0, 1), "stitch tris", len(stm.polygons))

# ============================ plaid: wool twill, 9 mm cloth sim with self-collision, fibre fuzz ============================
pw, pl, h = 1.30, 1.70, 0.009
bm = bmesh.new(); nx_, ny_ = round(pw/h), round(pl/h)
grid = [[bm.verts.new((-pw/2 + pw*i/nx_, -pl/2 + pl*j/ny_, 0)) for j in range(ny_ + 1)] for i in range(nx_ + 1)]
uvl = bm.loops.layers.uv.new()
for i in range(nx_):
    for j in range(ny_):
        f = bm.faces.new((grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]))
        for l in f.loops: l[uvl].uv = (l.vert.co.x + pw/2, l.vert.co.y + pl/2)
for col_ in grid:
    for v in col_: v.co.z = 0.012*math.sin(v.co.x*7.0 + 0.6)*math.sin(v.co.y*5.0) + random.uniform(-0.0015, 0.0015)
me = D.meshes.new("SM_Sofa_Plaid"); bm.to_mesh(me); bm.free(); plaid = D.objects.new("SM_Sofa_Plaid", me); C_S.objects.link(plaid)
me.materials.append(PLAIDM)
plaid.location = RW @ Vector((-W/2 + 0.40, 0.0, 1.12)); plaid.rotation_euler = (0.0, 0.0, math.radians(90 + 12))
bpy.context.view_layer.update()
helpers = []
def helper_plane(name, loc, rot, size):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot); p = bpy.context.active_object; p.name = name
    p.modifiers.new("col", "COLLISION"); helpers.append(p); return p
helper_plane("tmp_floor", (SOFA_O.x, 2.0, 0.0), (0, 0, 0), 6.0)
helper_plane("tmp_partition", (3.72, 2.5, 1.0), (0, math.radians(90), 0), 3.0)
helper_plane("tmp_wallplate", (SOFA_O.x, 3.335, 1.03), (math.radians(90), 0, 0), 4.0)
COLS = [body, legs] + [c["ob"] for c in CUSH]
add_col(COLS, True)
def plaid_setup(md, cs):
    cs.quality = 8; cs.mass = 0.12; cs.tension_stiffness = cs.compression_stiffness = 15; cs.shear_stiffness = 5
    cs.bending_stiffness = 0.35; cs.air_damping = 1.5; cs.tension_damping = cs.compression_damping = 5
    md.collision_settings.use_collision = True; md.collision_settings.distance_min = 0.003; md.collision_settings.collision_quality = 4
    md.collision_settings.use_self_collision = True; md.collision_settings.self_distance_min = 0.0025; md.collision_settings.self_friction = 8
t1 = time.time(); run_cloth(plaid, int(os.environ.get("PLAID_FRAMES", "80")), plaid_setup); T_PLAID = time.time() - t1
add_col(COLS, False)
for p in helpers: D.objects.remove(p, do_unlink=True)
activate(plaid); md = plaid.modifiers.new("thick", "SOLIDIFY"); md.thickness = 0.0035; md.offset = 1.0; md.use_rim = True
bpy.ops.object.modifier_apply(modifier=md.name); bpy.ops.object.shade_smooth()
_mw = plaid.matrix_world; _inv = _mw.inverted(); _n = 0
for v in plaid.data.vertices:
    p = _mw @ v.co; lim = 3.330 if p.z > 0.925 else KNEE_IN_Y - 0.003
    if p.y > lim: p.y = lim; v.co = _inv @ p; _n += 1
print("PLAID SIM", round(T_PLAID, 1), "s; clamped", _n)
mw = plaid.matrix_world.copy(); link(plaid); plaid.matrix_world = mw
ps = plaid.modifiers.new("fuzz", "PARTICLE_SYSTEM"); pset = ps.particle_system.settings; pset.name = "PS_Plaid_WoolFuzz"
pset.type = "HAIR"; pset.count = 90000; pset.hair_length = 0.0035; pset.emit_from = "FACE"; pset.use_even_distribution = True
pset.normal_factor = 1.0; pset.factor_random = 1.6; pset.use_advanced_hair = True; pset.render_type = "PATH"
pset.radius_scale = 0.00006; pset.root_radius = 1.0; pset.tip_radius = 0.15; pset.material_slot = PLAIDM.name; pset.display_percentage = 5
PARTS[plaid.name] = dict(cls="cloth", material="wool_plaid")
print("PLAID tris", sum(len(p.vertices) - 2 for p in plaid.data.polygons))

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
for c in CUSH:
    ob = c['ob']; vs = [(ob.matrix_world @ v.co) - SOFA_O for v in ob.data.vertices]
    UCX.append(proxy("UCX_" + ob.name + "_01", vs))
bpy.context.view_layer.update()

# ============================ masses / COM / physics data ============================
DENS = dict(upholstered_frame=60.0, oak=700.0, foam_cushion=45.0, fibre_back=22.0, feather_pillow=30.0, thread=1300.0)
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
PHYS["soft"] = {"seat_cushion": dict(model="viscoelastic foam, standard linear solid (Zener): E_inf || (E_1 + dashpot eta)", young_kPa_instant=16.0, young_kPa_long_term=6.0,
                    E_inf_kPa=6.0, E_1_kPa=10.0, tau_relax_s=0.5, tau_recovery_s=round(0.5*(16.0/6.0), 2), poisson=0.25, damping_ratio=0.9,
                    note="v3 was elastic Kelvin-Voigt 25 kPa (springy). v4: HR/memory-foam blend + fibre/feather wrap: instant 16 kPa, settles to 6 kPa under load; "
                         "unloaded it creeps back with tau ~1.3 s, so a dent stays visible ~1-3 s",
                    blender_softbody=dict(goal_stiffness=0.55, goal_damping=0.7, plastic=0, note="soft body approximation for animation: lower goal stiffness, high goal damping")),
                "back_cushion": dict(model="fibre fill, standard linear solid", E_inf_kPa=1.5, E_1_kPa=2.5, tau_relax_s=0.8, poisson=0.2, damping_ratio=0.9,
                                     blender_softbody=dict(goal_stiffness=0.35, goal_damping=0.6)),
                "throw_cushion": dict(model="feather/down, standard linear solid", E_inf_kPa=1.0, E_1_kPa=2.0, tau_relax_s=1.0, poisson=0.15, damping_ratio=0.95,
                                      blender_softbody=dict(goal_stiffness=0.25, goal_damping=0.65)),
                "fabric_skin": dict(model="cloth shell over the foam (Blender cloth): tension/compression 15, shear 5, bending 0.05, seam rows shrink 5-8 %",
                                    note="compressing the cushion wrinkles the cover (radial folds around dents)")}
PHYS["cloth"] = {"plaid": dict(gsm=350, size_m=[pw, pl], grid_m=h, blender=dict(quality=8, vertex_mass=0.12, tension=15, compression=15, shear=5, bending=0.35,
                 air_damping=1.5, self_collision=True, collision_distance=0.003), frames_settled=int(os.environ.get("PLAID_FRAMES", "80")), sim_seconds=round(T_PLAID, 1), fuzz="90k hair strands 3.5 mm")}
PHYS["frame"] = dict(cls="rigid (static in the room; active if pushed)", proxies="UCX boxes + convex arm rolls, 1 mm margin, corners not rounded")
PHYS["bench_geometry"] = dict(deck_top=DECK_T, seat_cushion_dims=[SEAT_W - 0.006, SEAT_D, SEAT_TH], seat_cushion_centres_local=[[-XI + SEAT_W*(i + 0.5), SEAT_YC] for i in range(3)],
                              seat_y0=SEAT_Y0, seat_y1=SEAT_Y0 + SEAT_D, arm_inner_x=XI, width=W, depth=DEP, arm_top_z=ROLL_CZ + ROLL_R,
                              arm_roll_centre=[ROLL_CX, ROLL_CZ], arm_roll_r=ROLL_R, arm_block_top=ROLL_CZ, legs_h=LEG_H,
                              back_frame_y0=BACK_Y0, back_frame_top=BACK_TOP, back_cushion_centre=[0.0, BACK_Y0 + 0.005 - 0.012, DECK_T + SEAT_TH + BC_H/2 + 0.01],
                              back_cushion_half=[XI, BC_TH/2, BC_H/2], back_cushion_tilt_deg=BC_TILT, throw_cushion_dims=[0.50, 0.50, 0.13])
PHYS["dimensions_m"] = dict(overall_length=W, overall_depth=DEP, back_height=round(DECK_T + SEAT_TH + BC_H*math.cos(math.radians(BC_TILT)) + 0.01, 3),
                            arm_height=ROLL_CZ + ROLL_R, arm_width=ARMW, seat_height_uncompressed=DECK_T + SEAT_TH, seat_depth_usable=round(BACK_Y0 - BC_TH/2 - SEAT_Y0, 3),
                            seat_cushion=[round(SEAT_W - 0.006, 3), SEAT_D, SEAT_TH], legs=LEG_H, note_v4="same dimensions/placement as v3 (JD validated); seat cushion front 1 cm further forward (overhang); shape now from sewn-cover cloth sims", v2=dict(length=2.70, depth=1.05, back_height=0.97, arm_height=0.70, arm_width=0.30, seat_height=0.48, seat_cushion=[0.694, 0.83, 0.20], legs=0.10), v1=dict(length=2.10, depth=0.95, back_height=0.94, arm_height=0.64, arm_width=0.22, seat_height=0.49, seat_cushion=[0.55, 0.70, 0.15]))
json.dump(PHYS, open(ROOT + "/docs/physics/sofa_v4.json", "w"), indent=1)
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
newcam("CAM_Sofa_Eye", tuple(SOFA_O + Vector((0.45, -4.0, 1.60))), tuple(SOFA_O + Vector((0.25, 0.45, 0.70))), 35, 1.6, 5000)
cx3 = -XI + SEAT_W*2.5; cx1 = -XI + SEAT_W*0.5
newcam("CAM_Macro_Weave", tuple(SOFA_O + Vector((cx3 + 0.16, -0.26, 0.66))), tuple(SOFA_O + Vector((cx3 + 0.02, 0.06, 0.50))), 60, 1.9, 5000)
newcam("CAM_Macro_Piping", tuple(SOFA_O + Vector((cx3 - SEAT_W/2 + 0.14, -0.22, 0.62))), tuple(SOFA_O + Vector((cx3 - SEAT_W/2 + 0.02, 0.02, 0.51))), 60, 1.9, 5000)
newcam("CAM_Macro_ArmPleats", tuple(SOFA_O + Vector((ROLL_CX + 0.30, -0.62, ROLL_CZ + 0.14))), tuple(SOFA_O + Vector((ROLL_CX - 0.01, 0.0, ROLL_CZ - 0.02))), 50, 1.9, 5000)
newcam("CAM_Macro_SeatDent", tuple(SOFA_O + Vector((cx3 + 0.10, -0.62, 1.12))), tuple(SOFA_O + Vector((cx3, 0.42, 0.50))), 38, 1.9, 5000)
newcam("CAM_Macro_Plaid", tuple(SOFA_O + Vector((-W/2 + 0.80, -0.62, 1.00))), tuple(SOFA_O + Vector((-W/2 + 0.16, 0.25, 0.58))), 45, 2.2, 5000)
newcam("CAM_Close_SofaArm", tuple(SOFA_O + Vector((W/2 + 0.50, -0.70, 0.86))), tuple(SOFA_O + Vector((W/2 - 0.20, 0.10, 0.55))), 38, 1.8, 5000)
newcam("CAM_Close_Plaid", tuple(SOFA_O + Vector((-W/2 + 1.05, -1.0, 1.12))), tuple(SOFA_O + Vector((-W/2 + 0.28, 0.40, 0.52))), 32, 1.8, 5000)

bpy.context.preferences.filepaths.save_version = 0
OUT = os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_v9_sofa.blend")
for m in list(D.materials):
    if m.users == 0: D.materials.remove(m)
sc.frame_start, sc.frame_end = 1, 250; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
ids = {root} | {o for o in O if o.parent == root}
for o in list(ids):
    if o.type == "MESH": ids |= {o.data} | {m for m in o.data.materials if m}
bpy.data.libraries.write(ROOT + "/work/assets/sofa_v4.blend", ids | {C_S, C_P}, path_remap="RELATIVE_ALL", compress=True)
print("SAVED OK", OUT, "in", round(time.time() - T0, 1), "s")
