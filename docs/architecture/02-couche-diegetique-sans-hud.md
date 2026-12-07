# Architecture 02 : couche diégétique (sans HUD) et couche explicite minimale

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.

> **Statut : spec d'implémentation, brouillon du 29 nov. 2026 (Europe/Zurich).** Rien n'est construit. Elle développe la section 5 de [`decisions_brainstorm.md`](../plan/decisions_brainstorm.md) (« Porteurs diégétiques et couche explicite minimale », décision ferme sur le principe, détails à valider) pour **Unity 6 + URP**, Steam Deck, PC et Fold. Cadre de JD : ultra-réalisme, ultra-immersion, **aucune UI visible** dans le jeu courant.
>
> **Étiquettes** : **[SOURCE]** lu sur une page officielle ; **[PROPOSITION]** choix de ma part ; **[HYPOTHÈSE]** estimation non mesurée ; **[À JD]** décision de JD ; **[À VÉRIFIER]** non confirmé. Les objets porteurs précis de chaque pièce restent à fixer **avec Bender** (point resté ouvert dans le brainstorm).

## 1. Règles

| # | Règle | Origine |
|---|---|---|
| R1 | **Pas de HUD** : aucune barre, jauge, icône ni compteur flottant dans le jeu courant. La vie, le soin, les missions, les boîtes, les dialogues et les notifications passent par le **monde**. | cadre de JD, brainstorm §5 |
| R2 | **Couche explicite minimale**, limitée à six familles : **consentement et permissions**, **argent**, **légal et âge**, **réglages et accessibilité**, **chances des boîtes**, **sous-titres**. Rien d'autre n'y entre sans décision de JD. | brainstorm §5, « Décision » |
| R3 | **Aucun élément de décor n'imite jamais un écran de consentement ou de paiement.** Règle de **sécurité**, pas de style (§6). | brainstorm §5, « Principe » |
| R4 | **Tout ce qui engage JD ou le joueur** (argent, permission, donnée personnelle, suppression) se fait dans la couche explicite, **jamais en touchant un objet du monde**. | spec §6, §7.3 |
| R5 | **Le joueur peut toujours tout faire sans lire de texte écrit** : un état important a au moins **deux canaux** parmi geste d'Apot, objet, lumière, son, vibration (§7). | accessibilité |
| R6 | **Aucune pression** : pas de compte à rebours, pas de culpabilisation, pas de notification de série le soir. | spec §4.3, §4.7 D |
| R7 | **Apot ne ment jamais** sur ce qu'elle fait de ses données ni sur le wallet. | spec §6, §7.3 D.7 |
| R8 | **Tout événement de jeu passe par un bus unique** (`GameEvents`, §2.2) ; aucun système n'écrit dans l'interface d'un autre. | architecture |

## 2. Modèle

### 2.1 Types (assembly `Apot.Presentation`, voir [03](03-squelette-projet-unity.md))

```csharp
namespace Apot.Presentation
{
    public enum CarrierKind : byte
    {
        BodyLanguage,   // posture, expression, regard d'Apot
        WorldObject,    // objet manipulable du grenier
        WorldPaper,     // papier, polaroïd, autocollant, page de carnet en espace monde
        LightSound,     // lumière, son, vibration
        HoodECG         // la ligne ECG dorée de la capuche (charge)
    }

    public enum SystemId : byte { Care, Charge, Missions, SignalBoxes, Wallet, Dialogue, Notifications, Synapses, Payment, Legal, Settings }

    /// <summary>Description d'un porteur : un ScriptableObject par couple (système, état).</summary>
    [CreateAssetMenu(menuName = "Apot/Presentation/Carrier Def")]
    public sealed class CarrierDef : ScriptableObject
    {
        public SystemId System;
        public string   StateId;                  // p. ex. "hunger.low"
        public CarrierKind[] Channels;            // au moins 2 (règle R5)
        public AnimationClip BodyClip;            // facultatif
        public GameObject WorldPrefab;            // facultatif
        public AudioCue Sound;                    // facultatif, voir §7
        public HapticCue Haptic;                  // facultatif, voir §7
        public string SubtitleKey;                // clé de table de localisation, jamais de texte en dur
        public string HintKey;                    // « indice » d'accessibilité, éteint par défaut
        public bool   ExplicitLayerOnly;          // vrai pour paiement, légal, réglages
    }
}
```

### 2.2 Bus d'événements (assembly `Apot.Core`)

Événements immuables (`readonly struct`), sans référence à l'interface :

```csharp
public readonly struct NeedChanged        { public readonly NeedKind Need; public readonly NeedLevel Level; }
public readonly struct ChargeChanged      { public readonly float MembraneMv; public readonly int Stage; public readonly bool Spiked; }
public readonly struct MissionStateChanged{ public readonly string MissionId; public readonly MissionState State; public readonly int Stars; }
public readonly struct SignalBoxGranted   { public readonly string BoxId; public readonly string Source; }
public readonly struct SignalBoxOpened    { public readonly string BoxId; public readonly string TableVersion; }
public readonly struct WalletStateChanged { public readonly WalletState State; }
public readonly struct DialogueLine       { public readonly string LineId; public readonly Layer SourceLayer; public readonly string SubtitleKey; }
public readonly struct ConsentRequested   { public readonly SynapseId Synapse; public readonly PermissionLevel Level; }
public readonly struct ConsentResolved    { public readonly SynapseId Synapse; public readonly bool Granted; public readonly long UtcUnix; }
public readonly struct NotificationDue    { public readonly NotifKind Kind; }

public enum NeedKind  : byte { Hunger, Thirst, Hygiene, Sleep, Toilet, Boredom }
public enum NeedLevel : byte { Fine, Low, Critical }
public enum WalletState : byte { Absent, Rumor, MissionOpen, Recovered, Sealed, Open }  // voir §4.4 et [04]
```

Chaque système **publie**, la couche de présentation **s'abonne**. Les événements `ConsentRequested` et `ConsentResolved` ne sont lus **que** par la couche explicite et le moteur de règles ; aucun objet de décor ne s'y abonne.

## 3. Système par système

Les colonnes « Déclencheurs » s'appuient sur les seuils de la spec ; **tous les seuils numériques sont des [HYPOTHÈSES]** à équilibrer en test (spec §3.1).

### 3.1 Soins (faim, soif, propreté, sommeil, toilettes, ennui)

| | |
|---|---|
| **Porteur diégétique** | **Langage du corps d'Apot** : moue, capuche baissée, dos tourné, ventre qui gargouille ; elle va **seule** vers le frigo, l'évier, le lit. Le joueur touche **l'objet** (frigo, bol, savon, lit, porte de la salle de bain). **Pas de barres** : les « petites jauges » de la spec deviennent des **états visibles**. |
| **Déclencheurs** | Chaque besoin a un niveau interne continu 0..100 et trois niveaux publiés : `Fine` (≥ 40), `Low` (15 à 39), `Critical` (< 15) **[HYPOTHÈSE]**. Événement `NeedChanged` à chaque passage de seuil seulement. `Low` : geste discret toutes les ~90 s (regard vers l'objet). `Critical` : va vers l'objet, mime, boude (`pout`) mais **ne souffre pas** : pas de mort ni de régression (spec §3). |
| **Accessibilité** | Option « **indices** » (éteinte par défaut) : halo doux sur l'objet concerné ; **jamais un nombre**. Doublage par un son distinctif par besoin (gargouillis, bâillement, clapotis) et une **vibration courte** (§7). Sous-titre facultatif décrivant le geste (« Elle regarde le frigo »). Ne repose jamais sur la couleur seule. |

### 3.2 Charge et stade (le seuil, la membrane)

| | |
|---|---|
| **Porteur** | **La ligne ECG dorée sur l'avant de la capuche** (canon). Luminosité et rythme encodent la charge : `pulseHz = lerp(0.6, 1.8, charge01)`, `emission = lerp(0.2, 1.0, charge01)` **[HYPOTHÈSE]** ; le spike l'illumine en 6 à 8 s puis période réfractaire (spec §2.2). |
| **Déclencheurs** | `ChargeChanged` ; `Spiked = true` à −55 mV. |
| **Accessibilité** | Le **rythme** (pas seulement la couleur ni la luminosité) porte l'information ; son discret de « bip cardiaque » activable ; vibration douce au spike. |
| **Incohérence à régler** | L'ECG n'existe que **sur la capuche relevée** dans `apot_v9` (`APOT_09_Emblem_ECG_Hood` est dans l'état `hood_up` ; la capuche abaissée n'a pas d'ECG). Si Apot a la capuche baissée, **le porteur de la charge disparaît**. **[PROPOSITION]** : un ECG de secours sur la nuque de la capuche baissée, ou une capuche relevée par défaut dans toutes les scènes de jeu. **[À JD / Bender]** |

### 3.3 Missions

| | |
|---|---|
| **Porteurs** | **Objets du lieu** : jumelles et carnet à la fenêtre, fiche de recette sur le frigo, faisceau qui balaie les vitres, lampe tenue par le joueur. **Résultats** (1 à 3 étoiles) en **polaroïds ou autocollants collés au mur**. |
| **Déclencheurs** | Une mission est **proposée** par un objet qui change d'état (jumelles posées sur le rebord, fiche sur le frigo) ou par un geste d'Apot (elle tire le joueur vers la fenêtre) ; **jamais** une fenêtre modale. `MissionStateChanged` : `Offered → Active → Succeeded | Failed → Archived`. Un échec **n'enlève rien** (spec §4.5). |
| **Accessibilité** | Les missions rythmées doivent avoir un **mode sans limite de temps** (option) ; les indices visuels doublés par le son. Contrastes : un objet de mission porte toujours un **contour lumineux** activable. |
| **Mission du wallet** | Voir [`proposition-mission-capsule-infiltration.md`](../design/proposition-mission-capsule-infiltration.md) et §3.5. |

### 3.4 Boîtes à signal

| | |
|---|---|
| **Porteur** | Un **objet** qui apparaît dans la pièce (bip, lueur) ; ouverture animée en un geste ; **les chances sont imprimées sur une étiquette collée à la boîte**, lisible en zoom. |
| **Déclencheurs** | `SignalBoxGranted` (à la réussite d'une activité, plafond 5 par jour, spec §4.7 B) ; la boîte reste disponible **7 jours** puis est rangée sans perte. Pas de compte à rebours visible. |
| **Couche explicite** | Un **panneau « Les chances »** complet, accessible depuis la boîte (appui long sur l'étiquette) **et** depuis les réglages : c'est **un engagement du design**. Il affiche les chances, le bonus de série en cours et, pour le légendaire, la réserve restante (spec §4.7 B et §7.8). Le contenu vient de la **table versionnée** (`TableVersion`) déjà utilisée pour le tirage, jamais d'un texte écrit à part (garantie de cohérence : critère A-D5). |
| **Accessibilité** | Les chances sont lisibles en **texte réel**, pas seulement sur la texture de l'étiquette (l'étiquette 3D est un résumé ; le panneau est la source de vérité). Taille minimale du panneau : §6.3. |
| **Interdits** | Aucune boîte payante ou donnée en échange d'un paiement, aucune animation de « presque gagné », aucun son de victoire plus fort pour une rareté (spec §4.7). |

### 3.5 Wallet (la capsule et son module)

| | |
|---|---|
| **Porteur diégétique** | **La capsule de voyage** reste l'objet porteur (JD, 29 nov.). Le wallet **n'est pas découvert au début** ; il passe par le **module récupéré** dans la capsule (mission proposée), qui devient **un petit objet fait maison** dans le grenier (règle « fait maison ou CC0 » des objets liés à une valeur). |
| **Déclencheurs** | `WalletStateChanged` : `Absent → Rumor → MissionOpen → Recovered → (Sealed | Open)`. Conditions d'ouverture inchangées : **majorité prouvée + 6 semaines dont 30 jours actifs + stade 6** (spec §7.3 D). Sans les conditions : **`Sealed`**, et Apot répond vrai (« There is a pocket in my capsule I can't open yet. Grown-up stuff. It's real, and it's yours later. »). |
| **Couche explicite** | **Tout le détail d'une transaction et la confirmation** se font dans **PayBox (passkey)**, écran lisible, **jamais habillé en décor**. Cette fonction est **absente de la build Steam** (décisions_brainstorm, « Trois découvertes » n° 1) : dans cette build, `WalletState` reste ≤ `Recovered` et le module est un **souvenir** sans fonction. |
| **Accessibilité** | La révélation se joue par le **geste** (Apot ouvre le module) et un **sous-titre** ; les montants et adresses ne sont **jamais** montrés dans le monde. |
| **Interdit** | Aucun prix, solde ni cours affiché dans le monde ; Apot ne parle pas de prix (« I don't do prices. ») ; jamais de lien entre un achat et le $APOT (spec §7.3 F). |

### 3.6 Dialogues

| | |
|---|---|
| **Porteurs** | **Voix d'Apot** (sa langue, « noru ») ; **apartés écrits à la main** (polices manuscrites, **Caveat** et **Patrick Hand**, inventaire E24/E25) sur papiers, pages de carnet, autocollants, **en espace monde** (E13/E15) ; **choix multiples** (couche 2) comme **papiers ou autocollants posés devant elle**. |
| **Déclencheurs** | `DialogueLine` publié par le moteur de dialogue ([04](04-comportement-apot-llm-memoire.md), §4). Les choix s'affichent comme **2 à 4 papiers** ; il n'y a **jamais de limite de temps** sur un choix. |
| **Couche explicite : sous-titres** | **Proposés au premier lancement** (sa langue demande une traduction), activables à tout moment : taille (3 tailles), fond (opaque semi-transparent), position (bas, ou près d'Apot). Un sous-titre décrit aussi les **sons importants** (« [tonnerre] », « [la boîte bipe] »). |
| **Accessibilité** | Le texte écrit en monde a **toujours** un équivalent sous-titre ou lecteur d'écran ; police de secours **lisible** (option « police simple », p. ex. une police sans empattement sous licence libre) ; contraste ≥ 4,5:1 pour tout texte [WCAG 2.2, critère 1.4.3 ; norme connue, non rouverte pour ce document]. |

### 3.7 Notifications

| | |
|---|---|
| **Porteur dans le jeu** | Apot **vient à la vitre**, **tape sur l'écran** (la vitre de l'appareil, quatrième mur léger), la **lampe clignote** ; pas de pastille ni de compteur. |
| **Notifications du système** | Texte **neutre**, jamais culpabilisant, par exemple « Elle t'attendait. » ; **au plus une par jour** **[HYPOTHÈSE]**, jamais entre 21:00 et 09:00 heure locale, **aucune pour une série** (spec §4.7 D). |
| **Autorisation** | **Android 13 et plus** : permission d'exécution `POST_NOTIFICATIONS` [à relire dans la documentation Android : non rouvert pour ce document], demandée **dans la couche explicite**, après un premier moment de jeu et jamais au démarrage ; **refus = aucune relance**. **Steam** : aucune notification système (le jeu est lancé volontairement). |
| **Déclencheurs** | `NotificationDue` publié par un planificateur local ; annulé dès que le joueur ouvre le jeu. |
| **Accessibilité** | Texte réel, localisé, sans emoji obligatoire ; le canal Android a un nom lisible dans les réglages système. |

### 3.8 Permissions et synapses (mémoire, web, agenda, X, e-mail)

| | |
|---|---|
| **Porteurs** | La **demande se joue dans la fiction** (Apot : « can I look outside? »). La page « Ses synapses » est **habillée comme son carnet** : on y **lit** l'état (allumé, éteint, ce qu'elle a fait) en papier et autocollants. |
| **Couche explicite** | Le **consentement réel** s'affiche dans une **feuille système** (§5) avec **le texte exact** (ce qu'elle lira, ce qu'elle ne fera jamais, bouton **Couper**). Le carnet **ne contient aucun bouton qui accorde ou retire une permission** : il **ouvre** la feuille. **« Ce qu'Apot a fait »** (journal horodaté) est consultable depuis cette feuille. |
| **Mémoire** | « Ce qu'Apot sait de moi » : liste de souvenirs, effaçables un à un, plus « tout oublier » : **une feuille explicite** (conforme au droit d'accès et d'effacement, spec §5.3). Voir [04](04-comportement-apot-llm-memoire.md), §6. |

### 3.9 Paiement
Aucun porteur diégétique. **Feuille de paiement de la plateforme** (Steam Wallet, Google Play Billing), explicite par construction (décisions_brainstorm, « Trois découvertes » n° 3). Les articles (Apot+, cosmétiques, cadeaux) se parcourent dans **un seul écran « Boutique » de la couche explicite**, avec prix en monnaie réelle, **sans** compte à rebours, sans prix barré fictif (spec §7.3 F). Un article **acheté** apparaît ensuite **comme un objet dans le monde** (cadeau posé dans le grenier, tenue sur Apot).

### 3.10 Légal, âge, réglages
- **Légal et âge** : conditions d'utilisation, confidentialité, âge : **au premier lancement et dans les réglages** ; **suppression du compte dans l'application** (exigence Apple relue par le brainstorm, utile aussi à Google Play **[À VÉRIFIER]**). **Textes à faire écrire par un juriste suisse**, pas par nous.
- **Réglages** : volume, langue, **sous-titres**, accessibilité (indices, daltonisme, haptique, taille du texte, mouvement réduit), mode météo ([01](01-meteo-lune-soleil.md), §4), journal, **effacement des souvenirs**, crédits.
- **Accès aux réglages** : **un geste caché** : sur Fold, appui long à deux doigts ; sur Deck, **bouton Menu** ; **[PROPOSITION]** un second accès **non caché** pour l'accessibilité (voir §7.5), parce qu'un geste caché n'est pas accessible.

## 4. Couche explicite minimale : contrat

### 4.1 Feuilles autorisées
```csharp
public enum SheetKind : byte { Consent, Payment, Legal, Age, Settings, Subtitles, Odds, Memory, WalletPayBox, AccountDeletion }
```
Toute autre feuille est **interdite** par un test d'architecture (A-D1).

### 4.2 Comportement commun
- **Plein écran ou feuille opaque** sur le Fold replié ; **panneau opaque** (jamais translucide) sur écran large.
- **Met le monde en pause** (aucune animation de gameplay ne continue derrière, la musique baisse) pour qu'on ne la confonde pas avec un élément du jeu.
- Se ferme **uniquement** par un bouton **réel** de la feuille ; un tap sur le décor ne la valide ni ne la ferme.
- Une feuille de **consentement** ou de **paiement** n'apparaît **que** sur une action explicite du joueur ou sur la suite directe d'une demande en fiction qu'il vient d'accepter ; **jamais** pendant un geste de jeu en cours (anti-tap accidentel) : délai de **700 ms** de désactivation des boutons à l'ouverture **[HYPOTHÈSE]**.
- **Chaque feuille est localisée** par clés (`en`, `fr` en premier **[À JD pour les langues]**).

### 4.3 Tailles minimales (Fold replié compris)
- Texte courant ≥ **16 sp** sur mobile ; **cibles tactiles ≥ 48 dp** (recommandation Android) ; **jamais sous 24 × 24 px CSS** (WCAG 2.2, critère 2.5.8) [WCAG 2.2 et recommandations Android ; non rouverts]. Sur Deck : texte ≥ **18 px à 1280 × 800** à distance de lecture **[HYPOTHÈSE]**.
- Contraste texte/fond ≥ **4,5:1** (3:1 pour les grands textes) [WCAG 2.2 ; non rouvert].

### 4.4 Mise en œuvre Unity
- **UI Toolkit** (Unity 6, `UIDocument`) pour la couche explicite : une seule pile, thèmes en USS, adaptation aux écrans par `PanelSettings` (échelle). Le monde utilise **TextMeshPro** en espace monde. Les deux ne partagent **ni police, ni palette, ni feuille de style** (§6).
- Assemblage : `Apot.Explicit` (couche explicite) ne référence **aucun** assembly de contenu de monde ; `Apot.Presentation` (monde) ne référence **pas** `Apot.Explicit`. La seule passerelle est une **interface** `IExplicitLayer { Task<ConsentResult> RequestConsent(ConsentSpec spec); … }` appelée par les moteurs de règles.

## 5. Contrat visuel de la couche explicite (anti-hameçonnage)

| Élément | Couche explicite (réelle) | Monde (décor, papiers, objets) |
|---|---|---|
| Police | **Une police système réservée** (sans empattement, licence libre, p. ex. **Noto Sans** ou **Inter**, OFL) | **Jamais** cette police ; polices manuscrites et textures uniquement |
| Palette | Gris neutres, texte noir ou blanc, **un seul** accent réservé (bleu `#2F6FED` **[PROPOSITION]**) | **Interdit** d'utiliser l'accent et la palette neutre sur un élément qui ressemble à une feuille |
| Forme | Rectangle à coins arrondis uniformes, bordure fine, **barre de titre** « Système » | Jamais de rectangle à coins arrondis uniformes avec barre de titre |
| Boutons | Libellés réels : « Autoriser », « Couper », « Payer », « Annuler », « Accepter » | **Aucun** objet ne porte ces libellés |
| Vocabulaire | Consentement, paiement, prix, devises, « $ », « CHF », « EUR », « USDC », « wallet », « clé », « signature » | **Interdit** sur tout papier, autocollant, polaroïd ou texture du monde (sauf mots racontés par Apot, sans bouton) |
| Position | Centré, opaque, bloque le monde | Jamais plein écran ni bloquant |
| Origine | **Seul** le moteur de règles ou le joueur l'ouvre | Aucun objet ne l'ouvre en réponse à un « tap sur un faux bouton » |

## 6. La règle : aucun décor n'imite un consentement ou un paiement

**Énoncé** : *aucun élément du monde (papier, carnet, polaroïd, autocollant, objet, texture, écran de télévision ou d'ordinateur du grenier, lumière, animation) ne doit pouvoir être pris pour une feuille de consentement, de paiement, de permission ou de connexion, ni avoir un comportement de bouton qui accorde, retire, paye ou signe.*

Mise en œuvre vérifiable :
1. **Étiquette de contenu** : tout asset de texte du monde (`WorldPaperDef`, textures de papier, TMP en espace monde) porte un champ `ContentClass` = `Narrative | Instruction | Odds`. `Odds` n'est permis que pour l'étiquette des boîtes.
2. **Liste de mots interdits** (`forbidden_world_terms.json`, §6.1 ci-dessous) : un **test d'éditeur** parcourt toutes les tables de localisation du monde et les `TMP_Text` des prefabs en espace monde et **échoue** si un mot de la colonne « Vocabulaire » du §5 apparaît hors d'un récit d'Apot sans bouton.
3. **Aucun `Button`, aucun `Interactable` de monde ne publie `ConsentResolved`** ni n'appelle `IExplicitLayer` : test d'architecture (A-D2).
4. **Écrans du grenier** (télé, ordinateur, téléphone de Lou si modélisés) : leur contenu est **une vidéo ou une texture figée** ; aucune interface fonctionnelle ; **aucun formulaire**.
5. **Revue manuelle** à chaque nouvelle texture de papier : une case dans la liste de contrôle du pipeline ([03](03-squelette-projet-unity.md), §6).
6. **Apot dit « can I look outside ? » ; la feuille dit « Autoriser l'accès au web ? »** : les deux ne sont **jamais fusionnées** et la feuille ne **reprend jamais** le ton ou la police d'Apot.
7. **Un enfant ou un tiers** ne peut pas déclencher un consentement par erreur : feuilles de consentement et de paiement ouvertes **seulement** par le joueur, avec délai de 700 ms et bouton de refus **aussi visible** que celui d'acceptation (pas de motif sombre).

### 6.1 `forbidden_world_terms.json` (extrait de format)
```json
{ "schema": 1,
  "terms": ["autoriser","accepter","payer","paiement","prix","wallet","portefeuille","USDC","CHF","EUR","$","signature","signer","clé privée","consentement","permission"],
  "allowInApotSpeechWithoutButton": ["wallet"],
  "scope": "world-space-text" }
```
*(La liste finale est à établir en français et en anglais ; le mot « wallet » reste permis dans une réplique racontée d'Apot parce que la spec le prévoit.)*

## 7. Accessibilité

### 7.1 Sous-titres
- **Première ouverture** : une feuille propose les sous-titres (oui par défaut pour les langues autres que celle de l'appareil **[PROPOSITION]**).
- Contenu : paroles d'Apot (sa langue, avec traduction), voix hors champ, **descriptions des sons** significatifs. Chaque ligne a un **identifiant** (`LineId`) qui sert aussi de clé de test.
- Aucun sous-titre ne **limite** le temps de lecture : il reste jusqu'au tap ou 5 s + 60 ms par caractère **[HYPOTHÈSE]**.

### 7.2 Daltonisme
- **Principe** : ne jamais encoder une information **par la couleur seule** : rythme (ECG), forme, geste, son.
- **Option** « mode daltonien » : change la **teinte** des halos et de l'ECG (palette sûre pour la protanopie, la deutéranopie et la tritanopie, p. ex. jaune/bleu), et **ajoute un motif** (pointillé, rayure) aux contours d'objets interactifs. Les teintes exactes sont à valider par un test avec un simulateur de daltonisme sur captures **[PROPOSITION]** ; **aucune** n'est « canon visuel » (l'ECG reste doré par défaut, canon JD).
- L'or de l'ECG doit rester **distinguable de la peau** par la luminosité (contraste ≥ 3:1, WCAG 1.4.11).

### 7.3 Haptique (Fold et Deck)
- **Fold (Android)** : vibrations courtes (10 à 40 ms) pour : spike (motif croissant), boîte qui bipe (double tap), tonnerre (grondement bas 120 ms), faim critique (pouls lent). **API** : `android.os.VibrationEffect` via un petit plugin natif ; `Handheld.Vibrate()` d'Unity est trop grossier (durée fixe) **[À VÉRIFIER dans la documentation Unity 6]**. Respecter le **réglage système** de vibration et un réglage de force dans le jeu.
- **Deck** : retour par la **manette** (`Gamepad.SetMotorSpeeds` du Input System) **[À VÉRIFIER sur le Deck réel : support du grondement par Steam Input]** ; désactivé par défaut hors usage gamepad.
- **Fold plié ou déplié** : la **posture** (plié, mi-plié, déplié) change la mise en page des feuilles ; Unity n'expose pas nativement les pliures : passer par **Jetpack WindowManager** via un plugin **[À VÉRIFIER]**. Tant que ce n'est pas fait, le jeu traite l'écran comme un écran plein en cours de rotation et adapte la mise en page à `Screen.safeArea` et `Screen.width/height`.
- Toute haptique est **doublée** par un son ou un geste (R5) et **désactivable** ; jamais de vibration longue ou continue.

### 7.4 Mouvement et photosensibilité
- Option **mouvement réduit** : amortit les secousses de caméra, supprime les flashs d'orage (remplacés par un éclaircissement doux). **Aucun flash > 3 par seconde** [WCAG 2.2, critère 2.3.1 ; non rouvert].
- La foudre ([01](01-meteo-lune-soleil.md), §8.3) respecte cette règle : pic unique de 220 ms, pas de scintillement.

### 7.5 Entrées
- **Fold** : toucher (toucher le sol → elle y va, toucher un objet, glisser pour déplacer, pincer pour zoomer, appui long = caresse ; spec first-10 §1.7).
- **Deck** : le jeu doit être jouable **à la manette ET à l'écran tactile** du Deck ; **schéma Steam Input non défini à ce jour** : **[À JD / Bender]** à spécifier (curseur manette, bouton « agir », zoom). Plateforme sans lecteur d'écran fourni par nous au lancement ; **[À VÉRIFIER]** l'état de l'accessibilité native d'Unity 6 pour les lecteurs d'écran.
- Accès aux réglages **non caché** : un objet du monde (« ses affaires » ? **[PROPOSITION]**) n'est **pas** acceptable (ce serait un décor qui ouvre une feuille système) : on ajoute plutôt, sur la **feuille d'accueil** et le **menu de pause** du système (Deck : bouton Menu), l'entrée « Réglages ».

## 8. Critères d'acceptation

| # | Critère | Méthode |
|---|---|---|
| A-D1 | Aucune feuille explicite hors `SheetKind` ; ajouter une feuille exige de modifier l'énumération et ce document | Test d'architecture (réflexion sur les types d'`Apot.Explicit`) |
| A-D2 | **Aucun type de `Apot.Presentation` ne référence `Apot.Explicit`** ; aucun composant du monde n'appelle `IExplicitLayer` ni ne publie `ConsentResolved` | Test d'architecture + `asmdef` |
| A-D3 | Aucun HUD : une capture à 30 instants de jeu courant (hors réglages) ne contient **aucun** élément de la couche explicite ; aucune barre, aucun nombre | Test visuel automatisé (liste d'éléments UI actifs vide) + revue |
| A-D4 | Chaque `CarrierDef` a **≥ 2 canaux** (R5) ; test en éditeur | Test d'éditeur |
| A-D5 | Le panneau « Les chances » affiche **exactement** la table versionnée utilisée par le tirage (comparaison de hachage) ; la boîte et les réglages ouvrent le **même** panneau | Test EditMode |
| A-D6 | Aucun terme interdit du §5 dans les textes du monde (liste `forbidden_world_terms.json`) | Test d'éditeur sur les tables de localisation et les prefabs |
| A-D7 | Une feuille de **consentement** ou de **paiement** ne s'ouvre jamais pendant un geste de jeu ; ses boutons sont inactifs 700 ms ; le refus est au moins aussi grand et contrasté que l'acceptation | Test PlayMode |
| A-D8 | Toute feuille respecte les tailles minimales du §4.3 sur le Fold replié (écran de couverture) **[résolution exacte du Fold à documenter par JD]** et sur le Deck | Capture sur appareil |
| A-D9 | **Sous-titres** : 100 % des lignes de dialogue enregistrées ont une clé de sous-titre ; un test échoue sinon | Test d'éditeur |
| A-D10 | **Daltonisme** : sur captures simulées (protanopie, deutéranopie, tritanopie), l'ECG et les objets interactifs restent **distinguables par forme, rythme ou contour** | Revue sur captures |
| A-D11 | Aucun flash > 3 Hz ; **mouvement réduit** supprime les flashs d'orage | Analyse de séquence (outil PEAT ou équivalent **[À VÉRIFIER]**) |
| A-D12 | Notifications : au plus 1 par jour, rien entre 21:00 et 09:00, aucune de série, aucune sur Steam ; **aucune demande de permission** avant le premier moment de jeu | Test PlayMode |
| A-D13 | Wallet : dans la build **Steam**, aucun code de wallet n'est compilé (symbole de compilation `APOT_NO_CRYPTO`) ; `WalletState` ≤ `Recovered` | Test de build |
| A-D14 | Aucun prix, solde, cours ni « $APOT » dans le monde ni dans les sous-titres d'Apot | Test d'éditeur (mêmes listes) |

## 9. Points ouverts

- **[À JD / Bender]** porteur de la charge quand la capuche est baissée (§3.2).
- **[À JD / Bender]** schéma d'entrée Deck (manette + tactile).
- **[À JD]** langues au lancement ; texte de la feuille d'opt-in météo ; textes légaux (juriste suisse).
- **[À Bender]** objets porteurs pièce par pièce (laissé ouvert par le brainstorm).
- **[À VÉRIFIER]** posture pliée du Fold sous Unity 6 ; haptique Steam Input ; accessibilité native des lecteurs d'écran.
- **Incohérence relevée** : la spec §10.2 prévoit des **bones de capuche et d'yeux** et le §10.4 des expressions qui dépendent de **blendshapes** (`blink_L`, etc.) ; `apot_v9` n'en a pas. Le **langage du corps** (soins, humeur) repose donc sur du **travail de rig non terminé** (trois chantiers d'environ 20 jours, plan §9) : la couche diégétique ne peut pas être jugée avant eux.
