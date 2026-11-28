import bpy, bmesh, json, math, itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = "/workspace/bender/apot/grenier"; R = {}
dg = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith(("BK_", "VOL_"))]
tot_tris = 0; per = {}
for o in meshes:
    bm = bmesh.new(); bm.from_mesh(o.data)
    nonman = sum(1 for e in bm.edges if not e.is_manifold); bound = sum(1 for e in bm.edges if e.is_boundary)
    vol = bm.calc_volume(signed=True)
    # normals consistency: copy, recalc, count flipped
    bm2 = bm.copy(); bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    flipped = sum(1 for f1, f2 in zip(bm.faces, bm2.faces) if f1.normal.dot(f2.normal) < 0)
    tris = sum(len(f.verts) - 2 for f in bm.faces); tot_tris += tris
    uv = bool(o.data.uv_layers)
    per[o.name] = dict(tris=tris, non_manifold_edges=nonman, boundary_edges=bound, volume_m3=round(vol, 4),
                       normals_outward=vol > 0 and flipped == 0, scale=tuple(round(s, 4) for s in o.scale),
                       rot=tuple(round(r, 4) for r in o.rotation_euler), has_uv=uv, mats=[m.name if m else None for m in o.data.materials])
    bm.free(); bm2.free()
R["objects"] = per; R["total_tris_shell_no_backdrop"] = tot_tris
R["backdrop_tris"] = sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.name.startswith("BK_"))
# coplanar same-facing overlapping faces between different objects (z-fight risk)
faces = []
for o in meshes:
    mw = o.matrix_world
    for p in o.data.polygons:
        n = (mw.to_3x3() @ p.normal).normalized(); c = mw @ p.center
        vs = [mw @ o.data.vertices[i].co for i in p.vertices]
        faces.append((o.name, n, n.dot(c), vs, p.area))
zf = []
from collections import defaultdict
buck = defaultdict(list)   # spatial hash on (normal, plane offset) instead of all pairs
for i, F in enumerate(faces):
    buck[(round(F[1].x, 2), round(F[1].y, 2), round(F[1].z, 2), round(F[2] / 0.003))].append(i)
pairs = set()
for (nx, ny, nz, dk), lst in buck.items():
    cand = []
    for ddx in (-0.01, 0, 0.01):
        for ddy in (-0.01, 0, 0.01):
            for ddz in (-0.01, 0, 0.01):
                for dd in (-1, 0, 1): cand += buck.get((round(nx+ddx, 2), round(ny+ddy, 2), round(nz+ddz, 2), dk+dd), [])
    for i in lst:
        for j in cand:
            if i < j: pairs.add((i, j))
for (a, b) in pairs:
    A, B = faces[a], faces[b]
    if A[0] == B[0]: continue
    if A[1].dot(B[1]) < 0.999 or abs(A[2] - B[2]) > 0.0015: continue
    lo = [max(min(v[i] for v in A[3]), min(v[i] for v in B[3])) for i in range(3)]
    hi = [min(max(v[i] for v in A[3]), max(v[i] for v in B[3])) for i in range(3)]
    ext = sorted(h - l for l, h in zip(lo, hi))
    if ext[0] > -1e-4 and ext[1] > 0.01 and ext[2] > 0.01:
        zf.append((A[0], B[0], [round(x, 3) for x in A[1]], round(A[2], 3), round(ext[1]*ext[2], 3)))
R["coplanar_same_facing_overlaps"] = zf
# headroom by ray casting (all shell + timber), upward from floor
bms = bmesh.new()
for o in meshes:
    if o.name.startswith(("SM_Glass",)): continue
    t = o.data.copy(); t.transform(o.matrix_world); bms.from_mesh(t); bpy.data.meshes.remove(t)
bvh = BVHTree.FromBMesh(bms)
def up(x, y):
    h = bvh.ray_cast(Vector((x, y, 0.02)), Vector((0, 0, 1)), 10)
    return round(h[0].z, 3) if h[0] else None
R["headroom"] = {
  "salon_ridge_line (x=6.8,y=0) clear to ridge beam": up(6.8, 0.0),
  "salon between rafters near ridge (x=7.7,y=0.3)": up(7.7, 0.3),
  "salon under purlin (x=6.8,y=1.9)": up(6.8, 1.9),
  "salon at knee wall (x=6.8,y=3.45)": up(6.8, 3.45),
  "hall centre (x=1.8,y=0)": up(1.8, 0.0),
  "kitchen (x=1.0,y=1.2) work zone": up(1.0, 1.2),
  "bath shower (x=0.5,y=-1.1)": up(0.5, -1.1),
}
# doors: clear width/height via horizontal + vertical rays at 1 m Apot height
def clear(p, d):
    h = bvh.ray_cast(Vector(p), Vector(d), 5); return round(h[3], 3) if h[0] else None
R["door_clearance_for_1m_Apot"] = {
  "entry (partition, y=0)": dict(width=round(clear((3.66, -0.2, 1.0), (0, 1, 0)) + clear((3.66, -0.2, 1.0), (0, -1, 0)), 3),
                                 height=clear((3.66, 0, 0.05), (0, 0, 1))),
  "kitchen": dict(width=round(clear((2.9, 0.6, 1.0), (1, 0, 0)) + clear((2.9, 0.6, 1.0), (-1, 0, 0)), 3), height=clear((2.95, 0.6, 0.05), (0, 0, 1))),
  "bath": dict(width=round(clear((2.9, -0.6, 1.0), (1, 0, 0)) + clear((2.9, -0.6, 1.0), (-1, 0, 0)), 3), height=clear((2.95, -0.6, 0.05), (0, 0, 1)) - 0.015),
}
# walk test: a 0.5 m wide x 1.0 m tall Apot capsule-ish probe through each doorway (rays along path)
def walk(p0, p1):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0); ln = d.length; d.normalize(); side = Vector((0, 0, 1)).cross(d)
    for s in (-0.22, 0, 0.22):
        for z in (0.1, 0.5, 0.95):
            o = p0 + side*s + Vector((0, 0, z)); h = bvh.ray_cast(o, d, ln)
            if h[0]: return f"BLOCKED at {tuple(round(c,2) for c in h[0])}"
    return "clear"
R["apot_walk"] = {"hall->salon": walk((2.8, 0, 0), (5.0, 0, 0)), "hall->kitchen": walk((2.95, 0, 0.02), (2.95, 1.8, 0.02)),
                  "hall->bath": walk((2.95, 0, 0.02), (2.95, -1.8, 0.02))}
stem = bpy.path.basename(bpy.data.filepath)[:-6].replace("grenier_", "qa_")
json.dump(R, open(ROOT + f"/docs/{stem}.json", "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if k != "objects"}, indent=1))
bad = {k: v for k, v in per.items() if v["non_manifold_edges"] or not v["normals_outward"] or v["scale"] != (1, 1, 1)}
print("OBJECTS WITH ISSUES:", json.dumps(bad, indent=1)); print("TOTAL TRIS", tot_tris)
