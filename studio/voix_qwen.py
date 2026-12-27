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
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
REFS = RACINE / "univers" / "voix"
CACHE = RACINE / "studio" / "modeles" / "cache"

PERSONNAGES = {  # texte de l'extrait modèle, description de la voix
    "conteur": ("Dans ma ville, si tout le monde dort en même temps, plus personne ne se réveille. Jamais. Alors chaque nuit, quelqu'un reste éveillé.",
                "Voix d'un conteur français adulte, chaude, grave et douce, calme et posée, proche du micro, débit lent avec de vraies pauses, très naturelle."),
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
        torch.manual_seed(7)
        ondes, frequence = imitateur.generate_voice_clone(text=texte, language="French", voice_clone_prompt=modeles_voix[p])
        sf.write(cle(p, texte), ondes[0], frequence)
        print(f"{i + 1}/{len(repliques)} {p} {len(ondes[0]) / frequence:.1f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
