# Bilan grenier, nuit du 29 au 30 nov. 2026

*Brouillon Apot, 29 nov. vers 22:32 (Europe/Zurich). Pour le bilan d'environ 9 h. Rien n'est accepté. Rien n'a été montré à JD pendant la nuit.*

Fichier de travail : `work/grenier_v38_fix.blend` = `.blend1`, 21:40:38, 3300144 B, pas dirty. `work/grenier_v38.blend` (06:40:51 / 3297573) et `work/grenier_v39.blend` (07:24:47 / 3392824) intouchés. Plaid / lierre / bay window non promus, non relancés.

Vues de contrôle, état actuel (1280 px / 80 spp) : `diag/v38_fix/fix_salon_vue1.png`, `fix_salon_vue2.png`, `fix_cuisine_vue1.png`, `fix_cuisine_vue2.png`.

## Les quatre défauts relevés par JD

| Défaut | État | Reste |
|---|---|---|
| Plante | PH02 en place, pot terre cuite, sur la table rabattable à droite, à côté du mug. `plant_v2` cachée, pas supprimée. Pas de cascade, pas d'appui inventé. | À voir. On n'a pas attendu pour continuer. |
| Torchon | Pendu au montant de la porte, côté cuisine / évier. Tissu dans la cuisine, bas au-dessus du plan. Le passage n'est plus encombré. Mesure 22:38, confirmée sur le PNG 22:42 : l'ouverture montre le palier (bois du mur S, cadre de la porte bain, mince bande de plancher en bas) puis le **bain** par la porte bain ouverte. Le sol carrelé et la faïence sauge sont le bain, pas le hall. Sol du trou luma ~19, lattes cuisine luma ~28 : ce n'est pas un sol plus clair, c'est l'ardoise bain, plus froide, dans un bain sans meubles. Ne pas changer la matière. | La ref le montre sur le **vantail** ouvert, côté évier. On n'a pas bougé la porte. Différence restante : montant, pas vantail. |
| Coussin | Fusion avec le pied **corrigée** (pose `f10`). 0 paire, Leg1 14.1 mm. Pas de jour visible à 1280/80. Dos sur le kilim. Avant et coin droit sur les lattes nues, coupé par le bas du cadre, plus près de la caméra que la ref. | **Pas accepté.** Tout sur le kilim ET devant les pieds proches est un ensemble vide : profondeur du coussin 0.793 m, bande de tapis devant Leg1 0.318 m. Il faudrait bouger la table, ou changer / mettre à l'échelle le coussin. Interdit sans JD. Pas de retour à `f4`. Plus de pose. |
| Snowboard | Scale 1, longueur réelle 1.55 m, non déplacée. Elle se lit courte parce qu'elle est au fond à droite, sous la panne, et que le sac couvre le talon et le talon de la fixation basse. Livre rouge dans la gueule du sac. | **Pas corrigé.** Glissade du sac seul 0.332 m mesurée, non appliquée : le livre et l'écharpe resteraient en l'air, le talon resterait environ 72 % caché. Mettre la planche au premier plan = nouvel emplacement, à JD. |

## Incident `f11`

Entre le brief « une pose coussin » et le « ne boucle pas », un script a quand même sauvegardé `v38_fix` à 22:16 (3300132 B). Non autorisé, pas rendu, pas candidat. Restauré depuis `.blend1`. Sondage 22:20 : coussin = `f10`. Ne pas rejouer.

## Contacts (lecture seule, 22:26–22:29)

Aucun problème de contact visible sur les quatre vues. Rien bougé. Écarts script seuls, non corrigés, meubles B5 non déplacés : tabourets 13.0 mm et 12.6 mm, frigo 15.0 mm, comptoir 14.8 mm au-dessus des lattes. Bases frigo et comptoir coupées par le bas du cadre. Skis : pointes sous la poutre, pas de traversée visible.

## Ce qui attend JD

- Coussin : bouger la table, ou changer / scaler le coussin, si on veut la ref.
- Snowboard : nouvel emplacement au premier plan, ou on garde la place actuelle.
- Torchon : montant ou vantail (bouger la porte = non, ce soir).
- Plaid, lierre, bay window : jamais acceptés.
- Acceptation de `v38_fix` comme base, puis FBX / glTF, trappe (absente, emplacement à décider) et hall, salle de bain (17 meubles B5 validés absents de `v38_fix` ; `v39` = `v9` ; pas de link cette nuit).

## Ce qui continue sans l'attendre

Inventaires lecture seule faits (palier / hall / trappe, meubles bain, lumières bain). Aucun objet nouveau. Plus d’unité Blender cette nuit : ce qui reste sur le grenier changerait l’image ou attend JD. Pas de link, pas de Cycles, pas de FBX.

## Palier, hall, trappe (lecture seule, 22:38, zoom Apot 22:42)

- Présents, conformes au plan v1 : `SM_Wall_Hall_N` / `_S` (épaisseur 0,10), sol = mêmes lattes que le reste, `SM_Door_Kitchen`, `SM_Door_Bath`, `SM_Door_Stairs` (pignon ouest, fermée), `SM_Door_Entry` (cloison palier → salon, ouverte dans le salon). Aucun meuble dans le palier. Rien ne manque au plan.
- Noms : le md dit « porte d'entrée dans le pignon ouest ». Le json, `ouvrants.md` et le blend disent `SM_Door_Stairs` au pignon et `SM_Door_Entry` = palier → salon. Les deux sont notés, aucun récit choisi.
- **Trappe absente.** Le plan v1 ne la nomme pas. Pas créée. Emplacement à JD.

## Salle de bain B5 (lecture seule, 22:48, vérifiée sur le json 22:52)

- `v38_fix` ne contient **aucun** meuble bain B5, confirmé 22:48 sur tout le fichier (`diag/v38_fix/bath_b5_readonly.json`) : y compris `hide_render` / `hide_viewport` et les instances non évaluées. 1526 objets, 87 empties d’instance, 0 bibliothèque `bath_*`. Les 17 empties validés sont absents : Vanity_HQ, MirrorCab_HQ, Sconce bain, Toilet_HQ, Shower_HQ, ShowerBottles, BathMat_HQ, BathTowel_HQ, BathCurtain_HQ, PaperHolder, CandleBath, PostcardBath_A/B, PlantVanity, SoapVanity, ToothMug, Toothpaste.
- `v39` = `work/grenier_ben5_bath_v9.blend` (la ref) sur ces 17 : mêmes loc / rot / scale / collection / bibliothèque / bbox. `v9` garde en plus 11 anciennes versions `hide_render` True, absentes de `v39` et de `v38_fix`. Le test bay (`+0.2221`, scale miroir 0.93) n’est que dans `v39_bay`, non chargé, non repris.
- Coque présente dans `v38_fix` : ardoise, sauge, trim, fenêtre, porte bain, `SM_CurtainRod_Bath`, `VOL_Haze_Bath`. Absente de `v38_fix`, présente dans `v9` et `v39` : pièces `SM_B5_*` (carreaux et caps, bord douche, mosaïque et siphon de douche, knee lining, appui de fenêtre). `BK39_Bath_W` est dans `v39` seulement, hors volume (x = −4). `v9` a aussi `SM_B5_CurtainRod_Bath` cachée.
- Le bain de `v38_fix` **n’est pas sans lumière**. Inventaire 22:57 (`diag/v38_fix/bath_lights_readonly.json`). Cinq `LGT_Bath_*` et `VOL_Haze_Bath` présents, `hide_render` False, et **absents du `hide_csv` de cuisine vue1** (113 noms, objets salon). Les lumières étaient donc allumées sur ce rendu.
- `data.energy`, ordre v38_fix / v9 / v39 : Candle 4 / 4 / 4 ; Fill 18 / 18 / 18 ; WindowBlueFill 55 / 55 / 55 ; WindowPortal 1 / 1 / 1 ; Lamp **60 / 150 / 60**. Lamp `shadow_soft_size` **0.25 / 0.04 / 0.25**.
- Loc : Candle v38_fix (0.14, −1.75, 1.03) vs v9 et v39 (0.12, −2.25, 1.114). Fill z 2.2 vs 1.95. Lamp v38_fix (2.3, −1.95, 1.85) vs v9 et v39 (1.7, −2.36, 1.46). Fenêtres identiques. `use_nodes` True, arbre Emission + Light Output ; la Strength du nœud Emission n’a pas été lue. On ne dit pas que Cycles utilise exactement `data.energy`.
- **`v39` n’est pas `v9` sur les lumières.** Loc Candle / Fill / Lamp = v9, mais Lamp energy et soft = v38_fix. On ne copie pas les lumières de v9 dans `v38_fix`. On ne les bouge pas. La règle lampe dans l’ampoule ne s’applique pas ici de toute façon : le sconce bain n’est pas dans `v38_fix`.
- `VOL_Haze_Bath` : Principled Volume density 0.0007, identique. Bbox ymin −2.9 / −2.65 / −2.9. Mesh non comparé sommet par sommet.
- Aucune explication du noir de cuisine vue1. Ce qui manque à l’image, ce sont les meubles. Les écarts de lumière sont notés, pas corrigés.
- Fait, pas un défaut à corriger cette nuit : `SM_CurtainRod_Bath` est `hide_render` False dans `v38_fix`, True dans `v39`. On n’y touche pas.
- **Pas de link cette nuit.** Ajouter les 17 meubles, ou la coque `SM_B5`, changerait l’image (cuisine vue1 et bain). Les carreaux `SM_B5` se superposent au volume déjà couvert par `SM_Tiles_Bath_Sage`. Si un jour on le fait : nouvelle copie, source `v9` seulement, pas le bay, pas les 11 anciennes, pas `BK39_Bath_W`, lumières non déplacées, `plant_v2` de la cuisine non rétablie, sconce cuisine non touchée. Rien n’est accepté.
