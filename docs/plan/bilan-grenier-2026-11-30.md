# Bilan grenier, nuit du 29 au 30 nov. 2026

*Brouillon Apot, 29 nov. vers 22:32 (Europe/Zurich). Pour le bilan d'environ 9 h. Rien n'est accepté. Rien n'a été montré à JD pendant la nuit.*

Fichier de travail : `work/grenier_v38_fix.blend` = `.blend1`, 21:40:38, 3300144 B, pas dirty. `work/grenier_v38.blend` (06:40:51 / 3297573) et `work/grenier_v39.blend` (07:24:47 / 3392824) intouchés. Plaid / lierre / bay window non promus, non relancés.

Vues de contrôle, état actuel (1280 px / 80 spp) : `diag/v38_fix/fix_salon_vue1.png`, `fix_salon_vue2.png`, `fix_cuisine_vue1.png`, `fix_cuisine_vue2.png`.

## Les quatre défauts relevés par JD

| Défaut | État | Reste |
|---|---|---|
| Plante | PH02 en place, pot terre cuite, sur la table rabattable à droite, à côté du mug. `plant_v2` cachée, pas supprimée. Pas de cascade, pas d'appui inventé. | À voir. On n'a pas attendu pour continuer. |
| Torchon | Pendu au montant de la porte, côté cuisine / évier. Tissu dans la cuisine, bas au-dessus du plan. Le passage n'est plus encombré. On voit un sol clair et de la faïence sauge. | La ref le montre sur le **vantail** ouvert, côté évier. On n'a pas bougé la porte. Différence restante : montant, pas vantail. |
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
- Acceptation de `v38_fix` comme base, puis FBX / glTF, trappe et hall, salle de bain.

## Ce qui continue sans l'attendre

Inventaire lecture seule du palier / hall et de la trappe, comparé au plan du grenier. Aucun objet nouveau tant que l'inventaire n'est pas lu.
