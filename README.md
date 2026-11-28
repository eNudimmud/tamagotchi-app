# Apot vivante (tamagotchi-app)

Tamagotchi 3D agentique d'**Apot**, une petite alien qui apprend la Terre depuis le grenier de Lou. Le dépôt est **en phase de design** : la spec, le plan et la physique du grenier sont écrits, le client Apot n'est pas commencé. **Moteur : natif, Unreal Engine ou Unity** (choix ouvert) ; Flutter est abandonné depuis le 28 nov. 2026.

Ce dépôt est l'ancien tamagotchi **E\*NKI**, repris pour Apot (décision JD, 28 nov. 2026). Son code et ses docs sont conservés comme archive et référence ; la charte ECOS/ENKI ne s'applique pas à Apot. Détail : [`docs/design/heritage-enki.md`](docs/design/heritage-enki.md).

## Où on en est

- **Méthode** : conseils d'une vidéo de développement de jeux, appliqués à la façon de construire, jamais au design ([plan](docs/plan/plan-de-developpement.md)).
- **Plateformes** : Steam et mobile, sortie simultanée ; Epic Games Store en repli PC si Steam refuse le wallet.
- **Étape en cours** : finir le salon du grenier avec Bender (lumière de nuit, charpente, objets pour un salon chargé et vivant), avant la vitrine J0.

## Structure

| Chemin | Contenu |
|---|---|
| `docs/design/` | Design Apot : [spec produit et jeu](docs/design/apot-tamagotchi-design.md), [10 premières minutes](docs/design/apot-first-10-minutes.md), [héritage ENKI](docs/design/heritage-enki.md), image de référence (`refs/`) |
| `docs/plan/` | [Plan de développement](docs/plan/plan-de-developpement.md) : méthode et feuille de route (jalons J0 à J5, étape en cours : le salon d'abord), [pipeline 3D de Bender](docs/plan/pipeline-3d.md), [banques d'assets](docs/plan/banques-d-assets.md), transcription de la vidéo |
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

- **Moteur** (Q39 de la spec) : Unreal Engine ou Unity ? À trancher avec Bender.
- Autres questions ouvertes : spec §13 et [`heritage-enki.md`](docs/design/heritage-enki.md) §5.
