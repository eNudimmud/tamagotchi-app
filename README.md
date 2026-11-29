# Apot vivante (tamagotchi-app)

Tamagotchi 3D agentique d'**Apot**, une petite alien qui apprend la Terre depuis le grenier de Lou. Le dépôt est **en phase de design** : la spec, le plan et la physique du grenier sont écrits, le client Apot n'est pas commencé. **Moteur : Unity 6 + URP** (JD, 29 nov. 2026, 01:52) ; Flutter est abandonné depuis le 28 nov. 2026.

Ce dépôt est l'ancien tamagotchi **E\*NKI**, repris pour Apot (décision JD, 28 nov. 2026). Son code et ses docs sont conservés comme archive et référence ; la charte ECOS/ENKI ne s'applique pas à Apot. Détail : [`docs/design/heritage-enki.md`](docs/design/heritage-enki.md).

## Où on en est

- **Méthode** : conseils d'une vidéo de développement de jeux, appliqués à la façon de construire, jamais au design ([plan v0.6](docs/plan/plan-de-developpement.md)).
- **Moteur** : **Unity 6 + URP** (JD, 29 nov. 2026, 01:52, après la planche D10 de Bender). Même rendu sur Steam Deck et Fold. HDRP exclu. Q39 est clos. L'essai Deck/Fold devient une validation de performance, plus un choix de moteur.
- **Plateformes** : Steam et mobile (Android seulement au lancement, pas d'iOS), sortie simultanée ; Epic Games Store en repli PC si Steam refuse le wallet.
- **Météo** : validée (JD, 28 nov., 22:49). MET Norway Locationforecast via notre proxy ; Lune et Soleil calculés localement (Astronomy Engine, MIT) ; le joueur choisit une ville (pas de GPS) ; repli hors ligne simulé. L'hébergement du proxy reste à trancher.
- **Décisions fermes du brainstorm** ([détail](docs/plan/decisions_brainstorm.md)) : pas de motion matching ; brouillard à deux niveaux (dépôt MIT C17 au palier haut, fausses brumes sur mobile) ; porteurs diégétiques et couche explicite minimale (paiement, permissions mémoire, légal, réglages, sous-titres) ; LLM mixte ; 12 manques comblés en interne.
- **Encore à JD** : `apot_v9` (371 900 triangles contre 25 000, os de capuche, de cordon et d'œil et formes de visage, hauteur 0,6 m ou 0,89 m) ; l'objet porteur du wallet (la capsule reste dans la forêt) ; l'hébergement du proxy ; le seuil Unity Personal face aux fonds liés à $APOT ; les politiques crypto des boutiques.
- **Étape en cours** : finir le salon du grenier avec Bender (lumière de nuit, charpente, objets pour un salon chargé et vivant), avant la vitrine J0.

## Structure

| Chemin | Contenu |
|---|---|
| `docs/design/` | Design Apot : [spec produit et jeu](docs/design/apot-tamagotchi-design.md), [10 premières minutes](docs/design/apot-first-10-minutes.md), [héritage ENKI](docs/design/heritage-enki.md), image de référence (`refs/`) |
| `docs/plan/` | [Plan de développement](docs/plan/plan-de-developpement.md) (v0.6) : méthode et feuille de route (jalons J0 à J5, étape en cours : le salon d'abord), [décisions du brainstorm](docs/plan/decisions_brainstorm.md), [pipeline 3D de Bender](docs/plan/pipeline-3d.md), [banques d'assets](docs/plan/banques-d-assets.md), transcription de la vidéo |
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

- ~~**Moteur** (Q39)~~ **Résolu** : Unity 6 + URP, même rendu Deck et Fold, HDRP exclu.
- Encore à JD : `apot_v9`, objet porteur du wallet, hébergement du proxy météo, seuil Unity Personal et politiques crypto des boutiques (voir le [plan §10](docs/plan/plan-de-developpement.md) et les [décisions du brainstorm](docs/plan/decisions_brainstorm.md)).
- Autres questions ouvertes : spec §13 et [`heritage-enki.md`](docs/design/heritage-enki.md) §5.
