# Moteur cœur — pointeur

Le moteur cœur **du live** vit dans le dépôt `eNudimmud/Apot-Stream`, fichier `docs/architecture/core-engine.md` (branche locale `docs/global-live-directive`).

**Décision JD (t623u, 6 déc. 2026, Europe/Zurich).** L'app Tamagotchi et le live sont des expériences séparées. L'app garde son propre état, sa mémoire et son comportement (`Apot.Behaviour` dans le projet Unity, `backend/moteur.py`, specs `docs/architecture/01` à `04`). Le live a le sien, dans Apot-Stream. Elles partagent au plus le canon, les assets, et des traces optionnelles (Apot-Stream `docs/DESIGN.md` §6). Il n'y a pas de sauvegarde unique.
