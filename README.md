# Apot vivante (tamagotchi-app)

> **Feuille de route jusqu'à la v1 aboutie : [`docs/plan/ROADMAP_V1.md`](docs/plan/ROADMAP_V1.md)** (état au 28 déc. 2026, jalons, critères d'acceptation, décisions encore ouvertes).

Tamagotchi 3D agentique d'**Apot**, une petite alien qui apprend la Terre depuis le grenier de Lou. **Moteur : Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard (JD, t652u, 7 déc. 2026 ; remplace HDRP 17.3 de t623u, 6 déc.). Motif : HDRP ne prend en charge ni Android ni WebGL. Flutter est abandonné depuis le 28 nov. 2026. Le projet Unity est en **Unity 6.3 LTS** (`6000.3.29f1`).

Ce dépôt est l'ancien tamagotchi **E\*NKI**, repris pour Apot (décision JD, 28 nov. 2026). Son code et ses docs sont conservés comme archive et référence ; la charte ECOS/ENKI ne s'applique pas à Apot. Détail : [`docs/design/heritage-enki.md`](docs/design/heritage-enki.md).

## Où on en est (28 déc. 2026)

**Ordre de priorité maître (JD, 19 déc. 2026)** :

1. **Map 3D du grenier** : **`v39` validé** par JD (20 déc. 2026) et exporté pour Unity. Le polish des ombres et des contrastes est différé à la passe finale.
2. **Avatar 3D d'Apot** : dépôt frère [`eNudimmud/APOT-AVATAR`](https://github.com/eNudimmud/APOT-AVATAR). `v1` validée par JD le 20 déc. 2026, puis **`v1.2`** : 49 os, 48 BlendShapes, capuche levée double-face (`_Cull = 0`) et capuche baissée. Les 4 premiers clips **`animations_v1`** existent (`Apot_Idle_Breathing`, `Apot_Walk_InPlace`, `Apot_Sit_Idle`, `Apot_LookAround_Curious`). `apot_v9` (371 900 triangles, sans rig complet ni formes de visage) est l'ancienne référence, conservée dans ce dépôt frère.
3. **Moteur Unity 6.3 LTS URP et gameplay** : projet **`ApotGrenier_URP`** sur le volume RunPod `m90ijbjozo`. **Look-Dev v5 validé provisoirement**. Vie autonome v1 intégrée le 27 déc. 2026 : NavMesh avec 13 spots en `PathComplete`, **40/40 tests EditMode**. **En cours**, avec deux correctifs identifiés : aligner le rig des 4 FBX de clips pour que `Copy From Other Avatar` soit accepté, et recaler le spot `Sit_FloorCushion` (puis capture en PlayMode). Les scripts C# sont versionnés dans [`unity/`](unity/README.md).
4. **Stream** : [`eNudimmud/Apot-Stream`](https://github.com/eNudimmud/Apot-Stream), après les trois piliers du Tamagotchi.

**Travail et tests** : JD travaille depuis son smartphone Fold ; Unity tourne sur le GPU cloud RunPod. Aucun passage RunPod sans son go (coût).

**Cadre qui reste valable :**

- **Méthode** : conseils d'une vidéo de développement de jeux, appliqués à la façon de construire, jamais au design ([plan v0.6.2](docs/plan/plan-de-developpement.md)), avec la méthode de session du deuxième tuto (plan §2 bis).
- **Plateformes** : Steam et mobile (Android seulement au lancement, pas d'iOS), sortie simultanée ; Epic Games Store en repli PC si Steam refuse le wallet.
- **Météo** : validée (JD, 28 nov., 22:49). MET Norway Locationforecast via notre proxy ; Lune et Soleil calculés localement (Astronomy Engine, MIT) ; le joueur choisit une ville (pas de GPS) ; repli hors ligne simulé. L'hébergement du proxy reste à trancher.
- **Décisions fermes du brainstorm** ([détail](docs/plan/decisions_brainstorm.md)) : pas de motion matching ; brouillard : fausses brumes partout au lancement, dépôt MIT C17 en option au palier haut si la mesure le permet ; porteurs diégétiques et couche explicite minimale (paiement, permissions mémoire, légal, réglages, sous-titres) ; LLM mixte ; 12 manques comblés en interne.
- **Wallet** (JD, 29 nov.) : le porteur reste **la capsule de voyage** ; le wallet n'est pas découvert au début. Idée de JD : une **mission d'infiltration** pour récupérer le module dans la capsule gardée par des enquêteurs. Écrite comme [proposition non validée](docs/design/proposition-mission-capsule-infiltration.md).
- **Specs d'architecture** (29 nov., cadre URP) : [météo, Lune et Soleil](docs/architecture/01-meteo-lune-soleil.md) ; [couche diégétique sans HUD](docs/architecture/02-couche-diegetique-sans-hud.md) ; [squelette du projet et import Blender](docs/architecture/03-squelette-projet-unity.md) ; [comportement d'Apot, dialogue 0 à 5, mémoire et permissions](docs/architecture/04-comportement-apot-llm-memoire.md). Chacune a ses critères d'acceptation. Elles datent d'avant le projet Unity : leurs mentions « rien n'est construit » et `apot_v9` sont historiques.
- **Encore à JD** : voir [ROADMAP_V1 §4](docs/plan/ROADMAP_V1.md#4-décisions-encore-ouvertes-pour-jd).

## Directive GLOBAL LIVE (déc. 2026)

[`docs/production/GLOBAL_LIVE_DIRECTIVE.md`](docs/production/GLOBAL_LIVE_DIRECTIVE.md) : live mondial multi-plateforme. L'app et le live sont des expériences séparées (JD, t623u). Ici : [pointeur vers le moteur cœur du live](docs/architecture/core-engine.md) et [audit de l'existant](docs/implementation/live-audit-2026-12.md). Moteur cœur du live, connecteurs, plateformes, diffusion, clips et roadmap : dépôt privé `eNudimmud/Apot-Stream` (`docs/architecture/core-engine.md`, `docs/production/platform-map-2026-12.md`, `docs/architecture/global-live-architecture.md`, `docs/production/live-roadmap.md`).

## Structure

| Chemin | Contenu |
|---|---|
| `docs/plan/ROADMAP_V1.md` | **Feuille de route vers la v1 aboutie** (28 déc. 2026) |
| `docs/design/` | Design Apot : [spec produit et jeu](docs/design/apot-tamagotchi-design.md), [10 premières minutes](docs/design/apot-first-10-minutes.md), [héritage ENKI](docs/design/heritage-enki.md), image de référence (`refs/`) |
| `docs/architecture/` | [Specs d'implémentation](docs/architecture/README.md) (brouillons du 29 nov., cadre **Unity 6 + URP**, deux paliers) : météo, couche diégétique, squelette du projet, comportement d'Apot. Le moteur cœur du live est dans `Apot-Stream`. |
| `docs/plan/` | [Plan de développement](docs/plan/plan-de-developpement.md) (v0.6.2) : méthode et jalons J0 à J5, [backlog J1](docs/plan/backlog-j1.md), [trous de spec](docs/plan/trous-de-spec.md), [décisions du brainstorm](docs/plan/decisions_brainstorm.md), [pipeline 3D de Bender](docs/plan/pipeline-3d.md), [banques d'assets](docs/plan/banques-d-assets.md), transcription de la vidéo |
| `docs/design/grenier/` | Le grenier de Lou par Bender : plan à 3 pièces, échelle humaine, physique, canapé, ouvrants, rendus ([index](docs/design/grenier/README.md)) |
| `grenier/blender/` | Scripts Blender du grenier ([README](grenier/blender/README.md)). Pas de `.blend` dans git |
| `unity/` | Scripts C# de la vie autonome v1 ([README](unity/README.md)). Le projet Unity complet `ApotGrenier_URP` vit sur le volume RunPod |
| `backend/` | Backend ENKI (Python sans dépendance), gardé comme référence de comportement et possible runtime/API du jeu |
| `docs/archive/enki/` | Docs ENKI archivées (product doc, schéma, API, ECOS) |
| `.github/workflows/` | `backend-tests.yml` (tests du backend) |

## Lancer les tests du backend

```
cd backend
python3 moteur.py --selftest      # 20 tests du moteur
python3 tests/test_server.py      # 11 tests d'intégration HTTP
```

Aucune dépendance à installer (Python 3.8+).

## Questions ouvertes

- ~~**Moteur** (Q39)~~ **Résolu (révisé t652u, 7 déc.)** : Unity 6 + **URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard, même pipeline pour l'app et le live (expériences séparées, t623u).
- Encore à JD : hébergement du proxy météo, contact public MET, points J1 de [`trous-de-spec.md`](docs/plan/trous-de-spec.md), points ouverts de la mission de la capsule, seuil Unity Personal et politiques crypto des boutiques (voir le [plan §10](docs/plan/plan-de-developpement.md) et les [décisions du brainstorm](docs/plan/decisions_brainstorm.md)).
- Autres questions ouvertes : spec §13 et [`heritage-enki.md`](docs/design/heritage-enki.md) §5.
