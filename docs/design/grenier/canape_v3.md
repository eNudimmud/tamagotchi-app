# Canapé v3 — trois places, validé par JD

Grand canapé de salon à taille d'adulte, velours côtelé, contre le mur bas du salon. Validé le 23 nov. 2026 pour les proportions. La passe photoréaliste « floppy » (v4, tissu, plis, creux d'usage, légère mémoire de forme) est en cours et ne change pas ces cotes.

## Cotes validées

| | Cible validée | Mesure v3 (après gonflage des coussins) |
|---|---|---|
| Longueur | 2,50 m | 2,50 m |
| Profondeur | 1,15 m | 1,15 m |
| Assise | 0,45 m | 0,44 m à plat, couronne ≈ 0,54 m |
| Accoudoirs | 0,78 m | 0,78 m (34 cm de large, +25 cm au-dessus de l'assise) |
| Dossier | 1,05 m | coussin 1,05 m, structure 0,90 m |

Masse totale ≈ 91 kg (structure rembourrée ≈ 65 kg, trois assises mousse ≈ 5,2 kg chacune, plaid laine 0,77 kg). Détail : `physics/sofa_v3.json`.

Versions écartées : v1 trop court et trop « jouet » (accoudoirs trop bas) ; v2 trop long (2,70 m) et encore mal proportionné.

## Banc d'essai (`physics/sofa_bench_v3.json`)

Apot en ragdoll, lâché de 30 cm, avec la masse **provisoire** de 47,7 kg (à retravailler si JD choisit plus léger) :

- **Sur l'assise** : enfoncement max 17,7 cm, stabilisé à 10,2 cm, pic à 2,1 fois le poids du corps. Après soulèvement, le coussin reprend sa forme en 0,03 s (presque pas de mémoire de forme — c'est précisément ce que la v4 doit corriger).
- **Sur l'accoudoir** : arrêt sec, 1,8 cm d'enfoncement, pic à 11 fois le poids du corps ; Apot bascule vers le dossier et s'y stabilise.
