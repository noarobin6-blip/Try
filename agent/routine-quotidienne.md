# Routine quotidienne de l'agent

> **Depuis le 29/12/2026 : style définitif dans `suivi/style.md` (« Suis le rouge »).** Un film de 30 à 45 s par jour, sans parole.
> En cas de contradiction avec la suite de ce fichier (anciens formats, 6 vidéos par jour, voix, blocs), `suivi/style.md` l'emporte.

Rythme demandé : **6 vidéos par jour**, sans dépense. Objectif : des vidéos de qualité, puis apprendre de leurs chiffres.
Six vidéos = six règles, héros et structures différents. Chaque vidéo part sur **TikTok et YouTube Shorts**, jamais l'un sans l'autre (si un compte n'est pas relié, le signaler à chaque compte rendu).
Réglages TikTok choisis par la personne propriétaire : visible par tous, commentaires ouverts, confirmation musique acceptée.
Mention « généré par IA » : **non cochée** pour les fictions en blocs (choix de la personne propriétaire, images clairement irréelles) ; cochée pour toute vidéo sur une personne réelle. Si une plateforme la demande ou étiquette une vidéo, le signaler.
L'outil de publication vidIQ exige son accord sur chaque brouillon : préparer les brouillons, les lui montrer, publier après son oui.
Produire et programmer une par une : si la limite d'utilisation coupe la tâche, les vidéos déjà faites partent quand même.
Publication : **automatique, sans relecture** pour les histoires fictives (autorisation donnée par la personne propriétaire).
Personnes réelles, politique, sujet sensible : brouillon seulement, attendre son accord.
Créneaux de départ : 8 h, 12 h, 15 h, 18 h, 20 h, 22 h (à ajuster selon les chiffres).
Calcul : rendu `studio/monter.py` (gratuit) tant que Kaggle refuse le compte ; Modal seulement dans le crédit offert.

1. **Chiffres.** Lire dans Metricool les vues, la rétention et les abonnés des vidéos publiées. Les noter dans `suivi/journal.md`.
2. **Veille.** Voir « Veille et idées » ci-dessous.
3. **Choix.** Sept jours minimum par format avant de juger. Garder le meilleur, remplacer le plus faible par un nouvel essai.
4. **Écriture.** Nouvel épisode dans `episodes/`, selon `univers/bible.json`. Histoire neuve, pas de copie d'un créateur ni d'une marque.
5. **Montage.** `python3 studio/monter.py episodes/NNN-....json`, puis regarder `planche.jpg`. Durée 61-90 s.
6. **Publication.** Via vidIQ (envoi du fichier, brouillon, puis publication ou programmation aux créneaux ci-dessus), sur les comptes reliés. Contrôler la planche avant : en cas de défaut visible, corriger ou ne pas publier. Ne jamais publier deux fois la même vidéo (vérifier `suivi/journal.md`).
7. **Enregistrer.** Commit de l'épisode et du journal.

## Miniature (chaque vidéo)
`python3 studio/miniature.py image.jpg sortie.jpg "3 MOTS MAX" "UN MOT CHOC" "DANS MA VILLE"`
Un visage ou un objet géant lisible, 2 à 5 mots, texte dans le carré central, même charte d'une vidéo à l'autre.
YouTube : envoyer via `thumbnailImageId`. TikTok : la couverture est la première image de la vidéo ; la placer en tête du montage.

## Format actuel : histoires complètes (décision du 27/12/2026)
**Avant d'écrire une histoire : relire `suivi/codes.md`, puis remplir sa liste à cocher.**
**Nouvel axe (27/12/2026, 22 h) : le conte noir illustré**, voir « Notre pâte » dans `suivi/benchmark.md`. On sort du style Roblox.
Fabrication : `studio/conter.sh <nom>` (dessins FLUX.2 klein, animation LTX-Video, voix Qwen3, tout en local et gratuit). Textes dans `histoires/<nom>.json`,
dessins et gestes dans `histoires/<nom>_images.json`, ordre des plans dans `studio/blender/decoupage.py`. Contrôler chaque film animé :
s'il se déforme, supprimer le `.mp4`, le montage utilise alors le dessin en relief. Le moteur Blender reste disponible mais n'est plus la priorité.
**Consignes du 27/12/2026 au soir** : durée 2 à 3 min, plan toutes les 2 s environ, narrateur `raconteur` (jeune, vif), musique rythmée qui suit l'histoire
(`CLIMATS` dans `studio/assembler.py`), image choc dès la première seconde, une ou deux références jeunes choisies dans `suivi/veille.md`.
Aller vite : `cle_vue` réutilise tout plan déjà rendu ; reprendre des plans existants (`C(n)` dans `decoupage.gomme`) avant d'en créer.
**Une seule vidéo par jour, la plus aboutie possible** (demande de la personne propriétaire, 27/12/2026 ; remplace les rythmes de 3 et 6).
Ordre : `couleurs`, puis `pardon`, puis `chaise` (à enrichir d'abord), puis de nouvelles histoires. Chaque vidéo doit avoir au moins quatre images
spectaculaires liées au sens (`fx` et décors du découpage) : géant, foule de lumières, transformation de la ville. Contrôler la planche avant envoi.
Compte neuf : une suite ne sert à rien tant que personne n'a vu le début. Chaque vidéo se comprend seule.
Premier essai, trois émotions : `couleurs` (tendresse), `pardon` (malice), `chaise` (frisson). Comparer rétention, partages et abonnés
après 48 h, puis décliner l'émotion gagnante ; une suite seulement si les commentaires la réclament.
Écrire : règle en une phrase, objet concret, héros enfant, indice visible dès le début, retournement tiré de la règle, question finale.
Fabriquer : `histoires/<nom>.json` (texte), `studio/blender/decoupage.py` (plans), `SONS` dans `studio/assembler.py`, puis
`studio/fabriquer.sh <python des voix> <nom>`. L'ancien rendu (`studio/monter.py`) n'est plus au niveau : ne plus l'utiliser.

## Voix
Récit : « conteur » (validée par la personne propriétaire, ne pas la changer). Dialogues : une voix par personnage.
`python studio/voix_qwen.py episodes/NNN.json` (voir l'installation en tête du fichier), puis le montage.

## Veille et idées
Les exemples donnés par la personne propriétaire (« clock it », Harry Potter, présidentielle, Teddy Riner) montrent la
démarche : partir de ce dont les jeunes parlent **cette semaine**. Ne pas les recopier en boucle.

Chaque jour, remplir `suivi/veille.md` dans cinq cases, avec source et date :
expressions et gestes · mèmes et sons · personnalités et événements · univers de fiction · formats qui percent (vidIQ).

Noter chaque idée sur 5 : fraîcheur, comprise en 2 secondes, visuelle en blocs, envie de commenter, sans risque.
Produire la mieux notée. Une référence par épisode reste un clin d'œil : l'histoire doit tenir sans elle.
Personnes réelles : citées, jamais dessinées ni imitées, aucune parole inventée. Univers protégés : clin d'œil verbal
seulement, personnages et décors originaux.

## Ne jamais faire
- Dépenser de l'argent au-delà du budget validé.
- Acheter des vues ou des abonnés, poster en masse des variantes quasi identiques.
- Faire dire à une personne réelle ce qu'elle n'a pas dit.
- Sujet politique sans source officielle par affirmation et sans relecture humaine.
