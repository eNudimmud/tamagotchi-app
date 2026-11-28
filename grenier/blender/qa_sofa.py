# blender -b work/grenier_v8_sofa.blend -P scripts/qa_sofa.py -- docs/qa_v8_sofa.json : manifold/normals/tris of COL_Sofa + overlaps vs shell
import bpy, bmesh, sys, json
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index("--")+1]; ROOT = "/workspace/bender/apot/grenier"
dg = bpy.context.evaluated_depsgraph_get(); O = bpy.data.objects
def bmw(ob):
    bm = bmesh.new(); bm.from_object(ob, dg); bm.transform(ob.matrix_world); return bm
R = dict(objects={}, overlaps={}); tot = 0
for ob in bpy.data.collections["COL_Sofa"].all_objects:
    if ob.type != "MESH": continue
    bm = bmw(ob); nm = sum(1 for e in bm.edges if not e.is_manifold); bd = sum(1 for e in bm.edges if e.is_boundary)
    bmesh.ops.triangulate(bm, faces=bm.faces); tri = len(bm.faces)
    vol = bm.calc_volume(signed=True); tot += tri
    R["objects"][ob.name] = dict(tris=tri, non_manifold_edges=nm, boundary_edges=bd, signed_volume_m3=round(vol, 5), normals_out=vol > 0); bm.free()
R["sofa_tris_total"] = tot
shell = [n for n in ("SM_Timber_Frame", "SM_Wall_Knee", "SM_Floor_Planks", "SM_Roof_CeilingPlanks") if n in O]
trees = {n: BVHTree.FromBMesh(bmw(O[n])) for n in shell}
for ob in bpy.data.collections["COL_Sofa"].all_objects:
    if ob.type != "MESH": continue
    t = BVHTree.FromBMesh(bmw(ob))
    for n, ts in trees.items():
        k = len(t.overlap(ts))
        if k: R["overlaps"][f"{ob.name} x {n}"] = k
json.dump(R, open(ROOT + "/" + out, "w"), indent=1)
print("QA", json.dumps(dict(tris=tot, bad=[k for k, v in R["objects"].items() if v["non_manifold_edges"] or v["boundary_edges"] or not v["normals_out"]], overlaps=R["overlaps"])))
