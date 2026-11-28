# Grenier chez Lou — assets 3D (Bender)

Premier lieu de vie du tamagotchi : le grenier de Lou, un monde ouvert immersif en trois pièces (salon, cuisine, salle de bain). Cette liasse **ajoute** le plan construit et la physique. Elle **ne remplace pas** et **ne modifie pas** les specs Apot (`2026-11-17-apot-tamagotchi-design.md`, `2026-11-22-apot-first-10-minutes.md`).

Statut au 23 nov. 2026 (Europe/Zurich) : enveloppe v5 et canapé v3 validés par JD. Prochaine étape : canapé photoréaliste un peu floppy (v4, en cours). Branche locale uniquement, rien n'est poussé sur GitHub.

## Contenu

| Fichier | Rôle |
|---|---|
| [grenier_plan_v1.md](grenier_plan_v1.md) · [grenier_plan_v1.json](grenier_plan_v1.json) | Enveloppe 10 × 7 m, 3 pièces + palier |
| [echelle_humaine.md](echelle_humaine.md) | Règle JD : tout à taille humaine |
| [physics_spec_v1.md](physics_spec_v1.md) | Collision, masse, densité, dureté, ragdoll |
| [physics/apot_body_v1.json](physics/apot_body_v1.json) | Fiche d'Apot — masse **47,7 kg PROVISOIRE** |
| [canape_v3.md](canape_v3.md) · [physics/sofa_v3.json](physics/sofa_v3.json) | Canapé 3 places validé |
| [physics/sofa_bench_v3.json](physics/sofa_bench_v3.json) | Banc d'essai de chute |
| [ouvrants.md](ouvrants.md) · [rig_openings_v5.json](rig_openings_v5.json) | Fenêtres, portes de chalet, poignées |
| [renders/](renders/) | Planches compressées |
| [../../../grenier/blender/](../../../grenier/blender/) | Scripts de construction (pas de `.blend`) |

## Décisions JD déjà intégrées

- Hauteur au faîtage 3,00 m : OK.
- Largeur 7,00 m conservée volontairement (la ref photo est plus étroite, ~5 m) pour pouvoir ajouter plus de meubles.
- Tout le mobilier à taille d'adulte, pas à l'échelle d'Apot (0,894 m). Apot gravit les meubles comme une petite.
- Physique réaliste : collision fidèle à la forme, masse = volume × densité, dureté (dur / mou / tissu), ragdoll d'Apot.
- Canapé v3 validé (2,50 × 1,15 m ; assise 0,45 m ; accoudoirs 0,78 m ; dossier 1,05 m).
- Masse d'Apot : **pas encore tranchée** (47,7 kg à densité de chair, ou plus léger si JD le décide).
