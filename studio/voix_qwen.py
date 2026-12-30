#!/usr/bin/env python3
"""Voix jouées avec Qwen3-TTS (libre, Apache 2.0), calculées sur processeur.

    python voix_qwen.py episodes/005-....json

Chaque personnage garde sa voix : un extrait modèle (univers/voix/<nom>.wav) est imité pour toutes
ses répliques. Les extraits manquants sont créés à partir d'une description.
Installation (environnement isolé) : pip install torch --index-url https://download.pytorch.org/whl/cpu
puis pip install qwen-tts soundfile
"""

import hashlib
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
REFS = RACINE / "univers" / "voix"
CACHE = RACINE / "studio" / "modeles" / "cache"

PERSONNAGES = {  # texte de l'extrait modèle, description de la voix
    "compteur": ("Un. Deux. Trois. Quatre. Je compte les enfants, toutes les nuits, depuis très longtemps.",
                 "Voix d'un géant très ancien, extrêmement grave, caverneuse, lente et rauque, presque un murmure, inquiétante."),
    "lili": ("Attends-moi ! Moi aussi je veux jouer avec vous !",
             "Voix d'une toute petite fille française de six ans, adorable, têtue et courageuse, très naturelle."),
    "raconteur": ("Attends, attends, je t'explique ! Dans ma ville, personne n'a le droit de se retourner. Et devine quoi ? Moi, je me suis retourné !",
                  "Voix d'un jeune homme français de vingt-deux ans, vive, énergique et complice, qui raconte une histoire incroyable à ses potes, débit rapide, intonations très expressives, suspense, sourire dans la voix, très naturelle."),
    "raconteur2": ("Attends, attends, je t'explique ! Dans ma ville, personne n'a le droit de se retourner. Et devine quoi ? Moi, je me suis retourné !",
                   "Voix d'un homme français de vingt-huit ans, grave et percutante, intense et captivante, débit rapide et rythmé, comme un narrateur de vidéo à suspense, très naturelle."),
    "conteur": ("Dans ma ville, si tout le monde dort en même temps, plus personne ne se réveille. Jamais. Alors chaque nuit, quelqu'un reste éveillé.",
                "Voix d'un conteur français adulte, chaude, grave et douce, calme et posée, proche du micro, débit lent avec de vraies pauses, très naturelle."),
    "papi": ("Ah, te voilà. Assieds-toi, j'ai fait du chocolat chaud. Raconte-moi ta journée.",
             "Voix d'un grand-père français de quatre-vingts ans, tendre, un peu fatiguée et tremblante, très naturelle."),
    "garcon": ("Bonjour ! Je m'appelle Noé, j'ai neuf ans, et j'habite juste à côté.",
               "Voix d'un petit garçon français de neuf ans, claire, sincère et enthousiaste, très naturelle."),
    "fille": ("Moi, je suis la fille la plus maladroite de toute la ville !",
              "Voix d'une petite fille française de neuf ans, malicieuse et vive, très naturelle."),
    "gaston": ("Oh là, petit ! Viens voir par ici. Chez moi, on fait pas n'importe quoi, d'accord ?",
               "Voix d'un vieux paysan français de soixante-cinq ans, grave, bourrue et drôle, accent du sud bien marqué, débit tranquille, très naturelle."),
    "papa": ("Bon, on est bientôt arrivés, mon grand. Encore une petite demi-heure et on est à la maison.",
             "Voix d'un père français de quarante ans, chaleureuse, gentille et un peu maladroite, naturelle, au volant de sa voiture."),
    "dame": ("Je dois rentrer chez moi. C'est juste après le pont. Ce n'est pas loin.",
             "Voix de jeune femme française, très douce, presque un souffle, lointaine, froide et triste, lente, mystérieuse."),
    "laveuse": ("Donne-moi ton linge, petit. Je lave la nuit, moi. Je lave toute la nuit, au bord de l'eau.",
             "Voix de très vieille femme française, mielleuse et inquiétante, un peu éraillée, traînante, comme une sorcière de conte qui fait semblant d'être gentille."),
    "maison": ("Bien sûr. J'allume la lumière du salon. Il est vingt-trois heures quarante.",
             "Voix d'assistante vocale domestique française, féminine, très lisse, polie, neutre et souriante, parfaitement articulée."),
    "trepied": ("Moi, je ne bouge pas d'ici. Je suis lourd, je suis en fer, et je suis vieux.",
             "Voix d'homme français très grave, lente, métallique et bougonne, comme un vieux morceau de fer fatigué, comique."),
    "balai": ("Alors ça, c'est la meilleure. On me met toujours dans un coin, et personne ne me demande mon avis.",
             "Voix d'homme français nasillarde, pincée, vexée et rapide, personnage comique de dessin animé."),
    "eau": ("Oh là là, je coule, je glisse, je m'étale partout, je ne tiens plus debout.",
             "Voix de femme française molle, fluette, gémissante et théâtrale, qui se plaint, comique."),
    "chaussette": ("Moi ! Moi ! Je veux y aller ! Je suis prête ! Laissez-moi y aller, j'adore les invités !",
             "Petite voix aiguë française, surexcitée, joyeuse et très rapide, personnage minuscule de dessin animé."),
    "mamgoz": ("Allez, on se dépêche, mon petit ! Il n'y a pas une minute à perdre dans cette maison !",
             "Voix de grand-mère française énergique et chaleureuse, autoritaire, vive, un peu rauque, très expressive."),
    "doudou": ("Au secours ! Elle m'a lavé à soixante degrés ! J'ai peur, viens me chercher !",
             "Toute petite voix française étouffée, paniquée et attendrissante, peluche de dessin animé, comique."),
    "spectre": ("Approche. N'aie pas peur. On est là depuis très longtemps, tous ensemble.",
             "Voix de petit garçon français qui chuchote, très douce, glaciale, sans émotion, lente, fantomatique."),
    "jeanne": ("Allez, viens avec nous ! Il est gentil, il ne mord pas ! Dépêche-toi !",
             "Voix de petite fille française de neuf ans, joyeuse et excitée, claire, très naturelle."),
    "passeur": ("Bonsoir. Je suis un peu en avance. Il fait un froid de canard, sur vos toits.",
                "Voix d'homme français extrêmement grave et caverneuse, très lente, lasse et polie, comme un vieux fonctionnaire fatigué de son métier, pince-sans-rire, presque un murmure, très naturelle."),
    "petit": ("Non, on n'a besoin de rien. Merci. Vous pouvez rentrer chez vous.",
              "Voix d'un petit garçon français de six ans, calme, sérieux et imperturbable, pince-sans-rire, un peu blasé, parle doucement, très naturelle."),
    "copain1": ("Tu prends une brouette, tu lui mets un moteur, et t'as une voiture. Sauf qu'au premier virage, tu finis dans la haie ! Alors tu ajoutes un volant. Et voilà le truc : ça existe vraiment.",
              "Jeune homme français, voix grave et chaude, articulation très claire, rythme vif, ton de vidéo explicative captivante. Voix originale de synthèse."),
    "copain7": ("Tu prends une brouette, tu lui mets un moteur, et t'as une voiture. Sauf qu'au premier virage, tu finis dans la haie ! Alors tu ajoutes un volant. Et voilà le truc : ça existe vraiment.",
              "Narrateur français de trente ans, voix basse, claire et dynamique, intonation contrastée : curieux, surpris, satisfait. Voix originale de synthèse."),
    "guide": ("Tu prends une brouette, tu lui mets un moteur, et t'as une voiture. Sauf que, dans le premier virage, tu finis dans la haie !",
              "Voix d'homme français de trente ans, vive, chaleureuse et complice, sourire dans la voix, débit rapide et naturel, comme un ami passionné qui explique un truc incroyable, très bien articulée, pas de ton publicitaire."),
    "doc_h": ("Il est six heures du matin. La mer est calme. À bord, personne ne sait encore ce qui va se passer.",
              "Voix d'un homme français de quarante ans, narrateur de film documentaire, grave, sobre et intime, tout près du micro, ton retenu et tendu, jamais théâtral, débit naturel de conversation, souffle audible, extrêmement naturelle."),
    "doc_f": ("Il est six heures du matin. La mer est calme. À bord, personne ne sait encore ce qui va se passer.",
              "Voix d'une femme française de trente-cinq ans, narratrice de podcast d'enquête, basse et posée, tout près du micro, sobre, tendue et complice, jamais théâtrale, débit naturel de conversation, extrêmement naturelle."),
    "victor": ("Laissez-moi vous dire une chose. Tout, dans cette ville, finit par m'appartenir.",
               "Voix d'un homme français de soixante ans, riche, pompeux, hautain, qui articule avec mépris."),
    "odette": ("Oh, tu sais, je suis là depuis longtemps. Je regarde passer les gens.",
               "Voix d'une vieille dame française, douce, fragile et émue, très naturelle."),
    "maman": ("Viens à table, ça va être froid. Tu as lavé tes mains ?",
              "Voix d'une mère française de trente-cinq ans, douce et fatiguée, un peu émue, très naturelle."),
    "lulu": ("Dans ma ville, les gens ont un trou dans le dos. Et ma mère... tient la clé.",
             "Voix d'une petite fille de huit ans, française, effrayée, qui chuchote presque, débit posé, très naturelle."),
    "mere": ("Viens, ma chérie. Ça ne fait pas mal. Tu ne te souviendras de rien.",
             "Voix de femme adulte, française, douce et beaucoup trop calme, inquiétante, lente."),
    "gerard": ("Petite, écoute-moi bien. Je ne le dirai qu'une seule fois.",
               "Voix d'un vieil homme français, grave et rocailleuse, qui parle bas et vite, méfiant mais bienveillant."),
}


def cle(perso: str, texte: str) -> Path:
    return CACHE / f"{perso}-{hashlib.sha1(texte.encode()).hexdigest()[:16]}.wav"


def main(chemin: str) -> None:
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel

    def modele(nom):
        return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{nom}", device_map="cpu", dtype=torch.float32)

    episode = json.loads(Path(chemin).read_text())
    repliques = [(s.get("voix", "conteur"), s["texte"]) for s in episode["scenes"]]
    REFS.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)

    manquants = {p for p, _ in repliques if not (REFS / f"{p}.wav").exists()}
    if manquants:
        createur = modele("VoiceDesign")
        for p in manquants:
            ondes, frequence = createur.generate_voice_design(text=PERSONNAGES[p][0], language="French",
                                                              instruct=PERSONNAGES[p][1])
            sf.write(REFS / f"{p}.wav", ondes[0], frequence)
        del createur

    imitateur = modele("Base")
    modeles_voix = {p: imitateur.create_voice_clone_prompt(ref_audio=str(REFS / f"{p}.wav"), ref_text=PERSONNAGES[p][0])
                    for p in {p for p, _ in repliques}}
    for i, (p, texte) in enumerate(repliques):
        if cle(p, texte).exists():
            continue
        torch.manual_seed(int(os.environ.get("GRAINE", 7)))
        ondes, frequence = imitateur.generate_voice_clone(text=texte, language="French", voice_clone_prompt=modeles_voix[p])
        sf.write(cle(p, texte), ondes[0], frequence)
        print(f"{i + 1}/{len(repliques)} {p} {len(ondes[0]) / frequence:.1f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
