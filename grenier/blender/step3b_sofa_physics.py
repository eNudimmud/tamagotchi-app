# STEP 3b: sofa physics proof bench, run INSIDE Blender (numpy), renders low-res frames of the real meshes.
# Soft cushions = volumetric Kelvin-Voigt mass-spring lattice (structural + shear + body-diagonal springs, foam densification),
# spring constant CALIBRATED to the target Young's modulus by a virtual uniaxial compression test; two-way penalty contact
# with the Apot ragdoll from docs/physics/apot_body_v1.json (position-based, capsule colliders); hard upholstered arm = stiff contact.
# Per-tet volumetric term (bulk + densification) stops lattice shear-collapse. RENDER_ONLY=1 re-renders from work/physics/bench_cache_v1.pkl
# blender -b work/grenier_v6_sofa.blend -P scripts/step3b_sofa_physics.py
import bpy, bmesh, math, json, time, os
import numpy as np
from mathutils import Vector, Matrix
ROOT = "/workspace/bender/apot/grenier"; O = bpy.data.objects; D = bpy.data; sc = bpy.context.scene
SV = os.environ.get("SOFA_V", "v1")   # v1 | v2 : which sofa (docs/physics/sofa_<v>.json) -> docs/physics/sofa_bench_<v>.json
S = json.load(open(ROOT + f"/docs/physics/sofa_{SV}.json")); G = S["bench_geometry"]; SOFT = S["soft"]
SKIP_THROW = bool(os.environ.get("SKIP_THROW"))
SO = Vector(S["sofa_origin_world"]); OUT = ROOT + "/renders/physics"; os.makedirs(OUT, exist_ok=True)
G_ = 9.81; FPS = 30

class Lattice:
    def __init__(s, dims, n, mass, E, damp_ratio, fixed_bottom):
        s.n = n; nx, ny, nz = n; s.dims = np.array(dims, float)
        g = np.stack(np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), np.linspace(0, 1, nz), indexing="ij"), -1).reshape(-1, 3)
        s.uvw = g; s.X0 = (g - 0.5)*s.dims; s.N = len(g); s.m = mass/s.N
        idx = np.arange(s.N).reshape(nx, ny, nz); P = []
        for o in [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1),(1,1,1),(1,1,-1),(1,-1,1),(1,-1,-1)]:
            a = idx[max(0,-o[0]):nx-max(0,o[0]), max(0,-o[1]):ny-max(0,o[1]), max(0,-o[2]):nz-max(0,o[2])]
            b = idx[max(0,o[0]):nx-max(0,-o[0]) if o[0] < 0 else nx, max(0,o[1]):ny-max(0,-o[1]) if o[1] < 0 else ny, max(0,o[2]):nz-max(0,-o[2]) if o[2] < 0 else nz]
            b = idx[max(0,o[0]):nx+min(0,o[0]), max(0,o[1]):ny+min(0,o[1]), max(0,o[2]):nz+min(0,o[2])]
            P.append(np.stack([a.ravel(), b.ravel()], 1))
        s.sp = np.concatenate(P); s.L0 = np.linalg.norm(s.X0[s.sp[:, 1]] - s.X0[s.sp[:, 0]], axis=1)
        s.h = s.dims/(np.array(n) - 1); s.fixed = (g[:, 2] < 1e-9) if fixed_bottom else np.zeros(s.N, bool)
        s.top = g[:, 2] > 1 - 1e-9; s.k = 1.0; s.zeta = damp_ratio
        # 6-tet (Kuhn) split of every hex cell -> volumetric term (foam bulk modulus + densification + inversion barrier):
        # stops the shear collapse a pure spring lattice shows under a heavy body
        T = []
        for (a, b, c) in [((1,0,0),(1,1,0),(1,1,1)), ((1,0,0),(1,0,1),(1,1,1)), ((0,1,0),(1,1,0),(1,1,1)), ((0,1,0),(0,1,1),(1,1,1)), ((0,0,1),(1,0,1),(1,1,1)), ((0,0,1),(0,1,1),(1,1,1))]:
            q = lambda o: idx[o[0]:nx-1+o[0], o[1]:ny-1+o[1], o[2]:nz-1+o[2]].ravel()
            T.append(np.stack([q((0,0,0)), q(a), q(b), q(c)], 1))
        s.tet = np.concatenate(T); s.V0 = s.tvol(s.X0); s.set_E(E)
    def set_E(s, E, kscale=None):
        s.E = E; s.k = (kscale if kscale else 1.0)*E*float(np.mean(s.h))   # per-spring axial stiffness (scaled by L0 below)
        s.c = 2*s.zeta*math.sqrt(s.k*s.m)                                   # dashpot along each spring
    def tvol(s, x):
        a, b, c, d = (x[s.tet[:, k]] for k in range(4)); return np.einsum("ij,ij->i", b - a, np.cross(c - a, d - a))/6
    def vol_forces(s, x, F):
        a, b, c, d = (x[s.tet[:, k]] for k in range(4)); J = (np.einsum("ij,ij->i", b - a, np.cross(c - a, d - a))/6)/s.V0
        K = 0.8*s.E*np.minimum(1 + 40*np.clip(0.45 - J, 0, None)**2/0.04 + 200*np.clip(0.15 - J, 0, None), 14.0)   # densification below ~45 % volume, barrier below 15 %
        coef = (-K*(J - 1)*np.sign(s.V0))[:, None]/6
        g1 = np.cross(c - a, d - a); g2 = np.cross(d - a, b - a); g3 = np.cross(b - a, c - a); G = [-(g1 + g2 + g3), g1, g2, g3]
        for k in range(4):
            for ax in range(3): F[:, ax] += np.bincount(s.tet[:, k], coef[:, 0]*G[k][:, ax], s.N)
    def forces(s, x, v):
        i, j = s.sp[:, 0], s.sp[:, 1]; d = x[j] - x[i]; L = np.linalg.norm(d, axis=1) + 1e-12; u = d/L[:, None]
        strain = (L - s.L0)/s.L0; comp = np.clip(-strain, 0, 1)
        ks = s.k*(float(np.mean(s.h))/s.L0)*(1 + 10*np.clip(comp - 0.55, 0, None)**2/0.04)   # foam densification beyond ~55 %
        f = (ks*(L - s.L0) + s.c*np.einsum("ij,ij->i", v[j] - v[i], u))[:, None]*u
        F = np.zeros_like(x)
        for a in range(3):
            F[:, a] += np.bincount(i, f[:, a], s.N) - np.bincount(j, f[:, a], s.N)
        s.vol_forces(x, F)
        return F
def calibrate_indent(lat, E_target, R):
    """ILD-style: flat rigid pad (radius R) pressing the top with 5 % of E, bottom fixed, lateral free; scale k until the
    mean sink under the pad equals the 1-D foam answer q*h/E"""
    ks = 1.0; r = np.hypot(lat.X0[:, 0], lat.X0[:, 1]); under = lat.top & (r < R)
    for it in range(4):
        lat.set_E(E_target, ks); x = lat.X0.copy(); v = np.zeros_like(x); q = 0.05*E_target
        f1 = q*math.pi*R*R/under.sum(); dt = min(0.25*math.sqrt(lat.m/(lat.k*14)), 1.5e-4)
        for k in range(7000):
            F = lat.forces(x, v); F[under, 2] -= f1; F -= 4*math.sqrt(lat.k*lat.m)*v
            v += dt*F/lat.m; v[lat.fixed] = 0; x += dt*v
        strain = -(x[under, 2] - lat.X0[under, 2]).mean()/lat.dims[2]; E_eff = q/max(strain, 1e-6); ks *= E_target/E_eff
    lat.set_E(E_target, ks); return dict(method="indentation, pad footprint", E_target_kPa=E_target/1000, E_eff_kPa_last_iter=round(E_eff/1000, 3), k_scale=round(ks, 4))
def calibrate(lat, E_target):
    """virtual uniaxial compression (bottom fixed, uniform pressure 5 % of E on the top, lateral free) -> scale k"""
    ks = 1.0
    for it in range(3):
        lat.set_E(E_target, ks); x = lat.X0.copy(); v = np.zeros_like(x); q = 0.05*E_target
        A = lat.dims[0]*lat.dims[1]; ftop = q*A/lat.top.sum(); dt = min(0.25*math.sqrt(lat.m/(lat.k*14)), 1.5e-4)
        for k in range(6000):
            F = lat.forces(x, v); F[lat.top, 2] -= ftop; F -= 4*math.sqrt(lat.k*lat.m)*v
            v += dt*F/lat.m; v[lat.fixed] = 0; x += dt*v
        strain = -(x[lat.top, 2].mean() - lat.X0[lat.top, 2].mean())/lat.dims[2]
        E_eff = q/max(strain, 1e-6); ks *= E_target/E_eff
    lat.set_E(E_target, ks); return dict(E_target_kPa=E_target/1000, E_measured_kPa_before_last_scale=round(E_eff/1000, 3), k_scale=round(ks, 4))

# ============================ Apot ragdoll (from docs/physics/apot_body_v1.json) ============================
APJ = json.load(open(ROOT + "/docs/physics/apot_body_v1.json")); SEGJ = APJ["segments"]
WA, XI, DECK = G["width"]/2, G["arm_inner_x"], G["deck_top"]; XR, ZR = G["arm_roll_centre"]; RR = G["arm_roll_r"]; SW = G["seat_cushion_dims"][0]
def ang_rng(Xr, ref, jnt, ch, amin, amax):
    """distance range ref<->child for an interior joint angle alpha in [amin, amax] deg (180 = straight); always includes the rest pose"""
    u = np.linalg.norm(Xr[ref] - Xr[jnt]); w = np.linalg.norm(Xr[ch] - Xr[jnt]); d = lambda a: math.sqrt(max(u*u + w*w - 2*u*w*math.cos(math.radians(a)), 0))
    d0 = np.linalg.norm(Xr[ref] - Xr[ch]); return min(d(amin), d0), max(d(amax), d0)
class Ragdoll:
    """position-based ragdoll: 20 particles, rigid bone/cluster distance constraints, joint limits as min/max distance ranges
    (interior-angle limits from apot_body_v1 joint_limits), capsule colliders with the measured radii, segment masses lumped
    on segment end particles"""
    def __init__(s, pose="lsit"):
        v = lambda k, e: np.array(SEGJ[k]["capsule"][e], float)
        P = dict(pel_a=v("pelvis", "a"), pel_b=(v("pelvis", "b") + v("torso", "a"))/2, neck=v("torso", "b"), head_a=v("head", "a"), head_b=v("head", "b"),
                 head_c=np.array(SEGJ["head"]["sphere"]["c"], float))
        for d in "LR":
            P["sh"+d] = v(f"upper_arm.{d}", "a"); P["el"+d] = v(f"upper_arm.{d}", "b"); P["wr"+d] = v(f"forearm.{d}", "b"); P["tip"+d] = v(f"hand.{d}", "b")
            P["hip"+d] = v(f"thigh.{d}", "a"); P["kn"+d] = v(f"thigh.{d}", "b"); P["an"+d] = v(f"shin.{d}", "b"); P["toe"+d] = v(f"foot.{d}", "b")
        s.names = list(P); I = {n: i for i, n in enumerate(s.names)}; s.I = I; Xr = np.array([P[n] for n in s.names]); n_ = len(Xr)
        caps = [("pel_a", "pel_b", "pelvis"), ("pel_b", "neck", "torso"), ("head_c", "head_c", "head")]
        for d in "LR":
            caps += [(f"sh{d}", f"el{d}", f"upper_arm.{d}"), (f"el{d}", f"wr{d}", f"forearm.{d}"), (f"wr{d}", f"tip{d}", f"hand.{d}"),
                     (f"hip{d}", f"kn{d}", f"thigh.{d}"), (f"kn{d}", f"an{d}", f"shin.{d}"), (f"an{d}", f"toe{d}", f"foot.{d}")]
        s.caps = caps; s.ca = np.array([I[a] for a, b, _ in caps]); s.cb = np.array([I[b] for a, b, _ in caps])
        s.cr = np.array([SEGJ[g]["sphere"]["r"] if g == "head" else SEGJ[g]["capsule"]["r"] for _, _, g in caps])
        m = np.zeros(n_)
        for a, b, g in caps:
            M = SEGJ[g]["mass_kg"]
            if g == "head": m[I["head_c"]] += 0.6*M; m[I["head_a"]] += 0.2*M; m[I["head_b"]] += 0.2*M
            else: m[I[a]] += M/2; m[I[b]] += M/2
        s.m = m; s.M = m.sum()
        C = []
        def rigid(group):
            for i in range(len(group)):
                for j in range(i + 1, len(group)): C.append((I[group[i]], I[group[j]], None, None))
        for a, b, g in caps:
            if a != b: C.append((I[a], I[b], None, None))
        rigid(["pel_a", "pel_b", "hipL", "hipR"]); rigid(["pel_b", "neck", "shL", "shR"]); rigid(["neck", "head_a", "head_b", "head_c"])
        lim = []   # (ref, joint, child, amin, amax)
        lim += [("pel_a", "pel_b", "neck", 135, 180), ("pel_b", "neck", "head_b", 140, 180)]
        for d, o in (("L", "R"), ("R", "L")):
            lim += [(f"sh{d}", f"el{d}", f"wr{d}", 35, 180), (f"el{d}", f"wr{d}", f"tip{d}", 120, 180), (f"hip{d}", f"sh{d}", f"el{d}", 10, 180),
                    (f"sh{o}", f"sh{d}", f"el{d}", 30, 180), (f"sh{d}", f"hip{d}", f"kn{d}", 60, 180), (f"hip{o}", f"hip{d}", f"kn{d}", 70, 135),
                    (f"hip{d}", f"kn{d}", f"an{d}", 30, 180)]
            u_ = Xr[I[f"kn{d}"]] - Xr[I[f"an{d}"]]; w_ = Xr[I[f"toe{d}"]] - Xr[I[f"an{d}"]]
            a0 = math.degrees(math.acos(np.dot(u_, w_)/np.linalg.norm(u_)/np.linalg.norm(w_))); lim.append((f"kn{d}", f"an{d}", f"toe{d}", a0 - 30, a0 + 40))
        for ref, j, ch, a0_, a1_ in lim:
            lo_, hi_ = ang_rng(Xr, I[ref], I[j], I[ch], a0_, a1_); C.append((I[ref], I[ch], lo_, hi_))
        for d, o in (("L", "R"), ("R", "L")):     # spine twist / lateral bend limit (~+-12 %)
            d0 = np.linalg.norm(Xr[I["hip"+d]] - Xr[I["sh"+o]]); C.append((I["hip"+d], I["sh"+o], 0.88*d0, 1.12*d0))
            d0 = np.linalg.norm(Xr[I["hip"+d]] - Xr[I["sh"+d]]); C.append((I["hip"+d], I["sh"+d], 0.85*d0, 1.08*d0))
        X = Xr.copy()
        if pose == "lsit":   # toddler L-sit: legs straight out in front (hip flexed 90 deg about the hip joint), arms by the sides
            for d in "LR":
                h = X[I["hip"+d]].copy(); R = np.array(Matrix.Rotation(math.radians(-90), 3, "X"))
                for nm in ("kn", "an", "toe"): X[I[nm+d]] = h + R @ (X[I[nm+d]] - h)
        ci, cj = np.array([c[0] for c in C]), np.array([c[1] for c in C]); dX = np.linalg.norm(X[cj] - X[ci], axis=1)
        s.lo = np.array([dX[k] if c[2] is None else min(c[2], dX[k]) for k, c in enumerate(C)]); s.hi = np.array([dX[k] if c[3] is None else max(c[3], dX[k]) for k, c in enumerate(C)])
        s.ci, s.cj = ci, cj; s.cnt = np.bincount(ci, minlength=n_) + np.bincount(cj, minlength=n_); s.X0 = X; s.n = n_; s.lims = lim
    def project(s, x, it=10, om=1.4):
        wi, wj = 1/s.m[s.ci], 1/s.m[s.cj]
        for _ in range(it):
            d = x[s.cj] - x[s.ci]; L = np.linalg.norm(d, axis=1) + 1e-12; tg = np.clip(L, s.lo, s.hi); k = ((L - tg)/L/(wi + wj))[:, None]*d
            acc = np.zeros_like(x)
            for a in range(3): acc[:, a] += np.bincount(s.ci, wi*k[:, a], s.n) - np.bincount(s.cj, wj*k[:, a], s.n)
            x += om*acc/np.maximum(s.cnt, 1)[:, None]
        return x
    def com(s, x): return (s.m[:, None]*x).sum(0)/s.M
# ---------- rigid / quasi-rigid sofa environment (sofa-local SDFs) ----------
def sd_box(p, lo, hi):
    c = (np.array(lo) + hi)/2; h = (np.array(hi) - lo)/2; q = np.abs(p - c) - h
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)
def sd_cyl_y(p, xc, zc, r, y0, y1):
    d = np.hypot(p[:, 0] - xc, p[:, 2] - zc) - r; e = np.abs(p[:, 1] - (y0 + y1)/2) - (y1 - y0)/2
    return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0))
BCC = np.array(G.get("back_cushion_centre", [0.0, 0.745, DECK + 0.15 + 0.235])); BCH = np.array(G.get("back_cushion_half", [XI, 0.095, 0.22]))
RB = np.array(Matrix.Rotation(math.radians(G.get("back_cushion_tilt_deg", 13.0)), 3, "X"))
BY0, BTOP = G.get("back_frame_y0", 0.74), G.get("back_frame_top", 0.80); SY0, SY1 = G.get("seat_y0", 0.025), G.get("seat_y1", 0.725)
ABT = G.get("arm_block_top", ZR); SEAT_TH = G["seat_cushion_dims"][2] if len(G["seat_cushion_dims"]) > 2 else 0.15
BACK_FRONT_Y = float(BCC[1] - BCH[1])
def sd_backcush(p):   # the 3 back cushions as one tilted compliant box
    q = (p - BCC) @ RB.T; return sd_box(q, -BCH, BCH)
def env_list(seat_top, soft_middle):
    E = [("floor", lambda p: p[:, 2], 3e5, 0.5), ("deck", lambda p: sd_box(p, [-XI, 0.0, G["legs_h"]], [XI, BY0 + 0.02, DECK]), 1.5e5, 0.5),
         ("back_frame", lambda p: sd_box(p, [-WA, BY0, G["legs_h"]], [WA, G["depth"], BTOP]), 1.5e5, 0.5), ("back_cushions", sd_backcush, 1.2e4, 0.7)]
    for sg in (1, -1):
        x0, x1 = sorted((sg*XI, sg*WA))
        E += [(f"arm_block{sg:+d}", lambda p, x0=x0, x1=x1: sd_box(p, [x0, 0.0, G["legs_h"]], [x1, G["depth"], ABT]), 1.5e5, 0.6),
              (f"arm_roll{sg:+d}", lambda p, sg=sg: sd_cyl_y(p, sg*XR, ZR, RR, 0.0, G["depth"]), 1.5e5, 0.6)]
    for i, cx in enumerate((-SW, 0.0, SW)):
        if soft_middle and i == 1: continue
        E.append((f"seat_cushion{i}", lambda p, cx=cx: sd_box(p, [cx - SW/2, SY0, DECK], [cx + SW/2, SY1, seat_top]), 1.5e4, 0.7))
    return E
def env_forces(rd, x, xp, dt, E):
    """penalty contact of capsule samples vs SDF environment (Kelvin-Voigt normal + regularised Coulomb friction)"""
    ts = np.array([0.0, 0.5, 1.0]); A, B = x[rd.ca], x[rd.cb]; Av, Bv = (x[rd.ca] - xp[rd.ca])/dt, (x[rd.cb] - xp[rd.cb])/dt
    Pt = (A[:, None, :]*(1 - ts)[None, :, None] + B[:, None, :]*ts[None, :, None]).reshape(-1, 3)
    Vt = (Av[:, None, :]*(1 - ts)[None, :, None] + Bv[:, None, :]*ts[None, :, None]).reshape(-1, 3)
    R_ = np.repeat(rd.cr, 3); T_ = np.tile(ts, len(rd.ca)); ia = np.repeat(rd.ca, 3); ib = np.repeat(rd.cb, 3)
    F = np.zeros_like(x); pen_max = {}; e = 1e-4
    for name, f, k, mu in E:
        d = f(Pt); pen = R_ - d; on = pen > 0
        if not on.any(): continue
        p = Pt[on]; g = np.stack([(f(p + np.eye(3)[a]*e) - f(p - np.eye(3)[a]*e))/(2*e) for a in range(3)], 1); n = g/(np.linalg.norm(g, axis=1)[:, None] + 1e-12)
        v = Vt[on]; vn = (v*n).sum(1); mm = 0.5*(rd.m[ia[on]] + rd.m[ib[on]]); c = 2*0.6*np.sqrt(k*mm)
        fn = np.maximum(k*pen[on] - c*vn, 0); vt = v - vn[:, None]*n; vtn = np.linalg.norm(vt, axis=1) + 1e-9
        ft = -np.minimum(mu*fn, c*vtn)[:, None]*vt/vtn[:, None]; Fc = fn[:, None]*n + ft
        t = T_[on][:, None]
        for a in range(3):
            F[:, a] += np.bincount(ia[on], (1 - t[:, 0])*Fc[:, a], rd.n) + np.bincount(ib[on], t[:, 0]*Fc[:, a], rd.n)
        pen_max[name] = float(pen[on].max())
    return F, pen_max
def lattice_contact(rd, x, xp, dt, X, V, kc, cc):
    """two-way capsule <-> foam-node penalty contact"""
    A, B = x[rd.ca], x[rd.cb]; Av, Bv = (x[rd.ca] - xp[rd.ca])/dt, (x[rd.cb] - xp[rd.cb])/dt
    AB = B - A; L2 = np.maximum((AB**2).sum(1), 1e-12)
    t = np.clip(np.einsum("knd,kd->kn", X[None] - A[:, None], AB)/L2[:, None], 0, 1)
    Q = A[:, None] + t[..., None]*AB[:, None]; dv = X[None] - Q; dist = np.linalg.norm(dv, axis=2); pen = rd.cr[:, None] - dist
    k_, n_ = np.nonzero(pen > 0); Fn = np.zeros_like(X); Fr = np.zeros_like(x)
    if len(k_):
        nrm = dv[k_, n_]/(dist[k_, n_][:, None] + 1e-12); tt = t[k_, n_][:, None]
        vc = Av[k_]*(1 - tt) + Bv[k_]*tt; vr = V[n_] - vc; vn = (vr*nrm).sum(1)
        f = (kc*pen[k_, n_] - cc*np.minimum(vn, 0)*1.0)[:, None]*nrm - 0.8*cc*(vr - vn[:, None]*nrm)
        for a in range(3):
            Fn[:, a] += np.bincount(n_, f[:, a], len(X))
            Fr[:, a] -= np.bincount(rd.ca[k_], (1 - tt[:, 0])*f[:, a], rd.n) + np.bincount(rd.cb[k_], tt[:, 0]*f[:, a], rd.n)
    return Fn, Fr
def place(rd, origin_xy, lowest_z):
    x = rd.X0.copy(); x[:, 0] += origin_xy[0]; x[:, 1] += origin_xy[1]
    zlow = (x[rd.ca, 2] - rd.cr).min(); x[:, 2] += lowest_z - zlow; return x
def peak_g(tt, com_v):
    a = np.diff(com_v[:, 2])/np.diff(tt); return float(a.max()/G_)
def run_seat(drop=0.30, t_lift=1.8, T=2.8):
    seat = O["SM_Sofa_SeatCushion_2"]; vs = np.array([list(seat.matrix_world @ v.co) for v in seat.data.vertices]) - np.array(SO)
    lo, hi = vs.min(0), vs.max(0); dims = hi - lo; ctr = (lo + hi)/2
    p = SOFT["seat_cushion"]; mass_c = S["parts"]["SM_Sofa_SeatCushion_2"]["mass_kg"]
    # cells kept near-cubic (z spacing <= 1.3x xy): at aspect >~1.6 this lattice shows a soft near-mechanism (found on the 0.31 m v2 cushion)
    lat = Lattice(dims, tuple(int(max(4, round(d_/q_) + 1)) for d_, q_ in zip(dims, (0.0388, 0.0383, 0.050))), mass_c, p["young_kPa"]*1000, 0.6, True); cal = calibrate_indent(lat, p["young_kPa"]*1000, 0.16)
    X = lat.X0.copy() + ctr; V = np.zeros_like(X); ztop0 = X[lat.top, 2].max()
    rd = Ragdoll("lsit"); E = env_list(ztop0, True)
    xr = place(rd, (0.0, BACK_FRONT_Y - 0.18), ztop0 + drop); xp = xr.copy()
    kc = 1.5e4; cc = 2*0.5*math.sqrt(kc*lat.m)
    dt = min(0.3*math.sqrt(lat.m/(lat.k*14)), 1e-4); steps = int(T/dt); every = max(1, int(round(1/(FPS*dt)))); acc_every = int(round(0.01/dt))
    rec = []; tv = []; cv = []; pen_env = {}; lifted = False; cprev = rd.com(xr)
    for st in range(steps):
        t = st*dt
        F = lat.forces(X, V); F[:, 2] -= lat.m*G_
        if not lifted:
            Fn, Fr = lattice_contact(rd, xr, xp, dt, X, V, kc, cc); F += Fn
            Fe, pm = env_forces(rd, xr, xp, dt, E)
            for k_, v_ in pm.items(): pen_env[k_] = max(pen_env.get(k_, 0), v_)
            Fr_tot = Fr + Fe; Fr_tot[:, 2] -= rd.m*G_
            xn = xr + (xr - xp)*0.9995 + Fr_tot/rd.m[:, None]*dt*dt; xp = xr; xr = rd.project(xn)
            if st % acc_every == 0:
                c_ = rd.com(xr); tv.append(t); cv.append((c_ - cprev)/(acc_every*dt) if st else np.zeros(3)); cprev = c_
        V += dt*F/lat.m; V[lat.fixed] = 0; X += dt*V
        if t >= t_lift and not lifted: lifted = True
        if st % every == 0:
            rec.append(dict(t=round(t, 4), x=X.copy(), rag=None if lifted else xr.copy(), comp=float(ztop0 - X[lat.top, 2].min()),
                            com_z=None if lifted else float(rd.com(xr)[2])))
    comp = np.array([r["comp"] for r in rec]); tt = np.array([r["t"] for r in rec]); cz = np.array([np.nan if r["com_z"] is None else r["com_z"] for r in rec])
    post = comp[tt > t_lift]; rec_t = next((tt[tt > t_lift][i] - t_lift for i in range(len(post)) if post[i] < 0.1*comp.max()), None)
    i_min = int(np.nanargmin(cz)); tv = np.array(tv); cv = np.array(cv)
    res = dict(drop_m=drop, body="Apot ragdoll (apot_body_v1.json), L-sit, %.2f kg" % rd.M, cushion_dims_m=[round(float(q), 3) for q in dims], cushion_mass_kg=mass_c,
               E_kPa=p["young_kPa"], damping_ratio=0.6, calibration=cal, nodes=lat.N, springs=len(lat.sp), dt_s=dt, contact_k_node=kc,
               max_compression_cm=round(comp.max()*100, 2), t_max_compression_s=float(tt[int(comp.argmax())]),
               settled_compression_cm=round(float(comp[tt <= t_lift][-1])*100, 2),
               com_drop_below_free_contact_cm=None, rebound_com_cm=round(float((np.nanmax(cz[i_min:]) - cz[i_min])*100), 2),
               peak_net_decel_g=round(peak_g(tv, cv), 2), peak_contact_force_bodyweights=round(peak_g(tv, cv) + 1, 2),
               recovery_s_to_10pct_after_lift=None if rec_t is None else round(float(rec_t), 3), residual_after_lift_cm=round(float(comp[-1])*100, 3),
               env_max_penetration_cm={k_: round(v_*100, 2) for k_, v_ in pen_env.items()},
               series=dict(t=tt.tolist(), compression_cm=(comp*100).round(2).tolist(), com_z=[None if np.isnan(q) else round(float(q), 4) for q in cz]))
    return lat, ctr, rec, res, rd
def run_arm(drop=0.30, T=2.2):
    rd = Ragdoll("lsit"); seat_top = DECK + SEAT_TH + 0.002; E = env_list(seat_top, False)
    xr = place(rd, (XR - 0.025, BACK_FRONT_Y - 0.15), ZR + RR + drop); xp = xr.copy(); dt = 2e-4; steps = int(T/dt); every = max(1, int(round(1/(FPS*dt)))); acc_every = int(round(0.01/dt))
    rec = []; tv = []; cv = []; pen_env = {}; cprev = rd.com(xr); first_hit = None
    for st in range(steps):
        t = st*dt; Fe, pm = env_forces(rd, xr, xp, dt, E)
        for k_, v_ in pm.items():
            pen_env[k_] = max(pen_env.get(k_, 0), v_)
            if first_hit is None: first_hit = (k_, t)
        Fe[:, 2] -= rd.m*G_; xn = xr + (xr - xp)*0.9995 + Fe/rd.m[:, None]*dt*dt; xp = xr; xr = rd.project(xn)
        if st % acc_every == 0:
            c_ = rd.com(xr); tv.append(t); cv.append((c_ - cprev)/(acc_every*dt) if st else np.zeros(3)); cprev = c_
        if st % every == 0: rec.append(dict(t=round(t, 4), rag=xr.copy(), com=rd.com(xr).tolist()))
    tv = np.array(tv); cv = np.array(cv); c_end = np.array(rec[-1]["com"])
    where = "on the seat cushions" if abs(c_end[0]) < XI and c_end[2] > DECK else "on the floor" if c_end[2] < 0.35 else "still on the arm"
    res = dict(drop_m=drop, body="Apot ragdoll (apot_body_v1.json), L-sit, %.2f kg, pelvis 2.5 cm inboard of the arm-roll crest" % rd.M,
               contact=dict(k_N_per_m=1.5e5, damping_ratio=0.6, mu=0.6, note="hard upholstered arm: beech frame + ~15 mm wadding (penalty per capsule sample)"),
               first_contact=first_hit, max_penetration_cm={k_: round(v_*100, 2) for k_, v_ in pen_env.items()},
               peak_net_decel_g=round(peak_g(tv, cv), 1), peak_contact_force_bodyweights=round(peak_g(tv, cv) + 1, 1),
               final_com_local=[round(q, 3) for q in c_end.tolist()], outcome=f"lands seated on the arm roll (hard stop), then tips over; ends {where}" if where != "still on the arm" else "lands seated on the arm roll (hard stop), tips back into the arm/back-frame corner and stays there, legs along the roll",
               series=dict(t=[r["t"] for r in rec], com_z=[round(r["com"][2], 4) for r in rec]))
    return rec, res, rd
def run_throw(drop=1.0, T=2.2):
    tc = O["SM_Sofa_ThrowCushion_Rust"]; p = SOFT["throw_cushion"]; mass_c = S["parts"]["SM_Sofa_ThrowCushion_Rust"]["mass_kg"]
    dims = G["throw_cushion_dims"]
    lat = Lattice(dims, (12, 12, 4), mass_c, p["young_kPa"]*1000, 0.7, False); cal = calibrate_free(lat, p["young_kPa"]*1000)
    Rm = (Matrix.Rotation(math.radians(28), 3, "X") @ Matrix.Rotation(math.radians(-18), 3, "Y"))
    Rn = np.array(Rm); x = lat.X0 @ Rn.T; x[:, 2] += drop - x[:, 2].min(); x[:, 0] += 0; v = np.zeros_like(x)
    kf = 3.0e3; cf = 2*0.6*math.sqrt(kf*lat.m); dt = min(2e-4, 0.3*math.sqrt(lat.m/(lat.k*14))); rec = []
    every = max(1, int(round(1/(FPS*dt))))
    for st in range(int(T/dt)):
        F = lat.forces(x, v); F[:, 2] -= lat.m*G_
        pen = np.clip(-x[:, 2], 0, None); on = pen > 0
        F[:, 2] += kf*pen + cf*np.clip(-v[:, 2], 0, None)*on; F[on, 0] -= 0.8*cf*v[on, 0]*3; F[on, 1] -= 0.8*cf*v[on, 1]*3
        v += dt*F/lat.m; x += dt*v
        if st % every == 0: rec.append(dict(t=round(st*dt, 4), x=x.copy()))
    # thickness along the cushion's own normal axis
    def thick(xx):
        n_ = (xx[lat.top].mean(0) - xx[~lat.top & (lat.uvw[:, 2] < 1e-9)].mean(0)); return float(np.linalg.norm(n_))
    th = np.array([thick(r["x"]) for r in rec]); tt = np.array([r["t"] for r in rec]); zmin = np.array([r["x"][:, 2].min() for r in rec])
    i_land = int(np.argmax(zmin < 0.002))
    res = dict(drop_m=drop, cushion_dims_m=dims, cushion_mass_kg=mass_c, E_kPa=p["young_kPa"], damping_ratio=0.7, calibration=cal,
               landing_t_s=float(tt[i_land]), min_thickness_cm=round(th[i_land:].min()*100, 2), final_thickness_cm=round(th[-1]*100, 2),
               rest_thickness_cm=round(th[0]*100, 2), series=dict(t=tt.tolist(), thickness_cm=(th*100).round(2).tolist()))
    return lat, Rn, rec, res
def calibrate_free(lat, E):
    lat.fixed = lat.uvw[:, 2] < 1e-9; c = calibrate(lat, E); lat.fixed = np.zeros(lat.N, bool); return c

import pickle
CACHE = ROOT + f"/work/physics/bench_cache_{SV}.pkl"; T0 = time.time()
if os.environ.get("RENDER_ONLY"):
    latS, ctrS, recS, resS, rdS, recA, resA, rdA, latT, RnT, recT, resT = pickle.load(open(CACHE, "rb"))
else:
    T0 = time.time()
    latS, ctrS, recS, resS, rdS = run_seat(); print("SEAT", {k: v for k, v in resS.items() if k != "series"}, round(time.time() - T0, 1))
    recA, resA, rdA = run_arm(); print("ARM", {k: v for k, v in resA.items() if k != "series"}, round(time.time() - T0, 1))
    if SKIP_THROW: latT = RnT = recT = None; resT = dict(note="throw cushion unchanged (same 0.44 m cushion): see docs/physics/sofa_bench_v1.json")
    else: latT, RnT, recT, resT = run_throw(); print("THROW", {k: v for k, v in resT.items() if k != "series"}, round(time.time() - T0, 1))
    BENCH = dict(solver="Kelvin-Voigt volumetric mass-spring lattice (13 springs/node incl. shear+diagonals, foam densification), symplectic Euler, "
                 "k calibrated to E by virtual compression; two-way penalty contact; run inside Blender 5.3 (numpy), CPU",
                 why_not_blender_softbody="Blender soft body / cloth only collide one-way with rigid bodies (they can't push the dropped body back), "
                 "pybullet FEM gained energy (pad rebounded above its drop height) and MuJoCo flex was too slow at a usable contact resolution here",
                 body=dict(source="docs/physics/apot_body_v1.json", mass_kg=round(rdS.M, 3), particles=rdS.n, constraints=len(rdS.lo), colliders=len(rdS.caps),
                           model="position-based ragdoll (Verlet + 10 Jacobi iterations/step): rigid bone and cluster (pelvis, thorax, head) distance constraints, "
                                 "joint limits as interior-angle min/max distance ranges (elbow 35-180, knee 30-180, hip flex to 60, neck/spine 140/135-180, wrist 120-180, ankle rest -30/+40, shoulder/hip abduction cones), "
                                 "capsule colliders with measured radii; masses lumped at segment ends", pose="toddler L-sit (hips flexed 90 deg, legs straight out)",
                           limits_note="distance-range limits cannot tell flexion from hyperextension (symmetric cones); twist is limited only through the cross-body ranges"),
                 env=dict(note="sofa frame/arms/deck as SDF boxes+cylinders with stiff penalty (1.5e5 N/m), back cushions and the two neighbour seat cushions as compliant boxes (1.2-1.5e4 N/m); only the impacted seat cushion is a full soft lattice"),
                 seat_drop=resS, arm_drop=resA, throw_drop=resT, sim_wall_s=round(time.time() - T0, 1))
    json.dump(BENCH, open(ROOT + f"/docs/physics/sofa_bench_{SV}.json", "w"), indent=1)
    pickle.dump((latS, ctrS, recS, resS, rdS, recA, resA, rdA, latT, RnT, recT, resT), open(CACHE, "wb"))

# ============================ render frames of the real meshes ============================
def tri_interp(lat, uvw, field):
    """trilinear interpolation of a per-node field at normalized coords uvw (M,3)"""
    nx, ny, nz = lat.n; f = field.reshape(nx, ny, nz, 3)
    g = uvw*(np.array(lat.n) - 1); i0 = np.clip(np.floor(g).astype(int), 0, np.array(lat.n) - 2); t = g - i0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (t[:, 0] if dx else 1 - t[:, 0])*(t[:, 1] if dy else 1 - t[:, 1])*(t[:, 2] if dz else 1 - t[:, 2])
                out = out + w[:, None]*f[i0[:, 0] + dx, i0[:, 1] + dy, i0[:, 2] + dz]
    return out
seat = O["SM_Sofa_SeatCushion_2"]; seat_rest = [seat.matrix_world @ v.co for v in seat.data.vertices]
sv = np.array([list(p_) for p_ in seat_rest]); lo, hi = sv.min(0), sv.max(0); uvwS = np.clip((sv - lo)/(hi - lo), 0, 1)
inv = np.array(seat.matrix_world.inverted())
def pose_seat(x):
    disp = tri_interp(latS, uvwS, x - (latS.X0 + ctrS)); P = sv + disp; P4 = np.c_[P, np.ones(len(P))] @ inv.T
    for v, q in zip(seat.data.vertices, P4): v.co = q[:3]
    seat.data.update()
def restore_seat():
    for v, q in zip(seat.data.vertices, seat_rest): v.co = seat.matrix_world.inverted() @ q
    seat.data.update()
# Apot collision ragdoll as render objects: one capsule mesh per collider, built along +Z (length = rest bone length)
def mkmat(name, col, rough):
    m = D.materials.new(name); m.use_nodes = True; b_ = m.node_tree.nodes["Principled BSDF"]
    b_.inputs["Base Color"].default_value = (*col, 1); b_.inputs["Roughness"].default_value = rough; return m
M_SKIN = mkmat("MAT_Bench_ApotSkin", (0.55, 0.40, 0.31), 0.5); M_SUIT = mkmat("MAT_Bench_ApotSuit", (0.07, 0.09, 0.15), 0.7)
RAG = []
for k, (na, nb, g) in enumerate(rdS.caps):
    r = float(rdS.cr[k]); L = float(np.linalg.norm(rdS.X0[rdS.cb[k]] - rdS.X0[rdS.ca[k]])); bm = bmesh.new()
    if L > 1e-4: bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=r, radius2=r, depth=L, matrix=Matrix.Translation((0, 0, L/2)))
    for zc in ((0.0, L) if L > 1e-4 else (0.0,)): bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r, matrix=Matrix.Translation((0, 0, zc)))
    me = D.meshes.new("BENCH_Apot_" + g); bm.to_mesh(me); bm.free(); ob = D.objects.new("BENCH_Apot_" + g, me); sc.collection.objects.link(ob)
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(M_SKIN if g.startswith(("head", "hand", "foot")) else M_SUIT); ob.hide_render = True; RAG.append(ob)
# face marker (eyes) on the head sphere so the orientation reads: 2 dark discs placed from the head cluster frame
def pose_rag(xl, show=True):
    for k, ob in enumerate(RAG):
        ob.hide_render = not show
        if not show: continue
        a = Vector(xl[rdS.ca[k]].tolist()) + SO; b_ = Vector(xl[rdS.cb[k]].tolist()) + SO; d = b_ - a
        R = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() if d.length > 1e-5 else Matrix.Identity(4)
        ob.matrix_world = Matrix.Translation(a) @ R
BENCH_HIDE = ("SM_Sofa_ThrowCushion_Sage", "SM_Sofa_ThrowCushion_Rust", "SM_Sofa_Plaid")
for nm in BENCH_HIDE: O[nm].hide_render = True   # not part of the seat/arm benches (plaid would hide the cushion deformation)
def cam(name, loc, tgt, lens=32):
    cd = D.cameras.new(name); cd.lens = lens; cd.clip_start = 0.01; co = D.objects.new(name, cd); sc.collection.objects.link(co)
    co.location = loc; co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return co
seatC = Vector(ctrS.tolist()) + SO
camS = cam("CAM_Bench_Seat", seatC + Vector((1.15, -2.05, 0.62)), seatC + Vector((0.0, 0.05, 0.38)), 30)
armW = SO + Vector((XR, 0.40, ZR))
camA = cam("CAM_Bench_Arm", armW + Vector((1.35, -2.0, 0.42)), armW + Vector((-0.25, 0.05, 0.22)), 28)
throwW = Vector((5.55, 1.55, 0.0))
camT = cam("CAM_Bench_Throw", throwW + Vector((0.9, -1.25, 0.75)), throwW + Vector((0.0, 0.0, 0.28)), 30)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 400, 100
sc.cycles.samples = 16; sc.view_settings.exposure = 1.7; sc.view_settings.white_balance_temperature = 5000
FR = []
def shot(camo, tag, t):
    sc.camera = camo; fn = f"{OUT}/{tag}_t{t:.2f}.png"; sc.render.filepath = fn; bpy.ops.render.render(write_still=True); FR.append(dict(tag=tag, t=t, file=fn)); return fn
# seat frames: start, just before impact, max compression, settled, just after lift, end (recovered)
tt = np.array([r["t"] for r in recS]); ic = int(np.argmax([r["comp"] for r in recS]))
sel = sorted(set([0, max(0, ic - 4), ic, int(np.searchsorted(tt, 1.75)), int(np.searchsorted(tt, 1.86)), len(recS) - 1]))
for i in sel:
    r = recS[i]; pose_seat(r["x"]); pose_rag(r["rag"], r["rag"] is not None); shot(camS, "seat", r["t"])
restore_seat(); pose_rag(None, False)
# arm frames: start, first contact, +0.15 s, mid, end
ta = np.array([r["t"] for r in recA]); ih = int(np.searchsorted(ta, resA["first_contact"][1] + 0.02)) if resA["first_contact"] else 0
for i in sorted(set([0, ih, min(len(recA) - 1, ih + 5), min(len(recA) - 1, ih + 18), len(recA) - 1])):
    pose_rag(recA[i]["rag"]); shot(camA, "arm", recA[i]["t"])
pose_rag(None, False)
for nm in BENCH_HIDE: O[nm].hide_render = False
if not SKIP_THROW:
    # throw cushion frames: the real rust cushion mesh rebuilt from the lattice (trilinear map from its local bbox)
    tcush = O["SM_Sofa_ThrowCushion_Rust"]; dup = tcush.copy(); dup.data = tcush.data.copy(); dup.parent = None; sc.collection.objects.link(dup)
    tcush.hide_render = True
    lv = np.array([list(v.co) for v in tcush.data.vertices]); llo, lhi = lv.min(0), lv.max(0)
    # local axes of the cushion mesh: thin axis = smallest extent -> lattice z
    ext = lhi - llo; order = np.argsort(-ext); ax = [int(order[0]), int(order[1]), int(order[2])]
    uvwT = np.clip(((lv - llo)/(lhi - llo))[:, ax], 0, 1)
    dup.matrix_world = Matrix.Identity(4)
    def pose_throw(x):
        P = tri_interp(latT, uvwT, x) + np.array(list(throwW))
        for v, q in zip(dup.data.vertices, P): v.co = q
        dup.data.update()
    tt3 = np.array([r["t"] for r in recT]); th = np.array(resT["series"]["thickness_cm"]); il = int(np.searchsorted(tt3, resT["landing_t_s"]))
    imn = il + int(np.argmin(th[il:]))
    for i in sorted(set([int(np.searchsorted(tt3, 0.25)), max(0, il - 1), imn, min(len(recT) - 1, imn + 6), len(recT) - 1])):
        pose_throw(recT[i]["x"]); shot(camT, "throw", recT[i]["t"])
    D.objects.remove(dup, do_unlink=True); tcush.hide_render = False
json.dump(FR, open(OUT + "/frames.json", "w"), indent=1)
print("BENCH DONE", round(time.time() - T0, 1), "s")
