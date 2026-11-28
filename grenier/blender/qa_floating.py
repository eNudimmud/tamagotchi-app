# every loose part of trims/openings/timber must touch (<=3 mm) another object or another part
import bpy, bmesh, json
from mathutils.bvhtree import BVHTree
D = bpy.data; res = {}
objs = [o for o in D.objects if o.type == "MESH" and not o.name.startswith(("BK_", "VOL_"))]
trees = {}
for o in objs:
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); trees[o.name] = (BVHTree.FromBMesh(bm), bm)
def islands(bm):
    bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; isl = []
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); isl.append(x); st += [e.other_vert(x) for e in x.link_edges]
        out.append(isl)
    return out
for o in objs:
    if not o.name.startswith(("SM_Trim", "SM_Door", "SM_Window", "SM_Win_", "SM_CurtainRod", "SM_Timber", "SM_Glass")): continue
    bm = trees[o.name][1]; isl = islands(bm); floating = 0
    for part in isl:
        ok = False
        for v in part[::max(1, len(part)//40)]:
            for n, (t, _) in trees.items():
                if n == o.name: continue
                hit = t.find_nearest(v.co, 0.25)
                if hit[0] is not None and (hit[3] <= 0.003 or (v.co - hit[0]).dot(hit[1]) < 0): ok = True; break
            if ok: break
        if not ok:
            # also accept contact with another island of the same object (e.g. window bars touching frame)
            others = [p for p in isl if p is not part]
            from mathutils import Vector
            lo = Vector([min(v.co[i] for v in part) for i in range(3)]); hi = Vector([max(v.co[i] for v in part) for i in range(3)])
            for p in others:
                plo = Vector([min(v.co[i] for v in p) for i in range(3)]); phi = Vector([max(v.co[i] for v in p) for i in range(3)])
                if all(lo[i] <= phi[i] + 0.003 and plo[i] <= hi[i] + 0.003 for i in range(3)): ok = True; break
        floating += 0 if ok else 1
    res[o.name] = dict(parts=len(isl), floating=floating)
json.dump(res, open("/workspace/bender/apot/grenier/docs/qa_floating_" + bpy.path.basename(bpy.data.filepath)[:-6] + ".json", "w"), indent=1)
print("FLOATING", {k: v for k, v in res.items() if v["floating"]})
print("CHECKED", len(res), "objects", sum(v["parts"] for v in res.values()), "parts")
