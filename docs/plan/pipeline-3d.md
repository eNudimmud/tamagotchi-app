# Pipeline 3D et moteur : texte de Bender (v finale du 28 nov. 2026, mise à jour 29 nov.)

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.


*28 nov. 2026 (Europe/Zurich). **Auteur : Bender** (3D). Texte intégré tel que livré, avec seulement cet en-tête réécrit. Complément au [plan de développement](plan-de-developpement.md). Rien n'est poussé, rien n'est dépensé. **Moteur décidé (JD, 29 nov. 2026, 01:52) : Unity 6 + URP**, même rendu sur Steam Deck et Fold, HDRP exclu. Le §8 est désormais un **protocole de validation de performance**, plus un comparatif de moteurs. Le §9 conserve l'avis préalable de Bender comme **historique**. Le sourcing des banques d'assets est dans [banques-d-assets.md](banques-d-assets.md).*

Ce texte ne reprend pas le plan par jalons d'Apot. Il ajoute : ce que montrent les images de la vidéo, la spécification d'export, l'état du grenier, un protocole d'essai sur **Steam Deck et téléphone Android**, et (au §9) l'avis motivé d'avant la décision. Les ajouts qui ne viennent pas de la vidéo sont marqués **[HORS VIDÉO]**.

**Décision de JD (via Apot), à prendre en compte ici :** plateformes cibles = **Steam + mobile**. Le mobile de JD est un téléphone pliable de classe Android (« Fold »). On ne suppose pas iOS.

---

## 1. Images de la vidéo : ce que j'ai pu voir

YouTube a bloqué le téléchargement de la vidéo et une partie des appels `yt-dlp` (« Sign in to confirm you're not a bot »). J'ai pu, en lecture seule :

- les miniatures officielles `i.ytimg.com/vi/m7bKf9yh-eQ/` (`maxresdefault`, `hq1` / `hq2` / `hq3`, `sd1` / `sd2` / `sd3`, `maxres1` / `maxres2` / `maxres3`) ;
- le storyboard `sb0` (320 × 180, 15 feuilles WebP `storyboard3_L3/M0` à `M14` sur `i.ytimg.com/sb/…`), découpé en **132 tuiles**.

Tout est dans `/workspace/tamagotchi-video/frames/` :

| Fichier | Contenu |
|---|---|
| `maxresdefault.jpg`, `maxres1.jpg`…`maxres3.jpg`, `hq1.jpg`… | Miniatures |
| `storyboard_sb0.mhtml` + `storyboard_sheets/sheet_02.webp`…`sheet_16.webp` | Feuilles brutes |
| `tiles/tile_000.jpg`…`tile_131.jpg` | Tuiles 320 × 180 |
| `contact_all_tiles_half.jpg`, `contact_chunk_0.jpg`…`contact_chunk_3.jpg` | Planches de contact |
| `key/tile_*_x3.jpg` | Agrandissements des plans utiles |

La vidéo dure 647 s d'après Apot ; l'intervalle du storyboard est d'environ 5 s. Des plans très courts (cartes de titre) peuvent donc manquer. La résolution est basse : je ne décris que ce que je lis clairement. Je n'ai **pas** la vidéo en entier, seulement ces images + la transcription anglaise automatique.

### Ce que le texte ne dit pas, ou dit autrement

- **Titres français des pièges**, absents tels quels de la piste anglaise :
  - « Piège n°1 : tomber amoureux de son idée » (`tile_009`)
  - « Piège n°4 : vouloir tout faire seul, et parfaitement » (`tile_070`)
  - « Piège n°5 : croire que le jeu se vendra tout seul » (`tile_092`)
  - Les cartes de titre des pièges 2 et 3 **n'apparaissent pas** dans l'échantillon du storyboard. Une frise montre bien « PIÈGE 3 / 4 / 5 » puis « SORTIE DU JEU » (`tile_007`), puis plus tard les pièges 2 à 5 cochés (`tile_091`). Je n'invente pas les intitulés manquants.
- **Les deux éditeurs côte à côte** quand l'auteur dit que les moteurs sont gratuits : fenêtre Unity (île) et fenêtre Unreal Engine (plan d'eau), logos en dessous (`tile_011`). La vidéo ne les départage pas.
- **Fab** : logo, puis le catalogue (Environments, Game Templates tarifés, Free Content) (`tile_012`, `tile_013`). Autopromo de son pack « FIRST PERSON HORROR KIT » (`tile_015`).
- **Outils 3D non mentionnés dans la transcription** : Material Maker (graphe de nœuds, mug rouge, `tile_066`) ; une comparaison d'éclairage d'intérieur « Old Medium GI / New Medium GI / High GI (2x Slower) » (`tile_085`) ; un outil de plan de ville coloré avec un panneau de conversation à droite (`tile_016`, `tile_087`) — probablement pour illustrer l'IA, le nom du logiciel n'est pas lisible.
- **Filmer la démo vitrine** : pas seulement le conseil oral. On voit un rig de caméras dans un éditeur 3D, cônes de vision, panneau de détails (`tile_059`).
- **Règle des 90/90** : barre 90 % / 10 % (`tile_080`) et une flèche « 10 % » pointée sur un couloir sombre de jeu (`tile_079`).
- **Dossier d'idées abandonnées** : explorateur à dossiers jaunes, noms en français : « RPG prototype », « Jeu de survie », « Platformer », « FPS prototype », « Jeu spatial », « Course arcade », « Sandbox », « Puzzle game », « Projet coop » (`tile_001`).
- **Tests en silence** : deux personnes devant des PC de jeu (`tile_061`–`tile_067`), pas seulement le conseil oral.
- **Sortie Steam, à l'écran** : page « Prochainement / Préparation » ; écran rouge d'échec de revue de page boutique ; bouton vert « Publier votre jeu / PUBLIER » (`tile_114`, `tile_117`, `tile_119`). L'auteur superpose **« 100 € »** (`tile_113`). La transcription anglaise dit « 100 dollars » ; le tarif officiel Steam est **100 USD** par jeu ([Steamworks, Getting Started](https://partner.steamgames.com/doc/gettingstarted)). Je rapporte l'écart, je ne tranche pas le change.
- **« Créer une société »** : logo Urssaf (`tile_111`), non dit nommément dans la piste anglaise.
- **Conclusion à l'écran** : « Conclusion : sortir son jeu » (`tile_110`), puis « abonne toi » (`tile_129`).
- Beaucoup de **plans de jeux existants** (Vampire Survivors « 70.000 Joueurs », Iron Lung / « 50 Millions », Among Us, etc.) et le créateur face caméra. La miniature `maxresdefault.jpg` est une illustration (cape, château, « 10 MINUTES »), pas une capture du grenier.

La fin de la phrase coupée dans la transcription d'Apot, lue dans le VTT : *« So open that folder, find your smallest project, and finish it. »*

---

## 2. Consignes concrètes de la vidéo

Je m'aligne sur le tableau d'Apot (§1 de son plan) pour ce que la vidéo dit vraiment. Je n'en refais pas une copie. En plus court, dans l'ordre des pièges, l'auteur demande :

1. Aimer **construire, tester, recommencer**, pas seulement l'idée.
2. Viser un jeu **qui peut exister** : assez petit, et que des gens cherchent (sous-genre, angle neuf). Partir du **joueur**, pas de ce qui est amusant à coder.
3. **Montrer tôt** : démo vitrine avant les systèmes, la filmer, la mettre en ligne, lire les réactions ; faire tester en silence.
4. En solo, **six métiers** : mettre l'énergie là où le jeu se distingue ; acheter ou prendre des assets pour le reste ; ne pas tout faire parfaitement. Couper une fonction plutôt que reculer la sortie. Réserver les derniers 10 % (menus, bugs, sauvegardes, manettes, réglages).
5. **Se faire connaître fait partie de la création** (page Steam tôt, wishlists, parler aux bonnes communautés). Prévoir les 100 $ / revues / bouton « publier ». Maintenir le jeu après la sortie.

La vidéo **ne compare pas** Unreal, Unity et Godot : elle les cite comme gratuits. Elle pousse vers les marchés d'assets (Fab). L'auteur vend un pack Unreal : ce n'est pas un avis neutre sur le moteur. Godot est cité une fois ; ce n'est pas dans nos options, je ne l'ajoute pas.

**Correction de JD, à respecter ici :** ces consignes de la vidéo (jeu plus petit, acheter des assets, couper une fonction plutôt que de parfaire) **ne s'appliquent pas à notre design**. Le tamagotchi garde **les trois pièces** (salon, cuisine, salle de bain), plus le hall et la trappe, l'**ultra-réalisme** et la **physique**. On en retiendra surtout : montrer tôt, tester, organiser le travail en tâches courtes, et prévoir le polish et la sortie. Une **tranche de test** (scène d'import, clip de démo) n'est pas une coupe du design.

---

## 3. Pipeline 3D (méthode hero), pour tout le grenier

**[HORS VIDÉO]** Méthode déjà validée par JD sur le snowboard v2, à appliquer aux assets du grenier (les trois pièces, le hall, la trappe, le rig, la physique) :

1. Géométrie haute densité, construction réelle, micro-biseaux, échelle humaine.
2. Textures de scans CC0 (ambientCG, Poly Haven) + art imprimé via Grok Imagine si besoin.
3. Couches d'usure et d'histoire.
4. Bake vers un maillage de jeu, cartes 2K : basecolor, normale, ORM (occlusion / rugosité / metal).
5. Masses réelles, JSON de physique, validateur à 0 erreur.
6. Sources de textures en PNG/TGA (pas seulement le JPEG/WebP du GLB de prévisualisation).

Le design reste entier : salon, cuisine, salle de bain, hall et trappe, ultra-réalisme, physique. L'ordre de construction (§6) commence par le salon parce qu'il est le plus avancé, puis la cuisine, puis le bain ; ce n'est pas une réduction du jeu. La démo précoce et la scène de test moteur peuvent n'utiliser qu'une **tranche** (salon + rig + quelques corps rigides) : ce n'est pas une coupe.

Sur Deck et Fold, la perf se gère par un **niveau de qualité par plateforme** (LOD, résolution de textures, méthode d'éclairage), pas en retirant une pièce ni en baissant l'objectif visuel du design. On n'achète pas d'assets de marché pour remplacer nos props, sauf demande explicite de JD.

Le canapé **v7.5** et le snowboard **v2** restent les versions validées par JD. Je ne les refais pas pour le test d'import.

---

## 4. Spécification d'export (Unity 6 + URP)

**Moteur retenu : Unity 6 + URP** (JD, t652u, 7 déc. 2026 ; remplace HDRP 17.3 de t623u, 6 déc.). Les consignes Unreal ci-dessous (échelle 1 unité = 1 cm, préfixe de collision `UCX_`) sont conservées comme **historique** et comme convention d'export Blender : Unity importe le FBX à l'échelle 1 (1 unité = 1 m) et convertit les meshes `UCX_*` en `MeshCollider` convexes (voir [`docs/architecture/03-squelette-projet-unity.md`](../architecture/03-squelette-projet-unity.md) §6). Chaque asset livre **FBX** (import moteur) et **glTF/GLB** (aperçu), avec les mêmes cartes PBR. Aucun FBX n'existe encore dans `work/assets/` (seulement des GLB + JSON de physique) : c'est le trou à boucher avant l'essai.

### Formats

| Livrable | Rôle |
|---|---|
| `nom.glb` + sources glTF | Props statiques, contrôle visuel PBR, déjà en place |
| `nom.fbx` | Squelette / morphs / le rig d'Apot ; aussi accepté par les deux moteurs pour le statique |
| `nom_basecolor.png`, `nom_n.png`, `nom_orm.png` | Sources 2K, puissance de 2. Couleur en sRGB, normale et ORM en linéaire |
| `UCX_nom_xx` (mesh) | Collision convexe, préfixe Unreal `UCX_`. Dans Unity : les mêmes meshes en MeshCollider convexe, ou des primitives si ça suffit |
| `nom_physics.json` | Masse (kg), densité, origines, friction / restitution, pas un remplacement du collider moteur |
| `nom_LOD1`, `nom_LOD2` | Voir ci-dessous |

### Unités, axes, échelle

- Blender : mètres, Z-up.
- Unreal : **1 unité = 1 cm**, Z-up, main gauche. À l'export FBX vers Unreal : échelle 100, ou convertisseur FBX d'Unreal à 100. Contrôle : une table de 1,20 m mesure 120 uu. ([Units of Measurement](https://dev.epicgames.com/documentation/unreal-engine/units-of-measurement-in-unreal-engine), [FBX content pipeline](https://dev.epicgames.com/documentation/unreal-engine/fbx-content-pipeline-in-unreal-engine))
- Unity : convention **1 unité = 1 m**, Y-up, main gauche. Export à l'échelle 1. Contrôle : la même table mesure 1,20 unité. ([Importing models](https://docs.unity3d.com/6000.0/Documentation/Manual/ImportingModelFiles.html))
- Le JSON de physique reste en SI (mètres, kilogrammes). Le convertisseur d'import applique le facteur d'échelle du moteur, pas une deuxième masse.

### LOD et textures : PC/Deck vs Android

Nanite ne dispense **pas** des LOD : il n'est pas un chemin mobile officiel (voir §9). L'export Blender doit donc toujours fournir :

| LOD | Usage visé | Budget indicatif **[HYPOTHÈSE, à mesurer]** |
|---|---|---|
| LOD0 | Steam (Deck compris), plan rapproché | maillage de jeu actuel (ex. snowboard v2 ≈ 23 k tris) |
| LOD1 | Deck à distance, Fold en écran interne | ≈ 40–50 % des tris, textures 2K encore possibles |
| LOD2 | Fold, fond de pièce, couverture | ≈ 15–25 % des tris, textures 1K |

Compression : **on n'encode pas ASTC ni BC dans Blender**. On livre les PNG/TGA ; chaque cuiseur de moteur compresse.

- Steam / Deck (PC, Vulkan/DirectX) : **BC7** (couleur), **BC5** (normale). ([Texture format support, Unreal](https://dev.epicgames.com/documentation/unreal-engine/texture-format-support-and-settings-in-unreal-engine) ; override d'import Unity, plateformes PC.)
- Android (Fold) : **ASTC**, départ **6×6** (qualité/mémoire), 4×4 seulement sur les props sous le nez du joueur (Apot, canapé, table). ETC2 en repli seulement si un appareil de test l'exige. ([Textures best practices, Arm / Unreal](https://documentation-service.arm.com/static/65cde3aec2052a35156cebbb?token=) ; Unity Android utilise aussi ASTC au cook.)

Le GLB « léger » en JPEG/WebP peut rester pour la prévisualisation. Ce n'est pas la source d'import moteur.

### Nommage

`sm_salon_coffee_table_v3` (statique), `sk_apot` (squelette), `UCX_sm_salon_coffee_table_v3`, matériaux `M_…`, textures `T_…_BC/N/ORM`. Une scène de test unique : `LVL_Veillee_ImportTest` / `VeilleeImportTest`.

---

## 5. Ce qui existe déjà

Racine de travail : `/workspace/bender/apot/grenier/`. Dans le dépôt local `tamagotchi-app` (non poussé) : docs et rendus sous `docs/design/grenier/`, scripts sous `grenier/blender/`.

Presque tous les props des trois pièces ont déjà un GLB de jeu + un JSON de physique. **Aucun FBX, aucun jeu de LOD nommé, pas de pack PNG source prêt pour le cuiseur.** C'est le travail de la phase A du test (§8) et des tâches d'export du §6.

Versions courantes, par pièce (pas une liste de validation JD, sauf canapé et snowboard) :

- **Salon :** canapé **v7.5** (validé) + plaid et coussins ; snowboard **v2 / v2_1** (approuvé par JD) ; coussin de sol v2, table basse v3, sac à dos v3, malle TV v2, télé v2, jeu de société v2, bibliothèque v3, lampe de table v2, lampe d'architecte v2, rideaux de salon v2, caisse, cadres, tapis, plante, mug, popcorn, pizza, manette, carton de console, verre, bougie, etc.
- **Cuisine :** comptoir v5, frigo v3, étagère, plaques, tabourets, table rabattable, rideaux cuisine v3, serviettes, vaisselle, etc.
- **Salle de bain :** vanity, WC, douche, rideau de bain v3, tapis de bain v3, armoire-miroir v3, etc.

Cuisine, bain, hall et trappe font partie du design et restent à construire dans le moteur, dans l'ordre du §6. Ils n'entrent pas dans la **scène de test** d'import (§8) : c'est une tranche de mesure (salon + rig + physique), pas une coupe.

---

## 6. Ordre de construction 3D (design complet)

La vidéo ne donne ni dates ni découpage 3D. Ce qui suit est un **ordre de construction** sur tout le design (trois pièces, rig, physique), pas une réduction du jeu. Une démo ou une scène de test peut n'utiliser qu'une tranche déjà prête ; le reste reste au programme.

| Étape | Travail |
|---|---|
| **1. Démo précoce** | Clip de 30–60 s depuis le rig et le salon (le plus avancé), ou clip généré si JD le choisit. Le hall et la trappe peuvent y figurer en rendu, même si leur intégration moteur vient plus loin dans l'ordre. |
| **2. Tranche de test moteur** | Pack d'export FBX + glTF + PNG + UCX + LOD + physique. Import du **salon + rig + quelques corps rigides à masses réelles** dans Unreal et Unity (§8). JD choisit le moteur. Cette tranche n'est pas une coupe : cuisine, bain et physique complète restent au design. |
| **3. Salon dans le moteur** | Navmesh, lumières (y compris le clignotement de la démo), collisions, physique des props du salon, budget 30 im/s sur **Deck et Fold** (niveaux de qualité par plateforme). |
| **4. Cuisine** | Mêmes conventions d'export, lumières, collisions, physique. |
| **5. Salle de bain, hall et trappe** | Idem, en 3D dans le moteur. |
| **6. Rig et physique** | Intégration continue du rig d'Apot. Physique du design : masses réelles déjà dans les JSON, puis les passes plus poussées (canapé souple, ragdoll, etc.) sans les retirer du programme. |
| **7. Tâches courtes par asset** | FBX, sources PNG, LOD, UCX et correctifs restants, asset par asset, dès qu'un prop est prêt. |
| **8. Passes de polish prévues** | Éclairage, matériaux, usure, cohérence des trois pièces, réglage des niveaux de qualité Deck / Fold. |
| **9. Export et maintenance** | Builds manette, Steam Deck et Android ; chasse aux bugs de perf ; correctifs 3D après sortie. |

Critère de qualité, à faire valider par JD **[HYPOTHÈSE]** : les pièces ressemblent aux refs sous l'éclairage de jeu, aucun asset ne flotte ni ne traverse, Apot se déplace sans coincer, la physique des corps rigides se comporte selon les masses, 30 im/s sur les deux machines cibles via les niveaux de qualité. L'objectif reste l'ultra-réalisme ; ce n'est pas « indiscernable d'une photo Cycles » à chaque étape de construction, mais ce n'est pas non plus un abandon de cet objectif.

---

## 7. Contraintes matériel — ce qui est gratuit, ce qui ne l'est pas

| Machine | Rôle réel |
|---|---|
| **Mon ordinateur** (Bender) : pas de GPU, 8 cœurs, ≈ 15 Go de RAM | Blender headless, bakes CPU, packs d'export, validateur. **Pas** de mesure d'images/s. Unreal Editor est hors recommandation officielle (32 Go, GPU type GeForce 2080, 8 Go de VRAM) : [Linux Development Quickstart](https://dev.epicgames.com/documentation/unreal-engine/linux-development-quickstart-for-unreal-engine). Unity Editor Linux (Ubuntu, 8 Go « recommandés ») pourrait s'ouvrir en rendu logiciel : ce ne serait **pas** un test de perf. |
| **Steam Deck de JD** | Machine de **mesure** Linux/Vulkan, pas un poste d'édition. 16 Go partagés, thermiques serrés. On peut, en dernier recours gratuit, tenter d'y faire cuire un projet Unity ; je ne le recommande pas pour Unreal Editor. |
| **Fold Android de JD** | Machine de **mesure** mobile. Tester l'écran de couverture **et** l'écran interne (résolution et format changent). Pas d'iOS dans le protocole. |
| **Runpod (GPU loué)** | Seulement avec **devis + accord explicite de JD**. Utile pour installer les deux éditeurs, importer, cuire les builds Linux et Android. Ce n'est **pas** un substitut aux thermiques du Deck ni du Fold. |

Trou honnête dans un « essai sans dépense » : pour **produire** les builds à mesurer, il faut un poste avec GPU (éditeur + cook des shaders). Mon ordinateur ne l'est pas. Le Fold non plus. Options, dans cet ordre : (1) un autre PC GPU de JD, s'il en a un — je n'en suppose pas ; (2) cuisson Unity de dernier recours sur le Deck ; (3) devis Runpod et go de JD.

Aucun essai payant n'est lancé ici.

---

## 8. Protocole de validation de performance (Unity 6 + URP, Deck + Fold)

**Décision (JD, 29 nov. 2026, 01:52, Europe/Zurich)** : le moteur est **Unity 6 + URP**, **le même rendu** sur Steam Deck et Fold, **HDRP exclu**. Ce protocole **ne sert plus à choisir un moteur**. Il **valide la performance** à **30 images/s** sur les deux appareils (y compris l'écran interne du Fold, plus dense). Le détail opérationnel (scénarios, journal CSV, seuils) est dans [`docs/architecture/03-squelette-projet-unity.md`](../architecture/03-squelette-projet-unity.md) §7. Ce qui suit conserve la **tranche** et les **métriques** de Bender.

**Note historique.** Jusqu'au 29 nov., cette section comparait Unreal et Unity (quatre builds, décision après une phase D chez JD). Ce comparatif est **clos**. L'avis préalable de Bender et les raisons du désaccord sont conservés au §9, comme historique.

La scène de test est volontairement une **tranche** : salon + rig + quelques corps rigides. Ce n'est **pas une coupe du design**. Le jeu garde les trois pièces, l'ultra-réalisme et la physique ; cuisine, bain, hall, trappe et les passes de physique plus poussées se construisent ensuite, dans Unity, selon le §6.

### Scène unique, un projet Unity

Même contenu, mêmes caméras, même parcours, **deux paliers de qualité** (`Apot_High` sur Deck/PC, `Apot_Mobile` sur le Fold) dans le même projet :

1. Tranche salon : props de la §5 (canapé v7.5, table, bibliothèque, télé/malle, lumières, rideaux, etc.).
2. Rig d'Apot : une idle et une courte marche du hall visuel (entrée) jusqu'au coin douillet.
3. Éclairage de veillée : lampes du salon, un cycle de clignotement (celui du clip de démo), pas de soleil de midi.
4. Deux caméras fixes (plan large type ref salon, plan rapproché sur Apot) + un trajet à la manette / au tactile de 30 s.
5. Physique dans la tranche de test, puisque la physique fait partie du design : plusieurs corps rigides aux **masses réelles** du JSON (par exemple mug, bol de popcorn, sac à dos, boîte de pizza, jeu de société) — gravité, collisions, sommeil des corps, une saisie ou un lancer court. On vérifie que Unity respecte l'échelle (1 unité = 1 m) et les masses. Les passes plus poussées (canapé souple, ragdoll, etc.) restent au programme ; elles ne sont juste pas exigées de cette première tranche de mesure.

### Cibles de build et chemins de rendu

| Cible | Chemin |
|---|---|
| Steam / Deck | **URP**, palier `Apot_High` : Linux, Vulkan. Pas de HDRP (pas d'Android, donc exclu tant que le mobile fait partie des cibles). |
| Fold (Android) | **URP**, palier `Apot_Mobile` : Vulkan de préférence, OpenGL ES 3.1+ en repli seulement si un appareil l'exige. Textures ASTC. **Le même projet**, un autre niveau de qualité, les mêmes assets. |

On ne prépare pas de cible iOS au lancement.

### Métriques (les deux appareils)

Cible : **30 im/s tenues** (moyenne et 1 % bas ≥ 30, soit frame time ≤ 33,3 ms), pendant le trajet de 30 s **et** en plan fixe rapproché.

| Mesure | Comment |
|---|---|
| Images/s, frame time (moy., 1 % bas, max) | Frame Timing / Profiler (Unity), plus le journal CSV intégré prévu par l'architecture 03 §7. Enregistrement d'une passe de 30 s, et d'une passe de 10 min (stabilité). |
| Mémoire | Deck : RSS. Android : PSS (adb `dumpsys meminfo`). Pics au chargement et en cours de jeu. |
| Thermiques | Deck : température APU / limite de TDP si lisible (MangoHud ou Steam overlay). Fold : état thermique Android + éventuelle baisse d'horloge après 5 et 15 min. Les deux : le test continue assez longtemps pour voir le throttle. |
| Temps de chargement | Du splash à la première image jouable, 3 lancements froids. |
| Taille du build | Paquet Linux/Deck et APK/AAB Android, avec textures BC ou ASTC déjà cuites (pas le projet éditeur). |
| Fidélité d'import | Échelle (mètre étalon : une table de 1,20 m mesure 1,20 unité), axes, squelette, animation, matériaux PBR complets (`Apot/LitORM`), collisions. Journal d'erreurs d'import = pièce du dossier. |

Le Fold se mesure **deux fois** : écran de couverture et écran interne déplié. Un 30 im/s sur la couverture et 20 im/s à l'intérieur compte comme un échec de la cible « 30 partout », à noter clairement.

### Phases

**A — Gratuit, sur l'ordinateur de Bender (pas de GPU).** Pack d'export §4, rapport de validation (tris, UVs, unités, masses, 0 erreur au validateur). Scène Blender de contrôle à l'échelle. Aucune image/s ici.

**B — Import éditeur.** Bloqué tant qu'il n'y a pas de poste GPU (PC de JD, ou RunPod après devis et go, ou tentative Unity `-batchmode` sur le Deck). Critères : import sans erreur bloquante, échelle juste, rig animé, matériaux branchés, lumière de veillée posée, corps rigides aux bonnes masses.

**C — Cuisson des builds** (même contrainte de poste GPU). **Deux** paquets : Unity Deck (`Apot_High`) et Unity Android (`Apot_Mobile`).

**D — Gratuit, chez JD, sur le Deck et le Fold.** Il installe les deux builds, lance le parcours, on relève les métriques. Rien n'est publié. Un **échec persistant** des seuils déclenche un **devis RunPod pour profiler** (pas pour changer de moteur), à soumettre à JD.

**Décision de l'essai.** On retient les **valeurs de palier** (échelle de rendu, ombres, LOD, brume) qui (1) tiennent 30 im/s sur **les deux** appareils à un niveau où le salon reste lisible comme le grenier ultra-réaliste, (2) laissent une marge thermique. Si le Deck tient et le Fold rate, on note : il faudra un palier mobile plus agressif (LOD, textures, éclairage), pas retirer des pièces.

---

## 9. Avis Unreal vs Unity (historique, avant la décision du 29 nov.)

*Cette section est conservée telle que Bender l'a écrite le 28 nov. 2026, comme **historique**. Elle ne décide plus du moteur. La décision de JD suit, à la fin.*

### Ce que dit la vidéo

Rien de comparatif. Les deux (et Godot) sont « complètement gratuits ». Fab est recommandé pour ne pas tout modeler. L'auteur est un formateur Unreal qui vend un kit Unreal : son décor n'est pas un argument pour Unreal.

### Points honnêtes, au 28 nov. 2026

**Unreal Engine 5**

- Pour : éclairage et géométrie denses (Lumen, Nanite) sur PC/Steam, si la machine suit. Éditeur Linux officiel, déploiement listé pour Linux et Steam Deck. Licence de jeu : **gratuit jusqu'à 1 M$ de revenu brut vie du produit**, puis **5 %** au-delà (3,5 % si « Launch Everywhere with Epic ») ; ventes Epic Games Store exemptées. Pas de siège à payer pour un jeu sous ce régime. ([Licence UE](https://www.unrealengine.com/license), [EULA / Royalty Addendum](https://www.unrealengine.com/eula/unreal), [FAQ](https://www.unrealengine.com/en-US/faq))
- Contre : Lumen et Nanite **ne sont pas** le chemin mobile livrable (voir l'ancienne version de cette section). Steam+Android implique donc **deux chemins de rendu** chez Unreal (desktop vs mobile renderer), donc deux paliers de qualité à tenir sur les mêmes assets. Éditeur lourd : hors de l'ordinateur de Bender, mal à l'aise sur un Deck. Courbe d'apprentissage plus raide. La redevance 5 % n'arrive qu'après 1 M$, mais elle existe.

**Unity 6**

- Pour : **un** pipeline, **URP**, officiellement supporté sur Windows, Linux, Android, pas HDRP sur Android. Qualités Deck et Fold dans le même projet. Éditeur Linux officiel (Ubuntu 22.04/24.04). Personal **gratuit** tant que revenus + financements sur 12 mois ≤ **200 000 $** ; au-delà, Pro à **2 310 $/an/siège** (hausse du 12 janv. 2026). **Runtime Fee annulée** (12 sept. 2024) : pas de redevance d'exécution sur Unity 6 ni les versions antérieures, sous réserve d'être dans le bon palier et de payer le siège le cas échéant. ([Pricing updates](https://unity.com/products/pricing-updates), [annulation Runtime Fee](https://unity.com/blog/unity-is-canceling-the-runtime-fee), [Editor Software Terms](https://unity.com/legal/editor-terms-of-service/software), [système requis Unity 6.3](https://docs.unity.com/en-us/engine/6000.3/manual/get-started/install-and-upgrade/getting-started-installing-unity/system-requirements)) Support Steam / Linux / Deck : longtemps laissé au développeur + Proton ; annonce GDC 2026 d'un support plus officiel et d'un runtime Linux natif (à traiter comme une direction, pas encore comme une garantie de perf).
- Contre : URP n'égalera pas Lumen+Nanite sur un PC puissant. HDRP donnerait un meilleur palier Steam mais **n'est pas supporté sur Android**, donc on l'écarte tant que le mobile fait partie des cibles : on garde un pipeline unique, avec un niveau de qualité par plateforme. Historique de licence mouvementé (même si le Runtime Fee est bien annulé). Havok Physics n'est plus inclus dans Pro à partir de Unity 6.3 ; la physique intégrée suffit pour la tranche de test à corps rigides, les passes plus poussées restent au design.

**Mobile, le point qui pèse le plus maintenant.** JD a choisi Steam **et** le téléphone. Dans les deux moteurs, l'ultra-réalisme sur un Fold ne se promet pas avec Lumen/Nanite : ces techniques ne sont pas un chemin mobile livrable aujourd'hui. Il faut un **niveau de qualité par plateforme**, pas une coupe du design : les mêmes pièces, les mêmes assets, le même objectif visuel, avec des LOD, une compression (ASTC / BC) et une méthode d'éclairage adaptés au Deck et au Fold, pour que le grenier reste lisible comme ultra-réaliste à 30 im/s sur les deux.

### Recommandation préalable de Bender (28 nov., historique)

Bender recommandait de **partir du test avec Unity 6 + URP comme favori à battre**, et de ne figer le choix qu'après la phase D. Raisons : le jeu doit sortir sur Steam et sur un Android pliable ; URP est le seul des deux piles visées qui soit officiellement prévu pour ces deux cibles à la fois, dans **un** projet, avec un niveau de qualité par appareil ; Unreal impose un renderer mobile distinct de Lumen/Nanite précisément sur la cible où le budget de perf est le plus dur ; les deux licences sont gratuites à notre échelle actuelle, donc ce n'est pas ça qui tranche.

Il aurait changé d'avis si le test montrait qu'URP rate le plancher visuel convenu sur le Deck, **ou** qu'Unreal en renderer mobile tient 30 im/s sur le Fold à un palier encore lisible comme le grenier, avec un temps d'import comparable.

### Décision de JD (29 nov. 2026, 01:52)

**Unity 6 + URP**, le même rendu sur Steam Deck et Fold, **HDRP exclu**, après lecture de la planche D10 de Bender. Q39 est clos. L'essai du §8 est une **validation de performance**, plus un choix de moteur. Un GPU (celui de JD, ou une location RunPod sur devis et go) peut encore servir à cuire les lumières ou à profiler, pas à rouvrir Unreal, sauf échec durable et nouvelle décision de JD.

---

## 10. Pour Apot / JD, en une page

- Images : storyboard + miniatures récupérés, chemins en §1. Pas la vidéo complète.
- Fin de la transcription : « find your smallest project, and finish it. »
- Titres français des pièges 1, 4 et 5 lus à l'écran ; 2 et 3 non capturés.
- Draft : `docs/plan/pipeline-3d.md`.
- Export à ajouter avant le test : FBX + PNG sources + UCX + LOD, en plus des GLB déjà là. La scène de test est une tranche salon + rig + corps rigides, pas une coupe : les trois pièces, l'ultra-réalisme et la physique restent au design.
- Test 30 im/s : **Deck et Fold** (couverture + écran interne). Mon ordinateur ne mesure pas la perf. Cuisson des builds = poste GPU ou devis Runpod + go de JD.
- **Moteur (JD, 29 nov., 01:52)** : **Unity 6 + URP**, même rendu Deck et Fold, HDRP exclu. L'essai à 30 im/s sur Deck et Fold **valide la performance**, il ne choisit plus le moteur. L'avis préalable de Bender (Unity comme favori à battre) et le comparatif Unreal sont au §9, comme historique.
