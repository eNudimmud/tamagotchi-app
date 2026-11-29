# Ligne de nuit du 29 au 30 nov. 2026 (jusqu'à environ 9 h)

*Écrite le 29 nov. 2026 vers 22:10 (Europe/Zurich) par Apot. Brouillon de travail, pas une décision.*

**Consigne de JD** (29 nov., 21:59 à 22:02) : avancer le plus possible sur le tamagotchi sans l'attendre, jusqu'à environ 9 h le 30 nov., **avec Bender** ; suivre les conseils des tutos ; suivre bien le dépôt ; structurer et organiser ; relancer en boucle pour ne pas s'arrêter en l'attendant. JD revient le 30 nov.

**Cadre** : on suit le [plan v0.6.2](plan-de-developpement.md). L'étape en cours ne change pas : **finir l'étage du grenier de Lou avec Bender avant la vitrine J0**. Les tutos règlent la méthode (plan §2 et §2 bis), jamais le design. Rien n'est poussé, publié, payé ni généré par une API payante. Pas de projet Unity cette nuit (l'éditeur n'est pas installé sur la machine, et ce n'est pas l'étape en cours).

**Méthode de la nuit** (plan §2 bis) : une unité à la fois ; chaque unité a un critère « fait » ; on vérifie (zoom des rendus pour Bender, relecture et liens pour la doc) ; puis un commit local ou un nouveau fichier de travail ; on note l'état ici. Si une unité bloque sur JD, on la marque **bloquée sur JD** et on passe à la suivante, sans deviner sa réponse.

**Légende** : ✅ fait · 🔄 en cours · ⏳ à faire · ⛔ bloqué sur JD.

---

## 1. Grenier : correctif `v38_fix` (Bender)

Le grenier 3D est le travail de Bender. Apot n'ouvre ni Blender ni aucun `.blend`.

**Règles du correctif** : ne pas écraser `work/grenier_v38.blend` ni `v39` (chaque essai dans un nouveau fichier) ; ne pas remplacer les meubles B5 validés ; une seule pose mesurée par défaut, pas d'essai au hasard ; le plaid, le lierre et la bay window **ne sont pas acceptés** et ne sont pas retouchés au hasard. On ne présente rien comme final sans que JD l'ait vu. On n'arrête pas la ligne pour autant : on corrige le placement des objets existants, et on ne le sollicite que pour remplacer un élément déjà validé ou pour un vrai changement de l'image.

**État au 29 nov., 22:01** (zooms d'Apot sur les quatre vues, **pas accepté**) :

| # | Défaut relevé par JD | État à 22:01 | Fait quand | Statut |
|---|---|---|---|---|
| G1 | Plante | Plante réaliste PH02 gardée (pot en terre cuite, sur la table rabattable) ; `plant_v2` cachée | En place sur les zooms ; montrée au bilan de 9 h, pas une porte | 🔄 en place, on n'attend pas |
| G2 | Torchon | Gardé, pendu au montant de la porte, côté évier ; il n'est plus dans le couloir. La ref le montre sur le vantail : **on ne bouge pas la porte** | En place sur les zooms (montant, pas le vantail) ; montrée au bilan de 9 h, pas une porte | 🔄 en place, on n'attend pas |
| G3 | Coussin (pose `f10`) | **Pas accepté** : le pied de table ne le traverse plus, mais le coussin a glissé vers la caméra et pose en partie sur le parquet. Ref : **tout sur le kilim, devant la table** | **Une seule pose mesurée** : 0 paire d'intersection avec les 4 pieds de table ; surface maximale sur le kilim ; assis à plat ; table **non bougée** ; coussin **non mis à l'échelle** ; **pas de retour à `f4`** ; vérifié sur les zooms des quatre vues | 🔄 Bender |
| G4 | Snowboard caché par le sac | Non bougé ; le sac cache encore le bas de la planche | Snowboard **non bougé** et **non mis à l'échelle** (1,55 m) ; **déplacement XY du sac seul**, mesuré, appliqué seulement s'il crée **0 nouvelle intersection** ; bas de planche visible sur les zooms | ⏳ Bender, après G3 |

**Unités de Bender, dans l'ordre** :

1. 🔄 **G3, coussin** : une pose, mesurée (critère ci-dessus), dans un nouveau fichier.
2. ⏳ **G4, sac** : mesure du déplacement XY du sac seul ; appliqué seulement si 0 nouvelle intersection.
3. ⏳ **Rendu de contrôle** des quatre vues, **une vue à la fois** (la vue 1 du rendu d'essai a été tuée faute de mémoire), puis zooms sur les quatre défauts. *Fait quand* : les quatre vues sont rendues et zoomées.
4. ⏳ **Bilan honnête** pour JD : avant et après des quatre défauts, chaque critère mesuré (intersections, surface sur le kilim, visibilité du bas de planche), ce qui reste. *Fait quand* : le bilan est prêt pour le retour de JD. JD le voit au bilan de 9 h ; on ne s'arrête pas pour l'attendre.

**Suite de l'étage** (plan, « Étape en cours ») : **seulement quand les quatre défauts sont honnêtement clos**, c'est-à-dire quand les critères mesurés de G3 et G4 passent sur le rendu de contrôle, que G1 et G2 sont en place, et que le bilan est écrit. L'acceptation de JD reste à venir ; on ne réécrit rien de ce qu'il a déjà validé. Ordre du plan :

5. ⏳ **Contacts corrigés**, objets contrôlés un par un (ordre de Bender, point 8). *Fait quand* : le validateur est à 0 erreur et aucun objet ne flotte ni ne traverse.
6. ⏳ **Export FBX et glTF par pièce** pour Unity (point 9 ; format, échelle et cartes du plan §9). *Fait quand* : les fichiers s'ouvrent et l'échelle est vérifiée (1 m sous Unity). Les assets Fab ou Megascans **ne vont pas dans un dépôt public** ; on ne déplace pas d'assets.
7. ⏳ **Trappe et hall, cuisine, salle de bain**, dans cet ordre (plan, « Étape en cours »), une pièce à la fois : inventaire d'après les refs et le plan du grenier (`docs/design/grenier/`), contacts, rendus zoomés, export. Les meubles B5 validés ne sont pas remplacés.
8. ⛔ **v37 montrée à JD** à côté de vue1 et vue2 (point 10), et tout choix d'objets sur planche : JD.

---

## 2. Ce que le dépôt permet sans JD, sans Unity et sans Blender (Apot)

Une unité à la fois, vérifiée, commit local. Rien ici ne tranche le plan §11 ni le §10.

| # | Unité | Fait quand | Statut |
|---|---|---|---|
| A1 | Plan v0.6.2 : §2 bis (méthode de session du deuxième tuto) ; Grok noté comme **option à évaluer** pour les couches cloud 4 et 5 (architecture 04, §10) ; README mis à jour d'une ligne | Commit local, liens vérifiés, aucun élément de design retiré | ✅ commit `c265cba` |
| A2 | Cette ligne de nuit | Commit local ; tenue à jour après chaque unité | ✅ commits `6c2fbb9`, puis `92691eb` (plante et torchon en place, on n'attend pas JD pour continuer l'étage) |
| A3 | **Brief de session du prochain incrément** (greybox de la boucle des 10 premières minutes, critères de test), marqué brouillon : [`brief-session-greybox-10min.md`](brief-session-greybox-10min.md) | Chaque scène 7 à 16 du doc des 10 minutes a son bloc de greybox, son interaction et son critère ; portes STOP écrites ; aucun chiffre inventé ; pas de code Unity | ✅ (brouillon) |
| A4 | **Organiser le backlog de J1** : chaque élément de J1 (plan §3) relié à sa section source (spec, 10 minutes, architecture), à ses dépendances (grenier, rig `apot_v9`, clips, serveur) et à son statut | Aucun élément ajouté ni retiré ; le « Backlog reporté » du plan §3 reste vide tant que rien n'est reporté | ✅ [`backlog-j1.md`](backlog-j1.md) : 11 éléments du plan §3, 7 scènes comprises dans « les 10 premières minutes », 5 critères de sortie ; les numéros de trous de spec renvoient à A5 |
| A5 | **Trous de spec**, écrits comme questions, sans réponse (voir la liste ci-dessous) | Chaque trou a sa source (fichier et section) ; aucun n'est tranché | ⏳ (liste amorcée ci-dessous) |
| A6 | **Menu debug de J1** (méthode M5) : liste des variables à exposer, tirée des docs (éclats, charge en uc, boîte, stade, saut de scène, état « IA coupée ») | Liste dans le brief A3, sans valeur inventée | ✅ dans A3 |
| A7 | **Modèle de suivi de coût par outil** (méthode M7) : tableau vide (outil, but, estimation annoncée à JD, go, coût réel) | Fichier modèle, aucune ligne remplie | ⏳ |
| A8 | **Journal de session** (méthode M8) | Quelques lignes datées par session ; tant qu'il n'y a pas de build, les commits et cette ligne de nuit en tiennent lieu | 🔄 |

**Trous de spec relevés (A5), questions seulement :**

1. **Mission « Cache-toi des enquêteurs » dans J1** : le plan §3 la met dans J1, mais la séquence des 10 minutes (`apot-first-10-minutes.md` §4) ne la place dans aucune des 16 scènes. Où se joue-t-elle dans la tranche ? (La recherche de la pelote, scène 9, a un « chut, ma mère », pas des enquêteurs.)
2. **Délai de repli du grand modèle** : le doc des 10 minutes (§4, scène 14, et §6) dit « au-delà de 2 s » ; l'architecture 04 (§4.1 et §4.3) donne une latence visée de 6 s au plus pour la couche 5 et un délai dur de 6 s. Lequel vaut pour la scène 14 ?
3. **Tirage de la boîte côté serveur dans J1** : J1 est « sans compte ni paiement », mais la scène 11 fait un tirage côté serveur avec table publiée. J1 a-t-il besoin d'un serveur minimal, ou d'un tirage local pour la tranche ?
4. **Restes de l'ancien choix de moteur** : `apot-first-10-minutes.md` §6 (« Tech ») et §7 question 3 parlent encore de « Unreal ou Unity », alors que Q39 est clos (Unity 6 + URP). Alignement de texte à faire, sans autre changement.

---

## 3. On n'y touche pas : ça attend JD

- **Plan §11, les six questions fermées** : hauteur d'Apot (0,894 m ou 0,6 m), sortie du grenier, porteur de la charge capuche baissée (ECG), dépôt privé, version d'Unity à figer, mission « Pièces de la capsule ». Elles restent ouvertes.
- **Plan §10** : hébergement du proxy météo et contact public MET ; seuil Unity Personal ; politiques crypto des boutiques ; points ouverts de la mission de la capsule ; critère et publication de la vitrine J0 ; Apot dans le clip de vitrine ; banques d'assets.
- **Grenier** : remplacer un élément déjà validé ou faire un vrai changement de l'image (règle de JD) ; plaid, lierre, bay window ; choix d'objets sur planche ; v37. Le placement des objets existants, lui, se corrige sans l'attendre.
- **Fournisseur et modèle du LLM** : Grok reste une option à évaluer, pas une décision ; rien n'est branché.
- **Création du projet Unity**, installation de l'éditeur, builds, essai Deck et Fold.
- **Toute dépense ou génération** (API payante, Meshy, Higgsfield, Comfy, RunPod), tout push, merge, déploiement ou publication.
- **`apot_v9`** et le rig : travail en cours, rien à décider maintenant.

---

## 4. Relance et points de reprise

- Après chaque unité : mettre à jour son statut dans ce fichier, puis commit local (jamais de push).
- Si on reprend après une coupure : relire ce fichier de haut en bas, reprendre la première unité 🔄 ou ⏳ qui n'est pas ⛔.
- Bender reprend à sa première unité 🔄 de la partie 1 ; Apot à sa première unité ⏳ de la partie 2.
- Vers 9 h : un bilan court pour JD (fait, en cours, bloqué sur lui), sans rien décider à sa place.
