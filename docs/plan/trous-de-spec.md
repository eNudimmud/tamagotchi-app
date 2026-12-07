# Trous de spec relevés pendant la ligne de nuit (questions, sans réponse)

> **Révision moteur (JD, t652u, 7 déc. 2026, Europe/Zurich).** Le moteur est **Unity 6 + URP**, un seul projet, deux paliers de qualité : **PC haut** (URP poussé : Adaptive Probe Volumes / lumière indirecte, ombres douces haute résolution, SSAO, post-traitement, Forward+) et **mobile** pour Android (Fold), éventuellement le web plus tard. Cette décision remplace celle du 6 déc. (t623u, Unity 6 + HDRP 17.3). Motif : d'après la doc Unity, HDRP ne prend en charge ni Android ni WebGL. Unreal n'est pas retenu. Les détails techniques URP du 29 nov. (assets URP, `UniversalRendererData`, Shader Graph URP, paliers `Apot_High` / `Apot_Mobile`) sont de nouveau le cadre d'implémentation. Le PWA / three.js reste abandonné ; un build Unity WebGL reste une cible possible plus tard.


*29 nov. 2026 (Europe/Zurich), écrit par Apot (ligne de nuit, unité A5). Chaque trou est posé comme une **question**, avec ses sources (fichier et section). **Aucun n'est tranché ici.** Les questions déjà posées au [plan §11](plan-de-developpement.md) (hauteur, sortie du grenier, ECG capuche baissée, dépôt privé, version d'Unity, « Pièces de la capsule ») ne sont **pas** reprises : elles y restent ouvertes.*

**Abréviations** : **plan** = [`plan-de-developpement.md`](plan-de-developpement.md) ; **spec** = [`apot-tamagotchi-design.md`](../design/apot-tamagotchi-design.md) ; **10 min** = [`apot-first-10-minutes.md`](../design/apot-first-10-minutes.md) ; **A04** = [`04-comportement-apot-llm-memoire.md`](../architecture/04-comportement-apot-llm-memoire.md). Les numéros servent de renvoi dans [`backlog-j1.md`](backlog-j1.md) et le [brief de session](brief-session-greybox-10min.md).

## Touchent J1 (la tranche verticale)

**1. Où se joue la mission « Cache-toi des enquêteurs » dans J1 ?**
- plan §3, ligne J1 : la mission fait partie de J1.
- 10 min §4 (tableau des 16 scènes) : aucune scène ne la place ; la scène 9 a un « Chut ! Ma mère ! », pas des enquêteurs.
- spec §4.5.1 (boucle de la mission) et §11 (phase 1, MVP) : la mission est décrite et rangée dans la phase 1.
- *Question* : dans J1, la mission vient-elle après les 10 minutes (premier niveau), dans l'une des 16 scènes, ou au début de J2 ?

**2. J1 est « toujours scripté » : qu'en est-il du moment de grand modèle (scène 14) ?**
- plan §3, ligne J1 : « Toujours scripté, sans compte ni paiement à ce stade ».
- spec §2.1 (« Onboarding jouable ») : « tout est scripté sauf **un** moment de grand modèle ».
- 10 min §4 scène 14 : un seul appel au grand modèle, avec repli sur la banque.
- A04 §9 : étape 2 avec **faux serveur** ; étape 7, serveur réel et LLM après le go de JD.
- *Question* : pour J1, la scène 14 tourne-t-elle sur la banque de variantes seule, sur un faux serveur, ou sur un vrai modèle ?

**3. Le tirage de la première boîte se fait-il côté serveur dans J1 ?**
- 10 min §4 scène 11 : « tirage côté serveur, table publiée » ; 10 min §6 (« Tech ») : « tirage serveur avec table publiée ».
- plan §3, ligne J1 : « sans compte ni paiement ».
- *Question* : J1 embarque-t-il un serveur minimal pour le tirage, ou un tirage local avec la même table (spec §4.7) pour la tranche ?

**4. Quel délai de repli pour le grand modèle à la scène 14 : 2 s ou 6 s ?**
- 10 min §4 scène 14 : « Au-delà de 2 s ou si l'IA est coupée » ; 10 min §6 : « un point d'appel grand modèle avec repli en 2 s ».
- plan §3, ligne J2 : « repli en 2 s ».
- A04 §4.1 : latence visée de la couche 5 « ≤ 6 s [HYPOTHÈSE] » ; A04 §4.3 : « un délai d'attente **dur** de 6 s ».
- *Question* : la scène 14 garde-t-elle 2 s, ou suit-elle le délai de la couche 5 d'A04 ? Les deux valeurs sont des hypothèses non mesurées.

**5. Que veut dire « premier mot appris » dans J1 ?**
- plan §3, ligne J1 : « premier mot appris ».
- spec §2.1 : le crochet de fin est « un premier mot à apprendre **demain** » ; spec §2.2 (Jour 1, matin) : elle ressort « un mot appris la veille ».
- 10 min §4 scène 16 : aparté « la fille aux taches veut m'apprendre un mot. demain. » ; scène 13 : elle apprend le **prénom** du joueur.
- *Question* : dans J1, le « premier mot appris » est-il le prénom du joueur (scène 13), un mot enseigné pendant la tranche, ou le mot promis pour le lendemain ?

**6. La sauvegarde de J1 demande-t-elle un compte ?**
- 10 min §4 scène 15 : « Sauvegarder (passkey ou email) » et « Plus tard ».
- plan §3, ligne J1 : « sans compte ni paiement à ce stade ».
- A04 §2 : sauvegarde locale `ApotSave` (JSON).
- *Question* : dans J1, le bouton « Sauvegarder » fait-il seulement une sauvegarde locale, ou ouvre-t-il déjà le compte (passkey ou email) ?

## Alignement de texte (aucun choix de design)

**7. Restes de l'ancien choix de moteur dans le doc des 10 minutes.**
- 10 min §6 (« Tech ») : « moteur : Unreal ou Unity, §1.8 » ; 10 min §7 question 3 : « Moteur : Unreal vs Unity […] À trancher avec Bender ».
- plan §5 et décisions enregistrées : Q39 clos puis révisé, **Unity 6 + URP**, deux paliers (t652u, 7 déc. ; URP le 29 nov. ; HDRP t623u du 6 déc. remplacé) ; 10 min §1.8 est déjà réécrit pour Unity.
- *Question* : peut-on aligner ces deux passages sur la décision (texte seulement, sans autre changement), ou JD préfère-t-il les garder comme trace ?

**8. Où est écrite la mesure d'abandon par scène ?**
- plan §2, consigne 7 : « La mesure d'abandon par scène est déjà dans la spec ».
- La spec ne la mentionne pas ; elle est dans 10 min §6 (« Tech ») : « mesures d'abandon par scène ».
- *Question* : corriger le renvoi du plan vers le doc des 10 minutes, ou ajouter la mesure à la spec ?
