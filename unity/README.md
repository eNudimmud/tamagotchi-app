# Scripts Unity de la vie autonome v1

*28 déc. 2026 (Europe/Zurich). Copie versionnée, sans modification, des scripts C# préparés le 27 déc. 2026 et exécutés dans Unity 6.3 LTS (`6000.3.29f1`) sur RunPod.*

Le projet Unity complet **`ApotGrenier_URP`** (scène `Grenier_v39_URP`, assets du grenier `v39`, avatar `v1.2`, lightmaps, `Library/`) vit sur le volume réseau RunPod **`m90ijbjozo`**. Il n'est pas dans ce dépôt : il contient des binaires lourds. **Les scripts de ce dossier sont la source de vérité versionnée** du code de la vie autonome v1.

Aucun binaire, aucun dossier `Library/`, aucun secret n'est versionné ici.

## Contenu

| Fichier ici | Emplacement dans `ApotGrenier_URP` | Rôle |
|---|---|---|
| [`Scripts/Runtime/Autonomous/AtticSpot.cs`](Scripts/Runtime/Autonomous/AtticSpot.cs) | `Assets/Apot/Scripts/World/Autonomous/` | Spots du grenier (errance, assise, inspection, fenêtre, miroir, cuisine) et leur occupation |
| [`Scripts/Runtime/Autonomous/ApotFacialController.cs`](Scripts/Runtime/Autonomous/ApotFacialController.cs) | `Assets/Apot/Scripts/World/Autonomous/` | Les 48 BlendShapes de l'avatar `v1.2`, presets d'expression, bascule capuche levée / baissée |
| [`Scripts/Runtime/Autonomous/ApotBrain.cs`](Scripts/Runtime/Autonomous/ApotBrain.cs) | `Assets/Apot/Scripts/World/Autonomous/` | Machine à états de la vie autonome (Idle, Wander, MovingToSpot, Inspecting, Sitting, LookingAtCamera), pilotage du `NavMeshAgent` |
| [`Scripts/Editor/AtticNavMeshSetup.cs`](Scripts/Editor/AtticNavMeshSetup.cs) | `Assets/Apot/Scripts/Editor/` | Type d'agent « Apot », bake du NavMesh, obstacles, placement des 13 spots, contrôle des chemins |
| [`Scripts/Editor/ApotAnimatorSetup.cs`](Scripts/Editor/ApotAnimatorSetup.cs) | `Assets/Apot/Scripts/Editor/` | Import Humanoid des 4 clips `animations_v1` et contrôleur `Apot_Animator` |
| [`Scripts/Editor/ApotAutonomousQA.cs`](Scripts/Editor/ApotAutonomousQA.cs) | `Assets/Apot/Scripts/Editor/` | Captures QA des poses (Idle, Sit, LookAround, Walk) |
| [`Scripts/Tests/EditMode/ApotAutonomousTests.cs`](Scripts/Tests/EditMode/ApotAutonomousTests.cs) | `Assets/Apot/Tests/EditMode/` | 12 tests EditMode de la vie autonome |

Namespace runtime : `Apot.Autonomous`. Le nom `ApotBrain` existe aussi comme classe C# pure `Apot.Behaviour.ApotBrain` (besoins Tamagotchi) dans le projet Unity ; le namespace séparé évite l'ambiguïté.

Les dossiers `World`, `Editor` et `Tests/EditMode` du projet ont chacun leur assembly definition (`Apot.World`, `Apot.Editor`, `Apot.Tests.EditMode`). `Apot.Editor` référence `Unity.AI.Navigation` et `Unity.AI.Navigation.Editor` (`com.unity.ai.navigation` 2.0.16). Ces `.asmdef` ne sont pas copiés ici.

Menus éditeur : `Apot/Autonomous v1/Setup NavMesh + Spots + Brain`, `Apot/Autonomous v1/Setup Animator + Clips`, `Apot/Autonomous v1/Capture QA shots`.

## Résultat du passage du 27 déc. 2026

- Compilation C# sans erreur ; **40/40 tests EditMode** (28 existants + 12 nouveaux).
- Type d'agent « Apot » (rayon 0,22 m, hauteur 1 m), NavMesh baké, obstacles sur 10/10 proxies de meubles, **13/13 spots en `PathComplete`**.
- Les 4 FBX de clips ont refusé `Copy From Other Avatar` (« copied avatar rig mismatch ») et sont retombés sur `Create From This Model`. Sur les captures QA, `Sit`, `LookAround` et `Walk` ne montrent pas encore la pose attendue ; le spot `Sit_FloorCushion` est décalé par rapport au coussin.

État et suite : [`docs/plan/ROADMAP_V1.md`](../docs/plan/ROADMAP_V1.md).
