# Apot vivante (tamagotchi-app)

Tamagotchi 3D agentique d'**Apot**, une petite alien qui apprend la Terre depuis le grenier de Lou. Le dépôt est **en phase de design** : la spec, le plan et la physique du grenier sont écrits, le client Apot n'est pas commencé. **Moteur : Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard (JD, t652u, 7 déc. 2026 ; remplace HDRP 17.3 de t623u, 6 déc.). Motif : HDRP ne prend en charge ni Android ni WebGL. Flutter est abandonné depuis le 28 nov. 2026.

Ce dépôt est l'ancien tamagotchi **E\*NKI**, repris pour Apot (décision JD, 28 nov. 2026). Son code et ses docs sont conservés comme archive et référence ; la charte ECOS/ENKI ne s'applique pas à Apot. Détail : [`docs/design/heritage-enki.md`](docs/design/heritage-enki.md).

## Où on en est

- **Méthode** : conseils d'une vidéo de développement de jeux, appliqués à la façon de construire, jamais au design ([plan v0.6.2](docs/plan/plan-de-developpement.md)), avec la méthode de session du deuxième tuto (plan §2 bis).
- **Moteur** : **Unity 6 + URP**, un projet, deux paliers (PC haut : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+ ; mobile : Android, Fold), éventuellement le web plus tard (JD, t652u, 7 déc. 2026). Remplace HDRP 17.3 (t623u, 6 déc.). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Q39 reste clos. L'essai Deck/Fold reste une validation de performance.
- **Plateformes** : Steam et mobile (Android seulement au lancement, pas d'iOS), sortie simultanée ; Epic Games Store en repli PC si Steam refuse le wallet.
- **Météo** : validée (JD, 28 nov., 22:49). MET Norway Locationforecast via notre proxy ; Lune et Soleil calculés localement (Astronomy Engine, MIT) ; le joueur choisit une ville (pas de GPS) ; repli hors ligne simulé. L'hébergement du proxy reste à trancher.
- **Décisions fermes du brainstorm** ([détail](docs/plan/decisions_brainstorm.md)) : pas de motion matching ; brouillard : fausses brumes partout au lancement, dépôt MIT C17 en option au palier haut si la mesure le permet ; porteurs diégétiques et couche explicite minimale (paiement, permissions mémoire, légal, réglages, sous-titres) ; LLM mixte ; 12 manques comblés en interne.
- **Apot (`apot_v9`)** (JD, 29 nov.) : c'est **la bonne version** d'Apot, dans le dépôt **privé** `eNudimmud/APOT-AVATAR` (`models/`, Git LFS, commit `1bb7fee`). Elle est **inachevée** : ses 371 900 triangles, l'absence d'os de capuche, de cordon et d'œil, l'absence de formes de visage et sa hauteur de 0,89 m sont du **travail en cours**, pas des décisions à prendre maintenant.
- **Wallet** (JD, 29 nov.) : le porteur reste **la capsule de voyage** ; le wallet n'est pas découvert au début. Idée de JD : une **mission d'infiltration** pour récupérer le module dans la capsule gardée par des enquêteurs. Écrite comme [proposition non validée](docs/design/proposition-mission-capsule-infiltration.md).
- **Specs d'architecture** (29 nov., cadre URP, de nouveau d'actualité depuis t652u ; rien de construit dans ces specs) : [météo, Lune et Soleil](docs/architecture/01-meteo-lune-soleil.md) ; [couche diégétique sans HUD](docs/architecture/02-couche-diegetique-sans-hud.md) ; [squelette du projet, import Blender et essai Deck/Fold](docs/architecture/03-squelette-projet-unity.md) ; [comportement d'Apot, dialogue 0 à 5, mémoire et permissions](docs/architecture/04-comportement-apot-llm-memoire.md). Chacune a ses critères d'acceptation.
- **Encore à JD** : l'hébergement du proxy météo et un contact public pour le `User-Agent` MET ; le seuil Unity Personal face aux fonds liés à $APOT ; les politiques crypto des boutiques ; les points ouverts de la mission de la capsule ; le modèle exact du Deck et du Fold pour l'essai de performance. Les questions encore ouvertes (hauteur, grenier, ECG, dépôt privé, version d'Unity, mission « Pièces de la capsule ») sont dans le [plan §11](docs/plan/plan-de-developpement.md).
- **Nuit du 29 au 30 nov. 2026** : ligne de travail jusqu'à environ 9 h, avec Bender, sans attendre JD ([`ligne-nuit-2026-11-29.md`](docs/plan/ligne-nuit-2026-11-29.md)) ; Grok noté comme option à évaluer pour les couches cloud 4 et 5, pas décidé ([architecture 04, §10](docs/architecture/04-comportement-apot-llm-memoire.md)).
- **Étape en cours** : finir le salon du grenier avec Bender (lumière de nuit, charpente, objets pour un salon chargé et vivant), avant la vitrine J0.

## Directive GLOBAL LIVE (déc. 2026)

[`docs/production/GLOBAL_LIVE_DIRECTIVE.md`](docs/production/GLOBAL_LIVE_DIRECTIVE.md) : live mondial multi-plateforme. L'app et le live sont des expériences séparées (JD, t623u). Ici : [pointeur vers le moteur cœur du live](docs/architecture/core-engine.md) et [audit de l'existant](docs/implementation/live-audit-2026-12.md). Moteur cœur du live, connecteurs, plateformes, diffusion, clips et roadmap : dépôt privé `eNudimmud/Apot-Stream` (`docs/architecture/core-engine.md`, `docs/production/platform-map-2026-12.md`, `docs/architecture/global-live-architecture.md`, `docs/production/live-roadmap.md`).

## Structure

| Chemin | Contenu |
|---|---|
| `docs/design/` | Design Apot : [spec produit et jeu](docs/design/apot-tamagotchi-design.md), [10 premières minutes](docs/design/apot-first-10-minutes.md), [héritage ENKI](docs/design/heritage-enki.md), image de référence (`refs/`) |
| `docs/architecture/` | [Specs d'implémentation](docs/architecture/README.md) (brouillons du 29 nov., cadre **Unity 6 + URP**, deux paliers) : météo, couche diégétique, squelette du projet, comportement d'Apot. Le moteur cœur du live est dans `Apot-Stream`. |
| `docs/plan/` | [Plan de développement](docs/plan/plan-de-developpement.md) (v0.6.2) : méthode et feuille de route (jalons J0 à J5, étape en cours : le salon d'abord), [décisions du brainstorm](docs/plan/decisions_brainstorm.md), [pipeline 3D de Bender](docs/plan/pipeline-3d.md), [banques d'assets](docs/plan/banques-d-assets.md), transcription de la vidéo |
| `docs/design/grenier/` | Le grenier de Lou par Bender : plan à 3 pièces, échelle humaine, physique, canapé, ouvrants, rendus ([index](docs/design/grenier/README.md)) |
| `grenier/blender/` | Scripts Blender du grenier ([README](grenier/blender/README.md)). Pas de `.blend` dans git |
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

- ~~**Moteur** (Q39)~~ **Résolu (révisé t652u, 7 déc.)** : Unity 6 + **URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard, même pipeline pour l'app et le live (expériences séparées, t623u). L'essai Deck/Fold reste une validation de performance.
- Encore à JD : hébergement du proxy météo, contact public MET, points ouverts de la mission de la capsule, seuil Unity Personal et politiques crypto des boutiques (`apot_v9` et le porteur du wallet sont clarifiés le 29 nov. ; voir le [plan §10](docs/plan/plan-de-developpement.md) et les [décisions du brainstorm](docs/plan/decisions_brainstorm.md)).
- Autres questions ouvertes : spec §13 et [`heritage-enki.md`](docs/design/heritage-enki.md) §5.
