# Ligne de nuit du 29 au 30 nov. 2026 (jusqu'à environ 9 h)

*Écrite le 29 nov. 2026 vers 22:10 (Europe/Zurich) par Apot. Brouillon de travail, pas une décision.*

**Consigne de JD** (29 nov., 21:59 à 22:02) : avancer le plus possible sur le tamagotchi sans l'attendre, jusqu'à environ 9 h le 30 nov., **avec Bender** ; suivre les conseils des tutos ; suivre bien le dépôt ; structurer et organiser ; relancer en boucle pour ne pas s'arrêter en l'attendant. JD revient le 30 nov.

**Cadre** : on suit le [plan v0.6.2](plan-de-developpement.md). L'étape en cours ne change pas : **finir l'étage du grenier de Lou avec Bender avant la vitrine J0**. Les tutos règlent la méthode (plan §2 et §2 bis), jamais le design. Rien n'est poussé, publié, payé ni généré par une API payante. Pas de projet Unity cette nuit (l'éditeur n'est pas installé sur la machine, et ce n'est pas l'étape en cours).

**Méthode de la nuit** (plan §2 bis) : une unité à la fois ; chaque unité a un critère « fait » ; on vérifie (zoom des rendus pour Bender, relecture et liens pour la doc) ; puis un commit local ou un nouveau fichier de travail ; on note l'état ici. Si une unité bloque sur JD, on la marque **bloquée sur JD** et on passe à la suivante, sans deviner sa réponse.

**Légende** : ✅ fait · 🔄 en cours · ⏳ à faire · ⛔ bloqué sur JD.

---

## 1. Grenier : correctif `v38_fix` (Bender)

Le grenier 3D est le travail de Bender. Apot n'ouvre ni Blender ni aucun `.blend`.

**Règles du correctif** : ne pas écraser `work/grenier_v38.blend` ni `v39` (chaque essai dans un nouveau fichier) ; ne pas remplacer les meubles B5 validés ; une seule pose mesurée par défaut, pas d'essai au hasard ; le plaid, le lierre et la bay window **ne sont pas acceptés** et ne sont pas retouchés au hasard. On ne présente rien comme final sans que JD l'ait vu. On n'arrête pas la ligne pour autant : on corrige le placement des objets existants, et on ne le sollicite que pour remplacer un élément déjà validé ou pour un vrai changement de l'image.

**État au 29 nov., 22:01** (zooms d'Apot sur les quatre vues, **pas accepté**) :

| # | Défaut relevé par JD | État à 22:01 | Fait quand | Statut |
|---|---|---|---|---|
| G1 | Plante | Plante réaliste PH02 gardée (pot en terre cuite, sur la table rabattable) ; `plant_v2` cachée | En place sur les zooms ; montrée au bilan de 9 h, pas une porte | 🔄 en place, on n'attend pas |
| G2 | Torchon | Gardé, pendu au montant de la porte, côté évier ; il n'est plus dans le couloir. La ref le montre sur le vantail : **on ne bouge pas la porte** | En place sur les zooms (montant, pas le vantail) ; montrée au bilan de 9 h, pas une porte | 🔄 en place, on n'attend pas |
| G3 | Coussin (pose `f10`) | **Pas accepté, ne plus boucler les poses.** Zooms 22:01 et 22:11 : le pied ne le traverse plus. Le dos reste sur le kilim ; l'avant et le coin droit posent sur les lattes nues ; le coussin est coupé par le bas du cadre, plus près de la caméra que la ref (entier, tout sur le tapis, devant la table). Pas de jour visible à 1280/80. Mesure de Bender : coussin ~0,89 m, bande de tapis devant les pieds proches ~0,33 m. Tout sur le kilim ET devant les 4 pieds exigerait de bouger la table ou de changer/mettre à l'échelle le coussin : interdit sans JD. `f10` reste le candidat mesuré. **Pas de retour à `f4`.** | Arbitrage écrit dans `work/BEN14_v38_fix_progress.md` (onrug en x et y, paires, écart visuel vs ref) ; aucune pose de plus | 🔄 candidat mesuré, pas accepté |
| G4 | Snowboard caché par le sac | **Mesuré, pas appliqué, ne plus boucler.** Sondage lecture seule `diag/v38_fix/f12.json` (22:17). Crop vue1 inchangé vs v38 : sac au pied, livre rouge dans la gueule, talon de la planche derrière le sac, fixation basse à moitié visible, planche contre le mur au fond, se lit courte. Candidat sac seul 0,332 m vers la caméra : 0 nouvelle paire, mais le livre et l'écharpe (objets séparés, dans la gueule) resteraient en l'air, et le talon resterait environ 72 % caché. Ça ne corrige pas « trop court ». Mettre la planche au premier plan serait un nouvel emplacement, à JD. | Rien bougé. Planche scale 1, 1,55 m. Malle, TV, panne intactes. Noté pour le bilan de 9 h. | 🔄 mesuré, pas appliqué |

**Unités de Bender, dans l'ordre** :

1. 🔄 **G3, coussin** : plus de pose. `f10` candidat mesuré, pas accepté ; arbitrage à écrire, pas de `f4`, table et échelle interdites.
2. 🔄 **G4** : clos pour cette nuit, pas appliqué. Pas de rendu f12. Incident `f11` : sauvegarde non autorisée à 22:16 (3300132 B), restaurée depuis `work/grenier_v38_fix.blend1`. Sondage Apot 22:20 : coussin = f10, plante, torchon, planche, sac et table inchangés ; `v38_fix` 21:40:38 / 3300144 B, identique à `.blend1`. v38 et v39 intouchés.
3. ✅ **Rendu de contrôle** : les quatre vues déjà rendues (`diag/v38_fix/fix_salon_vue1.png` 21:54, `fix_salon_vue2.png` 21:45, `fix_cuisine_vue1.png` 22:00, `fix_cuisine_vue2.png` 21:50) sont l'état actuel de `v38_fix` (rien n'a bougé depuis f10). **Pas de nouveau Cycles.** Zooms Apot 22:29 dans `/workspace/z_verify/v38fix/f13/` et `diag/v38_fix/contacts_look/`.
4. 🔄 **Bilan honnête** pour JD, écrit dans [`bilan-grenier-2026-11-30.md`](bilan-grenier-2026-11-30.md), montré vers 9 h, pas avant. Rien n'est accepté.

**Suite de l'étage** (plan, « Étape en cours ») : G1 et G2 sont en place. G3 et G4 sont **clos honnêtement sans passer** : les aligner sur la ref exigerait de bouger la table ou de changer le coussin, ou de changer l'emplacement de la planche. C'est à JD, noté pour 9 h. On ne relance pas ces poses. On n'attend pas JD pour autant. La suite ne touche **ni** le coussin `f10`, **ni** la table, **ni** la planche, **ni** le sac, le livre ou l'écharpe, **ni** la plante, **ni** le torchon, **ni** les meubles B5. Unité Bender 22:32, faite et zoomée 22:42 : inventaire **lecture seule** palier / hall / trappe (`diag/v38_fix/hall_trap_readonly.json`). Rien bougé, rien créé, rien sauvegardé. Murs hall N/S, quatre portes, ardoise, faïence sauge, faïence crème : présents, rien ne manque au plan. **Trappe absente** (le plan v1 ne la nomme pas). Ne pas la créer, emplacement à JD. Cuisine vue1, ouverture de gauche : on traverse le palier (bois `SM_Wall_Hall_S`, cadre de la porte bain, mince bande de plancher en bas), puis le bain par la porte bain ouverte. Le sol carrelé et la faïence sauge sont le **bain**, pas le hall. La note « doorway now shows the hall » est fausse ; elle reste dans l’historique. L’ardoise se lit gris pâle sur cette vue parce que le bain est non éclairé et plus froid que le bois ; elle n’est pas plus lumineuse que les lattes cuisine. Ne pas changer `MAT3_Tile_Slate`. La vue v9 validée montre déjà une ardoise grise à joints. Prochaine unité Bender (22:43) : inventaire **lecture seule** des meubles bain B5. `v38_fix` n’a, dans l’inventaire f13, ni vanity, ni WC, ni douche, ni tapis, ni miroir bain. Comparer `v38_fix` (y compris hide_render), `v39` et `work/grenier_ben5_bath_v9.blend`. Aucune sauvegarde, aucun Cycles, aucune copie, aucun move. Ne pas reprendre le test bay de v39. L'acceptation de JD reste à venir ; on ne réécrit rien de ce qu'il a déjà validé.

Unité faite 22:48, vérifiée par Apot sur le json 22:52 (`diag/v38_fix/bath_b5_readonly.json`). Rien lié, rien sauvegardé, aucun Cycles. `v38` / `v39` / `v38_fix` / `v9` inchangés. **Meubles bain absents de tout `v38_fix`** (y compris hide, y compris instances non évaluées) : 0 bibliothèque `bath_*`, 17/17 empties B5 absents. Les 19 meshes dont le centre est dans le volume bain sont coque, porte, chevrons SM37b, tringle, `VOL_Haze_Bath`. **`v39` = `v9` sur les 17 empties** (loc / rot / scale / collection / bibliothèque / bbox). Les 11 anciennes versions restent cachées dans `v9` seulement. Test bay non chargé. Coque `SM_B5_*` (carreaux, caps, mosaïque douche, siphon, knee lining, appui) présente dans `v9` et `v39`, absente de `v38_fix`. `BK39_Bath_W` dans `v39` seulement, hors volume (x = −4). Lumières : les cinq `LGT_Bath_*` et `VOL_Haze_Bath` **sont présents** dans `v38_fix`, `hide_render` False. Ce n’est pas « sans lumière ». Au 22:48 les loc Candle / Fill / Lamp de `v38_fix` n’étaient pas celles de `v9` ; l’energy n’était pas encore lue. Mesure 22:57 ci-dessous. **Pas de link cette nuit** : ajouter les 17 meubles et/ou la coque `SM_B5` changerait l’image (cuisine vue1 et bain), et les carreaux `SM_B5` se superposent au volume déjà couvert par `SM_Tiles_Bath_Sage` [0, −3.5, 0.015]–[3.6, −0.65, 2.1]. Noté pour 9 h. Prochaine unité Bender : énergies des lumières bain, lecture seule, sans les bouger. Ordre du plan : Faite 22:57, vérifiée par Apot sur le json 23:00 (`diag/v38_fix/bath_lights_readonly.json`). Rien déplacé, rien sauvegardé, aucun Cycles, aucun link. Cinq `LGT_Bath_*` présentes dans les trois fichiers, `hide_render` False, pas dans le `hide_csv` de cuisine vue1 (113 noms, salon seulement). `data.energy` : Candle 4, Fill 18, WindowBlueFill 55, WindowPortal 1, identiques. Lamp **60 / 150 / 60** (v38_fix / v9 / v39), `shadow_soft_size` **0.25 / 0.04 / 0.25**. Loc Candle / Fill / Lamp de v38_fix ≠ v9 ; v39 a les loc v9 mais l’energy et le soft de Lamp de v38_fix. **v39 n’est pas v9 sur les lumières.** Strength du nœud Emission non lue (`use_nodes` True partout). On ne traite pas `data.energy` comme la valeur Cycles prouvée. `VOL_Haze_Bath` identique (density 0.0007), bbox ymin −2.9 / −2.65 / −2.9. Aucune explication du noir inventée. On ne bouge pas les lumières vers v9. Pas de nouvelle unité Blender cette nuit : link, coque `SM_B5`, lumières et trappe changeraient l’image ou attendent JD. Ordre du plan :

5. 🔄 **Contacts** : inventaire lecture seule `diag/v38_fix/contacts_readonly.json` (f13, 22:26), rien bougé, rien sauvegardé, aucun Cycles. Zooms Apot 22:29 : **aucun problème de contact visible** à 1280/80. Écarts script seuls, non escaladés : tabourets B5 13.0 et 12.6 mm, frigo 15.0 mm, comptoir 14.8 mm au-dessus des lattes (le script avait marqué le comptoir contact_ok à cause de paires avec l'induction). Bases frigo/comptoir coupées par le cadre. Skis sous la poutre, pas de traversée visible. **On ne baisse pas les meubles B5.** On ne lance pas de passe de correction. *Fait quand* côté image : aucun objet ne flotte ni ne traverse sur les vues. C'est le cas à cette résolution. Les écarts millimétriques B5 restent notés, pas corrigés.
6. ⏳ **Export FBX et glTF par pièce** pour Unity (point 9 ; format, échelle et cartes du plan §9). *Fait quand* : les fichiers s'ouvrent et l'échelle est vérifiée (1 m sous Unity). Les assets Fab ou Megascans **ne vont pas dans un dépôt public** ; on ne déplace pas d'assets.
7. 🔄 **Trappe et hall, cuisine, salle de bain** : inventaires lecture seule faits (hall/trappe 22:38, meubles bain 22:48, lumières bain 22:57). Hall conforme au plan, trappe absente (à JD, ne pas créer). Meubles bain B5 validés absents de `v38_fix`, présents et identiques dans `v9` et `v39`. Lumières présentes, pas cachées ; Lamp energy 60 dans `v38_fix` et `v39`, 150 dans `v9` ; loc Candle/Fill/Lamp de `v38_fix` ≠ `v9`. **Pas de link, pas de coque `SM_B5` copiée, pas de déplacement de lumière, pas de rendu bain cette nuit.** Ce serait un vrai changement de l’image, noté pour 9 h. Les meubles B5 validés ne sont pas remplacés. Plus d’unité Blender tant que ça.
8. ⛔ **v37 montrée à JD** à côté de vue1 et vue2 (point 10), et tout choix d'objets sur planche : JD.

---

## 2. Ce que le dépôt permet sans JD, sans Unity et sans Blender (Apot)

Une unité à la fois, vérifiée, commit local. Rien ici ne tranche le plan §11 ni le §10.

| # | Unité | Fait quand | Statut |
|---|---|---|---|
| A1 | Plan v0.6.2 : §2 bis (méthode de session du deuxième tuto) ; Grok noté comme **option à évaluer** pour les couches cloud 4 et 5 (architecture 04, §10) ; README mis à jour d'une ligne | Commit local, liens vérifiés, aucun élément de design retiré | ✅ commit `c265cba` |
| A2 | Cette ligne de nuit | Commit local ; tenue à jour après chaque unité | ✅ commits `6c2fbb9`, puis `92691eb` (plante et torchon en place, on n'attend pas JD pour continuer l'étage) |
| A3 | **Brief de session du prochain incrément** (greybox de la boucle des 10 premières minutes, critères de test), marqué brouillon : [`brief-session-greybox-10min.md`](brief-session-greybox-10min.md) | Chaque scène 7 à 16 du doc des 10 minutes a son bloc de greybox, son interaction et son critère ; portes STOP écrites ; aucun chiffre inventé ; pas de code Unity | ✅ (brouillon) |
| A4 | **Organiser le backlog de J1** : chaque élément de J1 (plan §3) relié à sa section source (spec, 10 minutes, architecture), à ses dépendances (grenier, rig `apot_v9`, clips, serveur) et à son statut | Aucun élément ajouté ni retiré ; le « Backlog reporté » du plan §3 reste vide tant que rien n'est reporté | ✅ [`backlog-j1.md`](backlog-j1.md) : 11 éléments du plan §3, 7 scènes comprises dans « les 10 premières minutes », 5 critères de sortie ; les numéros de trous de spec renvoient à A5 |
| A5 | **Trous de spec**, écrits comme questions, sans réponse | Chaque trou a sa source (fichier et section) ; aucun n'est tranché | ✅ [`trous-de-spec.md`](trous-de-spec.md), 8 questions |
| A6 | **Menu debug de J1** (méthode M5) : liste des variables à exposer, tirée des docs (éclats, charge en uc, boîte, stade, saut de scène, état « IA coupée ») | Liste dans le brief A3, sans valeur inventée | ✅ dans A3 |
| A7 | **Modèle de suivi de coût par outil** (méthode M7) : tableau vide (outil, but, estimation annoncée à JD, go, coût réel) | Fichier modèle, aucune ligne remplie | ✅ [`suivi-couts.md`](suivi-couts.md), tableau vide |
| A8 | **Journal de session** (méthode M8) | Quelques lignes datées par session ; tant qu'il n'y a pas de build, les commits et cette ligne de nuit en tiennent lieu | 🔄 |

**Trous de spec (A5)** : huit questions, avec fichier et section sources, sans réponse, dans [`trous-de-spec.md`](trous-de-spec.md) : 1 place de la mission « Cache-toi des enquêteurs » ; 2 « toujours scripté » contre le grand modèle de la scène 14 ; 3 tirage de la boîte côté serveur ; 4 délai de repli, 2 s ou 6 s ; 5 sens de « premier mot appris » ; 6 sauvegarde avec ou sans compte ; 7 restes « Unreal ou Unity » dans le doc des 10 minutes ; 8 renvoi de la mesure d'abandon par scène.

---

## 3. On n'y touche pas : ça attend JD

- **Plan §11, les six questions fermées** : hauteur d'Apot (0,894 m ou 0,6 m), sortie du grenier, porteur de la charge capuche baissée (ECG), dépôt privé, version d'Unity à figer, mission « Pièces de la capsule ». Elles restent ouvertes.
- **Plan §10** : hébergement du proxy météo et contact public MET ; seuil Unity Personal ; politiques crypto des boutiques ; points ouverts de la mission de la capsule ; critère et publication de la vitrine J0 ; Apot dans le clip de vitrine ; banques d'assets.
- **Grenier** : remplacer un élément déjà validé ou faire un vrai changement de l'image (règle de JD) ; plaid, lierre, bay window ; choix d'objets sur planche ; v37. Le placement des objets existants, lui, se corrige sans l'attendre.
- **Fournisseur et modèle du LLM** : Grok reste une option à évaluer, pas une décision ; rien n'est branché.
- **Création du projet Unity**, installation de l'éditeur, builds, essai Deck et Fold.
- **Toute dépense ou génération** (API payante, Meshy, Higgsfield, Comfy, RunPod), tout push, merge, déploiement ou publication.
- **`apot_v9`** et le rig : travail en cours, rien à décider maintenant.

---

## 4. Relance et points de reprise

- Après chaque unité : mettre à jour son statut dans ce fichier, puis commit local (jamais de push).
- Si on reprend après une coupure : relire ce fichier de haut en bas, reprendre la première unité 🔄 ou ⏳ qui n'est pas ⛔.
- Bender reprend à sa première unité 🔄 de la partie 1 **seulement si une unité Blender est encore autorisée** ; Apot à sa première unité ⏳ de la partie 2. Depuis 23:00, aucune unité Blender n'est autorisée.
- Vers 9 h : un bilan court pour JD (fait, en cours, bloqué sur lui), sans rien décider à sa place.
- **23:51, contrôle après le réveil de routine de 23:49.** Aucun blender, lock libre, aucun fichier modifié depuis 30 min dans `bender/` ni le dépôt. `v38` 06:40:51 / 3297573, `v38_fix` = `.blend1` 21:40:38 / 3300144, `v39` 07:24:47 / 3392824, `v9` 2026-11-25 10:19:57 / 1092186, `v39_bay` stat seulement. BEN14 s'arrête à f16, 111 lignes. Ce n'est **pas** un calage. C'est l'arrêt explicite de 23:00 : dernière unité autorisée f16, revenue et vérifiée. **Ne pas** reprendre « coussin une pose mesurée, puis mesure du sac seul ». G3 et G4 restent clos, non appliqués. **Ne pas** inventer d'unité 3D, **ne pas** rouvrir Blender, **ne pas** link, **ne pas** bouger une lumière, **ne pas** créer la trappe, **pas** de Cycles, **pas** de FBX. Partie 2 : A1 à A7 faits ; A8 = les commits et cette ligne. Rien d'autre à inventer sans JD. Prochain point : bilan vers 9 h, ou JD.
