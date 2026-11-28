# blender -b work/grenier_shell_v1.blend -P scripts/render_views.py -- <view> <scale%> <samples> [suffix]
import bpy, sys, time, json, os
a = sys.argv[sys.argv.index("--")+1:]
view, pct, spp = a[0], int(a[1]), int(a[2]); suf = a[3] if len(a) > 3 else ""
ROOT = "/workspace/bender/apot/grenier"; sc = bpy.context.scene
CAMS = dict(beam="CAM_Close_BeamJoint", skirting="CAM_Close_SkirtingCorner", knob="CAM_Close_DoorKnob", tile="CAM_Close_TileCorner", reveal="CAM_Close_WindowReveal", floor="CAM_Close_FloorDistance", salon="CAM_Salon_FromEntry", kitchen="CAM_Kitchen_FromDoor", bath="CAM_Bath_FromDoor",
            overview="CAM_Overview_Cutaway", plan="CAM_Plan_Top",
            winsalon="CAM_Close_WinSalon", winsalon_open="CAM_Close_WinSalonOpen", winsalonw_open="CAM_Close_WinSalon", winkitchen="CAM_Close_WinKitchen", winkitchen_open="CAM_Close_WinKitchen",
            winbath="CAM_Close_WinBath", winbath_open="CAM_Close_WinBath", winext="CAM_Close_WinExterior", winext_open="CAM_Close_WinExterior",
            handleA="CAM_Close_HandleA", handleB="CAM_Close_HandleB", doorhinge="CAM_Close_DoorHinge",
            doorA="CAM_Close_DoorFaceA", doorB="CAM_Close_DoorFaceB", strap="CAM_Close_StrapHinge", cremone="CAM_Close_Cremone", door60="CAM_Close_Door60",
            sofa_win="CAM_Sofa_FromWindow", sofa_front="CAM_Sofa_Front", sofa_arm="CAM_Close_SofaArm", sofa_plaid="CAM_Close_Plaid", refmatch="CAM_Salon_RefMatch")
CLOSE = ("beam","skirting","knob","tile","reveal","floor","winsalon","winsalon_open","winsalonw_open","winkitchen","winkitchen_open","winbath","winbath_open","winext","winext_open","handleA","handleB","doorhinge","doorA","doorB","strap","cremone","door60","sofa_arm","sofa_plaid")
if view == "refmatch":   # camera solved from the window in refs/salon_vue1 (created here for older files); entry door leaf hidden (ref camera stands past it)
    import math as _m
    if "CAM_Salon_RefMatch" not in bpy.data.objects:
        _ce = bpy.data.objects["CAM_Salon_FromEntry"]; _cd = bpy.data.cameras.new("CAM_Salon_RefMatch"); _cd.lens = 22; _cd.sensor_width = 36
        _co = bpy.data.objects.new("CAM_Salon_RefMatch", _cd); sc.collection.objects.link(_co); _co.location = (3.8, -0.15, 1.22)
        _co.rotation_euler = (_m.radians(82.0), 0, _m.radians(-72.8))
        for k_ in _ce.keys(): _co[k_] = _ce[k_]
    for o in bpy.data.objects:
        if o.name.startswith("SM_Door_Entry_"): o.hide_render = True
sc.camera = bpy.data.objects[CAMS[view]]
sc.render.resolution_percentage = pct; sc.cycles.samples = spp
if view in CLOSE: sc.render.resolution_x, sc.render.resolution_y = 800, 500
if view.endswith("_open"):   # functional test: open the window's main sash ~40 deg, crémone lever turned up
    import math as _m
    k_ = {"winsalon": "Salon", "winsalonw": "Salon", "winkitchen": "Kitchen", "winbath": "Bath", "winext": "Salon"}[view[:-5]]
    hn = f"EMPTY_Win_{k_}_HingeR" if f"EMPTY_Win_{k_}_HingeR" in bpy.data.objects else f"EMPTY_Win_{k_}_HingeL"
    he = bpy.data.objects[hn]; he.rotation_euler.z += _m.radians(40) * he["open_sign"]
    ce = bpy.data.objects.get(f"EMPTY_Win_{k_}_CremoneLever")
    if ce:   # crémone lever turned 90 deg (unlocked)
        mw = ce.matrix_world.copy(); R = mw.to_3x3() @ __import__("mathutils").Matrix.Rotation(_m.radians(90), 3, "Y")
        ce.matrix_world = __import__("mathutils").Matrix.Translation(mw.translation) @ R.to_4x4()
if view == "door60":   # functional test: kitchen door swung from its 95 deg rest to 60 deg, levers pressed
    import math as _m
    he = bpy.data.objects["EMPTY_Door_Kitchen_Hinge"]
    he.rotation_euler.z += _m.radians(60 - he["rest_open_deg"]) * he["open_sign"]
if view in ("overview", "plan"):
    for n in ("SM_Roof_CeilingPlanks", "SM_Timber_Frame") + tuple(o.name for o in bpy.data.objects if o.name.startswith("SM_CurtainRod")):
        bpy.data.objects[n].hide_render = True
    bpy.data.objects["LGT_Sun_EvalOnly"].hide_render = False
    bpy.data.objects["LGT_Salon_Bounce"].hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith(("BK_", "VOL_")): o.hide_render = True
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
if view == "plan":
    sc.render.resolution_x, sc.render.resolution_y = 1500, 1100
    sc.camera.data.ortho_scale = 12.4
    bpy.data.objects["LGT_Sun_EvalOnly"].rotation_euler = (0, 0, 0)
    bpy.data.objects["LGT_Sun_EvalOnly"].data.energy = 3.0
    for o in bpy.data.objects:
        if o.name.startswith(("BK_", "SM_Glass")): o.hide_render = True
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name != "LGT_Sun_EvalOnly": o.hide_render = True
stem = bpy.path.basename(bpy.data.filepath)[:-6]
if "exposure" in sc.camera: sc.view_settings.exposure = sc.camera["exposure"]
if "wb" in sc.camera: sc.view_settings.white_balance_temperature = sc.camera["wb"]
out = f"{ROOT}/renders/{stem}_{view}{suf}.png"; sc.render.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
print(f"RENDER {view} {pct}% {spp}spp {dt:.1f}s -> {out}")
log = f"{ROOT}/renders/render_times_{stem}.json"
d = json.load(open(log)) if os.path.exists(log) else {}
d[view + suf] = dict(seconds=round(dt, 1), samples=spp, res=[sc.render.resolution_x*pct//100, sc.render.resolution_y*pct//100])
json.dump(d, open(log, "w"), indent=1)
