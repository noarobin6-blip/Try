# Garder les gens jusqu'au bout : la méthode @mrmars30, décortiquée (30/12/2026)

**L'essentiel : il ne raconte pas une histoire, il fait construire quelque chose au spectateur, et chaque solution crée un nouveau problème.** On ne part pas, parce qu'il y a toujours un problème ouvert.

## 0. Comment cette étude a été faite
Les **six vidéos de sa fiche publique** ont été regardées en entier, transcrites mot à mot et mesurées (coupes, mouvement, silences) le 30/12/2026. Compte : 24 500 abonnés, 894 000 j'aime. Sa biographie dit : **« Je fais ces vidéos 3D avec Claude »**. Même outil que nous.

## 1. Ses chiffres et sa structure (mesurés)
| Vidéo | Vues | J'aime | Mots/min | Problèmes | Écart moyen | Coupes franches | Le réel arrive à |
|---|---|---|---|---|---|---|---|
| Puits | 599 800 | 9,7 % | 239 | 4 | 10 s | 0 | 91 % |
| Immeuble | 566 400 | 8,2 % | 206 | 6 | 18 s | 2 | 78 % |
| Snack-bar | 414 800 | 5,3 % | 233 | 6 | 11 s | 0 | 84 % |
| Jardin-pays | 242 900 | 6,8 % | 216 | 7 | 12 s | 0 | 79 % |
| Source chaude | 70 400 | 4,0 % | 229 | 7 | 10 s | 1 | 75 % |
| Spitfire | 33 400 | 5,1 % | 242 | 5 | (récit) | 1 | 93 % |

**Ce que ça dit (six vidéos : des pistes, pas des lois)**
- **La beauté ne décide pas.** Le Spitfire est son image la plus réaliste et fait le moins de vues (33 000). Le snack-bar est rudimentaire et en fait 415 000.
- **« Tu » bat « elle ».** La seule vidéo qui raconte l'histoire de quelqu'un est la dernière. C'est ce que nous faisions.
- **Une promesse absurde et enviable** (tour-toupie, bar dans la piscine, puits géant) bat une promesse banale (un bain dans des rochers).
- Peu de commentaires (7 à 168) : ce n'est pas le débat qui porte ces vidéos. Le temps de visionnage est l'explication la plus probable ; lui seul peut voir sa courbe.

## 2. La formule
**Phrase 1 :** « Tu [geste simple] et t'as [résultat génial]. » **Phrase 2, avant 5 s :** « Sauf que… »
- *Tu fais tourner un immeuble comme une toupie, et t'as un appart avec vue sur toute la ville. Sauf qu'à cette vitesse…*
- *Tu creuses un trou dans le désert jusqu'à l'eau et t'as un puits. Sauf que l'eau…*
- *Tu poses une clôture autour de ton jardin et tu déclares ton indépendance. Et voilà, t'as ton propre pays. Sauf que pour la France…*
- *Si tu jettes une table de pique-nique dans ta piscine, t'as un snack-bar. Mais dès que tu t'appuies dessus…*

**Le moteur, répété 4 à 7 fois :** Mais [catastrophe visible] → Alors tu [geste concret] → (« Ça, c'est une vanne. »)
**La fin :** « ça existe vraiment » (entre 75 et 93 % de la vidéo) → un détail dingue → un gag → « Félicitations, t'as construit… » (3 vidéos sur 6).

## 3. Pourquoi on reste
1. **La boucle jamais fermée** : un nouveau problème toutes les 8 à 18 s en moyenne, juste après la solution.
2. **« Tu »** : le spectateur est le constructeur. Partir, c'est laisser son chantier en plan.
3. **Un seul décor qui se transforme.** 0 à 2 coupes franches en 90 s : la caméra vole, plonge, traverse les murs. L'œil n'a jamais de moment pour décrocher, et on voit l'objet grandir.
4. **La vue en coupe** : sol tranché au premier plan, eau transparente. On voit ce qui est caché.
5. **L'image montre le mot prononcé**, à l'instant où il est prononcé.
6. **La catastrophe est montrée et drôle** : le canapé vole, le père prend l'eau.
7. **Nommer après avoir montré** : « Ça, c'est une pompe de relevage. » On se sent intelligent.
8. **Une comparaison du quotidien par idée** : toupie, torchon, pile de crêpes, périph à 18 h.
9. **Un personnage ordinaire qui subit tout** (Paul, ton père, le chien compté comme citoyen).

## 4. Fiche technique
| | Lui | Nous |
|---|---|---|
| Durée | 84 à 103 s | 75 à 95 s (plus d'une minute, seuil de rémunération TikTok) |
| Débit | 206 à 242 mots/min | 205 à 235 |
| Mots | 328 à 352 | 290 à 350 |
| Phrases | 7 à 11 mots en moyenne | ≤ 11 en moyenne |
| Caméra | mouvement presque permanent, élans entre deux idées | pareil |
| Sous-titres | au centre, 55 % de la hauteur, 1 mot (puis 2 à 3 mots, mot-clé vert) | 1 à 3 mots, mot-clé jaune |
| Repères dessinés | flèche, croix rouge, « 0 mm », « 11 », silhouettes blanches | pareil |
| Voix | homme jeune, ton de copain, tutoiement, « y a », « t'as » | notre voix « guide » |

## 5. Avec quoi c'est fait
De la vraie 3D calculée, pilotée par Claude selon sa biographie. Le logiciel exact n'est pas donné. Un ancien animateur de Zack D. Films décrit [Blender et des modèles réutilisés](https://supersets.chrisreillyportfolio.com/zackdfilms.php), et [un guide publié](https://theaieditpro.com/3d-explainer-shorts-claude-5-6/) conseille Three.js ou Blender. **Donc : gratuit, faisable ici, sans mains déformées, et chaque pièce resservira.**

## 6. La chaîne de fabrication
1. **Sujet** : une chose réelle qui paraît impossible, avec au moins 4 problèmes physiques et une fin étonnante. Deux sources lues.
2. **Fin d'abord** : les deux révélations, puis les problèmes à rebours.
3. **Texte** : `python3 studio/verifier_script.py histoires/x.json` refuse tout texte hors des règles.
4. **Voix** : toujours la même, vive ; elle sert d'horloge.
5. **Plans** : un par phrase au maximum, puisés dans la bibliothèque 3D (sol, eau, personnage, grue, engrenages, coupe).
6. **Rendu, bruitages, sous-titres**, puis contrôle image et son.
7. **Mesure à 24 h** : vues, durée moyenne, seconde où les gens partent. On garde la forme des trois meilleures.

**Notre part, pour ne pas être une copie :** nos sujets, nos textes, notre personnage (Gégé, qui veut juste manger sa raclette tranquille), notre palette. TikTok ne rémunère que l'original, et reprendre ses sujets nous mettrait en concurrence directe avec lui.

## 7. Sujets candidats (faits à vérifier avant écriture, sauf le n° 1)
1. **Roue de Falkirk**, Écosse : une grande roue pour bateaux *(vérifié, texte écrit)*
2. Plan incliné d'Arzviller, Moselle : un bateau qui monte la montagne
3. Wuppertal, Allemagne : un train accroché par le toit
4. Aéroport du Kansai, Japon : une piste sur une île qui s'enfonce
5. Gibraltar : une route qui traversait la piste d'atterrissage
6. Pont transbordeur : un pont sans route
7. Tunnel de l'Øresund : un pont qui plonge dans la mer
8. Maison qui se retourne pour suivre le soleil : le Heliotrop, Allemagne
9. Ville enterrée de Coober Pedy, Australie
10. Barrage de l'Escaut oriental, Pays-Bas : fermer la mer

## 8. Limites de cette étude
Six vidéos seulement, toutes récentes (14 au 28 décembre) : l'âge fausse un peu la comparaison des vues. Les courbes de rétention sont privées. Transcription automatique, donc à un ou deux mots près. Ses vidéos ont servi à l'analyse et ne sont ni réutilisées ni conservées dans le dépôt.

## 9. Fabriquer un film avec l'atelier (rodé le 30/12/2026 sur « La grande roue à bateaux »)
1. `histoires/x.json` (voix « guide »), puis `python3 studio/verifier_script.py histoires/x.json`.
2. `voix_qwen.py histoires/x.json`, puis `python3 studio/atelier/voix.py x` : phrases et mots minutés. Réécouter par transcription ; réécrire toute phrase mal comprise.
3. `studio/atelier/films/x.js` : un seul décor, tout en fonction du temps, tableau `W` des caméras. Reprendre `kit.js` (personnage, eau, engrenages, étiquettes, gerbes).
4. `apercu.sh x planche.jpg 8 "t,t,t"` : 16 images en 6 s. Corriger les cadrages avant tout rendu.
5. `films/x_son.py` (bruitages calés sur les mots, musique), `titres.py x`, `film.sh x` (76 s de film en 7 min), `couverture.py`.
À surveiller : l'objet dont on parle est dans le cadre au moment du mot ; rien ne le cache ; première image déjà en action.

## 10. Demande du 30/12/2026 (matin) : plus simple, plus proche, voix plus claire
- **Sujet compris en une seconde**, sans mécanique : un besoin du quotidien (avoir trop chaud), une idée folle (creuser sa maison).
- **Coupe frontale** du début à la fin : la façade de terre est à z = 0, on voit tout.
- **Phrases de 11 mots en moyenne**, 280 mots, une seule idée par phrase.
- **Voix « copain7 »** (synthèse originale, pas un clone) : choisie parmi huit parce que son registre mesuré est voisin de la référence (145 Hz et 11 demi-tons de mélodie, contre 152 et 11). Vitesse 1,05, présence ajoutée au mixage. À garder pour toute la série.
- **Humains aux proportions réelles** (`K.humain`), Gégé compris. Matières naturelles à bruit doux : jamais de texture pixelisée ni de motif régulier ; vérifier en 1080 × 1920 avant le rendu.

## Marque (proposée le 30/12/2026)
Nom **Sauf quoi ?!**, identifiant `saufquoi` (paraissait libre sur TikTok et YouTube ; secours `saufquoi.fr`). Photo : `univers/marque/sauf_quoi_photo.png`, faite par `studio/atelier/films/smiley.js`. Le « Sauf que » de chaque vidéo devient la signature ; ne pas utiliser « Sauf que » seul, déjà pris.

## 11. Musique (demande du 30/12/2026 : « addictive pour les oreilles »)
- **Abandonné** : la boucle de 16 notes synthétisée par `son.py` (jugée mauvaise par la personne propriétaire).
- **Composer** : `histoires/themes_musique.json` → `studio/composer.py` (ACE-Step 1.5, licence MIT, gratuit, 30 s de calcul par morceau). Un motif de quatre notes dès la première seconde, répété, avec réponse ; 98 à 124 temps/min ; structure en balises.
- **Préparer** : `theme.py morceau.wav dossier` (batterie, basse, mélodie et grille des temps), avec l'environnement qui contient demucs.
- **Raconter avec** : `THEME=dossier python films/x_son.py` : intensité 0 sur les problèmes (mélodie étouffée, plus de batterie), retour à plein sur un temps quand la solution arrive. `remixer.sh film dossier sortie.mp4` change la musique sans refaire les images.
- **Repères mesurés** : référence à 112 temps/min, accompagnement 12 dB sous la voix ; nous, 16 dB (la personne propriétaire a trouvé 10 dB trop fort le 30/12). Étude Jakubowski 2016 (airs qui restent en tête) : tempo plutôt rapide, contour simple et courant, plus quelques sauts ou notes répétées inhabituels.
- Toujours vérifier que le son a réellement changé (écart mesuré avec l'original) avant l'envoi.
- **Thème de la série : `univers/musique/afro.mp3`** (n° 6, choisi le 30/12). `THEME=sorties/themes/afro` ; à recréer avec `theme.py` si le dossier manque.
- **Personnage connu** : demander tout de suite une photo de la tenue la plus célèbre ; ouvrir sur la pose exacte de cette photo, puis faire basculer le décor.

## 12. @laplanque3d (YouTube Shorts, extrait de 10 s montré le 30/12/2026) : ce qu'il a de mieux
- **Danger de mort en 2 secondes** : « Si tu sautes dans ta piscine pour semer des soldats… ». Nous : un besoin de confort.
- **Chaque phrase aggrave** : caché → apnée → ils mitraillent l'eau → tu creuses. Quatre rebondissements en 10 s (3,5 mots/s).
- **« Tu » de bout en bout**, et un fantasme : avoir une planque secrète.
- **Vrais corps, mouvements capturés** (courir, plonger, viser, creuser) ; nous : pantins.
- **Un seul plan frontal en coupe**, la caméra descend avec le personnage ; aucune coupure, aucune seconde figée. Nous : 20 changements de vue.
- **Matières réelles** (tuiles, carrelage, reflets d'eau, terre). Sous-titres en capitales, plus gros, mot-clé coloré qui change de couleur.
### Ce que nous avons désormais (gratuit, monétisable)
- **Humains réalistes** : Microsoft Rocketbox en GLB (licence MIT, `codepawl/rocketbox-avatars-glb`, 140 personnes dont soldats, police, pompiers) et `rocketbox-motions-glb` (gestes, danse, attente). Fichiers dans `studio/modeles/humains/` (non versionnés). Dans un film : première ligne `// modeles: male-adult-10, military-male-01, m-dancing-silly`, puis `GLB[nom]`.
- Matières CC0 : polyhaven.com, ambientcg.com. Objets CC0 : `codepawl/quaternius-glb`.
- Il manque courir, nager, creuser, viser : à chercher en capture libre (CMU) ou à animer sur le squelette Bip01.
- Jamais de modèle réaliste pour une personne réelle : elle reste en cartoon.
### Règle pour le prochain film
« Si tu… » + danger, un seul décor en coupe, la caméra suit, un rebondissement toutes les 2 à 3 s, vrais humains.

## 13. Voix jouée (30/12/2026 : « beaucoup plus humaine et chaude, en changeant des intonations »)
- `studio/voix_jouee.py` (VoxCPM2, Apache 2.0, gratuit) : chaque scène porte un champ `jeu` (intention en anglais) ; deux prises au moins, la meilleure est gardée (texte reconnu, même empreinte vocale, mélodie, débit).
- Voix `complice` (B) : **film de Dubaï uniquement**. Voix `chaude` (C) disponible, pas encore validée. Demander avant d'en choisir une pour la série.
- Ne plus couper les respirations ni égaliser le volume phrase par phrase ; bruitages plus bas sous la voix.
- **Contrôler à part les deux premières secondes** : premier mot net, jamais marmonné.
- Changer seulement l'ouverture : décaler les phrases d'un nombre entier d'images et réutiliser les images existantes.

## 14. Recette « une seule question » (film du trou, 30/12/2026)
- Un objet perdu, une question posée à la 5e seconde (« le truc sans lequel il peut pas vivre »), réponse aux trois quarts, puis une conséquence (le gel explose) et le fait réel.
- **Un décor vertical unique**, la caméra suit ; compteur à l'écran (`prof()` dans le film + `compteur.py`) : il sert de barre de progression.
- Un gag qui évolue à l'image (la crête s'effondre) ; fin en boucle sur la première image.
- **La couverture ne donne jamais la réponse.** Vérifier qu'aucune particule ne passe devant l'objet révélé.
- `freezedetect` doit rester muet jusqu'à la dernière seconde : la conclusion doit bouger autant que le reste.
- Personnage réutilisable : `studio/atelier/julien.js` (`K.julien(scène)`).

## 15. Retour du 30/12/2026 sur le film du trou : « on suit pas, on ne comprend pas où ça va »
- Défaut : des épisodes qui se suivent (« et puis… et puis… ») sans se causer ; un problème de départ qui ne concerne personne.
- **Règle désormais obligatoire** : un problème que tout le monde connaît, montré dès la première image → une solution → **cette solution crée le problème suivant** → et ainsi de suite, de plus en plus gros → retour au problème du début, en pire.
- Test avant d'écrire la mise en scène : entre deux phrases, on doit pouvoir dire « donc » ou « mais », jamais « et puis ».
- Un seul lieu, un seul but (dormir), une échéance (7 h). Bandeau en haut : PROBLÈME (rouge) / RÉGLÉ (vert), `bandeau.py`.
- Vérifier que l'histoire se comprend sur la planche d'images **sans le son**.
- **Pas besoin d'histoire vraie** (dit le 30/12) : le fait réel à la fin n'est plus obligatoire, surtout s'il coupe l'action. Préférer tenir la promesse du début (l'échéance annoncée) et boucler.
