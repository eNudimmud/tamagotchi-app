# Héritage du projet ENKI pour le tamagotchi Apot

> Statut : **décisions de JD du 28 nov. 2026 (19:18) intégrées** : la charte ECOS/ENKI **ne s'applique pas à APOT** (voir §3) ; on en garde les bonnes idées.
> Contexte : ce dépôt (`eNudimmud/tamagotchi-app`) est l'ancien tamagotchi **E\*NKI** (app Flutter + backend Python « stdlib »). JD a décidé (28 nov.) de s'en servir pour le tamagotchi **Apot**, « en gardant les meilleures idées ». Les specs Apot sont dans `docs/design/` ; le code ENKI reste intact dans l'historique git.
> Méthode : j'ai parcouru les 34 fichiers suivis (aucune image) : docs et README lus en entier, code lu par structure et par les parties citées (moteur, serveur, modèles, écrans), et rejoué les tests du backend (`python3 moteur.py --selftest` : tout passe ; `python3 tests/test_server.py` : 11 tests OK). Chaque constat cite un fichier. Ce qui n'est **pas** dans le code est dit tel quel.
> Notation des specs Apot : « design § » = `docs/design/apot-tamagotchi-design.md` ; « 10 min § » = `docs/design/apot-first-10-minutes.md`.

## 1. Ce que contient le dépôt (état réel)

| Zone | Contenu | Taille / état |
|---|---|---|
| `app/lib/` | App Flutter (Material 3, `provider`) : 5 onglets Compagnon, Parler, Jardin, Codex, Réglages (`main.dart`) ; lapin dessiné en vectoriel par `CustomPainter` (`rabbit_painter.dart`) ; appels REST (`api_service.dart`) ; modèles (`models.dart`) | ~1 540 lignes Dart, build APK debug par CI uniquement |
| `backend/server.py` | Serveur HTTP stdlib (`http.server`), jeton local `X-Enki-Token`, verrou d'écriture unique, état en JSON (`enki_state.json`), journal d'événements `enki_events.jsonl` | 647 lignes |
| `backend/moteur.py` | « Esprit » v0.4 : émotions, besoins, mémoire à provenance, promesses, registre d'outils N0–N4, confirmations par hash, modes système, audit append-only, rattrapage hors-ligne | 1 078 lignes, 20 tests intégrés |
| `backend/tests/test_server.py` | 11 tests d'intégration HTTP (vrai serveur, vrai disque) | OK |
| `docs/` | Product doc et schéma technique (juillet 2026), contrat d'API, pacte ECOS↔SÈVE, et `docs/foundation/` (Constitution ECOS, contraintes système, anti-features) ; `ECOS_MASTER_ARCHITECTURE.md` (2 346 lignes) regroupe ces documents plus des documents d'architecture ECOS | 5 fichiers + 3 dans `foundation/` |
| `.github/workflows/` | `backend-tests.yml` (rejoue les tests à chaque push), `build-apk.yml` (Flutter 3.24.5, APK debug) | 2 fichiers |
| `scripts/` | 4 scripts d'envoi/récupération d'APK sur GitHub Releases | liés à une machine précise (voir §4) |

**Ce qui n'existe pas dans le code** (utile pour ne pas surestimer l'héritage) :
- **Pas de notifications.** Aucun code de notification push ou locale. Le mot « notifications » n'apparaît que dans un commentaire de `settings_screen.dart` (« nom du compagnon, pronoms, notifications, theme ») et dans `docs/foundation/ANTI_FEATURES.md` (« notifications manipulatrices » interdites). Rien à réutiliser côté code.
- **Pas de LLM branché.** `moteur.py` contient une classe `Bouche`, « mock déterministe du CognitionProvider », dont le docstring dit « En production : même interface, LLM local ou cloud » (l. 642-644). Aucun appel à un fournisseur de modèle dans `moteur.py` ni `server.py`.
- **Pas de paiement actif.** `POST /iap/verify` répond 403 `iap_disabled_in_mvp` (`server.py`). `iap_service.dart` ne fait que « récolter » des carottes gratuites. Le modèle économique du product doc (achats in-app → achat de $ENKI → burn) n'est **pas implémenté**.
- **Pas de multi-utilisateur réel côté app** : `companion_provider.dart` fixe `_userId = 'demo-user'`.
- **`docs/design/` n'a pas d'équivalent** : la spec Apot cite comme sources `TAMAGOTCHI_IA_PRODUCTDOC.md`, `TAMAGOTCHI_IA_TECHSCHEMA.md` et `Brief_Tamagotchi.md` ; les deux premiers sont ici, `Brief_Tamagotchi.md` n'est **pas** dans ce dépôt.

## 2. Meilleures idées à garder

Classées par valeur pour Apot. « Reprendre » = reprendre le principe et les tests ; le code Python ne sera pas porté tel quel (la spec Apot vise une API TypeScript, design §9).

| # | Idée ENKI | Où (fichier) | Correspondance Apot | Action proposée |
|---|---|---|---|---|
| 1 | **« Le LLM propose, le runtime dispose »** : pipeline `/talk` → carte de permission → `/confirm` → exécution → vérification sémantique → audit. Rien n'est écrit tant que le joueur n'a pas confirmé | `moteur.py` (`Registre.invoquer`, `carte_permission`), `server.py` (`Esprit.talk`/`confirm`), `tests/test_server.py` (tests 05-08) | Identique dans la spec : design §6.1 (« le LLM propose, le runtime dispose »), §6.2 (N0–N4), §9 | **Reprendre** comme référence exécutable du moteur de règles ; transformer les 11 tests HTTP et les invariants C1-C9 en tests du futur serveur TypeScript |
| 2 | **Confirmation à usage unique liée au hash des paramètres** (expire en 600 s par défaut) | `moteur.py` (`hash_params`, `creer_confirmation`, `confirmation_valide`) ; test 07 « usage unique » | design §6.2 : N2 « à chaque action, aperçu exact + bouton », N3 « confirmation forte, délai 5 s, signature du joueur » | **Reprendre** pour N2/N3 : l'aperçu montré est exactement ce qui est exécuté |
| 3 | **Niveaux N0–N4 avec N4 interdit par construction** | `moteur.py` (`NIVEAUX`) ; product doc §10 | design §3 et §6.2 : mêmes cinq niveaux, N4 « aucun chemin de code » | **Reprendre tel quel** (la spec Apot l'a déjà). Attention au sens de N3, voir §3 point 5 |
| 4 | **Disjoncteur** : 3 échecs vérifiés → autonomie réduite d'un cran | `moteur.py` (`progresser`) ; product doc §4.4 | design §4.3 : « 3 actions refusées ou échouées sur une synapse → la synapse redescend d'un cran, visiblement » | **Reprendre** |
| 5 | **Rattrapage hors-ligne déterministe** : à l'ouverture, on rejoue le temps écoulé (plafonné à 7 jours), avec repos, maturation et un rêve par nuit, « jamais de reproche » | `moteur.py` (`avancer`, `Memoire.consolider`) ; `server.py` (`Esprit.rattraper`) | design §4.6 (rêves quand l'IA est en pause, ou chaque nuit), §4.4 (vivante sans coût LLM), §7.10 (IA hybride) | **Reprendre** : c'est la meilleure réponse à « Apot ne doit jamais sembler absente » sans appel LLM permanent |
| 6 | **Mémoire à provenance et statuts épistémiques** (10 statuts : observé, rapporté, inféré, imaginé, rêvé, corrigé…), correction qui crée une trace liée à l'ancienne | `moteur.py` (`EPISTEMIQUES`, `SOURCE_TYPES`, `Memoire.corriger`) ; Constitution art. 5-6 | design §5.2 (« comment elle se trompe et se souvient »), §5.3 (contrôle par le joueur) | **Reprendre** le modèle de données (provenance obligatoire) pour la mémoire Postgres/pgvector de la spec |
| 7 | **Modes système honnêtes** : `NORMAL`, `NO_LLM`, `READ_ONLY`, `NO_EXTERNAL_TOOLS`, `MEMORY_LIMITED`, `WORLD_PAUSED`, `SAFE_IDLE` ; en panne, on le dit | `moteur.py` (`MODES_SYSTEME`, test C9) ; Constitution art. 23 | design §7.7 : coupe-circuit budgétaire, « pause des conversations IA gratuites à 100 % » ; synapses « qui dorment » | **Reprendre** : `NO_LLM` = pause budgétaire ; `READ_ONLY` = mode sûr pour les synapses |
| 8 | **Audit append-only et événements typés** (`DomainEvent`, `schemaVersion`, `producer`), clés sensibles refusées dans l'audit | `server.py` (`EStar.emit`), `moteur.py` (`Audit`, `CLES_SENSIBLES`) ; test C8 | design §9 : « journal d'audit, compteurs de coût » ; §6.5 sécurité des connexions | **Reprendre** le schéma d'événement ; compléter avec le compteur de coût IA de la spec |
| 9 | **Absence jamais punie** : plancher de besoins à 25 (`FLOOR`), pas de mort, pas de reproche | `server.py` (`FLOOR = 25`), Constitution art. 17 | design §3 « pas de mort, pas de régression de stade » ; §4.2 « Lien : jamais sous un plancher » | **Reprendre** ; voir la tension signalée au §3 point 2 |
| 10 | **Zéro pay-to-care** appliqué dans le code : `/iap/verify` refuse, carottes gratuites | `server.py`, test 04 | design §4.3 « Zéro pay-to-care », §7.1 | **Reprendre** comme test de non-régression (« aucun achat ne donne charge, éclats, boîte ») |
| 11 | **Jeton local + verrou d'écriture unique + isolation par identité** (`eStarId` sur toute lecture/écriture) | `server.py` (`TOKEN`, `VERROU`), test 02 et 11 | design §9 : quotas par compte, anti-abus | **Reprendre le principe** : chaque requête porte l'identité du joueur ; test d'isolation entre comptes |
| 12 | **Export complet de la créature** (`GET /export`) | `server.py`, test 10 ; Constitution art. 8 | design §7.9 (données, âges, contrôle parental), §9 « export et effacement à la demande » | **Reprendre** |
| 13 | **Dialogue sans LLM par défaut** : `Bouche` (cris en syllabes propres à la créature + sous-titre, tics de langage), seed déterministe | `moteur.py` (`SYLLABES`, `TICS`, `Bouche`, `genese`) | design §7.10 (dialogue hybride couches 0-3), §4.4 | **Idée à adapter** : une voix-créature par syllabes est un bon calque de couche 0 ; contenu à réécrire pour Apot |
| 14 | **CI qui rejoue les tests à chaque push** | `.github/workflows/backend-tests.yml` | design §9 : sondes anti-dérive en CI | **Reprendre** le workflow (adapter commandes) |
| 15 | **Cycle jour/nuit et lune** comme décor vivant | `server.py` (`cycle`, `MOON_PHASES`), `garden_screen.dart` | 10 min : heure et météo réelles aux fenêtres du grenier (10 min §, l. 103, 113, 369) | **Idée à adapter** : Apot utilise le temps réel, pas le temps compressé (voir §3 point 6) |
| 16 | **Décomposition de l'app** : état (`CompanionProvider`), service d'API, modèles | `app/lib/companion_provider.dart`, `api_service.dart`, `models.dart` | design §9 : client PWA React + R3F | **Inspiration d'architecture seulement** ; pas de portage de code si le client reste web |

## 3. Écarts et conflits avec la spec Apot (à trancher par JD)

Les points 1 et 2 sont **tranchés par JD (28 nov., 19:18)** : la charte ECOS/ENKI ne s'applique pas à APOT ; en cas de conflit, c'est le design Apot qui prévaut. Les autres points restent des constats. Aucun n'a modifié les specs.

1. **[TRANCHÉ : le design Apot prévaut]** **La Constitution ECOS interdit les « loot boxes » et le gacha.** `docs/foundation/ECOS_CONSTITUTION.md` art. 19 liste : « pay-to-love ; pay-to-consciousness ; gacha affectif ; loot boxes ; rançon émotionnelle… ». `ANTI_FEATURES.md` interdit aussi « gacha de compagnons ou de traits affectifs » et les « streaks punitives ». La spec Apot a des **boîtes à signal** gratuites à raretés (design §4.7 B), un **bonus de série** (§4.7 C) et la moitié du bonus perdue après un jour manqué. Ce sont des boîtes **gratuites**, jamais payantes (design §4.3 « Aucun tirage payant »), donc la lettre « pay-to » n'est pas violée, mais « loot boxes » est cité tel quel dans l'article. **Décision JD : la Constitution ECOS ne s'applique pas à APOT.** Les boîtes à signal gratuites, le bonus de série et ses gels restent tels que dans le design. Les garde-fous propres à Apot (design §4.3, §4.7 : tirages toujours gratuits, chances affichées, plafond de 5 boîtes par jour, pas de pression FOMO) continuent de s'appliquer.
2. **[TRANCHÉ : le design Apot prévaut]** **Absence : art. 17 contre « elle boude » / « timide au retour ».** Art. 17 : « Aucun déclin affectif, dette émotionnelle, culpabilité ou menace de perte n'est produit pour forcer un retour. » Design §4.2 : la Curiosité baisse de ~1/h et Apot « boude » ; le Lien baisse « très lentement après plusieurs jours d'absence » et elle est « timide au retour ». **Décision JD : l'art. 17 ne s'applique pas à APOT** ; le design Apot (bouderie, timidité au retour) est conservé. On garde l'idée utile du plancher et de l'absence sans punition lourde (pas de mort, pas de régression de stade, design §3).
3. **Stades.** ENKI : 5 stades `Egg, Rabbit, Apprentice, Gardener, Guardian` (`server.py` `STAGE_NAMES`) et besoins `hunger, energy, hygiene, social, fun` (`DECAY`). Apot : 7 stades (Signal à Seuil) et jauge membranaire −70 → −55 mV (design §3). Les deux modèles ne se recouvrent pas ; **on garde ceux d'Apot**. Les soins ENKI (nourrir, dormir, nettoyer, jouer) sont à rapprocher des activités « chill » d'Apot (design §4.5 : laver, nourrir, coucher, toilettes, boire, divertir).
4. **Le niveau N3 n'a pas le même sens.** ENKI (product doc §10) : N3 = burn de $ENKI, « exécuté par l'opérateur, jamais user-facing ». Apot (design §6.2) : N3 = action financière **signée par le joueur** dans son propre wallet ; aucun paiement en $APOT. Ne pas copier la ligne N3 d'ENKI.
5. **Économie ENKI incompatible.** Product doc §4.2-4.3 et techschema §3 : achats in-app → achat de $ENKI par l'opérateur → burn à chaque progression, crypto invisible. Décisions JD pour Apot : paiements en monnaie nationale ou stablecoins, jamais en $APOT, revenus redistribués par JD vers les serveurs ou un burn (design §7.3). Le « burn par action » est abandonné ; `BurnLedger` n'a pas d'équivalent.
6. **Temps.** `server.py` : `DAY_SECONDS = 240` (un « jour » dure 4 minutes), `MOON_PERIOD_DAYS = 8`. Apot : heure et météo réelles, trappe de nuit, routines du grenier (10 min §). Temps compressé à abandonner.
7. **Plateforme.** ENKI : Flutter + backend local Termux sur `127.0.0.1` (`README_TERMUX.md`). Spec Apot : PWA React + React Three Fiber + API TypeScript, avec la question ouverte **Q39** (web ou moteur natif pour l'ultra-réaliste, design §9). Flutter n'est ni retenu ni écarté : **à décider avec Q39**. Le rendu du lapin (`rabbit_painter.dart`, vectoriel 2D) ne sert pas à Apot, qui est un rig 3D.
8. **Persistance.** ENKI : fichiers JSON locaux (`enki_state.json`, `enki_home/<user_id>/`). Apot : Postgres + pgvector (design §9). À remplacer.
9. **Ligne économique du backend.** `POST /grant` donne jusqu'à 20 carottes par appel, sans limite journalière lue dans `server.py` : correct pour un prototype local, **à ne pas reprendre** dans l'économie d'Apot (design §7.9 « sécurité de l'économie » : plafonds, serveur faisant foi).

## 4. À abandonner (liste, rien n'est supprimé)

| Élément | Raison |
|---|---|
| Lore lapin E\*NKI : `rabbit_painter.dart` (palette « jaquette moutarde », « hoodie rouge »…), `codex_screen.dart` (entrées E\*NKI, NeukoAI & G\*BOY, Prisme de Réalité, Trait PUNK, Serment) | C'est le lore d'ENKI ; Apot a son propre canon (Wrong Departure, grenier de Lou) |
| Stades, besoins et noms de ressources ENKI (`Stage`, `Needs`, `Resources` : carottes/énergie/bisous) dans `models.dart` et `server.py` | Remplacés par les stades, la charge, les éclats et les boîtes d'Apot |
| Modèle économique $ENKI (product doc §4.2-4.3, §6, techschema §2.5, §3) | Voir §3 point 5 |
| Backend « Termux » (`README_TERMUX.md`, port 8000 local, jeton dans `enki_token.txt`) | Contexte de bricolage mobile ; Apot = serveur hébergé UE/Suisse |
| Scripts `scripts/*.py` | Ils lisent un fichier de jeton à un chemin fixe (`/opt/data/Token Enki GH.txt`) sur une autre machine et publient l'APK `v0.1.0-debug` de `eNudimmud/tamagotchi-app`. Pas de secret dans le dépôt (le jeton est lu depuis un fichier absent ici), mais inutilisables tels quels |
| `build-apk.yml` | Construit un APK Flutter ; inutile si le client est une PWA (à réévaluer avec Q39) |
| `ECOS_MASTER_ARCHITECTURE.md` | Doublon : il regroupe la Constitution, les contraintes, les anti-features (déjà dans `docs/foundation/`) et des documents ECOS qui ne sont pas ici. À garder comme archive ou supprimer plus tard |

## 5. Ce qu'on garde tel quel dans le dépôt

`docs/foundation/` (Constitution ECOS, contraintes système, anti-features) reste en place **comme archive du projet ENKI** : ce n'est pas la loi d'APOT (décision JD, 28 nov.). On y puise des idées, sans obligation de s'y conformer. `backend/` reste intact et testable (`python3 moteur.py --selftest`, `python3 tests/test_server.py`) : il sert de **référence de comportement** pour le futur serveur.

## 6. Questions encore ouvertes

1. Flutter ou PWA : on tranche avec Q39 (web ou natif).
2. Les fichiers marqués « à abandonner » (§4) : supprimer du `main`, ou garder dans un dossier `legacy-enki/` ?
3. `Brief_Tamagotchi.md` (cité par la spec) : où est-il, faut-il l'ajouter ?

*Résolue le 28 nov. 2026 (JD) : la Constitution ECOS ne s'applique pas à APOT ; conflits loot boxes, séries et absence tranchés en faveur du design Apot.*
