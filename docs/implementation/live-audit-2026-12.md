# Audit de l'existant — directive GLOBAL LIVE (§06.1)

Statut : audit local du 6 déc. 2026, Europe/Zurich (tâche APO-16). Lecture seule de tous les dépôts ; rien n'a été poussé, aucun pod démarré, aucune dépense.
Directive : [`docs/production/GLOBAL_LIVE_DIRECTIVE.md`](../production/GLOBAL_LIVE_DIRECTIVE.md). Le moteur cœur **du live** est dans Apot-Stream (`docs/architecture/core-engine.md`) ; ici, un [pointeur](../architecture/core-engine.md). Côté diffusion : dépôt privé `eNudimmud/Apot-Stream`, branche `docs/global-live-directive` (`docs/production/platform-map-2026-12.md`, `docs/architecture/global-live-architecture.md`, `docs/production/live-roadmap.md`).

## 1. État des dépôts au moment de l'audit

| Dépôt | Clone sur la box | État git constaté |
|---|---|---|
| `eNudimmud/A-POT` | `/home/box/apot/A-POT` | Au moment de l'audit (6 déc.) : `main` = `origin/main` (`33e7980`). Persona, canon, routines X. **Décision ultérieure (t623u)** : branche locale `docs/canon-elle-hdrp` pour le genre « elle » et le canon capuche baissée, sans push. |
| `eNudimmud/tamagotchi-app` | `/home/box/apot/tamagotchi-app` | `main` à jour avec `origin`, **25 commits locaux non poussés** (HEAD `a778d6e`), conservés : la branche de cet audit part de ce HEAD. |
| `eNudimmud/APOT-AVATAR` | `/home/box/apot/APOT-AVATAR` | `main` = `origin/main` (`1bb7fee`, Apot v9). `git-lfs` absent de la box : les deux fichiers LFS apparaissent « modifiés » (pointeurs), non touchés. |
| `eNudimmud/Apot-Stream` (privé) | `/home/box/apot/Apot-Stream` (cloné pour cet audit) | 1 commit `bdd68fb` : `README.md` + `docs/DESIGN.md` (conception v2, Twitch seul). Pas de code. |
| Projet Unity `ApotGrenier` | Volume RunPod `m90ijbjozo` (EU-RO-1), miroir box `/workspace/apot-cloud/unity-src/ApotGrenier` | Git local sans remote, HEAD `9e208b2`, EditMode 28/28 (session 2, 2 déc.). Unity 6000.3.29f1, **HDRP 17.3.0**, glTFast 6.14.1. Pod non démarré pour cet audit. *(Constat d'audit du 6 déc. ; cible depuis t652u, 7 déc. : Unity 6 + URP. Aucun asset du projet Unity n'a été migré ici.)* |
| `eNudimmud/StreamProof` (privé) | cloné pour vérification | Protocole de preuves de royalties (ZK, Solana/EVM). **Sans rapport avec le live** : hors périmètre. |

## 2. Composants de la directive §03 : existe / partiel / manquant

| Composant §03 | Verdict | Ce qui existe (chemins) | Ce qui manque |
|---|---|---|---|
| État persistant du personnage | **Partiel** | Unity : `Assets/Apot/Scripts/Behaviour/ApotBrain.cs` (181 l.), `ApotSaveData.cs`, `FileSaveStore.cs`, `ApotBrain.OfflineCatchUp()` ; tests `Tests/EditMode/ApotBrainTests.cs`. Python ENKI : `backend/moteur.py` (`genese`, état JSON, audit), `backend/server.py` (API HTTP), 20 + 11 tests. | Pour le **live** : un état serveur propre au live, commun à toutes les plateformes de diffusion (aujourd'hui, seulement une sauvegarde fichier locale au client Unity). Distinct de la sauvegarde de l'app. |
| Mémoire individuelle et collective | **Partiel** | `backend/moteur.py` classe `Memoire` (ajout avec saillance, recherche, faits, correction, consolidation). Spec : `docs/architecture/04-comportement-apot-llm-memoire.md` (mémoire et permissions joueur). Apot-Stream `docs/DESIGN.md` §4–§5 (mémoire du live, mots appris validés). | Mémoire **collective** (communauté multi-plateforme), identité spectateur pseudonymisée par plateforme, droit à l'oubli. |
| Besoins, émotions, comportements, autonomie | **Partiel (le plus avancé)** | `Behaviour/Needs.cs`, `NeedKind.cs` (6 besoins, 5 humeurs), `BrainConfig.cs`, `ApotBrain.EvaluateMood()`. Spec 04 §1–§3 (NeedsModel → MoodModel → RoutineSelector → FSM, 10 Hz). Apot-Stream §5 (cerveau à utilité, liste close). | Sélecteur de routines / utilité et FSM d'actions non codés ; pas de mode « live » autonome. |
| Cycle jour/nuit, activités spontanées | **Partiel** | `Core/DayPhase.cs`, `Core/IClock.cs`, `Game/DayPhaseProvider.cs`. Spec `docs/architecture/01-meteo-lune-soleil.md` (MET Norway + Astronomy Engine). | Fuseau de référence du live mondial (à décider), activités spontanées codées. |
| Inventaire, vêtements, objets, environnement évolutif | **Partiel (design)** | Arbre de découvertes et 10 objets candidats : Apot-Stream `docs/DESIGN.md` §4. Unity : `World/IInteractable.cs`, `InteractionPoint.cs`, `Interactor.cs`, `ApotBody.cs`, coussins déformables. Grenier : `docs/design/grenier/`, scripts `grenier/blender/`. | Modèle de données inventaire/vêtements, persistance, objets apportés par la communauté. |
| Moteur narratif, événements imprévisibles | **Manquant (design seul)** | Boucle de découverte (DESIGN §4), « traces » (DESIGN §6), mission capsule (`docs/design/proposition-mission-capsule-infiltration.md`, non validée). | Directeur d'événements (tirages, rareté, calendrier), journal narratif. |
| Connecteurs modulaires par plateforme | **Manquant** | Seule conception : chat Twitch, filtre, votes, coupe-circuit (DESIGN §7–§8). | Tout : schéma d'événement normalisé, connecteurs YouTube/Twitch/Kick/…, voir Apot-Stream `docs/architecture/global-live-architecture.md`. |
| Gestion multilingue | **Partiel (par design)** | DESIGN §1, §5 : Apot muette / babillage alien en live, mots appris validés dans toutes les langues → international par nature. | Lecture du chat multilingue (classification vers la liste close), file de validation des mots. |
| Synchronisation gratuit / payant | **Manquant** | DESIGN §7 : « pas de file de commandes payantes au départ ». | Table d'équivalence cadeaux/abonnements → effets de la liste close, identiques quelle que soit la plateforme. |
| Diffusion simultanée horizontale + verticale | **Manquant** | DESIGN §8 : une instance GPU → ingest Twitch. Preuve de rendu GPU (Blender, Unity `ShotRenderer`) sur RunPod. | Encodeur unique + fan-out multi-ingest + recadrage 9:16. |

## 3. Autres actifs réutilisables

- **Avatar** : `APOT-AVATAR/models/apot_v9.blend|.glb` (canonique mais inachevé, 4 doigts). Reconstruction **v11 en cours par Bender** (APO-14, `/workspace/bender/apot_v10/…`, non touché par cet audit) : jalons mains/pieds → tête/yeux → tenue (capuche cousue à la combinaison) → rig v4 → PBR bakés (prévu HDRP au moment de l'audit ; cible depuis t652u : URP). **Bloquant pour toute antenne publique** (principe « qualité AAA »).
- **Grenier** : scènes Blender (`grenier_v38*`, `v39*`, protégées), proxys Unity, renders de preuve GPU.
- **Mascotte 2D web** : poses sprite (peek, sit, peer, walk, sleep, point) dans le site `eNudimmud/APOT` (`mascot.js`) et `/workspace/apot-live/` (essais « continuous »). Option bas coût pour un pré-live, à valider par JD (qualité AAA).
- **Routines/agents** : `A-POT/routines/routines.yaml` (scan IA quotidien, bilan hebdo, brouillons X), runtimes `grokbot`, `hermes`, `openclaw`. Réutilisables pour la localisation et les brouillons de clips (toujours brouillon → validation JD).
- **Infra GPU** : volume RunPod `m90ijbjozo` (50 Go, EU-RO-1, 3,50 $/mois relevé le 2 déc.), scripts `setup_desktop.sh`, `setup_unity.sh`, `unity_local_workspace.sh`, notes `/workspace/apot-cloud/README.md`.

## 4. Décisions JD du 6 déc. 2026 (t623u) — tranchées

1. **Moteur : HDRP 17.3.** La décision du 29 nov. (« Unity 6 + URP, HDRP exclu ») est **remplacée**. Le projet réel `ApotGrenier` (HDRP 17.3.0) fait foi. Les docs d'architecture antérieures qui décrivent encore des assets URP (Shader Graph, paliers de qualité) restent des brouillons du 29 nov. ; elles doivent être révisées techniquement pour HDRP, sans changer le choix de moteur.
2. **App et live séparés.** La décision n° 4 (DESIGN §10) est **confirmée**. L'app et le live ont chacun leur état. Ils partagent au plus le canon, les assets et des traces optionnelles. La formule « un seul APOT » de la directive §03 (reproduite telle quelle) s'applique au live multi-plateforme seulement. Le moteur cœur du live est dans Apot-Stream, pas dans l'app.
3. **CORE ligne rouge 6** (« rien de public sans validation humaine ») vs un live autonome 24 h/24 : toujours ouvert. La seule voie conforme déjà écrite est la **liste close validée une fois par JD** + coupe-circuit (DESIGN §5, point 8 « proposé, en attente de JD »). Sans cette validation, pas d'antenne autonome.
4. **Genre et visage.** Tranché : Apot est **elle** partout. La capuche haute et la capuche baissée sont toutes les deux canon (capuche cousue à la combinaison, molle, tombant sur la nuque une fois baissée ; le visage entier est visible capuche baissée). CORE, CANON et les docs d'identité ont été mis à jour sur la branche `docs/canon-elle-hdrp` de A-POT (non poussée).
5. **Présence humaine** : **acceptée** quand une plateforme l'exige (TikTok LIVE, Douyin et, le cas échéant, d'autres réseaux asiatiques). Ces plateformes restent au plan, avec des plages où JD ou un modérateur est présent ; elles ne sont pas abandonnées. Détail : Apot-Stream `platform-map-2026-12.md` et `live-roadmap.md`.

## 4 bis. Amendement du 7 déc. 2026 (t652u)

1. **Moteur : Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard. Remplace le point 1 ci-dessus (HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les points 2 à 5 de t623u (app et live séparés, elle, capuche, présence humaine) restent. Le projet `ApotGrenier` constaté à l'audit (HDRP 17.3.0) n'a pas été migré : suivi à part, aucun réglage Unity modifié dans ce dépôt.

## 5. Conclusion de l'audit

On réutilise, **en copiant ou en portant, sans fusionner les sauvegardes** : le cerveau Unity (besoins/humeur/jour-nuit/sauvegarde, testé) comme référence pour le moteur du live, la mémoire Python ENKI comme prototype, la conception Apot-Stream (liste close, mots appris, coupe-circuit, traces), l'infra RunPod existante. On construit dans Apot-Stream : le service cœur du live, le bus d'événements, les connecteurs, l'encodeur multi-sortie, la boucle de clips. Rien d'antenne avant l'avatar v11 validé.
