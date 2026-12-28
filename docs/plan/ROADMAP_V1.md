# Feuille de route vers la v1 aboutie d'Apot vivante

*28 déc. 2026 (Europe/Zurich). Synthèse de l'état réel et du chemin jusqu'à une v1 aboutie. Ce document **ne change pas le design** : il range l'ordre de construction et dit ce qui est fait, en cours ou à faire. Les specs restent la référence : [design](../design/apot-tamagotchi-design.md), [10 premières minutes](../design/apot-first-10-minutes.md), [architecture](../architecture/README.md), [plan de développement](plan-de-developpement.md) (méthode, jalons J0 à J5).*

**Ordre de priorité maître (JD, 19 déc. 2026)** : 1. map 3D du grenier → 2. avatar 3D d'Apot → 3. moteur Unity 6 URP et gameplay → 4. stream, seulement après les trois piliers du Tamagotchi.

---

## 1. Où on en est (28 déc. 2026)

| Pilier | État | Preuve |
|---|---|---|
| 1. Grenier 3D | **Fait** : `v39` validé par JD (20 déc. 2026), export FBX Unity par zone + colliders | scène finale `grenier_v39_salon_fix.blend` (hors git) |
| 2. Avatar 3D | **Fait** pour le mesh, le rig et les 48 BlendShapes : `v1` validée par JD le 20 déc. 2026, puis `v1.2` (correctif capuche) ; **en cours** pour l'alignement du rig des 4 clips `animations_v1` | dépôt frère [`eNudimmud/APOT-AVATAR`](https://github.com/eNudimmud/APOT-AVATAR) (contient `v1` ; `v1.2` et `animations_v1` pas encore publiés dans ce dépôt au 28 déc.) |
| 3. Moteur et gameplay | **En cours** : projet `ApotGrenier_URP` en **Unity 6.3 LTS** (`6000.3.29f1`) URP ; Look-Dev v5 validé provisoirement ; vie autonome v1 intégrée le 27 déc. 2026 | journaux et captures : Look-Dev v5 (28/28 tests EditMode), vie autonome v1 (40/40 tests EditMode) |
| 4. Stream | **Après** le Tamagotchi | [`eNudimmud/Apot-Stream`](https://github.com/eNudimmud/Apot-Stream) |

Scripts C# de la vie autonome v1 versionnés ici : [`unity/`](../../unity/README.md).

---

## 2. Définition de la v1 aboutie

### Dans la v1

- **Lieu** : le grenier de Lou en 3D (`v39`), salon, cuisine, salle de bain et palier, avec sa lumière finale URP.
- **Apot** : l'avatar `v1.2` (49 os, 48 BlendShapes, capuche levée et baissée), animé par des clips retargetés correctement, émotions faciales en temps réel.
- **Vie autonome** : Apot vit seule dans le grenier (routines, déplacements NavMesh, spots), sans HUD ; l'information passe par le monde (corps d'Apot, lumières, sons), conformément à la [couche diégétique](../architecture/02-couche-diegetique-sans-hud.md).
- **Les 10 premières minutes** (tranche verticale J1) : intro du crash en clips, arrivée, exploration, premières interactions, mémoire locale, premier apprentissage.
- **Boucle Tamagotchi** : besoins, rythme jour-nuit, dialogue LLM mixte avec repli, mémoire avec permissions, sons et voix naturelles (pas de voix robotique).
- **Monde réel** : météo réelle MET Norway via notre proxy, Lune et Soleil calculés localement, ville choisie par le joueur, repli simulé hors ligne ([architecture 01](../architecture/01-meteo-lune-soleil.md)).
- **Finition** : sauvegarde et reprise, réglages, accessibilité, deux paliers de qualité **PC haut / Android Fold**, builds installables testés par des personnes extérieures.

### Reporté après la v1 (v1.1 et suivantes, rien n'est retiré du design)

- Le **stream** et le live (`Apot-Stream`), priorité 4.
- Le **wallet** et la mission de la capsule (proposition non validée), les paiements, Apot+, Stripe.
- Les **synapses** et connexions d'agent (stades 4 et 5), l'économie complète.
- **iOS**, le web, Breakpoint, le déménagement vers un lieu de vie dédié, le contenu des jours suivants au-delà de la boucle v1.

La frontière exacte entre « boucle v1 » et « v1.1 » pour les missions, boîtes à signal et comptes dépend des décisions ouvertes du §4 ; elle sera figée quand JD les aura tranchées.

---

## 3. Jalons jusqu'à la v1

### Étape 1 — Grenier 3D `v39` · **Fait**

- **Fait** : grenier `v39` validé par JD, exporté pour Unity, importé dans `ApotGrenier_URP`.
- **Différé** : le polish des ombres et des contrastes passe en passe finale (étape 6).
- **Acceptation** : la scène `Grenier_v39_URP` s'ouvre dans Unity 6.3 LTS sans asset manquant ; les trois pièces et le palier sont présents. ✔

### Étape 2 — Avatar 3D `v1.2` + `animations_v1` · **Fait** (mesh, rig, BlendShapes) / **En cours** (clips)

- **Fait** : `v1.2`, 49 os, 48 BlendShapes, capuche levée double-face (`_Cull = 0`), capuche baissée ; 4 premiers clips `animations_v1` : `Apot_Idle_Breathing`, `Apot_Walk_InPlace`, `Apot_Sit_Idle`, `Apot_LookAround_Curious`.
- **En cours** : aligner la hiérarchie du rig des 4 FBX de clips sur celle de `v1.2`, pour que Unity accepte `Copy From Other Avatar` (le 27 déc., les 4 FBX ont été refusés : « copied avatar rig mismatch »).
- **À faire** : animations complémentaires de la liste MVP (spec §10.5) nécessaires aux étapes 4 et 5.
- **Acceptation** : les 4 FBX s'importent en `Copy From Other Avatar` depuis l'avatar de `v1.2` ; chaque clip joué sur `v1.2` montre la pose attendue (assis réellement assis, regard qui balaie, marche avec pas alternés).

### Étape 3 — Socle Unity 6.3 LTS URP + vie autonome v1 · **En cours**

- **Fait** (27 déc. 2026) : Look-Dev v5 ; type d'agent NavMesh « Apot » (rayon 0,22 m, hauteur 1 m) ; NavMesh baké ; obstacles sur 10/10 proxies de meubles ; **13/13 spots** atteignables en `PathComplete` (cuisine et miroir de la salle de bain compris) ; **40/40 tests EditMode** ; sur la capture `Idle`, plus de T-pose, bras relâchés, pieds au sol.
- **Reste à faire** :
  1. retargeting des 4 clips (étape 2) ;
  2. recaler le spot `Sit_FloorCushion` sur le coussin de sol (sur la capture `Sit`, le coussin est derrière elle, à droite) ;
  3. revoir les poses `Sit`, `LookAround` et `Walk`, qui restent presque droites sur les captures (pieds légèrement sous le parquet sur `Sit`) ;
  4. faire tourner la **boucle complète en PlayMode** et la capturer (les captures du 27 déc. sont des poses échantillonnées en mode édition).
- **Acceptation** : en PlayMode, Apot enchaîne seule idle, marche, inspection, assise sur le coussin et regard, sans T-pose ni traversée de meuble ; captures PlayMode de chaque état ; 40/40 tests EditMode toujours verts. Tout passage sur RunPod attend le go de JD (coût).

### Étape 4 — Tranche verticale jouable J1 · **À faire**

Les 10 premières minutes : intro du crash en clips, premières interactions diégétiques sans HUD, mémoire locale, premier apprentissage, météo réelle MET Norway + Lune/Soleil. Contenu détaillé : [backlog J1](backlog-j1.md) (écrit le 29 nov., statuts à recaler).

- **Acceptation** (plan §3, backlog J1 §3) : une personne extérieure joue les 10 minutes sans aide ; 3 testeurs en silence, abandons notés ; 30 min sans plantage ; build installable qui se lance chez le testeur ; budget de performance tenu sur les paliers PC et Android Fold.
- **Dépend de** : l'étape 3 finie, et les points J1 encore ouverts (§4).

### Étape 5 — Boucle Tamagotchi complète v1 (J2/J3) · **À faire**

- Besoins et rythme jour-nuit ; dialogue LLM mixte (scripté, choix, pré-généré, modèles) avec repli ; mémoire avec permissions ; émotions faciales par les 48 BlendShapes en temps réel ; sons et voix naturelles.
- **Acceptation** (plan §3, J2) : plusieurs jours de jeu sans rappel ; coût IA par joueur mesuré ; tout fonctionne quand l'IA est en pause. Aucun appel payant (serveur, IA) sans go de JD.

### Étape 6 — Polish visuel URP final + packaging et derniers 10 % (J4) · **À faire**

- Ombres, contrastes et détails au niveau des références ; deux paliers PC haut / Android Fold ; sauvegardes, réglages, accessibilité ; tests utilisateurs.
- **Acceptation** (plan §3, J4) : sur chaque plateforme, une personne extérieure installe et joue 1 h sans aide.

### Étape 7 — Sortie et suivi (J5) · **À faire**

- Page Steam / Android, revues des stores, suivi des retours. **Aucun déploiement, aucune publication, aucune dépense sans le go de JD.**
- Le stream reste séparé : [`eNudimmud/Apot-Stream`](https://github.com/eNudimmud/Apot-Stream).

---

## 4. Décisions encore ouvertes pour JD

Uniquement ce qui reste réellement à trancher :

1. **Météo** : hébergement du proxy MET Norway et contact public pour le `User-Agent` MET (plan §10, point 2bis).
2. **Points J1 non tranchés** de [`trous-de-spec.md`](trous-de-spec.md) : place de la mission « Cache-toi des enquêteurs » dans J1 ; scène 14 sur banque, faux serveur ou vrai modèle ; tirage de la première boîte côté serveur ou local ; délai de repli 2 s ou 6 s ; sens de « premier mot appris » ; sauvegarde locale ou compte. S'y ajoutent deux alignements de texte (questions 7 et 8).
3. **Mission de la capsule et wallet** : la [proposition d'infiltration](../design/proposition-mission-capsule-infiltration.md) n'est pas validée ; « Pièces de la capsule » (plan §11, question 6).
4. **Stores et licence** : politiques crypto des boutiques (Steam, Epic, Google Play) et seuil Unity Personal face aux fonds liés à $APOT (plan §10, point 8).
