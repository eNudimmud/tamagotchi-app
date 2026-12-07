# λP⊙T — GLOBAL LIVE & TAMAGOTCHI

> Texte reçu de JD (message t621u, 6 déc. 2026, Europe/Zurich), reproduit tel quel. Ne pas modifier sans JD.
> Copie identique dans `tamagotchi-app` et `Apot-Stream` (`docs/production/GLOBAL_LIVE_DIRECTIVE.md`).

Je t'envoie un petit rappel d'objectif court pour t'assurer de la bonne mise a jour des repos et de notre stategie d'evolution pour le live:

λP⊙T — GLOBAL LIVE & TAMAGOTCHI

Directive stratégique — Décembre 2026

01 — Objectif

Développer APOT comme un personnage virtuel vivant, autonome, persistant et interactif, accessible simultanément depuis les principales plateformes de livestreaming mondiales.

L'objectif est de maximiser l'audience internationale, l'attachement au personnage et les revenus issus des interactions, afin de financer le développement de la licence APOT indépendamment des performances du token $APOT.

02 — Marchés prioritaires

Ne pas limiter le développement à Twitch ni au marché occidental.

Plateforme| Objectif stratégique
YouTube Live| Audience mondiale, diffusion permanente
TikTok LIVE| Acquisition algorithmique, cadeaux virtuels
Douyin| Pénétration du marché chinois
Bilibili| Animation, personnages virtuels, communauté
Kuaishou| Interactions communautaires, cadeaux
WeChat Channels| Distribution sociale chinoise
Twitch| Interactivité programmable
Kick| Monétisation alternative
SOOP / CHZZK| Marché coréen
IRIAM / REALITY| Marché japonais
BIGO LIVE| Asie du Sud-Est et Moyen-Orient
X Live| Communautés technologiques et crypto

L'ordre de déploiement doit être déterminé par le potentiel économique réel, l'accessibilité depuis la Suisse, les API disponibles et les coûts d'exploitation.

03 — Architecture technique

Un seul APOT. Un seul univers persistant. Plusieurs plateformes.

Développer un moteur central indépendant des services de diffusion, comprenant :

- État persistant du personnage.
- Mémoire individuelle et collective.
- Besoins, émotions, comportements et autonomie.
- Cycle jour/nuit et activités spontanées.
- Inventaire, vêtements, objets et environnement évolutif.
- Moteur narratif et événements imprévisibles.
- Connecteurs modulaires pour chaque plateforme.
- Gestion multilingue des interactions.
- Synchronisation des événements gratuits et payants.
- Diffusion simultanée, avec adaptation des formats horizontaux et verticaux.

Chaque spectateur participe à la vie du même APOT, quelle que soit sa plateforme d'origine.

04 — Modèle économique

Exploiter les mécanismes natifs de monétisation :

- Cadeaux virtuels et crédits.
- Abonnements.
- Interactions personnalisées.
- Objets et accessoires virtuels.
- Personnalisation de l'environnement.
- Événements communautaires.
- Publicité et partenariats.

Les interactions gratuites doivent rester suffisamment riches pour favoriser l'acquisition et la fidélisation.

Le token $APOT demeure une composante indépendante de l'écosystème, sans constituer une condition d'accès.

05 — Boucle de croissance

Interaction → événement spontané → moment mémorable → clip partageable → nouveaux spectateurs → nouvelles interactions.

Automatiser la détection, le montage, la localisation et la distribution des moments remarquables issus des lives.

Le contenu doit devenir un sous-produit naturel de la vie d'APOT, et non une charge quotidienne supplémentaire pour son créateur.

06 — Mission immédiate de l'agent

1. Auditer les développements existants avant toute nouvelle implémentation.
2. Cartographier les API, SDK, protocoles de streaming et événements de monétisation disponibles mondialement.
3. Comparer les revenus potentiels, commissions, conditions d'accès et retraits depuis la Suisse.
4. Concevoir une architecture multistream extensible, sans dépendance exclusive à un fournisseur.
5. Optimiser les coûts de rendu, d'intelligence, de mémoire et d'hébergement.
6. Établir une roadmap technique permettant une mise en production progressive et une monétisation rapide.
7. Identifier les opportunités économiques et technologiques que les plateformes occidentales seules ne permettent pas d'exploiter.

07 — Principes non négociables

- Respect absolu du personnage, du canon et de la direction artistique.
- Qualité audiovisuelle AAA.
- Architecture souveraine, modulaire et évolutive.
- Priorité à la rentabilité et à l'automatisation.
- Réutilisation maximale des développements existants.
- Approche mondiale, sans biais géographique occidental.
- Aucun développement superflu sans contribution identifiable à l'expérience, à l'acquisition ou aux revenus.

APOT ne doit pas devenir une chaîne de contenu. Il doit devenir une forme de vie numérique que le monde entier peut retrouver, observer et accompagner.

---

## Décisions ultérieures (JD, t623u, 6 déc. 2026, Europe/Zurich)

Le texte ci-dessus est la directive originale, reproduite telle quelle. Depuis, JD a tranché :

1. Moteur de rendu : **Unity 6 + HDRP 17.3** (remplace alors la décision URP du 29 nov.). **Remplacé le 7 déc. (t652u) par Unity 6 + URP** (voir ci-dessous).
2. L'app Tamagotchi et le live sont des **expériences séparées**. « Un seul APOT » (section 03) s'applique au live multi-plateforme (un état live, toutes les plateformes). L'app garde son propre état. Elles partagent au plus le canon, les assets, et des traces optionnelles.
3. Apot est **elle** partout.
4. La capuche haute et la capuche baissée sont toutes les deux canon (capuche cousue à la combinaison, molle, tombant sur la nuque une fois baissée).
5. Une **présence humaine** est acceptée sur les réseaux qui l'exigent (TikTok LIVE, Douyin et, le cas échéant, d'autres réseaux asiatiques).

---

## Décisions ultérieures (JD, t652u, 7 déc. 2026, Europe/Zurich)

1. Moteur de rendu : **Unity 6 + URP**, un seul projet, deux paliers de qualité (PC haut : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+ ; mobile : Android Fold), éventuellement le web plus tard. Remplace HDRP 17.3 (t623u). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les points 2 à 5 de t623u (app et live séparés, elle, capuche, présence humaine) restent inchangés.
