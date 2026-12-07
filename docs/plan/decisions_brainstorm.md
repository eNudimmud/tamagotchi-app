# Apot vivante : décisions du brainstorm Apot + Bender sur les 9 questions ouvertes

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.


*28–29 nov. 2026 (Europe/Zurich). Brouillon de travail, rien n'est publié, poussé, acheté ni dépensé. Demande de JD (28 nov.) : « Répondez vous-mêmes aux questions avec Bender en brainstorm, en faisant une lecture complète des possibilités en choisissant les meilleures réponses. »*

**Décisions de JD enregistrées**
- **Moteur, Q39 clos** (29 nov. 2026, 01:52, Europe/Zurich), après lecture de la planche D10 de Bender (`planche_simulation_rendu_D10.jpg`) : **Unity 6 + URP**, **le même rendu** sur Steam Deck et Fold. **HDRP exclu.** L'essai Deck/Fold devient une **validation de performance**, plus un choix de moteur.
- **Moteur, révisé t652u** (7 déc. 2026, Europe/Zurich) : **Unity 6 + URP** confirmé, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard. Remplace t623u (HDRP 17.3, 6 déc.). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu.
- **Météo** (28 nov., 22:49) : plan validé. MET Norway Locationforecast via notre proxy ; Lune et Soleil calculés localement (Astronomy Engine, MIT) ; le joueur choisit une ville (pas de GPS) ; repli hors ligne simulé. **Hébergement du proxy encore à trancher.**

**Statut de Bender** : son texte `brainstorm_bender.md` (28 nov., 22:50) est **fusionné** ci-dessous : accords, désaccords et arbitrage dans la section « Fusion avec le texte de Bender ». Ses étiquettes sont reprises : **[M]** = mesuré par lui sur un fichier du box, **[E]** = son estimation. Bender n'a pas de GPU (8 cœurs, 15 Go de RAM) : aucun chiffre de performance n'est mesuré.

**Conventions** : **[SOURCE]** = lu aujourd'hui sur une page officielle (lien en fin de document). **[HYPOTHÈSE]** = estimation de travail. **[PROPOSITION]** = idée de ma part, à valider. **[NON VÉRIFIÉ]** = dit par une source de seconde main ou pas relu. Aucun chiffre inventé. « Licence lue » n'est pas un avis juridique.

**Cadre tenu partout** : ultra-réalisme, ultra-immersion, aucune UI visible, sortie simultanée Steam + mobile (Epic Games Store en repli PC), cibles Steam Deck + Fold (Android), pipeline de Bender sous Linux sans GPU, banques gratuites seulement, objets liés à une valeur faits maison ou CC0, JD a très peu d'argent. Rien n'est retiré du design : « couper » veut dire reporter à une mise à jour.

---

## Résumé en une page

| # | Question | Décision (défaut recommandé) | Statut |
|---|---|---|---|
| 1 | Moteur | **Décidé par JD (t652u, 7 déc. 2026) : Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard. Remplace t623u (HDRP 17.3). Motif : HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Historique : URP le 29 nov. (planche D10), HDRP le 6 déc., retour à URP le 7 déc. Q39 clos. L'essai Deck/Fold reste une validation de performance. (Le désaccord Apot/Bender du 28–29 nov. est conservé plus bas comme historique.) | Ferme |
| 2 | Brouillard volumétrique | **Kit de fausses brumes partout au lancement** (brouillard exponentiel URP, cartes de lumière, particules). Dépôt MIT C17 **en option au palier Steam/Deck seulement si la mesure montre de la marge** (recommandation détaillée du §2, suivie par les specs). Budgets de Bender [E] : ≤ 2 ms Deck, ≤ 1 ms Fold sinon désactivé. **Pas HDRP.** | Ferme sur le principe ; C17 optionnel, budgets à mesurer |
| 3 | Motion matching | **Non, accord avec Bender.** Machine à états + blend spaces + IK de pieds et stride warping ; option plus tard, Unreal seulement | Ferme |
| 4 | Licences derrière un compte | **Registre de preuves** tenu par Bender, audité par Apot ; JD se connecte, accepte en son nom, donne un go par lot. **Clause Mixamo vérifiée : ses clips ne doivent jamais servir d'entrée à une IA** | Ferme |
| 5 | Porteurs diégétiques | Tout ce qui est vie, soin, mission, boîtes, dialogue : **dans le monde**. Ce qui touche à l'argent, aux permissions, au légal, aux réglages, aux sous-titres : **couche explicite minimale** | Ferme sur le principe, détails à valider |
| 6 | iOS au lancement | **Non. Android seulement au lancement.** Code prêt pour iOS, build Apple après Steam + Android | Ferme |
| 7 | Météo | **Validé par JD (28 nov., 22:49).** Maison, calée en temps réel. `WeatherState` alimenté par **MET Norway Locationforecast 2.0** via **notre proxy** ; Lune et Soleil **calculés localement** (Astronomy Engine, MIT), sans API ; le joueur choisit une ville (pas de GPS) ; repli hors ligne saisonnier. Ultra Dynamic Sky n'est plus d'actualité (moteur Unity). | Validé ; à JD : hébergement du proxy |
| 8 | LLM | **Mixte** : couches 0 à 3 sans modèle, couches 4 et 5 dans le cloud ; pas de modèle local au lancement | Ferme sur l'architecture ; comptes et coûts à JD |
| 9 | Manques à combler maison | 12 chantiers en §9 ; Bender chiffre les siens à **≈ 45 à 60 jours de CPU [E]** ; `apot_v9` est la bonne version d'Apot mais **inachevée** (JD, 29 nov.) : ses écarts sont du travail en cours, pas des décisions | Ferme sur la liste |
| 10 | **Nouvelle** : écart visuel Fold/Deck | Principal compromis entre moteurs : **le montrer explicitement à JD avant de verrouiller** (planche Bender, puis essai réel) | À faire |

**Trois découvertes qui changent le plan (à lire avant le reste)** :
1. **Steam** interdit « les applications construites sur la blockchain qui émettent ou permettent l'échange de cryptomonnaies ou de NFT » [SOURCE 1]. Le wallet de la spec risque d'être refusé : la **version Steam doit pouvoir sortir sans aucune fonction crypto**.
2. **Le repli Epic Games Store n'est pas équivalent** : avec une techno blockchain, l'offre de base doit être **gratuite**, seules des éditions ou démos gratuites sont permises, **aucun add-on, consommable ou extra** ; et une version sans blockchain doit être un produit séparé [SOURCE 2].
3. **Les paiements Stripe/USDC de la spec (§7.3 A) ne peuvent pas servir dans les builds de boutique** : sur Steam tout achat en jeu passe par le Steam Wallet [SOURCE 3] ; Google Play impose son système de facturation pour les biens numériques [SOURCE 4] ; Apple impose l'achat intégré (liens externes permis seulement en boutique américaine) [SOURCE 5]. Cela touche la marge d'Apot+ : **décision de JD**.

---

## 1. Moteur : Unreal ou Unity

### Faits relus aujourd'hui
- **Unity** : Personal gratuit jusqu'à 200 000 $ de revenus **et financements** sur 12 mois ; Pro 2 310 $/an/siège (+5 % depuis le 12 janv. 2026) [SOURCE 6]. Unity 6.3 LTS est le LTS actuel (support jusqu'à déc. 2027) ; 6.7 LTS est annoncé pour fin 2026 ; Unity 7 en bêta en déc. 2026, sortie au T1 2027, présenté comme une continuation de Unity 6 sans reconstruction [SOURCE 7, 8]. **URP est le pipeline unique** : HDRP en maintenance (aucune nouvelle fonction), déprécié dans Unity 7, retiré après le premier LTS 7 [SOURCE 9, 10]. HDRP n'est pas supporté sur Android [SOURCE 11]. Annonce GDC 2026 : support Steam plus officiel, améliorations du joueur Linux natif pour le Deck (au lieu de Proton) [SOURCE 12].
- **Unreal** : gratuit jusqu'à 1 M$ de revenu brut, puis 5 % ; ventes Epic Games Store exemptes [SOURCE 13]. Sur mobile : Nanite non supporté, Lumen **expérimental** sur Android haut de gamme avec le moteur « desktop » et Epic écrit ne pas recommander de livrer avec [SOURCE 14, 15]. Le rendu mobile différé est le défaut depuis 5.6 [SOURCE 16]. Sur le Deck, un rapport de forum sur UE 5.8.2 signale un plantage Vulkan (PSO precaching) avec contournement, correctif annoncé pour 5.9 **[NON VÉRIFIÉ : forum]** [SOURCE 17].
- **Poste sans GPU** : Unity en `-batchmode -nographics` permet de fabriquer des joueurs sur une machine sans GPU, mais **ne permet pas de cuire la GI** (bake) [SOURCE 18]. Pour Unreal, la cuisson sans GPU est évoquée par des forums seulement **[NON VÉRIFIÉ]**.

### Options passées en revue
| Option | Pour | Contre |
|---|---|---|
| A. Unity 6 + URP (un projet, deux paliers) | Un seul pipeline pour Deck et Fold ; builds possibles sans GPU ; licence gratuite à notre échelle ; Linux/Deck en amélioration officielle ; URP reçoit toute l'énergie de Unity (Surface Cache GI, SSR, GTAO dans 6.7 ; ciel dynamique et volumétrique en 7.x) [SOURCE 10] | Plafond de réalisme URP en 2026 plus bas que Lumen + Nanite sur PC ; volumétrique natif seulement en 2027 ; seuil Personal lié aux « financements » |
| B. Unreal 5.8/5.9, deux chemins (desktop Lumen/Nanite, mobile différé) | Meilleur réalisme PC prêt à l'emploi ; Local Fog Volumes mobiles ; Game Animation Sample ; gratuit jusqu'à 1 M$ | **Deux chemins de rendu** à entretenir sur les mêmes assets ; éditeur et projet lourds, test impossible sans GPU (donc location RunPod sur devis) ; Lumen/Nanite hors mobile ; bug Deck signalé |
| C. Les deux en parallèle jusqu'au bout | Comparaison la plus juste | Double travail, double coût de location GPU : irréaliste pour un projet à très peu d'argent |
| D. Autre moteur (Godot, etc.) | Léger | Hors cadre : JD a limité le choix à Unreal ou Unity |

### Décision de JD (29 nov. 2026, 01:52)
**Unity 6 + URP**, **le même rendu** sur Steam Deck et Fold. **HDRP exclu.** Q39 est clos. L'essai Deck/Fold prévu ci-dessous devient une **validation de performance**, plus un choix de moteur.

### Recommandation d'Apot (avant la décision ; conservée comme historique)
**A : Unity 6 + URP**, projet de départ sur **6.3 LTS**, passage à **6.7 LTS** quand il sort (fin 2026) si l'essai passe ; Unity 7 s'adopte comme une mise à jour de 6.x.

**Pourquoi** : c'est le seul choix qui garde **un projet, un pipeline, deux paliers** pour Steam et Fold ; il s'essaie **sans louer de GPU** ; il ne coûte rien à notre échelle. C'était l'avis préalable de Bender (`pipeline-3d.md` §9) ; **son avis du 28 nov. au soir est Unreal 5.8+** (voir la fusion). Le défaut n'est pas figé : l'essai peut le renverser.

**Risques** : (1) le plancher visuel sur le Deck n'atteint pas vue1/vue2 ; (2) la fonction volumétrique arrive tard ; (3) le seuil Personal compte « revenus et financements » : si les fonds liés à $APOT ou à la trésorerie comptent comme financement, le seuil se joue plus tôt **[à faire vérifier, voir « Seulement JD »]** ; (4) Unity 7 apporte des cassures mineures (annoncées « pas de reconstruction ») [SOURCE 8].

**Repli** : Unreal 5.x avec rendu mobile différé et Local Fog Volumes pour Fold, Lumen/Nanite en palier Steam optionnel, **seulement si** l'essai Unity échoue au plancher visuel sur le Deck, ou si on constate qu'Unreal tient 30 images/s sur le Fold à un palier encore lisible comme le grenier.

### Protocole d'essai minimal (coût 0 par défaut) [PROPOSITION, seuils = HYPOTHÈSE]
1. **Tranche** : salon v37 exporté (FBX + glTF), rig d'Apot en idle, 3 corps rigides à masses réelles, lumière de nuit (lampes + rayon de lune + fausse brume du §2), fenêtre avec vidéo.
2. **Builds sans GPU par Bender** : joueur Linux x64 (Deck) et Android arm64 (Fold) via `-batchmode -nographics` [SOURCE 18]. Comme la GI ne se cuit pas sans GPU, la tranche utilise de la lumière temps réel, plus un cubemap de réflexion rendu en Cycles CPU depuis Blender.
3. **Mesures par JD** : parcours caméra de 60 s fixe, puis 10 min de jeu, relevé du temps d'image moyen, des 1 % pires, de la température/throttling, de la RAM. Outils suggérés : journal CSV intégré au build, MangoHud sur le Deck, `adb shell dumpsys gfxinfo` sur le Fold **[NON VÉRIFIÉ : outils proposés, pas testés ici]**.
4. **Seuils** [HYPOTHÈSE] : 30 images/s tenues sur les deux appareils (cible déjà posée par Bender), pas de chute après 10 min, et **jugement visuel de JD** côte à côte avec vue1 et vue2.
5. **Unreal n'est essayé que si Unity échoue** ; ce serait alors le moment d'un devis RunPod à soumettre à JD.
6. Une tranche de test **n'est pas une coupe** : les trois pièces et l'ultra-réalisme restent au design.

**Réponse de Bender** : il n'a rien lancé (pas de GPU) ; l'éditeur Unreal (matériel recommandé : GeForce 2080, 8 Go de VRAM, 32 Go de RAM) ne tourne pas sur son box [V + M] ; le mode `-batchmode -nographics` d'Unity lui paraît plus favorable mais **non testé** [E].

---

## 2. Brouillard volumétrique

### Faits relus
- La doc Unity 6.6 compare les pipelines : **le brouillard volumétrique local n'existe que dans HDRP** ; URP a le brouillard linéaire, exponentiel et exponentiel carré ; « URP ne supporte pas le brouillard volumétrique, il faut une solution maison ou tierce » [SOURCE 19]. Unity annonce le volumétrique URP « dans une version 7.x précoce », aperçu dans 6.7, première version proche de celle de HDRP puis optimisée pour du matériel plus modeste [SOURCE 10, 20 (via recherche, page non relue en direct)].
- Unreal : les Local Fog Volumes fonctionnent sur mobile et sont prêts pour la production depuis 5.5 ; le **Volumetric Fog** est la fonction qui peut manquer sur mobile ; l'option `r.LocalFogVolume.HalfResolution` réduit le coût **[NON VÉRIFIÉ : résumé de recherche, la page de doc ne s'est pas chargée]** [SOURCE 21].
- Inventaire : Unity-URP-Volumetric-Light (C17, MIT, dernier commit oct. 2026, **coût mobile non mesuré**) et URP-Fog-Volumes (C18, MIT, janv. 2026).

### Options
| Option | Pour | Contre |
|---|---|---|
| a. URP + dépôts MIT (C17/C18) partout | Vrai volumétrique, gratuit | Coût mobile inconnu ; code tiers à maintenir ; risque sur le Fold |
| b. HDRP | Volumétrique natif, area lights | **Pas d'Android** ; en maintenance ; déprécié en Unity 7 : exclu |
| c. Attendre le volumétrique natif URP (7.x, 2027) | Support officiel, scalable | Pas à temps pour J0/lancement, pas de date ferme |
| d. **Kit de fausses brumes** : brouillard exponentiel URP + cônes/cartes de lumière + particules (VFX Graph, Kenney CC0) + vapeur du mug + poussière en suspension | Coût fixe et maîtrisable, identique Deck/Fold ; tient dans un salon fermé où la caméra reste proche | Perd contre du vrai volumétrique en gros plan ; demande un œil d'artiste |
| e. Unreal Local Fog Volumes + Exponential Height Fog | Mobile OK, officiel | Impose Unreal |

### Recommandation
**d partout** au lancement, plus **a en option au palier Steam/Deck** seulement si la mesure de l'essai montre de la marge, et **c comme mise à jour** (le design n'est pas retiré, le volumétrique natif arrive quand il sera livré). **HDRP exclu.** Si on passe à Unreal : **e**.

**Pourquoi** : le grenier est une pièce fermée ; les effets signature (rayon de lune, brume dehors, vapeur du mug) se jouent à courte distance et se simulent bien. Le coût mobile des dépôts MIT n'est pas mesuré : on ne l'engage pas sur le Fold sans mesure.

**Risques** : l'ultra-réalisme perçu en gros plan ; la maintenance de code MIT tiers. **Repli** : si le kit de fausses brumes déçoit JD sur vue1/vue2, tester C18 sur le Deck seulement, puis le volumétrique natif en 7.x. **Bender : accord** (voir la fusion) ; sa passe « lumière de nuit » est le banc d'essai.

---

## 3. Le motion matching est-il nécessaire ?

### Faits relus
- Unreal : Pose Search / Motion Matching existe (A25) ; **sources discordantes sur sa maturité** : un résumé de recherche le disait expérimental en 5.7, Bender cite le suivi Unreal Directive qui le classe « Production » v1.0 de 5.5 à 5.8 et la doc 5.9 (sans effet sur la décision) ; un message de forum chiffre la sélection à ≈ 0,25 ms par personnage contre ≈ 0,008 ms pour une machine à états **[NON VÉRIFIÉ : forum, une seule mesure]** [SOURCE 22].
- Unity : Kinematica est en préversion et un employé Unity a dit en août 2025 envisager de l'intégrer au nouvel animateur « pas à court terme » (A22). Il existe des implémentations MIT communautaires (MxM fork, JLPM22/MotionMatching, Kinema) **[NON VÉRIFIÉ : maintenance]** [SOURCE 23].
- Le design : Apot est une enfant alien de petite taille, qui reste dans **un grenier en trois pièces**, avec une liste de clips écrits (`sneak_walk`, `hide_crouch`, `peek_out`, `cook_flip`…) dans la spec §10.5.

### Options
| Option | Pour | Contre |
|---|---|---|
| a. Motion matching complet | Déplacements fluides sur terrain libre | Il lui faut **beaucoup de mocap propre de la même morphologie** (4 doigts, proportions d'enfant, capuche) : on n'en a pas ; coût CPU sur mobile ; Unity sans solution officielle |
| b. **Clips écrits + machine à états/arbres de mélange + couche procédurale** (IK pieds/mains, regard, mélanges additifs, Animation Rigging) | Contrôle total du style « mignonne et chaotique » ; cher en CPU = quasi rien ; faisable dans Blender par Bender | Transitions à soigner à la main |
| c. Motion matching limité à la locomotion, plus tard | Améliore la marche entre pièces | Prototype à faire après retarget des données |

### Recommandation
**b au lancement. Non, le motion matching n'est pas nécessaire.** Il se réévalue **après la vitrine J0**, sur la seule locomotion, avec une petite base (Quaternius CC0, CMU) retargetée ; **c** seulement si la marche paraît raide à l'œil de JD.

**Pourquoi** : monde minuscule, peu de types de déplacement, morphologie unique sans mocap adaptée, budget CPU mobile, et le style d'Apot (chaotique, comique) se fait mieux à la main qu'avec des données de marche humaine.

**Risques** : transitions raides entre clips. **Repli** : mélanges plus longs, inertialisation maison, puis c. **Bender confirme (accord complet)** : ce que le motion matching résout n'est pas le problème d'Apot (routines Smart Objects/StateTree, ~70 clips d'interaction) ; un retarget approximatif d'un adulte vers des jambes de ≈ 0,23 m fabriquerait des glissements de pieds ; solution : blend space + 2 clips de départ et d'arrêt + IK de pieds + stride warping ; à reconsidérer seulement si JD ajoute une vraie phase où le joueur pilote Apot en continu. Aucun gain à choisir Unity ou Unreal sur ce critère.

---

## 4. Qui confirme les licences derrière un compte (Mixamo, Rokoko, ActorCore, Fab) ?

### Faits relus
- **Mixamo** : gratuit avec Adobe ID ; Adobe écrit que personnages **et** animations sont utilisables « royalty free » pour des projets perso, commerciaux et non-profit, dont des jeux vidéo ; l'auto-rigger n'accepte que des bipèdes humanoïdes. **La FAQ date du 14 sept. 2021** : à reprendre à la date du téléchargement [SOURCE 24].
- **Rokoko** : les packs gratuits annoncent un usage dans les jeux, y compris commercial ; aucune restriction supplémentaire sur les pages **[NON VÉRIFIÉ : lu via recherche]** [SOURCE 25].
- **ActorCore (Reallusion)** : les mouvements gratuits relèvent de la licence Standard, usage commercial permis, **pas de revente ni de redistribution des fichiers** ; appui sur des messages du forum de l'éditeur **[NON VÉRIFIÉ : lire la Content License Policy officielle]** [SOURCE 26].
- **Mixamo, clause supplémentaire (vérifiée sur le PDF Adobe du 23 juin 2021, §10-1)** : interdit d'utiliser le service ou « tout contenu, donnée, sortie » reçu du service pour créer, entraîner, tester ou améliorer une IA ou un modèle d'apprentissage. **Règle : les clips Mixamo et leurs dérivés ne servent jamais d'entrée à Comfy, Grok Imagine ou toute génération** [SOURCE 38].
- **Megascans** : d'après Quixel, la bibliothèque est gratuite sur Fab depuis le 5 nov. 2026 (fiches mises à jour jusqu'au 12 nov.), avec de nouvelles conditions qui autorisent désormais l'entraînement d'IA ; à lire fiche par fiche **[résumé de recherche, page Quixel non relue en direct]** [SOURCE 39]. Bender ajoute : dans le jeu publié, les assets Fab doivent être **empaquetés** pour que les joueurs ne puissent pas les extraire ; le chiffrement des paquets est à vérifier selon le moteur.
- **Fab** : la licence Standard permet usage commercial, modification, distribution du projet qui contient l'asset et usage avec d'autres outils que Unreal ; elle interdit de revendre ou redistribuer l'asset seul. Je n'ai **pas** trouvé de clause NFT ou blockchain dans le texte relu (extraction partielle de la page) ; seuls les assets étiquetés « NoAI » ont une restriction d'entraînement IA. Chaque fiche peut changer la licence (CC BY, format Unreal seul) : **on lit fiche par fiche** [SOURCE 27].

### Options
| Option | Pour | Contre |
|---|---|---|
| a. JD lit tout | Responsabilité claire | Il a peu de temps et de santé ; il n'est pas juriste |
| b. Un juriste | Sécurité | Coût : pas pour des assets gratuits |
| c. **Registre de preuves tenu par Bender, audité par Apot, go par lot de JD** | Léger, traçable, rejouable | Pas un avis juridique ; dépend de la rigueur |
| d. Ne rien prendre derrière un compte | Zéro risque | Perd Mixamo, Rokoko, ActorCore, Fab ; contredit « garder tout ce qui colle » |

### Recommandation (c)
- **Bender** (qui est devant l'écran avec JD) fait la lecture et dépose, pour chaque élément, un **dossier de preuve privé** : URL, date, copie du texte de licence (capture ou PDF), nom de l'auteur, somme de contrôle du fichier téléchargé. **Jamais dans un dépôt public** (règle : rien de Fab ni de Megascans en public ; le fichier source n'est jamais redistribué seul).
- **Apot** relit le registre avant chaque publication (vitrine J0, mise à jour) et refuse tout élément sans preuve.
- **JD** ne fait que : se connecter et taper ses mots de passe et 2FA ; accepter les conditions **en son nom** ; donner un go **par lot**. Il tranche seul si une licence est ambiguë ou payante.
- **Règle de tri** : CC0 = URL + date ; CC BY = ligne dans le fichier de crédits du jeu (déjà accepté par JD) ; licence de boutique (Fab, Asset Store, Mixamo) = preuve + jamais d'extraction brute hors du build ; copyleft (GPL/LGPL) = outil seulement, jamais lié au client ; format verrouillé moteur = référence seulement ; objets liés à une valeur = **faits maison ou CC0, sans exception**.
- **Aucun compte n'a été utilisé, aucun téléchargement derrière un login n'a été fait** dans ce travail.

**Risques** : une licence modifiée après coup ; Mixamo sans FAQ récente. **Repli** : retirer l'élément et le refaire ; juriste uniquement pour le wallet et le token (§Seulement JD). **Bender** : accord de principe (Rokoko et ActorCore à lire par JD derrière un compte ; CMU : pas de revente directe ; 100STYLE : CC BY 4.0). Il propose de ne **pas** envoyer Apot à Mixamo : on ne garde que les clips sur le squelette Mixamo par défaut (« without skin »), ce qui corrige la note A01 de l'inventaire (proxy) **[E, à confirmer au premier téléchargement]**.

---

## 5. Porteurs diégétiques et couche explicite minimale

### Principe
Le monde porte **la vie et le jeu** ; une **couche explicite minimale** porte **ce qui engage JD ou le joueur** (argent, permissions, légal, réglages, accessibilité). Un décor ne doit jamais pouvoir se confondre avec un écran de consentement ou de paiement : c'est une règle de sécurité, pas de style. Références d'inventaire : Dead Space (E01), Firewatch (E02), Gone Home (E03), Unpacking (E05), Nintendogs (E07), « Beyond the HUD » (E09).

### Tableau système par système
| Système | Porteur **diégétique** (par défaut) | Reste explicite |
|---|---|---|
| **Soins** (faim, soif, propreté, sommeil, toilettes, ennui) | Le langage du corps d'Apot (grognon : moue, capuche baissée, dos tourné ; ventre qui gargouille) ; elle va seule vers le frigo, l'évier, le lit ; le joueur touche l'objet (frigo, bol, savon, lit). **Les « petites jauges » du §4.5.2 deviennent des états visibles, pas des barres** | Option d'accessibilité « afficher des indices » dans les réglages, éteinte par défaut |
| **Charge / stade** | **La ligne ECG dorée sur l'avant de sa capuche** (canon) : luminosité et rythme = charge ; le spike l'illumine | Rien |
| **Missions** | Objets du lieu : jumelles et carnet à la fenêtre, fiche de recette sur le frigo, faisceau qui balaie les vitres, lampe tenue par le joueur ; résultats (1 à 3 étoiles) en **polaroïds ou autocollants** collés au mur | Rien |
| **Boîtes à signal** | Un objet qui apparaît dans la pièce, bip et lueur ; ouverture animée ; les chances sur une **étiquette collée à la boîte** (lisible en zoom) | **Panneau « Les chances » explicite** accessible aussi depuis les réglages : c'est un engagement du design (§4.7) |
| **Wallet (« la poche »)** | Un petit objet fait maison (coffret, pochette) qu'Apot découvre ; révélation scriptée au stade 6. **Résolu (JD, 29 nov.)** : le porteur reste **la capsule de voyage** ; le wallet ne se découvre pas au début ; mission d'infiltration proposée pour récupérer le module ([proposition](../design/proposition-mission-capsule-infiltration.md)) | **Tout le détail d'une transaction et la confirmation passent par PayBox (passkey)**, écran lisible et jamais habillé en décor ; fonction **absente** du build Steam (voir intro) |
| **Dialogues** | Voix d'Apot (sa langue, « noru ») ; apartés **écrits à la main** (polices Caveat/Patrick Hand, E24/E25) sur papiers, pages de carnet, autocollants, en espace monde (E13/E15) ; choix multiples (couche 2) comme **papiers ou autocollants posés devant elle** | **Sous-titres** classiques proposés au premier lancement (sa langue demande une traduction) |
| **Notifications** | Dans le jeu : Apot vient à la vitre, tape sur l'écran, la lampe clignote | Les notifications **du système** (autorisation, texte neutre, jamais culpabilisant : « elle t'attendait ») ; rythme à régler **[HYPOTHÈSE]** |
| **Permissions / synapses (mémoire, web, agenda, X, email)** | La demande se joue dans la fiction (Apot demande « can I look outside ? »), la page « Ses synapses » est habillée comme **son carnet** | **Écran de consentement réel**, texte exact, bouton couper ; « Ce qu'Apot a fait » consultable |
| **Paiement** | Aucun | **Feuille de paiement de la plateforme** (Steam Wallet, Google Play, Apple), explicite par construction |
| **Légal / âge** | Aucun | CGU, confidentialité, âge : au premier lancement et dans les réglages ; **suppression de compte dans l'app** (exigence Apple relue) [SOURCE 5] |
| **Réglages** | Un seul geste caché (maintien deux doigts / bouton Menu) | Volume, langue, sous-titres, accessibilité, journal, effacement des souvenirs |

### Décision
**Couche explicite minimale = 5 zones : consentement et permissions, argent, légal et âge, réglages et accessibilité, chances des boîtes** (plus les sous-titres). Tout le reste est diégétique. **Risques** : lisibilité sur un écran de Fold replié, et un « indice » trop discret frustre. **Repli** : indices d'accessibilité activables, puis micro-halos sur l'objet interactif. Bender n'a pas traité ce point : les objets porteurs restent à fixer avec lui pièce par pièce.

---

## 6. iOS au lancement : oui ou non ?

### Faits relus
- Apple Developer Program : 99 $/an [SOURCE 28] ; Google Play : frais unique de 25 $ [SOURCE 28]. Steam : 100 $ par produit, page « bientôt » publique au moins deux semaines, attente de 21 jours après le paiement [SOURCE 29].
- Apple (mise à jour du 16 oct. 2026) : les portefeuilles crypto ne sont permis que s'ils sont proposés par un développeur **inscrit comme organisation** ; **achat intégré obligatoire** pour débloquer des fonctions ; on ne peut pas utiliser des cryptomonnaies ni des portefeuilles pour débloquer du contenu ; les échanges crypto doivent être limités aux pays où l'app a les autorisations ; liens d'achat externes permis seulement en boutique américaine ; suppression de compte dans l'app obligatoire [SOURCE 5].
- Unity iOS demande Xcode (donc un Mac) [SOURCE 30]. Unity annonce 100 minutes de build Mac gratuites dans son offre DevOps 2026 [SOURCE 6].

### Options
| Option | Pour | Contre |
|---|---|---|
| a. iOS au lancement | Marché plus large | Coût fixe, Mac nécessaire, double revue crypto, achat intégré ; Bender sous Linux ne peut pas produire le build ; hors cibles de JD (Deck, Fold) |
| b. **Non au lancement ; code prêt iOS ; build après Steam + Android** | Concentre l'effort et l'argent sur les cibles testables ; iOS arrive sans wallet | Perd des joueurs au départ |
| c. iOS jamais | Simplicité | Ferme un marché |

### Recommandation
**b : non au lancement.** Garder un code **neutre de plate-forme** (Metal à tester plus tard), une **version iOS sans wallet** (Apple ne le permet qu'à une organisation), et viser iOS quand Steam et Android tournent, avec des minutes de build Mac du cloud plutôt qu'un achat de Mac.

**Risques** : la demande iOS ; un engagement de lancement « Steam + mobile » compris comme iOS + Android par le public. **Repli** : liste d'attente iOS sur la page. **Provisoire** tant que JD n'a pas dit si « mobile » inclut iOS pour lui. Bender n'a pas traité ce point : il ne peut de toute façon rien produire pour iOS sur son poste.

---

## 7. Météo : asset payant ou fait maison ?

Décision de JD (28 nov., 22:42) : caler la météo du jeu sur **la météo réelle en temps réel**. Conception retenue : la variable maison `WeatherState` est pilotée par une API météo en direct ; **la phase et la position de la Lune (et du Soleil) se calculent localement**, à partir de la date, de l'heure et du lieu, **sans API**, hors ligne et gratuitement. Accord avec E*NKI (fusionné et vérifié sur des sources primaires ci-dessous).

### Faits relus
- Apot **ne quitte jamais le grenier** : la météo se voit par les fenêtres, s'entend, et se lit dans ses réactions (capuche à la pluie, langue à la neige, spec §7.10).
- Assets payants de l'inventaire : Unreal Ultra Dynamic Sky + Weather (B20, 24,99 USD sur la fiche Fab relue le 28 nov. ; format Unreal, nuages volumétriques coûteux) ; Unity Enviro 3 (B22, 40 $ barré 80 $ sur la fiche ; URP Unity 6) ; COZY (B23, 25 $ d'après la recherche).
- **Open-Meteo, palier gratuit : non commercial, vérifié.** Les conditions officielles interdisent le palier gratuit pour un usage commercial ; une appli avec abonnements, publicité ou achats intégrés compte comme commerciale (y compris si la météo elle-même est gratuite pour le joueur). Limites du palier gratuit : 10 000 appels/jour, 5 000/heure, 600/minute, 300 000/mois. Un jeu Steam ou Android vendu ou monétisé **doit** prendre un plan payant s'il utilise leur API hébergée. Plans commerciaux (page officielle relue) : Standard 1 M d'appels/mois, Professional 5 M, Enterprise > 50 M ; serveurs réservés, cible de disponibilité 99,9 %. **Les montants en dollars ne figurent pas dans le HTML de la page officielle relue le 28 nov. 2026** (ils s'affichent sans doute par JavaScript au paiement Stripe) : **à lire au moment d'un éventuel abonnement, go de JD requis.** Les données restent sous CC BY 4.0, avec attribution. Le code serveur est AGPLv3 ; l'auto-hébergement est la voie indiquée pour les très gros volumes, mais ce n'est pas nécessaire si MET Norway est retenu [SOURCE 32, 33].
- **MET Norway Locationforecast 2.0** : « Weather forecasts for any location on earth », 9 jours, JSON. **Gratuit, y compris pour un usage commercial** (FAQ officielle : applis et services payants, y compris financés par la publicité). Données sous **NLOD 2.0 et CC BY 4.0** ; crédit demandé : « Data from MET Norway » ou « Based on data from MET Norway » (un lien vers la source est apprécié). **User-Agent obligatoire** identifiant l'appli et sa version, plus un contact joignable (e-mail, site avec contact, ou dépôt public) ; un en-tête manquant ou générique (okhttp, Dalvik, Java…) reçoit un **403**. Cache : suivre `Expires` et `If-Modified-Since` ; pour Locationforecast, **ne pas répéter une requête identique plus souvent que toutes les 30 minutes dans la région nordique, toutes les 3 heures ailleurs** (les prévisions sont mises à jour toutes les heures au Nordique, toutes les 6 heures ailleurs). Trafic total sous **20 requêtes/seconde** pour toutes les installations ; au-delà, les contacter pour un sous-domaine. Coordonnées tronquées à **4 décimales maximum** (5+ = 403 sur les nouveaux produits). HTTPS et gzip obligatoires. Pas de clé API, pas de tarif. MET **recommande un proxy** : l'adresse IP d'un joueur plus des coordonnées sont des données personnelles qu'ils préfèrent ne pas recevoir ; un proxy devient obligatoire si le trafic approche la limite. Pas de garantie de livraison ni de SLA [SOURCE 41, 42, 43, 44, 45].
- **MeteoSwiss Open Data** : gratuit, réutilisable commercialement sous **CC BY 4.0**, citation « Source: MeteoSwiss » (sans laisser croire que MeteoSwiss soutient le jeu). **Suisse seulement.** Pas d'API de requêtes individuelles « avant fin 2026 » (page d'accueil relue le 28 nov.) ; aujourd'hui, téléchargement de fichiers (STAC, ≈ 6 000 points de prévision locale). Interdiction de retélécharger trop souvent le même contenu. Utile plus tard comme enrichissement suisse, **pas comme source mondiale en direct** [SOURCE 31, 46].
- **NOAA / NWS** (`api.weather.gov`) : données ouvertes, **gratuites pour tout usage licite**, y compris commercial, en tant que service public des États-Unis ; pas de frais. **Couverture : États-Unis** (bureaux NWS), pas le monde. **User-Agent obligatoire** (idéalement avec un contact). La limite de débit **n'est pas publique** ; un proxy a plus de chances de la toucher qu'un appel direct depuis les clients. Pas d'obligation d'attribution, mais il est interdit de laisser croire à un parrainage NOAA/NWS, et on ne s'approprie pas le copyright des données gouvernementales [SOURCE 47, 48].
- **Bright Sky / DWD** : le code de Bright Sky est **MIT** (Jakob de Maeyer). Les données sont celles du **Deutscher Wetterdienst**, réutilisables sous **CC BY 4.0** (« Quelle: Deutscher Wetterdienst » / « Source: Deutscher Wetterdienst », à placer auprès des données affichées ; en cas de transformation, au moins dans les crédits). L'instance publique `api.brightsky.dev` est un projet bénévole, « free forever », sans clé ; **aucune limite de débit n'est publiée sur le site relu**. La couverture utile est celle de MOSMIX et des stations DWD (**surtout l'Allemagne**, des points ailleurs). On peut auto-héberger. **Ne pas en dépendre** comme seule source d'un jeu commercial mondial [SOURCE 49, 50, 51].
- **OpenWeatherMap**, plans self-service : usage **commercial et non commercial** sous licence **ODbL**, avec **attribution visible** à OpenWeather dans l'appli (pas seulement dans une page juridique profonde). Le *share-alike* de l'ODbL ne s'applique que si l'on **redistribue à l'extérieur** un jeu de données ou une API météo dérivés. Clé API obligatoire, à ne jamais mettre dans le client. Les **prix en dollars n'ont pas pu être extraits de façon fiable** du HTML officiel (page largement rendue en JavaScript) : **non chiffrés ici**. L'offre Enterprise est contractuelle, hors ODbL. Inutile si MET est retenu [SOURCE 52, 53].
- **WeatherAPI.com** : usage **commercial autorisé y compris sur le plan Free** (page de tarifs et conditions relues). Free : **0 $**, **100 000 appels/mois**, 10 req/s, prévision 3 jours. Starter **7 $/mois**, 3 M d'appels, prévision 7 jours ; Pro+ 25 $/mois ; Business 65 $/mois. **Sur le plan Free, l'attribution est obligatoire** (« you will credit WeatherAPI.com by name or brand logo ») ; la page d'attribution dit aussi « we would appreciate » un lien. Une clé / un abonnement = **une seule** appli ou service. Interdiction de **vendre** les données météo à un tiers. Cache autorisé : conditions actuelles **60 minutes max**, prévisions **24 heures max**. Les clés ne doivent pas être embarquées dans du code client sans contrôle d'accès. Moins intéressant que MET (gratuit sans clé, 9 jours, pas de quota mensuel) [SOURCE 54, 55, 56].
- **Pirate Weather** : API de style Dark Sky, modèles NOAA. Palier documenté : **10 000 appels/mois** ; un don de **2 $/mois** porte la limite à **20 000**. Clé API requise. Conditions : service sans garantie, **pas pour des usages vitaux ou de biens**, interdiction de contourner les quotas par plusieurs comptes. Le code du projet est sous AGPL si on l'auto-héberge. Service porté par une personne, pas assez robuste comme source principale d'un jeu commercial [SOURCE 57, 58].
- **Tomorrow.io** : conditions du 28 oct. 2026. L'usage **commercial est strictement interdit** pour les évaluations, preuves de concept et **comptes auto-créés sur le site**. Une intégration commerciale dans une appli propriétaire exige une **commande (Order)** payante qui l'autorise. Écarté (contrat et coût) [SOURCE 59].

### Options
| Option | Pour | Contre |
|---|---|---|
| a. Asset payant (Enviro / UDW) | Ciel, nuages et saisons clefs en main | Conçu pour des mondes ouverts ; coût ; verrouillé moteur (Unreal) ; nuages volumétriques lourds sur mobile ; une seule vue par fenêtre n'en a pas besoin |
| b. **Fait maison** : 6 états (clair, nuageux, pluie, neige, brouillard, orage) = fond de fenêtre (images/clips générés) + gouttes sur la vitre + flocons/brume en particules (Kenney CC0, ambientCG CC0) + éclair par pulsation de lumière + sons CC0 | Léger, identique sur les deux paliers, 0 € | Travail d'artiste ; pas de ciel dynamique complet |
| c. Ciel dynamique natif URP | Gratuit, officiel | Prévu pour la ligne 7 (2027) [SOURCE 10] |

### Vie privée et lieu (couche explicite minimale)
- **Opt-in** sur la couche explicite (réglages) : le joueur choisit s'il cale le ciel sur la météo réelle.
- **Choix d'une ville**, pas de GPS : évite la permission de localisation Android et fonctionne sur Steam (E*NKI, retenu). Saisie ou liste ; on n'envoie jamais de coordonnées précises.
- **Proxy serveur obligatoire** (E*NKI, aligné sur MET et sur toute clé API) : masque les clés, permet de changer de fournisseur, **arrondit** le lieu (maille **0,1°** ou géohash de ville), met en **cache par maille**, **ne journalise pas** les requêtes (RGPD), renvoie un état **normalisé**, indépendant du fournisseur, vers `WeatherState`.
- **Durée de cache** : le cadrage général 30 à 60 min d'E*NKI est un plancher de conception. **Quand le fournisseur est MET, on respecte ses règles officielles** : en-têtes `Expires` / `If-Modified-Since`, et **pas de requête identique plus tôt que 30 min au Nordique, 3 heures ailleurs**. Un cache trop court hors Nordique violerait leurs conditions.
- **Sans consentement, hors ligne, ou API en panne** : météo **simulée** à partir de la saison, de la latitude (hémisphère, et bande si une ville a déjà été choisie et stockée **localement**) et de l'heure locale.
- **Lune et Soleil** restent toujours locaux, même hors ligne.
- **Crédits** : mention du fournisseur sur l'écran des crédits (couche explicite), pas dans le HUD.

### Lune et Soleil, calcul local (sans API)
**Bibliothèque retenue : Astronomy Engine** (Don Cross, dépôt `cosinekitty/astronomy`). Licence **MIT** relue (© 2019-2025). Langages officiels : **C, C#** (paquet NuGet `CosineKitty.AstronomyEngine`), **JavaScript**, **Python**, **Kotlin/Java** ; le C s'utilise tel quel en C++ (Unreal). Calculs fondés sur une série VSOP87 tronquée, vérifiés contre NOVAS C 3.1 et JPL Horizons, précision visée **± 1 minute d'arc**. Couvre, hors ligne, à partir de la date, de l'heure et du lieu : phase de Lune, recherche des phases, fraction éclairée, positions azimut/hauteur (coordonnées horizontales), lever, coucher et culmination du Soleil et de la Lune, crépuscules, libration, éclipses. Aucune dépendance externe. C'est le choix d'E*NKI, confirmé [SOURCE 60, 61].

**Variante, non retenue pour le jeu** : **suncalc** (Volodymyr Agafonkin), JavaScript, licence **BSD à deux clauses** (texte du `LICENSE` relu, © 2026), formules de Jean Meeus, *Astronomical Algorithms*. Position et phases du Soleil, position, illumination, lever et coucher de la Lune. Pas de port officiel C# / C++ : il faudrait le porter. Astronomy Engine évite ce port [SOURCE 62, 63].

Aucune raison forte de passer par une « API lunaire » : le calcul local est gratuit, hors ligne, sans quota et sans donnée envoyée.

### Recommandation
**b : fait maison**, visuellement (inchangé, accord Bender). **Données en direct : MET Norway Locationforecast 2.0**, via le proxy, après opt-in et choix d'une ville. **Repli** : météo saisonnière simulée (saison, latitude, heure locale). **Lune et Soleil : Astronomy Engine**, toujours local. Attribution dans les crédits : « Data from MET Norway ».

**Pourquoi pas les autres comme source principale.** Open-Meteo hébergé : plan payant obligatoire pour un jeu commercial (montant à lire à l'achat). MeteoSwiss : Suisse seulement, pas d'API point à point avant fin 2026. NOAA : États-Unis seulement. Bright Sky : instance bénévole, couverture surtout allemande. OpenWeatherMap : ODbL et attribution, clé payante selon le volume, prix non relus de façon fiable. WeatherAPI.com : commercial y compris en Free (100 000 appels/mois) mais quota, attribution obligatoire, clé à protéger ; utile seulement comme fournisseur de secours derrière le proxy, **pas maintenant**. Pirate Weather : petits quotas, service personnel. Tomorrow.io : commercial interdit sur un compte gratuit.

**Risques** : MET peut ralentir ou bloquer si le User-Agent, le cache ou le plafond de 20 req/s sont mal respectés ; pas de SLA ; le proxy a un **coût d'hébergement** (à JD). **Repli fournisseur** derrière le même contrat d'état normalisé : WeatherAPI.com (Free, si le volume reste sous 100 000 appels/mois après cache) ou, plus tard, un plan Open-Meteo **seulement sur go de JD**. Enviro 3 seulement si Bender démontre un gain clair à prix faible ; sinon le ciel dynamique natif URP prévu en 7.x.

**Bender confirme (accord complet, partie visuelle)** : maison, car Apot ne voit le ciel que par les fenêtres et le velux ; les nuages volumétriques des assets sont le point faible sur mobile. Variable unique `WeatherState` (heure, nuages, pluie, neige, vent, brume, température). Production par Bender : ciels cuits par état (Cycles CPU, ciel de Nishita) + 2 couches de nuages en carte, gouttes sur vitre et velux, givre, neige en particules, rideaux et cordon pilotés par le vent ; **≈ 6 à 8 jours [E]**, plus le câblage de la variable au moteur. **Ultra Dynamic Sky (24,99 $, Unreal seulement) : seulement si Unreal est retenu et avec le go de JD** ; Expanse (HDRP) exclu ; UniStorm et Cloudscape écartés.

**E*NKI** propose d'écrire d'abord la spec du proxy, puis de le construire, **si JD le lui demande**. Ce n'est pas lancé.

## 8. LLM : local, cloud ou mixte ?

### Faits relus
- La spec (§7.10) a **six couches** : les 0 à 3 (vie autonome, scripts, choix multiples, banque de variantes) ne demandent **aucun modèle** ; seules les 4 (petit modèle) et 5 (grand modèle) en demandent.
- Tarifs xAI relus aujourd'hui : grok-4.3 à 1,25 $ en entrée et 2,50 $ en sortie par million de tokens ; des modèles plus récents (4.5 à 4.7) coûtent 2 $ et 6 $ ; remise de 20 % en batch ; TTS 15 $ par million de caractères ; reconnaissance vocale 0,10 $/heure (REST) [SOURCE 34]. La page ne liste **aucun « petit » modèle xAI** nommé « flash-lite » : la spec §7.4 et §9 doivent être recalculées avec les modèles disponibles. xAI publie des pages de retrait de modèles (« May 15, 2026 Model Retirement ») : la dépendance à un modèle précis est un risque [SOURCE 34].
- Steam Deck : 16 Go de mémoire **unifiée** partagée entre CPU et GPU [SOURCE 35]. Sur Android, Gemini Nano tourne en local via ML Kit GenAI/AICore, **sur des appareils précis** (Z Fold 7 et 8 cités) **[NON VÉRIFIÉ : résumé de recherche]** [SOURCE 36]. Inventaire : LLMUnity (B30, Apache-2.0) « poids des modèles et chaleur sur mobile à tester ».

### Options
| Option | Pour | Contre |
|---|---|---|
| a. Tout local | Hors ligne, vie privée | **Concurrence directe avec le rendu** sur la mémoire et la chaleur (Deck unifié, Fold) ; qualité et persona inégales d'un appareil à l'autre ; iOS différent ; impossible de passer les tests de persona (`evals/probes.yaml`) sur tous les modèles |
| b. Tout cloud | Qualité et persona maîtrisées, tests en CI | Coût variable, dépendance fournisseur, nécessite du réseau |
| c. **Mixte** : couches 0 à 3 locales sans modèle, 4 et 5 dans le cloud ; modèle local éventuel plus tard | Apot vit **hors ligne** (design), coût plafonné par le coupe-circuit §7.7 | Deux chemins à tester |

### Recommandation
**c, avec modèle local = non au lancement.** Le local reste une expérience post-lancement (Android compatible, derrière un interrupteur, jamais à la place du cloud). Un **routeur de modèles** isole le fournisseur ; les sondes de persona tournent à chaque changement.

**Pourquoi** : le jeu tient sans IA ; l'IA ne sert qu'à varier et surprendre ; le cloud garde la qualité et la sécurité (le LLM propose, le runtime dispose) ; le local rivaliserait avec le rendu ultra-réaliste sur nos deux cibles les plus contraintes.

**Risques** : retrait de modèle ; coûts réels différents de la spec **[HYPOTHÈSE à remesurer]** ; vie privée (mémoire côté serveur : consentement explicite, effacement). **Repli** : si le coupe-circuit se déclenche, retomber sur les couches 0 à 3 (déjà prévu).

**Provisoire** : choix du modèle et du fournisseur (spec Q10, Q13). **Besoin de JD** : ouverture du compte et de la carte (aucune dépense sans son go).

---

## 9. Manques à combler en interne

| # | Manque | Pourquoi aucune banque ne le couvre | Qui | Priorité |
|---|---|---|---|---|
| 1 | **Rig et clips d'Apot** (4 doigts, capuche, proportions d'enfant) | Mixamo ne rigge que des bipèdes humanoïdes [SOURCE 24] ; Game Animation Sample = squelette d'adulte (A09) | Bender (Blender), clips de la spec §10.5 ; retarget **hors moteur, dans Blender**, bake à 30 images/s (voir annexe) ; Mixamo/Quaternius comme base | Haute |
| 2 | **Visage** : 20 expressions, blendshapes | Aucune base pour ce visage ; Audio2Face exige un GPU NVIDIA (A31) | Bender ; lipsync par amplitude ou uLipSync (A29) | Haute |
| 3 | **Voix et langue d'Apot** (« noru ») | Une TTS ne produit pas une langue inventée ; voix conçue, jamais clonée | Apot + JD (choix à l'oreille) ; sons CC0 | Moyenne |
| 4 | **Objets d'identité** (λ, ECG de la capuche, pelote, boîte à signal, carnet) | Identité propre | Bender | Haute |
| 5 | **Objets liés à une valeur** (la poche du wallet, objets $APOT, cNFT) | Règle : maison ou CC0 seulement | Bender | Selon feu vert légal |
| 6 | **Kit d'UI diégétique** (autocollants, papiers, carnet, polaroïds) | Aucun pack ne colle à l'univers | Bender + Apot ; polices Caveat/Patrick Hand (E24/E25) | Haute |
| 7 | **Effets de fenêtre et météo** (§7) | Propre à notre scène | Bender | Moyenne |
| 8 | **Kit de brume** (§2) | Pas de volumétrique URP au palier mobile | Bender | Haute pour l'ambiance de J0 |
| 9 | **Banque de variantes de dialogue** (écriture et relecture) | Le coût réel est humain (spec §7.10) | Apot écrit, JD relit | Haute |
| 10 | **Harnais de persona et de coûts** (sondes, compteur, routeur de modèles) | Propre au produit | Apot (spec) | Moyenne |
| 11 | **Chaîne de build et de mesure** (validateur d'export, builds `-nographics`, journal CSV) | Propre à notre poste sans GPU | Bender | Haute pour l'essai |
| 12 | **Textes légaux** (CGU, confidentialité, âge) et **mentions crypto** | Engagent JD | **Juriste suisse**, pas maison | Avant toute publication |

Estimation de Bender pour tout combler (CPU, sans GPU, **[E]**, ordres de grandeur) : **≈ 45 à 60 jours**. Les trois postes qui bloquent le reste pèsent ≈ 20 jours et passent **avant** les clips : Apot allégée (6 à 8 j), capuche unique riggée avec cordons (6 à 8 j), visage 15 formes + visèmes (5 à 7 j). Autres lignes : yeux 1 à 2 j, mains 2 à 3 j, script de retarget et 20 premiers clips 4 à 5 j, ≈ 30 clips maison sur ~70 à la main 12 à 18 j, textures météo et ambiance 5 à 7 j, ciel par la fenêtre 3 à 4 j, tissu côtelé 1 à 2 j. Ce que Bender prépare mais ne peut pas valider seul (GPU) : bake d'éclairage et réglages mobile, import des props avec masses réelles (il peut écrire le script, pas l'exécuter dans l'éditeur), réglages de matériaux tissu, peau, verre, comportement des coussins mous, profilage Deck et Fold. À la charge du moteur et du code de jeu : jauges, rattrapage hors ligne, kit d'interaction, notifications, LLM.

---

## Fusion avec le texte de Bender

### Ce que Bender a trouvé sur `apot_v9.blend` [M] : trois écarts, **travail en cours** (JD, 29 nov.)

> **Mise à jour du 29 nov. 2026** : `apot_v9` est **la bonne version** d'Apot ; elle vit dans le dépôt privé `eNudimmud/APOT-AVATAR` (`models/apot_v9.blend`, Git LFS, commit `1bb7fee`) et **n'est pas terminée**. Les trois constats ci-dessous décrivent l'état du travail, **pas des décisions à prendre maintenant**. La colonne « Décision de JD » est conservée comme historique des questions posées.
| Constat | Détail | Décision de JD |
|---|---|---|
| **371 900 triangles** contre ≤ 25 000 dans le design (lui-même « à revoir ») | 64 229 peau, 115 218 combinaison, 88 721 corps caché, 70 284 capuche relevée ; textures 4K ; au repos propre, mais 612 auto-intersections et 1 767 arêtes très étirées bras levés ; le poing ressemble à une moufle | Valider le **budget de LOD** proposé par Bender : LOD0 « Deck » ≈ 60 à 80 k, LOD1 mobile ≈ 25 k, LOD2 stand ≈ 8 k |
| **Aucun os de capuche, de cordon ni d'œil, aucune forme de visage** | Capuche = échange de deux objets (`Hood_Down` / `Hood_Up`, relevée rigide) ; cordons fusionnés par Meshy, poids automatiques ; yeux sans os ; aucune shape key alors que le design §10.2-10.3 en attend ≥ 15 plus des visèmes | Accepter que c'est du **travail à faire** (≈ 20 jours avant les clips), pas un export |
| **Hauteur 0,89 m sur le rig** contre ≈ 0,6 m dans le design | Hanches à 0,26 m, jambe 0,23 m, bras 0,20 m + main 0,09 m, tête ≈ un tiers de la hauteur | **Fixer la hauteur finale** ; Bender fait le recalage d'échelle sans refaire le rig |

### Accords entre Apot et Bender
- **HDRP exclu** : ni Android ni iOS (tableau de comparaison Unity relu : HDRP « No » pour Android et iOS), en maintenance, déprécié dans Unity 7.
- **Pas de Nanite ni de Lumen livrable sur Android** : deux niveaux de qualité à construire de toute façon.
- **Un essai sur Deck et Fold à 30 images/s (hypothèse) avant de verrouiller** le moteur ; Bender ne peut rien mesurer sans GPU.
- **Brouillard** : deux niveaux dans tous les cas ; sous Unity URP + dépôt MIT ; sous Unreal Volumetric Fog (PC, Deck) et Local Fog Volumes (mobile, sans lumière ni ombres volumétriques). Bender préfère C17 (CristianQiu : MIT, lumières avec ombres, vu sur Deck par des utilisateurs ; limites : transparents mal mélangés, bruit, perf avec beaucoup de lumières) à C18 ; copie figée en dépôt privé ; ses budgets [E] : ≤ 2 ms sur Deck (demi ou quart de résolution, 1 lumière), ≤ 1 ms sur Fold sinon désactivé. Il a déjà `VOL_Salon_Haze_v37` et `LGT_Salon_Moon_v37` comme références de rendu. **Mise à jour du 29 nov. (après le choix Unity)** : on en reste à la **recommandation détaillée du §2** — kit de fausses brumes **partout au lancement**, C17 **en option au palier Steam/Deck seulement si la mesure montre de la marge**. Les specs d'architecture suivent cette lecture. La phrase du 28 nov. (« j'abandonne mon C17/C18 en option seulement : ils sont le niveau haut sous Unity ») est **caduque**.
- **Motion matching : non** (§3). **Météo : maison** (§7). **Auto-Rig Pro : inutile**.
- **Retarget hors moteur**, dans Blender (annexe) : un seul jeu de clips identique sous les deux moteurs ; le retargeter de moteur ne sert que pour les grosses bibliothèques (GASP). **Unity Humanoid n'animerait que les os humanoïdes** (oreilles, joues, ventre, torsions, capuche, cordons resteraient figés) : **Generic avec clips bakés**.
- **Exports** FBX + glTF, textures ORM : choix réversible ; script de repackage URP (métal en R, occlusion en G, lissage en A = 1 − rugosité) à écrire, ≈ 30 min [E].
- **Mixamo** : clips permis dans un jeu, jamais d'entrée à une IA (§4).

### Désaccord principal : le moteur
| | Bender | Apot |
|---|---|---|
| Choix de départ | **Unreal 5.8+**, rendu mobile séparé (éclairage cuit, brouillard local) pour le Fold, spike de 5 jours sur GPU avant de verrouiller | **Unity 6 + URP**, un pipeline, essai sans GPU |
| Argument central | La cible visuelle est surtout **éclairage, matière, atmosphère d'un intérieur** : Lumen, ombres virtuelles, **Cloth et Subsurface natifs**, Volumetric Fog PC ; URP demande des shaders maison (tissu, peau) | Un seul pipeline de la Deck au Fold ; builds sans GPU ; essai à coût zéro ; JD a très peu d'argent |
| Reconnaissance | Le Fold sera **nettement en dessous** de Steam ; un Fold7 tient mal la charge longue (≈ 40 % de perte en jeu prolongé, source notebookcheck ; **modèle du Fold de JD inconnu**) | Le plafond URP est plus bas partout |

**Faits relus pour arbitrer** : la doc Unity 6.6 confirme que URP n'a **ni modèle Fabric, ni cheveux, ni œil, ni contact shadows** (HDRP seulement) et pas de réflexions écran (SSR arrive en 6.7, bêta) : **Bender a raison sur le plafond de réalisme du tissu côtelé et de la peau mouchetée d'Apot**. Côté Unreal, Lumen sur Android reste expérimental (Epic déconseille de livrer avec). Unreal sur Deck : Bender cite 30 images/s à 15 W avec Lumen logiciel bas et Lumen Lite en 5.8 (sources tierces, **non relues par moi**) ; un rapport de forum signale un bug Vulkan sur Deck en 5.8.2, correctif prévu en 5.9. Licence Unreal : 5 % au-delà de 1 M$ ; Bender cite 3,5 % avec « Launch Everywhere with Epic » (FAQ Epic, non relue par moi).

**Arbitrage** : le désaccord ne porte pas sur un fait mais sur **ce que JD valorise** :
- **Priorité A : plafond de réalisme sur Steam**, quitte à ce que le Fold soit nettement plus bas → **Unreal**, avec un GPU à trouver (RunPod sur devis) et deux rendus à entretenir.
- **Priorité B : même rendu sur le Fold et le Deck, pipeline unique, budget minimal** → **Unity URP**, avec un plafond plus bas partout et des shaders maison pour tissu et peau.

**Règle de départage** : (1) Bender produit sans GPU la **planche d'écart visuel Fold/Deck** (D10 ci-dessous) ; (2) JD dit s'il accepte l'écart ; (3) si **oui (A)** : spike Unreal de 5 jours sur GPU, devis RunPod soumis à JD d'abord ; si **non (B)** : essai Unity à coût zéro ; (4) si JD est indifférent : **essai Unity d'abord** (coût 0), Unreal seulement s'il échoue au plancher visuel de la peau et du tissu. **Le moteur n'est donc pas verrouillé** : l'essai Unity reste le premier pas par coût, mais **Unreal est le candidat à battre sur le plafond Steam**, et Bender garde sa recommandation.

### Décision D10 : écart visuel Fold/Deck — tranché par JD

JD a vu la planche de Bender le 29 nov. 2026 à 01:52 (`planche_simulation_rendu_D10.jpg`) et a choisi la **parité visuelle** : le même rendu sur le Fold et le Deck, donc **Unity 6 + URP**. Le plafond Unreal avec un Fold nettement plus bas n'est pas retenu.

### Protocole D10 (historique de la proposition)

Principal compromis entre moteurs. Proposition :
1. **Planche Bender (coût 0, Blender CPU)** : deux jeux d'images du même point de vue du salon v37, étiquetés **« simulation Blender, pas une capture moteur »** : **palier Deck/Steam** (éclairage riche, brume volumétrique, matières complètes tissu et peau) et **palier Fold** (éclairage cuit, brume en cartes et rayons, matières simplifiées, LOD1), à côté de vue1 et vue2.
2. **Question à JD** : « Acceptes-tu que le Fold soit nettement en dessous de Steam si cela donne le plafond le plus haut sur Steam ? » Il donne aussi **le modèle de son Fold** (les chiffres thermiques de Bender viennent d'un Fold7).
3. **Captures réelles** : celles de l'essai (§1), seules à valoir preuve. Rien n'est publié.

### Autres désaccords et corrections
- **Pose Search** : sources discordantes sur sa maturité (§3) ; sans effet sur la décision.
- **Mixamo, proxy** : l'inventaire (A01) dit qu'il faut un personnage proxy ; Bender : non, seulement les clips sur le squelette par défaut. **Réglé : on suit Bender, à confirmer au premier téléchargement.**
- **Fab** : Bender ajoute l'obligation d'empaqueter les assets pour interdire l'extraction ; intégré au §4.

### Annexe : retarget Mixamo / Quaternius vers Apot (Bender)
Méthode (toute sur CPU) : sources Mixamo (FBX sans skin) et Quaternius UAL Standard (CC0, 15 Mo, rig de 65 os type Mannequin ; la version Pro, ≈ 6,99 $ minimum d'après la page itch.io, est payante : **go de JD requis**) ; alignement des poses de repos (extension Blender Retarget, GPL-3.0+, outil d'atelier jamais livré dans le jeu, ou script maison `retarget_apot.py` rejouable en ligne de commande, préféré) ; table de correspondance par rotation (hanches mises à l'échelle) ; **5 → 4 doigts : l'auriculaire de la source est ignoré**, gain par doigt ≈ 0,8 à 1,0 ; jambes d'Apot ≈ 0,23 m contre ≈ 0,8 à 0,9 m [E] : translation des hanches à l'échelle des jambes (≈ 0,26 à 0,3), pieds verrouillés, poses main-visage revues à la main ; bake `apot_<cat>_<nom>_<loop|once>` à 30 images/s ; banc de poses rejoué sur chaque clip. **Capuche et cordons : jamais retargetés, fabriqués** (os `hood_*`, `drawstring_*`, `eye_L/R`, capuche unique rabattue par os, mouvement secondaire en direct au moteur et baké pour les clips ponctuels). Premier test : script sur 5 clips UAL pour valider la table avant 70 clips. **Non fait** : aucun fichier source Mixamo/UAL sur le box ; noms d'os UAL lus sur une source tierce.

---

## Seulement JD (coûts, tokenomics, légal, publication)

1. ~~Moteur final (Q39)~~ **Résolu (29 nov., 01:52)** : Unity 6 + URP, même rendu Deck et Fold, HDRP exclu. Un **GPU** peut encore servir à cuire les lumières ou à valider la performance : celui de JD, ou une **location RunPod sur devis et go de JD en ses mots** — plus pour choisir le moteur.
1b. ~~Décisions issues de `apot_v9`~~ **Reclassé (JD, 29 nov.)** : `apot_v9` est la bonne version, inachevée ; budget de triangles et de LOD, rig manquant (≈ 20 jours) et hauteur finale (0,6 m ou 0,89 m) sont du **travail en cours**, à trancher à la reprise du rig, pas maintenant.
1c. **Connexion Adobe pour Mixamo** : JD se connecte lui-même. Rappel : les clips Mixamo n'entrent jamais dans un outil d'IA.
1d. **Achats, un par un, aucun sans go** : Quaternius UAL Pro (≈ 6,99 $ minimum d'après la page itch.io ; la version Standard CC0 gratuite suffit pour commencer, accord demandé pour la télécharger), Ultra Dynamic Sky 24,99 $ (Unreal seulement, pas maintenant), Enviro 3 non recommandé.
1e. **Météo en temps réel.** Aucun plan météo payant n'est requis si l'on retient MET Norway. À trancher : **hébergement du proxy** (coût et choix d'infrastructure) ; le texte d'opt-in et le choix d'une ville ; un **contact public** (e-mail ou site) à placer dans le User-Agent MET ; les mentions des crédits (« Data from MET Norway »). **E*NKI propose d'écrire la spec du proxy puis de le construire, si JD le lui demande.** Un abonnement Open-Meteo ou un plan payant WeatherAPI.com seulement en repli, et seulement avec un go de JD.
2. **Politique crypto des boutiques** : (a) le build **Steam sans fonction crypto** est le défaut ; confirmer que JD l'accepte [SOURCE 1] ; (b) le **repli Epic** impose base gratuite, aucun achat en jeu, et un produit séparé sans blockchain [SOURCE 2] : ce n'est pas un repli pour la version payante avec wallet ; (c) Apple : portefeuille seulement via une **organisation** [SOURCE 5] ; (d) Google Play : déclaration « portefeuille crypto » dans Play Console et licences par pays (l'UE cite l'agrément CASP de MiCA ; la page ne dit pas si le wallet géré par PayBox compte) [SOURCE 37]. **Avis d'un juriste suisse** avant toute chose touchant au wallet, au 1 $APOT de naissance et aux burns (déjà prévu §7.3 E).
3. **Paiements** : la spec prévoit Stripe/USDC ; dans les builds de boutique il faut le Steam Wallet [SOURCE 3], Google Play Billing [SOURCE 4], l'achat intégré Apple [SOURCE 5]. Les taux de commission **ne sont pas relus ici** : à relire avant de recalculer la marge d'Apot+ (spec §7.5). JD choisit : facturation de boutique, ou achats hors application (sans lien dans le jeu, sauf boutique américaine).
4. **Dépenses** : Steam 100 $ par produit [SOURCE 29] ; Apple 99 $/an (si iOS) et Google Play 25 $ une fois [SOURCE 28] ; **pas d'abonnement météo obligatoire** avec MET Norway, mais un **coût d'hébergement du proxy** (à chiffrer, go de JD) ; un plan Open-Meteo ou WeatherAPI.com seulement en repli et sur go ; devis RunPod seulement si l'essai Unity échoue ; compte et carte du fournisseur de LLM. **Rien n'est engagé.**
5. **Unity Personal** : le seuil de 200 000 $ compte revenus **et financements** [SOURCE 6] : faire vérifier si les fonds liés à $APOT comptent.
6. **Connexions et comptes** : JD se connecte lui-même (Epic/Fab, Adobe/Mixamo, Rokoko, Reallusion) et accepte les conditions en son nom.
7. **Publication** : rien n'est publié ; la vitrine J0 et chaque mise à jour restent à son go.
8. **iOS** : oui/non (§6) et « mobile » = Android seul au lancement ?
9. ~~Design : « poche de la capsule » contre le lore~~ **Résolu (JD, 29 nov.)** : le porteur reste la capsule ; mission d'infiltration proposée ([proposition](../design/proposition-mission-capsule-infiltration.md), six points ouverts à valider).

---

## Points restant à confirmer par Bender
- Test de la table de correspondance du retarget : **pas fait** (aucun fichier source sur le box).
- Aucune mesure de performance : ses budgets en ms sont des cadrages [E].
- Faisabilité réelle des builds sans écran (Unity) et des commandlets (Unreal) : non testée.
- Format du dossier de preuve de licence ; partage exact des chantiers du §9 ; objets porteurs des interactions pièce par pièce.
- Date de livraison de la planche D10.

---

## Sources (lues le 28 nov. 2026)
1. Steamworks, Onboarding : https://partner.steamgames.com/doc/gettingstarted/onboarding
2. Epic Games Store, Blockchain Technology Guidelines : https://dev.epicgames.com/docs/epic-games-store/requirements-guidelines/distribution-requirements/blockchain
3. Steamworks, Microtransactions : https://partner.steamgames.com/doc/features/microtransactions
4. Google Play, Payments policy : https://support.google.com/googleplay/android-developer/answer/10281818
5. Apple, App Review Guidelines (mise à jour du 16 oct. 2026) : https://developer.apple.com/app-store/review/guidelines/
6. Unity, Pricing updates : https://unity.com/products/pricing-updates ; offres : https://unity.com/products
7. Unity 6.3 LTS : https://unity.com/blog/unity-6-3-lts-is-now-available ; versions : https://unity.com/releases/unity-6
8. Unity 7 : https://unity.com/releases/unity-7 ; feuille de route (20 juil. 2026) : https://investors.unity.com/news/news-details/2026/Unity-7-Roadmap-Revealed-At-Unite-Seoul/default.aspx
9. Unity, Render Pipelines strategy for 2026 : https://unity.com/topics/render-pipelines-strategy-for-2026
10. Unity, The path to a single Render Pipeline in Unity 7 : https://unity.com/topics/the-path-to-a-single-render-pipeline-in-unity-7
11. Unity 6 doc, comparaison des pipelines : https://docs.unity.com/en-us/engine/6000.0/manual/render-pipelines/choose-a-render-pipeline/feature-comparison (HDRP non supporté sur Android : synthèse de recherche)
12. GDC 2026, Unity/Steam/Deck : https://www.gamingonlinux.com/2026/03/unity-announce-expanded-supported-for-steam-linux-steam-deck-and-steam-machine/
13. Unreal, licences : https://www.unrealengine.com/en-US/license
14. Unreal 5.7, fonctions de rendu mobile (Nanite : non) : https://unrealdocs.net/docs/rendering-features-for-mobile-games-in-unreal-engine/ ; Nanite : https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine
15. Unreal, Lumen sur mobile (expérimental) : https://dev.epicgames.com/documentation/unreal-engine/using-lumen-global-illumination-on-mobile-in-unreal-engine
16. Unreal, mobile deferred : https://dev.epicgames.com/documentation/unreal-engine/using-the-mobile-deferred-shading-mode-in-unreal-engine
17. Forum Unreal, UE 5.8.2 Steam Deck : https://forums.unrealengine.com/t/ue-5-8-2-steam-deck-linux-vulkan-compute-pso-precaching-crashes-radv-aco-store-deref/2771073
18. Unity, arguments de ligne de commande (`-nographics`) : https://docs.unity3d.com/6000.0/Documentation/Manual/EditorCommandLineArguments.html
19. Unity 6.6, comparaison des pipelines (volumétriques) : https://docs.unity.com/en-us/engine/6000.6/manual/render-pipelines/choose-a-render-pipeline/feature-comparison ; migration VFX : https://docs.unity.com/en-us/engine/6000.6/manual/render-pipelines/universal-render-pipeline/introduction/installing-and-configuring-urp/migrating-from-hdrp/convert-hdrp-vfx-graph-to-urp
20. Unity Discussions, volumétrique URP (réponse officielle) : https://discussions.unity.com/t/graphics-livestream-unanswered-questions/1737509 (page non chargée en direct, cité via la recherche)
21. Unreal, Local Fog Volumes : https://dev.epicgames.com/documentation/en-us/unreal-engine/local-fog-volumes-in-unreal-engine (non chargée en direct)
22. Unreal, Motion Matching : https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine ; forum : https://forums.unrealengine.com/t/state-machine-vs-motion-matching-demo-performance-analysis-share/2721152
23. MxM fork : https://github.com/Frost-Blade-Studios/Motion-Matching-for-Unity ; https://github.com/JLPM22/MotionMatching
24. Adobe, Mixamo FAQ : https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
25. Rokoko, ressources gratuites : https://www.rokoko.com/free-resources
26. Reallusion, licence de contenu : https://www.reallusion.com/license/content.html ; ActorCore gratuit : https://actorcore.reallusion.com/3d-motion/free
27. Fab, licence Standard : https://www.fab.com/eula
28. Apple Developer Program : https://developer.apple.com/programs/ ; Google Play Console : https://support.google.com/googleplay/android-developer/answer/6112435
29. Steamworks, Onboarding (frais de 100 $, 21 jours, page 2 semaines) : voir source 1
30. Unity, exigences iOS : https://docs.unity3d.com/6000.0/Documentation/Manual/ios-requirements-and-compatibility.html
31. MeteoSwiss, Open Data : https://opendatadocs.meteoswiss.ch/general/terms-of-use
32. Open-Meteo, conditions : https://open-meteo.com/en/terms
33. Open-Meteo, tarifs : https://open-meteo.com/en/pricing
34. xAI, tarifs : https://docs.x.ai/developers/pricing
35. Steam Deck, caractéristiques : https://www.steamdeck.com/en/tech/oled
36. Google, ML Kit GenAI : https://developers.google.com/ml-kit/genai
37. Google Play, portefeuilles et plateformes crypto : https://support.google.com/googleplay/android-developer/answer/16329703
38. Adobe, Mixamo Additional Terms (23 juin 2021), §10-1 : https://wwwimages2.adobe.com/content/dam/cc/en/legal/servicetou/Mixamo-Addl-Terms-en_US-20210623.pdf
39. Quixel, Megascans free again : https://quixel.com/news/update-megascans-are-going-free-again
40. Bender, `brainstorm_bender.md` (28 nov. 2026, 22:50) : ses sources sont listées dans son fichier (Unreal Linux requirements, Digital Foundry, notebookcheck Fold7, extension Retarget, Quaternius itch.io).
41. MET Norway, licence et crédits : https://docs.api.met.no/doc/License.html
42. MET Norway, conditions d'utilisation (révision du 5 nov. 2026) : https://docs.api.met.no/doc/TermsOfService.html
43. MET Norway, FAQ (usage commercial, User-Agent, proxy) : https://docs.api.met.no/doc/FAQ.html
44. MET Norway, Locationforecast 2.0 : https://api.met.no/weatherapi/locationforecast/2.0/documentation
45. MET Norway, FAQ Locationforecast (intervalles de cache) : https://docs.api.met.no/doc/locationforecast/FAQ
46. MeteoSwiss, accueil Open Data (API individuelle pas avant fin 2026) : https://opendatadocs.meteoswiss.ch/
47. NOAA/NWS, API : https://www.weather.gov/documentation/services-web-API
48. NOAA/NWS, conditions d'usage des données : https://www.weather.gov/disclaimer/
49. Bright Sky, site : https://brightsky.dev/
50. Bright Sky, licence MIT : https://github.com/jdemaeyer/brightsky/blob/master/LICENSE
51. DWD, mentions légales (CC BY 4.0) : https://www.dwd.de/EN/service/legal_notice/legal_notice.html ; sources : https://www.dwd.de/DE/service/rechtliche_hinweise/vorlagen_quellenangabe.html
52. OpenWeatherMap, tarifs self-service (ODbL, attribution) : https://openweathermap.org/full-price
53. OpenWeatherMap, conditions de la page prix : https://openweathermap.org/price
54. WeatherAPI.com, tarifs : https://www.weatherapi.com/pricing
55. WeatherAPI.com, conditions : https://www.weatherapi.com/terms
56. WeatherAPI.com, attribution : https://www.weatherapi.com/docs/attribution/
57. Pirate Weather, documentation (quotas 10 000 / 20 000, don 2 $) : https://docs.pirateweather.net/en/latest/
58. Pirate Weather, conditions : https://docs.pirateweather.net/en/latest/Apiable/ApiableTerms/
59. Tomorrow.io, conditions d'abonnement (28 oct. 2026) : https://www.tomorrow.io/legal/terms-of-service/
60. Astronomy Engine, licence MIT : https://github.com/cosinekitty/astronomy/blob/master/LICENSE
61. Astronomy Engine, README (langages, VSOP87, levers et phases) : https://github.com/cosinekitty/astronomy
62. suncalc, licence BSD à deux clauses : https://github.com/mourner/suncalc/blob/master/LICENSE
63. suncalc, README (Meeus, Lune et Soleil) : https://github.com/mourner/suncalc
