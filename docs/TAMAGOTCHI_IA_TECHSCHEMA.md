# ENKI Tamagotchi IA — Schéma Technique (MVP)

> Cadrage technique. Aucun code. Complète le Product Doc (`TAMAGOTCHI_IA_PRODUCTDOC.md`).
> Décision financement = **(b) IAP freemium** (validé 2026-07-17). Surface = app Flutter native. Crypto invisible (backend opérateur).

## 1. Architecture générale

```
[Flutter App]  --REST/WS-->  [Backend Opérateur]  --(burn)-->  [$ENKI on-chain]
   (user)                    (stats, ressources,         (IAP revenue → buy $ENKI → burn)
                              perm runtime, BurnLedger)
```

- **App** = vue tactile. Jamais de wallet, jamais de chaîne, jamais de mention crypto.
- **Backend** = logique + ressources + exécution du burn (N3 opérateur, sous N4 hard-block).

## 2. Modèle de données

### 2.1 User
- `id` (UUID)
- `auth` : email/OTP ou anon (Firebase/Auth)
- `tier` : free | premium
- `locale` (fr défaut, app grand public)
- `created_at`

### 2.2 Creature (MVP = 1 instance phare ; Phase 2 = par-user)
- `id`
- `stage` : 0=Œuf, 1=Lapin, 2=Humanoïde, 3=Agent, 4=Incarnation (hors MVP)
- `stats` : { vitality 0-100, awakening 0-100, bond 0-100 }
- `xp` : int
- `last_interaction_at`
- `disjoncteur_count` (fail streaks)
- `owner_user_id` (nullable — phare = null)
- `created_at`

### 2.3 Interaction (log)
- `id`, `user_id`, `type` : feed|pet|play|evolve|task
- `timestamp`, `verified` (anti-spam), `xp_weight`

### 2.4 ResourceLedger (face user — ressources de jeu)
- `user_id`, `carrot`, `energy`, `kiss` (balances)
- `txns` : { type, delta, at }

### 2.5 BurnLedger (backend — $ENKI invisible)
- `id`, `trigger_action`, `amount_enki`, `tx_signature`, `block`, `status` : pending|confirmed, `at`
- Burn par action (feed/evolve) ou par lot bufferisé.

### 2.6 PermissionState (runtime SEVE §10)
- `creature_id`, `stage_perm_level`, `policy_version`, `last_escalation_at`
- `can_act(action)` = stage_perm_level >= action.req_level AND policy_ok AND disjoncteur==0

### 2.7 WorkTask (stade 3, feature)
- `id`, `type` : x402_audit | dealwork_apply, `input`, `status`, `output_ref`, `revenue_usdc`

## 3. Mapping IAP → Burn (modèle b)

1. User achète carottes (Store IAP) → paiement → opérateur.
2. Opérateur bufferise revenus IAP (net cut store 15-30%).
3. Par lot : opérateur **achète $ENKI** (PALIER SOUL.md : validation user) → provisionne wallet opérateur.
4. À chaque progression créature (feed/evolve) : backend **burn** X $ENKI depuis wallet opérateur → BurnLedger.
5. User voit carottes dépensées + créature qui grandit. Crypto invisible.

## 4. Couche permission (SEVE)

- Actions user-facing = N0/N1 (jeu). Aucune signature.
- Burn = N3, exécuté **OPÉRATEUR side**, sous **N4 hard-block** (aucun transfert financier autonome).
- LLM (narrative E*NKI) propose ton / suggestions XP → runtime dispose (perm checks déterministes).
- Invariant : aucun code path où user/créature déclenche tx on-chain financière sans approbation opérateur.

## 5. App ↔ Backend (contrats)

- `GET /creature` → état + ref avatar
- `POST /interact {type}` → vérifie perm, MAJ stats, décrémente ressources, log burn
- `POST /iap/verify {store_receipt}` → crédite ressources (vérif store)
- Aucun endpoint wallet/chain côté app.

## 6. Sécurité / Conformité

- **Store compliance** : IAP = ressources de jeu, JAMAIS mention crypto → conforme Apple/Google (qui interdisent IAP lié à crypto). Notre design invisible dodgé.
- **Custodial** : opérateur détient wallet burn. Terms : comptes jeu non transférables, pas de dépôt fiat risqué au MVP.
- **N4 hard-block** codé en dur dans le runtime, non configurable.

## 7. Prochaines étapes

- Valider ce schéma → écrire Flutter skeleton + backend (sans hook chain live au dev MVP).
- PALIER séparé (post-build) : provisioning wallet opérateur + achat $ENKI (action financière, SOUL.md).

---
*Schéma cadrage 2026-07-17. Financement (b) IAP. Aucun code. À valider avant build.*
🐇
