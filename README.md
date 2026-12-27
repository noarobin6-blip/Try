# Studio de vidéos courtes (TikTok / YouTube Shorts)

Premier format : **Boss Biquette est la maire**, série originale en 3D à blocs, en français.

```bash
apt-get install -y ffmpeg fonts-dejavu-core fonts-noto-color-emoji
```
```bash
pip install -r requirements.txt
```
```bash
npm ci --prefix studio/3d
```
```bash
python3 studio/monter.py episodes/001-les-lundis-sont-interdits.json
```

Résultat dans `sorties/` : la vidéo 9:16, une planche de contrôle et la légende.

| Dossier | Contenu |
|---|---|
| `univers/` | ville, personnages, voix |
| `episodes/` | un fichier JSON par épisode |
| `studio/` | monde 3D, voix, sons, montage |
| `agent/` | routine quotidienne |
| `suivi/` | chiffres et décisions |

## État
- Fait : montage local d'un épisode, sans clé ni coût.
- Pas fait : comptes reliés à Metricool, publication, tâche planifiée, images ou vidéo par IA.
- Voix : Piper « SIWIS » (gratuite, à créditer : CC-BY 4.0), téléchargée depuis huggingface.co au premier montage.

## Argent : relevé le 27/12/2026, sources secondaires à revérifier
| Source de revenu | Condition annoncée | Délai réaliste |
|---|---|---|
| Prestations de vidéos pour des commerces ou marques | aucun seuil d'abonnés | le plus court |
| Affiliation TikTok Shop France | 500 à 1 500 abonnés selon les sources | quelques semaines, incertain |
| TikTok Creator Rewards | 10 000 abonnés, 100 000 vues en 30 j, vidéos de plus d'1 min | mois |
| YouTube Partner Program | 1 000 abonnés et 10 M vues Shorts en 90 j (hausse annoncée en février 2027, non confirmée) | mois |

- Les contenus répétitifs produits en série peuvent être démonétisés.
- Toute collaboration rémunérée ou affiliation doit être signalée.
- Metricool gratuit : 20 publications par mois tous réseaux, insuffisant pour 1 vidéo par jour sur deux réseaux.

## Idée « élection 2027 » (non produite, exposé sobre sans humour)
- Arcom : équité entre candidats à partir du 16 mars 2027 puis égalité à partir du 5 avril pour les créateurs les plus influents
  ([source](https://www.arcom.fr/actualites/createurs-de-contenus-les-regles-fixees-par-larcom-durant-la-presidentielle-2027)).
- TikTok interdit la publicité politique payante. Ne compter sur aucun revenu venant des candidats.
- Règles du projet : univers en blocs original, ton sobre, une source officielle par affirmation, même traitement pour tous,
  relecture humaine avant publication, aucune voix ou citation inventée pour un candidat.

## Ancien projet
Le tableau de bord RFP est toujours sur la branche `claude/rfp-rfi-activity-dashboard-gtvaaj`.

## Méthode de montage (guides anglophones, à vérifier avec nos courbes de rétention)
- Accroche écrite et dite dès la première seconde.
- Changement de plan toutes les 1,5 à 2 s.
- Sous-titres de 2 ou 3 mots, hors des zones couvertes par l'application.
- Accroche, mise en place, escalade, chute, puis question en commentaire.
