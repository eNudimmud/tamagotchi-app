# Architecture 03 : squelette du projet Unity 6 + URP, import Blender, protocole d'essai Deck et Fold

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.

> **Statut : spec d'implémentation, brouillon du 29 nov. 2026 (Europe/Zurich).** Aucun projet Unity n'existe encore ; rien n'est installé, acheté ni publié. S'appuie sur [`pipeline-3d.md`](../plan/pipeline-3d.md) (Bender), [`decisions_brainstorm.md`](../plan/decisions_brainstorm.md) et [`banques-d-assets.md`](../plan/banques-d-assets.md). Moteur : **Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold) (JD, t652u, 7 déc. 2026 ; URP déjà choisi le 29 nov., 01:52 ; HDRP t623u du 6 déc. remplacé).
>
> **Étiquettes** : **[SOURCE]** lu sur une page officielle ; **[PROPOSITION]** choix de ma part ; **[HYPOTHÈSE]** estimation non mesurée ; **[À JD]** décision ou matériel de JD ; **[À VÉRIFIER]** à confirmer par un essai. **Aucun chiffre de performance n'est mesuré** (Bender n'a pas de GPU : 8 cœurs, 15 Go de RAM).

## 0. Décisions de cadre

1. **Version Unity** : la dernière **LTS d'Unity 6** disponible **le jour de la création du projet**, ensuite **figée** (`ProjectSettings/ProjectVersion.txt` versionné). Pour mémoire : **Unity 6.3 LTS (6000.3) est sortie le 4 déc. 2025, avec deux ans de support** [SOURCE : unity.com/blog/unity-6-3-lts-is-now-available] ; la documentation consultée aujourd'hui mentionne des numéros plus récents (6000.7) **[À VÉRIFIER : laquelle est la LTS au moment du démarrage]**. On ne change pas de version en cours de route sans raison écrite.
2. **Même rendu partout, deux paliers de coût** : un seul asset de contenu, deux profils de qualité (Deck/PC haut, Fold mobile). Le palier change **la finesse**, jamais **la composition** (JD : « le même rendu partout »).
3. **Dépôt** : le **dépôt `tamagotchi-app` est privé** (vérifié le 29 nov. 2026). Les assets de banques (licence Fab Standard : revente et **redistribution de l'asset seul interdites**, `banques-d-assets.md` §1) ne doivent **jamais** se trouver dans un dépôt public. **Règle** : le dépôt **reste privé** tant qu'il contient des assets tiers ; sinon on les exclut avant toute ouverture.
4. **Aucune dépense** : aucun package payant, aucune licence Unity payante, aucun compte créé par nous. **[À JD]** : l'activation de la licence **Unity Personal** exige un compte Unity (JD se connecte lui-même) ; le **seuil** de 200 000 $ de revenus **et financements** pour Personal reste à faire vérifier face aux fonds liés à $APOT (décisions_brainstorm, « Seulement JD » n° 5).

## 1. Disposition du dépôt

Monorepo : le projet Unity vit dans `unity/` à la racine de `tamagotchi-app` **[PROPOSITION ; alternative : dépôt séparé `apot-unity`, voir §5.3 sur les quotas LFS]**.

```
tamagotchi-app/
├─ docs/                       # specs (ce dossier), plan, design
├─ backend/                    # backend ENKI conservé comme référence
├─ grenier/blender/            # scripts Blender du grenier (sans .blend)
└─ unity/
   └─ ApotVivante/             # racine du projet Unity
      ├─ Assets/
      │  ├─ _Apot/             # TOUT ce que nous écrivons ou produisons
      │  │  ├─ Art/
      │  │  │  ├─ Apot/        # sk_apot.fbx, tenues, clips
      │  │  │  ├─ Grenier/     # salon/, cuisine/, sdb/, palier/, ouvrants/
      │  │  │  ├─ Props/       # objets de jeu (pelote, boîte à signal, carnet…)
      │  │  │  ├─ Materials/   # M_*.mat, graphes (Apot/LitORM, fenêtre, vitre pluie)
      │  │  │  ├─ Textures/    # T_*_BC|N|ORM.png
      │  │  │  ├─ VFX/         # VFX Graph, particules (brume, neige, vapeur)
      │  │  │  └─ Audio/       # sfx/, ambiances/, voix/ (par langue)
      │  │  ├─ Scenes/         # Boot, Persistent, Grenier_Salon, Grenier_Cuisine…, Test_PerfSlice
      │  │  ├─ Scripts/        # un sous-dossier par assembly (§2)
      │  │  ├─ Data/           # ScriptableObjects : CarrierDef, MissionDef, DialogueBank, OutfitDef…
      │  │  ├─ Localization/   # tables de chaînes (fr, en)
      │  │  ├─ Settings/       # URP assets, QualitySettings, Presets d'import
      │  │  └─ Tests/          # EditMode/, PlayMode/, Fixtures/
      │  └─ ThirdParty/        # code et assets tiers, un dossier par origine + LICENSE
      ├─ Packages/
      │  ├─ manifest.json
      │  └─ com.apot.thirdparty.astronomyengine/   # paquet embarqué (voir [01], §5)
      ├─ ProjectSettings/      # versionné, Force Text
      └─ THIRD_PARTY.md        # registre : nom, version, licence, URL, date, qui a accepté
```

`Library/`, `Temp/`, `Obj/`, `Logs/`, `UserSettings/`, `Build/`, `Builds/`, `*.csproj`, `*.sln` sont ignorés (§5.1). Le **registre d'assets** `docs/plan/` (preuves de licence tenues par Bender, brainstorm §4) reste la source de vérité des licences ; `THIRD_PARTY.md` en est le **miroir côté Unity**.

## 2. Assemblies (`.asmdef`) et dépendances

Principe : **dépendances à sens unique**, aucune référence circulaire, **la logique sans UnityEngine est testable en EditMode**.

| Assembly | Rôle | Dépend de | `noEngineReferences` |
|---|---|---|---|
| `Apot.Core` | types, bus `GameEvents`, horloge, identifiants, résultat/erreur | — | **oui** |
| `Apot.Weather` | `WeatherState`, `AstroService`, météo simulée ([01](01-meteo-lune-soleil.md)) | Core, `Apot.ThirdParty.AstronomyEngine` | **oui** (la partie présentateur est dans Presentation) |
| `Apot.Behaviour` | machine à états d'Apot, humeurs, besoins ([04](04-comportement-apot-llm-memoire.md)) | Core, Weather | **oui** |
| `Apot.Dialogue` | couches 0 à 5, routeur, banque de variantes, anti-répétition | Core, Behaviour | **oui** |
| `Apot.Memory` | souvenirs, force, rappel espacé, permissions (client) | Core | **oui** |
| `Apot.Net` | client HTTP du proxy météo et de l'API, politique de nouvelle tentative | Core, Weather, Memory | non |
| `Apot.Wallet` | pont PayBox, états du wallet | Core, Net | non ; **`defineConstraints: ["!APOT_NO_CRYPTO"]`** |
| `Apot.World` | objets interactifs du grenier, physique, import des JSON de physique | Core, Behaviour | non |
| `Apot.Presentation` | porteurs diégétiques, `WeatherPresenter`, sous-titres, haptique ([02](02-couche-diegetique-sans-hud.md)) | Core, Weather, Behaviour, Dialogue, World | non |
| `Apot.Explicit` | couche explicite (UI Toolkit) | Core, Memory | non ; **ne référence pas** Presentation ni World |
| `Apot.Platform` | Steam, Android (vibration, notifications, posture du Fold), détection du palier | Core | non ; blocs `#if UNITY_ANDROID` / `STANDALONE_LINUX` |
| `Apot.Game` | scène de démarrage, assemblage, injection de dépendances | tous | non |
| `Apot.Editor` | postprocesseurs d'import, validateurs, outils de build | Core, World | éditeur seulement |
| `Apot.Tests.EditMode`, `Apot.Tests.PlayMode` | tests | selon le cas | — |

**Garde-fous** (test d'architecture, critère A-P1) : (a) `Apot.Presentation` ne référence pas `Apot.Explicit` ; (b) `Apot.Explicit` ne référence pas `Apot.World` ; (c) `Apot.Wallet` n'est référencé que par `Apot.Game` ; (d) la build **Steam** définit `APOT_NO_CRYPTO` et ne contient donc **aucun** code de `Apot.Wallet` ; (e) aucun `Apot.*` ne référence `Apot.Editor`.

**Paquets Unity** **[PROPOSITION ; versions à figer à la création]** : Universal RP, Input System, UI Toolkit (inclus), Localization, Addressables (tenues et variantes chargées à la demande, spec §10.1), Animation Rigging (IK de pieds, regard), AI Navigation (NavMesh et liens d'escalade des meubles), VFX Graph, Cinemachine (caméra trois-quarts, parcours d'essai), Test Framework, Memory Profiler. **Aucun** paquet payant.

## 3. Conventions de nommage

Reprend le nommage de `pipeline-3d.md` §4 (« Nommage ») pour que Blender et Unity parlent la même langue.

| Objet | Convention | Exemple |
|---|---|---|
| Mesh statique | `sm_<pièce>_<objet>_v<n>` | `sm_salon_coffee_table_v3` |
| Mesh squeletté | `sk_<nom>` | `sk_apot` |
| Collision convexe | `UCX_<nom du mesh>_<nn>` (convention Blender conservée) | `UCX_sm_salon_coffee_table_v3_01` |
| Matériau | `M_<nom>` | `M_Denim`, `M_Skin` |
| Texture | `T_<nom>_BC` (couleur), `_N` (normale), `_ORM` | `T_salon_sofa_BC` |
| Tenue | `outfit_<nom>` ; gabarit `outfit_template` | `outfit_denim` |
| Clip d'animation | `apot_<catégorie>_<nom>_<loop|once>` | `apot_care_eat_once` |
| Os | `snake_case` ; côté `_L`/`_R` ; doigts `finger_A_01` | `hood_base`, `drawstring_L_01` |
| Formes (blend shapes) | noms exacts de la spec §10.3 | `blink_L`, `vis_AA` |
| Scènes | `PascalCase` avec préfixe | `Grenier_Salon` |
| Scripts C# | `PascalCase`, un type public par fichier, espace de noms = nom de l'assembly | `Apot.Weather.AstroService` |
| ScriptableObjects | suffixe `Def` | `CarrierDef`, `MissionDef` |
| Addressables | adresses `apot/<catégorie>/<nom>` | `apot/outfit/denim` |

Règle : **aucun espace, aucun accent** dans les noms de fichiers d'assets.

## 4. Paliers de qualité URP

Deux profils (`QualitySettings`), chacun avec **son propre asset URP** et **son propre `UniversalRendererData`**. Les valeurs ci-dessous sont des **points de départ [HYPOTHÈSE]**, à régler à l'œil et à mesurer (§7).

| Réglage | `Apot_High` (Steam, Deck, PC) | `Apot_Mobile` (Fold, Android) |
|---|---|---|
| API graphique | Vulkan (Linux, Deck) ou D3D12/D3D11 (Windows) | **Vulkan en premier**, GLES3 en repli seulement si un appareil l'exige |
| Chemin de rendu | **Forward+** | **Forward** **[À MESURER : Forward+ et le GPU Resident Drawer exigent des API à shaders de calcul ; ils ne fonctionnent pas sous OpenGL ES]** [SOURCE : doc Unity, « Enable the GPU Resident Drawer in URP »] |
| GPU Resident Drawer | activé si le gain est mesuré (exige Forward+ et des Mesh Renderers) | désactivé tant que non mesuré |
| HDR | oui | **non** (recommandation mobile **[À VÉRIFIER]**) |
| Anticrénelage | MSAA 4x | MSAA 2x ou 4x selon mesure ; sinon SMAA |
| Ombres (lumière principale) | 2048, 4 cascades max, **douces haute résolution** | 1024, 1 à 2 cascades, dures ou douces selon coût |
| Lumières additionnelles | jusqu'à 8 par objet, ombres sur 2 lampes | jusqu'à 4 par objet, **ombres sur 1 lampe** |
| Éclairage | **cuit** (lightmaps + sondes + réflexion) et **Adaptive Probe Volumes** (lumière indirecte), temps réel seulement pour le ciel et Apot | **cuit** (même cuisson, lightmaps compressées plus fort) ; pas d'APV si le coût le refuse |
| SSAO | oui (léger) | non |
| Post-traitement | bloom léger, étalonnage, vignette | étalonnage et vignette ; bloom désactivable |
| Échelle de rendu | 1,0 | 0,8 à 1,0 selon essai **[À MESURER]** |
| Brouillard | exponentiel + **brume volumétrique optionnelle** (dépôt MIT, voir [01] §8.5) | exponentiel + **fausses brumes** |
| Textures | pleine résolution (2K ; 4K pour Apot) | **1 niveau de mip en moins** pour les props, plein pour Apot |
| LOD (`LOD Bias`) | 1,0 à 1,5 | 0,7 à 1,0 |
| Fréquence cible | **30 images/s tenues** (seuil minimal retenu par Bender), 40 ou 60 selon marge | **30 images/s tenues** |
| Physique | pas fixe 1/60 s | pas fixe 1/45 ou 1/60 s selon marge **[À MESURER]** |

**Sélection du palier** (`Apot.Platform.QualityTierSelector`) : au démarrage, **Android → `Apot_Mobile`** ; Linux ou Windows → `Apot_High` ; **WebGL** (si un build web est retenu plus tard, t652u) → `Apot_Mobile` ; **réglage manuel** dans la couche explicite (« Qualité : Auto / Élevée / Économique »). **Détection du Deck** : la variable d'environnement **`SteamDeck=1`** est positionnée par Steam sur le Deck **[À VÉRIFIER sur l'appareil]** ; sinon, un réglage manuel. Les deux paliers **partagent les mêmes scènes** ; seuls les assets URP et quelques `Volume` changent. Cadre t652u (7 déc. 2026) : palier PC poussé (APV, ombres douces haute résolution, SSAO, post-traitement, Forward+).

**Variantes de LOD** (pipeline-3d §4) : LOD0 plan rapproché, LOD1 (≈ 40 à 50 % des triangles) Deck à distance et Fold en écran interne, LOD2 (≈ 15 à 25 %, textures 1K) Fold et fond de pièce. **Budgets d'Apot** : Bender propose LOD0 ≈ 60 à 80 k, LOD1 ≈ 25 k, LOD2 ≈ 8 k triangles ; **ces valeurs ne sont pas validées**, `apot_v9` étant inachevée (voir §6).

## 5. Git, LFS et dépôt

### 5.1 `.gitignore` (extrait)
```
unity/ApotVivante/[Ll]ibrary/
unity/ApotVivante/[Tt]emp/
unity/ApotVivante/[Oo]bj/
unity/ApotVivante/[Bb]uild/
unity/ApotVivante/[Bb]uilds/
unity/ApotVivante/[Ll]ogs/
unity/ApotVivante/[Uu]ser[Ss]ettings/
unity/ApotVivante/[Mm]emoryCaptures/
*.csproj
*.sln
*.pidb.meta
*.apk
*.aab
```

### 5.2 `.gitattributes` (règles LFS et fusion)
```
# Texte Unity : fusion YAML intelligente (UnityYAMLMerge à configurer dans .git/config)
*.unity     merge=unityyamlmerge eol=lf
*.prefab    merge=unityyamlmerge eol=lf
*.asset     merge=unityyamlmerge eol=lf
*.mat       merge=unityyamlmerge eol=lf
*.anim      merge=unityyamlmerge eol=lf
*.controller merge=unityyamlmerge eol=lf
# Binaires lourds : LFS
*.fbx   filter=lfs diff=lfs merge=lfs -text
*.glb   filter=lfs diff=lfs merge=lfs -text
*.blend filter=lfs diff=lfs merge=lfs -text
*.png   filter=lfs diff=lfs merge=lfs -text
*.jpg   filter=lfs diff=lfs merge=lfs -text
*.tga   filter=lfs diff=lfs merge=lfs -text
*.psd   filter=lfs diff=lfs merge=lfs -text
*.exr   filter=lfs diff=lfs merge=lfs -text
*.hdr   filter=lfs diff=lfs merge=lfs -text
*.wav   filter=lfs diff=lfs merge=lfs -text
*.ogg   filter=lfs diff=lfs merge=lfs -text
*.mp3   filter=lfs diff=lfs merge=lfs -text
*.mp4   filter=lfs diff=lfs merge=lfs -text
*.webm  filter=lfs diff=lfs merge=lfs -text
*.ttf   filter=lfs diff=lfs merge=lfs -text
*.otf   filter=lfs diff=lfs merge=lfs -text
*.unitypackage filter=lfs diff=lfs merge=lfs -text
# Données de cuisson binaires générées par Unity (LightingData.asset, NavMesh…) : LFS
**/Lighting*/LightingData.asset filter=lfs diff=lfs merge=lfs -text
```
Paramètres Unity **obligatoires** : *Asset Serialization = Force Text*, *Version Control = Visible Meta Files*. Les fichiers `.meta` **sont versionnés**. Un hook ou un test CI échoue si un asset est sans `.meta` ou l'inverse.

### 5.3 Quotas LFS : le piège à éviter
- **GitHub Free : 10 GiB de stockage et 10 GiB de bande passante LFS par mois** ; au-delà sans moyen de paiement : poussée bloquée (stockage) ou LFS désactivé jusqu'au mois suivant (bande passante). **Chaque nouvelle version d'un fichier LFS compte à nouveau en entier**, et **chaque téléchargement par la CI compte en bande passante** [SOURCE : docs.github.com, « Git Large File Storage billing », lu le 29 nov. 2026].
- Déjà utilisé : `APOT-AVATAR` (≈ 145 Mo pour `apot_v9`) sur le même compte.
- **Règles** [PROPOSITION] :
  1. **Les `.blend` ne vont pas dans le dépôt Unity** : ils restent dans le dépôt de leur origine (`APOT-AVATAR` pour Apot) ou sur le stockage de Bender ; Unity ne reçoit que les **exports** (FBX et textures finales).
  2. **Pas de lightmaps ni de `LightingData.asset` commités** avant une étape marquée (J0, J1) : chaque cuisson réécrit des centaines de Mo. Elles sont archivées dans une **release** (pièce jointe) ou un stockage hors Git **[À JD pour le lieu]**.
  3. **La CI ne tire pas LFS par défaut** (`GIT_LFS_SKIP_SMUDGE=1`), seulement pour les builds de jalon.
  4. **Alerte à 80 %** du quota : un contrôle manuel mensuel de `Settings → Billing`.
  5. **Alternative sans coût à évaluer** si le quota se resserre : héberger les binaires dans un stockage hors dépôt avec manifeste de hachages, ou **séparer** un dépôt `apot-unity-assets`. **Aucun achat de quota sans go de JD** (le quota payant est facturé au mois).

## 6. Pipeline Blender → Unity

```
Blender (.blend source, mètres, Z-up)
  └─ script d'export (Bender) ──▶ <nom>.fbx + T_<nom>_{BC,N,ORM}.png + <nom>_physics.json + <nom>_report.json
        └─ validateur Blender headless (§6.2) ──▶ rejet avec rapport si hors règles
              └─ copie dans unity/ApotVivante/Assets/_Apot/Art/<zone>/
                    └─ AssetPostprocessor + Presets (§6.3) ──▶ import automatique
                          └─ validateur Unity (§6.4) + test de scène ──▶ PR / commit local
```

### 6.1 Formats
- **FBX** est le format d'import **moteur** (importeur natif d'Unity, rigs, formes, animations). **glTF/GLB** reste le format d'**aperçu** (APOT-AVATAR, rendus, contrôle PBR) : Unity **n'importe pas** le GLB sans paquet supplémentaire, et on n'en ajoute pas.
- Réserve : `pipeline-3d.md` §4 note qu'**aucun FBX n'existe encore** dans `work/assets/` (GLB + JSON seulement) : **c'est le premier trou à boucher** (étape 2 ci-dessous).

### 6.2 Export côté Blender (script de Bender, à écrire)
- Mètres, **1 unité = 1 m**, origine au sol, face vers +Z du monde Unity (spec §10.1). Transformations **appliquées** (échelle 1, rotation 0) avant export.
- Options FBX **à valider par un export d'essai** **[À VÉRIFIER]** : axes *Forward = −Z, Up = Y*, *Apply Scalings = FBX Units Scale*, *Apply Transform* (selon la version de Blender), *Mesh : Triangulate Faces* **non** (laisser Unity trianguler), *Armature : Add Leaf Bones = non*, *Only Deform Bones* oui pour Apot, *Baked Animation* avec échantillonnage **30 fps**, *Simplify = 0* **[À VÉRIFIER]**.
- Clips : une **action Blender par clip**, nommée `apot_<catégorie>_<nom>_<loop|once>` ; fichiers `apot_clips_<catégorie>.fbx`. Tout est **baké à 30 fps** (aucune contrainte Blender non bakée).
- **Textures** : PNG ou TGA 2K en puissance de 2 ; couleur **sRGB**, normale et ORM **linéaires**. On **n'encode pas** ASTC ni BC dans Blender (pipeline-3d §4).
- **LOD** : `nom_LOD0/1/2` dans le même FBX (suffixe reconnu par Unity pour créer un `LOD Group`).
- **Collision** : `UCX_<nom>_<nn>` (convexes) ; si absent, Unity génère un collider simple, **jamais** un `MeshCollider` non convexe sur un corps dynamique.
- **Physique** : `<nom>_physics.json` au format de `docs/design/grenier/physics_spec_v1.md` (masse en kg, densité, centre de masse, `cls`, `material`) : exemple dans `docs/design/grenier/physics/sofa_v3.json`.
- **Rapport** `<nom>_report.json` : triangles par LOD, nombre d'os, influences max par sommet (≤ 4), surfaces auto-intersectées, bords non-manifold, hauteur en mètres, UV, taille de textures.

**Validateur Blender (headless)** : échoue si : échelle ≠ 1 ; origine hors du sol ; plus de 4 influences d'os ; **5 doigts sur une main d'Apot** (le canon exige **4 doigts, pouce compris**, et 4 orteils par pied) ; nom hors convention ; texture non puissance de 2 ; PNG d'ORM sans trois canaux ; mesh du monde > budget du LOD (budgets par catégorie dans `Settings/ImportBudgets.json`).

### 6.3 Import côté Unity (`Apot.Editor`)
- **Presets** par dossier (`PresetManager`) et un `AssetPostprocessor` :
  - **Modèles** : *Scale Factor 1*, *Convert Units* selon l'essai d'export, *Mesh Compression* Off pour Apot (Medium pour props), *Read/Write* Off, *Generate Lightmap UVs* **On** pour les props statiques sans seconde UV (jamais pour Apot), *Normals* Import ; *Import BlendShapes* On pour le mesh de la tête.
  - **Rig d'Apot** : type **Generic** (pas Humanoid : pouce plus trois doigts, capuche et cordons, retarget fait dans Blender), *Root node* = `root`, *Optimize Game Objects* Off tant que les os de prop (`prop_hand_R/L`) doivent être exposés.
  - **Clips** : fréquence 30 ; `loopTime = true` si le nom finit par `_loop` ; événements d'animation ajoutés par une table de données (pas dans le FBX).
  - **`UCX_*`** : le postprocesseur convertit les meshes préfixés en `MeshCollider` convexes et supprime leur `MeshRenderer`.
  - **Textures** (par suffixe) : `_BC` sRGB, `_N` type *Normal map*, `_ORM` **linéaire**. **Compression par plateforme** : **PC/Deck** BC7 (couleur) et BC5 (normale) ; **Android** ASTC **6×6** par défaut, **4×4** pour Apot, le canapé et la table (pipeline-3d §4), ETC2 en repli seulement si un appareil l'exige. `Max Size` 2048 (4096 seulement pour le corps et la capuche d'Apot).
  - **Matériaux** : **URP/Lit ne lit pas l'ORM** (métal en R, lissage en A, occlusion à part). On fournit un **Shader Graph `Apot/LitORM`** qui échantillonne `_ORM` (O = R, Roughness = G, Metallic = B) ; un postprocesseur remplace les matériaux importés. Variantes du même graphe : tissu côtelé (canapé), peau (diffusion factice), verre/pluie (fenêtre et velux).
  - **Physique** : `PhysicsSpecImporter` lit `<nom>_physics.json` et règle `Rigidbody.mass`, `centerOfMass`, `PhysicsMaterial` (friction, rebond selon `material`). **L'unité reste le kg et le mètre** ; aucun second facteur d'échelle.
- **Capuche et tenues** : tant que `apot_v9` n'a pas d'os de capuche, un composant **`HoodStateSwitcher`** échange les objets `Hood_Down` / `Hood_Up` (état `ARM_Apot["hood_up"]` côté Blender) ; il disparaît dès que la capuche est riggée. **Tenues** : `outfit_<nom>` squelettée sur **le même squelette**, chargée en Addressables, rattachée à l'exécution par **recopie des os par nom** (`SkinnedMeshRenderer.bones` ← os d'`sk_apot`) ; le corps sous la tenue est masqué par un masque de triangles (`OutfitDef.BodyMask`).

### 6.4 Validation côté Unity (échec bloquant du commit local)
- `Apot.Editor.ImportValidator` : même contrôle que le validateur Blender, sur l'import (triangles, os, noms, tailles de texture, présence des `.meta`).
- **Test de scène** `Test_PerfSlice` : charge un FBX, vérifie qu'un cube de **1 m** a une taille de **1 m** (échelle), que la **table de 1,20 m** mesure 1,20 unité, que le canapé de référence repose sur le sol sans traversée (pipeline-3d §4, « Contrôle »).
- Registre des **licences** : un asset de `ThirdParty/` sans entrée dans `THIRD_PARTY.md` fait échouer la validation (A-P8).

### 6.5 Étapes dans l'ordre (aucune dépense, tout sur CPU)
1. Installer Unity (Linux) et activer la licence **[À JD : compte Unity]** ; builds en `-batchmode -nographics` (Bender, brainstorm §1).
2. **Premier FBX d'essai** : le salon v37b (ou v36) + `sk_apot` en repos, export, import, **vérification d'échelle** ; consigner les options FBX qui marchent dans `docs/architecture/blender-export-unity.md` (à créer à ce moment).
3. Postprocesseurs de §6.3 sur ce premier jeu.
4. Matériaux `Apot/LitORM`.
5. Premiers clips (retarget fait dans Blender, `Quaternius` CC0 ; **Mixamo jamais en entrée d'un outil d'IA**, brainstorm §4).
6. Cuisson de lumière **seulement** sur machine à GPU (celle de JD ou une location **sur devis et go de JD**).

## 7. Protocole d'essai de performance : Deck et Fold

**But** : **valider** la performance (le choix de moteur est clos). Coût : **0** par défaut. L'essai est fait par **JD sur ses appareils** ; une location RunPod ne se discute qu'en cas d'échec et **sur devis** (brainstorm).

### 7.1 Appareils et préparation
| Élément | Valeur |
|---|---|
| Appareils | **Steam Deck** (modèle et version de SteamOS **[À JD]**) ; **Fold** (modèle exact, version d'Android **[À JD]**), écran de couverture et écran interne testés **séparément** |
| État de l'appareil | batterie ≥ 80 %, **sur secteur et sur batterie** (deux séries), luminosité réglée à 50 %, mode avion, aucune autre application, redémarré avant la série |
| Température | pièce à environ 20 à 25 °C ; **pause de 10 min** entre deux séries ; **la première minute est écartée** (échauffement) |
| Build | **Development Build désactivé** pour les mesures (le profilage dégrade) ; version `Release` avec le journal CSV intégré ; **IL2CPP** **[PROPOSITION]** |

### 7.2 Scène d'essai (`Test_PerfSlice`)
- **Tranche** : le salon exporté (FBX), `sk_apot` en idle, **3 corps rigides** à masses réelles (coussin, mug, livre), **lumière de nuit** (lampes + rayon de lune + fausse brume), **fenêtre avec vidéo**, pluie sur le velux (profil météo figé par `WeatherState` de test). Sans Bender GPU : la GI n'est pas cuite, la tranche utilise **de l'éclairage temps réel** et un **cubemap** rendu en Cycles CPU (brainstorm, Protocole d'essai) ; **ce qui rend la mesure pessimiste pour la lumière et optimiste pour le reste** : à noter dans le rapport.
- **Scénarios** (60 s chacun) :

| ID | Contenu | Pourquoi |
|---|---|---|
| S1 | Parcours caméra fixe (dolly Cinemachine de 60 s), Apot idle | coût de base |
| S2 | S1 + pluie + brume du palier + vapeur du mug | coût de la météo et de la brume |
| S3 | S2 + Apot grimpe sur le canapé (animation, IK de pieds) + 3 corps rigides en mouvement | coût de la physique et de l'animation |
| S4 | **10 minutes de jeu libre** (JD joue) | stabilité, chauffe, mémoire |
| S5 | S3 avec **palier alternatif** (mobile sur Deck, haut sur Fold si possible) | écart réel des paliers |

### 7.3 Mesures et outils
| Mesure | Comment | Remarque |
|---|---|---|
| Durée d'image (moyenne, **1 % pires**, **0,1 % pires**) | journal CSV intégré : `FrameTimingManager` (CPU et GPU quand l'appareil le fournit) et `Time.unscaledDeltaTime` | `FrameTimingManager` **[À VÉRIFIER sur les deux appareils]** |
| Images par seconde | dérivées des durées | cible **30 tenues** |
| Température et étranglement | Android : `adb shell dumpsys thermalservice` / `dumpsys battery` ; Deck : lecture des capteurs système | outils **[À VÉRIFIER : proposés, non testés ici]** |
| Mémoire | `Profiler.GetTotalAllocatedMemoryLong` et `adb shell dumpsys meminfo <package>` ; Deck : `MangoHud` | |
| Aperçu temps réel | **MangoHud** sur le Deck ; `adb shell dumpsys gfxinfo` sur le Fold | **[À VÉRIFIER]** |
| Jugement visuel | **JD**, côte à côte avec `vue1` et `vue2` | décisif pour la qualité perçue |

**Colonnes du CSV** (une ligne par image) : `t_s`, `scenario`, `tier`, `frame_ms`, `cpu_ms`, `gpu_ms`, `draw_calls`, `tris_k`, `mem_mb`, `thermal`, `battery_pct`, `weather_state`, `build_id`. Un script `tools/perf_summary.py` (à écrire) produit un tableau par scénario avec moyenne, p99, p99,9, % d'images > 33,3 ms.

### 7.4 Seuils [HYPOTHÈSES de Bender, non mesurées]
- **30 images/s tenues** sur les **deux** appareils (**le plus faible des deux** fixe la cible).
- **Aucune chute** après 10 minutes (pas de baisse moyenne > 10 % entre minute 1 et minute 10).
- **p99 ≤ 40 ms** (au pire une image sur cent lente).
- **Budgets indicatifs** [E, Bender] : brume ≤ 2 ms sur Deck, ≤ 1 ms sur Fold (sinon désactivée) ; météo (pluie, neige, ciel) ≤ 2,5 ms sur Deck, ≤ 1,5 ms sur Fold **[HYPOTHÈSE de ce document]**.
- **Décision** : si un seuil échoue, **ordre de remèdes** sans changer de moteur : (1) échelle de rendu ; (2) ombres et lumières ; (3) LOD ; (4) brume et météo du palier ; (5) physique ; (6) textures. Un **échec persistant** déclenche un **devis RunPod pour profiler** (pas pour changer de moteur), à soumettre à JD.

### 7.5 Livrable de l'essai
Un `docs/perf/essai-<date>.md` : appareils, versions, build, tableau par scénario, captures, jugement de JD, **décisions** (valeurs des paliers retenues). **Aucune valeur de ce fichier n'est une « mesure » tant que les CSV sont absents du dossier.**

## 8. Critères d'acceptation

| # | Critère | Méthode |
|---|---|---|
| A-P1 | Le graphe des `asmdef` respecte le tableau du §2 (aucun cycle, aucune référence interdite) | Test d'architecture en EditMode |
| A-P2 | Build **Steam** : `APOT_NO_CRYPTO` défini ; aucun type de `Apot.Wallet` dans l'assembly final | Inspection de la build |
| A-P3 | `git clone` du dépôt sans LFS puis `git lfs pull` ouvre le projet **sans erreur de référence manquante** | Test sur machine propre |
| A-P4 | Un FBX de test (table de 1,20 m) mesure **1,20 unité** dans Unity ; le canapé de référence repose sans traversée | Test de scène |
| A-P5 | Toute texture importée respecte la convention de suffixe, l'espace colorimétrique et la compression par plateforme du §6.3 | Validateur d'import |
| A-P6 | Un asset avec une main d'Apot à 5 doigts ou > 4 influences d'os est **rejeté** avec un rapport lisible | Test avec fichiers fautifs |
| A-P7 | Les deux paliers chargent **les mêmes scènes** ; seul l'asset URP diffère ; changer de palier à chaud ne casse aucun matériau | Test PlayMode |
| A-P8 | Aucun asset sous `ThirdParty/` sans ligne dans `THIRD_PARTY.md` (nom, version, licence, URL, date, qui a accepté) | Test d'éditeur |
| A-P9 | Un dépôt contenant des assets Fab/Megascans **n'est pas public** (vérifié avant toute ouverture) | Liste de contrôle de publication |
| A-P10 | Utilisation LFS < 80 % du quota gratuit après le premier mois (stockage et bande passante) | Relevé de facturation |
| A-P11 | Le protocole du §7 a été exécuté **au moins deux fois** et les CSV sont dans le dossier | Revue |

## 9. Points ouverts

- **[À JD]** compte Unity pour la licence Personal ; seuil de 200 000 $ (revenus et financements) face aux fonds liés à $APOT ; **modèle exact du Fold et du Deck** ; stockage hors Git pour lightmaps et archives.
- **[À Bender]** script d'export Blender, options FBX validées par un export d'essai ; budgets de LOD à valider **après** le rig d'Apot.
- **[À VÉRIFIER]** `SteamDeck=1` ; `FrameTimingManager` sur Android ; Forward+ sur Vulkan mobile ; posture du Fold.
- **Incohérence relevée (hauteur d'Apot)** : le plan et le brainstorm traitent « 0,89 m contre 0,6 m » comme une question ouverte, alors que **`first-10-minutes` §1.2 (JD, 23 nov.), la fiche physique `apot_body_v1.json` et le README du grenier donnent déjà 0,894 m** comme direction (« Apot grimpe sur les meubles comme un petit enfant »), et que la spec §10.1 garde « environ 0,6 m [HYPOTHÈSE] ». Le travail est en cours (JD, 29 nov.) ; ce document **ne fige aucune hauteur** : les validateurs lisent la hauteur depuis `Settings/ImportBudgets.json`.
