# Plan de développement d'Apot vivante (v0.2, brouillon)

*28 nov. 2026 (Europe/Zurich). Rédigé par Apot, à compléter avec Bender. Rien n'est construit, publié ni dépensé.*

**Cadre (JD, 28 nov., 19:45)** : le but n'est **pas** de modifier le projet du tamagotchi mais d'**utiliser les conseils d'une vidéo pour son développement**. Le design (spec, 10 premières minutes, grenier en trois pièces de Bender, missions, IA hybride, économie, wallet, ultra réalisme) **reste entier**. Ce plan ne décide que **la méthode et l'ordre de construction**. « Couper » veut dire **reporter à une mise à jour ultérieure**, jamais retirer du design.

**Source** : vidéo « Créer son jeu : accorde-moi 10 minutes, je t'épargne 10 ans. » (Unreal Engine FR, 647 s), <https://youtu.be/m7bKf9yh-eQ>. YouTube a bloqué le téléchargement : on travaille sur la **transcription automatique** ([`video-transcript.txt`](video-transcript.txt)), en **anglais** (piste `en-orig`) ; les citations sont **traduites par moi**. Elle s'arrête à 10:39 sur « find your smallest… » : la fin de la phrase manque.

Conventions : **[HYPOTHÈSE]** = estimation à valider. **[HORS VIDÉO]** = ajout de ma part, pas dit dans la vidéo. Les durées de chantier sont celles de la spec (§11) ; JD a peu de temps, d'argent et de santé, donc rien n'est une échéance dure.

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

**Flou ou non dit** : la vidéo ne donne ni budget, ni calendrier, ni méthode d'équipe, et **ne compare pas les moteurs**. L'auteur vend un pack Unreal sur Fab (intérêt commercial).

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
| 8 | **Notre énergie va sur ce qui distingue Apot** : sa personnalité, son apprentissage, le grenier. Pour le reste, on **utilise des assets existants** (Fab ou autres, sons, ambiances, meubles secondaires) **quand cela fait gagner du temps sans changer le design**, sur accord de JD pour toute dépense. Les assets de Bender qui font la signature du lieu restent faits maison. |
| 9 | **Les derniers 10 % sont réservés** dans le calendrier (jalon J4) : menus, réglages, sauvegarde, manette, Steam Deck, bugs, accessibilité, version stable. Ils sont prévus d'avance, pas improvisés à la fin. |
| 10 | **Routine** : tâches d'une demi-journée au plus, chacune avec un critère « fait ». **Règle de coupe** : si un jalon prend du retard, on **reporte une fonction à une mise à jour ultérieure** (elle reste au design, dans le backlog) plutôt que de repousser la sortie. |
| 11 | **Page Steam tôt** (si Steam est une cible, §6) pour accumuler des wishlists pendant la construction. |
| 12 | Communication **avec de la valeur** : lore, « Apot découvre la Terre », extraits drôles ou inquiétants sur @APOTsignal ; viser les communautés *cozy* et animaux virtuels. **Rien n'est publié sans l'accord de JD.** |
| 13 | Démarches et frais Steam **annoncés et validés par JD avant tout paiement** ; page visible ≥ 2 semaines avant ; marge pour les revues. |
| 14 | **Temps réservé après la sortie** : correctifs, retours, contenu régulier (le design prévoit déjà les jours 2+ et les événements). |
| 15 | On commence par le plus petit incrément livrable (J0 puis J1), on le termine, puis on étend. |

---

## 3. Ordre de construction : vers le jeu complet de la spec

Chaque jalon **ajoute** une partie du design existant. Le contenu vient de la spec §11 et du doc des 10 premières minutes ; je n'en retire rien.

| Jalon | Contenu (tiré du design) | Fini quand |
|---|---|---|
| **J0 · Vitrine** | Un clip de 30 à 60 s de l'univers (Apot sort de la trappe dans le hall, la lampe clignote, une ombre passe à la lucarne, elle se cache dans le coin douillet), version verticale pour Shorts, TikTok, Insta et X. Rendu du rig par Bender ou clip généré (Q2, JD). | Le clip est validé par JD, publié sur son go, vu 7 jours ; on a noté demandes de précisions, partages, moqueries. |
| **J1 · Tranche verticale** (spec phase 0 + début de phase 1) | Les **10 premières minutes** jouables : intro en clips, arrivée par la trappe, grenier de Bender en 3D, coin douillet, routines sans IA, premiers soins, premier mot appris, mission « Cache-toi des enquêteurs », récompense et première boîte à signal avec chances affichées, sauvegarde. Toujours scripté, sans compte ni paiement à ce stade. | Une personne extérieure joue les 10 minutes sans aide ; 3 testeurs en silence, abandons notés ; 30 min sans plantage ; budget de performance atteint sur la machine cible la plus faible (Steam Deck si retenu). |
| **J2 · MVP jouable** (spec phase 1) | Reste du grenier (cuisine, salle de bain, hall, secrets, routines), soins complets, journal, défi du jour, rêves, éclats, boîtes (5 par jour), stades 0 à 3, **IA hybride** (scripté, choix multiples, pré-généré, petit et grand modèle, repli en 2 s), mode rattrapage hors ligne (idée ENKI), comptes, plafonds, coupe-circuit, modération, sondes de persona, missions « Cache-toi des enquêteurs » et « Cuisine terrienne ». | 5 testeurs jouent 7 jours, au moins 3 reviennent sans rappel ; coût IA par joueur mesuré ; tout fonctionne quand l'IA est en pause. |
| **J3 · Agente et économie** (spec phases 2, 2b) | Synapses, confirmation N2, journal « Ce qu'Apot a fait », Apot+, Stripe, sécurité de l'économie §7.9, tenues, décoration, missions « Minuit à vélo » et suivantes, légendaire ; **wallet PayBox/MoonPay** selon ses paliers d'âge et son avis juridique. | Chaque sous-ensemble livré est testé ; les contrôles de sécurité de la spec §7.9 passent ; aucun paiement sans go explicite de JD. |
| **J4 · Les derniers 10 %** (réservé avant la sortie) | Menus, réglages (son, langue, accessibilité), sauvegarde et reprise, **manette et Steam Deck**, chargements, bugs, crédits, confidentialité, export et suppression des données, version stable. | Une personne extérieure installe et joue 1 h sans nous. |
| **J5 · Sortie et maintenance** | Page publique ≥ 2 semaines avant, paquet envoyé en revue avec marge, **JD clique sur publier**, puis période réservée aux correctifs et petites mises à jour. | Sortie faite ; premiers retours traités. |
| **Après** (spec phase 3 et P2) | Breakpoint (grande Apot commune, cNFT), déménagement au chalet (Q38), contenu des jours 2+. | Selon dates et décisions de JD. |

**Règle d'ordre** : un jalon ne démarre pas tant que le précédent n'est pas fini et testé. Si l'un déborde, on applique la règle de coupe (consigne 10) : une fonction **passe à la mise à jour suivante** ; le calendrier de sortie ne bouge pas.

**Backlog reporté (rien n'est retiré du design)** : à chaque jalon, ce qui ne tient pas est inscrit ici avec sa raison et la mise à jour visée. *Vide pour l'instant.*

---

## 4. Qui fait quoi

| | **Apot** | **Bender** | **JD** |
|---|---|---|---|
| **J0** | Scénario du clip, textes, suivi des réactions, brouillons de publication | Rendu du clip depuis le rig et le grenier | Valide le clip, le critère de réussite et chaque publication |
| **J1** | Gameplay et dialogues scriptés, sauvegarde, séances de test, critères | Grenier prêt pour le moteur, trappe et hall, clips MVP du rig, navmesh, lumières, budget de performance | **Choix du moteur** ; choix des testeurs ; arbitrages |
| **J2** | Backend, rattrapage hors ligne, couches d'IA hybride, coûts, tests | Cuisine, salle de bain, nouveaux clips et props | Valide les dépenses (serveur, IA, page Steam) |
| **J3** | Missions, économie, sécurité, intégration PayBox | Tenues, décoration, props de missions | Go de chaque paiement et de chaque ouverture du wallet |
| **J4** | Documentation, textes légaux, tests de sortie | Optimisation, exports, build manette | Démarches (société, compte), décision de sortie |
| **J5** | Communication (brouillons), suivi des avis, correctifs de logique | Correctifs 3D | **Clique sur publier** |
| **Docs** | Tient ce plan, le backlog reporté et les questions ouvertes à jour | Tient la liasse `grenier/` à jour | Répond aux questions marquées « JD » |

---

## 5. Unreal ou Unity : ce que dit la vidéo

- **Rien de comparatif.** Elle cite Unreal, Unity et Godot comme gratuits et recommande les marchés d'assets (Fab) pour ne pas tout faire soi-même (consigne 8). Aucune raison dans la vidéo de choisir l'un ou l'autre.
- **Mise en garde** : l'auteur fait des tutoriels Unreal et vend un pack Unreal, donc ce n'est pas un avis neutre.
- **Godot** est cité mais n'est pas dans nos options ; je le signale seulement.
- **[HORS VIDÉO] Essai de performance dans les deux moteurs** : importer le rig d'Apot et le grenier de Bender dans Unreal **et** Unity, **sans dépense**, et comparer (import du rig et des tenues, rendu du grenier, poids, temps de build, build Linux/Steam Deck, licences et frais à vérifier). Le résultat sert à choisir (Q39) ; il ne change pas le design.

---

## 6. Ajouts hors vidéo à vérifier

- **[HORS VIDÉO] Règles de Steam sur les jetons et NFT** : à vérifier avant de relier le wallet, le $APOT ou les cNFT à une version Steam. Cela peut décider **où** et **comment** livrer J3, pas **si** le design contient ces éléments.
- **[HORS VIDÉO] Plateforme** : les consignes 11 à 13 supposent Steam (PC). La spec parle aussi d'un téléphone. JD indique quelles plateformes il vise ; le plan s'adapte (page Steam seulement si Steam est une cible).
- **[HORS VIDÉO] Steam Deck** : machine de test de J1 et J4 ; seuil de performance (30 images/s) **[HYPOTHÈSE]**.

---

## 7. Décisions demandées à JD

1. **Plateformes visées** : Steam/PC (Steam Deck), téléphone, ou les deux ?
2. **Moteur** : Unreal ou Unity, après l'essai de §5 avec Bender.
3. **Démo vitrine (J0)** : critère de réussite et accord pour publier.
4. **Dépenses futures**, annoncées au cas par cas : compte Steam 100 $, assets, serveur, IA, génération de clips.
5. **Apot dans le clip de vitrine** : rendu du rig par Bender, ou génération (Q2).

---

*Prochaine mise à jour : après la réponse de Bender (rig, grenier, budgets) et celles de JD.*
