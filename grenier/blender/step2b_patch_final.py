# step 2b final patch (applied on top of step2b_realism.py output):
# 1) practical lamps have no fixture yet (no furniture) -> their emitter spheres must not be seen by camera
#    (were showing as floating white orbs in front of the salon/bath windows). Glossy/diffuse lighting unchanged.
# 2) remove the experimental SunCap world node (wrong diagnosis), restoring the step2b world.
# 3) absolute exposures to bring mean luminance toward the refs.
import bpy, os
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type in ('POINT', 'SPOT'): o.visible_camera = False
nt = bpy.context.scene.world.node_tree
if "SunCap" in nt.nodes:
    nt.nodes.remove(nt.nodes["SunCap"]); nt.links.new(nt.nodes["Mix"].outputs[2], nt.nodes["Background"].inputs["Color"])
EXPO = {"salon": 1.75, "kitchen": 2.0, "bath": 2.0}  # absolute (idempotent)
for c in bpy.data.objects:
    if c.type == 'CAMERA' and "exposure" in c:
        for k, d in EXPO.items():
            if k in c.name.lower() and "close" not in c.name.lower():
                c["exposure"] = d; print("EXPO", c.name, c["exposure"])
out = os.environ.get("GRENIER_OUT", bpy.data.filepath)
bpy.ops.wm.save_as_mainfile(filepath=out); print("PATCHED FINAL", out)
# 4) interior lamps exclude the window glass as receiver (light linking), so their emitter spheres are not
#    mirrored in the panes as floating "moons" before furniture/fixtures exist. Render-only setting.
coll = bpy.data.collections.get("COL_LampExclGlass") or bpy.data.collections.new("COL_LampExclGlass")
for g in ("SM_Glass_Bath", "SM_Glass_Kitchen", "SM_Glass_Salon"):
    if g not in coll.objects: coll.objects.link(bpy.data.objects[g])
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type != 'SUN' and "Window" not in o.name:
        o.light_linking.receiver_collection = coll
for co in coll.collection_objects: co.light_linking.link_state = 'EXCLUDE'
bpy.ops.wm.save_as_mainfile(filepath=out); print("PATCHED GLASS-LINK", out)
