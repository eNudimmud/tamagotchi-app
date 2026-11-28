# Apot / grenier — physics spec v1

Statut au 23 nov. 2026 (Europe/Zurich) : spécification toujours en vigueur, partiellement appliquée (fiche d'Apot, canapé v3, banc d'essai). Ce n'est plus un simple plan. Les masses d'Apot restent **PROVISOIRES — JD doit choisir**.

Scope: every asset of the attic (shell, openings, furniture/props) and Apot himself.
Units: SI (m, kg, s). Blender 1 unit = 1 m, scale applied on every asset before any physics data is written.

## 1. Per-asset physics block (stored as custom properties on the asset root + a sidecar JSON)

```json
"physics": {
  "class": "rigid | soft | cloth | static",
  "material": "spruce",                 // key into the density table (§3)
  "mass_kg": 3.4,                       // computed: volume x density, override allowed with "mass_override"
  "com_local": [0.0, 0.0, 0.41],        // centre of mass in the asset's local frame (computed, see §4)
  "inertia_diag": [..],                 // optional, computed from the proxies
  "friction": 0.45, "restitution": 0.15, "rolling_friction": 0.002,
  "lin_damping": 0.04, "ang_damping": 0.10,
  "colliders": ["UCX_SM_Chair_01", "UCX_SM_Chair_02"],
  "soft": null, "cloth": null,           // filled for class soft / cloth (§5)
  "breakable": null,                     // filled if the asset can break (§6)
  "joints": []                           // hinges / sliders (doors, windows, drawers) (§7)
}
```

Naming: collision proxies `UCX_<render mesh name>_NN` in collection `COL_Collision_<Asset>`; joints `RBCON_<Object>_<Type>`.

## 2. Collision proxies

* **Convex decomposition**, never the render mesh as an active collider.
  * Box-like parts (boards, legs, seat, table top, ledges): one oriented box each — exact, keeps sharp corners.
  * Everything else: V-HACD / CoACD style decomposition (open-source, offline), target 4–16 hulls per prop,
    max 64 verts per hull, concavity tolerance 2 mm for hero props, 10 mm for background.
* **Sharp corners kept**: no rounding/shrink on corners that matter for contacts (table corner, chair seat edge,
  door edge, step nosing). Collision margin 1 mm (Bullet default 4 cm is far too large at this scale) and the hull is
  *not* shrunk by the margin on these props; shrink by ≤ 2 mm allowed only for small clutter to avoid snagging.
* Thin parts (< 15 mm: hinges, levers, nails, cloth hems) get no collider unless they are interaction targets
  (door lever = small box proxy, so Apot can grab/hang on it).
* Static shell (floor, walls, sloped ceiling, beams, stairs): passive box/convex proxies per element, plus one
  triangle-mesh collider for the floor only if needed for exact contact. Door/window openings are left open.
* Validation per asset: proxy volume / render volume within ±5 %; no proxy pokes > 3 mm outside the render mesh;
  drop test (§8) without jitter after 2 s.

## 3. Mass = volume × density

Volume computed from the closed (manifold) render mesh per material slot (bmesh `calc_volume`, signed);
hollow parts (cushions, mattress) use the filling's density on the stuffed volume.

| Material key | Density kg/m³ | Friction (vs wood) | Restitution | Notes |
|---|---|---|---|---|
| spruce / fir (chalet boards, doors) | 450 | 0.45 | 0.15 | dry, 12 % moisture |
| larch | 590 | 0.45 | 0.15 | floors, beams |
| oak | 700 | 0.50 | 0.12 | hard furniture |
| pine (furniture) | 520 | 0.45 | 0.15 | |
| plywood / MDF | 600 / 750 | 0.40 | 0.10 | |
| steel / forged iron | 7850 | 0.40 | 0.20 | hinges, nails, stove |
| brass | 8500 | 0.35 | 0.25 | levers, crémones |
| glass (soda-lime) | 2500 | 0.30 | 0.30 | panes, bottles |
| ceramic / stoneware | 2300 | 0.35 | 0.25 | tiles, mugs, plates |
| stone (slate, granite) | 2700 | 0.55 | 0.10 | |
| wool felt / plaid (folded) | 150 (bulk) | 0.70 | 0.02 | cloth sim, see §5 |
| foam cushion (PU 30 kg/m³ + cover) | 40 | 0.75 | 0.05 | soft body |
| feather pillow | 25 | 0.80 | 0.02 | soft body |
| leather | 860 | 0.60 | 0.10 | |
| plastic (ABS) | 1050 | 0.35 | 0.35 | |
| water (in containers) | 1000 | — | — | fixed mass, no fluid sim |
| **Apot body (soft tissue average)** | **1010** | 0.80 | 0.05 | see §8, target total ≈ 9–11 kg for 1 m |

Friction per pair = sqrt(f1·f2) (Bullet's default combine), overridable per pair in a small table
(e.g. Apot skin vs varnished wood 0.6, vs wool 0.9, vs glass 0.35).

## 4. Centre of mass

* Computed per asset as the volume-weighted centroid of all parts (each part: volume × density × centroid),
  written to `com_local`; the rigid body origin is moved there (render pivot kept on a parent empty so
  placement/hinge pivots do not change).
* Checks: chair COM above the seat ~0.25–0.35 m; full bottle COM low; door leaf COM mid-width (joint handles it).

## 5. Hardness classes

| Class | Solver | Used for | Key parameters |
|---|---|---|---|
| **rigid** | Bullet rigid body (active) | chairs, tables, stools, crockery, books, logs | mass, friction, restitution, damping (§1) |
| **static** | passive rigid body | shell, beams, stairs, built-in kitchen, bath | friction, restitution only |
| **soft deformable** | Blender soft body (or XPBD in the game engine) | cushions, mattress, pouf, stuffed toy, Apot's belly/cheeks secondary | stiffness (goal spring 0.3–0.9), goal damping 0.1–0.5, edge pull/push 0.5–0.9, bending 0.1–1.0, pressure (inflated) for cushions, self-collision on |
| **cloth** | Blender cloth (or engine cloth) | plaid, curtains, towels, tablecloth, rug | mass g/m² (plaid 350, towel 450, curtain linen 200, rug 1500), tension/compression stiffness 5–40, shear 5–15, bending 0.5–20, damping 5, self-collision on, collision distance 2 mm, pin groups (curtain rings, towel rail) |

Soft presets (first guess, to tune in the test bench):

| Asset | Stiffness (goal) | Damping | Pressure | Feel |
|---|---|---|---|---|
| Sofa cushion (foam) | 0.75 | 0.35 | 0.6 | firm, slow return |
| Feather pillow | 0.35 | 0.50 | 0.3 | soft, stays dented a bit |
| Pouf / bean bag | 0.25 | 0.60 | — (granular look via plasticity) | sinks |

## 6. Breakables

| Asset type | Rule | Method |
|---|---|---|
| Glass (panes, bottles, glasses) | breaks if impulse > ~3 N·s or drop > 0.8 m onto stone/tile | pre-fractured shards (Cell Fracture, 12–30 pieces, offline), swap at impact |
| Ceramic (mugs, plates) | impulse > ~2 N·s | pre-fractured, 6–15 pieces |
| Thin wood (crate slats, chair spindles) | constraint break threshold | fixed constraints between pre-cut parts, `breaking_threshold` tuned |
| Everything else | unbreakable | — |

Rules: shard count bounded per asset; shards inherit material and get convex hulls; destruction is triggered
by an impact event, never by default at frame 1; shards sleep after 2 s.

## 7. Joints already prepared on the openings (rig v5)

* Doors: hinge joint on `EMPTY_Door_*_Hinge`, world Z axis, limits [0°, rest_open_deg] (`open_sign` in
  rig_openings_v5.json), friction torque small, soft stop at the casing. Levers: hinge on local Y, spring return,
  0–40°.
* Windows: sash hinges on `EMPTY_Win_*_Hinge*`, 0–110°; crémone lever 0–90° (locks the sash when 0).
* Door leaf proxy: 1 box for the board panel + boxes for ledges/braces (mass ≈ leaf volume × 450 ≈ 15–17 kg).

## 8. Apot ragdoll test bench (planned, separate file `work/physics_bench_v1.blend`)

Apot ragdoll: ~15 capsules/boxes on her rig bones (head sphere, torso 2 capsules, arms 2+2, legs 2+2, ears/antennae
if any as small capsules), cone-twist joints with human-baby-like limits, total mass ≈ 10 kg, head ≈ 25 % (big head),
soft-body layer on belly/cheeks for jiggle (optional, second pass).

Drops (each from 0.5 m and 1.0 m, 3 orientations: feet first, back first, head first), 250 frames @ 50 fps,
substeps 10, solver iterations 20:

| # | Target | Target class | What we check |
|---|---|---|---|
| 1 | Wooden chair (seat + backrest) | rigid, active (can tip) | chair tips only if hit high; no interpenetration with seat edge; settles < 2 s |
| 2 | Table corner (sharp 90° oak corner) | rigid, heavy | corner contact stays sharp (no rounding from margins), body slides off realistically, no tunnelling |
| 3 | Cushion on the floor | soft deformable | visible indentation 3–6 cm, slow recovery, Apot doesn't bounce > 5 cm |
| 4 | Plaid (folded on the floor, then draped over a chair) | cloth | cloth wraps limbs, no cloth-through-body, friction holds Apot from sliding |

Pass criteria: no explosion/jitter, energy decays monotonically after impact, contacts within 2 mm, max
penetration < 5 mm, everything asleep < 3 s; outputs a short contact-sheet render + a JSON of peak impulses per
joint (useful later to drive pain/reaction animations in the tamagotchi).

## 9. Build order once JD validates

1. Density/friction table as a JSON library (`docs/physics_materials_v1.json`).
2. Proxy generator script (boxes from part bboxes + convex decomposition for the rest), per asset, with the checks of §2.
3. Mass/COM/inertia computation script.
4. Test bench file with Apot ragdoll + the 4 targets; bake, render the contact sheet.
5. Only then: furniture assets get their physics block when they are modelled.

All tools are free/open-source (Blender/Bullet, CoACD or V-HACD); no paid service.

---
## Implemented as of 2026-11-23 (sofa v3)

- **Apot body**: `physics/apot_body_v1.json` (script `apot_physics_profile.py`). Measured from `work/v10/apot_v4_anim.glb`, rest pose, not rescaled: 0.894 m skin / 0.915 m with hood. Volume by 1 cm voxelisation of the dressed envelope with 2 cm onesie ease removed. Densities: head 1060, torso 1000, pelvis 1030, limbs 1060 kg/m³. Total **47.7 kg (PROVISOIRE — JD doit choisir)**, COM at 0.456 m (0.51 H). 15 colliders: 14 capsules plus a head convex hull/sphere. Joint limits for the ragdoll are included. This mass is ~3.8× a human toddler of the same height; JD may still pick a lower density (~15–20 kg).
- **Sofa v3** (proportions validated by JD): `physics/sofa_v3.json`. Overall 2.50 × 1.15 m, seat 0.45 m, arms 0.78 m, back 1.05 m, total mass ≈ 91 kg. Seat foam E = 25 kPa (raised from 9 kPa after the 47.7 kg ragdoll bottomed out). v1/v2 JSONs stay in the working tree only, not in this repo.
- **Bench v3**: `physics/sofa_bench_v3.json` (solver in `step3b_sofa_physics.py`). Seat cushion = calibrated volumetric mass-spring lattice; Apot = position-based ragdoll; arm and frame = stiff SDF contacts. Drop from 0.30 m: seat max compression 17.7 cm, settled 10.2 cm, peak 2.1 bodyweights, almost no shape memory on lift (v4 must add a slight memory). Arm: hard stop, 1.8 cm penetration, peak 11 bodyweights, body tips into the corner. This bench used the provisional 47.7 kg mass and must be rerun if JD picks a lighter Apot.
