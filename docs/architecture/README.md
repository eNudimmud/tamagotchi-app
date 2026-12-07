# Architecture : specs d'implémentation (Unity 6 + URP)

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.

*29 nov. 2026 (Europe/Zurich). Brouillons rédigés par Apot de nuit, **rien n'est construit, acheté, déployé ni publié**. Ces documents ne demandent rien à JD pour être écrits ; chacun liste en fin de texte ce qui reste **[À JD]**, **[À Bender]** ou **[À VÉRIFIER]**. Ils ne contredisent pas le design (`docs/design/`) ni le plan (`docs/plan/`) ; quand ils trouvent une incohérence, ils la **signalent** sans la trancher.*

| Document | Contenu | Dépend de |
|---|---|---|
| [01 : WeatherState, Lune et Soleil](01-meteo-lune-soleil.md) | modèle normalisé, contrat du proxy MET Norway (cache, User-Agent, 4 décimales, pas de journal), choix de la ville, Astronomy Engine en C#, repli simulé, effets visuels | décisions du brainstorm §7 |
| [02 : couche diégétique sans HUD](02-couche-diegetique-sans-hud.md) | porteur, déclencheurs et accessibilité de chaque système ; couche explicite minimale ; règle « aucun décor n'imite un consentement ou un paiement » | brainstorm §5 |
| [03 : squelette du projet Unity](03-squelette-projet-unity.md) | dossiers, assemblies, paliers URP (Deck/PC haut, Fold mobile), règles Git LFS, nommage, import Blender vers FBX, protocole d'essai Deck et Fold | `pipeline-3d.md` |
| [04 : comportement d'Apot](04-comportement-apot-llm-memoire.md) | machine à états, espaces de mélange, IK, couches de dialogue 0 à 5, mémoire, permissions, sous-machine du wallet | spec §3 à §7, §10 |

Ordre de lecture conseillé : 03 → 04 → 01 → 02. Chaque document a une table de **critères d'acceptation** numérotés (`A-W*`, `A-D*`, `A-P*`, `A-B*`) qui servent de liste de contrôle.

**Étiquettes** : **[SOURCE]** lu sur une page officielle ou dans un dépôt ; **[PROPOSITION]** choix d'Apot à valider ; **[HYPOTHÈSE]** valeur non mesurée ; **[À JD]**, **[À Bender]** ; **[À VÉRIFIER]**.
