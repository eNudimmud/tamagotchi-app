# Apot vivante (tamagotchi-app)

Tamagotchi 3D agentique d'**Apot**, une petite alien qui apprend la Terre depuis le grenier de Lou,. Le dépôt est **en phase de design** : la spec, le plan et la physique du grenier sont écrits, le client Apot n'est pas commencé.

Ce dépôt est l'ancien tamagotchi **E\*NKI**, repris pour Apot (décision JD, 28 nov. 2026). Son code et ses docs sont conservés comme archive et référence ; la charte ECOS/ENKI ne s'applique pas à Apot. Détail : [`docs/design/heritage-enki.md`](docs/design/heritage-enki.md).

## Structure

| Chemin | Contenu |
|---|---|
| `docs/design/` | Design Apot : [spec produit et jeu](docs/design/apot-tamagotchi-design.md), [10 premières minutes](docs/design/apot-first-10-minutes.md), [héritage ENKI](docs/design/heritage-enki.md), image de référence (`refs/`) |
| `docs/design/grenier/` | Le grenier de Lou par Bender : plan à 3 pièces, échelle humaine, physique, canapé, ouvrants, rendus ([index](docs/design/grenier/README.md)) |
| `grenier/blender/` | Scripts Blender du grenier ([README](grenier/blender/README.md)). Pas de `.blend` dans git |
| `backend/` | Backend ENKI (Python sans dépendance), gardé comme référence de comportement |
| `app/` | Prototype Flutter ENKI, encore buildable par la CI, à remplacer par le client Apot |
| `docs/archive/enki/` | Docs ENKI archivées (product doc, schéma, API, ECOS) |
| `.github/workflows/` | `backend-tests.yml` (tests), `build-apk.yml` (APK Flutter de debug) |

## Lancer les tests du backend

```
cd backend
python3 moteur.py --selftest      # 20 tests du moteur
python3 tests/test_server.py      # 11 tests d'intégration HTTP
```

Aucune dépendance à installer (Python 3.8+).

## Questions ouvertes

- **Moteur** : Flutter ou web (PWA React + three.js) ? Le grenier vise l'ultra réaliste, ce qui peut demander un moteur natif (Q39 de la spec). Rien n'est tranché.
- Autres questions ouvertes : spec §13 et [`heritage-enki.md`](docs/design/heritage-enki.md) §5.
