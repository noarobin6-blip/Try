> **REMPLACÉ le 30/12/2026.** La personne propriétaire donne désormais la priorité à la rétention : suivre `suivi/methode-retention.md` (vidéos 3D « Tu construis… sauf que… », une par jour). Ce qui suit est gardé pour mémoire et ne doit plus guider la production quotidienne.

# Notre signature : « Suis le rouge »  (fixée le 29/12/2026 à la demande de la personne propriétaire)

Référence donnée : « Shot for the finish », @kill.frames (Instagram, 17 k j'aime, étiqueté « Contenu IA »).
On en garde les codes, jamais l'histoire ni les personnages.

## Pourquoi la référence marche
- L'action est déjà commencée à la première image ; aucun titre, aucune présentation.
- Un objet que l'on **suit** du début à la fin : l'œil ne décroche pas, il n'y a presque pas de coupes.
- Une menace claire, puis un **retournement tendre** : on attend un mort, on obtient un baiser. C'est ce qui se partage.
- Aucun mot : compréhensible dans tous les pays.
- Le son raconte : bruits secs et proches, creux juste avant le choc, coup très grave.

## Notre empreinte (toujours les mêmes règles)
1. **Un seul rouge vif par film**, porté par l'objet que la caméra suit. Tout le reste est noir de suie, bleu pétrole, un peu d'ambre.
2. **Personne n'a de bouche visible** : col montant ou écharpe noire. L'émotion passe par les yeux (ronds, blancs, pupille minuscule) et par les mains.
3. Encre et hachures nerveuses sur décor peint ; corps longs et maigres ; ville gothique de travers.
4. Plein écran vertical, 24 images/s, mouvement continu : chaque plan commence là où le précédent finit.
5. **Aucune parole.** Au plus une ligne écrite au début ou à la fin si l'histoire l'exige.
6. Son : bruitages proches, souffle, un seul instrument (violoncelle), silence avant le retournement.
7. 30 à 45 secondes ; la dernière image ramène à la première.

## Recette d'écriture
- 0-2 s : quelque chose de violent ou d'impossible arrive déjà à quelqu'un.
- 2-15 s : ça empire, lieu après lieu, sans explication.
- 15-25 s : on découvre qui fait ça ; on croit au monstre. Le héros se libère.
- Silence. **La vraie menace était derrière lui.**
- 25-40 s : il rejoint celui qu'il fuyait ; geste tendre ; boucle.
Varier le retournement : ne jamais refaire deux fois de suite « le monstre était gentil ».

## Fabrication
- Dessins clés : FLUX.2 klein, ici, gratuit (`studio/illustrer.py`, personnages de référence cités dans `refs`).
- Animation : LTX-2.5 et Wan 2.2 (première + dernière image) sur les cartes graphiques partagées de Hugging Face.
  Quota par jour : 5 min gratuites, 40 min avec PRO (9 $/mois). LTX-2.5 : usage commercial gratuit sous 10 M$ de revenus.
- Higgsfield : Starter 19 $ = 270 crédits ; Seedance 2.5 = 35 crédits les 5 s en 720p, donc moins d'une vidéo de 40 s par mois avec les reprises. Pas adapté à une vidéo par jour.
- Étiquette : TikTok demande de signaler l'IA **réaliste** ; ce style ne l'est pas. Ne rien maquiller ; répondre honnêtement si la question est posée.

## Mise en scène reprise de la référence (demande du 29/12/2026 : « recopie bien la façon d'aborder la vidéo »)
1. Gros plan mécanique : le « chasseur » prépare son geste (0-2 s). 2. Grand plan qui recule et révèle le lieu. 3. Ce qu'il regarde : la proie, vue par lui.
4. Très gros plan sur l'œil. 5. **Creux de silence**, puis le geste violent. 6. La caméra **suit l'objet** à toute vitesse, de lieu en lieu.
7. L'objet atteint sa cible : ce n'est pas ce qu'on croyait. On copie ce déroulé et le soin du son ; jamais l'histoire, les personnages ni les images.

## Animation (depuis le 29/12/2026) : tout se calcule ici, sans compte ni quota
`studio/animer_wan.py` : Wan 2.2 5B Turbo (Apache 2.0) sur processeur. Ni clé, ni Kaggle, ni ordinateur de la personne propriétaire (portable sans carte NVIDIA).
Ne plus lui demander de créer de compte ou de clé : elle veut que l'agent se débrouille seul.

## À reprendre de la référence, dans chaque film (demande du 29/12/2026, 23 h)
1. **Préparation en macro** : les 3 premières secondes montrent un geste précis et menaçant (doigts, métal, mécanisme), très détaillé.
2. **Voyage** : la caméra part de cet objet et file avec lui jusqu'à la victime, sans coupe apparente.
3. **Regard** : un très gros plan d'œil au moment où tout bascule.
4. **Échelles extrêmes** : macro, puis vue immense, puis macro. Jamais deux plans de même taille à la suite.
5. **Trait** : milliers de griffures à l'encre, contours tremblés, pas de contour propre de dessin animé, pas d'aplat lisse.
6. Un décor plein de vie : corbeaux, fumée, cartes, éclats, tissus au vent.
On ne reprend ni le tireur, ni la balle, ni le baiser.

## Ce que montrent deux autres films de la référence (30/12/2026 ; 87 k et 60 k j'aime)
**La force n'est pas la caméra, c'est le jeu.** Règles qui remplacent « aucune parole » :
1. **Des personnages qui jouent** : une intention par plan (il s'inquiète, il se vexe, il ment). Yeux, paupières, tête, mains.
2. **Des répliques de 1 à 5 mots**, à froid, pince-sans-rire, sous-titrées. Une réplique = un plan. Un temps de silence avant la réponse.
3. **Un duo** qui revient d'un film à l'autre : le Passeur (géant à face de planche, coupe les fils rouges) et le Petit (garçon imperturbable à l'écharpe).
4. **Une lumière par camp** : bleu lune pour le Passeur, ambre pour les vivants, rouge pour le fil de vie seulement.
5. Images simples, lisibles en une demi-seconde. La caméra ne vole que pour emmener quelque part.
6. Humour noir, puis tendresse.
Yeux ronds à petite pupille et bouches cachées : on anime le regard par code, au dessin près, et aucune bouche à synchroniser.
Film 1 : « Demain » (`histoires/demain.json`). « Le fil » est abandonné ; son vol au-dessus des toits est réutilisé.

**Référence du trait (30/12/2026)** : `d09` de « Demain » (le Petit au doigt levé) et `d10` (le Passeur). Visages griffés, couleur os, murs sales. Jamais de joues roses, de contour propre ni d'aplat lisse : la personne propriétaire l'a remarqué tout de suite.
