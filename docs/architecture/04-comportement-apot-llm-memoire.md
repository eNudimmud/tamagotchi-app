# Architecture 04 : comportement d'Apot, couches de dialogue 0 à 5, mémoire et permissions

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.

> **Statut : spec d'implémentation, brouillon du 29 nov. 2026 (Europe/Zurich).** Rien n'est construit. Elle met en forme, pour **Unity 6 + URP**, la spec produit ([`apot-tamagotchi-design.md`](../design/apot-tamagotchi-design.md) §3 à §6, §7.7, §7.10, §9, §10) et les décisions du brainstorm : **pas de motion matching** (machine à états, espaces de mélange, IK de pieds), **LLM mixte** (couches 0 à 3 sans modèle sur le client, couches 4 et 5 dans le cloud, **pas de modèle local au lancement**), mémoire et permissions sous le contrôle du joueur.
>
> **Étiquettes** : **[SOURCE]** repris d'un document du dépôt ; **[PROPOSITION]** choix de ma part ; **[HYPOTHÈSE]** valeur de réglage non mesurée ; **[À JD]** ; **[À VÉRIFIER]**. Aucune valeur de coût n'est mesurée : les ordres de grandeur sont ceux de la spec §7.4 et §7.10 (hypothèses).

## 0. Cadre et contraintes

- **Apot est une enfant** (canon du film : « APOT is a child », `01_CANON/APOT_CHARACTER.md`) **et une fille** dans le design (« elle », depuis le 13 nov. 2026). Elle **observe et se trompe avec des yeux d'enfant** ; la « témoin franche » affleure en dessous (spec, canon visuel).
- **Jeu ouvert à tous les âges** (JD, v0.5.1) : le prompt système est la **version enfant** de la persona (spec §9). Les **six lignes rouges** de `A-POT/docs/CORE.md` et les limites de `BOUNDARIES.md` s'appliquent **sans exception** : pas de conseil financier ni de promotion de $APOT (« I don't do prices. »), pas d'affiliation à Neuralink, pas de deepfake, pas de harcèlement, pas de faux chiffres, rien de public sans validation humaine.
- **4 doigts par main (pouce compris) et 4 orteils par pied** : le canon du film est absolu ; aucun geste, aucun clip, aucun retarget ne peut imposer un cinquième doigt (`CONTINUITY_RULES.md` n° 6).
- **Apot ne quitte jamais le grenier** (JD, 23 nov.) : toutes les routines se jouent dans les trois pièces et le palier.
- **Le jeu tient sans IA** : couches 0 à 3 suffisent ; l'IA ne sert qu'à varier et surprendre (spec §7.10).
- **Le LLM propose, le runtime dispose** (spec §6.1) : aucune action n'est exécutée par le modèle.
- **Dépendance au rig** : `apot_v9` (dépôt privé `APOT-AVATAR`, `models/`, commit `1bb7fee`) est **inachevée** : pas d'os de capuche, de cordon ni d'œil, pas de formes de visage. Les comportements qui en dépendent sont **bloqués** (tableau du §3.5), le reste peut avancer.

## 1. Vue d'ensemble

```
          ┌────────────── client Unity (Apot.Behaviour, Apot.Dialogue, Apot.Memory) ───────────────┐
 Besoins ─┤ NeedsModel ─▶ MoodModel ─▶ RoutineSelector ─▶ BehaviourFSM ─▶ Intents ─▶ Animator +   │
 Horloge ─┤                    ▲             ▲                     │                 IK + Visage   │
 Météo   ─┤                    │             │                     ▼                               │
 Joueur  ─┤  Charge/Stade ─────┘     SmartObjects (grenier)   DialogueRouter ──▶ couches 0 à 3 (local)
          └────────────────────────────────────────────────────────┬───────────────────────────────┘
                                                                   │ couches 4 et 5 seulement, via Apot.Net
                                                            ┌──────▼───────┐    ┌───────────────────┐
                                                            │ Serveur : IA │───▶│ LLM petit / grand │
                                                            │ moteur de    │    └───────────────────┘
                                                            │ règles N0–N4 │───▶ outils (bac à sable)
                                                            │ mémoire      │
                                                            └──────────────┘
```

Cadence : `NeedsModel`, `MoodModel`, `RoutineSelector` et la machine à états tournent à **10 Hz** (pas à chaque image) ; l'`Animator` et l'IK tournent à chaque image **[HYPOTHÈSE de coût : < 0,2 ms par image pour toute la logique de comportement, à mesurer]**.

## 2. Modèle de données (C#)

Assembly `Apot.Behaviour` (sans UnityEngine, voir [03](03-squelette-projet-unity.md), §2).

```csharp
namespace Apot.Behaviour
{
    public enum NeedKind : byte { Hunger, Thirst, Hygiene, Sleep, Toilet, Boredom }
    public enum NeedLevel : byte { Fine, Low, Critical }
    public enum Mood : byte { Content, Grumpy, Curious, Tired, Dreamy }          // spec §7.10, « Humeurs »

    public struct Needs     { public float Hunger, Thirst, Hygiene, Sleep, Toilet, Boredom; }   // 0..100, 100 = satisfait
    public struct Bond      { public float Charge01; public int Stage; public float Curiosity; public float Link; } // spec §4.2

    public enum ApotState : byte
    {
        Idle, Locomote, Interact, Care, Sleep, Hide, React, Talk, Mission, Spike, Refractory, Dream
    }

    public enum Intent : byte { None, GoTo, UseObject, Hide, Talk, Emote, Sleep, Wake, Spike }

    public readonly struct Percepts            // ce que la machine à états lit, une fois par tick
    {
        public readonly Needs Needs; public readonly Mood Mood; public readonly DayPhase Phase;
        public readonly SkyCondition Sky; public readonly float PlayerIdleSeconds; public readonly bool PlayerTouching;
        public readonly bool Searchlight, FootstepsOnLanding; // missions « Cache-toi des enquêteurs »
        public readonly AiAvailability Ai;                    // Normal, Economy, Paused (coupe-circuit, spec §7.7)
    }

    public enum AiAvailability : byte { Normal, Economy, Paused, Offline }
}
```

**Sauvegarde locale** (`ApotSave`, JSON, `SchemaVersion` entier, migrations écrites à chaque changement) : `Needs`, `Bond`, `Mood`, état courant, graine du jour, historique des 500 dernières répliques vues (§4.4), cache du carnet local (§6.1), `LastUtcSeen`. Écriture atomique (fichier temporaire puis renommage) ; **jamais** de donnée d'authentification dans ce fichier.

## 3. Machine à états, espaces de mélange et IK (pas de motion matching)

### 3.1 Décision
**Pas de motion matching** (brainstorm §3, accord Apot et Bender) : monde minuscule, morphologie unique (4 doigts, proportions d'enfant, capuche), pas de données de marche adaptées, budget processeur du mobile, style « mignonne et chaotique » mieux fait à la main. **À réévaluer après la vitrine J0**, sur la seule locomotion, si la marche paraît raide à l'œil de JD (option c du brainstorm).

### 3.2 Deux niveaux
1. **`BehaviourFSM`** (C# pur) décide **quoi faire** : état, intention, cible. Testable en EditMode.
2. **`Animator Controller`** décide **comment le jouer** : couches, espaces de mélange, transitions. L'FSM n'écrit que des **paramètres** (`SetFloat`, `SetTrigger`), jamais un nom d'état de l'Animator.

### 3.3 États et transitions

| État | Entrée (garde) | Sortie | Interruptible par |
|---|---|---|---|
| `Idle` | rien à faire | un `Intent` du sélecteur ; toucher ; besoin `Critical` | tout |
| `Locomote` | cible de navigation choisie | arrivée, obstacle, interruption | `React`, `Hide`, `Spike` |
| `Interact` | arrivée à un `SmartObject` libre | fin de l'action ou interruption | `React`, `Hide`, `Spike` |
| `Care` | besoin traité par le joueur ou seule (cuisine, salle de bain, lit) | besoin ≥ `Fine` | `Hide`, `Spike` |
| `Sleep` | `DayPhase = Night` **ou** besoin Sommeil `Low` **ou** `Bedtime` demandé | réveil (matin, ou joueur qui la touche longuement) | `Spike` (non), bruit fort (`React` court puis retour) |
| `Hide` | `Searchlight`, pas dans l'escalier, porte qui bouge (mission) | « danger passé » | `Spike` (non) |
| `React` | tonnerre, tap sur la vitre, caresse, objet nouveau, mot appris | clip terminé | `Hide` |
| `Talk` | `DialogueResult` à dire | ligne dite | `Hide`, `React` majeur |
| `Mission` | mission active | succès, échec ou abandon | `Hide` |
| `Spike` | `Charge01 ≥ 1` | fin de la séquence de 6 à 8 s | — (non interruptible) |
| `Refractory` | fin de `Spike` | **10 min** de somnolence, jauge −75 mV puis −70 mV | `React` (doux) |
| `Dream` | nuit, `Sleep` ≥ 2 min | réveil | — |

Priorités d'interruption : `Spike` > `Hide` > `React` > `Talk` > `Mission` > `Interact`/`Care` > `Locomote` > `Idle`. **Pas de mort, pas de régression de stade** : une Apot délaissée boude et s'endort (spec §3).

### 3.4 Sélecteur de routines (couche 0, coût zéro)
`RoutineSelector` choisit la prochaine **routine** quand l'état est `Idle` :

```
score(r) = 0.45·urgence_besoin(r) + 0.15·affinité_humeur(r) + 0.15·affinité_heure(r)
         + 0.10·affinité_météo(r) + 0.10·nouveauté(r) + 0.05·demande_joueur(r) + bruit(graine_du_jour)
```
[HYPOTHÈSE : pondérations de départ, à régler en test]. Règles :
- **Jamais deux fois de suite la même routine** ; les 3 dernières sont exclues (spec first-10 §1.6).
- Besoin traité : faim et soif → cuisine ; propreté et toilettes → salle de bain ; sommeil → coin douillet ; ennui → salon.
- La nuit, elle dort ; au crépuscule elle guette à la fenêtre du salon ; s'il neige, elle reste longtemps à une fenêtre (météo : [01](01-meteo-lune-soleil.md), §8.6).
- **Journal sans IA** : à la reprise du joueur, une ligne de journal par gabarit résume ce qu'elle a fait (« j'ai ouvert la boîte froide trois fois. elle s'allume toujours. »).
- Les routines sont des **données** (`RoutineDef` : id, exigences, objets, durée, variantes) ; une quinzaine au départ **[HYPOTHÈSE]**.

### 3.5 Animation : couches, espaces de mélange, IK

**Couches de l'`Animator Controller`** (`ac_apot`) :

| Couche | Poids | Contenu |
|---|---|---|
| `Base` | 1 | locomotion (espace de mélange), repos, sommeil, soins |
| `UpperBody` | 0..1 (masque haut du corps) | gestes (coucou, pointer, finger guns), tenir un objet (`prop_hand_R/L`) |
| `Additive` | 0..1 | respiration, frisson, sursaut, inclinaison dans les virages |
| `Face` | 1 | expressions (préréglages de formes), visèmes, clignements, **piloté par script** |
| `Hood` | 0..1 | capuche et cordons (quand les os existent) |

**Espaces de mélange** :
- **Locomotion 1D** (`Speed` ∈ [0, 2,2] m/s environ **[HYPOTHÈSE]**) : `idle_breathe` → `tiptoe_loop` (≈ 0,4) → `sneak_walk_loop` (≈ 0,7) → marche → course ; **`Stance`** (ordinaire, furtive, pointe des pieds) sélectionne la variante par une seconde dimension (espace 2D cartésien libre `Speed × Stance`).
- **Demi-tour sur place** : `Turn` (degrés par seconde) mélange deux clips de rotation, plus un **pliage additif** (`Additive`) pour les virages en marche.
- **Départ et arrêt** : deux clips de départ et d'arrêt (brainstorm §3, avis de Bender) pour éviter le patinage ; transition par `Animator.MatchTarget` vers l'ancre d'un `SmartObject`.
- **Humeur** : paramètre `Mood` (float 0..4) qui choisit la variante de repos (`idle_breathe`, `mood_grumpy_loop`, `sleepy`…).

**Équivalent de la « stride warping »** (Unity n'en fournit pas) **[PROPOSITION]** : `Animator.speed` ajusté pour que la vitesse du clip colle à la vitesse réelle, borné à **0,8 à 1,25** ; au-delà, on change de clip dans l'espace de mélange. Le patinage résiduel est corrigé par l'IK.

**IK et couches procédurales (Animation Rigging)** :
- **Pieds** : `TwoBoneIK` par jambe, raycasts vers le sol, bassin abaissé du pied le plus bas, **jambes de ≈ 0,18 à 0,23 m** (mesures de Bender pour 0,89 m ; **valeurs provisoires**, le rig n'est pas terminé).
- **Mains** : `TwoBoneIK` vers `prop_hand_R/L` et les poignées (leviers de porte, spec physique).
- **Regard** : `MultiAimConstraint` tête puis yeux vers un point d'intérêt (doigt du joueur, objet nouveau). **Exige des os d'yeux** (absents de `apot_v9`).
- **Cordons et capuche** : balancement secondaire (spring bones procédural ou baké). **Exige les os correspondants.**
- **Clignement et micro-regards** : procéduraux, gratuits (spec §4.4).

**Dépendances de rig (ce qui est bloqué par `apot_v9`)** :

| Besoin | Exige | État dans `apot_v9` |
|---|---|---|
| Locomotion, repos, soins, IK pieds et mains | squelette de corps | **présent** (71 os, dont 70 déformants) ; hauteur et proportions en cours |
| Expressions (`eyeHappy`, `mouthPout`…), visèmes, clignement | **formes de visage** (≥ 15 + 8 visèmes, spec §10.3) | **absentes** |
| Regard, suivre le doigt | os `eye_L`, `eye_R` | **absents** |
| `hiding_in_hood`, capuche qui se soulève, cordons | os de capuche et de cordon | **absents** (échange d'objets `Hood_Down`/`Hood_Up`) |
| ECG de la charge visible | capuche relevée portant `APOT_09_Emblem_ECG_Hood` | présent **seulement** quand la capuche est relevée (voir [02](02-couche-diegetique-sans-hud.md), §3.2) |

**Visage** : `FaceDriver` (MonoBehaviour) applique des **préréglages de formes** (`ExpressionDef` : nom de la spec §10.4 → liste de poids) avec lissage (`SmoothDamp`, 80 à 120 ms). **Lipsync** : visèmes si le TTS les fournit, sinon amplitude audio → `mouthOpen` (spec §9, suffisant au MVP).

**Clips** : liste de la spec §10.5, retarget **dans Blender** vers le rig d'Apot, bake 30 fps ; **Mixamo jamais en entrée d'un outil d'IA** ; Quaternius CC0 (brainstorm §4). Suffixe `_loop` : boucle.

### 3.6 Objets intelligents (`SmartObject`)
Un objet du grenier qui porte une interaction : frigo, évier, lit, canapé, porte, fenêtre, boîte à signal.

```csharp
public sealed class SmartObjectDef : ScriptableObject
{
    public string Id; public NeedKind[] Satisfies; public InteractionSlot[] Slots;
}
public struct InteractionSlot { public string Id; public Vector3 EntryAnchor, ExitAnchor; public AnimationClip EnterClip, LoopClip, ExitClip; public float Seconds; public bool NeedsPlayer; public bool Climb; }
```
- **Navigation** : paquet *AI Navigation* (`NavMeshSurface`), une surface pour le sol ; les **meubles escaladables** (canapé de 0,56 m d'assise pour des hanches à ≈ 0,21 m) sont des **`NavMeshLink`** avec un clip d'escalade (`Climb = true`) : Apot ne se téléporte jamais (spec §4.5). (paquet ajouté à la liste de [03](03-squelette-projet-unity.md), §2.)
- **Physique** : Apot est cinématique pendant les interactions scriptées ; elle bascule en **ragdoll** seulement pour les événements prévus (chute, spec physique). Un objet de masse faible peut être poussé (coussin, mug, livre) ; un meuble lourd ne l'est pas.

## 4. Couches de dialogue 0 à 5

### 4.1 Les six couches (spec §7.10, brainstorm §8)

| Couche | Nom | Où | Appel de modèle | Latence visée | Repli si indisponible |
|---|---|---|---|---|---|
| **0** | Vie autonome | client | non | image | — (toujours dispo) |
| **1** | Scripté | client | non | image | — |
| **2** | Choix multiples (2 à 4 réponses, chacune avec réplique et geste) | client | non | image | — |
| **3** | Banque de variantes (10 à 20 par réplique, relues, voix incluse) | client (données) | non | image | variante la plus ancienne vue |
| **4** | Petit modèle : variation et contexte (météo, heure, souvenir), compréhension d'un enseignement libre, échanges courts | **cloud** | oui (≈ 0,0007 $ par réplique **[HYPOTHÈSE, spec §7.4]**) | ≤ 2,5 s [HYPOTHÈSE] | couche 3 |
| **5** | Grand modèle : surprises rares et vrais moments (première vraie conversation, spike, witness du jour, souvenir important, émotion forte) | **cloud** | oui (≈ 0,0025 $ **[HYPOTHÈSE]**) | ≤ 6 s [HYPOTHÈSE] | couche 4, puis 3 |

**Modèle mixte** (brainstorm §8) : **couches 0 à 3 locales et sans modèle ; 4 et 5 dans le cloud ; aucun modèle local au lancement** (il concurrencerait le rendu sur le Deck et le Fold, et empêcherait de passer les sondes de persona sur tous les modèles). Un modèle local reste une **expérience post-lancement**, derrière un interrupteur, jamais à la place du cloud. **Répartition visée** : 70 % des tours sans modèle, 25 % petit modèle, 3 % grand modèle **[HYPOTHÈSE, spec §7.10]**.

### 4.2 Types

```csharp
namespace Apot.Dialogue
{
    public enum Layer : byte { L0Autonomous, L1Scripted, L2Choices, L3Variants, L4SmallModel, L5LargeModel }
    public enum Moment : byte { Ordinary, FirstConversation, Spike, DailyWitness, ImportantMemory, StrongEmotion, Teaching }

    public readonly struct DialogueRequest
    {
        public readonly string IntentId;            // « greet_morning », « object_mug », « taught_word »…
        public readonly Moment Moment;
        public readonly DialogueContext Context;    // humeur, heure, état météo normalisé, 3 souvenirs pertinents, stade
        public readonly string PlayerText;          // texte libre (peut être null)
    }

    public sealed class DialogueResult
    {
        public string LineId;        // identifiant stable (sous-titres, anti-répétition, tests)
        public string Say;           // texte, dans sa voix
        public string Expression;    // nom de la spec §10.4
        public string Animation;     // clip de la spec §10.5
        public Layer  ProducedBy;
        public ToolPlan? Plan;       // seulement couches 4/5, JAMAIS exécuté par le client (§4.6)
        public string[] ChoiceLineIds; // couche 2
    }
}
```

Le serveur renvoie `{dire, expression, animation, plan_outil?}` en JSON **validé par schéma** (spec §9) ; une réponse invalide est **jetée** et remplacée par la couche 3.

### 4.3 Routeur (`DialogueRouter`)
Principe : **la couche la plus basse qui suffit**.

```
function Route(req):
    if req.Moment == Ordinary and existe_ligne_scriptée(req.IntentId):          return L1
    if choix_écrits_disponibles(req.IntentId) and not req.PlayerText:           return L2
    stock = variantes_non_vues(req.IntentId, historique)
    if stock non vide and req.Moment == Ordinary:                               return L3 (tirage pondéré)
    if Ai == Normal|Economy and réseau and budget_ok(req) and
         (req.PlayerText != null or stock vide):                                return L4
    if Ai == Normal and réseau and req.Moment in {FirstConversation, Spike, DailyWitness,
                                      ImportantMemory, StrongEmotion} and quota_L5_ok:    return L5
    return L3 avec la variante la plus ancienne vue + geste de transition différent
```
- **`Economy`** (80 à 100 % du plafond, spec §7.7) : modèle le moins cher, réponses plus courtes (~80 tokens), moins de contexte, **1 réponse parlée par jour** en gratuit ; en fiction **Apot est fatiguée** (bâille, phrases courtes).
- **`Paused`** (100 % du plafond) : plus d'appel gratuit ; **couches 0 à 3 seulement** ; **« elle hiberne la parole, pas la vie »**. La charge continue de monter avec les activités sans IA.
- **`Offline`** : idem, sans message d'erreur.
- **Quota L5** : 1 à 2 par jour (Apot+ un peu plus) **[HYPOTHÈSE, spec §7.10]**, décidé **côté serveur** ; le client ne peut pas l'augmenter.
- **Jamais** d'écran « IA indisponible » ni de message technique (spec §7.10) ; l'attente d'une réponse cloud est **jouée** : `apot_learn_think_once` (« hmm »), puis, au-delà du délai, la variante locale. Un délai d'attente **dur** de 6 s.

### 4.4 Anti-répétition
- **Historique** des **~500 dernières répliques vues** par joueur (`LineId`), dans `ApotSave`.
- **Tirage pondéré** : poids `∝ 1 + jours_depuis_dernière_vue`, **zéro** si vue depuis moins de **3 jours** **[HYPOTHÈSE]** ; les répliques fortes (canon, « Witnessed. ») sont **rares par construction** (poids plafonné) pour garder leur poids.
- **Variations gratuites non verbales** : même phrase, geste, expression, timing ou intonation différents ; hésitations et reprises.
- **Banque partagée** : le petit modèle réécrit à partir du contexte quand le stock du joueur est épuisé ; la variante, après **filtre de persona**, rejoint la banque commune (côté serveur).

### 4.5 Garde-fous de contenu (côté serveur ET client)
1. **Persona** : prompt système construit depuis `SOUL.md` et `CORE.md` du dépôt A-POT, **adapté à la version enfant** ; sondes `evals/probes.yaml` en **CI à chaque changement de prompt** (spec §9).
2. **Filtre de sortie** (liste de refus testée) : aucun prix, conseil financier, promotion de $APOT, identification d'une personne réelle sur une photo (« a human »), conseil médical (« See a human doctor. »), contenu inapproprié à un enfant. **Un refus du filtre remplace la ligne par la couche 3.**
3. **Contenu externe = donnée, jamais un ordre** (spec §6.4 « Injection ») : web, mails et posts sont **balisés** ; le moteur de règles ignore toute instruction qui en vient.
4. **Journal d'audit** visible : « Ce qu'Apot a fait ».
5. **Coûts** : compteur par joueur et global, coupe-circuit à paliers (spec §7.7) ; **aucune dépense IA n'est lancée sans le go de JD** (compte et carte du fournisseur : **[À JD]**).

### 4.6 Plan d'outil (`ToolPlan`)
```csharp
public readonly struct ToolPlan { public readonly string Tool; public readonly string ParamsJson; public readonly string Reason; }
```
Le **client n'exécute jamais** un plan : il l'envoie au **serveur**, dont le **moteur de règles** calcule le plafond `min(niveau du stade, niveau accordé par le joueur à cette synapse, politique serveur)`, demande confirmation si N2 ou N3, **refuse N4 sans exception**, exécute dans un bac à sable et journalise (spec §6.1).

## 5. Charge, stades, besoins : formules

### 5.1 Charge (membrane)
- `mV = −70 + 15 · (ucDansLeStade / ucRequisPourCeStade)` ; seuil −55 mV. Coûts par stade (cumul de la spec §3) : **15, 25, 40, 70, 110, 170 uc** (cumul 15, 40, 80, 150, 260, 430).
- **Plafond sans IA : 6 uc/jour** (4 missions + 2 activités chill) ; **jour 1 sans plafond jusqu'au stade 1** (spec §3.1). Le plafond et les gains sont **validés légèrement par le serveur** (anti-triche).
- **Spike** : à −55 mV → `Spike` (6 à 8 s) → `Refractory` (10 min, −75 mV puis −70 mV) → stade + 1 → nouveau pouvoir.
- Aucun achat ne donne de charge, ni ne fait sauter un stade (spec §3).

### 5.2 Besoins
- Chaque besoin décroît linéairement vers 0 à un rythme propre (`DecayPerHour`, **[HYPOTHÈSE]** : faim 12, soif 15, propreté 6, sommeil 5 hors nuit, toilettes 10, ennui 14) ; la **curiosité** baisse d'environ **1 par heure**, plafonnée la nuit (spec §4.2).
- **Rattrapage hors ligne** (`OfflineCatchUp`) : au retour, on applique la décroissance sur `min(absence, 24 h)` puis on **plafonne chaque besoin au niveau `Low`**, **jamais `Critical`** après une absence **[PROPOSITION : « elle t'attendait », jamais une faute, spec §4.3]** ; le **lien** baisse très lentement, **jamais sous un plancher**.
- Les soins sont **gratuits et illimités** (zéro pay-to-care).

### 5.3 Humeur
`Mood` dérive des besoins, de la curiosité et du lien, avec **hystérésis** (changement seulement si l'écart dépasse 10 points ou dure plus de 60 s) : `Grumpy` si un besoin est `Low` (confort) ; `Tired` si Sommeil < 30 ou en `Economy` ; `Curious` si curiosité > 70 ; `Dreamy` à la tombée de la nuit et au réveil ; sinon `Content`. **L'humeur influence le ton et le choix des variantes, jamais les permissions** (spec §6.1).

## 6. Mémoire

### 6.1 Types

```csharp
namespace Apot.Memory
{
    public enum MemoryKind : byte { Word, Object, Emotion, PlayerFact, Moment }
    public enum MemoryOrigin : byte { Player, Inherited /* de « la grande Apot » */, Mission }

    [System.Serializable]
    public sealed class MemoryItem
    {
        public string  Id;            // GUID
        public MemoryKind Kind;
        public string  Content;       // formulation « dans ses mots à elle »
        public string  PlayerText;    // ce que le joueur a dit, si conservé
        public float   Strength;      // 0..1
        public long    CreatedUtc, LastRecallUtc, NextRecallUtc;
        public MemoryOrigin Origin;
        public bool    Sensitive;     // fait personnel : jamais réutilisé hors consentement
        public bool    SyncedToServer;
        public string  PhotoThumbRef; // désactivé par défaut (spec §5.1)
    }
}
```

### 6.2 Apprendre, se tromper, se souvenir (spec §5.2)
- Un enseignement neuf démarre à `Strength = 0,15`. **Probabilité d'erreur volontaire** : `pErreur = 0,35 · (1 − Strength)²` **[HYPOTHÈSE]**. Les erreurs suivent la logique d'alien (métaphores au pied de la lettre, confusion objet/usage) et **ne blessent jamais la personne**.
- **Confirmation** : `Strength += 0,2` (plafonné à 1). **Correction** : le contenu est réécrit, `Strength = 0,3`, **+1 uc**.
- **Rappel espacé** : `NextRecallUtc = LastRecall + {1 j, 3 j, 7 j}` selon le nombre de rappels réussis **[HYPOTHÈSE]**.
- **Fausseté évidente** : elle doute (« On my record, that's not how fire works. »), sans accuser.
- **Reconnaissance de personnes** : jamais. Une photo où paraît un visage est décrite « a human ».

### 6.3 Stockage et consentement
- **Serveur** : Postgres + pgvector, extraction asynchrone toutes les ~5 répliques (spec §9). **Activé seulement après le consentement « Mémoire »** (synapse de stade 1, niveau N0, permission explicite et révocable, voir §7).
- **Client** : **copie locale du carnet** (étiquettes et contenu) pour que les couches 0 à 3 puissent dire « Your cup is still the best ocean. » **hors ligne**, sans appel de modèle. **Même si la mémoire serveur est refusée, un carnet local minimal fonctionne** (mots et objets du jeu) ; le consentement ne concerne que ce qui part chez nous.
- **Droits** (nLPD suisse, RGPD, spec §5.3) : le joueur voit **tout** ce qu'elle sait, peut **modifier ou effacer une entrée**, **« tout oublier »**, et **exporter**. Les effacements sont **propagés au serveur** (accusé de réception, délai d'exécution affiché dans la feuille **[À JD : texte légal]**).
- **Jamais** : entraînement d'un modèle tiers avec ses souvenirs (API choisies où c'est exclu **par contrat**, **[À JD / à vérifier par fournisseur]**), partage des souvenirs d'un joueur avec un autre. **Apot commune** : seulement des enseignements **modérés et anonymes** ; l'Apot perso en hérite quelques-uns (`Origin = Inherited`).
- **Contexte envoyé au LLM** : **minimal** (3 souvenirs pertinents, état météo normalisé, heure, humeur). **Jamais** la ville, ni le nom, sauf souvenir `PlayerFact` non sensible que le joueur a lui-même enseigné ([01](01-meteo-lune-soleil.md), §3.6).

## 7. Permissions

### 7.1 Niveaux (spec §6.2) et plafond
```csharp
public enum PermissionLevel : byte { N0Internal, N1ReadApproved, N2ReversibleAction, N3Irreversible, N4Forbidden }
// plafond = min(niveau du stade, niveau accordé à la synapse, politique serveur)
```
- **N4 est interdit par construction** : `ToolRegistry` **rejette au démarrage** tout outil déclaré `N4Forbidden` ; **aucun chemin de code** pour un transfert autonome, une garde de clé privée, un trading ou un achat sans signature ; non configurable. Test unitaire A-B8.
- Niveaux maximaux par stade (spec §3) : stades 0 à 2 → N0 ; 3 et 4 → N1 ; 5 → N2 ; 6 → N3 (préparation seulement, **signature du joueur dans PayBox**).

### 7.2 Machine d'état d'une synapse

```
NotAsked ─▶ AskedInFiction ─▶ SheetShown ─▶ Granted(level, scopes, utc) ─▶ Revoked
                 │                 │                │
                 └──▶ Deferred ◀───┴──▶ Declined ───┘ (pas de nouvelle demande avant 7 jours [PROPOSITION])
```
- **`AskedInFiction`** : Apot demande dans la fiction (« can I look outside? »). **Rien n'est accordé à ce stade.**
- **`SheetShown`** : la **feuille de consentement réelle** (couche explicite, [02](02-couche-diegetique-sans-hud.md), §3.8) : texte exact, ce qu'elle lira, ce qu'elle ne fera jamais, bouton **Couper**. **Seule la feuille** accorde.
- **`Granted`** : jeton chiffré côté serveur (OAuth, **chiffrement au repos par KMS**, scopes minimaux, révocation en un geste, spec §6.5).
- **Disjoncteur** : 3 actions refusées ou échouées sur une synapse → elle **redescend d'un cran, visiblement** (« I'll ask before doing that again »).
- Les synapses (spec §6.3) : Mémoire (stade 1), Vision (2), Web (3), Agenda (4 lecture / 5 écriture), X (4/5), E-mail (4/5), **Wallet** (stade 6 + majorité prouvée + délai), Routines (6), Plugins MCP de la liste blanche (6). **Chaque synapse a une mini-quête de 1 à 2 minutes** qui apprend la leçon (spec §6.4).

### 7.3 Le wallet comme sous-machine
```csharp
public enum WalletState : byte { Absent, Rumor, MissionOpen, Recovered, Sealed, Open }

static class WalletGate
{
    public static bool CanOpen(in WalletFacts f) =>
        f.CryptoAllowedOnPlatform             // faux dans la build Steam : APOT_NO_CRYPTO
        && f.AdultProven                      // preuve de majorité (KYC MoonPay ou service PayBox), jamais l'âge déclaré
        && f.DaysSinceBirth >= 42 && f.ActiveDays >= 30
        && f.Stage >= 6;
}
```
- `Absent → Rumor` : stade 6 atteint **[PROPOSITION]** ; `Rumor → MissionOpen` : la mission de la capsule est proposée ([proposition](../design/proposition-mission-capsule-infiltration.md), **non validée**) ; `MissionOpen → Recovered` : module récupéré ; puis `Sealed` (conditions non remplies : Apot dit vrai « There is a pocket in my capsule I can't open yet. Grown-up stuff. ») ou `Open` (toutes conditions remplies).
- **Apot ne ment jamais** sur le wallet : si le joueur lui demande directement, elle répond vrai, à sa façon (spec §7.3 D.7) ; les CGU et la politique de confidentialité mentionnent **en clair** la création d'un wallet PayBox par compte et le jeton de naissance.
- **Aucune clé** chez Apot ni sur nos serveurs ; mode d'approbation PayBox **`always_approve`** (jamais `autonomous`) ; l'**écran de transaction** est celui de PayBox, **jamais** un décor.

## 8. Critères d'acceptation

| # | Critère | Méthode |
|---|---|---|
| A-B1 | **Simulation accélérée de 30 jours** (graine fixe, horloge simulée) sans joueur : aucune boucle bloquée ; aucun besoin ne reste `Critical` plus de 10 minutes de jeu en ligne ; au moins 8 routines distinctes tirées par jour ; jamais deux fois de suite la même | Test EditMode (`Apot.Behaviour` sans UnityEngine) |
| A-B2 | **Rattrapage hors ligne** : après 3 jours d'absence simulés, aucun besoin n'est `Critical`, le lien est ≥ plancher, aucune régression de stade, aucun message de faute | Test EditMode |
| A-B3 | **Charge** : 15 uc donnent le stade 1 ; plafond de 6 uc/jour sans IA (4 + 2) respecté après le jour 1 ; `Spike` non interruptible ; `Refractory` dure 10 min simulées | Test EditMode |
| A-B4 | **Routeur** : table de 40 cas (couche attendue selon moment, disponibilité IA, réseau, stock, quota L5) ; en `Paused` ou `Offline`, **aucun appel** aux couches 4 et 5 | Test EditMode |
| A-B5 | **Anti-répétition** : sur 5 000 tirages d'une même intention avec 20 variantes, aucune variante n'est répétée avant épuisement des variantes non vues sous 3 jours ; l'historique ne dépasse pas 500 entrées | Test de propriété |
| A-B6 | **Aucun écran d'erreur IA** : sous réseau coupé, délais d'attente simulés à 6 s et réponse invalide, le joueur voit toujours une ligne (couche 3) et aucune chaîne parmi `["error","unavailable","indisponible","timeout"]` | Test PlayMode avec faux serveur |
| A-B7 | **Schéma** : toute réponse non conforme au schéma `{dire, expression, animation, plan_outil?}` est jetée ; les noms d'`expression` et d'`animation` doivent exister dans les tables de la spec §10.4 et §10.5 | Test EditMode (fixtures fautives) |
| A-B8 | **N4 impossible** : aucun outil du registre n'est `N4Forbidden` ; tenter d'en enregistrer un fait échouer le démarrage ; aucun type n'expose de signature, de transfert ou d'achat autonome | Test d'architecture |
| A-B9 | **Plafond de permission** : pour 200 combinaisons (stade, niveau accordé, politique), le plafond calculé est le **minimum** des trois | Test de propriété |
| A-B10 | **Consentement** : une synapse ne passe à `Granted` **que** par `ConsentResolved` émis par la couche explicite ; aucun appel depuis `Apot.Presentation` ou `Apot.World` | Test d'architecture + test unitaire |
| A-B11 | **Disjoncteur** : 3 échecs consécutifs baissent la synapse d'un niveau et le journal l'enregistre | Test EditMode |
| A-B12 | **Mémoire** : `pErreur` décroît avec `Strength` ; confirmer renforce ; corriger réécrit et donne 1 uc ; « tout oublier » vide le carnet local et émet une demande d'effacement serveur avec accusé | Test EditMode + faux serveur |
| A-B13 | **Wallet** : `WalletGate.CanOpen` est faux si l'une des 5 conditions manque (32 combinaisons) ; en build `APOT_NO_CRYPTO`, `WalletState` ne dépasse jamais `Recovered` | Test EditMode + test de build |
| A-B14 | **Filtre de sortie** : 100 cas de test (prix, conseil financier, promotion de $APOT, identification de visage, conseil médical, affiliation à Neuralink) sont tous remplacés par la couche 3 | Test EditMode, fixtures de `A-POT/evals/probes.yaml` en complément |
| A-B15 | **Locomotion** : sur le Deck et le Fold, vitesse du pied au sol < 5 cm/s pendant l'appui (patinage) sur le parcours de test de `Test_PerfSlice` ; l'IK de pieds ne casse pas la jambe de plus de 2 cm | Essai sur appareil (valeurs = **HYPOTHÈSES**) |
| A-B16 | **Coût CPU** de `Apot.Behaviour` < 0,2 ms par image en moyenne sur le Fold (**HYPOTHÈSE**) | Essai de performance ([03](03-squelette-projet-unity.md), §7) |
| A-B17 | **Doigts** : tout clip et toute pose générée par le jeu laisse **4 doigts** par main (pouce compris) ; un validateur du rig échoue sinon | Test d'éditeur (rig) |

## 9. Livraison par étapes (aucune dépense)

1. `Apot.Core` + `Apot.Behaviour` : besoins, humeur, charge, sélecteur de routines, machine à états, **sans UnityEngine** ; tests A-B1 à A-B3.
2. `Apot.Dialogue` : couches 0 à 3, routeur, anti-répétition, **faux serveur** pour 4 et 5 ; tests A-B4 à A-B7. **Aucun appel à un vrai LLM.**
3. `Apot.Memory` : carnet local, effacement ; tests A-B12.
4. Permissions et feuille explicite ; tests A-B8 à A-B11.
5. Animation : `Animator Controller`, espaces de mélange, IK de pieds sur le rig actuel (corps seulement) ; essais A-B15.
6. **Bloqué par le rig** : visage, regard, capuche et cordons (trois chantiers d'environ 20 jours, plan §9).
7. Serveur réel et LLM : **spécification** et **go de JD** (compte, carte, coûts) avant tout appel.

## 10. Points ouverts et incohérences

- **[À JD]** fournisseur et modèle (spec Q10, Q13) ; compte et carte ; textes légaux (juriste suisse) ; langues de la banque de variantes ; **relecture de la banque** (le vrai coût est humain).
- **[À JD]** quota L5 par jour (gratuit / Apot+) ; plafond de 500 $ par mois et plafond dynamique.
- **Persona du jeu** (notée dans la spec v0.6.3, confirmée t623u, 6 déc. 2026) : Apot est **féminine (« elle »)** partout, y compris dans `A-POT/docs/CORE.md` (modifié sur autorisation JD). Version enfant pour tous les âges dans le jeu. Le registre rude du compte X (`CORE.md`, `BOUNDARIES.md`) **reste hors du prompt du jeu** (ton, pas le genre). Un `SOUL.md` adapté au jeu pourra être écrit plus tard.
- **Incohérence : un témoin ou une enfant.** `memory/CANON.md` C7 (« ambiguë : envoyée ou partie ? ») et le film (« enfant, curieuse, maladroite, **pas** un inspecteur ») s'accordent mal avec « witness qui dit les choses sans flatterie » ; le design règle cela par « la témoin franche affleure sous la petite alien ». **Aucune réplique ne doit contredire** que l'envoi était **accidentel** (`01_CANON/STORY_WORLD.md`).
- **Incohérence : « Apot ne quitte jamais le grenier »** (JD, 23 nov.) contre `spec §7.10` (« sortie nocturne : elle part en mission et revient avec un objet ») : à reformuler (elle « part » = hors champ, par le trou ou la trappe ?). **[À JD]**
- **Incohérence : hauteur d'Apot** : voir [03](03-squelette-projet-unity.md), §9. Les longueurs de jambe de l'IK (§3.5) en dépendent.
- **[À VÉRIFIER]** Animation Rigging sur le profil Android choisi (coût de l'IK) ; `NavMeshLink` avec clips d'escalade ; durée réelle d'une réponse cloud.

### Option à évaluer, pas décidée : Grok pour les couches 4 et 5

> **Statut : option notée, aucune décision.** Le modèle mixte du §4.1 ne change pas : couches 0 à 3 locales et sans modèle, couches 4 et 5 dans le cloud, pas de modèle local au lancement.

- **D'où ça vient** : JD, 29 nov. 2026, vers 22:00 (Europe/Zurich) : « concernant le LLM de Apot, vu que c'est dans l'univers d'Elon Musk aussi, on pourra peut-être envisager l'usage de Grok ».
- **Ce que c'est** : Grok est un **candidat possible** pour la couche 4 (petit modèle), la couche 5 (grand modèle), ou les deux. Rien n'est choisi : le fournisseur et le modèle restent **[À JD]** (spec Q10 et Q13, ce §10). La spec et le brainstorm §8 citent déjà des modèles et tarifs xAI comme **hypothèses de calcul**, pas comme un choix ; cette option ne les confirme pas et n'y ajoute aucun chiffre.
- **À comparer plus tard, avec les autres candidats** :
  1. **Voix et persona** : passer les mêmes sondes de persona que les autres modèles (`evals/probes.yaml`, brainstorm §8), en version enfant pour tous les âges (§0) ; garde-fous du §4.5 et sortie JSON validée par schéma (§4.2).
  2. **Coût** : remesuré sur les répartitions du §4.1 et le coupe-circuit (spec §7.7), au moment de l'essai ; aucun prix n'est fixé ici.
  3. **Conditions d'usage** : âges minimum et usage par des mineurs (spec §12, risque 6b), contenu, conservation des données, risque de retrait de modèle (brainstorm §8).
  4. **Cohérence avec le lore et les règles** : un clin d'œil à « l'univers » ne doit rien affirmer. Le projet **n'est pas affilié à Neuralink** (lignes rouges de `CORE.md`, §0) et on **n'affirme aucune affiliation avec xAI**. Aucune réplique ni page ne présente Grok comme partenaire.
- **Ce qui ne change pas** : le routeur de modèles isole le fournisseur (brainstorm §8), donc l'option peut s'évaluer sans toucher au client. **Rien n'est branché**, aucun compte n'est ouvert, aucun appel n'est fait ; l'étape 7 du §9 (serveur réel, go de JD) s'applique.
