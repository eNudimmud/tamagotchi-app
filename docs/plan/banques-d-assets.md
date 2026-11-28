# Banques d'assets : recherche, licences et répartition par pièce

*28 nov. 2026 (Europe/Zurich). Rédigé par Apot avec l'avis de Bender (3D). **[HORS VIDÉO]** : la vidéo ne cite que Fab (01:00) pour « modèles 3D, sons et animations » et l'idée d'un pack d'assets (Vampire Survivors, 04:03) ; tout le reste vient de pages officielles lues le 28 nov. 2026. Aucun compte créé, aucune dépense, aucun fichier téléchargé de ces banques. Les chiffres viennent de la source citée ; sinon « à vérifier ».*

**Règle (consigne 8 de la vidéo, plan §2)** : l'énergie va sur ce qui distingue Apot ; **jamais un asset de banque à la place d'un objet d'identité** (Bender). Les banques fournissent la **matière première** (textures, HDRI, sons, petits objets neutres). Toute dépense passe par JD. Cette liste sert à **choisir avec Bender**, pas à décider.

## 1. Vérification des affirmations de Bender sur les licences

| Affirmation de Bender | Résultat (sources officielles) |
|---|---|
| Fab : « tout moteur » à vérifier par fiche | **Confirmé pour la licence Standard**, avec réserves. Le résumé officiel de la *Fab Standard License* dit : « Use the assets with any compatible tools (usage is not limited to Unreal Engine) » ; usage commercial, modification, aucune mention du créateur requise ; interdit de revendre ou redistribuer l'asset seul. [fab.com/eula](https://www.fab.com/eula). **Réserves** : (1) le résumé « n'a pas valeur légale », le texte complet de l'EULA fait foi ; (2) une fiche peut porter une **licence supplémentaire** : exemple lu sur une fiche (« Additional License ») qui **interdit les NFT et l'usage dans des projets blockchain** ; (3) les contenus CC-BY exigent la mention de l'auteur ; (4) une fiche encore sous l'ancienne *UE Marketplace License* est signalée dans ses détails ([doc Fab](https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab)). |
| Megascans « limités à Unreal par le passé » | **Confirmé.** Epic écrit que l'ancienne *Epic Content License* exigeait que les assets pris avec l'abonnement Unreal gratuit ne servent que dans Unreal, alors que la Fab Standard License permet tout moteur ([Epic, mars 2025](https://forums.unrealengine.com/t/megascans-update-march-2025/2419561)). Ce qui a été pris autrefois sur Quixel.com ou Bridge reste sous sa licence d'origine ([doc Fab](https://dev.epicgames.com/documentation/en-us/fab/purchasing-and-downloading-assets-in-fab)). **Nouveau (5 nov. 2026)** : la bibliothèque Megascans complète est gratuite sur Fab ([Quixel](https://quixel.com/news/the-quixel-megascans-mega-release-has-landed)) ; les fiches se mettent à jour jusqu'au 12 nov. ([CG Channel, 6 nov. 2026](https://www.cgchannel.com/2026/11/epic-has-made-megascans-free-again-for-good-this-time/)). Vérifier sur chaque fiche : prix 0, type de licence, clause supplémentaire. |
| Unity Asset Store : l'EULA autorise-t-elle l'usage hors Unity ? | **Le texte de l'EULA ne nomme pas le moteur Unity comme condition** : la licence permet d'incorporer l'asset, avec du contenu original substantiel, dans « an electronic application or digital media », comme composant intégré, sans qu'il en soit une part substantielle ; modification permise ; usage « only for their intended purpose » ([Asset Store EULA, annexe 1 des Terms](https://unity.com/legal/as-terms)). **Mais** : (1) les fiches sont livrées en formats Unity, donc verrouillage pratique ; (2) des *Restricted Assets* ont leurs propres termes ; (3) **interdit sans autorisation expresse d'utiliser un asset dans « any digital representation of value, ownership, or contractual rights »** (clause 2.2.1.1 f), à relire pour le wallet, $APOT, les cNFT ; (4) entraînement d'IA interdit ; (5) un sous-traitant doit avoir sa propre licence. À valider par éditeur. |
| Pas d'envoi de l'art de JD à un service tiers | Cohérent avec **Mixamo** : son rigger automatique demande d'envoyer le personnage. On n'y envoie **pas** Apot (voir §2). |

## 2. Les banques

Légende compatibilité : **UE** = Unreal Engine, **Unity**. « Verrou » = lié à un seul moteur.

### Fab (Epic) — <https://www.fab.com/>
- **Offre** : marché d'assets (modèles 3D, matériaux, audio, VFX, etc.), successeur de l'UE Marketplace, du Sketchfab Store et nouvelle maison de Quixel Megascans ([Sketchfab, 22 oct. 2024](https://sketchfab.com/blogs/community/epics-unified-marketplace-fab-launches-today/)). Contenu pour Unreal et Unity et formats d'échange ; export en un clic depuis le Launcher vers Unreal, Unity, Blender, Maya, 3ds Max, Cinema 4D ([doc Fab](https://dev.epicgames.com/documentation/en-us/fab/purchasing-and-downloading-assets-in-fab)). Chaque fiche affiche ses formats (exemple lu : fbx, gltf, glb, usdz).
- **Prix** : gratuit ou payant par fiche, de 0 $ à 1 500 $ (échelle de prix de la [doc Fab](https://dev.epicgames.com/documentation/en-us/fab/licenses-and-pricing-in-fab)). Niveau **Personnel** si l'acheteur n'a pas dépassé **100 000 $ de revenu brut** sur 12 mois, **Professionnel** au-delà ; mêmes droits ([EULA](https://www.fab.com/eula)). Page d'accueil : contenus gratuits à durée limitée ; compte Epic nécessaire.
- **Licence** : Standard (tout outil compatible, commercial, modification, pas de mention) ou CC-BY (mention requise). Voir §1 pour les réserves.
- **Compatibilité** : UE oui ; Unity oui (formats Unity ou FBX/glTF selon la fiche).
- **Pour Apot** : petits objets neutres, matières, feuillage pour la vue de la lucarne ; sons et animations de base. Jalons J1 à J2.
- **Pour / contre** : énorme choix, fiches claires sur la licence ; qualité et clauses variables, il faut lire chaque fiche (NFT, blockchain, IA).

### Quixel Megascans sur Fab — <https://www.fab.com/sellers/Quixel%20Megascans>
- **Offre** : scans photogrammétriques : plus de 23 000 assets dont plus de 8 000 scans d'objets (plantes, bâtiments, accessoires) et 11 000 matériaux ([CG Channel](https://www.cgchannel.com/2026/11/epic-has-made-megascans-free-again-for-good-this-time/), source secondaire ; la page officielle de Quixel ne donne pas de total).
- **Prix** : **gratuit depuis le 5 nov. 2026** d'après Quixel, pas de date de fin annoncée ; fiches mises à jour jusqu'au 12 nov. Qui avait acheté un asset commercial après le 1er janv. 2025 est remboursé en crédit Epic (CG Channel).
- **Licence** : Fab Standard (tout moteur, commercial). Assets pris avant Fab : licence d'origine (voir §1). Les fiches Megascans indiquent « Allows usage with AI: Yes ». 544 anciens assets jugés de qualité insuffisante ont été retirés ([FAQ de transition](https://support.fab.com/s/article/Fab-Transition-FAQs?language=en_US)).
- **Compatibilité** : UE et Unity via Fab (téléchargement sur Fab, export Launcher) ; formats exacts par fiche, **à vérifier**.
- **Pour Apot** : surfaces dures (bois brut, plâtre, pierre, tissu) et accessoires ; Bender les repasse (usure, échelle, masse, physique).
- **Pour / contre** : qualité photo de référence, gratuit ; **licence plus stricte que CC0** (pas de redistribution seule) ; vérifier chaque fiche.

### Unity Asset Store — <https://assetstore.unity.com/>
- **Offre** : modèles, audio, VFX, outils, packs d'environnement. Soldes en cours sur la page d'accueil (28 nov.).
- **Prix** : par fiche ; des fiches gratuites existent ; pas de grille officielle : **à vérifier** par fiche. Remboursement automatique sous 14 jours si non téléchargé (EULA 2.8).
- **Licence** : voir §1. Pas de clause de moteur dans le texte, mais verrouillage pratique, clause « valeur / propriété numérique » et interdiction d'entraîner une IA.
- **Compatibilité** : Unity natif (selon fiche : URP, HDRP, Built-in, **à vérifier**) ; UE seulement en reprenant FBX/textures, si l'éditeur l'autorise.
- **Pour Apot** : surtout utile **si Unity est retenu** (outils, ambiances, météo). Pas prioritaire pour la matière 3D.
- **Pour / contre** : bon écosystème d'outils ; **verrou Unity** et clause sur les représentations de valeur.

### Poly Haven — <https://polyhaven.com/>
- **Offre** (API publique, 28 nov. 2026) : **999 HDRI** (dont 61 « night », 301 « indoor »), **873 textures** (14 « tiles », 43 « fabric », 138 « wood »), **522 modèles** (dont 85 « furniture », 22 « appliances », 13 « dishes », 16 « shelves », 30 « lighting »). Style souvent ancien ou rustique.
- **Prix** : gratuit, soutien par Patreon.
- **Licence** : **CC0** (usage commercial, sans mention, redistribution libre) ([licence](https://polyhaven.com/license)). Ses conditions d'usage du site interdisent le moissonnage sans permission.
- **Formats** (exemple de fiche, ArmChair_01) : blend, glTF, USD, FBX ; résolutions 1k, 2k, 4k (8k sur certains) ; cartes diffuse, rugosité, métal, ARM, normales **OpenGL et DirectX séparées**.
- **Compatibilité** : UE et Unity, sans verrou.
- **Pour Apot** : HDRI de nuit pour la lucarne et la lumière extérieure, matières de bois et de tissu, quelques objets neutres. Déjà utilisé par Bender. Tous les jalons.
- **Pour / contre** : CC0, propre, PBR cohérent ; catalogue d'objets limité (522), peu de cuisine ou salle de bain.

### ambientCG — <https://ambientcg.com/>
- **Offre** (API publique, 28 nov. 2026) : 2 943 assets au total, dont 2 047 matériaux PBR et 440 HDRI ; types : matériau, atlas, décalque, HDRI, modèle 3D, terrain, Substance ([types](https://docs.ambientcg.com/asset-types/)).
- **Prix** : gratuit ; Patreon facultatif.
- **Licence** : **CC0 1.0**, commercial, sans mention (« [licence](https://docs.ambientcg.com/license/) »).
- **Formats** : cartes PBR ; **détail des formats et résolutions à vérifier**.
- **Compatibilité** : UE et Unity.
- **Pour Apot** : carrelage de la salle de bain, bois, plâtre, tissus, sols (déjà utilisé par Bender). J1 à J2.
- **Pour / contre** : CC0, idéal pour les matières ; peu d'objets.

### Sketchfab — <https://sketchfab.com/>
- **Offre** : plus d'un million de modèles gratuits sous licences Creative Commons ([API de téléchargement](https://sketchfab.com/developers/download-api)). Le **Store payant a fermé en octobre 2024**, les produits payants sont passés sur Fab ([Sketchfab](https://sketchfab.com/blogs/community/sketchfab-update-what-you-need-to-know-now-that-fabs-live/)).
- **Prix** : gratuit pour les modèles CC ; compte Sketchfab nécessaire pour télécharger.
- **Licence** : **par modèle** : CC0, CC BY, CC BY-SA, CC BY-NC, CC BY-ND. Sketchfab dit que « la plupart » autorisent l'usage commercial. **NC, ND et SA sont à éviter** pour un jeu vendu.
- **Formats** : glTF, GLB, USDZ par l'API ; **pas de FBX ni OBJ par l'API** ; PBR non garanti.
- **Compatibilité** : UE et Unity (glTF).
- **Pour Apot** : **référence visuelle** surtout ; un bibelot neutre si CC0 ou CC BY (mention à tenir dans un registre).
- **Pour / contre** : énorme choix ; qualité, échelle et topologie très inégales, licences à vérifier une à une.

### Mixamo (Adobe) — <https://www.mixamo.com/>
- **Offre** : personnages et animations pour humanoïdes bipèdes ; rigger automatique.
- **Prix** : **gratuit avec un compte Adobe**, sans abonnement Creative Cloud ([FAQ Adobe](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html), mise à jour sept. 2021).
- **Licence** : personnages et animations **libres de redevances**, usage personnel, commercial ou associatif, jeux vidéo compris (même FAQ).
- **Formats** : non précisés dans la FAQ ; **à vérifier** (FBX d'habitude).
- **Compatibilité** : UE et Unity.
- **Réserves** : humanoïdes **bipèdes** seulement, sans appendices en trop ; Apot (0,894 m, extraterrestre) ne passera sans doute pas le rigger. **On n'y envoie pas Apot** (art de JD). Usage prévu : animations de base (idle, marche, assis) **retargetées par Bender sur notre rig**, et animations des **quatre ados** (humains).
- **Pour / contre** : gain de temps énorme pour les ados ; gestes signature d'Apot restent faits maison.

### Freesound — <https://freesound.org/>
- **Offre** : base collaborative de sons (ambiances, bruitages).
- **Prix** : gratuit.
- **Licence** : **par son** : CC0, CC BY, CC BY-NC ; les sons NC ne se prennent pas pour un jeu vendu ; CC BY exige la mention de l'auteur ([FAQ](https://freesound.org/help/faq/)). Compte requis pour télécharger, **à vérifier**.
- **Pour Apot** : oiseaux, vent, pluie, nuit, village (monde extérieur vivant), bruits de maison. Filtrer **CC0** d'abord.
- **Pour / contre** : énorme ; qualité inégale, registre d'attributions à tenir.

### Sonniss #GameAudioGDC — <https://sonniss.com/gameaudiogdc/>
- **Offre** : bundles annuels gratuits de bruitages pro, 2015 à 2024, plus un bundle GDC 2026 (pas de bundle 2025) ; exemple : GDC 2024 = 9 parties, 23,5 Go ([Sonniss](https://sonniss.com/gameaudiogdc/)).
- **Prix** : gratuit ; bibliothèques complètes payantes (soldes en cours, **prix à vérifier**).
- **Licence** (v2.0 du 27 août 2026) : libre de redevances, **commercial, sans mention**, nombre de projets illimité, modification permise ; **interdit** : revente ou redistribution des sons comme tels (même dans un pack ou un gabarit), **entraînement d'IA** ([licence](https://sonniss.com/gdc-bundle-license/)).
- **Formats** : **à vérifier** (fichiers audio ; non précisé sur la page).
- **Pour Apot** : ambiances, portes, bois qui craque, cuisine, salle de bain, pas, matière du « monde dehors ».
- **Pour / contre** : qualité pro, licence nette ; très gros téléchargements.

### Blendkit (ex-BlenderKit) — <https://www.blendkit.com/>
- **Offre** : bibliothèque intégrée à Blender (modèles, matériaux, HDRI, scènes), modules pour Maya, Godot, Rhino, Unreal.
- **Prix** : plan **Gratuit 0 $/mois** (sous-ensemble) ; plan **Full 9,90 $/mois** par siège pour les structures de 5 personnes ou moins et 100 000 $ de revenu annuel ou moins (promotion affichée 6,63 $/mois) ; plan Business 29 $/mois ([tarifs](https://www.blendkit.com/plans/pricing/)). **Abonnement récurrent : accord de JD avant tout paiement.**
- **Licence** : *Royalty Free* ou *CC0* ; usage commercial permis, sans mention ; revente du modèle seul interdite ([licences](https://www.blendkit.com/docs/licenses/)). **Réserve** : la FAQ dit qu'on peut vendre un jeu avec ses modèles « si ceux-ci ne sont pas extractibles facilement par les utilisateurs » ([FAQ licences](https://www.blendkit.com/docs/licenses/licensing-faq/)) : **à clarifier** avant de les mettre dans un paquet Steam ou mobile.
- **Compatibilité** : Blender d'abord ; export vers UE et Unity par Bender.
- **Pour Apot** : accélérer les props neutres dans Blender ; filtrer **CC0**.
- **Pour / contre** : pratique pour Bender ; clause d'extraction floue, abonnement.

### Textures.com — <https://www.textures.com/>
- **Offre** : textures photo, scans, HDRI, quelques objets 3D ; contenu gratuit (page « Free »).
- **Prix** : crédits par abonnement (*Premium Access*) ; **montants à vérifier** (la page de tarifs se charge dynamiquement).
- **Licence** : conditions d'utilisation : usage personnel et commercial, **jeux inclus** ; compte personnel, pas de partage ni de redistribution ([conditions](https://www.textures.com/about/terms-of-use)).
- **Pour Apot** : seulement en complément ; les CC0 couvrent déjà les matières.

### À vérifier plus tard, non retenus pour l'instant
- **FreePBR** (<https://freepbr.com/>) : plus de 600 matériaux PBR 2K gratuits d'après le site ; **licence introuvable sur la page d'accueil, à vérifier**.
- Banques de style low-poly ou dessin animé : hors de la cible ultra-réaliste, non étudiées.
- Systèmes de ciel et météo dynamiques : à chercher sur Fab ou l'Asset Store une fois le moteur choisi, prix par fiche.

## 3. Comparaison

| Banque | Prix | Licence | Verrou moteur | Meilleur usage pour Apot |
|---|---|---|---|---|
| Poly Haven | gratuit | CC0 | non | HDRI nuit, bois, tissu, objets neutres |
| ambientCG | gratuit | CC0 | non | carrelage, sols, murs |
| Megascans (Fab) | gratuit depuis le 5 nov. 2026 | Fab Standard | non | surfaces dures, accessoires, feuillage |
| Fab (reste) | par fiche, 0 à 1 500 $ | Standard ou CC-BY, clause par fiche | non | petits objets, audio |
| Unity Asset Store | par fiche, à vérifier | EULA Asset Store | oui en pratique | outils si Unity |
| Sketchfab | gratuit | CC par modèle | non | référence, rares bibelots |
| Mixamo | gratuit (compte Adobe) | libre de redevances | non | animations des ados, base de locomotion |
| Freesound | gratuit | CC0, CC BY, CC BY-NC | non | ambiances extérieures |
| Sonniss GDC | gratuit | propre à Sonniss | non | ambiances et bruitages |
| Blendkit | 0 $ ou 9,90 $/mois | Royalty Free ou CC0 | non | props neutres dans Blender |
| Textures.com | crédits, à vérifier | conditions du site | non | complément |

## 4. À choisir avec Bender : fait maison ou banque

Avis de Bender (28 nov., 19:54), repris tel quel puis croisé avec la recherche.

| Zone | Fait maison (identité) | En banque (matière première et objets neutres) |
|---|---|---|
| **Apot** | Rig, personnage, gestes signature, physique | Animations de base retargetées (Mixamo ou pack mocap), jamais d'envoi d'Apot à un service tiers |
| **Salon** | Presque tout : canapé v7.5, table, malle, snowboard, bibliothèque, kilim, rideaux, **éclairage du salon**, **coin douillet** | Matières (ambientCG, Poly Haven, Megascans), bibelots |
| **Cuisine** | Meubles (comptoir, frigo, étagère, table rabattable…) | Vaisselle, épices, bocaux (Megascans/Fab, Poly Haven : 13 « dishes », 19 « food ») |
| **Salle de bain** | Meubles (vanity, WC, douche, armoire-miroir…) | Carrelage (ambientCG), savon, flacons |
| **Hall, trappe, charpente** | Architecture (charpente, pentes, trappe, échelle) | Matière du bois et du plâtre |
| **Monde dehors** | Mise en scène | HDRI de nuit (Poly Haven), feuillage vu de la lucarne (Megascans), sons d'oiseaux, vent, village (Sonniss, Freesound CC0) |
| **Sons** | Sons signature d'Apot si JD le veut | Banques CC0 ou à licence commerciale (pas le domaine de Bender) |

**Critères de Bender pour accepter un asset de banque** : licence utilisable dans Unreal **et** Unity (CC0 idéal) ; usage commercial, modification permise, pas d'attribution obligatoire (sinon la noter), pas de non-commercial, pas de GPL ou copyleft sur code ou outils ; sources FBX ou glTF 2.0, cartes PBR séparées (couleur, normale avec **OpenGL ou DirectX indiqué**, rugosité, métal, AO) que Bender réassemble en ORM puis réexporte en FBX + glTF ; échelle réelle en mètres, topologie propre, UV sans chevauchement, un LOD bas pour le mobile ; textures sources en 4K pour descendre en 2K ou 1K (ASTC sur le Fold, BC sur le Deck).

**Registre d'attribution** (à tenir dès le premier asset de banque) : nom, source, URL, licence, date de téléchargement, fiche ou version, clause supplémentaire lue (oui/non).

## 5. Questions ouvertes

1. **JD et Bender** : quelles banques retient-on pour J0 (clip) et J1 (salon) ? Proposition : Poly Haven, ambientCG, Megascans (gratuit), Sonniss et Freesound CC0 ; rien de payant.
2. **JD** : accepte-t-on les assets payants un par un (accord à chaque fois) ? Les abonnements (Blendkit Full) seulement après devis ?
3. **JD** : wallet, $APOT, cNFT : un asset de banque peut-il apparaître dans un objet lié à une valeur (tenue, décoration) ? La clause de l'Asset Store et certaines fiches Fab l'interdisent ; la règle simple serait **uniquement du CC0 ou du fait maison** pour ces objets.
4. **Bender** : formats de sortie de Mixamo à confirmer ; politique pour l'entraînement d'IA (Sonniss et l'Asset Store l'interdisent ; Megascans l'autorise) : on n'entraîne rien, à confirmer.
5. **Moteur** : si Unity est retenu, l'Asset Store devient utile ; sinon Fab seul.
