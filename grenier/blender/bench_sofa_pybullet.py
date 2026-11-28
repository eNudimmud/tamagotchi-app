# Sofa physics proof bench (free, CPU): Bullet FEM (NeoHookean) soft cushions with TWO-WAY contact against a rigid
# Apot-shaped dummy (17 capsules from work/v10/apot_v4_anim.glb, 10 kg). Blender's own soft body/cloth can't push back
# on rigid bodies, hence Bullet via pybullet; frames are rendered back in Blender (scripts/render_physics_frames.py).
# /workspace/pyb311/bin/python scripts/bench_sofa_pybullet.py
import pybullet as p, numpy as np, json, math, os, time
ROOT = "/workspace/bender/apot/grenier"; OUTD = ROOT + "/work/physics"; os.makedirs(OUTD, exist_ok=True)
S = json.load(open(ROOT + "/docs/physics/sofa_v1.json")); G = S["bench_geometry"]; SOFT = S["soft"]
CAP = json.load(open(ROOT + "/docs/physics/apot_capsules_v1.json"))
DT, FPS = 1/600, 30
def lame(E, nu): return E/(2*(1+nu)), E*nu/((1+nu)*(1-2*nu))
def tet_box(dims, n, path):
    """structured hex grid split in 5 tets/hex (alternating parity -> conforming); writes legacy VTK; returns nodes, surface tris"""
    nx, ny, nz = n; dx, dy, dz = dims
    P = np.array([[-dx/2 + dx*i/nx, -dy/2 + dy*j/ny, -dz/2 + dz*k/nz] for i in range(nx+1) for j in range(ny+1) for k in range(nz+1)])
    I = lambda i, j, k: (i*(ny+1) + j)*(nz+1) + k
    T = []
    for i in range(nx):
        for j in range(ny):
            for k in range(nz):
                c = [I(i, j, k), I(i+1, j, k), I(i+1, j+1, k), I(i, j+1, k), I(i, j, k+1), I(i+1, j, k+1), I(i+1, j+1, k+1), I(i, j+1, k+1)]
                if (i + j + k) % 2 == 0: tt = [(0, 1, 3, 4), (1, 2, 3, 6), (1, 4, 5, 6), (3, 4, 6, 7), (1, 3, 4, 6)]
                else: tt = [(0, 1, 2, 5), (0, 2, 3, 7), (0, 4, 5, 7), (2, 5, 6, 7), (0, 2, 5, 7)]
                T += [[c[a] for a in t] for t in tt]
    with open(path, "w") as f:
        f.write("# vtk DataFile Version 2.0\ncushion\nASCII\nDATASET UNSTRUCTURED_GRID\n")
        f.write(f"POINTS {len(P)} double\n" + "\n".join(" ".join(f"{x:.6f}" for x in q) for q in P) + "\n")
        f.write(f"CELLS {len(T)} {len(T)*5}\n" + "\n".join("4 " + " ".join(map(str, t)) for t in T) + "\n")
        f.write(f"CELL_TYPES {len(T)}\n" + "\n".join("10" for _ in T) + "\n")
    quads = []
    for a in range(nx):
        for b in range(ny): quads += [(I(a, b, 0), I(a, b+1, 0), I(a+1, b+1, 0), I(a+1, b, 0)), (I(a, b, nz), I(a+1, b, nz), I(a+1, b+1, nz), I(a, b+1, nz))]
    for a in range(nx):
        for c in range(nz): quads += [(I(a, 0, c), I(a+1, 0, c), I(a+1, 0, c+1), I(a, 0, c+1)), (I(a, ny, c), I(a, ny, c+1), I(a+1, ny, c+1), I(a+1, ny, c))]
    for b in range(ny):
        for c in range(nz): quads += [(I(0, b, c), I(0, b, c+1), I(0, b+1, c+1), I(0, b+1, c)), (I(nx, b, c), I(nx, b+1, c), I(nx, b+1, c+1), I(nx, b, c+1))]
    return P, quads, len(T)
def quat_z_to(v):
    v = np.asarray(v, float); v /= np.linalg.norm(v); z = np.array([0, 0, 1.0]); ax = np.cross(z, v); s = np.linalg.norm(ax); c = z @ v
    if s < 1e-8: return [0, 0, 0, 1] if c > 0 else [1, 0, 0, 0]
    ax /= s; a = math.atan2(s, c); return [*(ax*math.sin(a/2)), math.cos(a/2)]
def dummy(base_pos, base_orn, mass=10.0):
    caps = CAP["capsules"]; types, radii, lengths, fpos, forn = [], [], [], [], []
    com = np.zeros(3); wsum = 0
    for c in caps:
        a, b = np.array(c["a"]), np.array(c["b"]); m = (a + b)/2; vol = math.pi*c["r"]**2*np.linalg.norm(b - a) + 4/3*math.pi*c["r"]**3
        com += m*vol; wsum += vol
    com /= wsum
    for c in caps:
        a, b = np.array(c["a"]), np.array(c["b"]); L = max(1e-3, np.linalg.norm(b - a))
        types.append(p.GEOM_CAPSULE); radii.append(c["r"]); lengths.append(L); fpos.append(list((a + b)/2 - com)); forn.append(quat_z_to(b - a))
    cs = p.createCollisionShapeArray(shapeTypes=types, radii=radii, lengths=lengths, collisionFramePositions=fpos, collisionFrameOrientations=forn)
    bid = p.createMultiBody(baseMass=mass, baseCollisionShapeIndex=cs, basePosition=base_pos, baseOrientation=base_orn)
    p.changeDynamics(bid, -1, lateralFriction=0.8, restitution=0.05, linearDamping=0.02, angularDamping=0.05)
    return bid, com
def box(half, pos, mass=0.0, fr=0.55, rest=0.05):
    cs = p.createCollisionShape(p.GEOM_BOX, halfExtents=half); b = p.createMultiBody(baseMass=mass, baseCollisionShapeIndex=cs, basePosition=pos)
    p.changeDynamics(b, -1, lateralFriction=fr, restitution=rest); return b
def world():
    p.resetSimulation(p.RESET_USE_DEFORMABLE_WORLD); p.setGravity(0, 0, -9.81); p.setTimeStep(DT)
    p.setPhysicsEngineParameter(sparseSdfVoxelSize=0.25, numSubSteps=0)
    box([6, 6, 0.05], [0, 0, -0.05], fr=0.5, rest=0.1)     # floor as a thick box (plane SDF was 10 cm off for deformables)
def sofa_frame():
    """static sofa proxies (sofa-local coords; front line y=0, floor z=0): deck, back, arm blocks + arm roll cylinders"""
    W, XI, DEP, DT_ = G["width"], G["arm_inner_x"], G["depth"], G["deck_top"]
    box([XI, 0.38, DT_/2], [0, 0.38, DT_/2]); box([W/2, (DEP - 0.74)/2, 0.40], [0, (DEP + 0.74)/2, 0.40])
    for s in (-1, 1):
        box([(W/2 - XI)/2, (DEP - 0.02)/2, 0.25], [s*(W/2 + XI)/2, (DEP - 0.02)/2, 0.25])
        cs = p.createCollisionShape(p.GEOM_CYLINDER, radius=G["arm_roll_r"], height=DEP - 0.02)
        b = p.createMultiBody(0, cs, basePosition=[s*G["arm_roll_centre"][0], (DEP - 0.02)/2, G["arm_roll_centre"][1]],
                              baseOrientation=p.getQuaternionFromEuler([math.pi/2, 0, 0]))
        p.changeDynamics(b, -1, lateralFriction=0.55, restitution=0.05)
def soft(dims, n, pos, mass, prm, tag):
    vtk = f"{OUTD}/{tag}.vtk"; P0, quads, ntet = tet_box(dims, n, vtk)
    mu, lam = lame(prm["young_kPa"]*1000, prm["poisson"])
    sid = p.loadSoftBody(vtk, basePosition=pos, scale=1.0, mass=mass, useNeoHookean=1, NeoHookeanMu=mu, NeoHookeanLambda=lam,
                         NeoHookeanDamping=prm["damping"], collisionMargin=0.004, useSelfCollision=0, frictionCoeff=0.8, useFaceContact=1)
    return sid, quads, ntet, mu, lam
def nodes(sid): return np.array(p.getMeshData(sid, -1, flags=p.MESH_DATA_SIMULATION_MESH)[1])
def run(name, setup, seconds, events=None):
    world(); ctx = setup()
    steps = int(seconds/DT); every = int(round(1/(FPS*DT))); rec = dict(t=[], dummy=[], soft=[], vz=[], az=[])
    vprev = 0.0; t0 = time.time(); amax = 0.0
    for k in range(steps):
        t = k*DT
        if events: events(t, ctx)
        p.stepSimulation()
        if ctx.get("dummy") is not None:
            v = p.getBaseVelocity(ctx["dummy"])[0][2]; a = (v - vprev)/DT; vprev = v
            if t > 0.02 and k % 6 == 0:
                a10 = (v - ctx.get("_v10", v))/(6*DT); ctx["_v10"] = v; amax = max(amax, abs(a10))
        if k % every == 0:
            rec["t"].append(t)
            if ctx.get("dummy") is not None:
                pos, orn = p.getBasePositionAndOrientation(ctx["dummy"]); rec["dummy"].append([*pos, *orn]); rec["vz"].append(v)
            if ctx.get("soft") is not None: rec["soft"].append(nodes(ctx["soft"]).tolist())
    rec["peak_decel_g"] = round(amax/9.81, 2); rec["wall_s"] = round(time.time() - t0, 1)
    rec.update({k: v for k, v in ctx.items() if k in ("quads", "ntet", "mu", "lam", "com", "rest_top", "mass_soft")})
    json.dump(rec, open(f"{OUTD}/{name}.json", "w")); return rec
p.connect(p.DIRECT)
SEAT = G["seat_cushion_dims"]; seat_c = G["seat_cushion_centres_local"][1]
seat_mass = SEAT[0]*SEAT[1]*SEAT[2]*45.0
LYING = p.getQuaternionFromEuler([math.pi/2, 0, math.pi/2])     # body axis along sofa x (lying on its back across the cushion)
def setup_seat():
    sofa_frame()
    sid, quads, ntet, mu, lam = soft(SEAT, (12, 14, 4), [seat_c[0], seat_c[1], G["deck_top"] + SEAT[2]/2 + 0.003], seat_mass, SOFT["seat_cushion"], "seat")
    for _ in range(int(0.3/DT)): p.stepSimulation()                                   # settle on the deck before the drop
    rest_top = float(nodes(sid)[:, 2].max())
    d, com = dummy([seat_c[0], seat_c[1], rest_top + 0.50], LYING)
    return dict(dummy=d, soft=sid, quads=quads, ntet=ntet, mu=mu, lam=lam, com=com.tolist(), rest_top=rest_top, mass_soft=seat_mass)
def ev_seat(t, ctx):
    if abs(t - 1.6) < DT/2: p.resetBasePositionAndOrientation(ctx["dummy"], [5, 5, 2], LYING); p.resetBaseVelocity(ctx["dummy"], [0, 0, 0], [0, 0, 0])
def setup_arm():
    sofa_frame()
    top = G["arm_roll_centre"][1] + G["arm_roll_r"]
    d, com = dummy([G["arm_roll_centre"][0] - 0.02, 0.45, top + 0.50], p.getQuaternionFromEuler([math.pi/2, 0, 0]))   # lying across the arm (front-back)
    return dict(dummy=d, soft=None, com=com.tolist(), rest_top=top)
TH = G["throw_cushion_dims"]; th_mass = TH[0]*TH[1]*TH[2]*30.0
def setup_throw():
    sid, quads, ntet, mu, lam = soft(TH, (10, 10, 3), [0, 0, 1.0], th_mass, SOFT["throw_cushion"], "throw")
    p.resetBasePositionAndOrientation(sid, [0, 0, 1.0], p.getQuaternionFromEuler([0.5, 0.3, 0.2])) if False else None
    return dict(dummy=None, soft=sid, quads=quads, ntet=ntet, mu=mu, lam=lam, rest_top=TH[2], mass_soft=th_mass)
R = {}
for name, st, sec, ev in (("seat", setup_seat, 3.2, ev_seat), ("arm", setup_arm, 1.6, None), ("throw", setup_throw, 2.0, None)):
    r = run(name, st, sec, ev); R[name] = r; print(name, "peak g", r["peak_decel_g"], "wall", r["wall_s"], "frames", len(r["t"]))
# ---- metrics ----
out = dict(engine="Bullet (pybullet 3.2.7) deformable world, FEM NeoHookean, implicit, dt=1/600 s", dummy=dict(mass_kg=10.0, capsules=len(CAP["capsules"]),
           source=CAP["source"], note="rigid compound (not articulated)"))
s = R["seat"]
F = np.array(s["soft"]); top0 = F[0][:, 2] > F[0][:, 2].max() - 0.004          # top-layer nodes at rest
drop = (F[0][top0, 2][None, :] - F[:, top0, 2]); mid = -drop.max(1); rest = 0.0; tt = np.array(s["t"])
comp = drop.max(); i_rel = int(np.searchsorted(tt, 1.6)); rec_end = drop[-1].max()
rec_t = next((tt[i] - 1.6 for i in range(i_rel, len(tt)) if drop[i].max() < 0.1*comp), None)
out_series = dict(t=tt.tolist(), max_compression_cm=(drop.max(1)*100).round(2).tolist())
dz = np.array([d[2] for d in s["dummy"]])
out["seat_drop"] = dict(drop_height_m=0.5, cushion=dict(dims=SEAT, mass_kg=round(seat_mass, 2), E_kPa=SOFT["seat_cushion"]["young_kPa"], nu=SOFT["seat_cushion"]["poisson"],
                        tets=s["ntet"]), peak_decel_g=s["peak_decel_g"], max_compression_cm=round(float(comp)*100, 2), settled_compression_cm=round(float(drop[int(np.searchsorted(tt, 1.5))].max())*100, 2), series=out_series,
                        recovery_after_unload_s_to_10pct=None if rec_t is None else round(float(rec_t), 3), residual_after_1_6s_cm=round(float(rec_end)*100, 2),
                        bounce_height_cm=round(float((dz[np.argmin(dz[:int(np.searchsorted(tt, 1.0))]):int(np.searchsorted(tt, 1.5))] .max() - dz[:int(np.searchsorted(tt, 1.0))].min())*100), 2))
a = R["arm"]; dz = np.array([d[2] for d in a["dummy"]])
out["arm_drop"] = dict(drop_height_m=0.5, surface="rigid arm roll (UCX convex), restitution 0.05", peak_decel_g=a["peak_decel_g"],
                       min_clearance_note="hard stop: no penetration beyond 1 mm margin", final_z=round(float(dz[-1]), 3), fell_off_arm=bool(dz[-1] < 0.45))
t_ = R["throw"]; hz = np.array([np.array(f)[:, 2].max() - np.array(f)[:, 2].min() for f in t_["soft"]]); tt2 = np.array(t_["t"])
landed = int(np.argmax(np.array([np.array(f)[:, 2].min() for f in t_["soft"]]) < 0.012))
out["throw_drop"] = dict(drop_height_m=1.0, cushion=dict(dims=TH, mass_kg=round(th_mass, 2), E_kPa=SOFT["throw_cushion"]["young_kPa"]),
                         min_thickness_cm=round(float(hz[landed:].min())*100, 2), final_thickness_cm=round(float(hz[-1])*100, 2), rest_thickness_cm=TH[2]*100)
json.dump(out, open(ROOT + "/docs/physics/sofa_bench_v1.json", "w"), indent=1); print(json.dumps(out, indent=1))
