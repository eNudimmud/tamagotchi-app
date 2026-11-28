# STEP 2: lighting + mood + material breakup. Loads v1 (untouched), saves grenier_shell_v2.blend
# blender -b work/grenier_shell_v1.blend -P scripts/step2_lighting.py
import bpy, bmesh, math, random
from mathutils import Vector, noise
ROOT = "/workspace/bender/apot/grenier"; TEX = ROOT + "/tex"
sc = bpy.context.scene; random.seed(11)
D = bpy.data

# ======================= helpers =======================
class NB:
    def __init__(s, mat): s.nt = mat.node_tree; s.N = s.nt.nodes; s.L = s.nt.links
    def n(s, t, **kw):
        node = s.N.new(t)
        for k, v in kw.items():
            if k.startswith("_"): setattr(node, k[1:], v)
            else: node.inputs[k].default_value = v
        return node
    def l(s, a, b): s.L.new(a, b)
    def math(s, op, a, b=None, clamp=False):
        m = s.n("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            else: s.l(x, m.inputs[i])
        return m.outputs[0]
    def mix(s, fac, a, b, blend="MIX"):
        m = s.n("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = blend
        for sock, x in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(x, (int, float)): sock.default_value = x
            elif isinstance(x, tuple): sock.default_value = (*x, 1) if len(x) == 3 else x
            else: s.l(x, sock)
        return m.outputs[2]

def fresh(name):
    m = D.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m

def img(nb, path, vec, noncolor=False):
    t = nb.n("ShaderNodeTexImage"); t.image = D.images.load(path, check_existing=True)
    if noncolor: t.image.colorspace_settings.name = "Non-Color"
    nb.l(vec, t.inputs["Vector"]); return t

def grime(nb, base, dist=0.35, strength=0.55, col=(0.35, 0.27, 0.22)):
    """AO-driven grime (corners, under beams). Baked to a texture later for game use."""
    ao = nb.n("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = dist
    g = nb.math("POWER", ao.outputs["AO"], 1.6)
    inv = nb.math("SUBTRACT", 1.0, g)
    f = nb.math("MULTIPLY", inv, strength, clamp=True)
    dark = nb.mix(1.0, base, col, "MULTIPLY")
    return nb.mix(f, base, dark), f

def wood(name, tex, size, tint, rot90, nboards, boff, axis, sat=1.0, val=1.0, rough_mul=1.0,
         var=0.18, hue_var=0.025, wear=False, grime_strength=0.55, nstr=1.0):
    """CC0 PBR wood + per-board colour variation aligned to the texture's board seams."""
    m = fresh(name); nb = NB(m); bsdf = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord"); mp = nb.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1/size, 1/size, 1)
    if rot90: mp.inputs["Rotation"].default_value = (0, 0, math.pi/2)
    nb.l(uv.outputs["UV"], mp.inputs["Vector"]); V = mp.outputs["Vector"]
    d = img(nb, f"{TEX}/{tex}/diff.jpg", V); r = img(nb, f"{TEX}/{tex}/rough.jpg", V, True)
    nm = img(nb, f"{TEX}/{tex}/nor.jpg", V, True); ao = img(nb, f"{TEX}/{tex}/ao.jpg", V, True)
    # board id along the board-width axis of the image
    sep = nb.n("ShaderNodeSeparateXYZ"); nb.l(V, sep.inputs[0])
    coord = sep.outputs["Y" if axis == "v" else "X"]
    bid = nb.math("FLOOR", nb.math("ADD", nb.math("MULTIPLY", coord, nboards), boff))
    wn = nb.n("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; nb.l(bid, wn.inputs["W"])
    wn2 = nb.n("ShaderNodeTexWhiteNoise"); wn2.noise_dimensions = "1D"
    nb.l(nb.math("ADD", bid, 17.3), wn2.inputs["W"])
    hsv = nb.n("ShaderNodeHueSaturation"); nb.l(d.outputs["Color"], hsv.inputs["Color"])
    nb.l(nb.math("ADD", nb.math("MULTIPLY", wn.outputs["Value"], 2*hue_var), 0.5 - hue_var), hsv.inputs["Hue"])
    nb.l(nb.math("ADD", nb.math("MULTIPLY", wn2.outputs["Value"], 2*var), val - var), hsv.inputs["Value"])
    hsv.inputs["Saturation"].default_value = sat
    col = nb.mix(1.0, hsv.outputs["Color"], tint, "MULTIPLY")
    col = nb.mix(0.6, col, ao.outputs["Color"], "MULTIPLY")
    rough = nb.math("MULTIPLY", r.outputs["Color"], rough_mul, clamp=True)
    if wear:   # floor traffic wear: lighter, smoother, polished paths (door->window, hall, kitchen/bath thresholds)
        geo = nb.n("ShaderNodeNewGeometry"); ps = nb.n("ShaderNodeSeparateXYZ"); nb.l(geo.outputs["Position"], ps.inputs[0])
        ay = nb.math("ABSOLUTE", nb.math("SUBTRACT", ps.outputs["Y"], 0.1))
        path = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", ay, 1.8), clamp=True)
        nz = nb.n("ShaderNodeTexNoise", Scale=1.3, Detail=5.0, Roughness=0.6); nb.l(geo.outputs["Position"], nz.inputs["Vector"])
        mask = nb.math("MULTIPLY", path, nb.math("SUBTRACT", nb.math("MULTIPLY", nz.outputs["Fac"], 2.2), 0.6, clamp=True), clamp=True)
        mask = nb.math("MULTIPLY", mask, 0.55)
        col = nb.mix(mask, col, nb.mix(1.0, col, (1.35, 1.25, 1.12), "MULTIPLY"))
        rough = nb.math("SUBTRACT", rough, nb.math("MULTIPLY", mask, 0.35), clamp=True)
    col, gmask = grime(nb, col, strength=grime_strength)
    rough = nb.math("ADD", rough, nb.math("MULTIPLY", gmask, 0.15), clamp=True)
    nb.l(col, bsdf.inputs["Base Color"]); nb.l(rough, bsdf.inputs["Roughness"])
    nmap = nb.n("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = nstr
    nb.l(nm.outputs["Color"], nmap.inputs["Color"]); nb.l(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def tiles(name, size, col, grout, var=0.10, hue_var=0.015, rough=0.12, tilt=0.6, glaze=1.0, coat=0.3):
    """Hand-glazed square tiles: per-tile colour/value jitter, per-tile tilt, glaze waviness, recessed grout."""
    m = fresh(name); nb = NB(m); bsdf = nb.N["Principled BSDF"]
    uv = nb.n("ShaderNodeTexCoord")
    sc_ = nb.n("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = 1/size
    nb.l(uv.outputs["UV"], sc_.inputs[0]); P = sc_.outputs[0]
    cell = nb.n("ShaderNodeVectorMath"); cell.operation = "FLOOR"; nb.l(P, cell.inputs[0])
    loc = nb.n("ShaderNodeVectorMath"); loc.operation = "FRACTION"; nb.l(P, loc.inputs[0])
    ls = nb.n("ShaderNodeSeparateXYZ"); nb.l(loc.outputs[0], ls.inputs[0])
    w = nb.n("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "3D"; nb.l(cell.outputs[0], w.inputs["Vector"])
    ws = nb.n("ShaderNodeSeparateColor"); nb.l(w.outputs["Color"], ws.inputs[0])
    # grout mask: distance to cell edge
    g = 0.035   # grout half-width in cell units
    def edge(c):
        a = nb.math("MINIMUM", c, nb.math("SUBTRACT", 1.0, c))
        return nb.math("SMOOTHSTEP" if False else "DIVIDE", a, g)
    ex = nb.math("MINIMUM", edge(ls.outputs["X"]), edge(ls.outputs["Y"]))
    tile_f = nb.math("POWER", nb.math("MINIMUM", ex, 1.0), 0.6)   # 0 at grout -> 1 on tile face
    # tile colour
    hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Color"].default_value = (*col, 1)
    nb.l(nb.math("ADD", nb.math("MULTIPLY", ws.outputs["Red"], 2*hue_var), 0.5 - hue_var), hsv.inputs["Hue"])
    nb.l(nb.math("ADD", nb.math("MULTIPLY", ws.outputs["Green"], 2*var), 1 - var), hsv.inputs["Value"])
    # glaze pooling: darker/more saturated towards tile edges, lighter crowns
    crown = nb.math("POWER", nb.math("MINIMUM", nb.math("MULTIPLY", ex, 0.35), 1.0), 0.5)
    tcol = nb.mix(nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, crown), 0.35 * glaze), hsv.outputs["Color"],
                  nb.mix(1.0, hsv.outputs["Color"], (0.7, 0.7, 0.7), "MULTIPLY"))
    nz = nb.n("ShaderNodeTexNoise", Scale=9.0, Detail=8.0, Roughness=0.65); nb.l(P, nz.inputs["Vector"])
    tcol = nb.mix(0.18 * glaze, tcol, nz.outputs["Color"], "OVERLAY")
    colr = nb.mix(tile_f, (*grout,), tcol)
    colr, gm = grime(nb, colr, dist=0.25, strength=0.35, col=(0.5, 0.45, 0.4))
    nb.l(colr, bsdf.inputs["Base Color"])
    rr = nb.math("ADD", nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, tile_f), 0.75), rough)
    rr = nb.math("ADD", rr, nb.math("MULTIPLY", nz.outputs["Fac"], 0.08 * glaze), clamp=True)
    nb.l(rr, bsdf.inputs["Roughness"])
    # height: grout recess + per-tile tilt + glaze waviness
    tiltx = nb.math("MULTIPLY", nb.math("SUBTRACT", ws.outputs["Blue"], 0.5), nb.math("SUBTRACT", ls.outputs["X"], 0.5))
    tilty = nb.math("MULTIPLY", nb.math("SUBTRACT", ws.outputs["Red"], 0.5), nb.math("SUBTRACT", ls.outputs["Y"], 0.5))
    h = nb.math("ADD", tile_f, nb.math("MULTIPLY", nb.math("ADD", tiltx, tilty), tilt * 0.25))
    h = nb.math("ADD", h, nb.math("MULTIPLY", nz.outputs["Fac"], 0.05 * glaze))
    h = nb.math("ADD", h, nb.math("MULTIPLY", crown, 0.06 * glaze))
    bump = nb.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = 0.0025
    nb.l(h, bump.inputs["Height"]); nb.l(bump.outputs["Normal"], bsdf.inputs["Normal"])
    try:
        bsdf.inputs["Coat Weight"].default_value = coat; bsdf.inputs["Coat Roughness"].default_value = 0.08
        nb.l(bump.outputs["Normal"], bsdf.inputs["Coat Normal"])
    except Exception: pass
    return m

# ======================= materials =======================
NEW = {
 "MAT_Wood_FloorPlanks_Old": wood("MAT2_Wood_FloorPlanks_Old", "wood_floor_worn", 2.4, (0.50, 0.42, 0.36), False, 13, 0.46, "v",
                                  sat=0.55, rough_mul=0.9, var=0.22, wear=True, grime_strength=0.6),
 "MAT_Wood_WallPlanks_Vertical": wood("MAT2_Wood_WallPlanks_A", "weathered_brown_planks", 2.4, (1.12, 0.96, 0.84), True, 13, 0.51, "v",
                                      sat=0.72, var=0.22, grime_strength=0.5),
 "MAT_Wood_CeilingPlanks": wood("MAT2_Wood_CeilingPlanks", "brown_planks_05", 1.6, (0.60, 0.50, 0.42), False, 9, 0.0, "v",
                                sat=0.5, var=0.25, grime_strength=0.65),
 "MAT_Wood_Timber_RoughHewn": wood("MAT2_Wood_Timber_RoughHewn", "rough_wood", 0.9, (0.88, 0.70, 0.56), True, 1, 0.0, "v",
                                   var=0.0, hue_var=0.0, grime_strength=0.45, nstr=1.3),
 "MAT_Wood_Joinery": wood("MAT2_Wood_Joinery", "weathered_brown_planks", 1.4, (1.05, 0.85, 0.68), False, 13, 0.51, "v", sat=0.85, var=0.12),
 "MAT_Tile_Sage": tiles("MAT2_Tile_Sage_Glazed", 0.10, (0.11, 0.22, 0.18), (0.32, 0.31, 0.29), var=0.14, tilt=0.8),
 "MAT_Tile_Cream": tiles("MAT2_Tile_Cream_Glazed", 0.12, (0.76, 0.63, 0.44), (0.52, 0.48, 0.42), var=0.08, tilt=0.8),
 "MAT_Tile_Slate": tiles("MAT2_Tile_Slate", 0.30, (0.035, 0.038, 0.043), (0.018, 0.018, 0.018), var=0.35, hue_var=0.03,
                         rough=0.42, tilt=0.4, glaze=0.4, coat=0.0),
}
wallB = wood("MAT2_Wood_WallPlanks_B", "old_planks_02", 2.0, (1.30, 1.02, 0.80), False, 7, -0.10, "u", var=0.25, grime_strength=0.5)
# per-object timber variation: random UV offset already in v1; keep.
for ob in D.objects:
    if ob.type != "MESH": continue
    for i, slot in enumerate(ob.material_slots):
        if slot.material and slot.material.name in NEW: slot.material = NEW[slot.material.name]
    if ob.name in ("SM_Wall_Partition", "SM_Wall_Hall_N", "SM_Wall_Hall_S"):
        ob.material_slots[0].material = wallB
# glass: thin, slightly green, no shadow (kept)
for old in [m for m in D.materials if m.users == 0]: D.materials.remove(old)

# ======================= world: CC0 dusk HDRI =======================
wd = sc.world; nt = wd.node_tree; N = nt.nodes
for n in list(N):
    if n.type != "OUTPUT_WORLD": N.remove(n)
out = [n for n in N if n.type == "OUTPUT_WORLD"][0]
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
env = N.new("ShaderNodeTexEnvironment"); env.image = D.images.load(TEX + "/hdri/winter_lake_01.hdr")
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
# push to blue hour: darken + cool tint, keep a faint warm horizon from the HDRI itself
cool = N.new("ShaderNodeMix"); cool.data_type = "RGBA"; cool.blend_type = "MULTIPLY"; cool.inputs[0].default_value = 1.0
nt.links.new(env.outputs["Color"], cool.inputs[6]); cool.inputs[7].default_value = (0.42, 0.55, 0.95, 1)
bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.85
nt.links.new(cool.outputs[2], bg.inputs["Color"]); nt.links.new(bg.outputs[0], out.inputs["Surface"])

# ======================= backdrop: ridged alpine terrain + pines =======================
for n in ("BK_Mountains_E", "BK_Mountains_W", "BK_Pines", "BK_Ground_Snow"):
    if n in D.objects: D.objects.remove(D.objects[n])
C_BACK = D.collections["COL_Backdrop_Placeholder"]; C_BACK.name = "COL_Backdrop"
L = 10.0
def terrain(name, facing, seed):
    bm = bmesh.new(); nx, ny = 260, 90
    off = Vector((seed*13.1, seed*7.7, 0))
    vs = []
    for j in range(ny):
        t = j/(ny-1); depth = 120 + (t**1.6)*3200          # metres from gable
        row = []
        for i in range(nx):
            u = i/(nx-1); Y = (u - 0.5)*(1400 + depth*2.2)
            X = (L if facing > 0 else 0) + facing*depth
            p = Vector((X*0.0011, Y*0.0011, 0)) + off
            rm = noise.ridged_multi_fractal(p, 0.95, 2.1, 7, 1.0, 2.2)
            base = noise.noise(p*0.35) * 0.5 + 0.5
            far = min(1.0, max(0.0, (depth - 700)/1500))**1.3
            hgt = (rm*330 + base*220)*far + (noise.noise(p*3.0)*0.5 + 0.5)*14*(1 - far) - 9
            hgt -= depth*depth*0.4e-5     # earth curvature-ish drop keeps peaks honest at distance
            row.append(bm.verts.new((X, Y, hgt)))
        vs.append(row)
    for j in range(ny-1):
        for i in range(nx-1):
            q = [vs[j][i], vs[j][i+1], vs[j+1][i+1], vs[j+1][i]]
            bm.faces.new(q if facing < 0 else q[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = D.objects.new(name, me); C_BACK.objects.link(ob); return ob
mm = fresh("MAT2_Backdrop_Alpine"); nb = NB(mm); bsdf = nb.N["Principled BSDF"]
geo = nb.n("ShaderNodeNewGeometry"); ps = nb.n("ShaderNodeSeparateXYZ"); nb.l(geo.outputs["Position"], ps.inputs[0])
ns = nb.n("ShaderNodeSeparateXYZ"); nb.l(geo.outputs["Normal"], ns.inputs[0])
nz = nb.n("ShaderNodeTexNoise", Scale=0.004, Detail=8.0, Roughness=0.6); nb.l(geo.outputs["Position"], nz.inputs["Vector"])
hz = nb.math("ADD", ps.outputs["Z"], nb.math("MULTIPLY", nz.outputs["Fac"], 260))
snow_h = nb.math("DIVIDE", nb.math("SUBTRACT", hz, 190), 90.0)
snow_s = nb.math("DIVIDE", nb.math("SUBTRACT", ns.outputs["Z"], 0.55), 0.18)
snow = nb.math("MINIMUM", nb.math("MINIMUM", snow_h, 1.0), nb.math("MINIMUM", snow_s, 1.0))
snow = nb.math("MAXIMUM", snow, 0.0)
low_snow = nb.math("MULTIPLY", nb.math("SUBTRACT", ns.outputs["Z"], 0.8, clamp=True), 3.0, clamp=True)   # snowy meadows
forest = nb.math("SUBTRACT", 1.0, nb.math("DIVIDE", nb.math("SUBTRACT", hz, 60), 110.0), clamp=True)
rockc = nb.mix(nz.outputs["Fac"], (0.035, 0.035, 0.04), (0.09, 0.085, 0.085))
c = nb.mix(forest, rockc, (0.012, 0.022, 0.016))
c = nb.mix(nb.math("MULTIPLY", low_snow, 0.6), c, (0.55, 0.58, 0.65))
c = nb.mix(snow, c, (0.78, 0.82, 0.92))
nb.l(c, bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.85
# aerial perspective by camera ray length
lp = nb.n("ShaderNodeLightPath")
fog = nb.math("SUBTRACT", 1.0, nb.math("EXPONENT", nb.math("DIVIDE", lp.outputs["Ray Length"], -5000.0)))
em = nb.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.05, 0.07, 0.13, 1); em.inputs["Strength"].default_value = 1.0
ms = nb.n("ShaderNodeMixShader"); nb.l(fog, ms.inputs[0]); nb.l(bsdf.outputs[0], ms.inputs[1]); nb.l(em.outputs[0], ms.inputs[2])
nb.l(ms.outputs[0], nb.N["Material Output"].inputs["Surface"])
for nm_, f_, s_ in (("BK_Terrain_E", 1, 1), ("BK_Terrain_W", -1, 2)):
    t = terrain(nm_, f_, s_); t.data.materials.append(mm)
# pines: tiered cones with snow-dusted tops, 60-420 m out from each gable
pm = fresh("MAT2_Backdrop_Pine"); nb = NB(pm); b = nb.N["Principled BSDF"]
geo = nb.n("ShaderNodeNewGeometry"); ns = nb.n("ShaderNodeSeparateXYZ"); nb.l(geo.outputs["Normal"], ns.inputs[0])
sn = nb.math("MULTIPLY", nb.math("SUBTRACT", ns.outputs["Z"], 0.45, clamp=True), 2.2, clamp=True)
nb.l(nb.mix(sn, (0.010, 0.022, 0.016), (0.45, 0.5, 0.6)), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
lp = nb.n("ShaderNodeLightPath")
fog = nb.math("SUBTRACT", 1.0, nb.math("EXPONENT", nb.math("DIVIDE", lp.outputs["Ray Length"], -1600.0)))
em = nb.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.05, 0.07, 0.13, 1)
ms = nb.n("ShaderNodeMixShader"); nb.l(fog, ms.inputs[0]); nb.l(b.outputs[0], ms.inputs[1]); nb.l(em.outputs[0], ms.inputs[2])
nb.l(ms.outputs[0], nb.N["Material Output"].inputs["Surface"])
bm = bmesh.new(); GZ = -7.0
for i in range(420):
    side = 1 if i % 2 else -1
    d_ = 90 + random.random()**1.2 * 450
    x = (L if side > 0 else 0) + side*d_; y = random.uniform(-0.9, 0.9)*(150 + d_*1.3)
    hgt = random.uniform(10, 20); rr_ = hgt*random.uniform(0.17, 0.22)
    z0 = GZ + noise.noise(Vector((x*0.0011, y*0.0011, 0)))*3
    for k_ in range(3):
        f_ = k_/3.0; zb = z0 + hgt*(0.18 + f_*0.27); ht = hgt*(0.55 - f_*0.08)
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=rr_*(1 - f_*0.3), radius2=0, depth=ht)
        for v in res["verts"]: v.co += Vector((x, y, zb + ht/2))
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.35, radius2=0.25, depth=hgt*0.25)
    for v in res["verts"]: v.co += Vector((x, y, z0 + hgt*0.12))
me = D.meshes.new("BK_Pines"); bm.to_mesh(me); bm.free(); po = D.objects.new("BK_Pines", me); C_BACK.objects.link(po); me.materials.append(pm)
# snowy ground
gm = fresh("MAT2_Backdrop_SnowGround"); b = gm.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.30, 0.33, 0.40, 1)
b.inputs["Roughness"].default_value = 0.8
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=900)
for v in bm.verts: v.co.z = GZ; v.co.x += L/2
me = D.meshes.new("BK_Ground_Snow"); bm.to_mesh(me); bm.free(); go = D.objects.new("BK_Ground_Snow", me); C_BACK.objects.link(go); me.materials.append(gm)

# ======================= lights =======================
C_L = D.collections["COL_Lights"]
for o in list(C_L.objects):
    if o.name != "LGT_Sun_EvalOnly": D.objects.remove(o)
def K(kelvin):   # blackbody approx (Tanner Helland), linear-ish
    t = kelvin/100.0
    r = 255 if t <= 66 else 329.7*((t-60)**-0.1332)
    g = 99.47*math.log(t) - 161.12 if t <= 66 else 288.1*((t-60)**-0.0755)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5*math.log(t-10) - 305.04)
    srgb = [max(0, min(255, c))/255 for c in (r, g, b)]
    return tuple(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in srgb)
def light(name, typ, loc, W, size=0.05, kelvin=2600, rot=None, col=None, spot=None, shape=None, size_y=None):
    ld = D.lights.new(name, typ); ld.energy = W; ld.color = col or K(kelvin)
    if typ in ("POINT", "SPOT"): ld.shadow_soft_size = size
    if typ == "AREA":
        ld.size = size
        if shape: ld.shape = shape; ld.size_y = size_y
    if spot: ld.spot_size = math.radians(spot[0]); ld.spot_blend = spot[1]
    lo = D.objects.new(name, ld); lo.location = loc; C_L.objects.link(lo)
    if rot: lo.rotation_euler = rot
    return lo
def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
# --- salon (lamps where the refs have them) ---
light("LGT_Salon_TableLamp_Shade", "POINT", (5.6, 2.55, 0.80), 55, 0.13, 2500)        # shaded lamp, back-left by sofa
a = light("LGT_Salon_TableLamp_Uplight", "AREA", (5.6, 2.55, 0.98), 35, 0.30, 2600); aim(a, (5.6, 2.2, 3.0))   # shade top -> beams
s = light("LGT_Salon_ArchitectLamp", "SPOT", (6.55, -0.25, 1.05), 160, 0.05, 2700, spot=(95, 0.6)); aim(s, (6.3, 0.2, 0.0))
light("LGT_Salon_ArchitectLamp_Glow", "POINT", (6.55, -0.25, 1.12), 12, 0.08, 2700)
light("LGT_Salon_TVGlow_Cool", "POINT", (8.3, -2.3, 0.85), 10, 0.25, col=(0.45, 0.6, 1.0))   # TV spot (no TV yet)
a = light("LGT_Salon_Bounce", "AREA", (6.6, 0.0, 2.45), 70, 3.0, 3400)                 # fill, faking floor bounce from the rug
a = light("LGT_Salon_BeamSpill", "AREA", (6.6, 0.0, 0.6), 40, 3.0, 3200); aim(a, (6.6, 0.0, 3.0))
# --- kitchen ---
light("LGT_Kitchen_Sconce", "POINT", (1.35, 1.02, 1.78), 25, 0.10, 2700)
a = light("LGT_Kitchen_Sconce_Up", "AREA", (1.35, 0.95, 1.86), 12, 0.25, 2500); aim(a, (1.35, 1.6, 3.0))
light("LGT_Kitchen_Candle", "POINT", (0.14, 1.85, 0.98), 4, 0.02, 1800)
light("LGT_Kitchen_Fill", "AREA", (2.0, 1.6, 2.25), 40, 1.6, 3400)
# --- bathroom ---
light("LGT_Bath_Lamp", "POINT", (2.3, -1.95, 1.85), 50, 0.12, 2700)
light("LGT_Bath_Candle", "POINT", (0.14, -1.75, 1.03), 4, 0.02, 1800)
light("LGT_Bath_Fill", "AREA", (1.8, -1.6, 2.2), 40, 1.6, 3400)
light("LGT_Hall_Small", "POINT", (1.6, 0.0, 2.4), 12, 0.06, 2600)
# --- windows: cool blue-hour fill (inside, facing in) + portals to guide HDRI sampling ---
WIN = {"salon": ((L - 0.02, 0.10, 0.86 + 0.65), 1.5, 1.3, 1), "kitchen": ((0.02, 1.6, 0.95 + 0.4), 0.8, 0.8, -1),
       "bath": ((0.02, -2.0, 1.0 + 0.31), 0.6, 0.62, -1)}
for k_, (c, w, h, f_) in WIN.items():
    p = light(f"LGT_{k_.title()}_WindowPortal", "AREA", (c[0] + f_*0.15, c[1], c[2]), 1, w, shape="RECTANGLE", size_y=h)
    p.data.cycles.is_portal = True; p.rotation_euler = (0, math.radians(90) * f_, 0)      # faces into the room
    fl = light(f"LGT_{k_.title()}_WindowBlueFill", "AREA", (c[0] + f_*0.30, c[1], c[2]), {"salon": 60, "kitchen": 20, "bath": 15}[k_],
               w, col=(0.42, 0.58, 1.0), shape="RECTANGLE", size_y=h)
    fl.rotation_euler = (0, -math.radians(90) * f_, 0)
    fl.data.spread = math.radians(110)
    for o_ in (p, fl): o_.visible_camera = False; o_.visible_glossy = False; o_.visible_transmission = False
# --- haze volumes just inside each window (no surface shader -> no z-fight) ---
hz = fresh("MAT2_Haze_Window"); nb = NB(hz); nb.N.remove(nb.N["Principled BSDF"])
vs = nb.n("ShaderNodeVolumePrincipled"); vs.inputs["Density"].default_value = 0.004; vs.inputs["Anisotropy"].default_value = 0.55
vs.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1)
nb.l(vs.outputs[0], nb.N["Material Output"].inputs["Volume"])
for k_, (c, w, h, f_) in WIN.items():
    depth = 2.4 if k_ == "salon" else 1.3
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = c[0] + (-f_)*(0.03 + (v.co.x + 0.5)*depth); v.co.y = c[1] + v.co.y*(w + 1.2); v.co.z = max(0.02, c[2] + v.co.z*(h + 1.0))
    me = D.meshes.new(f"VOL_Haze_{k_.title()}"); bm.to_mesh(me); bm.free()
    vo = D.objects.new(me.name, me); C_L.objects.link(vo); me.materials.append(hz)
    vo.visible_shadow = False

# alpenglow on the peaks only (light-linked to the backdrop collection, does not touch the interior)
ag = D.lights.new("LGT_Alpenglow_BackdropOnly", "SUN"); ag.energy = 2.6; ag.angle = math.radians(1.5); ag.color = (1.0, 0.55, 0.52)
ago = D.objects.new(ag.name, ag); C_L.objects.link(ago); ago.rotation_euler = (math.radians(87), 0, math.radians(-60))
try: ago.light_linking.receiver_collection = C_BACK
except Exception as e: print("light linking failed", e)
# ======================= render / grade =======================
cy = sc.cycles
cy.samples = 128; cy.adaptive_threshold = 0.015; cy.use_denoising = True
cy.max_bounces = 8; cy.diffuse_bounces = 4; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.volume_bounces = 0
cy.sample_clamp_direct = 0.0; cy.sample_clamp_indirect = 4.0; cy.blur_glossy = 1.0
cy.caustics_reflective = False; cy.caustics_refractive = False
try: cy.volume_step_rate = 4.0
except Exception: pass
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
# per-view exposure (tuned against each ref's luminance) stored on cameras
for cam, ev in (("CAM_Salon_FromEntry", 1.0), ("CAM_Kitchen_FromDoor", 1.45), ("CAM_Bath_FromDoor", 1.6), ("CAM_Overview_Cutaway", 0.6)):
    D.objects[cam]["exposure"] = ev
import os
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_shell_v2.blend"), compress=True)
print("SAVED V2 OK")
