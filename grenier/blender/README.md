# Scripts Blender du grenier chez Lou

Ces scripts reconstruisent l'enveloppe, les ouvrants et le canapé. Ils sont relançables dans l'ordre ci-dessous.

**Les fichiers `.blend`, les caches et les textures ne sont pas dans git.** Ils vivent sur la machine de travail, dans `/workspace/bender/apot/grenier/` (`work/`, `tex/`, `renders/`). Les backplates de paysage sont CC0 ; crédits dans `SOURCES.md`.

Blender headless utilisé : `/home/box/.local/bin/blender` (Cycles CPU, débruitage OIDN). Tous les scripts codent `ROOT = "/workspace/bender/apot/grenier"`. Les lancer depuis cette machine, ou adapter `ROOT` avant de les exécuter ailleurs.

## Ordre de construction

1. `build_shell.py` — enveloppe v1 (plan 10 × 7 m).  
   `blender -b -P build_shell.py` → `work/grenier_shell_v1.blend`
2. `step2_lighting.py` — éclairage et matériaux.  
   `blender -b work/grenier_shell_v1.blend -P scripts/step2_lighting.py` → v2
3. `step2b_realism.py` — usure, anti-répétition, menuiseries.
4. `step2b_patch_final.py` — cache les emitters des lampes, exposures.
5. `step2c_functional.py` — fenêtres et portes ouvrantes, poignées (v4).
6. `step2d_doors_brass.py` — portes de chalet (traverses, écharpes en Z, pentures) et correction du laiton (v5).
7. `step3a_sofa.py` — canapé v1 (proportions écartées).
8. `step3b_sofa_physics.py` — banc d'essai physique (Blender / numpy).
9. `step3c_sofa_v2.py` — canapé v2 (écarté).
10. `step3d_sofa_v3.py` — canapé v3, **validé par JD** pour les proportions.
11. `step3e_sofa_v4.py` — passe photoréaliste floppy, **en cours**.

## Contrôle et rendus

- `qa_shell.py`, `qa_floating.py`, `qa_sofa.py` — géométrie, flottements, cotes du canapé.
- `render_views.py` — vues caméra (`render_views.py <vue> <pourcent> <samples>`).
- `render_scale_figures.py` — mannequin 1,75 m + Apot pour vérifier l'échelle.
- `make_sheet.py`, `make_sheet_v2.py` … `make_sheet_v5.py`, `make_sheet_sofa_v1.py` … `make_sheet_sofa_v3.py` — planches de comparaison.
- `apot_physics_profile.py`, `apot_capsules.py` — fiche masse / capsules d'Apot à partir du GLB (`work/v10/apot_v4_anim.glb`).
- `bench_sofa_pybullet.py` — tentative de banc PyBullet (le banc retenu pour la v3 tourne dans Blender, voir `step3b_sofa_physics.py`).

Aucun de ces scripts ne lance de service payant. Ne pas commiter de `.blend`.
