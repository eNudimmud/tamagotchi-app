# Backlog de J1 · Tranche verticale (organisation, brouillon)

*29 nov. 2026 (Europe/Zurich), écrit par Apot pendant la [ligne de nuit](ligne-nuit-2026-11-29.md) (unité A4). Ce fichier **range** le contenu de J1 tel qu'il est écrit dans le [plan §3](plan-de-developpement.md) ; il **n'ajoute et ne retire aucun élément de design**. Le « Backlog reporté » du plan §3 reste **vide** : rien n'est reporté.*

**Abréviations des sources** : **spec** = [`apot-tamagotchi-design.md`](../design/apot-tamagotchi-design.md) ; **10 min** = [`apot-first-10-minutes.md`](../design/apot-first-10-minutes.md) ; **A01 à A04** = [specs d'architecture](../architecture/README.md) ; **grenier** = liasse de Bender, [`docs/design/grenier/`](../design/grenier/README.md).

**Statuts** : aujourd'hui, **rien de J1 n'est construit** (pas de projet Unity). Le statut dit donc où en est la **préparation** : *spec écrite* · *en cours* (quelqu'un y travaille) · *bloqué* (avec la raison) · *trou de spec* (question ouverte, voir la ligne de nuit, A5).

## 1. Éléments de J1 nommés au plan §3

| # | Élément (mots du plan §3) | Sources | Dépendances | Statut |
|---|---|---|---|---|
| J1-01 | Intro en clips | spec §2.1 ; 10 min §3.1 (clips C1 à C8), §4 scènes 1 à 6 ; A02 §7.1 (sous-titres) | **Clips** : C1 à C3 montés depuis le film et la vidéo X ; C4 à C8 à générer (10 min §3.1, §6) ; lecteur vidéo (10 min §6) | Spec écrite. Génération des clips : **dépense, go de JD** ; « Apot dans les clips » encore ouvert (10 min §7 question 2) |
| J1-02 | Arrivée par la trappe | 10 min §1.3, §1.5, §4 scène 6 (clip C8) et Partie B ; grenier (`ouvrants.md`, plan à 3 pièces) | **Grenier** : trappe et petit hall (étape en cours, puis « trappe et hall ») ; **clip** C8 | En cours côté grenier (Bender, après le salon) |
| J1-03 | Grenier de Bender en 3D | spec §2.1 (« Les lieux de vie ») ; 10 min §1, §2 ; grenier (plan, échelle, physique) ; A03 §6 (pipeline Blender vers Unity), §7 (essai de performance) | **Grenier** : correctif `v38_fix`, contacts, export FBX et glTF par pièce, cuisine, salle de bain (ligne de nuit, partie 1) ; navmesh et liens d'escalade (10 min §6) | **En cours** : étape en cours du plan (Bender) |
| J1-04 | Coin douillet | 10 min §4 scène 7, §5 (aménagement pour le confort d'Apot) | **Grenier** : coussin de sol, plaid, objets de la bande (correctif G3 en cours) | En cours côté grenier |
| J1-05 | Routines sans IA | spec §4.4 ; 10 min §1.6 ; A04 §3.4 (sélecteur de routines, couche 0), §3.6 (objets intelligents) | **Rig** `apot_v9` (clips de déplacement et d'idle) ; **grenier** (zones nommées, 10 min §1.5) | Spec écrite ; animations bloquées par le rig inachevé pour le visage, la capuche et les cordons (A04 §3.5, §9 étape 6) |
| J1-06 | Premiers soins | spec §4.5.2 ; 10 min §4 scène 8 ; A02 §3.1 ; A04 §5.2 (besoins) | **Clips** `apot_care_eat_once`, `apot_care_drink_once` (10 min §6) ; **grenier** (bol, verre, table, physique) | Spec écrite |
| J1-07 | Premier mot appris | spec §2.2, §5.1 ; 10 min §4 scènes 13 et 16 ; A04 §6.2 | **Clips** `apot_learn_confused_once`, `apot_learn_gotit_once` ; mémoire locale (A04 §6) | **Trou de spec** (A5, question 5) |
| J1-08 | Mission « Cache-toi des enquêteurs » | spec §4.5.1 ; A02 §3.3 ; A04 §2 (`Searchlight`, `FootstepsOnLanding`) | **Clips** générés des enquêteurs par les fenêtres (spec §4.5.1, règle de production) ; **grenier** (cachettes, fenêtres, trappe) ; **rig** (`apot_hood_hide_in_once`, capuche : rig inachevé) | **Trou de spec** (A5, question 1) |
| J1-09 | Récompense et première boîte à signal avec chances affichées | spec §4.7 ; 10 min §4 scènes 10 et 11 ; A02 §3.4, §4.1 (feuille « Les chances ») | **Serveur** (tirage côté serveur, 10 min scène 11) ; **clips** `apot_reward_box_open_once`, `apot_reward_rare_once`, `box_open_once` | **Trou de spec** (A5, question 3) |
| J1-10 | Sauvegarde | 10 min §4 scène 15 ; A04 §2 (`ApotSave`, JSON, migrations) ; A02 §4.1 | Couche explicite minimale (A02 §4) ; « passkey ou email » de la scène 15 contre « sans compte » de J1 | Spec écrite ; **trou de spec** (A5, question 6) |
| J1-11 | Contrainte : toujours scripté, sans compte ni paiement | plan §3 (J1) ; spec §2.1 (« tout est scripté sauf **un** moment de grand modèle ») ; 10 min §4 scène 14 | **Serveur** et LLM pour la scène 14 (A04 §4.1, §9 étape 7 : go de JD) | **Trou de spec** (A5, question 2) |

## 2. Compris dans « les 10 premières minutes jouables » (déjà au design, rangés ici, pas ajoutés)

Le plan §3 dit « Les **10 premières minutes** jouables ». Ces scènes du doc des 10 minutes en font partie sans être nommées une à une au §3 :

| # | Scène (10 min §4) | Sources | Dépendances | Statut |
|---|---|---|---|---|
| J1-12 | 7 · Exploration libre du grenier | 10 min §1.4, §1.7, §4 scène 7 ; A01 §8 (fenêtres, heure et météo) | **Grenier** ; **rig** (marche, escalade) ; météo réelle ou simulée (A01 §6) ; image I2 | Spec écrite |
| J1-13 | 9 · La pelote (activité) | 10 min §4 scène 9 | **Grenier** (lampes, recoins, physique) ; **clips** de recherche (10 min §4 scène 9) | Spec écrite |
| J1-14 | 12 · Coucou dans la photo d'Iris | 10 min §4 scène 12 | **Clips** `apot_coucou_wave_once`, `apot_hood_hide_in_once` (capuche : rig inachevé) | Spec écrite |
| J1-15 | 13 · Ton nom | 10 min §4 scène 13 ; spec §5.1 (fait sur le joueur) | Filtre du prénom ; mémoire locale (A04 §6) | Spec écrite |
| J1-16 | 14 · Le moment vivant | 10 min §4 scène 14 ; A04 §4 (couche 5, repli) | **Serveur** et grand modèle ; faux serveur possible avant (A04 §9 étape 2) | Spec écrite ; **trous de spec** (A5, questions 2 et 4) |
| J1-17 | 15 · Le journal | 10 min §4 scène 15 | Page 2D, autocollants | Spec écrite |
| J1-18 | 16 · Demain (crochet) | spec §2.1 ; 10 min §4 scène 16 ; A02 §3.7 (notifications) | Image I1 ; notification facultative | Spec écrite |

## 3. Critères de sortie de J1 (plan §3, et méthode §2 bis)

| # | Critère | Source | Dépendances |
|---|---|---|---|
| S1 | Une personne extérieure joue les 10 minutes sans aide | plan §3 | Tranche finie |
| S2 | 3 testeurs en silence, abandons notés | plan §3, §2 (consigne 7) ; 10 min §6 (mesures d'abandon par scène) | Choix des testeurs : JD (plan §4) |
| S3 | 30 min sans plantage | plan §3 | Build |
| S4 | Budget de performance atteint sur Steam Deck et un téléphone milieu de gamme [HYPOTHÈSE : 30 images/s] | plan §3 ; A03 §7 | Validation de performance : JD (plan §4) ; machine avec GPU éventuelle sur devis et go de JD |
| S5 | Build installable qui se lance sur la machine du testeur | plan §2 bis (M6) | Build par plateforme |

## 4. Qui porte quoi (plan §4, ligne J1)

- **Apot** : gameplay et dialogues scriptés, sauvegarde, séances de test, critères.
- **Bender** : grenier prêt pour Unity, trappe et hall, clips MVP du rig, navmesh, lumières, budget de performance.
- **JD** : validation de performance Unity (Deck et Fold), choix des testeurs, arbitrages.

## 5. Ce qui bloque J1 aujourd'hui (rappel, rien n'est décidé ici)

- L'étape en cours (l'étage du grenier, puis la vitrine J0) passe d'abord (plan §3, « Règle d'ordre »).
- Pas de projet Unity ; version à figer : plan §11, question 5 (JD).
- Rig `apot_v9` inachevé (plan §10, point 6).
- Trous de spec de la ligne de nuit (A5).
