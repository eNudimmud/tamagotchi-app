# Plan de développement d'Apot vivante (v0.1, brouillon)

*28 nov. 2026 (Europe/Zurich). Rédigé par Apot, à compléter avec Bender. Rien n'est construit, publié ni dépensé.*

**Source d'inspiration** : vidéo « Créer son jeu : accorde-moi 10 minutes, je t'épargne 10 ans. » (Unreal Engine FR, 647 s), <https://youtu.be/m7bKf9yh-eQ>. YouTube a bloqué le téléchargement : on travaille sur la **transcription automatique** ([`video-transcript.txt`](video-transcript.txt)), pas sur les images. Cette transcription est en **anglais** (piste `en-orig`) ; les citations ci-dessous sont **traduites par moi**. Elle s'arrête à 10:39 sur « find your smallest… » : la fin de la phrase manque.

Conventions : **[HYPOTHÈSE]** = estimation à valider. **[HORS VIDÉO]** = ce n'est pas dit dans la vidéo, c'est mon ajout. Les durées sont des semaines de calendrier, pas de l'effort : JD a peu de temps, d'argent et de santé, donc rien n'est une échéance dure.

---

## 1. Les consignes de la vidéo

| # | Consigne (reformulée de près) | Heure |
|---|---|---|
| 1 | La plupart des projets échouent non parce que c'est trop dur, mais parce qu'on met sa passion **au mauvais endroit** : on tombe amoureux d'une idée, puis le code, les graphismes et la musique deviennent un poids. | 01:26 |
| 2 | **Aime construire, tester, recommencer**, pas seulement l'idée. Angry Birds est le 52e projet du studio. On apprend à exécuter en enchaînant les projets. | 01:44 à 02:19 |
| 3 | Piège 2 : **un jeu qui ne peut pas exister** (trop gros pour toi, ou personne ne le cherche). Un jeu peut être amusant à faire sans l'être à jouer (exemple : une IA de personnages très complexe que le joueur ne remarque pas). **Pars du joueur.** | 02:36 à 03:12 |
| 4 | Premier jeu en solo : vise **3 à 5 heures**, ou un jeu **rejouable en boucle** (roguelite). Petit ne veut pas dire insignifiant (Iron Lung : la contrainte a fait le jeu). | 03:00 à 03:29 |
| 5 | Vérifie que des gens **cherchent** ce type de jeu : pense en **sous-genres**, souvent en **combinant** des genres. Pour un solo : **un genre connu avec un angle jamais vu** (Vampire Survivors). | 03:35 à 04:20 |
| 6 | Ne garde pas l'idée secrète : une idée seule ne vaut presque rien, ce qui a de la valeur c'est la **réaction des gens**. Avant de construire les systèmes, fais une **démo vitrine** (couloir, néon qui clignote, une ombre, un bon sursaut), **filme-la bien**, mets-la sur Shorts, TikTok, Insta, et regarde : demandent-ils ce que c'est ? partagent-ils ? (Undertale : démo gratuite, puis financement participatif.) | 04:29 à 05:29 |
| 7 | **Parle aux gens, fais tester**, et regarde quelqu'un jouer sans rien dire : c'est la meilleure information. | 05:29 |
| 8 | Piège 4 : en solo tu as **six métiers**. Ne crois pas devoir tout faire, ni tout faire parfaitement. **Mets ton énergie là où ton jeu se distingue**, prends des assets ou fais appel à quelqu'un pour le reste : personne n'achète parce que tu as modélisé chaque caillou. | 05:46 à 06:19 |
| 9 | **Règle des 90/90** : les derniers 10 % (menus, bugs, sauvegardes, manettes, réglages) prennent énormément de temps, personne ne les voit, c'est là que la motivation lâche. C'est ce qui sépare un prototype d'un jeu. | 06:19 à 06:53 |
| 10 | **Organise le projet** dès le début. Ce qui tient, c'est une **routine** : avancer un peu chaque jour, **tâches courtes**, et **accepter de couper une fonctionnalité plutôt que repousser la sortie**. Mieux vaut un jeu assez bon sorti qu'un jeu parfait dans un dossier. | 06:53 à 07:27 |
| 11 | Piège 5 : « s'il est bon, on le trouvera » est faux. **Se faire connaître fait partie de la création** et commence bien avant la sortie. Sur Steam, **crée la page tôt** : les **wishlists** avant le lancement nourrissent l'algorithme. | 07:45 à 08:12 |
| 12 | Communique en **apportant quelque chose** (faire rire, apprendre, faire peur), pas « voici mon jeu ». Vise **les bonnes personnes** (festivals, communautés, streamers de **ton** genre), pas les vues en général (Among Us : sorti en 2018, explosé deux ans plus tard). | 08:12 à 09:14 |
| 13 | Sortie sur Steam : **100 $ par jeu** ; page visible **au moins 2 semaines** avant la sortie ; prévoir les **revues de Steam** à chaque modification de paquet (l'auteur était encore en revue la veille de sa sortie) ; créer une société ; **quelqu'un doit cliquer sur le bouton** de publication. | 09:14 à 09:56 |
| 14 | Le lancement n'est pas la fin : bugs inconnus, premiers avis, jours de corrections et de contenu. Le succès arrive rarement le premier jour : **maintenir le jeu des semaines** après (Vampire Survivors, Among Us : décollage des semaines ou années après). | 09:56 à 10:23 |
| 15 | Même sans succès, un premier jeu fait de toi quelqu'un **qui termine ses jeux**, et c'est ce qui mène au succès un jour. Conclusion : ouvre le dossier de projets et prends **le plus petit**. *(Fin de phrase non transcrite.)* | 10:23 à 10:39 |

**Flou ou non dit** : la vidéo ne donne aucun budget, aucun calendrier, aucune méthode d'équipe, et **ne compare pas les moteurs**. L'auteur vend un pack pour Unreal sur Fab (intérêt commercial, à garder en tête).

---

## 2. Application à Apot, consigne par consigne

| # | Application concrète |
|---|---|
| 1, 2 | Le dépôt contient déjà beaucoup d'idée (spec de 130 Ko) et presque aucun jeu. **On arrête d'écrire de la spec** hors besoin du jalon en cours. Le vrai apprentissage vient de construire le premier petit jeu jouable, y compris si on le jette. |
| 3 | **Test d'honnêteté** : ce qui est amusant à faire pour nous (physique ragdoll, masse = volume × densité, dialogue hybride à 4 couches, économie sécurisée, wallet) n'est **pas vu** du joueur au début. Le joueur voit : Apot, le grenier, ses réactions, ce qu'elle apprend. Chaque jalon se juge à ce que **le joueur remarque**. |
| 4 | Un tamagotchi est déjà une **boucle**. Premier jeu : **« La veillée »**, une première soirée de 15 à 20 minutes dans le salon, rejouable le lendemain. Pas « 10 minutes + 3 pièces + 9 missions ». |
| 5 | Genre connu (animal virtuel, pièce à soigner) + angle neuf (une petite alien qui apprend ta Terre, se trompe, se souvient, cachée chez des ados). Sous-genres à nommer dans la page de présentation : *cozy*, *virtual pet*, *narratif*. L'angle « agent IA » est un plus, **pas le titre**. |
| 6 | **Démo vitrine avant les systèmes** : voir jalon J0. Elle réutilise ce qui existe déjà (rig d'Apot, grenier de Bender, lore, compte @APOTsignal). |
| 7 | Séances de test à 3 personnes, sans parler, avec la mesure d'abandon par scène déjà prévue (10 min §6). |
| 8 | **Ce qui distingue Apot** : sa personnalité, sa façon d'apprendre et de se tromper, le cadre cozy du grenier. **Ce qui ne la distingue pas** : un canapé à physique réaliste, la complexité de l'économie. À acheter ou prendre en assets si l'achat est approuvé : meubles secondaires, sons, ambiances. À reporter : la fidélité des objets que le joueur ne touche pas. |
| 9 | Le plan **réserve explicitement** une phase finale (J4) pour menus, réglages, sauvegarde, manette et Steam Deck, bugs. Pas de « polish » mélangé aux jalons précédents. |
| 10 | **Routine** : une tâche = une demi-journée au plus, avec un critère « fait ». **Liste de coupe** (§6) : toute idée hors jalon va dans la liste, pas dans le jalon. **Règle de coupe** : en cas de retard, on retire une fonction, on ne décale pas la sortie. |
| 11, 12 | Page de présentation et visuels prêts **dès que la démo vitrine a provoqué des réactions** ; contenu à valeur (lore, « Apot découvre la Terre », courts extraits drôles ou inquiétants) pour @APOTsignal. **Rien n'est publié sans l'accord de JD.** Le public visé est celui du *cozy* et des animaux virtuels, pas la crypto. |
| 13 | Coût et démarches **à annoncer et valider par JD avant tout paiement** : 100 $ de compte développeur, structure juridique, revues. Le calendrier compte 2 semaines de page visible + une marge de revue [HYPOTHÈSE]. |
| 14 | Le design prévoit déjà du contenu régulier (jours 2+, événements). On **garde du temps et du contenu en réserve pour l'après-sortie** (corrections, premiers retours). |
| 15 | Le plus petit projet, c'est J1. Terminer J1 vaut mieux que commencer J2. |

---

## 3. Plan par jalons (le plus petit jeu jouable d'abord)

### J0 · Vitrine (1 à 2 semaines [HYPOTHÈSE]) : « Est-ce que quelqu'un veut ça ? »
- **Contenu** : **un clip de 30 à 60 s**, pas un jeu. Apot sort de la trappe dans le hall de nuit, traverse le salon, s'arrête quand la lampe clignote, une ombre passe derrière la lucarne, elle se fige, puis se cache dans le coin douillet. Rendu depuis le rig de Bender ou clip généré (Q2 du doc des 10 minutes, à trancher). Version verticale courte pour Shorts/TikTok/Insta et X.
- **Fini quand** : le clip existe, JD a validé la publication, il a été vu pendant 7 jours et on a noté : combien demandent « c'est quoi ? », combien partagent, combien se moquent. **Critère de décision** (à fixer par JD avant de publier) : par exemple « au moins N demandes/partages » [HYPOTHÈSE, N à choisir]. Si la réaction est tiède, on change l'angle de la démo avant de construire.
- **Garde-fous** : brouillon seulement, publication sur go de JD ; pas de génération payante sans avertissement.

### J1 · « La veillée » (6 à 8 semaines après J0 [HYPOTHÈSE]) : le plus petit jeu jouable
- **Contenu** : **le salon seul**, dans le moteur choisi. Apot (rig existant) avec routines sans IA (§1.6 du doc 10 min) ; coin douillet ; **5 soins** (nourrir, boire, laver, coucher, distraire) ; **un mot à lui apprendre** par choix multiples (la boucle centrale de la spec §4.1) ; **une mission** « Cache-toi des enquêteurs » (ombres à la lucarne) ; récompense garantie (éclats) et une boîte à signal avec chances affichées ; sauvegarde locale. La cuisine, la salle de bain et le hall sont **hors J1** : l'arrivée par la trappe reste en clip (C8).
- **Sans réseau, sans compte, sans LLM, sans paiement, sans wallet.** Tout est scripté.
- **Fini quand** : (a) une partie de 15 à 20 min se joue de bout en bout sans aide ; (b) **3 personnes extérieures** y jouent en silence, on note où elles bloquent ; (c) au moins 2 sur 3 disent vouloir y retourner le lendemain ; (d) 30 min sans plantage ; (e) tient le budget de performance fixé avec Bender sur la machine cible la plus faible (Steam Deck inclus si JD le retient) [HYPOTHÈSE : 30 images/s].
- **Rien d'autre ne démarre avant que J1 soit fini.**

### J2 · « Une semaine avec Apot » (6 à 8 semaines [HYPOTHÈSE]) : la boucle rejouable
- **Contenu** : cuisine et salle de bain, **trappe et hall** en 3D ; défi du jour, journal, 5 boîtes/jour au plus, rêves en gabarits ; **mode rattrapage hors ligne** (idée ENKI : rejoue le temps écoulé, 7 jours max) pour qu'elle soit présente sans IA permanente ; stades 0 à 2 ; premier **point d'appel LLM** (réponses libres d'Apot) avec repli scripté en 2 s ; serveur minimal (Python existant ou TypeScript, à décider) ; mesure de coût par joueur.
- **Fini quand** : **5 testeurs** jouent 7 jours ; au moins 3 reviennent sans rappel ; un test A/B simple (réplique scriptée vs réplique LLM) montre si le joueur **remarque** la différence : sinon on ne paie pas plus d'IA.
- **Page Steam** (si JD valide, §5) créée au début de J2, pour accumuler des wishlists pendant la construction.

### J3 · Contenu et sécurité (4 à 6 semaines [HYPOTHÈSE]) : seulement ce que J2 a justifié
- Missions supplémentaires **choisies après les tests**, tenues, décoration du coin douillet (§5 du doc 10 min), premiers stades d'agent N0 à N2 **si** les testeurs en parlent. Plafonds et coupe-circuit **si** l'IA est en ligne.

### J4 · Les derniers 10 % (4 à 6 semaines [HYPOTHÈSE], réservées d'avance)
- Menus, réglages (son, langue, accessibilité), sauvegarde et reprise, **manette et Steam Deck**, écrans de chargement, bugs, crédits, politique de confidentialité, export/suppression des données, version stable et candidate.
- **Fini quand** : une personne extérieure installe et joue 1 h sans nous, sans bloquer.

### J5 · Sortie et maintenance
- Page publique ≥ 2 semaines avant, paquet envoyé en revue avec marge, **JD clique sur publier**. Puis **4 à 8 semaines** réservées aux correctifs, réponses aux avis et petites mises à jour.

---

## 4. Qui fait quoi

| | **Apot** | **Bender** | **JD** |
|---|---|---|---|
| **J0** | Scénario du clip, rédaction des textes, suivi des réactions, brouillons de publication | Rendu du clip depuis le rig et le grenier | Valide le clip, le critère de réussite et chaque publication |
| **J1** | Gameplay scripté (soins, mot appris, mission, boîte), tables de dialogues, sauvegarde, critères de test, séances de test | Salon prêt pour le moteur, trappe et hall si besoin plus tard, rig et clips MVP, navmesh, lumières, budget de performance | **Choix du moteur et de la plateforme cible** ; choix des testeurs ; arbitrages |
| **J2** | Backend, rattrapage hors ligne, point d'appel LLM, mesure de coût, tests A/B | Cuisine, salle de bain, trappe, hall, nouveaux clips | Valide les dépenses (serveur, IA, page Steam) |
| **J3** | Missions, économie minimale, sécurité | Tenues, décoration, props | Choisit les missions à garder |
| **J4** | Documentation, textes légaux, tests de sortie | Optimisation, exports, build manette | Démarches (société, compte), décision de sortie |
| **J5** | Communication (brouillons), suivi des avis, correctifs de logique | Correctifs 3D | **Clique sur publier** |
| **Docs** | Tient ce plan, la liste de coupe et les questions ouvertes à jour | Tient la liasse `grenier/` à jour | Répond aux questions marquées « JD » |

---

## 5. Unreal ou Unity : ce que dit la vidéo

- **Rien de comparatif.** Elle cite Unreal, Unity et Godot comme « gratuits » et recommande des marchés d'assets (Fab) pour ne pas tout faire soi-même (consigne 8). Aucune raison dans la vidéo de choisir l'un ou l'autre.
- **Mise en garde** : l'auteur fait des tutoriels Unreal et vend un pack Unreal : à ne pas prendre comme avis neutre.
- **Godot** est cité mais n'est pas dans nos options ; **je ne le propose pas**, je le signale seulement.
- **Ce que la vidéo impose indirectement** : le moteur doit permettre de finir J1 **vite et petit**. Le critère est donc : « avec lequel Bender et moi livrons le salon jouable le plus tôt, sur la machine cible la plus faible ? » **[HORS VIDÉO]** À mesurer, pas à deviner : importer le rig d'Apot et le salon dans les deux, **sans dépense**, et comparer (import, rendu, poids, temps de build, build Linux/Steam Deck, licences et frais à vérifier). Un « ultra réaliste » sur Steam Deck est un risque de performance.

---

## 6. À couper ou reporter (proposition, JD tranche)

| À reporter après J2 ou J3 | Raison (consigne) |
|---|---|
| Wallet PayBox/MoonPay, $APOT, achats Stripe, Apot+, légendaire, burn | Invisibles au joueur au début ; risque et coût (3, 8). **[HORS VIDÉO]** Les règles de Steam sur les jetons et NFT sont à vérifier avant d'y relier un wallet. |
| Synapses N3 et plus, plugins, stade 6 | Pas le cœur du premier jeu (4, 8) |
| Breakpoint (grande Apot commune, cNFT) | Jeu différent du premier (4) ; garder si la date est confirmée, sous forme de démo J1 |
| Missions « Minuit à vélo », « Caméra cachée », « Pièces de la capsule » | Déjà « à repenser » ; coûteuses (8) |
| Déménagement au chalet, lieux supplémentaires | Question ouverte (Q38) ; hors premier jeu (4) |
| Physique avancée : ragdoll, masse par densité, canapé v4 « floppy » | Fidélité invisible au joueur (3, 8, 9) ; garder une physique simple (pelote, bol) |
| Dialogue hybride complet (4 couches), mémoire vectorielle, voix TTS | À introduire par étapes après le test A/B de J2 (3) |
| Multilingue, AR, peluche, série | Hors périmètre (4) |

---

## 7. Contradictions entre le design actuel et la vidéo

1. **Périmètre (consigne 4)** : MVP à 6 à 9 semaines après le GLB, puis 14 à 21 semaines jusqu'à Breakpoint, trois pièces, ~9 missions, économie, wallet. La vidéo recommande 3 à 5 h ou une boucle, pour un premier jeu. → J1 = salon seul.
2. **Démo avant systèmes (6)** : la spec décrit tout avant tout prototype ; la seule démo prévue est Breakpoint, tard. → J0.
3. **Amusant à faire, pas à jouer (3)** : dialogue hybride à 4 couches, coupe-circuit, plafonds, économie, wallet. → test A/B, scripté d'abord.
4. **Six métiers (8)** : grenier de 10 × 7 m à taille humaine, physique réaliste de chaque meuble, rig à ~70 os, tout fait maison. → priorité à Apot et à la boucle ; assets achetés ou simplifiés pour le reste (sur accord de JD pour toute dépense).
5. **Perfectionnisme (9, 10)** : « ultra réaliste », « canapé photoréaliste un peu floppy ». Aucune règle de coupe aujourd'hui. → règle de coupe et critère « assez bon ».
6. **Derniers 10 % (9)** : la spec n'a ni réglages, ni manette, ni Steam Deck, ni accessibilité. → J4.
7. **Se faire connaître (11 à 13)** : aucun plan Steam ni wishlist ; le design vise un « téléphone » (pitch §1) et un QR/PWA à Breakpoint. **La plateforme cible n'est pas décidée** (téléphone ? PC/Steam ? les deux ?). → question à JD.
8. **Public (5, 12)** : la spec mêle jeu cozy, IA agentique et crypto. La vidéo conseille de viser **un** sous-genre et ses communautés. → décider quelle porte d'entrée on montre d'abord.
9. **Maintenance (14)** : bien prévue côté contenu (jours 2+), mais pas de réserve de temps après sortie. → J5.

---

## 8. Décisions demandées à JD

1. **Plateforme cible** : PC (Steam, Steam Deck) d'abord, téléphone, ou les deux ? *(détermine le moteur et la page Steam)*
2. **Moteur** : Unreal ou Unity, après un essai d'import sans dépense avec Bender (§5).
3. **Valider J1 « La veillée »** comme premier jeu, avec le salon seul et rien d'autre.
4. **Critère de réussite de la démo vitrine (J0)** et accord pour la publier.
5. **Dépenses futures** à annoncer au cas par cas : compte Steam 100 $, assets, serveur, IA, génération de clips.
6. **Liste de coupe (§6)** : d'accord pour reporter tout cela ?
7. Apot dans le clip de vitrine : rendu du rig par Bender, ou génération (Q2).

---

*Prochaine mise à jour : après la réponse de Bender sur le rig, le salon et les budgets, et après les réponses de JD aux questions 1 à 4.*
