# Moteur cœur d'Apot (« un seul Apot ») — architecture

Statut : proposition du 6 déc. 2026 (Europe/Zurich), APO-16. Rien n'est construit. Directive : [`../production/GLOBAL_LIVE_DIRECTIVE.md`](../production/GLOBAL_LIVE_DIRECTIVE.md) §03. Audit : [`../implementation/live-audit-2026-12.md`](../implementation/live-audit-2026-12.md).
Côté diffusion (connecteurs, encodeur, clips, plateformes) : dépôt `eNudimmud/Apot-Stream`, `docs/architecture/global-live-architecture.md`.

Étiquettes : **[EXISTE]** code présent ; **[RÉUTILISE]** à porter ; **[PROPOSITION]** ; **[À JD]**.

## 1. Rôle

Un service unique, indépendant de toute plateforme de diffusion, qui détient la vérité sur Apot : état, mémoire, besoins, humeur, jour/nuit, inventaire, narration. Les plateformes ne parlent jamais au moteur directement : elles passent par le bus d'Apot-Stream, sous forme d'événements normalisés. Le rendu (Unity) ne décide rien : il reçoit des **intentions** à jouer.

```mermaid
flowchart LR
  Bus[(Bus d'événements Apot-Stream)] -->|ViewerEvent normalisé| Gate[Garde-fous : filtre, liste close, quotas, coupe-circuit]
  Gate --> Core
  subgraph Core[Moteur cœur]
    State[(État persistant)]
    Needs[Besoins / humeur]
    Day[Horloge jour-nuit]
    Inv[Inventaire / objets / vêtements]
    Mem[(Mémoire individuelle + collective)]
    Story[Directeur narratif / événements]
    Sel[Sélecteur d'actions à utilité]
  end
  Core -->|Intent: action de la liste close| Render[Nœud de rendu Unity]
  Core -->|Moment marqué| Clips[Boucle de clips Apot-Stream]
  JD[JD / modérateurs] --> Gate
```

## 2. Modules

| Module | Base existante | Proposition |
|---|---|---|
| État persistant | **[EXISTE]** `ApotBrain.ToSave/FromSave`, `ApotSaveData`, `FileSaveStore` (Unity) ; `backend/moteur.py` `genese` (Python) | Un état serveur (SQLite au départ, Postgres si besoin) versionné ; Unity devient client. Instantané + journal d'événements (rejouable, auditable). |
| Besoins / humeur / autonomie | **[EXISTE]** `Needs.cs`, `NeedKind.cs` (6 besoins, 5 humeurs), `BrainConfig.cs` ; spec 04 §1–§3 | Porter la logique dans une lib pure (C# `Apot.Behaviour` est déjà sans UnityEngine → réutilisable côté serveur .NET, ou port Python). Sélecteur à utilité de DESIGN §5 (Apot-Stream). |
| Jour / nuit | **[EXISTE]** `DayPhase`, `IClock`, `DayPhaseProvider` ; spec 01 | **[À JD]** heure de référence du live mondial : Zurich (grenier de Lou) ou heure du lieu fictif. Proposition : heure de Zurich, une seule vérité pour tous. |
| Mémoire individuelle | **[RÉUTILISE]** `backend/moteur.py` `Memoire` (saillance, recherche, consolidation, faits corrigeables) | Mémoire par spectateur **pseudonymisée** (`platform:hash(user_id)`), rétention limitée, effaçable. Pas d'identité à l'antenne (DESIGN §6). |
| Mémoire collective | — | Faits communautaires : objets apportés, mots appris validés (forme, langue, sens), échecs mémorables, votes. Commune à toutes les plateformes. |
| Inventaire / vêtements / environnement | **[EXISTE partiel]** `IInteractable`, `InteractionPoint`, `Interactor` ; arbre de découvertes DESIGN §4 | Catalogue d'objets (id, état de découverte, emplacement, propriétaire = communauté). Vêtements limités au canon (capuche cousue à la combinaison, palette bleu nuit/crème/or). |
| Directeur narratif | — | Tirages pondérés (heure, besoins, mémoire, rareté), calendrier d'événements communautaires, « colis » et « traces ». Chaque événement a un id stable pour les clips. |
| Multilingue | Design : babillage + mots appris (DESIGN §1, §5) | Lecture du chat dans toutes les langues → entrée de la liste close ou proposition de mot (file de validation). Aucune phrase humaine générée à l'antenne. |
| Gratuit / payant | — | Une table unique `effet ← (type d'événement, valeur normalisée)`. Les gestes gratuits restent riches (votes, regards, réactions) ; le payant accélère ou débloque des effets **de la même liste close**. $APOT n'est jamais une condition d'accès. |

## 3. Contrat d'entrée (extrait, défini dans Apot-Stream)

`ViewerEvent { id, platform, kind: chat|gift|sub|follow|vote|raid|member, viewer: {pid, display?}, lang?, text?, value: {amount, currency_or_unit, normalized_points}, ts }`. Le moteur ne lit que ce schéma.

## 4. Garde-fous non négociables

- Ligne rouge 6 du CORE : l'antenne ne joue **que** la liste close validée par JD (DESIGN §5, point 8, en attente de JD) ; coupe-circuit JD.
- Lignes rouges 1–5 : filtre avant le moteur (pas de $APOT, pas de conseil financier, pas de Neuralink, pas d'usurpation, pas de faux chiffres, pas de contenu ciblant des mineurs).
- 4 doigts / 4 orteils, capuche cousue, yeux entièrement noirs : contraintes de rendu, jamais contournées par une action.

## 5. Coût

CPU seul suffit pour le moteur (aucun GPU). Peut cohabiter avec le service chat sur la même petite machine ou sur le pod de rendu. Les coûts chiffrés sont dans Apot-Stream `docs/architecture/global-live-architecture.md` §6.

## 6. Ordre de construction proposé

1. Lib comportement pure + état serveur + journal (à partir de `Apot.Behaviour` et `moteur.py`), tests portés (28 EditMode + 20 moteur).
2. Schéma `ViewerEvent` + garde-fous + liste close (fichier validé par JD).
3. Mémoire collective + mots appris.
4. Inventaire / découvertes (trio M1 à choisir par JD).
5. Directeur narratif + marquage de moments pour les clips.
