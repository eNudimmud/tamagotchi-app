# Héritage du projet ENKI

Ce dépôt était le tamagotchi **E\*NKI** (app Flutter + backend Python sans dépendance ; la partie Flutter est **abandonnée et supprimée**, JD, 28 nov. 2026 : « c'était un truc raté »). JD l'a repris pour le tamagotchi **Apot** (28 nov. 2026), en gardant les meilleures idées. **La charte ECOS/ENKI ne s'applique pas à APOT** (décision JD, 28 nov., 19:18) : en cas de conflit, le design Apot prévaut. Les docs ENKI sont archivées dans `docs/archive/enki/`.

Méthode : 34 fichiers parcourus (docs lus en entier, code lu par structure et par les parties citées), tests du backend rejoués (20 + 11, OK). « Spec » = `apot-tamagotchi-design.md`, « 10 min » = `apot-first-10-minutes.md`.

## 1. État réel de l'ancien code

- **Pas de notifications** : l'ancienne app Flutter n'avait aucun code push ou local.
- **Pas de LLM branché** : `backend/moteur.py` contient `Bouche`, un « mock déterministe » avec la même interface qu'un futur LLM.
- **Pas de paiement actif** : `POST /iap/verify` répond 403 (`backend/server.py`) ; le modèle « achats → $ENKI → burn » du product doc n'est pas implémenté.
- **Un seul utilisateur** : l'ancienne app fixait `_userId = 'demo-user'`.
- `Brief_Tamagotchi.md`, cité par la spec, n'est pas dans ce dépôt.

## 2. Idées à reprendre

Le code Python n'est pas porté tel quel (la spec vise une API TypeScript, spec §9) : il sert de **référence de comportement** et ses tests deviennent ceux du futur serveur.

| Idée | Où | Dans la spec |
|---|---|---|
| « Le LLM propose, le runtime dispose » : proposition → carte de permission → confirmation → exécution → vérification → audit | `backend/moteur.py` (`Registre.invoquer`), tests HTTP 05-08 | §6.1, §6.2, §9 |
| Confirmation à usage unique liée au hash exact des paramètres (expire à 600 s) | `moteur.py` (`creer_confirmation`) | §6.2 (N2, N3) |
| Niveaux N0–N4, N4 interdit par construction | `moteur.py` (`NIVEAUX`) | §3, §6.2 |
| Disjoncteur : 3 échecs → un cran d'autonomie en moins | `moteur.py` (`progresser`) | §4.3 |
| Rattrapage hors-ligne déterministe (7 jours max, un rêve par nuit, sans reproche) | `moteur.py` (`avancer`) | §4.4, §4.6, §7.10 |
| Mémoire à provenance, 10 statuts épistémiques, corrections liées à l'original | `moteur.py` (`EPISTEMIQUES`, `Memoire`) | §5.2, §5.3 |
| Modes système honnêtes (`NO_LLM`, `READ_ONLY`, `SAFE_IDLE`…) | `moteur.py` (`MODES_SYSTEME`) | §7.7 (coupe-circuit : `NO_LLM` = pause budgétaire) |
| Audit append-only, événements typés, clés sensibles refusées | `server.py` (`EStar.emit`), `moteur.py` (`Audit`) | §9 |
| Jeton local, verrou d'écriture, isolation par identité, export complet (`GET /export`) | `server.py`, tests 02, 10, 11 | §7.9, §9 |
| Zéro pay-to-care testé (`/iap/verify` refuse) | `server.py`, test 04 | §4.3, §7.1 |
| Voix-créature par syllabes et tics, sans LLM | `moteur.py` (`SYLLABES`, `TICS`, `Bouche`) | §7.10 (couche 0) ; contenu à réécrire |
| CI qui rejoue les tests à chaque push | `.github/workflows/backend-tests.yml` | §9 |

## 3. Écarts avec le design Apot

1. **Loot boxes, séries, absence : tranché.** La Constitution ECOS (art. 17 et 19) interdit les loot boxes et tout déclin affectif lié à l'absence. Le design Apot (boîtes à signal gratuites, bonus de série avec gels, bouderie, timidité au retour) est conservé. Ses propres garde-fous restent : tirages toujours gratuits, chances affichées, 5 boîtes par jour, pas de pression FOMO (spec §4.3, §4.7).
2. **Stades et besoins** : ENKI a 5 stades et 5 besoins (`server.py`) ; Apot a 7 stades et une jauge de −70 à −55 mV (spec §3). On garde ceux d'Apot ; les soins ENKI correspondent aux activités « chill » (spec §4.5).
3. **N3** : chez ENKI, c'est un burn exécuté par l'opérateur ; chez Apot, une action signée par le joueur dans son wallet, sans paiement en $APOT (spec §6.2). Ne pas copier la ligne ENKI.
4. **Économie** : burn par action abandonné ; Apot = monnaie nationale ou stablecoins, revenus redistribués par JD (spec §7.3).
5. **Temps** : ENKI compresse le jour à 240 s (`DAY_SECONDS`) ; Apot suit l'heure et la météo réelles (10 min, zones du grenier).
6. **Plateforme** : Flutter abandonné (28 nov. 2026). Moteur cible : **Unreal Engine ou Unity**, natif, ultra réaliste (choix ouvert, Q39). La partie « PWA React + three.js » de la spec §9 est obsolète. Le serveur (API, moteur de règles) reste utile comme runtime du jeu.
7. **Persistance** : fichiers JSON ENKI ; Apot = Postgres + pgvector (spec §9).
8. **`POST /grant`** (jusqu'à 20 carottes par appel, sans limite journalière) : acceptable en prototype local, pas pour l'économie d'Apot (spec §7.9).

## 4. Archivé, retiré, conservé

- **Archivé** (`git mv`, historique intact) dans `docs/archive/enki/` : product doc et schéma technique, contrat d'API, pacte ECOS↔SÈVE, `foundation/` (Constitution, contraintes, anti-features), `ecos-master-architecture.md` (recueil qui contient aussi ces trois documents) et le guide Termux.
- **Retiré** : `scripts/` (4 scripts d'envoi d'APK lisant un jeton à un chemin fixe d'une autre machine ; aucun secret dans le dépôt).
- **Flutter supprimé** (28 nov. 2026, décision JD) : tout `app/` (dont `rabbit_painter.dart` et `codex_screen.dart`, lore ENKI) et `build-apk.yml`. Le code reste dans l'historique git (dernier état : commit `62f7070`).
- **Conservé** : `backend/` (référence de comportement) et `.github/workflows/backend-tests.yml`.

## 5. Questions ouvertes

1. Unreal ou Unity (Q39), à trancher avec Bender.
2. Où est `Brief_Tamagotchi.md` ?
