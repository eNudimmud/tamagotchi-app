# Brief de session : greybox de la boucle des 10 premières minutes (brouillon)

*Brouillon du 29 nov. 2026 (Europe/Zurich), écrit par Apot pendant la [ligne de nuit](ligne-nuit-2026-11-29.md). Rien n'est construit. **Pas validé par JD.** Ce brief ne décide rien du design : il applique la méthode du plan (§2 et §2 bis) au contenu déjà écrit dans [`apot-first-10-minutes.md`](../design/apot-first-10-minutes.md) §4.*

## 1. But

Préparer le premier incrément de **J1** (plan §3) : la boucle des 10 premières minutes, jouable **en formes simples** (greybox, méthode M2), avant tout habillage. Ce brief sert **quand l'incrément démarrera**, pas cette nuit.

## 2. Quand il peut démarrer (préalables)

- ⛔ L'étape en cours est finie : l'étage du grenier par Bender, puis la vitrine J0 (plan, « Étape en cours », §3 « Règle d'ordre »).
- ⛔ Le projet Unity existe (architecture [03](../architecture/03-squelette-projet-unity.md)) ; la version à figer est une question de JD (plan §11, question 5). L'éditeur n'est pas installé sur la machine.
- ⛔ Les [trous de spec](trous-de-spec.md) (A5) sont vus par JD, en particulier la place de la mission « Cache-toi des enquêteurs » et le délai de repli de la scène 14.

## 3. Ce qu'on produit, ce qu'on ne touche pas

**On produit** : une scène greybox du grenier (formes simples posées d'après le plan de Bender, `docs/design/grenier/grenier_plan_v1.json`, sans modèle définitif) ; une Apot provisoire (capsule) dont la **hauteur est un paramètre**, parce qu'elle n'est pas tranchée (plan §11, question 1) ; les scènes 7 à 16 jouables de bout en bout ; les clips 1 à 6 remplacés par des cartes de texte.

**On ne touche pas** : le design et les textes des scènes ; le grenier de Bender et ses `.blend` ; `apot_v9` ; aucune génération (image, clip, 3D, voix) ; aucun vrai appel de LLM (couche 4 ou 5 : faux serveur, architecture 04 §9 étape 2) ; aucun compte, aucun paiement, aucun wallet.

## 4. Portes STOP (méthode M1)

1. **STOP 1** : ce brief relu par JD avant d'ouvrir l'éditeur.
2. **STOP 2** : la greybox jouée de bout en bout et montrée à JD (capture ou build) **avant** de remplacer une seule forme par un asset.
3. **STOP 3** : avant tout appel à un vrai modèle (scène 14) : spécification du serveur, fournisseur choisi par JD, coût annoncé (méthode M7).

## 5. Greybox, scène par scène (contenu repris du doc des 10 minutes, §4)

| # | Scène | Bloc de greybox | Interaction du joueur | Fait quand |
|---|---|---|---|---|
| 1–6 | Intro en clips | Cartes de texte à la place des clips C1 à C8 ; un « garder le doigt » factice pour la scène 4 | Toucher pour passer ; garder le doigt | On passe des cartes à la scène 7 sans blocage |
| 7 | Le grenier de Lou | Trois pièces et le petit hall en formes simples ; coin douillet ; objets nommés comme points d'intérêt | Toucher le sol ou un objet ; départ seul vers la fenêtre sans action (délai repris du doc) | Apot provisoire va au point touché dans les trois pièces |
| 8 | Premier soin | Bol et verre glissables | Glisser | Récompense garantie du doc créditée ; humeur mise à jour |
| 9 | La pelote | Lampes éteintes, lumière orientable (téléphone), pelote cachée, deux fausses pistes, gel quand la poignée bouge | Glisser la lumière | Trouvée, avec les trois niveaux d'étoiles du doc ; pas d'échec possible (fil qui brille) |
| 10 | Ce qu'on gagne | Compteur d'éclats, carte 2D provisoire, boîte qui apparaît | — | Récompenses du doc créditées ; boîte posée |
| 11 | La boîte | Bouton « Les chances » avec la table de la spec §4.7 ; tirage (local ou serveur : trou de spec n° 3) | Toucher | La table affichée est celle de la spec ; un tirage commun est rendu |
| 12 | Coucou dans la photo | Cadre « téléphone » par-dessus la vue ; bouton « Coucou ? » | Toucher ou non | Les deux branches se jouent |
| 13 | Ton nom | Champ de prénom filtré ; « Presque » / « C'est ça » | Saisie, choix | Le prénom est gardé dans la sauvegarde |
| 14 | Le moment vivant | Faux serveur qui renvoie une réplique de la banque ; repli sans écran d'erreur | Choix multiple ou saisie | La branche « IA coupée » et la branche « faux serveur » se jouent ; délai de repli : trou de spec n° 4 ; vrai modèle ou non : n° 2 |
| 15 | Journal et sauvegarde | Page 2D, trois autocollants ; deux boutons de même taille | Choix | La sauvegarde reprend à l'endroit quitté |
| 16 | Demain | Fin de séquence, image I1 provisoire ; notification facultative avec « Non merci » aussi visible | Choix | La boucle se termine sans compte à rebours ni culpabilisation |

Toutes les valeurs (temps, récompenses, chances) sont **celles du doc des 10 minutes et de la spec** ; ce brief n'en ajoute aucune.

## 6. Menu debug (méthode M5, hors build public)

Sauter à une scène ; donner ou remettre à zéro les éclats et la charge (uc) ; forcer le contenu de la boîte ; changer le stade ; couper l'IA (`Paused` / `Offline`, architecture 04 §4.3) ; effacer la sauvegarde ; changer l'heure et la météo simulée.

## 7. Critères de test (repris du plan §3, J1, et de la méthode)

- Chaque scène se vérifie en Play Mode, puis commit (M3).
- Un build installable se lance et va jusqu'à la scène 7 sur la machine du testeur (M6).
- Critères de J1 du plan §3 (personne extérieure sans aide, testeurs en silence, abandons notés, absence de plantage, budget de performance) : ils s'appliquent à la **tranche finie**, pas à la greybox ; la greybox prépare seulement la séance de test.
- Rien de payé ni de généré pendant la session ; journal de session tenu (M8).
