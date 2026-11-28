# Apot - grenier chez Lou - STEP 1: empty attic floor shell.  Real metric scale, Z up, 1 unit = 1 m.
# Run: blender -b -P build_shell.py
import bpy, bmesh, math, json, os, random
from mathutils import Vector, Matrix
ROOT = "/workspace/bender/apot/grenier"
TEX = ROOT + "/tex"
random.seed(7)

# ---------------- PLAN (single source of truth) ----------------
P = dict(
    L=10.0, W=7.0,               # interior length (x, along ridge) / width (y, between knee walls)
    knee=1.1, ridge=3.0,         # ceiling-plank height at knee wall / at ridge
    gable_t=0.20, knee_t=0.20, part_t=0.12, hall_t=0.10, roof_t=0.22, floor_t=0.25,
    x_part=3.6,                  # partition hall/kitchen/bath | salon  (west face)
    hall_half=0.55,              # hall interior half width (hall walls centred at |y|=0.60)
)
k = (P["ridge"] - P["knee"]) / (P["W"] / 2)          # slope dz/dy
def ceil_z(y): return P["ridge"] - k * abs(y)
HW = P["W"] / 2
XP0, XP1 = P["x_part"], P["x_part"] + P["part_t"]
YH0, YH1 = P["hall_half"], P["hall_half"] + P["hall_t"]   # 0.55 .. 0.65

OPEN = {  # openings: wall, centre along wall, width, sill, height
  "door_entry":   dict(wall="partition", c=0.0,  w=0.90, z0=0.0, h=2.05),
  "door_kitchen": dict(wall="hall_N",    c=2.95, w=0.80, z0=0.0, h=2.00),
  "door_bath":    dict(wall="hall_S",    c=2.95, w=0.80, z0=0.0, h=2.00),
  "door_stairs":  dict(wall="gable_W",   c=0.0,  w=0.80, z0=0.0, h=2.00),
  "win_salon":    dict(wall="gable_E",   c=0.10, w=1.50, z0=0.86, h=1.30),
  "win_kitchen":  dict(wall="gable_W",   c=1.60, w=0.80, z0=0.95, h=0.80),
  "win_bath":     dict(wall="gable_W",   c=-2.00,w=0.60, z0=1.00, h=0.62),
}

# ---------------- reset ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_SHELL, C_TIMBER, C_OPEN, C_LIGHT, C_CAM, C_BACK = [coll(n) for n in
    ("COL_Shell", "COL_Timber", "COL_Openings", "COL_Lights", "COL_Cameras", "COL_Backdrop_Placeholder")]

# ---------------- materials ----------------
def new_mat(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    return m
def img(nt, path, noncolor=False):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
    if noncolor: n.image.colorspace_settings.name = "Non-Color"
    return n
def pbr_mat(name, tex, size_m, tint=(1,1,1), rot90=False, rough_mul=1.0, sat=1.0, val=1.0):
    """CC0 Poly Haven set; UVs are in metres, so mapping scale = 1/size_m."""
    m = new_mat(name); nt = m.node_tree; N = nt.nodes; Lk = nt.links
    bsdf = N["Principled BSDF"]
    uv = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1/size_m, 1/size_m, 1)
    if rot90: mp.inputs["Rotation"].default_value = (0, 0, math.pi/2)
    Lk.new(uv.outputs["UV"], mp.inputs["Vector"])
    d = img(nt, f"{TEX}/{tex}/diff.jpg"); r = img(nt, f"{TEX}/{tex}/rough.jpg", True)
    nm = img(nt, f"{TEX}/{tex}/nor.jpg", True); ao = img(nt, f"{TEX}/{tex}/ao.jpg", True)
    for n in (d, r, nm, ao): Lk.new(mp.outputs["Vector"], n.inputs["Vector"])
    hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = val
    Lk.new(d.outputs["Color"], hsv.inputs["Color"])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    Lk.new(hsv.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1)
    mao = N.new("ShaderNodeMix"); mao.data_type = "RGBA"; mao.blend_type = "MULTIPLY"; mao.inputs[0].default_value = 0.6
    Lk.new(mul.outputs[2], mao.inputs[6]); Lk.new(ao.outputs["Color"], mao.inputs[7])
    Lk.new(mao.outputs[2], bsdf.inputs["Base Color"])
    rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough_mul; rm.use_clamp = True
    Lk.new(r.outputs["Color"], rm.inputs[0]); Lk.new(rm.outputs[0], bsdf.inputs["Roughness"])
    nmap = N.new("ShaderNodeNormalMap"); Lk.new(nm.outputs["Color"], nmap.inputs["Color"])
    Lk.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m

def tile_mat(name, tw, th, col, var, grout, rough, offset=0.0):
    """Procedural square tiles (glaze variation + recessed grout via bump). UV in metres."""
    m = new_mat(name); nt = m.node_tree; N = nt.nodes; Lk = nt.links
    bsdf = N["Principled BSDF"]
    uv = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick"); br.offset = offset; br.offset_frequency = 2
    br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = tw
    br.inputs["Row Height"].default_value = th; br.inputs["Mortar Size"].default_value = 0.0035
    br.inputs["Mortar Smooth"].default_value = 0.6; br.inputs["Bias"].default_value = 0.0
    c1 = tuple(max(0, c*(1-var)) for c in col); c2 = tuple(min(1, c*(1+var)) for c in col)
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*grout, 1)
    Lk.new(uv.outputs["UV"], br.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 6
    Lk.new(uv.outputs["UV"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "OVERLAY"; mx.inputs[0].default_value = 0.25
    Lk.new(br.outputs["Color"], mx.inputs[6]); Lk.new(nz.outputs["Color"], mx.inputs[7])
    Lk.new(mx.outputs[2], bsdf.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough; rr.inputs["To Max"].default_value = 0.85
    Lk.new(br.outputs["Fac"], rr.inputs["Value"]); Lk.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    Lk.new(br.outputs["Fac"], inv.inputs[1])
    hsum = N.new("ShaderNodeMath"); hsum.operation = "MULTIPLY_ADD"; hsum.inputs[2].default_value = 0.0
    Lk.new(nz.outputs["Fac"], hsum.inputs[0]); hsum.inputs[1].default_value = 0.08
    add = N.new("ShaderNodeMath"); add.operation = "ADD"
    Lk.new(inv.outputs[0], add.inputs[0]); Lk.new(hsum.outputs[0], add.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.002
    Lk.new(add.outputs[0], bump.inputs["Height"]); Lk.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    try: bsdf.inputs["Coat Weight"].default_value = 0.25 if rough < 0.3 else 0.0
    except Exception: pass
    return m

def flat_mat(name, col, rough, metal=0.0, transmission=0.0):
    m = new_mat(name); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission; b.inputs["IOR"].default_value = 1.5
    return m

M = dict(
  floor  = pbr_mat("MAT_Wood_FloorPlanks_Old", "wood_floor_worn", 2.4, tint=(0.50, 0.36, 0.27), sat=0.72, rough_mul=0.9),
  wall   = pbr_mat("MAT_Wood_WallPlanks_Vertical", "weathered_brown_planks", 2.4, tint=(1.25, 0.95, 0.72), rot90=True),
  ceil   = pbr_mat("MAT_Wood_CeilingPlanks", "brown_planks_05", 1.6, tint=(0.62, 0.42, 0.28), sat=0.6),
  timber = pbr_mat("MAT_Wood_Timber_RoughHewn", "rough_wood", 0.9, tint=(0.95, 0.70, 0.50), rot90=True),
  join   = pbr_mat("MAT_Wood_Joinery", "weathered_brown_planks", 1.4, tint=(1.1, 0.80, 0.58)),
  doorpl = pbr_mat("MAT_Wood_DoorPlanks", "weathered_brown_planks", 1.4, tint=(1.1, 0.80, 0.58)),
  tile_g = tile_mat("MAT_Tile_Sage", 0.10, 0.10, (0.17, 0.24, 0.16), 0.12, (0.30, 0.30, 0.27), 0.12),
  tile_c = tile_mat("MAT_Tile_Cream", 0.12, 0.12, (0.74, 0.62, 0.44), 0.06, (0.55, 0.52, 0.47), 0.12),
  slate  = tile_mat("MAT_Tile_Slate", 0.30, 0.30, (0.035, 0.038, 0.042), 0.35, (0.02, 0.02, 0.02), 0.45),
  glass  = flat_mat("MAT_Glass_Window", (0.95, 0.97, 0.96), 0.02, transmission=1.0),
  brass  = flat_mat("MAT_Metal_BrassAged", (0.55, 0.38, 0.16), 0.35, metal=1.0),
  iron   = flat_mat("MAT_Metal_IronDark", (0.04, 0.04, 0.04), 0.5, metal=1.0),
)

# ---------------- mesh helpers ----------------
def obj_from_bm(bm, name, col, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    for m in mats: me.materials.append(m)
    return ob

def add_box(bm, center, size, R=Matrix.Identity(3), mat=0, uvoff=None):
    """Closed box; local X is the 'length' axis -> UV u follows it (wood grain). UVs in metres."""
    c = Vector(center); sx, sy, sz = (s/2 for s in size)
    uvl = bm.loops.layers.uv.verify()
    if uvoff is None: uvoff = Vector((random.uniform(0, 5), random.uniform(0, 5)))
    loc = [Vector((x*sx, y*sy, z*sz)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    vs = [bm.verts.new(c + R @ p) for p in loc]
    idx = lambda x, y, z: (x > 0)*4 + (y > 0)*2 + (z > 0)
    quads = [  # (verts, axis normal) outward CCW
        ([idx(1,-1,-1), idx(1,1,-1), idx(1,1,1), idx(1,-1,1)], 0),
        ([idx(-1,-1,-1), idx(-1,-1,1), idx(-1,1,1), idx(-1,1,-1)], 0),
        ([idx(-1,1,-1), idx(-1,1,1), idx(1,1,1), idx(1,1,-1)], 1),
        ([idx(-1,-1,-1), idx(1,-1,-1), idx(1,-1,1), idx(-1,-1,1)], 1),
        ([idx(-1,-1,1), idx(1,-1,1), idx(1,1,1), idx(-1,1,1)], 2),
        ([idx(-1,-1,-1), idx(-1,1,-1), idx(1,1,-1), idx(1,-1,-1)], 2),
    ]
    for q, ax in quads:
        f = bm.faces.new([vs[i] for i in q]); f.material_index = mat
        others = [a for a in (0, 1, 2) if a != ax]
        ua = 0 if 0 in others else others[0]; va = [a for a in others if a != ua][0]
        for l in f.loops:
            p = R.transposed() @ (l.vert.co - c)
            l[uvl].uv = (p[ua] + uvoff.x, p[va] + uvoff.y)
    return vs

def add_prism(bm, prof, axis, a0, a1, mat=0):
    """Extrude 2D profile (CCW in the (u,v) plane) along axis 'x' or 'y'."""
    def P3(u, v, a): return Vector((a, u, v)) if axis == "x" else Vector((u, a, v))
    v0 = [bm.verts.new(P3(u, v, a0)) for u, v in prof]; v1 = [bm.verts.new(P3(u, v, a1)) for u, v in prof]
    n = len(prof); fs = [bm.faces.new(v0[::-1]), bm.faces.new(v1)]
    for i in range(n):
        j = (i+1) % n; fs.append(bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in fs: f.material_index = mat
    bmesh.ops.recalc_face_normals(bm, faces=fs)

def world_uv(ob, off=(0, 0)):
    """Planar per-face projection in metres. Horizontal: (x,y). Others: u = horizontal tangent, v = in-plane up."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.verify()
    Z = Vector((0, 0, 1))
    for f in bm.faces:
        n = f.normal
        if abs(n.z) > 0.9: t, b = Vector((1, 0, 0)), Vector((0, 1, 0))
        else:
            t = Z.cross(n).normalized(); b = n.cross(t).normalized()
        for l in f.loops:
            p = ob.matrix_world @ l.vert.co
            l[uvl].uv = (p.dot(t) + off[0], p.dot(b) + off[1])
    bm.to_mesh(me); bm.free()

def boolean_cut(ob, cutters):
    for i, cbox in enumerate(cutters):
        bm = bmesh.new(); add_box(bm, *cbox); cut = obj_from_bm(bm, f"_cut_{ob.name}_{i}", sc.collection, [ob.data.materials[0]])
        mod = ob.modifiers.new("cut", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = cut
        try: mod.solver = "EXACT"
        except Exception: pass
        bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut)
    clean(ob)

def clean(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges,
                             delimit={'MATERIAL'})
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()

def bevel(ob, w, seg):
    mod = ob.modifiers.new("bevel", "BEVEL"); mod.width = w; mod.segments = seg
    mod.limit_method = "ANGLE"; mod.angle_limit = math.radians(40); mod.harden_normals = False
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier=mod.name)

def opening_cutter(o, depth_pad=0.6):
    """Box cutting through its wall."""
    w, h, z0, c = o["w"], o["h"], o["z0"], o["c"]; wall = o["wall"]; zc = z0 + h/2
    if wall == "gable_W": return ((-P["gable_t"]/2, c, zc), (P["gable_t"] + depth_pad, w, h))
    if wall == "gable_E": return ((P["L"] + P["gable_t"]/2, c, zc), (P["gable_t"] + depth_pad, w, h))
    if wall == "partition": return (((XP0+XP1)/2, c, zc), (P["part_t"] + depth_pad, w, h))
    if wall == "hall_N": return ((c, (YH0+YH1)/2, zc), (w, P["hall_t"] + depth_pad, h))
    if wall == "hall_S": return ((c, -(YH0+YH1)/2, zc), (w, P["hall_t"] + depth_pad, h))

# ---------------- SHELL ----------------
L, gt, kt = P["L"], P["gable_t"], P["knee_t"]
shell = []
# floor slab (wood) - top at z=0
bm = bmesh.new(); add_box(bm, (L/2, 0, -P["floor_t"]/2), (L + 2*gt, P["W"] + 2*kt, P["floor_t"]))
ob = obj_from_bm(bm, "SM_Floor_Planks", C_SHELL, [M["floor"]]); shell.append(ob)
# bathroom slate layer (15 mm, tucked under walls)
bm = bmesh.new(); add_box(bm, (XP0/2, -(HW + YH1)/2, 0.0075), (XP0 + 0.1, HW - YH1 + 0.1, 0.015))
ob = obj_from_bm(bm, "SM_Floor_BathSlate", C_SHELL, [M["slate"]]); shell.append(ob)
# roof / plank ceiling: one chevron prism along x (overhang 0.4 at gables)
yo = HW + kt; T = P["roof_t"]
prof = [(-yo, ceil_z(yo)), (0, P["ridge"]), (yo, ceil_z(yo)), (yo, ceil_z(yo) + T), (0, P["ridge"] + T), (-yo, ceil_z(yo) + T)]
prof = prof[::-1]
bm = bmesh.new(); add_prism(bm, [(u, v) for u, v in prof], "x", -gt - 0.4, L + gt + 0.4)
ob = obj_from_bm(bm, "SM_Roof_CeilingPlanks", C_SHELL, [M["ceil"]]); shell.append(ob)
# knee walls (top hidden inside roof slab)
bm = bmesh.new()
for s in (1, -1): add_box(bm, (L/2, s*(HW + (kt - 0.02)/2), 0.59), (L, kt - 0.02, 1.18))   # fits between gables
ob = obj_from_bm(bm, "SM_Wall_Knee", C_SHELL, [M["wall"]]); shell.append(ob)
# gable walls (pentagon, top hidden inside roof slab)
gtop = P["ridge"] + 0.10
yg = yo - 0.02
gprof = [(-yg, 0), (yg, 0), (yg, gtop - k*yg), (0, gtop), (-yg, gtop - k*yg)]
for nm, a0, a1, wall in (("SM_Wall_Gable_W", -gt, 0, "gable_W"), ("SM_Wall_Gable_E", L, L + gt, "gable_E")):
    bm = bmesh.new(); add_prism(bm, gprof, "x", a0, a1); ob = obj_from_bm(bm, nm, C_SHELL, [M["wall"]])
    boolean_cut(ob, [opening_cutter(o) for o in OPEN.values() if o["wall"] == wall]); shell.append(ob)
# partition hall/kitchen/bath | salon
ptop = P["ridge"] + 0.06; ye = HW + 0.05
pprof = [(-ye, 0), (ye, 0), (ye, ptop - k*ye), (0, ptop), (-ye, ptop - k*ye)]
bm = bmesh.new(); add_prism(bm, pprof, "x", XP0, XP1); ob = obj_from_bm(bm, "SM_Wall_Partition", C_SHELL, [M["wall"]])
boolean_cut(ob, [opening_cutter(OPEN["door_entry"])]); shell.append(ob)
# hall walls
for nm, s, wall in (("SM_Wall_Hall_N", 1, "hall_N"), ("SM_Wall_Hall_S", -1, "hall_S")):
    bm = bmesh.new(); add_box(bm, (XP0/2, s*(YH0+YH1)/2, 1.375), (XP0 + 0.1, P["hall_t"], 2.75))
    ob = obj_from_bm(bm, nm, C_SHELL, [M["wall"]])
    boolean_cut(ob, [opening_cutter(o) for o in OPEN.values() if o["wall"] == wall]); shell.append(ob)
for ob in shell: world_uv(ob, (random.uniform(0, 3), random.uniform(0, 3)))

# tiles (12 mm slabs on wall faces)
TT = 0.012
bm = bmesh.new()
wz = 1.0  # bathroom wainscot height (= bath window sill)
sh = dict(y0=-1.55, y1=-YH1, x1=1.0, h=2.10)  # shower zone in the gable/hall corner
def tbox(x0, x1, y0, y1, z0, z1): add_box(bm, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))
tbox(0, TT, -HW, sh["y0"], 0.015, wz)                    # gable W, bath part
tbox(0, TT, sh["y0"], sh["y1"], 0.015, sh["h"])          # gable W, shower
tbox(TT, sh["x1"], -YH1 - TT, -YH1, 0.015, sh["h"])      # hall wall, shower
d = OPEN["door_bath"]
tbox(sh["x1"], d["c"] - d["w"]/2, -YH1 - TT, -YH1, 0.015, wz)
tbox(d["c"] + d["w"]/2, XP0, -YH1 - TT, -YH1, 0.015, wz)
tbox(XP0 - TT, XP0, -HW + TT, -YH1 - TT, 0.015, wz)        # partition face
tbox(TT, XP0 - TT, -HW, -HW + TT, 0.015, wz)              # knee wall
ob = obj_from_bm(bm, "SM_Tiles_Bath_Sage", C_SHELL, [M["tile_g"]]); world_uv(ob); shell.append(ob)
bm = bmesh.new(); tbox(0.0, 2.45, YH1, YH1 + TT, 0.88, 1.62)
ob = obj_from_bm(bm, "SM_Tiles_Kitchen_Cream", C_SHELL, [M["tile_c"]]); world_uv(ob); shell.append(ob)

# ---------------- TIMBER (real sections, bevelled) ----------------
bm = bmesh.new()
cosT = 1/math.sqrt(1 + k*k); sinT = k*cosT
RD, RW = 0.18, 0.14             # rafter depth / width
add_box(bm, (L/2, 0, P["ridge"] - 0.17), (L + 0.2, 0.24, 0.34))           # ridge beam (pokes into gables)
for s in (1, -1):
    add_box(bm, (L/2, s*(HW - 0.08), 1.03), (L + 0.2, 0.16, 0.20))       # wall plates on knee walls
    # purlins: salon only (partition -> east gable), top under rafters
    yp = 1.9; zt = ceil_z(yp) - RD/cosT
    add_box(bm, ((XP1 - 0.04 + L + 0.08)/2, s*yp, zt - 0.12), (L + 0.08 - XP1 + 0.04, 0.20, 0.24))
    d = Vector((0, s*cosT, -sinT)); X = Vector((1, 0, 0)); R = Matrix((d, X, d.cross(X))).transposed()
    nin = Vector((0, -s*sinT, -cosT))   # into room, perpendicular to ceiling
    y0, y1 = 0.10, HW + 0.05; ln = (y1 - y0)/cosT
    for x in (0.60, 1.50, 2.40, (XP0 + XP1)/2, 4.55, 5.45, 6.35, 7.25, 8.15, 9.05, 9.75):
        ym = (y0 + y1)/2; base = Vector((x, s*ym, ceil_z(ym)))
        add_box(bm, base + nin*(RD/2 - 0.01), (ln, RW, RD), R)
tim = obj_from_bm(bm, "SM_Timber_Frame", C_TIMBER, [M["timber"]]); bevel(tim, 0.018, 2)

# ---------------- OPENINGS: windows, doors, rods ----------------
def wall_frame(o):
    """Return (origin on room-side face, inward normal n, along-wall axis a) for an opening."""
    w = o["wall"]
    if w == "gable_W":  return Vector((0, o["c"], 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), gt
    if w == "gable_E":  return Vector((L, o["c"], 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), gt
    if w == "partition":return Vector((XP1, o["c"], 0)), Vector((1, 0, 0)), Vector((0, 1, 0)), P["part_t"]
    if w == "hall_N":   return Vector((o["c"], YH1, 0)), Vector((0, 1, 0)), Vector((1, 0, 0)), P["hall_t"]
    if w == "hall_S":   return Vector((o["c"], -YH1, 0)), Vector((0, -1, 0)), Vector((1, 0, 0)), P["hall_t"]
def R_of(a, b):  # local X along a, local Y along b
    return Matrix((a, b, a.cross(b))).transposed()
Z = Vector((0, 0, 1))
def casing(bm, org, n, a, w, z0, h, off, cw=0.09, ct=0.025, bottom=False):
    """Trim boards around an opening on a wall face; off = signed distance from that face."""
    f = org + n*(off + ct/2)
    zb = z0 if bottom else max(z0, 0.0)
    add_box(bm, f + a*(-w/2 - cw/2) + Z*(zb + h/2 - (zb - z0)/2), (h - (zb - z0), cw, ct), R_of(Z, a), mat=0)
    add_box(bm, f + a*(w/2 + cw/2) + Z*(zb + h/2 - (zb - z0)/2), (h - (zb - z0), cw, ct), R_of(Z, a), mat=0)
    add_box(bm, f + Z*(z0 + h + cw/2), (w + 2*cw, cw, ct), R_of(a, Z))
    if bottom: add_box(bm, f + Z*(z0 - cw/2), (w + 2*cw, cw, ct), R_of(a, Z))

stats_open = {}
for key, o in OPEN.items():
    org, n, a, th = wall_frame(o); w, h, z0 = o["w"], o["h"], o["z0"]
    bm = bmesh.new(); bmm = bmesh.new()  # wood / metal
    if key.startswith("win"):
        casing(bm, org, n, a, w, z0, h, 0.0)
        sd = 0.30 if key == "win_salon" else 0.16
        add_box(bm, org + n*(sd/2 - th*0.5) + Z*(z0 - 0.014), (w + 0.26, sd + th*0.5, 0.04), R_of(a, n))   # sill board
        jl, jd = 0.015, th*0.45 - 0.03 + 0.004   # lining thickness / depth (stops at sash face)
        for s_ in (-1, 1): add_box(bm, org - n*(jd/2 - 0.002) + a*s_*(w/2 - jl/2) + Z*(z0 + 0.006 + (h - 0.006 - jl)/2), (h - 0.006 - jl, jl, jd), R_of(Z, a))
        add_box(bm, org - n*(jd/2 - 0.002) + Z*(z0 + h - jl/2), (w, jl, jd), R_of(a, Z))
        mid = org - n*(th*0.45); fw, fd = 0.065, 0.06
        add_box(bm, mid + a*(-w/2 + fw/2) + Z*(z0 + h/2), (h, fw, fd), R_of(Z, a))
        add_box(bm, mid + a*(w/2 - fw/2) + Z*(z0 + h/2), (h, fw, fd), R_of(Z, a))
        add_box(bm, mid + Z*(z0 + fw/2), (w - 2*fw, fw, fd), R_of(a, Z))
        add_box(bm, mid + Z*(z0 + h - fw/2), (w - 2*fw, fw, fd), R_of(a, Z))
        ncol = 2 if w > 0.7 else 1
        for i in range(1, ncol):   # meeting stiles (casement pair)
            add_box(bm, mid + a*(-w/2 + i*w/ncol) + Z*(z0 + h/2), (h - 2*fw, 0.08, fd), R_of(Z, a))
        bars = 0.022
        nrow = 3 if h > 1.0 else 2
        for j in range(1, nrow):    # glazing bars
            add_box(bm, mid + Z*(z0 + fw + j*(h - 2*fw)/nrow), (w - 2*fw, bars, fd*0.7), R_of(a, Z))
        ob = obj_from_bm(bm, f"SM_Window_{key[4:].title()}", C_OPEN, [M["join"]]); bevel(ob, 0.004, 1)
        bg = bmesh.new(); add_box(bg, mid + Z*(z0 + h/2), (w - 0.02, h - 0.02, 0.006), R_of(a, Z))
        gl = obj_from_bm(bg, f"SM_Glass_{key[4:].title()}", C_OPEN, [M["glass"]])
        gl.visible_shadow = False
        # curtain rod (iron) with two finials + brackets
        rz = z0 + h + 0.14; rl = w + (0.6 if key == "win_salon" else 0.30)
        if key == "win_kitchen": rz = 1.84
        rc = org + n*0.09 + Z*rz
        add_box(bmm, rc, (rl, 0.022, 0.022), R_of(a, Z))
        for s in (-1, 1):
            add_box(bmm, rc + a*s*(rl/2 + 0.025), (0.05, 0.05, 0.05), R_of(a, Z))
            add_box(bmm, org + n*0.045 + Z*rz + a*s*(rl/2 - 0.08), (0.09, 0.02, 0.02), R_of(n, a))
        rod = obj_from_bm(bmm, f"SM_CurtainRod_{key[4:].title()}", C_OPEN, [M["iron"]]); bevel(rod, 0.004, 1)
    else:
        casing(bm, org, n, a, w, z0, h, 0.0)
        casing(bm, org - n*th, -n, a, w, z0, h, 0.0)
        jt = 0.035   # jamb lining inside opening
        mid = org - n*(th/2)
        for s in (-1, 1): add_box(bm, mid + a*s*(w/2 - jt/2) + Z*(h/2), (h, jt, th + 0.01), R_of(Z, a))
        add_box(bm, mid + Z*(h - jt/2), (w - 2*jt, jt, th + 0.01), R_of(a, Z))
        lw, lt = w - 2*jt - 0.006, 0.042; lh = h - jt - 0.012
        hinge_s = {"door_entry": 1, "door_kitchen": 1, "door_bath": 1, "door_stairs": 1}[key]
        open_deg = {"door_entry": 92, "door_kitchen": 95, "door_bath": 95, "door_stairs": 0}[key]
        hinge = org + n*(0.0) + a*hinge_s*(w/2 - jt) + Z*0.006
        ang = math.radians(open_deg)
        lead = (-a*hinge_s)*math.cos(ang) + n*math.sin(ang)   # from hinge to latch side, swung into room
        ln_ = lead.normalized(); thk = Z.cross(ln_)
        lc = hinge + ln_*(lw/2) + Z*(lh/2) - n*(lt/2 + 0.03 if open_deg == 0 else 0) + (thk*(lt/2) * (1 if open_deg else 0))
        add_box(bm, lc, (lh, lw, lt), R_of(Z, ln_), mat=1)   # leaf: plank door, boards vertical
        for s in (-1, 1):  # knobs both sides
            kc = hinge + ln_*(lw - 0.07) + Z*0.98 + thk*s*(lt/2 + 0.035) + (thk*(lt/2) if open_deg else -n*(lt/2 + 0.03))
            add_box(bmm, kc, (0.05, 0.05, 0.05), R_of(ln_, Z))
            add_box(bmm, kc - thk*s*0.02, (0.018, 0.018, 0.04), R_of(ln_, Z))
        ob = obj_from_bm(bm, f"SM_Door_{key[5:].title()}", C_OPEN, [M["join"], M["doorpl"]]); bevel(ob, 0.004, 1)
        kn = obj_from_bm(bmm, f"SM_DoorKnobs_{key[5:].title()}", C_OPEN, [M["brass"]]); bevel(kn, 0.012, 2)

# ---------------- BACKDROP placeholder (dusk mountains + pines) ----------------
def mountains(name, xc, facing):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=120, y_segments=30, size=1.0)
    for v in bm.verts:
        u, w = v.co.x, v.co.y          # -1..1
        Y = u*700; depth = (w + 1)/2   # 0 near .. 1 far
        X = xc + facing*(180 + depth*700)
        hgt = (math.sin(Y*0.006 + 1.3)*0.5 + 0.5)*220 + (math.sin(Y*0.017 + 0.7)*0.5 + 0.5)*120 \
              + random.uniform(0, 25)
        hgt = hgt*(0.15 + 0.85*depth) - 25
        v.co = Vector((X, Y, hgt))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, C_BACK, [])
mm = new_mat("MAT_Backdrop_Mountain"); nt = mm.node_tree; Nn = nt.nodes
geo = Nn.new("ShaderNodeNewGeometry"); sep = Nn.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
nzz = Nn.new("ShaderNodeTexNoise"); nzz.inputs["Scale"].default_value = 0.02; nt.links.new(geo.outputs["Position"], nzz.inputs["Vector"])
ad = Nn.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(nzz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 120
nt.links.new(sep.outputs["Z"], ad.inputs[2])
ramp = Nn.new("ShaderNodeValToRGB"); mr = Nn.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 60; mr.inputs["From Max"].default_value = 260
nt.links.new(ad.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (0.035, 0.04, 0.05, 1); ramp.color_ramp.elements[1].position = 0.55
ramp.color_ramp.elements[1].color = (0.55, 0.6, 0.75, 1)
nt.links.new(ramp.outputs["Color"], Nn["Principled BSDF"].inputs["Base Color"])
Nn["Principled BSDF"].inputs["Roughness"].default_value = 0.9
pine_m = flat_mat("MAT_Backdrop_Pine", (0.012, 0.025, 0.018), 0.9)
ground_m = flat_mat("MAT_Backdrop_Ground", (0.25, 0.27, 0.32), 0.9)
for nm, xc, f in (("BK_Mountains_E", L, 1), ("BK_Mountains_W", 0, -1)):
    mob = mountains(nm, xc, f); mob.data.materials.append(mm)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=600)
for v in bm.verts: v.co.z = -6.5; v.co.x += L/2
gob = obj_from_bm(bm, "BK_Ground_Snow", C_BACK, [ground_m])
bm = bmesh.new()
for i in range(220):
    side = 1 if i % 2 else -1
    x = (L + 70 if side > 0 else -70) + side*random.uniform(0, 220); y = random.uniform(-220, 220)
    hgt = random.uniform(9, 22); r = hgt*0.22
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=0, depth=hgt)
    for v in res["verts"]: v.co += Vector((x, y, -6.5 + hgt/2))
pob = obj_from_bm(bm, "BK_Pines", C_BACK, [pine_m])

# ---------------- WORLD: dusk gradient ----------------
wd = bpy.data.worlds.new("WLD_Dusk"); sc.world = wd
try: wd.use_nodes = True
except Exception: pass
wn = wd.node_tree.nodes; wl = wd.node_tree.links
bg = wn["Background"]; tc = wn.new("ShaderNodeTexCoord"); sp = wn.new("ShaderNodeSeparateXYZ")
wl.new(tc.outputs["Generated"], sp.inputs[0])
rp = wn.new("ShaderNodeValToRGB"); mr = wn.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.2; mr.inputs["From Max"].default_value = 1.0
wl.new(sp.outputs["Z"], mr.inputs["Value"]); wl.new(mr.outputs["Result"], rp.inputs["Fac"])
cr = rp.color_ramp; cr.elements[0].position = 0.0; cr.elements[0].color = (0.04, 0.045, 0.07, 1)
cr.elements[1].position = 1.0; cr.elements[1].color = (0.02, 0.035, 0.11, 1)
for pos, col in ((0.165, (0.95, 0.42, 0.22, 1)), (0.21, (0.75, 0.38, 0.40, 1)), (0.30, (0.30, 0.25, 0.48, 1)), (0.55, (0.08, 0.10, 0.28, 1))):
    e = cr.elements.new(pos); e.color = col
wl.new(rp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.6

# ---------------- LIGHTS (placeholders, warm 2700K-ish) ----------------
WARM = (1.0, 0.62, 0.32)
def light(name, typ, loc, energy, size=0.05, col=WARM):
    ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = col
    if typ in ("POINT", "SPOT"): ld.shadow_soft_size = size
    if typ == "AREA": ld.size = size
    lo = bpy.data.objects.new(name, ld); lo.location = loc; C_LIGHT.objects.link(lo); return lo
light("LGT_Salon_TableLamp", "POINT", (6.9, 2.55, 0.78), 45, 0.10)
light("LGT_Salon_DeskLamp", "POINT", (9.55, -0.55, 1.30), 35, 0.06)
a = light("LGT_Salon_Bounce", "AREA", (6.8, 0.0, 2.45), 70, 2.5, (1.0, 0.72, 0.48))
light("LGT_Kitchen_Sconce", "POINT", (1.6, 0.86, 1.78), 35, 0.08)
light("LGT_Bath_Ceiling", "POINT", (1.5, -1.05, 2.25), 70, 0.10)
light("LGT_Bath_MirrorWall", "POINT", (2.4, -3.0, 1.6), 30, 0.08)
light("LGT_Hall_Small", "POINT", (1.6, 0.0, 2.45), 12, 0.06)
sun = bpy.data.lights.new("LGT_Sun_EvalOnly", "SUN"); sun.energy = 2.5; sun.angle = math.radians(6); sun.color = (1.0, 0.93, 0.85)
so = bpy.data.objects.new("LGT_Sun_EvalOnly", sun); so.rotation_euler = (math.radians(40), 0, math.radians(35)); C_LIGHT.objects.link(so)
so.hide_render = True

# ---------------- CAMERAS ----------------
def cam(name, loc, target, lens, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 3000
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd); co.location = loc; C_CAM.objects.link(co)
    dvec = Vector(target) - Vector(loc); co.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler(); return co
cam("CAM_Salon_FromEntry", (3.82, -0.10, 1.25), (10.0, 0.25, 1.30), 17)
cam("CAM_Kitchen_FromDoor", (3.10, 0.82, 1.30), (0.0, 1.85, 1.10), 18)
cam("CAM_Bath_FromDoor", (3.10, -0.82, 1.32), (0.0, -1.55, 1.15), 18)
cam("CAM_Overview_Cutaway", (13.5, -9.0, 14.5), (5.0, 0.0, 0.4), 30)
cam("CAM_Plan_Top", (L/2, 0, 25), (L/2, 0, 0), 50, ortho=12.0)

# ---------------- render defaults ----------------
sc.render.engine = "CYCLES"; cy = sc.cycles
cy.device = "CPU"; cy.samples = 96; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True
try: cy.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 4
cy.sample_clamp_indirect = 8.0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.unit_settings.system = "METRIC"
sc.view_settings.exposure = 0.6

os.makedirs(ROOT + "/work", exist_ok=True); os.makedirs(ROOT + "/docs", exist_ok=True)
# plan JSON
plan = dict(units="m", origin="x=0 inner face west gable, y=0 ridge line, z=0 finished floor",
  envelope=dict(interior_length_x=P["L"], interior_width_y=P["W"], knee_wall_h=P["knee"], ridge_h_ceiling_planks=P["ridge"],
                roof_pitch_deg=round(math.degrees(math.atan(k)), 1), ridge_beam_underside=round(P["ridge"] - 0.34, 2),
                wall_thickness=dict(gable=gt, knee=kt, partition=P["part_t"], hall=P["hall_t"])),
  rooms=dict(
    salon=dict(x=[XP1, L], y=[-HW, HW], size=[round(L - XP1, 2), P["W"]], area_m2=round((L - XP1)*P["W"], 1), floor="old wide planks"),
    palier_hall=dict(x=[0, XP0], y=[-YH0, YH0], size=[XP0, 2*YH0], area_m2=round(XP0*2*YH0, 1), note="landing from stair door (west gable)"),
    cuisine=dict(x=[0, XP0], y=[YH1, HW], size=[XP0, round(HW - YH1, 2)], area_m2=round(XP0*(HW - YH1), 1), floor="old planks", backsplash="cream tiles 12x12 on hall wall x0-2.45 z0.88-1.62"),
    salle_de_bain=dict(x=[0, XP0], y=[-HW, -YH1], size=[XP0, round(HW - YH1, 2)], area_m2=round(XP0*(HW - YH1), 1), floor="dark slate 30x30",
                       tiles="sage 10x10 wainscot 1.0 m; shower zone x0-1.0 y-1.55..-0.65 tiled to 2.1 m")),
  openings={k_: dict(o) for k_, o in OPEN.items()},
  timber=dict(ridge_beam="0.24 x 0.34", rafters="0.14 x 0.18 @ ~0.9 m", purlins_salon="0.20 x 0.24 at |y|=1.9", wall_plates="0.16 x 0.20"),
  headroom_note="ceiling z = 3.0 - %.3f*|y|; >=1.8 m for |y| <= %.2f" % (k, (P["ridge"] - 1.8)/k))
json.dump(plan, open(ROOT + "/docs/grenier_plan_v1.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get("GRENIER_OUT", ROOT + "/work/grenier_shell_v1.blend"), compress=True)
print("SAVED OK")
