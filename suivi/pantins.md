# Référence @dreadarchives1 : ce que c'est, et comment on le fait (analyse du 28/12/2026)

## Chiffres (vidIQ, 28/12)
El Silbón 36,7 M de vues, 5,3 M de j'aime (20/12, 170 s) · Hachishakusama 6,9 M (177 s) · Rougarou 5,8 M (155 s) · La Llorona 5,6 M (179 s) · Kunekune 2,1 M · les plus faibles : 0,8 à 1,2 M.
Quatre vidéos vues image par image, deux retranscrites.

## Technique (déduite des images, la personne n'a pas publié sa méthode)
- **Pas de vidéo générée** : personnages vectoriels à membres articulés, décors en couches qui glissent, liseré de lumière, grain léger, vignette. 30 im/s, mouvement permanent.
- Les guides décrivent cette famille : pantins SVG à pivots, animés par du code (Remotion + assistant de code). Ici : `studio/pantins/moteur.js` (canvas Node), environ 20 images par seconde sur processeur.
- Sous-titres : 2 ou 3 mots, mot actif en couleur, mots à venir grisés, aux trois quarts de l'écran.

## Structure (la même à chaque fois, 2 min 15 à 3 min, environ 390 mots, 2,3 à 2,5 mots/s)
1. **0-10 s : une règle paradoxale** dite sur la créature déjà en mouvement (El Silbón : 2,5 s de sifflement avant le premier mot).
2. **10-15 s : fiche d'identité** de la créature (nom, surnom, jauge de danger, lieu).
3. **15-30 s : le narrateur, invité chez un ami**, et une grand-mère ou un grand-père qui pose les règles. Trois objets sont montrés : ils serviront tous.
4. **30-70 s : l'origine**, dans un **autre style graphique** (théâtre d'ombres, quilt, estampe) lié à la région.
5. **70-125 s : la nuit**. Les bruits d'abord, la créature vue par une fente, un détail physique, un comptage.
6. **125-145 s : l'objet du début sauve**, en trois gestes.
7. **145-170 s : le matin**, tout semble réglé ; un objet rapporté change le sens. Dernière phrase = la règle du début, qui se retourne contre nous.
- Phrases de 4 à 10 mots, au passé simple parlé, sans adjectif inutile. Émotion jamais nommée.

## Ce qu'on garde, ce qu'on change
- On garde la méthode et la structure. On ne reprend ni leur narrateur au bonnet jaune, ni leurs histoires, ni leurs dessins, ni leur mise en page de fiche au trait près.
- À nous : **les légendes françaises**, une palette crépuscule bretonne, le conteur, un narrateur en ciré jaune et marinière.

## Histoires à faire (vérifier la légende à la source avant d'écrire)
L'Ankou (Bretagne, à sortir avant le 31/12) · les lavandières de la nuit (Bretagne) · la bête du Gévaudan (Lozère) · la dame blanche (routes) · le Drac (Rhône) · la Tarasque (Provence) · le loup-garou du Poitou · Mélusine · le père Fouettard (Lorraine) · le lutin de Normandie

## Ankou, source
Anatole Le Braz, *La Légende de la mort* : le dernier mort de l'année, dans chaque paroisse, devient l'Ankou de l'année suivante ; sa charrette grince ; elle annonce une mort.

## Marque (proposée le 28/12/2026)
Nom : **Minuit moins une**, identifiant `minuitmoinsunefr` partout (libre en apparence sur TikTok et YouTube le 28/12 ; `minuitmoinsune` est pris). Slogan : « Les légendes de France, avant que ça sonne. » Images : `node studio/pantins/profil.js sorties/marque` ; photo générale (lune-horloge) : `profil_general.js`.

## Fabriquer une légende (chaîne validée avec « L'Ankou », 137 s, 50 plans)
1. `histoires/<nom>.json` (répliques) ; voix : `studio/voix_qwen.py` ; musiques : `studio/composer.py` (modèle à retélécharger, 11 Go).
2. `studio/pantins/son_<nom>.py` : écrit `son.wav` et `temps_<nom>.json` (instants des mots, volume de la voix pour les bouches).
3. `studio/pantins/film_<nom>.js` : une liste de plans par réplique. `plans 0.6` puis `vues …` pour contrôler une image par plan ; `rendu sortie.mp4 début fin` en 4 morceaux.
4. Réutilisables : `persos.js` (7 personnages), `decors.js` (maison, intérieur, côte, phare, neige, obscurité percée par les lumières), `lande.js`, vitrail et valse dans `film_ankou.js`.

### Identité retenue le 28/12/2026
La personne propriétaire veut une identité sympa, liée à toutes les vidéos, hors du thème « minuit » : **Petit Froussard**, pseudo `petitfroussard` ; mascotte : le narrateur en ciré jaune et un monstre gentil (`node studio/pantins/mascotte.js sortie.png`).

## Codes ajoutés avec « La Dame blanche » v2 (28/12/2026)
Fiche de la créature, origine dans un autre style (papier découpé : `papier`, `origine1-3` dans `film_dame.js`), accroche en trois éclairs, créature toujours en mouvement (`folle`), caméra portée et coup de zoom à chaque coupe. Réutilisables : `calque` (spectres, reflets), `pluie3d`, `foudre`, `givre`, `dessus` (dérapage vu du ciel), `fiche`.

## « La lavandière de la nuit » (29/12/2026)
Source lue : Le Braz, *La Légende de la mort* (éd. annotée par Dottin, t. II, conte CIV « Celle qui lavait de nuit », conté à Plougastel-Daoulas en 1890 ; texte numérisé sur archive.org, `lalgendedelamo02lebruoft`). Authentique : la femme de nuit propose son aide, il faut ranger (trépied au clou, balai tête en bas, eau des pieds jetée), et les objets lui répondent qu'ils ne peuvent pas ouvrir. Inventé : le doudou, la chaussette, l'assistant vocal.
Réutilisables dans `film_lavandiere.js` : `laveuse`, objets à visage (`trepied`, `balai`, `flaque`, `chaussette`, `enceinte`), `lavoir`, `salle` (intérieur avec lumière réglable), `perron` (tempête, géante derrière la maison).

## Règles de script demandées par la personne propriétaire (29/12/2026)
- **Plus de fiche de présentation de la créature** : elle casse l'élan. (Annule ce point dans la structure relevée plus haut.)
- **Aucun moment de mou.** Chaque réplique doit apporter un danger, une question ou un rire ; sinon on la supprime. Pas de mise en place : on commence au milieu du danger, on explique après, en deux répliques au plus.
- Dire l'enjeu dans la première phrase (« si elle entre, elle m'essore »). Une aggravation toutes les 5 à 8 secondes. Fausse victoire, puis rechute. L'objet de la chute est montré juste avant de servir. Finir sur l'action, sans morale.

## Série « Légendes de France » (demandée le 29/12/2026 pour créer une tendance)
- Une région, une vraie légende. Accroche d'abord ; puis, en 2 s environ, la carte s'allume sur la région et le conteur calme dit « C'est une vraie légende bretonne » (`CARTE.signature`, réplique marquée `"calme": 1`). Fin : « Et chez toi... c'est quoi, la légende ? » (`CARTE.question`).
- Mot-dièse commun : `#legendesdefrance`. Les régions citées en commentaire donnent les épisodes suivants (« tu as dit Alsace… »).
- N'écrire « vraie légende » que si la source a été lue ; ajouter une zone dans `ZONES` pour chaque nouvelle région.
- Faits : La Dame blanche (partout), La lavandière (Bretagne). À relier à la série : L'Ankou (Bretagne), la Bête du Gévaudan (Lozère).

## « Lou Drapé » (Camargue, 29/12/2026) : l'épisode qui fait peur
Source lue : Collin de Plancy, *Dictionnaire infernal* (éd. 1818 et suivantes, archive.org `bub_gb_DotbAAAAQAAJ`), article « Drapé » : cheval fabuleux d'Aigues-Mortes qui ramasse les enfants égarés, croupe qui s'allonge « jusqu'à contenir cinquante et cent enfants, qu'il emporte on ne sait où ». D'après Wikipédia (sources secondaires, non lues directement) : blancheur, promenade nocturne autour des remparts, comptine « Toi ou moi ? », dernier enfant monté qui peut sauver les autres. Inventé : les quatre enfants, l'étang, le narrateur qui n'a pas sauté.
Réutilisables dans `film_drape.js` : `cheval` (n places), `face`, `gosse` (enfants d'autrefois ou fantômes), `remparts`, `etang`. Ne jamais lancer deux synthèses de voix à la fois : 8 Go chacune, mémoire saturée.

## Direction « conte pour adultes » (demandée le 29/12/2026 pour « Lou Drapé »)
La personne propriétaire veut des visuels plus spectaculaires, moins kitsch, plus adultes, et un récit de conteur. Réponse : `studio/pantins/ombres.js` (silhouettes à contre-jour, volumes, brume texturée, reflets, lanterne) et `film_drape2.js`.
- Pas de visages dessinés, pas de gros yeux ni de bouches : profils, mains, nuques, lumière. Palette presque monochrome, une seule couleur chaude (la lanterne).
- Récit à la troisième personne, phrases courtes, imparfait puis passé composé, voix du conteur à vitesse normale. Montrer la source (page de 1818).
- Sous-titres en caractères à empattement, carte et question finale sur parchemin.
- Rendu : `NETTETE=1.5`, 8 morceaux, 4 à la fois.

## Moteur 3D « forge » (29/12/2026, demandé : « un moteur beaucoup plus puissant »)
`studio/forge/chair.py` sculpte cheval et enfants par champs de distance (maillage recalculé à chaque pose, dos extensible) ; `scene.py` : Blender/Cycles, brume en volume, eau, lune, crins, robe ; `nuage.py` : rendu sur carte graphique gratuite Kaggle (30 h par semaine). Ici, sur processeur : 25 à 45 s par image en petite taille, donc aperçus seulement.
Reste à faire : lire la mesure `forge-mesure`, porter les plans de « Lou Drapé » (caméras, animation), rendre par morceaux. Gros plans du cheval : rester à contre-jour, sinon effet argile.

## La ville d'Ys (29/12/2026) : décors 3D + effets d'animé
- **Décors** : `studio/forge/ys.py` (mer, digue, cité, vague, Paris) et `cheval_seq.py galop` (roi et Dahut). Brouillard calculé dans les matières au lieu d'un volume : 10 à 40 s par image sur processeur. 322 images, environ 1 h à trois processus. À réutiliser : la mer (`mer`), la vague (`Vague`), la ville (`cite`).
- **Film** : `film_ys.js`, `son_ys.py`, `papier.js` (carte et question communes à la série).
- **Sources** : Sébillot, *Le Folk-lore de France*, t. II (Moreau : la clé au cou du roi ; Cambry : « secoue le diable qui te suit en croupe » ; Souvestre : le masque qui étrangle, la baie qui reflète les étoiles). Dicton : Brizeux, *Sagesse de Bretagne*, 1874 : « Quand des eaux sortira Ker-Is, Dans les eaux entrera Paris. »
- **Inventé par nous** : le visiteur qui « porte déjà » son masque, « papa », et le souvenir d'enfance.
- **Prononciation** : éviter « la mer » près de « père » et « fille », on entend « la mère ».

## Nouvelle direction : marionnettes en volume (demandée le 29/12/2026)
La personne propriétaire n'aime pas le style de « La ville d'Ys » (silhouettes et décors 3D) : ne pas le refaire. Elle veut du suspense dès la première phrase, du rythme, de l'émotion, un côté froussard et cinéma, rien de kitsch, une histoire qui plaise aussi aux enfants, et une source clairement dite. Les vidéos plafonnent à 100-200 vues : viser le temps de visionnage.
- **Moteur** : `studio/forge/marionnettes.py` (Garcon, Mamie, Chat, seau ; regards, paupières, sourcils, bouche) et `film_marche.py` (35 plans, décors miniatures). 12 images par seconde, façon image par image. 648 px, 8 échantillons + débruitage : environ 8 s par image sur 4 cœurs, soit 2 h pour 77 s.
- **Assemblage** : `studio/pantins/compose_marche.js` (sous-titres Baloo 2, source à l'écran, grain, lumière diffuse), son : `son_marche.py`.
- **Règle de suspense** : un compte à rebours visible (trois marches, deux, une, la porte), un indice à chaque étape (flaques, eau salée, souffle lourd) que la révélation explique tous. Une blague au milieu de la peur (le chat). Pas de carte ni de question finale : la dernière image est la chute.
- **Source lue** : Le Braz, *La Légende de la mort*, « Il ne faut point trop pleurer l'Anaon », LXXXVI « La jeune fille de Coray », conté par Marie Hostiou, Quimper, 1889. Authentique : la morte revient la nuit, courbée sous un puis deux seaux remplis des larmes de sa fille. Inventé : l'enfant, l'escalier, le chat, le gâteau, le droit de pleurer (la morte du conte interdit les larmes).


### Histoires en plusieurs parties (accord de la personne propriétaire, 29/12/2026)
Autorisées quand l'histoire le demande, jamais pour étirer. Règles : 60 à 80 s par partie ; chaque partie a sa propre accroche et une vraie réponse à la question posée au début ; coupure sur une révélation qui ouvre une question plus grande, pas au milieu d'un geste ; la partie suivante se comprend sans la précédente (rappel d'une phrase au plus) ; toutes les parties sont prêtes avant de publier la première. « La douzième marche » reste en une seule partie : la peur et l'émotion doivent se suivre.
