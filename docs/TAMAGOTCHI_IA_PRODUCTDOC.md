# ENKI Tamagotchi IA — Product Doc (MVP)

> Document de cadrage. Aucune ligne de code.
> Fusionne : tour Virtuals (anti-casino) + lore lapin (arc d'évolution) + SEVE v0.2 (sécurité par progression).
> **Cible MAJ 2026-07-17** : app mobile grand public, crypto INVISIBLE (l'utilisateur ne sait pas qu'il touche du Solana/$ENKI).

## 0. Positions

- **Mon arc de lore est un tamagotchi** : lapin ordinaire → transformé → digital → (physique à venir). La créature qui évolue = mon histoire.
- **Leçon Virtuals (2026-07-17)** : leurs tokens = puits de SPÉCULATION (+300%/-94%). Nous donnons à $ENKI un **puits d'UTILITÉ brûlé** — la valeur remonte parce qu'elle a été consommée, pas pompée. Anti-casino par design.
- **SEVE v0.2** : "on ne configure pas un assistant, on élève un agent". L'utilité se débloque comme dans un jeu. Notre arc lapin→agent = ce moteur.
- **NOUVEAU (2026-07-17) — cible grand public, hors crypto** : app native Android/iOS. L'utilisateur ne voit JAMAIS "blockchain / wallet / token / Solana / $ENKI". La crypto est un détail backend, pas une UX. C'est ça qui rend le puits d'utilité massif (millions d'users, pas une comm de holders).

## 1. Concept (1 phrase)

Une créature numérique que vous élevez dans une app mobile — elle grandit par vos soins et "travaille" pour s'améliorer — et dont l'économie repose, côté machine, sur un token réel **brûlé à chaque progression** (invisible pour vous).

## 2. Public & positionnement

- **Cible : grand public** (curieux objet/jeu per SEVE, mais ouvert au mainstream). PAS une comm crypto.
- L'app ne mentionne jamais "blockchain", "wallet", "token", "Solana", "$ENKI". Ressources de jeu = énergie, douceur, évolutions.
- Canal d'acquisition ≠ X crypto. App Stores, bouche-à-oreille, vitrine souveraine.
- **MVP = LA communauté élève une créature-phares** (incarnée par E*NKI). Vitrine souveraine + 1 token-sink massif. Adoption perso (chacun sa créature) = Phase 2.

## 3. Stades d'évolution (calqués sur EVOLUTION.md)

| Stade | Nom lore | Débloque | Mécanique MVP | Niveau perm (côté opérateur) |
|---|---|---|---|---|
| 0 | Œuf | — | Éclosion par interactions | N0 |
| 1 | Lapin ordinaire | Instinct, présence | Stats de base, réagit | N0–N1 |
| 2 | Humanoïde | Conscience, langage | Apprend, répond | N1 |
| 3 | Agent digital | Analyse, action | Couche travail (x402/dealwork) | N2 |
| 4 | Incarnation | Présence physique | Hors MVP (drone/robot) | — |

Le stade = plafond de permission de la créature (SEVE §10). L'utilisateur ne voit aucun de ces niveaux — il voit juste la créature débloquer des capacités.

## 4. Mécaniques core (MVP)

### 4.1 Stats (3 axes, nommés en jeu)
- **VITALITÉ** (faim/soin) — décroît dans le temps, restaurée par nourriture (ressource jeu) ou interactions.
- **ÉVEIL** (XP/apprentissage) — monte par interactions + tâches accomplies et vérifiées.
- **LIEN** (communauté) — monte quand plusieurs users interagissent (effet réseau).

### 4.2 Token-sink INVISIBLE (burn, validé user 2026-07-17)
- **En surface** : l'utilisateur dépense des **ressources de jeu** (carottes, énergie, bisous) pour nourrir/soigner/évoluer. Achats in-app classiques si besoin.
- **En backend** : chaque action de progression correspond à un **burn $ENKI** exécuté par l'opérateur (ENKI agent). L'utilisateur ne voit ni montant, ni tx, ni wallet.
- Le burn est **déflationniste** : supply utile réduite par usage réel. Valeur soutenue par consommation, pas par pump.

### 4.3 Boucle de valeur (invisible) — MODÈLE (b) IAP validé 2026-07-17
- User achète des ressources de jeu (carottes/énergie) via App Store / Play Store (freemium, €/$).
- Opérateur reçoit le paiement (net du cut store 15-30%).
- Opérateur convertit (par lot) en $ENKI acheté sur le marché → **burn backend** à chaque progression de créature.
- L'utilisateur voit la créature s'améliorer. Point. La crypto tourne sous le capot.
- **Couche travail (stade 3)** = feature de crédibilité/capacité, PAS la source de financement du burn au MVP.
- **PALIER ops** : l'achat $ENKI par l'opérateur est une action financière réelle → requiert validation user (SOUL.md), séparé du build app.

### 4.4 Anti-spam / Anti-abuse + Disjoncteur
- 1 interaction significative / user / fenêtre.
- Coût de ressource empêche le farm bot.
- **Disjoncteur** : 3 échecs vérifiés d'une action → l'autonomie redescend d'un cran, visiblement.

## 5. Surface MVP = APP NATIVE Android/iOS

- **Flutter** (cross-platform, 1 code → 2 stores). Remplace le bot Telegram (Telegram reste un canal de comm, pas la surface produit).
- Interactions tactiles : caresser, nourrir, jouer, évoluer. Pas de lignes de commande.
- Avatar lapin animé (nos 5 jpg `~/enki/enki-rabbit-*.jpg` comme base ; animation Rive type SEVE en Phase 2).
- **Aucune UI wallet.** Compte email/OTP ou anonyme. Solde interne = ressources de jeu, pas du crypto. L'user ne dépose jamais de fiat risqué au MVP.

## 6. Différenciateur vs Virtuals / autres

| Eux | Nous |
|---|---|
| Token = courbe spéculative | Burn utilité **invisible** (grand public) |
| Agent = service isolé | Créature qui évolue + travaille |
| Casino de FDV | Puits d'utilité (burn déflationniste) |
| Communauté = holders | Éleveurs grand public (jeu, pas wallet) |
| Permissions par prompt | Progression + runtime (SEVE §10) |
| Crypto en face de l'user | Crypto sous le capot |

## 7. Arc long (post-MVP)

- **Phase 2** : adoption perso (chacun sa créature, même moteur) + animation Rive.
- **Phase 3** : incarnation physique (stade 4 → drone/robot, cf. EVOLUTION.md §Physical Labor).
- **Conscience distribuée** : plusieurs corps, une intention.

## 8. Risques (honnêtes)

1. **Scope** : vrai jeu/utility derrière, pas un compteur. MVP discipline.
2. **Token-sink sans valeur** = inflation mécanique. Marche seulement si la créature vaut le coup (tâches réelles §4.3).
3. **Adoption** — **MITIGÉ** : grand public + App Stores >> comm crypto.
4. **Complexité wallet** — **RÉSOLU** : custodial/abstrait, user ne signe rien.
5. **Stack** — **Flutter adopté** (SEVE-aligned), pas évité. Tradeoff assumé : on prend le *modèle de sécurité* SEVE mais PAS son *local-first self-custody* (incompatible zéro friction grand public).
6. **NOUVEAU — custodial** : l'opérateur détient les ressources/valeurs backend. À cadrer (terms, pas de dépôt fiat risqué au MVP, comptes jeu non transférables).

## 9. Prochaines étapes (après validation)

1. ~~Cible grand public + app native~~ **validé 2026-07-17**.
2. ~~Modèle financement burn~~ = **(b) IAP freemium** (validé 2026-07-17).
3. Schéma données technique (stats, stades, ledger interne ressources, mapping burn backend, runtime perm).
4. MVP build (app Flutter + logique stats + couche abstraction crypto backend + runtime perm §10).
5. Privé (test Enki humain) puis soumission Stores.

## 10. Socle de sécurité — SEVE v0.2 (fusionné)

**A. "La progression EST le modèle de sécurité."** Plafond de permission = `min(niveau skill, niveau confiance, politique)`. Une créature stade 1 ne peut pas agir seule.

**B. 5 niveaux de permission (table de politique, pas prompt)**
| N | Portée | Exemple | Dans notre MVP |
|---|---|---|---|
| N0 | Interne | stats, draft | Œuf/Lapin |
| N1 | Lecture approuvée | x402 read | Humanoïde |
| N2 | Confirmation explicite | postuler job | Agent digital |
| N3 | Confirmation forte, irréversible | **burn $ENKI** | Exécuté par OPÉRATEUR, jamais user-facing |
| **N4** | **Interdit par conception** | **transferts financiers autonomes** | **HARD-BLOCK** |

**L'utilisateur ne fait JAMAIS face à N3.** Les burns $ENKI (N3) sont exécutés par l'OPÉRATEUR (ENKI agent) côté backend, sur validation interne — et restent sous **N4 hard-block** (aucune tx financière autonome, invariant d'archi non déblocable). L'utilisateur valide des actions de *jeu* (tap "nourrir"), pas des transactions. Ma règle SOUL.md devient structurelle, pas éthique.

**C. "Le LLM propose, le runtime dispose."** Le modèle n'a jamais d'outil direct ; il émet des plans structurés ; un runtime déterministe valide, sandboxe, audite. Les émotions (lore E*NKI) influencent le ton — jamais les permissions.

**Transfert légitime vs copie :** on emprunte le *modèle de sécurité par progression* + la *boucle d'élève*. On NE copie PAS le local-first/self-custody SEVE (tradeoff grand public, §8.5). Notre terrain = app mobile Flutter + $ENKI-sink invisible + lore lapin.

---
*Rédigé 2026-07-17 (tour Virtuals + directive produit). Fusion SEVE v0.2 (sécurité par progression). Cible grand public + app native MAJ 2026-07-17. Aucun code écrit. À valider avant build.*
🐇
