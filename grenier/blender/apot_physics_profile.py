# Apot physics profile from the rigged GLB (rest pose, NOT rescaled): height/proportions, per-segment volume by voxelizing
# the closed skin mesh (1 cm), mass = volume x tissue density, COM, inertia, collision capsules (+ head convex hull),
# ragdoll joint limits. -> docs/physics/apot_body_v1.json, renders/physics/apot_collision_overlay.png
# blender -b -P scripts/apot_physics_profile.py
import bpy, bmesh, json, math, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_line
ROOT = "/workspace/bender/apot/grenier"; GLB = "/workspace/bender/apot/work/v10/apot_v4_anim.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
body = bpy.data.objects["APOT_Body"]; outfit = [o for o in bpy.data.objects if o.name.startswith("APOT_Outfit") and o.type == "MESH"][0]
stray = [o.name for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("APOT")]
def ev_verts(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); vs = np.array([list(e.matrix_world @ v.co) for v in me.vertices]); e.to_mesh_clear(); return vs
VB = ev_verts(body); VO = ev_verts(outfit)
z0 = min(VB[:, 2].min(), VO[:, 2].min())
H_body, H_dressed = VB[:, 2].max() - z0, max(VB[:, 2].max(), VO[:, 2].max()) - z0
B = {b.name: (np.array(arm.matrix_world @ b.head_local) - [0, 0, z0], np.array(arm.matrix_world @ b.tail_local) - [0, 0, z0]) for b in arm.data.bones if b.use_deform}
SEG_OF = lambda n: ("head" if n in ("head", "neck") else "pelvis" if n == "hips" else "torso" if n in ("spine", "chest") or n.startswith("shoulder")
                    else (n.split(".")[0] + "." + n.split(".")[1][-1]) if n.split(".")[0] in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot") and n.count(".") == 1
                    else ("hand." + n[-1]) if any(f in n for f in ("index", "middle", "ring", "pinky", "thumb")) else ("foot." + n[-1]) if n.startswith("toe") else None)
# ---- voxelize the evaluated skin (closed mesh) ----
e = body.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(e.matrix_world); e.to_mesh_clear()
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
nonman = sum(1 for ed in bm.edges if not ed.is_manifold); bmesh.ops.triangulate(bm, faces=bm.faces)
vol_exact = bm.calc_volume(signed=False); bvh = BVHTree.FromBMesh(bm)
h = 0.01; lo = VB.min(0) - 5*h; hi = VB.max(0) + 5*h
xs, ys, zs = [np.arange(lo[i], hi[i], h) + h/2 for i in range(3)]
def _dil(M):
    R = M.copy()
    for ax in range(3):
        for sh in (1, -1): R |= np.roll(M, sh, axis=ax)
    return R
def _ero(M): return ~_dil(~M)
class ndimage:
    @staticmethod
    def binary_erosion(M): return _ero(M)
    @staticmethod
    def binary_closing(M, iterations=1):
        R = M
        for _ in range(iterations): R = _dil(R)
        for _ in range(iterations): R = _ero(R)
        return R
    @staticmethod
    def binary_fill_holes(M):
        ext = np.zeros_like(M); ext[0, :, :] = ext[-1, :, :] = ext[:, 0, :] = ext[:, -1, :] = ext[:, :, 0] = ext[:, :, -1] = True; ext &= ~M
        while True:
            n = _dil(ext) & ~M
            if (n == ext).all(): break
            ext = n
        return ~ext
def bvh_of(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); b2 = bmesh.new(); b2.from_mesh(me); b2.transform(e.matrix_world); e.to_mesh_clear()
    bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-5); t = BVHTree.FromBMesh(b2); b2.free(); return t
def shell(tree):
    G = np.zeros((len(xs), len(ys), len(zs)), bool)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            for k, z in enumerate(zs):
                if tree.find_nearest(Vector((x, y, z)), h*0.9)[0] is not None: G[i, j, k] = True
    return G
t0 = time.time(); Gs = shell(bvh); Go = shell(bvh_of(outfit))
# skin alone is open under the onesie (torso/legs skin culled) -> only trusted for the head; the dressed envelope = skin U outfit,
# 3 cm closing seals neck/sleeve/face openings; then fill
S_skin = ndimage.binary_fill_holes(ndimage.binary_closing(Gs, iterations=2))
S = ndimage.binary_fill_holes(ndimage.binary_closing(Gs | Go, iterations=3))
shell_out = S & ~ndimage.binary_erosion(S); vox_w = np.where(shell_out[S], 0.5, 1.0)
ii = np.argwhere(S); P = np.stack([xs[ii[:, 0]], ys[ii[:, 1]], zs[ii[:, 2]]], 1); P[:, 2] -= z0
in_skin = S_skin[S]
EASE_VOX = int(__import__("os").environ.get("EASE", "2"))   # onesie ease+fabric removed from the clothed envelope (cm)
E = S.copy()
for _ in range(EASE_VOX): E = ndimage.binary_erosion(E)
in_body = E[S]
print("VOXELS", len(P), "vol", vox_w.sum()*h**3, "exact(open mesh, unreliable)", vol_exact, "t", round(time.time() - t0, 1), "nonmanifold", nonman)
# ---- nearest-bone assignment -> segments ----
names = [n for n in B if SEG_OF(n)]; A = np.array([B[n][0] for n in names]); Bt = np.array([B[n][1] for n in names])
AB = Bt - A; L2 = np.maximum((AB**2).sum(1), 1e-9)
best = np.full(len(P), 1e9); lab = np.zeros(len(P), int)
for k in range(len(names)):
    t = np.clip(((P - A[k]) @ AB[k])/L2[k], 0, 1); d = np.linalg.norm(P - (A[k] + t[:, None]*AB[k]), axis=1)
    m = d < best; best[m] = d[m]; lab[m] = k
seglab = np.array([SEG_OF(names[k]) for k in lab])
DENS = dict(head=1060.0, torso=1000.0, pelvis=1030.0, limb=1060.0)
dens_of = lambda s: DENS["head"] if s == "head" else DENS["torso"] if s == "torso" else DENS["pelvis"] if s == "pelvis" else DENS["limb"]
AX = {"head": ("neck", "head"), "torso": ("spine", "chest"), "pelvis": ("hips", "hips")}
for s in ("L", "R"):
    for part in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot"):
        AX[f"{part}.{s}"] = (f"{part}.{s}", f"toe.{s}" if part == "foot" and f"toe.{s}" in B else f"{part}.{s}")
scale_fix = 1.0
SEG = {}; Mtot = 0; Ctot = np.zeros(3)
for sname, (b0, b1) in AX.items():
    Q = P[seglab == sname]
    if len(Q) == 0: continue
    a, b = B[b0][0], B[b1][1]
    sel = (seglab == sname) & (in_skin if sname == 'head' else True if sname.startswith(('hand', 'foot')) else in_body); V = (vox_w[sel] if sname == 'head' or sname.startswith(('hand', 'foot')) else 1.0*np.ones(sel.sum())).sum()*h**3; rho = dens_of(sname); m = V*rho; Qm = P[sel]; c = Qm.mean(0)
    t = np.clip(((Q - a) @ (b - a))/max(((b - a)**2).sum(), 1e-9), 0, 1); d = np.linalg.norm(Q - (a + t[:, None]*(b - a)), axis=1)
    mid = (t > 0.1) & (t < 0.9) if (t > 0.1).sum() > 30 and ((t > 0.1) & (t < 0.9)).sum() > 30 else np.ones(len(t), bool)
    r = float(np.percentile(d[mid], 72))
    I = (m/len(Qm))*np.array([((Qm[:, 1]-c[1])**2 + (Qm[:, 2]-c[2])**2).sum(), ((Qm[:, 0]-c[0])**2 + (Qm[:, 2]-c[2])**2).sum(), ((Qm[:, 0]-c[0])**2 + (Qm[:, 1]-c[1])**2).sum()])
    seg = dict(bones=sorted({names[k] for k in set(lab[seglab == sname])}), volume_m3=round(V, 6), density=rho, mass_kg=round(m, 3),
               com=[round(x, 4) for x in c], inertia_diag_kgm2=[round(x, 5) for x in I], capsule=dict(a=[round(x, 4) for x in a], b=[round(x, 4) for x in b], r=round(r, 4)))
    if sname == "head":   # convex hull of the head voxels (decimated) for a tighter collider than the capsule
        hb = bmesh.new()
        for q in Q[np.random.default_rng(0).choice(len(Q), min(len(Q), 4000), replace=False)]: hb.verts.new(q)
        bmesh.ops.convex_hull(hb, input=hb.verts); bmesh.ops.dissolve_limit(hb, angle_limit=math.radians(8), verts=hb.verts, edges=hb.edges)
        hull = [[round(float(x), 4) for x in v.co] for v in hb.verts if v.link_faces]; seg["convex_hull_verts"] = hull; hb.free()
        seg["sphere"] = dict(c=[round(x, 4) for x in c], r=round(float(np.percentile(np.linalg.norm(Q - c, axis=1), 92)) + h/2, 4))
    if sname == "head":   # skin is culled behind/under the hood -> head tissue volume = sum of 1 cm slices of the 2D convex hull of the head skin
        from mathutils.geometry import convex_hull_2d
        Vh = 0.0; Mz = np.zeros(3); zb = B["neck"][0][2]
        for zz in np.arange(zb, VB[:, 2].max() - z0, 0.01):
            sl = VB[(VB[:, 2] - z0 >= zz) & (VB[:, 2] - z0 < zz + 0.01)][:, :2]
            if len(sl) < 3: continue
            hi_ = convex_hull_2d([tuple(q) for q in sl]); poly = sl[hi_]
            A_ = 0.5*abs(np.dot(poly[:, 0], np.roll(poly[:, 1], 1)) - np.dot(poly[:, 1], np.roll(poly[:, 0], 1)))
            Vh += A_*0.01; Mz += A_*0.01*np.array([poly[:, 0].mean(), poly[:, 1].mean(), zz + 0.005])
        V = Vh; m = V*rho; c = Mz/Vh; r_ = 0.5*(np.ptp(VB[VB[:, 2] - z0 > zb][:, 0]) + np.ptp(VB[VB[:, 2] - z0 > zb][:, 1]))/2
        I = 0.2*m*np.array([2*r_**2]*3)
        seg.update(volume_m3=round(V, 6), mass_kg=round(m, 3), com=[round(x, 4) for x in c], inertia_diag_kgm2=[round(x, 5) for x in I], volume_method="1 cm slices x 2D convex hull of head/neck skin")
    SEG[sname] = seg; Mtot += m; Ctot += m*c
COM = Ctot/Mtot
J = {"neck(head-torso)": dict(type="cone_twist", swing_deg=[40, 35], twist_deg=[-60, 60]),
     "spine(torso-pelvis)": dict(type="cone_twist", flex_deg=[-20, 45], lateral_deg=[-25, 25], twist_deg=[-25, 25]),
     "shoulder": dict(type="cone_twist", swing_deg=[110, 90], twist_deg=[-70, 70]), "elbow": dict(type="hinge", deg=[0, 145]),
     "wrist": dict(type="cone_twist", swing_deg=[60, 35], twist_deg=[-40, 40]), "hip": dict(type="cone_twist", flex_deg=[-15, 120], abduction_deg=[-20, 45], twist_deg=[-35, 35]),
     "knee": dict(type="hinge", deg=[0, 150]), "ankle": dict(type="hinge", deg=[-40, 30]), "joint_damping": "0.02-0.05 N*m*s/rad (relaxed toddler muscle tone)"}
head_h = VB[:, 2].max() - B["neck"][0][2] - 0
prop = dict(height_body_m=round(float(H_body), 3), height_dressed_incl_hood_m=round(float(H_dressed), 3), heads_tall=round(float(H_body/max(head_h, 1e-3)), 2),
            hip_joint_height_m=round(float(B["thigh.L"][0][2]), 3), leg_length_m=round(float(B["thigh.L"][0][2] - min(B["foot.L"][0][2], B["foot.L"][1][2])), 3),
            shoulder_height_m=round(float(B["upper_arm.L"][0][2]), 3), arm_span_m=round(float(VB[:, 0].max() - VB[:, 0].min()), 3),
            depth_m=round(float(VB[:, 1].max() - VB[:, 1].min()), 3), head_height_m=round(float(head_h), 3))
check = dict(grenier_door_clear_height_m=1.90, grenier_door_clear_width_m=0.73, sofa_seat_height_m=0.56, sofa_seat_depth_m=0.69,
             verdict=("consistent: ~0.9 m tall = toddler/child-size; doors and headroom are human-size so she fits everywhere; the 0.56 m seat is "
                      f"above her hip joint ({prop['hip_joint_height_m']} m) -> she must climb onto it like a 2-3 year old, legs stick out when sitting"))
OUTJ = dict(source=GLB, pose="rest (A-pose), unscaled", stray_meshes_ignored=stray, units="SI, z=0 at soles", proportions=prop, scale_check=check,
            method=dict(volume="1 cm voxelization. Head: closed APOT_Body skin only (hood air excluded). Rest: dressed envelope (skin U outfit; body skin is culled under the onesie) -> 3-voxel closing -> fill; shell voxels weighted 0.5. Head collider = hull incl. hood",
                        exact_skin_volume_m3=round(vol_exact, 5), voxel_volume_m3=round(float(vox_w.sum()*h**3), 5), skin_nonmanifold_edges=nonman,
                        segmentation="each voxel -> nearest deform bone -> body segment", collider_radius="72nd percentile voxel distance (armpit/crotch voxels are merged by the closing) to the segment axis (middle 80% of the segment)",
                        density_kg_m3=DENS, density_justification=("whole-body density of infants/toddlers ~1.01-1.05 g/cm3 (more fat than adults' 1.06-1.07); "
                        "head 1.06 (brain 1.04, skull/bone ~1.9 in a thin shell, scalp), torso 1.00 (air-filled lungs pull the chest down), "
                        "pelvis 1.03, limbs 1.06 (muscle 1.06, fat 0.92, bone)"), clothing="onesie/outfit mass ignored (~0.3 kg) or add as a fixed 0.3 kg on torso"),
            onesie_ease_removed_cm=EASE_VOX, dressed_envelope_volume_m3=round(float(vox_w.sum()*h**3), 4),
            reference_comparison=dict(WHO_median_weight_for_length_89cm_kg=12.4, ratio=round(Mtot/12.4, 2), note=('Apot is ~3.8x heavier than a human toddler of the same height: her '
              'design volume is 2.8 heads tall with a ~16 L cranium (adult human ~4 L) and very stocky limbs/hands; with real flesh density that is the honest mass. '
              'If a lighter, more toddler-like feel is wanted, the only physical lever is lower density (e.g. 400 kg/m3 hollow-boned alien) - not applied, JD to decide')),
            segments=SEG, total_mass_kg=round(Mtot, 3), com=[round(x, 4) for x in COM], com_height_ratio=round(float(COM[2]/H_body), 3), joint_limits=J)
json.dump(OUTJ, open(ROOT + "/docs/physics/apot_body_v1.json", "w"), indent=1, default=float)
print("MASS", round(Mtot, 2), "COM", COM.round(3), "props", prop)
for k, v in SEG.items(): print(" ", k, v["mass_kg"], "kg r", v["capsule"]["r"])

# ---- overlay render: Apot (rest pose) + translucent collision capsules / head hull ----
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 900, 700; sc.view_settings.view_transform = "AgX"
cm = bpy.data.materials.new("MAT_Collider"); cm.use_nodes = True; nt = cm.node_tree; bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.05, 0.6, 1.0, 1); bsdf.inputs["Alpha"].default_value = 0.35; bsdf.inputs["Emission Color"].default_value = (0.0, 0.35, 0.9, 1); bsdf.inputs["Emission Strength"].default_value = 0.4
bsdf.inputs['Alpha'].default_value = 1.0
gm = bpy.data.materials.new('MAT_Ghost'); gm.use_nodes = True; gb = gm.node_tree.nodes['Principled BSDF']; gb.inputs['Base Color'].default_value = (0.9, 0.85, 0.8, 1); gb.inputs['Alpha'].default_value = 0.18
for o in (body, outfit):
    pass
def capsule_obj(name, a, b, r):
    a = Vector(a) + Vector((0, 0, z0)); b = Vector(b) + Vector((0, 0, z0)); bm = bmesh.new(); L = (b - a).length
    q = (b - a).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() if L > 1e-4 else Matrix.Identity(4)
    if L > 1e-4: bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=r, radius2=r, depth=L, matrix=Matrix.Translation((a + b)/2) @ q)
    for p in (a, b): bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(cm)
    for pl in me.polygons: pl.use_smooth = True
    return o
for k, v in SEG.items():
    c = v["capsule"]
    if k == "head":
        hb = bmesh.new()
        for q in v["convex_hull_verts"]: hb.verts.new(Vector(q) + Vector((0, 0, z0)))
        bmesh.ops.convex_hull(hb, input=hb.verts); me = bpy.data.meshes.new("HULL_head"); hb.to_mesh(me); hb.free()
        o = bpy.data.objects.new("HULL_head", me); sc.collection.objects.link(o); me.materials.append(cm)
    else: capsule_obj("CAP_" + k, c["a"], c["b"], c["r"])
# COM marker
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=(COM[0], COM[1], COM[2] + z0)); mk = bpy.context.active_object
m2 = bpy.data.materials.new("MAT_COM"); m2.use_nodes = True; m2.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.2, 0.05, 1)
m2.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6; mk.data.materials.append(m2)
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name.startswith(("APOT", "CAP_", "HULL_")) and o != mk: o.hide_render = True
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.26, 0.28, 1)
L1 = bpy.data.lights.new("key", "AREA"); L1.energy = 400; L1.size = 2; lo_ = bpy.data.objects.new("key", L1); sc.collection.objects.link(lo_); lo_.location = (1.5, -2.0, 2.2)
lo_.rotation_euler = (Vector((0, 0, 0.5)) - lo_.location).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = 1.25; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
# Apot faces which way? use the outfit/body front = -y or +y: take the side with the face (head hull centroid offset)
outs = []
sc.render.film_transparent = True
APOTM = [o for o in bpy.data.objects if o.name.startswith("APOT") and o.type == "MESH"]
COLL = [o for o in bpy.data.objects if o.name.startswith(("CAP_", "HULL_"))] + [mk]
for tag, loc in (("front", (0, -4, 0.48 + z0)), ("side", (4, 0, 0.48 + z0))):
    co.location = loc; co.rotation_euler = (Vector((0, 0, 0.48 + z0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for pas, vis in (("mesh", APOTM), ("coll", COLL)):
        for o in APOTM + COLL: o.hide_render = o not in vis
        sc.render.filepath = f"/tmp/apotov_{tag}_{pas}.png"; bpy.ops.render.render(write_still=True)
    outs.append(tag)
print("OVERLAY", outs)
