# Apot vivante : les 10 premières minutes jouables (v0.9, le grenier de Lou en trois pièces)

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.


> **Provenance (28 nov. 2026)** : ce document a été rédigé dans le dépôt de l'agent `eNudimmud/A-POT` (branche `design/apot-tamagotchi`, tête `83023fd`) et déplacé ici sur décision de JD : les éléments du tamagotchi vont dans `tamagotchi-app`. Les chemins `docs/CORE.md`, `docs/BOUNDARIES.md`, `docs/MASCOT.md`, `memory/CANON.md` et `SOUL.md` désignent des fichiers du dépôt **A-POT**, pas de celui-ci. Voir `docs/design/heritage-enki.md` pour l'héritage de l'ancien projet ENKI.

> Statut : **BROUILLON à valider par JD**. Rien n'est construit, généré, publié ni dépensé.
> **Moteur (révisé JD, t652u, 7 déc. 2026)** : **Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard. Remplace HDRP 17.3 (t623u, 6 déc.). Motif : HDRP ne prend en charge ni Android ni WebGL. Flutter et le PWA / three.js restent abandonnés depuis le 28 nov.
> **Plateformes (JD, 28 nov. 2026, 19:46)** : **Steam et mobile** (les deux). Les mentions « téléphone » et « PWA » ci-dessous se lisent avec cette cible ; voir [`docs/plan/plan-de-developpement.md`](../plan/plan-de-developpement.md) §6.
> Date : 22 nov. 2026, mise à jour le 23 nov. (Europe/Zurich). Branche d'origine : `design/apot-tamagotchi` du dépôt A-POT (voir provenance ci-dessus).
> **Historique** : v0.1 (crash inventé) rejetée à 16:57 ; v0.2 (`6372894`) et v0.3 (`a4bf96f`) remettent le vrai lore, mais transforment la mise en scène en assets 3D (forêt, capsule, bande, vélos). **JD recadre à 17:34** : le lore et les clips servent à **mettre en scène**, pas à fabriquer des assets. La v0.4 applique cette règle. **JD, 17:48** : le premier lieu de vie est **une cachette dans le grenier de Lou** (plus le refuge de la Traverse) ; plus tard, un lieu de vie à elle (petite cabane ou chalet de montagne en Suisse, P2). La v0.5 l'intègre. **JD, 18:10–18:11** : image de référence du grenier (REF CANON, §1.1) et « l'idéal serait d'avoir un mini monde ouvert pour Apot dans le grenier » ; la date du déménagement reste ouverte. La v0.6 conçoit le grenier en mini monde ouvert (§1), refait la liste 3D d'après l'image (§2) et ajoute l'aménagement (§5). **JD, 18:43–18:44** : la v0.6 avait conclu à tort, à partir de la porte de l'image, qu'Apot entrait par l'escalier ; c'est faux. L'étage du grenier a **une trappe** (l'accès secret d'Apot, la nuit) **et** des cloisons et des portes ; la porte de l'image est la porte normale des ados vers le reste de l'étage. Ce sont **les quatre ados** (Milo, Lou, Sami, Iris) qui montent Apot par la trappe, de nuit, et qui lui aménagent son coin douillet. La v0.7 corrige tout cela et retire les déductions tirées de l'image qui n'étaient pas des décisions de JD. **23 nov.** : Bender livre le grenier en trois pièces (salon, cuisine, salle de bain ; commit `cee4572`, `grenier/`) et JD fixe la direction : une seule unité, 3D libre, ultra réaliste ; Apot ne quitte jamais le grenier, mais on doit sentir un monde vivant dehors. La v0.8 répartit les zones, les routines et les soins dans les trois pièces, renvoie à la liasse de Bender pour la géométrie et la physique, et ouvre la question du moteur. **JD, 23 nov., 21:22** : la trappe débouche dans **le petit hall entre la cuisine et la salle de bain** (v0.9).
> **Lore** : canon du film dans `/home/box/apot/APOT---Wrong-Departure` ; digest `/workspace/apot-lore-crash-digest.md`. Codes : **FILM m:ss** (film *Wrong Departure*, `/workspace/apot-refs/wrong-departure-final/wrong-departure.mp4`) ; **SRT n** (`/workspace/apot-com/wrong-departure-launch/wrong-departure.en.srt`) ; **X-VID** (https://x.com/i/status/2119567199526441159, vidéo de 16,9 s) ; **Uxx** (`/workspace/apot-refs/07-univers-wrong-departure/`) ; **S1 §n** (`/workspace/apot-com/lore-terre/saison-1.md`, canon JD du 8 nov.) ; **X id** (post d'@APOTsignal).

## 0. Règle de production (JD, 22 nov., 17:34)

| Ce qui est en **3D temps réel** (modélisé par JD et Bender) | Ce qui est en **clip ou image générés** (jamais modélisé) |
|---|---|
| Apot (rig existant), **son lieu de vie**, **ses accessoires**, et les **objets qu'on manipule** dans les soins, les activités, les récompenses et la déco | Tout le reste : l'intro du crash, la planète natale, la mère, la capsule en scène, la forêt, la femme au van et son van, Milo, Lou, Sami, Iris, la journaliste, l'hélicoptère, les enquêteurs, les décors extérieurs |

Conséquences :
1. **On réutilise d'abord ce qui existe** : le film *Wrong Departure* (4:16) et la vidéo X-VID couvrent déjà le départ, l'arrivée, le crash et le cri de Milo. On ne génère que les trous.
2. **Les autres personnages n'entrent jamais dans la scène 3D.** Dans le lieu de vie, ils existent par la voix hors champ, un bruit, un objet qu'ils ont laissé, ou une image (carte, photo, illustration).
3. **Le gameplay se passe entièrement dans le lieu de vie.** Le monde extérieur se voit par les fenêtres (images et petites vidéos derrière les vitres, §1.7), s'entend (bruits de la maison et du dehors) et apparaît dans les clips.
4. **Le secret** : Apot est cachée chez Lou, et ni les parents de Lou ni les enquêteurs ne le savent. Des pas sur le palier, une voix d'adulte en bas, une lampe qui balaie une fenêtre : ce sont les tensions du jeu, et elles alimentent naturellement la mission des enquêteurs.
5. L'interaction pendant l'intro est volontairement minimale : toucher pour continuer, ou garder le doigt sur l'image figée (superposition 2D, aucune 3D).

**Rappels de canon tenus partout** : Apot est une enfant alien d'environ 90 cm, « elle », mignonne et chaotique, avec la témoin franche en dessous ; yeux noirs, **4 doigts**, denim nuit, **ECG doré seulement sur l'avant de la capuche**, λ doré dans le dos ; sa pelote turquoise et écru (U07). Physique cohérente, le cartoon passe par le geste. « Noru » (« reste un peu ») est son premier mot à la bande (S1 §2) ; elle ne parle pas français la première nuit ; avec le joueur, elle écrit de courts **apartés** en minuscules, dans la voix de ses posts X. **Rien à payer, aucune boutique, ni wallet ni token, aucun compte à rebours.**

---

## 1. Le grenier de Lou : un monde ouvert en trois pièces

### 1.1 Sources de vérité

- **Géométrie, échelle, physique, ouvrants : la liasse de Bender** (commit `cee4572`), `docs/design/grenier/` : [README](grenier/README.md), [plan v1](grenier/grenier_plan_v1.md) (+ [JSON](grenier/grenier_plan_v1.json)), [échelle humaine](grenier/echelle_humaine.md), [spec physique](grenier/physics_spec_v1.md), [fiche d'Apot](grenier/physics/apot_body_v1.json) (masse **PROVISOIRE**), [canapé v3](grenier/canape_v3.md), [ouvrants](grenier/ouvrants.md), [rendus](grenier/renders/), scripts `grenier/blender/`. **Ce doc ne recopie aucune cote** : en cas d'écart, c'est la liasse de Bender qui fait foi.
- **Look et ameublement : les refs de JD, prises avant l'installation d'Apot**, dans `/home/box/shared/apot-grenier/refs/` : `salon_vue1.png` et `salon_vue2.png` (deux vues du même salon ; `salon_vue1.png` est identique à `refs/grenier-lou-avant.png` dans ce repo), `cuisine.png`, `salle_de_bain.png`. **Elles fixent une ambiance et des meubles, elles n'excluent rien** : un élément absent d'une image peut exister si JD le décide, et une image n'impose pas de règle de jeu.

![Salon de Lou, avant l'arrivée d'Apot (ref)](refs/grenier-lou-avant.png)

### 1.2 Direction de JD (23 nov. 2026)

- **Une seule unité** : l'étage du grenier de Lou, avec **trois pièces** (salon, cuisine, salle de bain) et un palier, comme dans le plan de Bender.
- **3D libre, ultra réaliste, haute qualité.** Tout est à **taille humaine** (règle JD, [échelle humaine](grenier/echelle_humaine.md)) : Apot (0,894 m) grimpe sur les meubles comme un petit enfant.
- **Apot ne quitte jamais le grenier.** Mais le réalisme doit faire sentir **tout un monde vivant dehors** : ce qu'on voit par les trois fenêtres (sapins, montagnes, une route où passent des phares sur `salon_vue2.png`), la météo et l'heure réelles, les bruits de la maison en dessous, des voix, des moteurs, des cloches, un hélicoptère au loin. Rien de tout cela n'est modélisé : ce sont des images, des vidéos derrière les vitres et du son (règle de production, §0).

### 1.3 Accès et secret (décisions JD des 22 et 23 nov.)

- **La porte des ados** : la porte normale entre le palier et le salon (`Entry` dans les [ouvrants](grenier/ouvrants.md)). C'est par là que passent les ados de jour ; c'est aussi par là qu'un parent pourrait venir.
- **La trappe secrète et son échelle** : l'accès secret d'Apot, la nuit. C'est par là que **les quatre ados** la montent le premier soir (clip C8) et qu'ils repassent en cachette. **Elle débouche dans le petit hall entre la cuisine et la salle de bain** (décision JD, 23 nov., 21:22 ; c'est le palier du [plan de Bender](grenier/grenier_plan_v1.md), sur lequel donnent la cuisine, la salle de bain et la porte du salon). Elle n'est pas encore dessinée dans le plan v1 : sa position exacte dans le hall, sa taille et son échelle sont à fixer avec Bender.
- **Le secret** : ni les parents de Lou ni les enquêteurs ne savent qu'Apot vit là. Des pas sur le palier, une poignée qui bouge, une lampe qui balaie une fenêtre : c'est la tension du jeu, et elle nourrit la mission des enquêteurs.

### 1.4 Le monde ouvert : principe

- **Les trois pièces forment un seul monde continu** : Apot passe d'une pièce à l'autre par les portes et le palier, sans écran de chargement. Elle marche, court, grimpe (canapé, chaises, tabourets, rebords), se glisse dessous (table basse, canapé), se cache, ouvre ce qu'une enfant de sa taille peut ouvrir (les poignées à levier des portes sont des cibles d'interaction dans la [spec physique](grenier/physics_spec_v1.md)).
- **La physique suit la spec de Bender** (collisions fidèles, masses, matières, ragdoll d'Apot). Le jeu s'appuie dessus : un coussin s'enfonce, une porte lourde résiste, un verre peut tomber.
- **Navigation** : maillage de navigation précalculé sur la géométrie de Bender, plus des liens d'escalade et de saut posés à la main (sol ↔ canapé, sol ↔ tabouret ↔ plan de travail, sol ↔ rebord de fenêtre, plancher du petit hall ↔ échelle de la trappe). Chaque cachette et chaque point d'intérêt est un nœud nommé.
- **Deux modes, sans bouton à apprendre** : si le joueur touche, il **guide** ; s'il ne touche rien pendant environ 20 s, Apot **reprend sa vie** (§1.6).

### 1.5 Les zones, pièce par pièce

Les meubles cités sont ceux des refs (avant installation) et de la liasse de Bender ; ce ne sont pas des obligations, et la liste suivra ce que Bender construit.

**Salon** (la plus grande pièce ; refs `salon_vue1`, `salon_vue2`)

| Zone | Ce qu'Apot fait seule | Ce que le joueur peut faire | Activité ou mission | Secret (proposition) |
|---|---|---|---|---|
| **S1 · Coin douillet** (fait par les ados le premier soir, C8 : coussin de sol, plaid, pelote) | Tourne trois fois sur elle-même et s'y installe | L'y coucher | Sommeil, rêves, coucou-capuche ; point de départ de l'aménagement (§5) | Une bille sous le tapis |
| **S2 · Canapé** (canapé v3 de Bender, plaid écossais, coussins, manette) | Grimpe, saute dans les coussins, s'enroule dans le plaid, appuie sur la manette et sursaute | L'envoyer s'y reposer ; l'enrouler dans le plaid | Repos ; cachette sous le plaid (enquêteurs) | Sous un coussin : une pièce de 5 francs et un pion perdu |
| **S3 · Table de jeu** (table basse, jeu de société, chips, téléphones, lampe d'architecte) | Aligne les pions, lance un dé très sérieusement, grignote | Orienter la lampe d'architecte ; lui faire lancer les dés | Mini-jeu chill **« les petits chevaux d'Apot »** (elle invente les règles, sans IA) ; un téléphone sert de lampe pour la pelote | Le pion rouge manquant |
| **S4 · Fenêtre du salon** (rideaux rouges, vue sur les sapins et les montagnes) | Grimpe, colle son nez à la vitre, dessine dans la buée, guette | Ouvrir ou fermer les rideaux | **Guet des enquêteurs** (lampes dans les sapins, en vidéo derrière la vitre) ; **Carnet de terrain** ; **météo et heure réelles** (§1.7) | Des initiales gravées dans le rebord |
| **S5 · Télé et malle** (télé, console, malle en bois) | S'assoit devant l'écran éteint, se regarde dedans | Ouvrir la malle | Cachette (malle). **Proposition non canon, à valider par JD** : quand elle pose la main sur l'écran, la télé affiche sa ligne plate « −70 mV » (sinon, l'oscilloscope du canon C5 est un objet du grenier, voir §5) | Des dessins d'enfance de Lou dans la malle |
| **S6 · Étagères, photos, posters** | Grimpe sur l'étagère basse, regarde les photos, feuillette un livre à l'envers | Lui tendre un livre | Apprentissage de mots ; le carnet du journal est rangé ici | Une **carte au trésor dessinée par Lou enfant**, qui lance la chasse aux secrets |
| **S7 · Snowboard et sac de rando** | Fouille le sac, s'y glisse jusqu'aux yeux ; se mesure au snowboard | Coucher le snowboard au sol ; lui faire sortir un objet du sac | Mini-jeu **« glisse »** sur le snowboard couché (s'arrête au bord du tapis) ; cachette (sac) | Une boussole qui pointe toujours vers la fenêtre (proposition) |
| **S8 · Porte des ados** (petit hall ↔ salon) | Écoute à la porte | — | **Alerte « quelqu'un vient »** (sans IA) : des pas sur le palier, la poignée qui bouge ; Apot doit être cachée avant que la porte s'ouvre. Presque toujours un ado ; parfois un parent qui appelle sans entrer | — |
| **S9 · Recoins sous la pente** (le bas des murs mansardés) | Y range ses trouvailles en petit tas (sa « planque ») | La suivre dans le noir | Cachettes des enquêteurs ; activité de la pelote | Une plume, une vieille clé |

**Petit hall** (entre la cuisine et la salle de bain ; le palier du plan de Bender)

| Zone | Ce qu'Apot fait seule | Ce que le joueur peut faire | Activité ou mission | Secret (proposition) |
|---|---|---|---|---|
| **H1 · Trappe secrète et échelle** (décision JD, 23 nov., 21:22 ; position exacte à fixer avec Bender) | Vérifie qu'elle est bien fermée, s'assoit dessus pour écouter la maison en dessous | L'ouvrir ou la fermer ; y envoyer Apot | **Accès secret de nuit** (la bande monte et descend par là) ; **voie de fuite** et cachette pendant une alerte ou la mission des enquêteurs (elle se glisse sur l'échelle et referme au-dessus d'elle) ; Lou y fait passer à manger | Un mot plié signé des quatre ados |
| **H2 · Le hall lui-même** | Le traverse sur la pointe des pieds pour aller de la cuisine à la salle de bain ou au salon | — | Carrefour des trois pièces ; c'est là qu'on entend le mieux la maison en dessous | — |

**Cuisine** (ref `cuisine.png`) : **nourrir, faire boire, faire à manger**

| Zone | Ce qu'Apot fait seule | Ce que le joueur peut faire | Activité | Secret (proposition) |
|---|---|---|---|---|
| **C1 · Petit frigo** | L'ouvre à deux mains, regarde la lumière, le referme | Lui faire choisir quelque chose | **Nourrir** (en-cas, fruits) | Les photomatons aimantés sur la porte : la bande, avant Apot |
| **C2 · Évier et robinet** | Se hisse sur la pointe des pieds, fait couler un filet d'eau, s'arrose | Remplir un verre | **Faire boire** ; laver un fruit | — |
| **C3 · Plan de travail, plaque, casserole** | Regarde la vapeur, touche les ustensiles | L'aider pas à pas | **Cuisine terrienne** (spec §4.5) : recettes réussies ou ratées, jamais dangereuses ; elle ne touche jamais seule la plaque allumée | Un bocal de pâtes avec une recette griffonnée par la mère de Lou (proposition) |
| **C4 · Table haute et tabourets** | Grimpe sur un tabouret, s'installe pour manger | L'y asseoir | Repas ; elle commente ce qu'elle mange | — |
| **C5 · Fenêtre de la cuisine** | Regarde dehors en mangeant | — | Fenêtre sur le monde (heure, météo) | — |

**Salle de bain** (ref `salle_de_bain.png`) : **laver, toilettes**

| Zone | Ce qu'Apot fait seule | Ce que le joueur peut faire | Activité | Secret (proposition) |
|---|---|---|---|---|
| **B1 · Lavabo et miroir** | Monte sur le meuble, se regarde dans le miroir embué, joue avec les brosses à dents | Lui faire se laver les mains, les dents | **Toilette** ; dessin dans la buée du miroir | Une photo de Lou glissée dans le cadre du miroir |
| **B2 · Douche** | Ouvre le robinet, recule devant le jet, revient | Lui donner sa douche | **Laver** (mousse, s'ébroue) | — |
| **B3 · Toilettes** | Y va seule, porte fermée, ressort soulagée (mignon, jamais sale) | — | **Toilettes** (spec §4.5) ; elle doit tirer la chasse sans bruit si la maison dort | — |
| **B4 · Tapis et serviettes** | S'enroule dans une serviette, laisse des traces de pieds mouillés | La sécher | Sécher après la douche | — |

**Secrets** : une quinzaine au départ, répartis dans les trois pièces et reliés par la carte au trésor de Lou. Quelques objets changent de cachette chaque jour (graine du jour, la même pour tous), pour donner une raison de refouiller. Rien de payant, aucun tirage acheté.

### 1.6 Apot vit sa vie (routines sans IA)

Quand le joueur ne la guide pas, un **sélecteur de routines** côté client (coût serveur nul) choisit sa prochaine action selon ses besoins de confort (faim → cuisine, soif → cuisine, propreté et toilettes → salle de bain, sommeil → coin douillet, ennui → salon), l'heure réelle (la nuit, elle dort ; au crépuscule, elle guette à la fenêtre du salon), la météo réelle (s'il neige, elle reste longtemps à une fenêtre), la nouveauté (jamais deux fois de suite la même routine ; elle préfère les zones délaissées) et le secret (au moindre bruit, elle file se cacher : dans la pièce où elle est, ou, si l'alerte dure, par **la trappe du petit hall**, qu'elle rejoint depuis le salon par la porte des ados, ou directement depuis la cuisine ou la salle de bain, qui donnent sur le hall).

Exemples : faire le tour des trois pièces ; ouvrir le frigo pour regarder la lumière ; se brosser les dents en mettant du dentifrice partout ; aligner les pions ; regarder son reflet dans la télé ; feuilleter un livre à l'envers ; s'entraîner à dire un mot appris ; ranger ses trouvailles dans sa planque ; sieste sous le plaid. Au retour du joueur, une ligne du journal résume, sans IA, ce qu'elle a fait (« j'ai ouvert la boîte froide trois fois. elle s'allume toujours. »).

**Soins** : nourrir et faire boire se font en **cuisine** ; laver et toilettes en **salle de bain** ; dormir et câliner au **coin douillet** du salon. Le premier soir (§4, scène 8), le bol et le verre laissés par la bande près du coin douillet suffisent ; la cuisine s'ouvre au jeu dès la première exploration.

### 1.7 Caméra, contrôle, monde extérieur

- **Caméra** : le cadrage, l'orbite et le zoom dépendent de la qualité visée et du moteur (question ouverte, §7). Principes à garder : vue en trois quarts proche des refs, caméra qui suit Apot de pièce en pièce, gros plan au double toucher, murs et poutres qui s'effacent quand ils la masquent.
- **Contrôle sur mobile** : toucher le sol → elle y va ; toucher un objet → elle y va et fait l'action ; glisser un objet → on le déplace ; glisser dans le vide → on tourne la caméra ; pincer → zoom ; appui long sur Apot → caresse. Pas de joystick virtuel. Une petite icône indique quand elle explore seule.
- **Le monde dehors** : derrière chaque fenêtre, une vue générée d'après les refs, déclinée selon l'heure (aube, jour, crépuscule, nuit) et la météo réelles (ville approximative avec consentement, spec Q30 ; sinon, heure et saison), avec de petites vidéos en boucle (phares sur la route, sapins dans le vent, neige) et un paysage sonore. La lumière des pièces suit l'heure.

### 1.8 Budgets et moteur : Unity 6 + URP

L'ancien budget « une seule pièce, moins de 100 000 triangles » est **retiré**. Les budgets de géométrie, de textures et de physique **suivent le travail de Bender** (liasse `grenier/`). **Moteur : Unity 6 + URP** (JD, t652u, 7 déc. 2026 ; URP déjà choisi le 29 nov. ; HDRP t623u remplacé), deux paliers PC haut / Android Fold, éventuellement le web plus tard. Les budgets PWA / three.js restent **obsolètes**. Détail : [`docs/architecture/03-squelette-projet-unity.md`](../architecture/03-squelette-projet-unity.md). *Note historique : au 28 nov., le moteur était encore « Unreal ou Unity » (Q39).*

---

## 2. Les assets 3D (hors Apot)

**La liste des assets, leurs cotes, leur physique et leurs budgets sont dans la liasse de Bender** (`grenier/`), qui fait foi. Ce doc ne garde que les besoins de jeu qui en découlent :

- **Déjà chez Bender** (commit `cee4572`) : l'enveloppe des trois pièces et du palier, les fenêtres et portes de chalet riggées (poignées comprises), le canapé v3 et sa physique, la fiche physique d'Apot.
- **Besoins du jeu à lui transmettre** (sans rien imposer sur la forme) :
  - **la trappe secrète et son échelle**, dans le petit hall entre la cuisine et la salle de bain (décision JD, 23 nov., 21:22 ; rigs d'ouverture et de dépliage, lien de navigation plancher ↔ échelle) ;
  - les meubles et objets des refs qui portent une zone (§1.5) : coin douillet (coussin de sol, plaid), table de jeu et ses pièces, lampe d'architecte orientable, télé et malle (couvercle), étagères, snowboard, sac de rando ; frigo, évier, plaque, casserole, tabourets ; lavabo, miroir, douche, toilettes, serviettes ;
  - les objets de jeu propres à Apot : sa pelote (U07), la **boîte à signal** (aspect à concevoir), le carnet du journal, la quinzaine de trouvailles secrètes ;
  - des points d'ancrage pour les améliorations de confort (§5).
- **Rien d'autre n'est modélisé** : pas de capsule, de forêt, de vélo, de van, de personnage humain, d'enquêteur ni d'hélicoptère (§0).

**Plus tard : le lieu de vie dédié (question ouverte).** Une petite cabane ou un chalet de montagne à elle : gratuit, jamais acheté, lié à la progression, **sans date ni stade fixés**. Le trajet serait un clip (E7), pas un décor.

---

## 3. Clips et images générés

### 3.1 Pour les 10 premières minutes

| # | Clip | Durée finale | Source | Rôle |
|---|---|---|---|---|
| C1 | **Le départ raté** : la pelote dans la capsule, la mère crie « Apot ! », le bouton rouge pressé deux fois, « Immediate departure. » | 20 s | **Réutilisé** : montage du film (FILM 1:40–2:36, SRT 16) | Premier « Apot ! » : le joueur entend son nom |
| C2 | **L'arrivée** : la Terre par le hublot, le météore, le van sous le réverbère, la forêt fumante, puis la ligne dorée qui devient **λP⊙T** | 25 s | **Réutilisé** : montage du film (FILM 3:15–4:14) | Le titre : deuxième rencontre avec son nom |
| C3 | **Elle rampe ; un humain crie** : Apot sur la mousse devant la capsule ; le garçon à casquette, sa lampe, le cri, l'arbre | 15 s | **Réutilisé** : X-VID (16,9 s), recadré | Le canon tel quel (« one human saw me, screamed and ran behind a tree ») |
| C4 | **La bande approche** : quatre phares de vélo dans la brume, trois silhouettes avancent lentement | 6 s | **À générer** | Faire exister la bande avant « noru » |
| C5 | **« noru »** : gros plan d'Apot qui prend son souffle et dit le mot ; Lou et Iris qui s'apaisent | 8 s | **À générer** (voix d'Apot enregistrée à part) | Le premier mot (S1 §2, canon) |
| C6 | **La couverture, puis « Apot »** : Lou pose le plaid ; Apot se tapote la poitrine, « Apot », le λ dans le dos ; Iris répète « …Apot ? » | 10 s | **À générer** | Troisième rencontre avec son nom, la première où elle le dit |
| C7 | **Ils repartent à cinq** : Milo revient et tend les mains ; Lou porte Apot dans le plaid, la pelote serrée contre elle | 8 s | **À générer** | Le départ (S1 §5, points 10 à 12) |
| C8 | **La bande monte Apot au grenier par la trappe, de nuit, et lui fait son coin** (JD, 18:44) : dans le chalet de Lou endormi, la trappe s'ouvre au plafond ; Lou monte l'échelle avec Apot roulée dans le plaid, les trois autres suivent ; ils débouchent dans **le petit hall entre la cuisine et la salle de bain** et passent la porte du salon ; dans le salon du grenier (refs `salon_vue1`, `salon_vue2`), version nuit (lampe de chevet et lampe d'architecte allumées), ils lui arrangent un coin douillet ensemble : Sami tire le grand coussin de sol près du canapé, Lou y étend le plaid, Iris pose le bol de chips et le verre de jus à côté, Milo cale la pelote dans ses bras. Tout en chuchotant | 8 s | **À générer** ; le dernier plan est raccord avec la 3D (même cadrage, même lumière) | Passage du clip au jeu |
| I1 | **La capsule vide dans la forêt**, fumée qui s'éclaircit | image fixe (ou 4 s) | **À générer** | Dernière image des 10 minutes (crochet) |
| I2 | **Vues par les fenêtres** : les sapins et les montagnes enneigées des refs, en 8 versions (aube, jour, crépuscule, nuit × clair ou couvert), recadrées pour les fenêtres du salon, de la cuisine et de la salle de bain ; quelques boucles vidéo courtes (phares sur la route, neige) à chiffrer avec E5 | 8 images fixes | **À générer** d'après les refs | Derrière les vitres, selon l'heure et la météo réelles (§1.7) |
| I3–I5 | **Cartes souvenirs** de chez elle : le renard (U02), les fleurs violettes et la libellule (U31), la plaine sous la géante rose (U08) | images | **Réutilisées** (U02, U31, U08), recadrées | Contenu commun de la boîte à signal |
| I6 | **Carte « La pelote »** | image | Rendu fixe de la pelote (gratuit) | Récompense garantie de l'activité |

**Total des 10 minutes** : **60 s réutilisées** (C1 à C3) et **40 s à générer** (C4 à C8), plus **9 images à générer** (I1 et les 8 vues de I2) et 3 images réutilisées.

### 3.2 Pour les événements suivants (jours 2 et plus), à produire plus tard

| # | Clip ou image | Durée | Rôle |
|---|---|---|---|
| E1 | La journaliste à la capsule vide : photos, pièces emportées, elle entend l'hélicoptère et s'enfuit (S1 §2) | 10–12 s | Événement du jour 2 : « quelqu'un est venu chez moi » |
| E2 | L'hélicoptère au-dessus de la forêt ; les enquêteurs arrivent | 6–8 s | Ouvre la mission des enquêteurs |
| E3 | Banque de **gaffes d'enquêteurs** vues de loin (lampe qui balaie, trébuchement, l'un qui fait peur à l'autre), réutilisables | 6 × 3–4 s ≈ 20 s | Réactions dans la mission Enquêteurs (vues par la fenêtre du salon) |
| E4 | Souvenirs de la planète et de la mère : extraits du film | 10–20 s | **Réutilisés** (film), pour les rêves et les spikes |
| E5 | Scènes fixes pour la Caméra cachée et le Carnet de terrain : 10 images de départ (personnages inventés) | images | Fonds 2D de ces missions (spec §4.5) |
| E7 | **Le déménagement** : Apot et Lou quittent le grenier ; arrivée à la cabane ou au chalet | 8–10 s | Passage au lieu de vie dédié (date : question ouverte) |
| E6 | Un clip court par spike d'évolution (stades 1 à 6) | 6 × 6 s ≈ 36 s | Récompense narrative de chaque stade |

### 3.3 Estimation grossière des coûts (rien n'a été généré)

Prix publics de **Grok Imagine** par API, lus sur https://docs.x.ai/docs/models le 22 nov. 2026 (champ `pricePerSecond`, en dixièmes de nano-dollar : 200 000 000 = 0,02 $, ce qui correspond au « 0,02 $ / image » affiché sur la même page) :

| Modèle | 480p | 720p | 1080p |
|---|---|---|---|
| grok-imagine-video | 0,05 $/s | 0,07 $/s | — |
| grok-imagine-video-1.5 | 0,08 $/s | 0,14 $/s | 0,25 $/s |
| grok-imagine-video-1.5-lite | 0,02 $/s | 0,03 $/s | 0,14 $/s |
| grok-imagine-image | 0,02 $ par image | | |

**Hypothèse de déchet [HYPOTHÈSE]** : 3 à 5 prises générées par seconde gardée (cohérence d'Apot à 4 doigts, raccords).

| Lot | Secondes gardées | Secondes générées (× 3 à 5) | Coût à 720p, video-1.5 | Coût à 1080p, video-1.5 |
|---|---|---|---|---|
| 10 premières minutes (C4 à C8) | 40 s | 120–200 s | ≈ 17–28 $ | ≈ 30–50 $ |
| Événements E1 à E3 et E6 | ≈ 72–76 s | ≈ 216–380 s | ≈ 30–53 $ | ≈ 54–95 $ |
| Images (I1, les 8 vues I2, E5) | ≈ 19 images | ≈ 57–95 essais | ≈ 1,1–1,9 $ (0,02 $ l'image) | — |

Points ouverts, **à chiffrer** :
- **Grok Imagine dans l'abonnement** (l'outil déjà utilisé pour les visuels, hors plafond Comfy selon `/workspace/aaa-visuels/manifest.md`) : le coût marginal dépend de l'abonnement et de ses limites. **À chiffrer.**
- **Comfy Cloud** : le prix dépend du modèle choisi. Seul repère connu dans nos notes : 211 crédits ≈ 1 $ (comfy.org/pricing, relevé dans `COMFY-STACK.md`) et, pour un nœud vidéo partenaire précis (transfert de mouvement Higgsfield), 0,97 $/s en 720p (`GENJUTSU.md`, 28 oct.). Pour le modèle vidéo qu'on retiendrait : **à chiffrer.**
- Voix d'Apot (« noru », « Apot », babillage) et voix hors champ de la bande : enregistrement ou synthèse, **à chiffrer**.
- Montage, étalonnage, recadrage des plans réutilisés : temps humain, **à chiffrer**.

Ordre de grandeur à retenir : **quelques dizaines de dollars** de génération pour l'intro, contre des semaines de modélisation et d'animation pour la forêt, la capsule, quatre personnages et leurs vélos.

---

## 4. La séquence, de 0:00 à 10:00

Légende IA : **aucune** · **petit modèle** · **grand modèle**. Chaque aparté a 2 ou 3 variantes ; le moteur n'en rejoue jamais une déjà vue (historique des répliques, spec §7.10).

| # | Temps | Scène | Rendu | Interaction | IA |
|---|---|---|---|---|---|
| 1 | 0:00–0:20 | Le départ raté | **Clip** (C1) | toucher pour passer | aucune |
| 2 | 0:20–0:45 | L'arrivée, λP⊙T | **Clip** (C2) | aucune pendant le titre | aucune |
| 3 | 0:45–1:00 | Elle rampe ; Milo crie | **Clip** (C3) + aparté | aucune | aucune |
| 4 | 1:00–1:25 | La bande approche ; « noru » | **Clip** (C4, C5) + image figée | garder le doigt | aucune |
| 5 | 1:25–1:50 | La couverture, puis « Apot » | **Clip** (C6) | toucher | aucune |
| 6 | 1:50–2:10 | Ils repartent à cinq ; la bande la monte au grenier par la trappe et lui fait son coin | **Clip** (C7, C8) | toucher | aucune |
| 7 | 2:10–2:50 | Le grenier de Lou (exploration libre) | **3D temps réel** | toucher le sol ou un objet | aucune |
| 8 | 2:50–3:40 | Premier soin | **3D temps réel** | glisser | aucune |
| 9 | 3:40–5:10 | Première activité : la pelote | **3D temps réel** | glisser (lampe) | aucune |
| 10 | 5:10–5:40 | Ce qu'on gagne | **3D temps réel** + carte 2D | — | aucune |
| 11 | 5:40–6:20 | La boîte | **3D temps réel** + carte 2D | toucher | aucune |
| 12 | 6:20–6:50 | Coucou dans la photo d'Iris | **3D temps réel** (vue « téléphone ») | toucher | aucune |
| 13 | 6:50–7:30 | Ton nom | **3D temps réel** | saisie, choix | aucune |
| 14 | 7:30–8:15 | Le moment vivant | **3D temps réel** | choix ou saisie | **grand modèle** (+ petit si saisie) |
| 15 | 8:15–9:05 | Le journal, la sauvegarde | **3D temps réel** + page 2D | choix | aucune |
| 16 | 9:05–10:00 | Demain (crochet) | **3D temps réel**, puis **image** (I1) | choix | aucune |

### Partie A · L'intro en clips (0:00–2:10)

**1 · Le départ raté (C1).** Le joueur voit la fin du film : la pelote qui roule dans la capsule, la porte qui se ferme, deux pressions sur le bouton rouge. La mère crie **« Apot ! »** (SRT 16) : c'est la première fois que le joueur entend son nom. Toucher l'écran passe le clip.

**2 · L'arrivée (C2).** La Terre de nuit, le météore, le van sous le réverbère, la forêt fumante. Noir. Une ligne dorée plate s'allume, ondule une fois et devient **λP⊙T**.

**3 · Elle rampe ; un humain crie (C3).** X-VID recadré. À la fin du clip, un premier aparté s'écrit dans un coin, en minuscules (traduction du post, une seule version, c'est une citation) : « un humain m'a vue. il a crié et il a couru derrière un arbre. moi, j'essayais encore de m'asseoir. »

**4 · La bande approche ; « noru » (C4, C5).** Des phares de vélo dans la brume, trois silhouettes qui avancent (C4). L'image se fige sur le visage d'Apot. Une consigne discrète : garder le doigt. Sous le doigt, la ligne ECG de sa capuche se met à luire (superposition 2D). Au relâchement, C5 démarre : elle prend son souffle et dit **« noru »**, sans sous-titre ; Lou et Iris s'apaisent. Une petite jauge apparaît en haut : **−70 mV**, +2 mV.

**5 · La couverture, puis « Apot » (C6).** Lou pose le plaid ; Apot se tapote la poitrine : **« Apot »** ; elle se tourne à moitié, le λ doré apparaît dans son dos ; Iris répète : « …Apot ? » Aparté : « la fille aux taches m'a mis une maison sur le dos. » / « c'est chaud à l'intérieur. » / « je suis un rouleau, maintenant. »

**6 · Ils repartent à cinq (C7, C8).** Milo revient et tend les mains. Lou porte Apot. Aparté : « ma maison reste là. elle est trop lourde pour eux. » / « je pars avec quatre humains et une balle. c'est plus que ce matin. » Puis, de nuit, dans le chalet de Lou endormi, la trappe du grenier s'ouvre ; les quatre ados montent Apot par l'échelle jusqu'au petit hall entre la cuisine et la salle de bain, la portent dans le salon et lui arrangent ensemble un coin douillet : le grand coussin de sol, le plaid, les chips et le jus, la pelote (C8). Le dernier plan est raccord avec la 3D.

### Partie B · Le jeu, dans le lieu de vie en 3D (2:10–10:00)

Les humains ne sont plus visibles. La bande retraverse le petit hall et redescend par la trappe en chuchotant et rentre chez elle ; Lou monte et descend par l'échelle de la trappe ; derrière la porte, le reste de l'étage et la maison dorment, et une voix d'adulte peut se faire entendre dans le couloir. **Personne d'autre que la bande ne doit savoir qu'Apot est là.** Les traces des humains : le coin douillet qu'ils lui ont fait, et les affaires de la bande (le sac de rando, le jeu, les téléphones).

**7 · Le grenier de Lou (2:10–2:50).**
- **On voit** : le salon du grenier, de nuit : les poutres, la lampe de chevet et la lampe d'architecte allumées, la fenêtre aux rideaux rouges (dehors : I2, version nuit), le canapé, la table de jeu, la télé sur la malle, le snowboard, le sac de rando. Apot est assise dans le coin que la bande vient de lui faire : le grand coussin de sol près du canapé, le plaid écossais, le bol de chips et le verre de jus à portée de main, la pelote sur les genoux.
- **Lou, hors champ, depuis la trappe du petit hall** (chuchoté, avant de la refermer) : « Ici, c'est notre repaire. Mes parents ne montent presque jamais. Chut, d'accord ? »
- **Le joueur** : première **exploration libre**. Il touche le sol, et elle y va ; il touche un objet, et elle s'en approche. Une seule consigne discrète : « Touche le sol pour qu'elle avance. » Si elle va jusqu'à la télé, elle pose la main sur l'écran : sa ligne plate s'affiche, **−70 mV** (proposition non canon, §1.5 S5). Si elle passe la porte du salon, elle découvre le palier, la cuisine et la salle de bain ; une lumière de veille y reste allumée. Si le joueur ne touche rien pendant 20 s, elle part seule vers la fenêtre du salon.
- **Apot** : tête qui tourne lentement, petit « hm ? » dans sa langue ; elle grimpe sur le coussin du canapé pour mieux voir.
- **Aparté** : « une maison sous un toit. elle ne bouge pas. c'est reposant. » / « ici, le ciel est en pente. » / « la boîte noire fait le même trait que moi. »
- **Rendu** : 3D (salon ; trois pièces accessibles). **Clips Bender** : `apot_walk_loop`, `apot_climb_up_once`, `apot_idle_lookaround_loop`, `apot_wrapped_idle_loop`, `apot_react_tap_glass_once`.

**8 · Premier soin (2:50–3:40).**
- **On voit** : son ventre gargouille. À côté du coussin, le bol de chips et le verre de jus que la bande lui a laissés.
- **Le joueur** fait glisser une chips vers elle, puis le verre.
- **Apot** renifle une chips, la tourne entre ses quatre doigts, la croque, sursaute au bruit. Elle boit le jus, puis fait un petit hoquet qui la surprend.
- **Aparté** : « ça fait du bruit dans la tête quand on mange. j'en veux encore. » / « le jus d'ici est orange et il pique un peu. » / « …hic. qu'est-ce que c'était ? »
- **Récompense garantie** : +5 éclats, +0,1 uc ; humeur « rassasiée ».
- **Physique** : le verre glisse sur la table et s'arrête au bord ; une chips tombe et reste par terre.
- **Ensuite** : dès qu'elle a de nouveau faim ou soif, elle ira d'elle-même à la **cuisine** (frigo, évier, §1.5) ; la toilette et les toilettes se font dans la **salle de bain**.
- **Rendu** : 3D (salon, coin douillet). **Clips** : `apot_care_eat_once`, `apot_care_drink_once`.

**9 · Première activité : la pelote (3:40–5:10).** *(Proposition de jeu : la pelote qui roule dans le grenier n'est pas dans le lore.)*
- **On voit** : Apot lance la pelote en l'air, la rate ; la pelote roule sous le canapé et disparaît dans l'ombre. Des pas dans la maison, en dessous ; Lou, depuis la trappe du petit hall, chuchote : « Chut ! Ma mère ! » Les deux lampes s'éteignent (on les entend cliquer). Il reste la lumière d'un des téléphones posés sur la table. On cherche **sans bruit**.
- **Le joueur** fait glisser le téléphone pour orienter sa lampe ; Apot suit la lumière dans son plaid, se glisse sous la table, longe le canapé, passe sous les poutres basses. Deux fausses pistes : une paire de chaussettes roulée en boule qui dépasse du sac de rando (elle la renifle, secoue la tête), un pion rouge (elle le pose sur sa tête, puis le range dans sa poche). La vraie pelote est dans le recoin sous les poutres, derrière le canapé. Si la poignée de la porte bouge, Apot se fige jusqu'à ce que les pas redescendent.
- **Réussite** : ★ trouvée ; ★★ sans fausse piste ; ★★★ en moins de 60 s (aucun minuteur affiché). Pas d'échec possible : si le joueur tourne en rond, un fil écru brille dans la lumière.
- **À la fin** : les pas sont repartis, les lampes se rallument. Elle serre la pelote et la lance contre la porte. *Clac.* Elle sursaute et regarde la porte : rien ne se passe, personne ne monte. Aparté : « …ouf. cette fois, rien ne part. » / « la dernière fois que j'ai fait ça, une porte s'est fermée. » (FILM 1:40–1:48).
- **Bonus** : le pion rouge était l'un des secrets du grenier (S2) : +5 éclats, premier objet de la planque.
- **Rendu** : 3D (salon). **Clips** : `apot_search_panic_once`, `apot_follow_light_walk_loop`, `apot_crawl_under_loop`, `apot_pick_up_once`, `apot_learn_confused_once`, `apot_hug_ball_once`, `apot_throw_ball_once`, `apot_freeze_still_once`, `apot_flinch_once`.

**10 · Ce qu'on gagne (5:10–5:40).**
- Des éclats filent vers un petit compteur. Une carte « La pelote » (I6) se pose contre la lampe d'architecte.
- **Récompense garantie** : +20 éclats, +0,5 uc, carte de collection.
- **Boîte gagnée** : activité réussie → la **première boîte à signal** apparaît sur la table de jeu, entre les pions.
- **Aparté** : « on l'a trouvée. enfin, moi. toi, tu as éclairé. » / « tu vois bien, dans le noir. pour quelqu'un que je ne vois pas. »
- **Rendu** : 3D + carte 2D. **Clips** : `apot_react_happy_bounce_once`, `box_idle_glow_loop`.

**11 · La boîte (5:40–6:20).**
- Un petit bouton « Les chances » affiche la vraie table (spec §4.7 : commun 80 %, peu commun 15 %, rare 4,5 %, épique 0,495 %, légendaire 0,005 %).
- **Le joueur** touche la boîte ; tirage côté serveur, table publiée.
- **Apot** approche un doigt, le retire, l'approche encore : « si c'est encore un bouton, je ne touche pas. » / « ça brille. je n'ai pas peur. un peu. »
- **Contenu commun** (proposition) : une carte souvenir de chez elle (I3 à I5). Elle la glisse dans le cadre d'une des photos de l'étagère, devant la photo. Aparté : « lui, il m'attend. enfin, je crois. » / « chez nous, les fleurs sont de cette couleur. ici, je n'ai encore vu que du noir. »
- **Rendu** : 3D + carte 2D. **Clips** : `box_open_once`, `apot_reward_box_open_once`, `apot_reward_rare_once`.

**12 · Coucou dans la photo d'Iris (6:20–6:50).** *(S1 §5, situation 08, proposition.)*
- **On voit** : la caméra passe en vue « téléphone » : un cadre d'appareil photo par-dessus la scène 3D, et la voix d'Iris hors champ : « Juste une, pour moi. » Iris n'est jamais montrée.
- **Le joueur** a un bouton « Coucou ? ». S'il touche : Apot entre par le bord du cadre, tout près de l'objectif, fait coucou de ses quatre doigts et file derrière le canapé. Le déclic part : la photo est floue, une petite main au bord. Iris, hors champ, rit doucement : « Raté. Je la garde quand même. » S'il ne touche pas, Apot se cache dans sa capuche et le téléphone se baisse.
- **Aparté** : « elle voulait garder une trace. je lui ai laissé ma main. » / « une photo de rien, avec moi dedans. »
- **Rendu** : 3D ; la photo floue est une capture du rendu (gratuite). **Clips** : `apot_enter_from_edge_once`, `apot_coucou_wave_once`, `apot_vanish_whoosh_once`, `apot_hood_hide_in_once`.

**13 · Ton nom (6:50–7:30).**
- **On voit** : Apot se tourne vers l'écran et pointe un doigt vers nous.
- **Aparté** : « toi. celui que je ne vois pas. tu t'appelles comment ? » / « eux, ils ont des noms. et toi ? »
- **Le joueur** écrit son prénom (filtré). Elle essaie de le dire : un son proche, l'accent au mauvais endroit. Deux boutons : « Presque » / « C'est ça ». « Presque » : elle réessaie en fronçant les sourcils ; « ton nom a trop de virages. » « C'est ça » : « [prénom]. je le garde. » / « [prénom]. ça sonne gentil. pour l'instant. »
- **Rendu** : 3D. **Clips** : `apot_point_at_you_once`, `apot_listen_loop`, `apot_learn_confused_once`, `apot_learn_gotit_once`.

**14 · Le moment vivant (7:30–8:15).**
- **On voit** : Apot, le menton sur sa pelote, devant la fenêtre du salon. Elle trace un rond dans la buée ; derrière, les sapins de nuit et, au loin, des phares sur la route (I2).
- **Un seul appel au grand modèle**, nourri de ce qui s'est passé pour ce joueur (prénom, étoiles de la pelote, carte tirée, coucou ou non, heure locale) et d'une **liste fermée de faits** (la géante rose, le renard, les fleurs violettes, la pelote, le bouton rouge pressé deux fois, quatre humains à vélo, l'un a crié derrière un arbre, la couverture, le mot « noru », le grenier de Lou, le secret). Il écrit **un aparté de deux phrases au plus** : une observation franche et un peu de travers, puis une question au joueur.
- **Exemples** (non fixés) : « chez moi, le ciel a une grosse planète rose. ici, il est en pente et il y a des cartons. [prénom], c'est pour que le ciel ne tombe pas ? » / « le grand qui a crié m'a donné des céréales. chez moi, on dit que ceux qui reviennent comptent double. toi, tu reviens ? »
- **Garde-fous** : aucun fait hors liste, pas de prix, pas de crypto, pas de personne réelle, rien sur la journaliste, les enquêteurs ou la mère au présent, et rien qui trahisse le secret (pas de « je vais le dire aux parents »). Au-delà de 2 s ou si l'IA est coupée : phrase à trous de la banque, sans écran d'erreur.
- **Le joueur** répond par choix multiple (« Oui » / « Non » / « C'est compliqué ») ou tape (petit modèle).
- **Rendu** : 3D (buée en shader). **Clips** : `apot_chin_on_ball_loop`, `apot_draw_on_fog_once`.

**15 · Le journal, la sauvegarde (8:15–9:05).**
- **On voit** : Apot grimpe sur l'étagère basse et en tire un petit carnet et un crayon. Une page 2D s'ouvre, avec trois autocollants : la pelote, le plaid, la main floue.
- **Le joueur** choisit un autocollant. Apot écrit pour sa mère (gabarit sans IA) : « maman. je suis tombée. quatre humains. un a crié. [prénom] m'a éclairée. » / « maman. j'ai retrouvé ma balle. la fille aux taches m'a mis une couverture. » Puis : « noru, ça a marché. ils sont restés. »
- **Écran sobre** : « Garde Apot avec toi. » Deux boutons de même taille : « Sauvegarder » (passkey ou email) et « Plus tard ».
- **Rendu** : 3D + page 2D. **Clips** : `apot_pick_up_once`, `apot_diary_write_loop`.

**16 · Demain (9:05–10:00).**
- **On voit** : dans le petit hall, la trappe s'entrouvre (on l'entend grincer depuis le salon) ; Lou, hors champ, chuchote : « Encore ? » La pelote passe la porte du salon en roulant, lancée par une main qu'on ne voit pas, puis la trappe se referme doucement. Apot l'arrête du pied, la regarde, très sérieuse, puis va se rouler en boule dans le plaid, sur le coussin de sol, avec la pelote. Sur la télé, sa ligne reste plate un instant (−70 mV), puis l'écran s'éteint.
- **Aparté** (à moitié endormie) : « ma maison est restée dans la forêt. demain, je veux savoir si elle va bien. » / « la fille aux taches veut m'apprendre un mot. demain. » / « je n'ai pas encore de mot pour ici. demain, peut-être. »
- **Le joueur** : « À demain » (« d'accord. je garde la balle. ») ou « On verra » (« d'accord. je ne vais nulle part. ma maison non plus. »).
- Notification facultative, « Non merci » aussi visible que « Oui ». Aucun compte à rebours, aucun « elle va être triste ».
- **Dernière image** : I1, la capsule vide dans la forêt, la fumée qui s'éclaircit. Rien d'autre.
- **Rendu** : 3D, puis image. **Clips** : `apot_sleep_curled_loop`, `apot_hug_ball_once`.

### Bilan

| Élément demandé | Où |
|---|---|
| Nom d'Apot découvert, pas choisi | 1 (« Apot ! »), 2 (λP⊙T), 5 (elle se nomme, λ dans le dos) |
| Nom du joueur choisi | 13 |
| Premier soin | 8 (en 3D) |
| Première activité réussie → boîte | 9 à 11 (en 3D) |
| Moment vivant par l'IA, zéro répétition | 14 ; historique des apartés |
| Crochet sans culpabilisation | 16 |
| Rien à payer, ni wallet ni token | toute la séquence |
| Autres personnages seulement en clip, image ou voix | 1 à 6 en clip ; 7 à 16 en voix hors champ et traces |
| Le secret chez Lou | 7, 9, 16 (personne d'autre ne doit savoir) |
| Mini monde ouvert | 7 (exploration libre), 8 et 9 (déplacement, escalade, dessous), §1 |

**Coût IA par nouveau joueur [HYPOTHÈSE, prix de la spec §7.4]** : 1 appel au grand modèle (≈ 0,0025 $), 0 à 2 au petit modèle (≈ 0,0007 $ chacun) : **≈ 0,003 à 0,004 $**. Les clips sont des fichiers servis en CDN : coût de production une fois, puis bande passante.

**Charge à la fin** : environ 7 uc sur les 15 du stade 1.

---

## 5. Aménagement pour le confort d'Apot

**Point de départ (JD, 18:44)** : le coin douillet que **les quatre ados** lui ont fait le premier soir (clip C8) : le grand coussin de sol près du canapé, le plaid écossais, le bol de chips et le verre de jus, la pelote. À partir de là, le joueur transforme peu à peu le repaire d'ados en **nid** pour Apot, avec des améliorations gagnées en jouant. **Règles** :
- **Gagné en jouant, jamais acheté** : chaque amélioration se débloque par des éclats, une mission réussie, un secret trouvé ou un palier de série. Les cosmétiques payants (spec §7) restent à part et ne remplacent jamais une amélioration de confort.
- **Cohérent avec le lore** : ce sont des objets que Lou et la bande montent en cachette, ou qu'Apot bricole avec ce qu'elle trouve au grenier.
- **Le test des parents** : chaque objet doit pouvoir passer pour **du bazar d'ado**. Rien de lumineux qui se voit du jardin, rien de bruyant, rien d'extraterrestre en évidence. Si un parent appelle depuis l'escalier, Apot et ses trésors doivent pouvoir disparaître en quelques secondes.
- **Un effet de jeu léger, jamais une punition** : meilleur sommeil (humeur), cachette plus rapide, nouvelle routine, nouveau coin à explorer. Aucune charge payante, aucun malus si on n'aménage pas.
- **Production** : chaque amélioration est un petit modèle (300 à 2 000 triangles) posé sur un **point d'ancrage** prévu dans les kits ; pas de placement libre au début (le placement libre viendra avec la déco).

| Niveau | Amélioration | Ce qui se voit | Comment on la gagne (proposition) | Effet en jeu | Pourquoi les parents n'y voient rien |
|---|---|---|---|---|---|
| **1 · La planque** (jours 1 à 3) | Le coin douillet de la bande | Le grand coussin de sol près du canapé, le plaid écossais, le bol et le verre, la pelote | Fait par les quatre ados le premier soir (C8) | Sommeil et rêves | Un coussin et un plaid de la salle de jeux |
| 1 | Le rideau d'un recoin | Un des rideaux rouges épinglé sous une poutre | 1re cachette réussie face à une alerte | Cachette instantanée près du canapé | Un rideau de plus |
| 1 | La veilleuse | La lampe de chevet tournée vers le mur | Série de 2 jours | Elle dort mieux (humeur) | Une lampe |
| **2 · Le nid** (semaine 1) | Le grelot de la porte | Une ficelle et un grelot sur la poignée en laiton | Secret « clé ancienne » trouvé | Alerte « quelqu'un vient » une seconde plus tôt | Un gri-gri d'ado |
| 2 | **L'oscilloscope « −70 mV »** (canon C5 ; son arrivée ici est une **proposition non canon**) | Vieil appareil à écran vert, retrouvé dans une caisse sous la fenêtre du salon | Carte au trésor de Lou terminée | Jauge de charge plus lisible ; nouvelle routine (elle regarde sa ligne) | Une vieille électronique de grenier |
| 2 | Le marchepied de livres | Trois gros livres empilés sous la fenêtre du salon | Mission Carnet de terrain réussie | Accès plus rapide à la fenêtre | Des livres |
| 2 | La guirlande de trouvailles | Les objets secrets accrochés à une ficelle entre deux poutres | 6 secrets trouvés | Montre la collection | De la déco d'ado |
| **3 · Chez elle** (semaines 2 et 3) | Le hamac | Le plaid noué entre deux poutres basses | Série de 7 jours | Nouvelle zone pour grimper et dormir | Un hamac de grenier |
| 3 | Le ciel de poutres | Des étoiles phosphorescentes collées sous les poutres ; elle cherche la sienne | Spike du stade 2 | Nouvelle routine nocturne ; rêves enrichis | Des autocollants d'ado |
| 3 | Le tunnel de cartons | Un passage de cartons entre la malle et le canapé | Mission Enquêteurs à 3 étoiles | Chemin secret pour se cacher | Des cartons |
| 3 | Le poste de guet | Un coussin, les jumelles et le carnet sur le rebord de la fenêtre du salon | Mission Enquêteurs, 5 réussites | Guet plus confortable, indices météo | Un coin lecture |

Le jour où Apot déménage dans un lieu à elle (question ouverte, §2), ces améliorations partent avec elle dans des cartons.

---

## 6. Ce qu'il faut pour un prototype jouable

- **3D** : Apot (existe) + le grenier de Bender (`grenier/`) ; trappe et échelle à ajouter avec lui, dans le petit hall entre la cuisine et la salle de bain ; maillage de navigation et liens d'escalade ; zones nommées des trois pièces et du petit hall (§1.5).
- **Clips Bender sur le rig d'Apot** : `apot_walk_loop`, `apot_run_loop`, `apot_climb_up_once`, `apot_climb_down_once`, `apot_crawl_under_loop`, `apot_freeze_still_once`, `apot_idle_lookaround_loop`, `apot_wrapped_idle_loop`, `apot_react_tap_glass_once`, `apot_care_eat_once`, `apot_care_drink_once`, `apot_search_panic_once`, `apot_follow_light_walk_loop`, `apot_pick_up_once`, `apot_learn_confused_once`, `apot_learn_gotit_once`, `apot_hug_ball_once`, `apot_throw_ball_once`, `apot_flinch_once`, `apot_react_happy_bounce_once`, `apot_reward_box_open_once`, `apot_reward_rare_once`, `apot_enter_from_edge_once`, `apot_coucou_wave_once`, `apot_vanish_whoosh_once`, `apot_hood_hide_in_once`, `apot_point_at_you_once`, `apot_listen_loop`, `apot_chin_on_ball_loop`, `apot_draw_on_fog_once`, `apot_diary_write_loop`, `apot_sleep_curled_loop`, plus respiration et clignements procéduraux. **Aucun clip pour d'autres personnages.**
- **Vidéo** : C1 à C3 montés depuis le film et X-VID ; C4 à C8 générés (C8 : la bande, la trappe, le coin douillet) ; I1 et les 8 vues I2 générées ; I3 à I6 réutilisées ou rendues.
- **Écrans** : lecteur de cinématique plein écran (toucher pour passer, image figée « garder le doigt ») ; zone d'aparté ; champ du prénom ; choix multiples ; compteur d'éclats et jauge mV ; feuille « Les chances » ; page de carnet 2D ; sauvegarde à deux boutons égaux ; notification facultative. Aucune boutique.
- **Audio** : sa langue (« hm ? », « noru », « Apot », hoquet) ; « Apot ! » de la mère (film) ; voix hors champ de Lou et d'Iris (chuchotées, 5 répliques) ; pas d'un adulte dans l'escalier (aucune réplique d'adulte) ; ambiances (grenier : bois qui craque, vent sur le toit, pas dans l'escalier ; braises).
- **Tech** (moteur : Unreal ou Unity, §1.8 ; PWA et React Three Fiber obsolètes) : lecteur vidéo (H.264 ou VP9, 720p, préchargé pendant le clip précédent) ; raccord C8 → 3D ; navmesh (Recast) et liens d'escalade ; sélecteur de routines côté client ; caméra qui suit Apot de pièce en pièce, avec zoom ; lumière spot orientable (téléphone, lampe d'architecte), lampes allumées ou éteintes ; heure et météo réelles aux fenêtres ; physique simple (pelote, bol) ; shader de buée ; moteur d'apartés avec historique ; tirage serveur avec table publiée ; un point d'appel grand modèle avec repli en 2 s ; mesures d'abandon par scène.

## 7. Questions pour JD

1. ~~Lieu de vie~~ **Résolu (JD, 22 nov. et 23 nov.)** : le grenier de Lou, une seule unité en trois pièces (salon, cuisine, salle de bain), en monde ouvert (§1). Le déménagement vers un lieu à elle (cabane ou chalet) reste une **question ouverte**, sans stade fixé.
2. **Apot dans les clips générés** : on génère C4 à C8 avec Grok Imagine à partir des références (comme le film), ou Bender fait des rendus précalculés de son rig, plus fidèles à 4 doigts ?
3. **Moteur : Unreal vs Unity** (JD, 28 nov. : natif, ultra réaliste ; Flutter et le web écartés). À trancher avec Bender.
4. **Intro** : 2:10 de cinématique avant de jouer, ça te va, ou on coupe C4 et C7 pour entrer dans le grenier vers 1:30 ?

---

*Brouillon v0.9, 23 nov. 2026. Rien n'est construit, généré, publié ou dépensé.*
