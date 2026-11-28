# Extract a capsule/sphere collision set from Apot's rigged GLB (rest pose): one capsule per deform bone with enough
# skin weight, radius = 70th percentile distance of its skin verts to the bone segment. -> docs/physics/apot_capsules_v1.json
import bpy, json, math
from mathutils import Vector
from mathutils.geometry import intersect_point_line
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/bender/apot/work/v10/apot_v4_anim.glb")
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
for a in bpy.data.actions: pass
arm.animation_data_clear() if arm.animation_data else None
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("MESHES", [(m.name, len(m.data.vertices)) for m in meshes])
skin = max(meshes, key=lambda m: len(m.data.vertices) if "skin" in m.name.lower() or "body" in m.name.lower() else 0)
allv = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
zmin = min(v.z for v in allv); zmax = max(v.z for v in allv)
print("SKIN", skin.name, "height", round(zmax - zmin, 3))
B = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones if b.use_deform}
bv = [o.matrix_world @ v.co for o in meshes if o.name.startswith("APOT") for v in o.data.vertices]
zmin = min(v.z for v in bv); zmax = max(v.z for v in bv)
print("BODY height", round(zmax - zmin, 3), "bones", sorted(B)[:80])
MAJOR = ("hips", "spine", "chest", "torso", "neck", "head", "upper_arm", "forearm", "hand", "thigh", "shin", "foot")
SEL = {n: ht for n, ht in B.items() if n.split(".")[0].lower() in MAJOR or any(n.lower().startswith(m) for m in MAJOR) and "." in n and not any(f in n for f in ("index", "middle", "ring", "pinky", "thumb"))}
SEL = {n: ht for n, ht in SEL.items() if (ht[1] - ht[0]).length > 0.01}
pts = {n: [] for n in SEL}
import random
random.seed(1)
for p in random.sample(bv, min(len(bv), 30000)):
    best = None
    for n, (h, t) in SEL.items():
        q, f = intersect_point_line(p, h, t); f = max(0, min(1, f)); d = (p - (h + (t - h)*f)).length
        if best is None or d < best[0]: best = (d, n)
    pts[best[1]].append(best[0])
caps = []
for n, (h, t) in SEL.items():
    ds = sorted(pts[n])
    if len(ds) < 20: continue
    r = ds[int(len(ds)*0.80)]
    caps.append(dict(bone=n, a=list(h - Vector((0, 0, zmin))), b=list(t - Vector((0, 0, zmin))), r=round(r, 4), n=len(ds)))
print("CAPS", len(caps)); [print(c["bone"], c["r"], c["n"]) for c in caps]
json.dump(dict(source="work/v10/apot_v4_anim.glb (rest pose)", height=zmax - zmin, capsules=caps), open("/workspace/bender/apot/grenier/docs/physics/apot_capsules_v1.json", "w"), indent=1)
