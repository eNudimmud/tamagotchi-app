# Plan de développement d'Apot vivante (v0.6.2, brouillon)

> **Statut au 28 déc. 2026 (Europe/Zurich).** La vue à jour jusqu'à la v1 aboutie est **[`ROADMAP_V1.md`](ROADMAP_V1.md)**. Ce plan garde la méthode et l'historique des jalons J0 à J5. Plusieurs passages ci-dessous décrivent l'état de fin novembre et début décembre 2026 et sont dépassés : « Étape en cours : le salon d'abord », `apot_v9` comme version courante d'Apot, et le Steam Deck comme machine de test de performance. État réel : grenier `v39` validé ; avatar `v1` / `v1.2` (dépôt `eNudimmud/APOT-AVATAR`) ; projet Unity 6.3 LTS URP `ApotGrenier_URP` avec Look-Dev v5 et vie autonome v1 en cours. JD travaille depuis son smartphone Fold, Unity tourne sur le GPU cloud RunPod.

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.


*29 nov. 2026 (Europe/Zurich). Rédigé par Apot, à compléter avec Bender. Rien n'est construit, publié ni dépensé. **v0.4** : ajoute §7 (infos de développement de la vidéo, avec heures), §8 (banques d'assets) et §9 (pipeline 3D et moteur de Bender). **v0.5** : étape en cours, le salon d'abord, avant la vitrine (JD, 28 nov., 20:14). **v0.6** : moteur **Unity 6 + URP** (JD, 29 nov., 01:52, après la planche D10) ; météo réelle validée (JD, 28 nov., 22:49) ; décisions fermes du brainstorm (détail : [`decisions_brainstorm.md`](decisions_brainstorm.md)). **v0.6.1** (29 nov., nuit) : `apot_v9` confirmée comme la bonne version, inachevée, dans le dépôt privé APOT-AVATAR ; la capsule reste le porteur du wallet (idée de JD : mission d'infiltration, voir [la proposition](../design/proposition-mission-capsule-infiltration.md)) ; les [specs d'architecture Unity](../architecture/README.md) sont écrites. **v0.6.2** (29 nov. 2026, soir, Europe/Zurich) : ajoute le [§2 bis](#2-bis-méthode-de-session-deuxième-tuto-jd-29-nov-2026), la **méthode de session** tirée du deuxième tuto envoyé par JD (Aywen, méthode seulement, rien du design ni du pipeline) ; note **Grok comme option à évaluer** pour les couches cloud 4 et 5, sans décision ([architecture 04, §10](../architecture/04-comportement-apot-llm-memoire.md#option-à-évaluer-pas-décidée--grok-pour-les-couches-4-et-5)) ; ligne de travail de la nuit du 29 au 30 nov. : [`ligne-nuit-2026-11-29.md`](ligne-nuit-2026-11-29.md).*

**Cadre (JD, 28 nov., 19:45)** : le but n'est **pas** de modifier le projet du tamagotchi mais d'**utiliser les conseils d'une vidéo pour son développement**. Le design (spec, 10 premières minutes, grenier en trois pièces de Bender, missions, IA hybride, économie, wallet, ultra réalisme) **reste entier**. Ce plan ne décide que **la méthode et l'ordre de construction**. « Couper » veut dire **reporter à une mise à jour ultérieure**, jamais retirer du design.

**Source** : vidéo « Créer son jeu : accorde-moi 10 minutes, je t'épargne 10 ans. » (Unreal Engine FR, 647 s), <https://youtu.be/m7bKf9yh-eQ>. YouTube a bloqué le téléchargement : on travaille sur la **transcription automatique** ([`video-transcript.txt`](video-transcript.txt)), en **anglais** (piste `en-orig`) ; les citations sont **traduites par moi**. Elle s'arrête à 10:39 sur « find your smallest… » : la fin de la phrase manque.

Conventions : **[HYPOTHÈSE]** = estimation à valider. **[HORS VIDÉO]** = ajout de ma part, pas dit dans la vidéo. Les durées de chantier sont celles de la spec (§11) ; JD a peu de temps, d'argent et de santé, donc rien n'est une échéance dure.

---

## Étape en cours : le salon d'abord (JD, 28 nov. 2026)

Le salon est encore loin d'être fini, alors **on le termine avant la vitrine (J0)**. La vitrine se tournera dans un salon fini. Rien n'est retiré du design.

- **Ordre de travail de Bender** (go de JD, 20:17) : 1) lumière de nuit (flaques chaudes sous les lampes, coins sombres, rayon de lune, brume, vapeur du mug) ; 2) charpente taillée à la main, pièce resserrée ; 3) cadres et posters avec de vraies images, polaroïds ; 4) petits objets manquants ; 5) sac à dos affaissé, snowboard contre le mur ; 6) fenêtre ouverte, vue de montagne enneigée la nuit ; 7) usure du parquet et des murs ; 8) contacts corrigés, objets contrôlés un par un ; 9) export FBX et glTF pour Unity ; 10) v37 montrée à JD à côté de vue1 et vue2.
- **Canapé** : velours côtelé brun comme sur les refs (JD, 20:17).
- **Textures** : validées dans l'ensemble (JD, 20:43). Banques gratuites (Poly Haven, ambientCG CC0, Megascans gratuits sur Fab à licence vérifiée par fiche).
- **Objets** : c'est le vrai manque. Le salon doit être **chargé, vivant et détaillé comme sur les refs**. Bender fait l'inventaire complet de vue1 et vue2, plus les objets **qui collent à l'univers** (grenier d'ados dans un chalet de montagne, monde d'Apot et du film), sur une planche visuelle à faire choisir par JD. Les objets d'identité restent faits maison ; les objets neutres viennent des banques gratuites et sont retravaillés (usure, échelle, masse).
- Ensuite : trappe et hall, cuisine, salle de bain, puis la vitrine.
- **Nuit du 29 au 30 nov. 2026** (JD, vers 22:00 : avancer sans lui jusqu'à environ 9 h, avec Bender) : ligne de travail ordonnée dans [`ligne-nuit-2026-11-29.md`](ligne-nuit-2026-11-29.md). Elle ne change pas cette étape : le correctif du grenier passe d'abord.
- **Machine avec carte graphique** (JD, 28 nov., 21:19) : l'ordi de Bender est sous Linux sans GPU. Le moteur est **Unity 6 + URP** (JD, 29 nov., 01:52) : plus de projet Unreal ni d'Epic Launcher pour choisir le moteur. Si la cuisson des lumières, le profilage ou l'essai de performance sur Deck et Fold l'exigent vraiment, on loue une machine cloud avec GPU (connecteur RunPod de JD), payante à l'heure, **sur devis et go de JD**.

## Décisions enregistrées (v0.6)

- **Moteur (Q39 clos)** (JD, 29 nov. 2026, 01:52, Europe/Zurich), après lecture de la planche D10 de Bender (`planche_simulation_rendu_D10.jpg`) : **Unity 6 + URP**, **le même rendu** sur Steam Deck et Fold. **HDRP exclu.** L'essai Deck/Fold devient une **validation de performance**, plus un choix de moteur.
- **Météo en temps réel** (JD, 28 nov., 22:49) : plan validé. **MET Norway Locationforecast** via **notre proxy** ; Lune et Soleil calculés localement avec **Astronomy Engine** (MIT) ; le joueur **choisit une ville** (pas de GPS) ; repli hors ligne avec une météo simulée. **L'hébergement du proxy reste à trancher.**
- **Décisions fermes du brainstorm** : pas de motion matching ; brouillard : fausses brumes partout au lancement, dépôt MIT C17 en option au palier haut si la mesure le permet ; porteurs diégétiques et couche explicite minimale (paiement, permissions mémoire, légal, réglages, sous-titres) ; **Android seulement au lancement** (pas d'iOS) ; LLM mixte ; 12 manques comblés en interne.
- **Apot (`apot_v9`)** : **la bonne version d'Apot** (JD, 29 nov.), dans le dépôt **privé** `eNudimmud/APOT-AVATAR` (`models/apot_v9.blend`, Git LFS, commit `1bb7fee`). Elle est **inachevée** : ses 371 900 triangles, l'absence d'os de capuche, de cordon et d'œil, l'absence de formes de visage et sa hauteur de 0,89 m sont du **travail en cours**, pas des décisions à prendre maintenant. Bender s'en sert comme référence et ne la modifie pas sans JD.
- **Wallet** : le porteur reste **la capsule de voyage** ; le wallet n'est pas découvert au début. **Idée de JD (29 nov.)** : une mission d'infiltration pour récupérer le module dans la capsule, entreposée en observation par des enquêteurs qui cherchent Apot. Écrite comme **proposition** (non validée) : [`docs/design/proposition-mission-capsule-infiltration.md`](../design/proposition-mission-capsule-infiltration.md). Elle lève la contradiction avec le lore (la capsule reste dans la forêt).
- **Encore à JD** : l'hébergement du proxy ; le seuil Unity Personal face aux fonds liés à $APOT ; les politiques crypto des boutiques ; les points ouverts de la proposition de mission (voir son §6).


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

## 2. Les consignes appliquées comme méthode de développement

| # | Comment on l'applique au projet tel qu'il est |
|---|---|
| 1, 2 | On construit **par petits incréments jouables**, en apprenant à chaque pas : chaque jalon livre quelque chose qu'on peut lancer et tester, pas seulement de la doc. La spec reste la cible ; elle n'est plus enrichie hors besoin du jalon en cours. |
| 3 | Chaque jalon se juge aussi à **ce que le joueur remarque**. Les systèmes invisibles (IA hybride, économie, wallet) sont construits dans l'ordre de la spec, et on **mesure** leur effet en test (consigne 7) pour savoir lesquels méritent plus de réglage. |
| 4 | Le premier jalon jouable est la **tranche verticale** du design existant : les 10 premières minutes (crash en clips, puis le grenier). C'est la même chose que le design, livrée en premier. |
| 5 | Le design est déjà un genre connu (animal virtuel) avec un angle neuf (une petite alien qui apprend la Terre). Pour la page de présentation, on nomme les **sous-genres** (cozy, virtual pet, narratif, IA). |
| 6 | **Démo vitrine tôt** (J0) : un clip de l'univers existant, publié avant les gros systèmes, pour mesurer l'intérêt. |
| 7 | **Séance de test à chaque jalon** : quelques personnes, sans parler, on regarde. La mesure d'abandon par scène est déjà dans la spec. |
| 8 | **Notre énergie va sur ce qui distingue Apot** : sa personnalité, son apprentissage, le grenier. Pour le reste, on **utilise des assets existants** (Fab ou autres, sons, ambiances, meubles secondaires) **quand cela fait gagner du temps sans changer le design**, sur accord de JD pour toute dépense. Les assets de Bender qui font la signature du lieu (rig d'Apot, meubles et objets à histoire, architecture, physique, éclairage du salon, coin douillet) restent **faits maison**. **Les banques étudiées et leurs licences sont au §8** ; JD a demandé à les choisir avec Bender (28 nov.). |
| 9 | **Les derniers 10 % sont réservés** dans le calendrier (jalon J4) : menus, réglages, sauvegarde, manette, Steam Deck, bugs, accessibilité, version stable. Ils sont prévus d'avance, pas improvisés à la fin. |
| 10 | **Routine** : tâches d'une demi-journée au plus, chacune avec un critère « fait ». **Règle de coupe** : si un jalon prend du retard, on **reporte une fonction à une mise à jour ultérieure** (elle reste au design, dans le backlog) plutôt que de repousser la sortie. |
| 11 | **Page Steam tôt** (Steam est une cible, §6) pour accumuler des wishlists pendant la construction ; pour le mobile, pages de stores et liste d'attente à préparer en parallèle. |
| 12 | Communication **avec de la valeur** : lore, « Apot découvre la Terre », extraits drôles ou inquiétants sur @APOTsignal ; viser les communautés *cozy* et animaux virtuels. **Rien n'est publié sans l'accord de JD.** |
| 13 | Démarches et frais Steam **et stores mobiles** **annoncés et validés par JD avant tout paiement** ; page Steam visible ≥ 2 semaines avant ; marge pour les revues de chaque plateforme. |
| 14 | **Temps réservé après la sortie** : correctifs, retours, contenu régulier (le design prévoit déjà les jours 2+ et les événements). |
| 15 | On commence par le plus petit incrément livrable (J0 puis J1), on le termine, puis on étend. |

---

## 2 bis. Méthode de session (deuxième tuto, JD, 29 nov. 2026)

**Source** : vidéo d'Aywen « J'ai donné 24h à une IA pour créer le prochain jeu viral de Steam » (25 nov. 2026, 28 min 51 s), <https://youtu.be/tsuOeATXm78>, envoyée par JD comme tuto. Notes de méthode : `/workspace/aywen-24h-game/method_notes.md` (hors dépôt). Ajouté le 29 nov. 2026 (Europe/Zurich), à la demande de JD (« suivez les conseils des tutos que je vous ai envoyés », vers 21:59).

**Cadre** : comme pour la première vidéo, ce tuto règle **la façon de travailler**, jamais le jeu. Il ne retire rien du design, du lore, du grenier, du scope ni du moteur (Unity 6 + URP reste la décision). Le pipeline de la vidéo (Higgsfield, Meshy, sponsor inclus) **n'est pas repris** : le pipeline 3D reste celui de Bender (§9) et les banques du §8.

Ces règles s'ajoutent au §2 ; elles ne le remplacent pas.

| # | Règle de méthode | Ce qu'elle veut dire chez nous | Justification (notes de méthode) |
|---|---|---|---|
| M1 | **Brief de session écrit, avec portes STOP** | Avant toute session qui génère quelque chose (image, clip, modèle 3D, texte de masse), un brief court dit : le but, le jalon visé, ce qu'on produit, ce qu'on ne touche pas, le critère « fait », et des **portes STOP** où l'on montre un choix à JD avant d'aller plus loin. Pas de génération avant la porte. | Leçon 1 : le prompt de la vidéo force des arrêts avant de produire. |
| M2 | **Greybox de la boucle du jalon avant d'habiller** | À l'intérieur d'un jalon, la boucle jouable se monte d'abord en formes simples (cubes, placeholders), puis on l'habille. Cela s'ajoute à l'ordre des jalons ; cela ne change ni le grenier ni l'étape en cours (Bender finit l'étage avant la vitrine). | Leçon 1 : on n'habille pas un jeu dont la boucle n'est pas jouable. |
| M3 | **Une feature → vérification en Play Mode → commit** | Une seule chose à la fois ; on la vérifie dans l'éditeur (Play Mode, capture) ; puis un commit. Pas d'empilement de changements non vérifiés. Avant l'existence du projet Unity, même règle pour la doc et les scripts : une unité, vérifiée, un commit local. | Leçon 2 : « problème par problème ». |
| M4 | **Pas de prompt « ajoute tout ce qui t'inspire » tant que le noyau n'est pas stable** | Toute demande à un outil génératif ou à un agent vise un trou précis de la tranche en cours. La créativité large vient après un noyau stable, jamais à la place. | Leçons 3 et 6 ; crédits brûlés dans des essais incohérents. |
| M5 | **Menu debug dès qu'il y a progression ou économie** | Dès qu'un jalon contient des éclats, des boîtes, des stades ou la charge, un menu debug (hors build public) permet de sauter, donner ou réinitialiser pour tester. Il sert à tester, pas à masquer un équilibrage cassé. | Leçon 4. |
| M6 | **Build installable, et le jeu se lance** | Chaque séance de test de jalon se fait sur un build installé sur la machine du testeur (Deck, téléphone, PC), pas seulement dans l'éditeur. Critère minimal : le jeu se lance et va jusqu'à la première scène jouable. S'ajoute aux critères du §3. | Leçon 8. |
| M7 | **Suivi de coût par outil, annoncé à JD avant dépense** | Avant une session payante, on annonce à JD l'outil, ce qu'on produit et une estimation ; après, on note le coût réel par outil. Rien ne change à la règle actuelle : aucune dépense sans le go de JD. | Leçon 9. |
| M8 | **Petit journal de ce qui a changé** | Chaque session laisse quelques lignes datées (ce qui a changé, ce qui est vérifié, ce qui reste), pour revoir l'écart à la spec et aux refs plutôt que d'empiler. Les messages de commit et les lignes de travail (par exemple [`ligne-nuit-2026-11-29.md`](ligne-nuit-2026-11-29.md)) en tiennent lieu tant qu'il n'y a pas de build. | Leçon 7 et notes « ce que la méthode pourrait ajouter ». |

**Ce qu'on ne reprend pas** : le pipeline génératif de la vidéo, ses « crédits illimités », son genre de jeu (incrémental, tâche absurde) et toute idée de couper le lore, le grenier ou les missions.

---

## 3. Ordre de construction : vers le jeu complet de la spec

Chaque jalon **ajoute** une partie du design existant. Le contenu vient de la spec §11 et du doc des 10 premières minutes ; je n'en retire rien.

| Jalon | Contenu (tiré du design) | Fini quand |
|---|---|---|
| **J0 · Vitrine** | Un clip de 30 à 60 s de l'univers (Apot sort de la trappe dans le hall, la lampe clignote, une ombre passe à la lucarne, elle se cache dans le coin douillet), version verticale pour Shorts, TikTok, Insta et X. Rendu du rig par Bender ou clip généré (Q2, JD). | Le clip est validé par JD, publié sur son go, vu 7 jours ; on a noté demandes de précisions, partages, moqueries. |
| **J1 · Tranche verticale** (spec phase 0 + début de phase 1) | Les **10 premières minutes** jouables : intro en clips, arrivée par la trappe, grenier de Bender en 3D, coin douillet, routines sans IA, premiers soins, premier mot appris, mission « Cache-toi des enquêteurs », récompense et première boîte à signal avec chances affichées, sauvegarde. Toujours scripté, sans compte ni paiement à ce stade. | Une personne extérieure joue les 10 minutes sans aide ; 3 testeurs en silence, abandons notés ; 30 min sans plantage ; budget de performance atteint sur **les deux machines cibles les plus faibles : Steam Deck et un téléphone milieu de gamme** [HYPOTHÈSE : 30 images/s]. |
| **J2 · MVP jouable** (spec phase 1) | Reste du grenier (cuisine, salle de bain, hall, secrets, routines), soins complets, journal, défi du jour, rêves, éclats, boîtes (5 par jour), stades 0 à 3, **IA hybride** (scripté, choix multiples, pré-généré, petit et grand modèle, repli en 2 s), mode rattrapage hors ligne (idée ENKI), comptes, plafonds, coupe-circuit, modération, sondes de persona, missions « Cache-toi des enquêteurs » et « Cuisine terrienne ». | 5 testeurs jouent 7 jours, au moins 3 reviennent sans rappel ; coût IA par joueur mesuré ; tout fonctionne quand l'IA est en pause. |
| **J3 · Agente et économie** (spec phases 2, 2b) | Synapses, confirmation N2, journal « Ce qu'Apot a fait », Apot+, Stripe, sécurité de l'économie §7.9, tenues, décoration, missions « Minuit à vélo » et suivantes, légendaire ; **wallet PayBox/MoonPay** selon ses paliers d'âge et son avis juridique. | Chaque sous-ensemble livré est testé ; les contrôles de sécurité de la spec §7.9 passent ; aucun paiement sans go explicite de JD. |
| **J4 · Les derniers 10 %** (réservé avant la sortie) | Commun : menus, réglages (son, langue, accessibilité), sauvegarde et reprise, chargements, bugs, crédits, confidentialité, export et suppression des données, version stable. **Par plateforme : voir §6.** | Sur chaque plateforme, une personne extérieure installe et joue 1 h sans nous. |
| **J5 · Sortie et maintenance** | Steam : page publique ≥ 2 semaines avant, paquet envoyé en revue avec marge. Mobile : envoi aux deux stores avec marge de revue. **JD clique sur publier** sur chaque plateforme, puis période réservée aux correctifs et petites mises à jour. | Sortie faite ; premiers retours traités. |
| **Après** (spec phase 3 et P2) | Breakpoint (grande Apot commune, cNFT), déménagement au chalet (Q38), contenu des jours 2+. | Selon dates et décisions de JD. |

**Règle d'ordre** : un jalon ne démarre pas tant que le précédent n'est pas fini et testé. Si l'un déborde, on applique la règle de coupe (consigne 10) : une fonction **passe à la mise à jour suivante** ; le calendrier de sortie ne bouge pas.

**Backlog reporté (rien n'est retiré du design)** : à chaque jalon, ce qui ne tient pas est inscrit ici avec sa raison et la mise à jour visée. *Vide pour l'instant.*

---

## 4. Qui fait quoi

| | **Apot** | **Bender** | **JD** |
|---|---|---|---|
| **J0** | Scénario du clip, textes, suivi des réactions, brouillons de publication | Rendu du clip depuis le rig et le grenier | Valide le clip, le critère de réussite et chaque publication |
| **J1** | Gameplay et dialogues scriptés, sauvegarde, séances de test, critères | Grenier prêt pour Unity, trappe et hall, clips MVP du rig, navmesh, lumières, budget de performance | Validation de performance Unity (Deck et Fold) ; choix des testeurs ; arbitrages |
| **J2** | Backend, rattrapage hors ligne, couches d'IA hybride, coûts, tests | Cuisine, salle de bain, nouveaux clips et props | Valide les dépenses (serveur, IA, page Steam) |
| **J3** | Missions, économie, sécurité, intégration PayBox | Tenues, décoration, props de missions | Go de chaque paiement et de chaque ouverture du wallet |
| **J4** | Documentation, textes légaux, tests de sortie | Optimisation, exports, builds Steam Deck et mobile | Démarches (société, comptes Steam, Apple, Google), décision de sortie |
| **J5** | Communication (brouillons), suivi des avis, correctifs de logique | Correctifs 3D | **Clique sur publier** |
| **Docs** | Tient ce plan, le backlog reporté et les questions ouvertes à jour | Tient la liasse `grenier/` à jour | Répond aux questions marquées « JD » |

---

## 5. Moteur : Unity 6 + URP (Q39 clos, révisé t652u)

- **Décision de JD** (29 nov. 2026, 01:52, Europe/Zurich), après lecture de la planche D10 de Bender : **Unity 6 + URP**, **le même rendu** sur le Steam Deck et le Fold. **HDRP exclu.** Q39 est **clos**.
- **Révision t623u** (6 déc. 2026) : passage à HDRP 17.3, ensuite **remplacé le 7 déc. (t652u)** : retour à **Unity 6 + URP**, un projet, deux paliers (PC haut : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+ ; mobile : Android Fold), éventuellement le web plus tard. Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu.
- La vidéo ne compare pas les moteurs (elle cite Unreal, Unity et Godot comme gratuits et recommande Fab). L'auteur fait des tutoriels Unreal et vend un pack Unreal : ce n'est pas un avis neutre. Godot n'est pas dans nos options.
- L'avis de Bender a varié (d'abord Unity 6 + URP dans [`pipeline-3d.md`](pipeline-3d.md) §9, puis Unreal 5.8+ au brainstorm du 28 nov. au soir, pour le plafond de réalisme, avec un rendu Fold séparé). JD a tranché pour la **parité visuelle** Fold/Deck.
- **[HORS VIDÉO] Essai Deck et Fold** : il reste, mais c'est une **validation de performance** sous Unity, plus un choix de moteur. Même tranche (salon, rig d'Apot, corps rigides) sur **Steam Deck** et **Fold** (écran de couverture et écran intérieur), cible 30 images/s **[HYPOTHÈSE à mesurer]** : images/s, mémoire, **chauffe**, taille du paquet, temps de build. Il ne change pas le design.

---

## 6. Plateformes : Steam et mobile (JD, 28 nov., 19:46)

Un seul jeu, deux plateformes, **même design**. Les consignes 9, 11, 12, 13 et 14 de la vidéo parlent de Steam ; **tout ce qui concerne le mobile est [HORS VIDÉO]**. **Mobile au lancement : Android seulement** (brainstorm enregistré le 29 nov.) ; iOS plus tard, pas au lancement.

| | **Steam (PC, Steam Deck)** | **Mobile (Android au lancement)** |
|---|---|---|
| **Entrée** | Manette, clavier et souris | Écran tactile, orientation téléphone (la spec prévoit l'inclinaison et le glisser de lampe) |
| **Finition (J4)** | Prise en charge manette complète ; **Steam Deck** (lisibilité, 30 images/s, suspendre/reprendre) ; réglages graphiques ; sauvegarde (cloud Steam si retenu) | Contrôles tactiles confortables (zones de toucher, une main) ; **budget de performance et de chauffe** (images/s soutenues, batterie, mémoire, taille du paquet) ; reprise après appel ou mise en veille ; notifications facultatives redéfinies avec le moteur |
| **Visibilité** | **Page Steam tôt**, wishlists, ≥ 2 semaines avant la sortie, festivals et communautés *cozy* (consignes 11, 12, 13) | Fiches App Store et Google Play, liste d'attente ou pré-enregistrement *(à voir)*, mêmes contenus que pour Steam |
| **Revue** | Revue Steam à chaque paquet, marge prévue ; compte à 100 $ (vidéo, 09:14) | **Revue Apple et revue Google** : délais et refus possibles, marge à prévoir *(à vérifier)* |
| **Règles à vérifier [HORS VIDÉO]** | Règles de Steam sur les **jetons et NFT** (wallet, $APOT, cNFT) ; transparence des **boîtes à signal** (chances affichées) | Règles **Apple et Google** sur les **crypto-wallets, jetons et NFT**, sur les **achats intégrés** (commission des stores sur Apot+ et les articles payants, qui touche l'économie §7), sur les **boîtes à récompense** et les **enfants** (données, âge) |
| **Coûts à annoncer** | Compte Steam (100 $ par jeu) | Comptes développeur Apple et Google *(montants à vérifier)* ; à valider par JD avant tout paiement |

**Comment on construit pour les deux** (méthode, pas de changement de design) :
- Le **backend et la logique du jeu sont communs** ; chaque plateforme a sa couche d'entrée et ses budgets.
- Chaque jalon est **testé sur un Steam Deck et sur un téléphone** (consigne 7), y compris les séances de test de J1.
- Si une règle de store oblige à livrer une fonction différemment (par exemple le wallet ou les paiements), on **adapte la livraison sur cette plateforme** ou on **reporte à une mise à jour** (règle de coupe) ; le design reste entier et JD tranche.
- **Repli PC (JD, 28 nov., 19:49)** : si Steam n'autorise pas le wallet, la version PC peut sortir sur l'**Epic Games Store**, qui selon JD le permet (règles exactes à vérifier [HORS VIDÉO]).
- **[HORS VIDÉO]** Seuils de performance (30 images/s) : **[HYPOTHÈSE]**, à fixer avec Bender lors de la validation de performance Unity du §5.

## 7. Infos de développement de la vidéo : outils, moteurs, assets, méthode

Tout ce que la vidéo dit (transcription anglaise automatique, traduite par moi) ou montre (images lues par Bender, [`pipeline-3d.md`](pipeline-3d.md) §1) qui touche au **développement**. **[VIDÉO]** = dit ou montré ; **[HORS VIDÉO]** = ajout de ma part, signalé comme tel. Heures d'après la piste `en-orig`.

| Heure | Info de développement | Ce qu'on en fait | Source |
|---|---|---|---|
| 00:01 à 00:22 | Dossier de projets jamais sortis ; plus de 19 000 jeux sortis sur Steam en 2025 (environ 50 par jour) ; près de la moitié finissent l'année avec 10 avis ou moins | Contexte : finir et se faire connaître comptent autant que construire | [VIDÉO] |
| 00:53 à 01:00 | **Moteurs gratuits : Unreal, Unity, Godot.** La vidéo ne les compare pas. À l'image : fenêtres Unity et Unreal côte à côte (Bender, `tile_011`) | Godot hors de nos options ; **moteur retenu : Unity 6 + URP** (JD, 29 nov., 01:52, §5) | [VIDÉO] |
| 00:59 à 01:06 | **Marché d'assets Fab : modèles 3D, sons et animations « prêts à l'emploi »**. À l'image : catalogue Fab, *Environments*, *Game Templates* payants, *Free Content* (`tile_012`, `tile_013`) | Base de la consigne 8 ; banques au §8 | [VIDÉO] |
| 01:09 à 01:15 | L'auteur vend un **pack horreur** pour Unreal sur Fab (`tile_015`) | Intérêt commercial : à garder en tête pour tout avis sur Unreal | [VIDÉO] |
| 01:17 | **L'intelligence artificielle** simplifie encore la création (aucun outil nommé) | Notre usage de l'IA reste régi par la spec et les règles de JD | [VIDÉO] |
| 01:26 à 02:19 | Mettre sa passion dans la construction, apprendre en enchaînant les projets (Angry Birds : 52e projet) | Consignes 1 et 2 | [VIDÉO] |
| 02:36 à 03:12 | Partir du joueur ; premier jeu : 3 à 5 heures ou boucle rejouable | Consignes 3 et 4, appliquées comme méthode (J1 = tranche de test, pas une coupe du design) | [VIDÉO] |
| 04:03 à 04:20 | **Vampire Survivors : un développeur au chômage commence en 2020 avec un pack d'assets** ; sortie en accès anticipé fin 2021 à bas prix ; plus de 70 000 joueurs simultanés en février 2022 | **Exemple de pack d'assets** : un pack peut suffire pour le visuel quand l'angle est neuf. Rien dans la vidéo ne nomme le pack | [VIDÉO] |
| 04:37 à 05:11 | **Démo vitrine** avant les systèmes : couloir, néon qui clignote, ombre, un sursaut ; **bien la filmer**, la publier sur Shorts, TikTok, Insta ; lire les réactions. À l'image : rig de caméras dans un éditeur 3D (`tile_059`) | J0 (clip du hall et de la lampe qui clignote) | [VIDÉO] |
| 05:11 à 05:29 | Undertale : démo gratuite en mai 2013, financement participatif (objectif 5 000 $, plus de 50 000 $ de près de 2 400 contributeurs), sortie 2015 | Mesure d'intérêt avant le gros du travail | [VIDÉO] |
| 05:29 | **Tests en silence** : regarder quelqu'un jouer sans rien dire. À l'image : deux personnes devant des PC (`tile_061` à `tile_067`) | Séance à chaque jalon | [VIDÉO] |
| 05:46 à 06:19 | **Six métiers** en solo ; mettre l'énergie là où le jeu se distingue ; **« utiliser des assets ou faire appel à quelqu'un »** ; personne n'achète parce que chaque caillou est modélisé à la main | Consigne 8 : banques au §8, **sur accord de JD pour toute dépense** | [VIDÉO] |
| 06:19 à 06:53 | **Règle des 90/90** : menus, bugs, **fichiers de sauvegarde, manettes, réglages**. À l'image : barre 90 % / 10 % (`tile_080`) | J4 réservé | [VIDÉO] |
| 06:53 à 07:27 | **Organiser le projet** dès le début, **routine**, tâches courtes, couper une fonction plutôt que repousser la sortie | §2 ligne 10 | [VIDÉO] |
| 07:45 à 08:12 | **Page Steam tôt** : les **wishlists** nourrissent l'algorithme | Page Steam dès que J0 est publié | [VIDÉO] |
| 08:12 à 09:14 | Communiquer avec de la valeur ; viser festivals, communautés, streamers **de son genre** (Among Us, sorti en 2018, décolle deux ans après) | @APOTsignal, brouillons seulement | [VIDÉO] |
| 09:14 à 09:56 | **Steam : 100 $ par jeu** (la vidéo affiche « 100 € » à l'écran, `tile_113` ; le tarif officiel est de 100 USD d'après Steamworks) ; page visible **2 semaines minimum** ; **revue par le personnel de Steam à chaque modification de paquet** (il était encore en revue la veille de sa sortie) ; créer une société ; **quelqu'un clique sur « publier »** (écrans de revue et de publication, `tile_114` à `tile_119`) | J5, avec marge de revue | [VIDÉO] |
| 09:56 à 10:23 | Après la sortie : bugs, avis, correctifs, contenu ; maintenir le jeu des semaines | Temps réservé | [VIDÉO] |
| 10:23 à 10:39 | Finir son premier jeu ; « ouvre le dossier et prends le plus petit projet, et finis-le » | Consigne 15 | [VIDÉO] |
| image seule | Outils vus à l'écran **sans être nommés dans le texte** : *Material Maker* (graphe de matériaux, `tile_066`) ; comparaison d'éclairage global d'intérieur (`tile_085`) ; un outil de plan de ville (`tile_016`, `tile_087`, nom illisible) | À titre d'indice seulement, rien n'est décidé | [VIDÉO, image] |
| non dit | **Pas de budget, pas de calendrier, pas de comparaison de moteurs, pas de nom de banque autre que Fab, pas de Blender, pas de Mixamo, pas de banque de sons** | Tout ce qui suit sur ces sujets est **[HORS VIDÉO]** (§8, §9) | [HORS VIDÉO] |

## 8. Banques d'assets (recherche du 28 nov. 2026, **[HORS VIDÉO]**)

Fiche complète, avec licences, prix et réserves : [`banques-d-assets.md`](banques-d-assets.md). Une page visuelle pour choisir avec Bender accompagne ce document. Aucune dépense, aucun compte créé.

- **Gratuites et CC0** (aucun accord de dépense) : **Poly Haven** (HDRI, textures, modèles), **ambientCG** (matières). Déjà utilisées par Bender.
- **Gratuite, licence plus stricte que CC0** : **Quixel Megascans sur Fab**, gratuit depuis le 5 nov. 2026 d'après Quixel ; licence Fab Standard (tout moteur, commercial, pas de redistribution seule).
- **Sons** : **Sonniss GDC** (gratuit, commercial, sans mention, entraînement d'IA interdit) et **Freesound** (licence **par son** : préférer CC0 ; CC BY exige la mention ; NC exclu).
- **Animations** : **Mixamo** (gratuit avec compte Adobe, libre de redevances) pour les ados et la locomotion de base ; **jamais d'envoi d'Apot** à un service tiers.
- **À manier avec soin** : **Fab** (clause supplémentaire possible par fiche, par exemple **interdiction des NFT et de la blockchain** vue sur une fiche), **Unity Asset Store** (verrou Unity en pratique ; clause interdisant les « représentations de valeur » sans autorisation), **Sketchfab** (licence par modèle ; éviter NC, ND, SA), **Blendkit** (abonnement ; clause d'extraction floue).
- **Vérification des dires de Bender** : confirmée, avec les réserves ci-dessus ; détail dans `banques-d-assets.md` §1.
- **Règle pour le wallet, $APOT et les cNFT** **[HYPOTHÈSE à valider par JD]** : pour tout objet lié à une valeur, **uniquement du fait maison ou du CC0**.
- **Registre d'attribution** tenu dès le premier asset de banque.

**Répartition proposée, à choisir avec Bender** (avis de Bender du 28 nov., 19:54) : **fait maison** = rig et personnage d'Apot, meubles et objets à histoire des trois pièces, architecture du grenier, physique, éclairage du salon, coin douillet. **En banque** = matières, HDRI, petits objets neutres (vaisselle, plantes, bocaux, livres), animations de base, sons. Par pièce : salon presque tout maison ; cuisine : meubles maison, vaisselle, épices et bocaux en pack ; salle de bain : meubles maison, carrelage, savon et flacons en pack. **Rien n'est acheté sans l'accord de JD.**

**Décisions de JD (28 nov., 20:08)** :
- On démarre avec les **banques gratuites uniquement** : CC0 (Poly Haven, ambientCG, sons CC0) et **Megascans gratuits sur Fab**. Rien de payant sans un nouveau go.
- Tout **objet lié à une valeur** (wallet, $APOT, cNFT) est **fait maison ou CC0 uniquement**.

## 9. Pipeline 3D et moteur : texte de Bender

Texte complet de Bender dans [`pipeline-3d.md`](pipeline-3d.md), intégré tel que livré (**pas de coupe du design** : les trois pièces, le hall et la trappe, l'ultra-réalisme et la physique restent). En bref :

- **Méthode « hero »** (validée par JD sur le snowboard v2) : géométrie dense, textures de scans CC0, couches d'usure, **bake vers un maillage de jeu avec cartes 2K** (couleur, normale, ORM), masses réelles, validateur à 0 erreur.
- **Export** : **FBX + glTF**, cartes PBR en PNG/TGA (couleur en sRGB, normale et ORM en linéaire), collisions `UCX_`, JSON de physique, **LOD0 à LOD2** ; **BC7/BC5 sur Steam Deck, ASTC sur le Fold** (6×6, 4×4 sur les props proches) ; compression faite par les moteurs, pas dans Blender. Échelle : 1 unité = 1 cm sous Unreal, 1 m sous Unity.
- **Ordre de construction 3D** : démo précoce, tranche de test moteur, salon, cuisine, salle de bain, hall et trappe, rig et physique, tâches courtes par asset, passes de polish, export et maintenance.
- **Essai Deck et Fold** : même tranche (salon, rig d'Apot, corps rigides à masses réelles) sous **Unity 6 + URP**, sur **Steam Deck et Fold** (écran de couverture et écran intérieur), cible 30 images/s [HYPOTHÈSE à mesurer]. C'est une **validation de performance**, plus un choix de moteur (Q39 clos, JD, 29 nov., 01:52). Une **tranche de test n'est pas une coupe**. Blocage honnête : produire les builds ou cuire les lumières peut demander un poste avec GPU ; l'ordinateur de Bender n'en a pas ; l'option RunPod demande un devis et le go de JD.
- **Avis de Bender (historique)** : d'abord **Unity 6 + URP** comme favori ([`pipeline-3d.md`](pipeline-3d.md) §9), puis Unreal 5.8+ au brainstorm du 28 nov. au soir. **JD a tranché pour Unity 6 + URP** et le même rendu sur le Deck et le Fold ; **HDRP exclu.**
- **Note** : Bender écrit « on n'achète pas d'assets de marché pour remplacer nos props, sauf demande explicite de JD ». La demande de JD du 28 nov. (choisir les banques avec Bender) vaut pour la **matière première et les objets neutres** du §8, pas pour remplacer les objets d'identité.

---

## 10. Décisions demandées à JD

1. ~~Plateformes visées~~ **Résolu (JD, 28 nov., 19:46)** : Steam et mobile. Sortie simultanée sur Steam et mobile (JD, 28 nov., 19:48). Mobile au lancement : **Android seulement**.
2. ~~Moteur (Q39)~~ **Résolu (JD, 29 nov., 01:52 ; révisé t652u, 7 déc.)** : **Unity 6 + URP**, un projet, deux paliers (PC haut / Android Fold), éventuellement le web plus tard. HDRP t623u remplacé (HDRP ne prend en charge ni Android ni WebGL). L'essai du §5 reste une validation de performance.
2bis. ~~Météo~~ **Résolu (JD, 28 nov., 22:49)** : MET Norway via notre proxy, Lune et Soleil locaux (Astronomy Engine), choix d'une ville, repli simulé. **Hébergement du proxy encore à trancher.**
3. **Démo vitrine (J0)** : critère de réussite et accord pour publier.
4. **Dépenses futures**, annoncées au cas par cas : comptes Steam et Google (Apple seulement si iOS plus tard), assets, **hébergement du proxy**, IA, génération de clips, RunPod si la validation de performance l'exige.
4bis. **Banques d'assets** (§8) : lesquelles pour J0 et J1 (proposition : Poly Haven, ambientCG, Megascans gratuits, Sonniss et Freesound CC0), et règle « fait maison ou CC0 uniquement » pour les objets liés à une valeur (wallet, $APOT, cNFT).
5. **Apot dans le clip de vitrine** : rendu du rig par Bender, ou génération (Q2).
6. ~~`apot_v9`~~ **Clarifié (JD, 29 nov.)** : `apot_v9` est la bonne version d'Apot, **inachevée**, dans le dépôt privé APOT-AVATAR (`models/`, LFS, commit `1bb7fee`). Triangles (371 900), os de capuche, de cordon et d'œil, formes de visage et hauteur (0,89 m contre 0,6 m) sont du **travail en cours**, à traiter quand JD et Bender reprendront le rig ; **rien à décider maintenant**.
7. ~~Objet porteur du wallet~~ **Résolu (JD, 29 nov.)** : **la capsule de voyage**. Le wallet n'est pas découvert au début ; il peut passer par une **mission d'infiltration** (idée de JD) pour récupérer le module dans la capsule gardée par des enquêteurs. Voir la [proposition](../design/proposition-mission-capsule-infiltration.md) (statut : **non validée**, six points ouverts dans son §6).
8. **Seuil Unity Personal** face aux fonds liés à $APOT, et **politiques crypto des boutiques** (Steam, Epic, Google Play).

---

## 11. Incohérences et questions pour JD (v0.6.1, mise à jour 29 nov. 2026)

Relevées en rédigeant les [specs d'architecture](../architecture/README.md). Les points réglés le sont ici ; les questions restantes sont **fermées** (oui/non ou un choix), chacune avec une recommandation.

### Réglés (29 nov., rien à trancher)

- **Brouillard.** Le résumé du brainstorm est aligné sur la recommandation détaillée du §2 : fausses brumes partout au lancement, dépôt MIT C17 en option au palier Steam/Deck seulement si la mesure montre de la marge. Les specs suivent cette lecture.
- **Persona du jeu.** La spec (v0.6.3) note que l'Apot du tamagotchi est **féminine (« elle »)**, cohérente avec la persona du jeu, et que c'est **la version enfant, pour tous les âges**. Le registre rude du compte X reste **hors du prompt du jeu**. `A-POT/docs/CORE.md` n'est **pas** modifié.
- **Documents moteur.** `pipeline-3d.md` §8 et §9, la spec §9 et §10 et `apot-first-10-minutes.md` §1.8 sont réécrits pour **Unity 6 + URP**. Unreal n'y figure plus que comme note historique.
- **Chemin du lore.** Le dépôt du film est `/home/box/apot/APOT---Wrong-Departure` (et non `/home/box/APOT---Wrong-Departure`).
- **Société natale et wallet (nuance de récit, pas une contradiction).** `CONTINUITY_RULES.md` n° 4 (« No borders, money or capital in the homeworld society »), `STORY_WORLD.md` et les dialogues du film parlent de la **société de la planète natale**. `CANON.md` C10 n'est que **PROPOSED**. Cela n'interdit pas un wallet dans le jeu. Apot vient d'un monde où l'on ne compte pas et **découvre l'argent sur Terre** : c'est une force de récit (« I don't do prices. »). Voir la [proposition de mission](../design/proposition-mission-capsule-infiltration.md) §6.

### Questions pour JD

1. **Hauteur d'Apot : 0,894 m ou 0,6 m ?** Le doc des 10 minutes §1.2 (JD, 23 nov.), la fiche `apot_body_v1.json` et le README du grenier donnent déjà **0,894 m** ; la spec §10.1 garde « environ 0,6 m [HYPOTHÈSE] ». **Recommandation : 0,894 m**, déjà utilisée pour l'échelle du grenier (Apot grimpe sur les meubles comme un petit enfant).
2. **Apot quitte-t-elle jamais le grenier ?** (a) Non : la « sortie nocturne » de la spec §7.10 se joue hors champ (trappe, clips), et la variante B de la mission de la capsule est écartée. (b) Oui, pour de rares scènes scriptées, ce qui lève la règle du 23 nov. **Recommandation : (a)**, conforme à la règle de JD et à la règle de production (pas de capsule ni d'agents en 3D).
3. **Porteur de la charge quand la capuche est baissée ?** Dans `apot_v9`, l'ECG n'existe que sur la capuche relevée. (a) Un ECG de secours sur la nuque de la capuche baissée. (b) Capuche relevée par défaut dans toutes les scènes de jeu. (c) Un autre porteur (geste, lumière) quand elle est baissée. **Recommandation : (a)**, pour que `hiding_in_hood` continue d'afficher la charge.
4. **Le dépôt `tamagotchi-app` reste-t-il privé tant qu'il contient des assets tiers ?** La licence Fab Standard interdit de redistribuer l'asset seul. **Recommandation : oui.** Il est déjà privé.
5. **Quelle version d'Unity figer au démarrage du projet ?** (a) 6.3 LTS (6000.3, 4 déc. 2025, deux ans de support). (b) La dernière LTS de la ligne 6 disponible **le jour de la création** du projet, ensuite figée (la documentation consultée le 29 nov. mentionne aussi 6000.7). **Recommandation : (b)**, déjà posée dans l'architecture 03 §0.
6. **« Pièces de la capsule » (Q37) : on la remplace par la mission d'infiltration, on la garde à part, ou on la coupe ?** **Recommandation : la remplacer** par la mission du module, pour ne pas avoir deux missions sur la même capsule.

---

*Prochaine mise à jour : après les choix de banques par JD et Bender, les questions du §11, et les décisions encore ouvertes du §10 (hébergement du proxy, points ouverts de la mission de la capsule, seuil Unity Personal, politiques crypto des boutiques).*
