# Proposition de mission : récupérer le module dans la capsule (porteur du wallet)

> **Statut : PROPOSITION de design, pas du canon.** L'idée vient de **JD (29 nov. 2026, dans la nuit, Europe/Zurich)** : *« L'objet qui porte le wallet peut rester la capsule de voyage, le wallet ne se découvre pas au début de toute façon, et au pire je trouverai bien une idée pour ajouter une mission d'infiltration pour récupérer le module dans la capsule entreposée en observation par des agents qui enquêtent sur le vaisseau et recherchent Apot. »* Ce document la met en forme pour le plan v0.6.1. **Rien ici n'est validé** tant que JD ne l'a pas relu ; tout ce qui est marqué **[À INVENTER]** ou **[PROPOSITION]** est de la mise en forme de ma part, jamais du lore établi.

## 1. Ce que ça règle

- **Contradiction levée** : la spec (§7.3 D) appelle le wallet « la poche de la capsule », alors que le lore laisse la capsule vide sur le site du crash (post X `2119567199526441159`, `saison-1.md` §2 et §5). Le porteur du wallet **reste la capsule**, mais le joueur n'y accède plus « depuis le grenier » : il faut aller la chercher, ce qui est cohérent avec ce que dit déjà le lore.
- **Raccord avec le lore existant** (digest `apot-lore-crash-digest.md`, lignes 128 à 158) : la capsule reste sur le site avec les messages de la mère ; **les enquêteurs arrivent en hélicoptère, sont « inquiétants et maladroits » (décision JD, 17 nov.), n'appartiennent à aucune agence réelle**. Une capsule « entreposée en observation par des agents » est donc la suite naturelle de ce que le lore dit déjà, sans le contredire.
- **Le wallet n'est pas découvert au début** (spec §3, §7.3 D) : cette mission est précisément la révélation prévue au stade 6, avec une vraie scène au lieu d'un simple déblocage.

## 2. Contraintes qui s'appliquent (et qui bornent la mission)

| Contrainte | Source | Conséquence pour la mission |
|---|---|---|
| **Apot ne quitte jamais le grenier** | first-10-minutes §1.2 (JD, 23 nov.) | Apot ne peut pas aller elle-même à la capsule dans la variante recommandée |
| **Capsule en scène, enquêteurs, humains : jamais modélisés en 3D**, seulement clips, images, voix hors champ | spec §10.1 et first-10-minutes §0 (JD, 22 nov., 17:34) | Aucune scène 3D de la capsule ou des agents sans nouvelle décision de JD |
| Gags **bienveillants**, enquêteurs maladroits, rien de dangereux, personne humilié ni blessé | spec §4.5 | L'infiltration est une **comédie de discrétion**, pas un braquage |
| Wallet **fermé et secret** tant que : majorité prouvée + 6 semaines (dont 30 jours actifs) + stade 6 | spec §7.3 D | La mission ne peut pas ouvrir le wallet d'un mineur |
| Build Steam **sans aucune fonction crypto** par défaut | décisions_brainstorm, intro | La mission doit exister **sans** wallet dans le build Steam |
| Apot ne ment jamais sur le wallet ; « I don't do prices. » | spec §7.3 C et D.7 | Les dialogues de la mission restent vrais et sans prix |
| Aucun achat, aucune pression, aucun lien avec $APOT | spec §7.3 F | La mission ne fait jamais miroiter de valeur |

## 3. Deux variantes

### Variante A, recommandée : l'infiltration « par procuration » depuis le grenier

Respecte toutes les contraintes sans exception.

1. **Déclencheur [PROPOSITION]** : au **stade 6 « Seuil »** (le moment où le wallet est de toute façon prévu), Apot reste devant la fenêtre, figée : elle a entendu quelque chose (voix hors champ d'enquêteurs, un projecteur, au loin). Elle ressort un souvenir : « the pocket in my capsule ». Porteur diégétique : le carnet, une page sur « la capsule » ; **aucun écran**.
2. **Mise en place** : les **quatre amis** (Milo, Lou, Sami, Iris, déjà canon, jamais en 3D) sont entendus **en voix hors champ** (talkie, message vocal, cailloux à la fenêtre). Où est la capsule, qui la garde : **[À INVENTER]** par JD ; ce document ne le fixe pas.
3. **Boucle de jeu [PROPOSITION]** : depuis le grenier, le joueur et Apot **guident la bande** avec les outils déjà dans la pièce (jumelles, carnet, lampe, signaux lumineux à la fenêtre, le mini-jeu « Attrape les signaux »). Le **geste signature d'Apot** sert de grammaire : *entrer par le bord du cadre, faire coucou, faire rater un moment à quelqu'un, disparaître en coup de vent*. Ici elle fait **rater un moment aux enquêteurs** (une lumière, un bruit de la rue) pendant que la bande récupère le module.
4. **Mise en image** : les scènes de la capsule et des agents sont des **clips ou images générés** (règle de production), avec **voix hors champ**. Rien n'est modélisé en 3D.
5. **Réussite et échec** : comme toutes les missions (spec §4.5) : un échec n'enlève rien, la mission se rejoue autant qu'on veut, les enquêteurs restent maladroits, personne n'est blessé.
6. **Récompense** : le **module** arrive dans le grenier sous la forme d'un **petit objet fait maison** (coffret ou pochette, règle « fait maison ou CC0 » des objets liés à une valeur, `banques-d-assets.md` §4). Il devient le **porteur diégétique permanent du wallet**, posé dans la pièce.

### Variante B : Apot sort du grenier (nécessite une décision de JD)

Apot elle-même s'infiltre. Cela **contredit deux règles de JD** (« ne quitte jamais le grenier » ; pas de capsule ni d'agents en 3D). À ne retenir que si JD lève explicitement ces deux règles, et alors comme **scène unique, courte, en 3D limitée**, avec un coût de production à chiffrer par Bender. **Non recommandée** pour le MVP.

## 4. Ce que la mission ouvre, et ce qu'elle n'ouvre pas

| Joueur | Ce qui se passe | Raison |
|---|---|---|
| **Adulte**, majorité prouvée, conditions de temps remplies | Le module récupéré **débloque** la couche wallet (lecture d'abord ; achat et vente via MoonPay sur demande, avec KYC) | spec §7.3 D |
| **Mineur ou majorité non prouvée** | La mission **peut se jouer** (histoire), mais le module reste **scellé** : « There is a pocket in my capsule I can't open yet. Grown-up stuff. It's real, and it's yours later. » | réutilise la réplique déjà écrite dans la spec §7.3 D.7 ; le secret reste un secret de mise en scène, jamais une dissimulation légale |
| **Build Steam (sans crypto)** | La mission existe, le module est un **souvenir** sans fonction wallet ; aucune fonction crypto n'est présente | exigence boutique, décisions_brainstorm (intro, « Trois découvertes ») |
| **Build Android** | Selon la politique Google Play (déclaration portefeuille, licences par pays), à trancher avec un juriste suisse | décisions_brainstorm, « Seulement JD » n° 2 |

La décision « un mineur peut-il jouer la mission » est une **question ouverte pour JD** (voir §6).

## 5. Intégration technique (renvois)

- Porteur diégétique et couche explicite : [`docs/architecture/02-couche-diegetique-sans-hud.md`](../architecture/02-couche-diegetique-sans-hud.md) (système « Wallet »). Le **détail d'une transaction** et la **confirmation** restent dans la couche explicite PayBox, **jamais habillés en décor**.
- Machine à états du module (`Absent → Rumeur → MissionOuverte → Récupéré → Scellé | Ouvert`) : [`docs/architecture/04-comportement-apot-llm-memoire.md`](../architecture/04-comportement-apot-llm-memoire.md).

## 6. Nuance de récit, puis points à trancher par JD

**Nuance de récit (pas une contradiction, rien à trancher).** Les sources parlent de la **société de la planète natale**, pas d'une interdiction de wallet dans le jeu : `CONTINUITY_RULES.md` n° 4 (« No borders, money or capital in the homeworld society »), `STORY_WORLD.md`, les dialogues du film ; `CANON.md` C10 (« stopped counting ») n'est que **PROPOSED**. Apot vient d'un monde où l'on ne compte pas, et elle **découvre l'argent sur Terre** : c'est une **force de récit** (sa réplique « I don't do prices. »), pas un blocage. Le module récupéré dans la capsule peut ouvrir le wallet du joueur (PayBox) sans rien retirer au lore.

1. **Où est la capsule, qui la garde, et si elle contient aussi les messages de la mère** (le lore dit que les enquêteurs les ont récupérés) : **[À INVENTER]**, à fixer par JD avant toute production. Je n'invente pas ces faits.
2. **« Les agents » vs « les enquêteurs »** : le lore dit « enquêteurs » sans agence réelle ; JD écrit « agents qui enquêtent ». Je garde **enquêteurs**, sans agence identifiable.
3. **Un mineur peut-il jouer la mission ?** Proposition : oui, module scellé. Alternative : mission réservée au stade 6 **et** à la majorité prouvée.
4. **Variante A ou B** (§3).
5. **Mission réservée au stade 6 ou plus tôt ?** Le stade 6 arrive vers J21 (Apot+), J39 (gratuit actif), J70 (gratuit seul).
6. **Lien avec la mission « Pièces de la capsule »** (spec §4.5.1, marquée **À REPENSER**, et Q37 « on garde, on transforme ou on coupe ? ») : elle supposait de réparer la capsule, ce qui contredit le lore (la capsule reste dans la forêt, la journaliste en emporte des pièces). **Cette proposition peut la remplacer** : « Pièces de la capsule » deviendrait « Le module de la capsule ». À valider avec JD ; je ne tranche pas.
7. **La journaliste a emporté des pièces** (lore, `saison-1.md` §2) : savoir si le module est parmi elles ou resté dans la capsule gardée par les enquêteurs est **[À INVENTER]**.
