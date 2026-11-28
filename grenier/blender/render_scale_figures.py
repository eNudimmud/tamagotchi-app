# Scale check: neutral 1.75 m adult mannequin (standing + seated) and Apot (0.894 m GLB, rest pose) next to the sofa.
# blender -b work/<file>.blend -P scripts/render_scale_figures.py -- <sofa_json> <spp> <pct> <tag> <view> [<view> ...]
# views: refmatch (solved ref camera, 22 mm), front (CAM_Sofa_Front), eye (1.60 m eye height, 35 mm, 3.6 m away). Nothing is saved.
import bpy, bmesh, sys, json, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--")+1:]; SJ, spp, pct, tag, views = a[0], int(a[1]), int(a[2]), a[3], a[4:]
ROOT = "/workspace/bender/apot/grenier"; O = bpy.data.objects; D = bpy.data; sc = bpy.context.scene
S = json.load(open(ROOT + "/" + SJ)); SO = Vector(S["sofa_origin_world"]); G = S["bench_geometry"]; W = G["width"]
col = D.collections.new("COL_ScaleFigures"); sc.collection.children.link(col)
clay = D.materials.new("MAT_ScaleClay"); clay.use_nodes = True
b = clay.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.55, 0.55, 0.57, 1); b.inputs["Roughness"].default_value = 0.6

def seg(bm, p0, p1, r):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    q = d.to_track_quat("Z", "Y") if L > 1e-6 else Vector((0, 0, 1)).to_track_quat("Z", "Y")
    m = Matrix.Translation((p0 + p1)/2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r, r, L/2 + r, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=m)
def ell(bm, c, rad, rot=Matrix()):
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0, matrix=Matrix.Translation(c) @ rot.to_4x4() @ Matrix.Diagonal((*rad, 1)))

def mannequin(name, seated=False):
    """1.75 m adult, local frame: feet on z=0, facing -y. Standing: hip joints z 0.90, shoulders 1.43, head top 1.75.
    Seated: hip joints at local origin height hz (set by caller), knees forward."""
    bm = bmesh.new()
    if not seated:
        H = Vector((0, 0, 0.90)); tilt = Matrix()
        legs = [((s*0.09, 0, 0.90), (s*0.095, 0, 0.49), (s*0.10, 0, 0.08)) for s in (-1, 1)]
    else:
        H = Vector((0, 0, 0)); tilt = Matrix.Rotation(math.radians(-18), 3, "X")   # lean back (towards +y)
        legs = [((s*0.10, 0, 0), (s*0.11, -0.44, 0.02), None) for s in (-1, 1)]
    T = lambda v: H + tilt @ (Vector(v) - Vector((0, 0, 0.90)))          # upper body relative to the hip joint
    ell(bm, T((0, 0, 0.94)), (0.17, 0.11, 0.10), tilt)                  # pelvis
    ell(bm, T((0, 0, 1.08)), (0.15, 0.10, 0.14), tilt)                  # abdomen
    ell(bm, T((0, 0, 1.31)), (0.18, 0.115, 0.19), tilt)                 # chest
    seg(bm, T((0, 0, 1.46)), T((0, 0, 1.54)), 0.05)                     # neck
    ell(bm, T((0, -0.01, 1.635)), (0.077, 0.097, 0.115), tilt)          # head (0.23 m)
    for s in (-1, 1):
        sh, el, wr, hd = T((s*0.19, 0, 1.43)), T((s*0.22, 0.0, 1.13)), T((s*0.23, -0.02, 0.87)), T((s*0.23, -0.03, 0.70))
        if seated: el, wr, hd = T((s*0.22, 0.02, 1.15)), H + Vector((s*0.25, -0.22, 0.10)), H + Vector((s*0.25, -0.38, 0.08))
        seg(bm, sh, el, 0.046); seg(bm, el, wr, 0.038); seg(bm, wr, hd, 0.03)
    for hp, kn, an in legs:
        hp, kn = Vector(hp), Vector(kn)
        if an is None: an = Vector((kn.x, kn.y - 0.06, kn.z - 0.0))   # placeholder, fixed below by caller (shin to floor)
        else: an = Vector(an)
        seg(bm, hp, kn, 0.075)
        yield_ = (kn, an)
        mannequin.legs.append(yield_)
        if not seated:
            seg(bm, kn, an, 0.055); seg(bm, an + Vector((0, 0.04, -0.03)), an + Vector((0, -0.17, -0.05)), 0.045)
    return bm
mannequin.legs = []

def place(bm, name, loc, rz=0.0):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = D.objects.new(name, me); col.objects.link(ob); me.materials.append(clay)
    ob.location = loc; ob.rotation_euler = (0, 0, rz); return ob

# standing adult: just beyond the far (+x) arm, a little in front, turned slightly to the camera
place(mannequin("std"), "SCALE_Human175_Standing", SO + Vector((W/2 + 0.30, 0.45, 0.0)), math.radians(-15))   # beside the far arm, in the sofa's own depth (no foreground enlargement)
# seated adult on the middle seat: hip joint ~9 cm above the compressed cushion top, knees just past the cushion front
mannequin.legs = []
seat_top = G["deck_top"] + G["seat_cushion_dims"][2] - 0.07
hz = seat_top + 0.09; hy = G["seat_y0"] - 0.05 + 0.44
bm = mannequin("sit", seated=True)
for kn, _ in mannequin.legs:                                             # shins: knee straight down to the floor, feet forward
    kw = Vector(kn) + Vector((0, 0, hz)); ank = Vector((kw.x, kw.y - 0.06, 0.08))
    sh = (kw - ank).length
    seg(bm, kn, ank - Vector((0, 0, hz)), 0.055); seg(bm, ank - Vector((0, 0, hz)) + Vector((0, 0.04, -0.03)), ank - Vector((0, 0, hz)) + Vector((0, -0.17, -0.05)), 0.045)
sit = place(bm, "SCALE_Human175_Seated", SO + Vector((0.0, hy, hz)))
print("SEATED shin length %.3f (target ~0.42; >0.46 = seat too high, <0.38 = too low)" % sh, "hip z", round(hz, 3))

# Apot (rest pose, unscaled)
before = set(O)
bpy.ops.import_scene.gltf(filepath="/workspace/bender/apot/work/v10/apot_v4_anim.glb")
for o in [o for o in O if o not in before]:
    if o.type == "MESH" and not o.name.startswith("APOT"): D.objects.remove(o, do_unlink=True)
arm = [o for o in O if o.type == "ARMATURE" and o.name.startswith("APOT")][0]
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
zmin = min((o.matrix_world @ Vector(c)).z for o in O if o.type == "MESH" and o.name.startswith("APOT") for c in o.bound_box)
arm.location = SO + Vector((-W/2 + 0.55, -0.42, -zmin)); arm.rotation_euler = (0, 0, math.radians(-15))

for o in O:
    if o.name.startswith("SM_Door_Entry_"): o.hide_render = True
def cam_look(name, loc, tgt, lens):
    cd = D.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; co = D.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return co
CAMS = dict(refmatch=O["CAM_Salon_RefMatch"], front=O["CAM_Sofa_Front"],
            eye=cam_look("CAM_HumanEye", SO + Vector((0.45, -4.0, 1.60)), SO + Vector((0.25, 0.45, 0.70)), 35))
ce = O["CAM_Sofa_Front"]
stem = bpy.path.basename(D.filepath)[:-6]
for v in views:
    c = CAMS[v]; sc.camera = c; src = c if "exposure" in c else ce
    sc.view_settings.exposure = src.get("exposure", 1.6); sc.view_settings.white_balance_temperature = src.get("wb", 5000)
    sc.cycles.samples = spp; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, pct
    sc.render.filepath = ROOT + f"/renders/{stem}_scale_{v}{tag}.png"; bpy.ops.render.render(write_still=True); print("RENDER", v, sc.render.filepath)
