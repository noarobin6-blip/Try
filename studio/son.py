"""Voix, bruitages et musique. Tout est produit localement, sans clé ni licence à gérer."""

import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
MODELES = Path(__file__).resolve().parent / "modeles"
# Voix neurale SIWIS pour Piper (jeu de données sous licence CC-BY 4.0 : la créditer).
SOURCE_VOIX = "https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/siwis/medium/"
NOM_VOIX = "fr_FR-siwis-medium.onnx"


@lru_cache(maxsize=None)
def voix_neurale():
    """Charge la voix, en la téléchargeant la première fois."""
    from piper import PiperVoice
    MODELES.mkdir(exist_ok=True)
    for nom in (NOM_VOIX, NOM_VOIX + ".json"):
        if not (MODELES / nom).exists():
            partiel = MODELES / (nom + ".part")
            subprocess.run(["curl", "-sSfL", "-o", str(partiel), SOURCE_VOIX + nom], check=True)
            partiel.rename(MODELES / nom)
    return PiperVoice.load(MODELES / NOM_VOIX)


def _lire(chemin) -> np.ndarray:
    with wave.open(str(chemin)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def ecrire(chemin, x: np.ndarray) -> None:
    x = np.clip(x, -1, 1)
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def voix(texte: str, reglage: dict, langue: str, jouee: Path | None = None) -> np.ndarray:
    """Voix jouée déjà calculée si elle existe, sinon voix Piper ajustée au personnage."""
    if jouee and jouee.exists():
        with tempfile.TemporaryDirectory() as tmp:
            fini = Path(tmp) / "fini.wav"
            filtres = ("silenceremove=start_periods=1:start_threshold=-48dB,areverse,"
                       "silenceremove=start_periods=1:start_threshold=-48dB,areverse,loudnorm=I=-16")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(jouee), "-af", filtres,
                            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(fini)], check=True)
            return _lire(fini)
    hauteur, vitesse = reglage["hauteur"], reglage["vitesse"]
    with tempfile.TemporaryDirectory() as tmp:
        brut, fini = Path(tmp) / "brut.wav", Path(tmp) / "fini.wav"
        with wave.open(str(brut), "wb") as w:
            voix_neurale().synthesize_wav(texte, w)
        with wave.open(str(brut)) as w:
            frequence = w.getframerate()
        filtres = [f"asetrate={int(frequence * hauteur)}", f"aresample={SR}", f"atempo={vitesse / hauteur:.4f}"]
        if reglage.get("chevrotement"):
            filtres.append("vibrato=f=7.5:d=0.22")
        filtres.append("silenceremove=start_periods=1:start_threshold=-50dB")
        filtres.append("acompressor=threshold=0.1:ratio=3:makeup=2")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(brut), "-af", ",".join(filtres),
                        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(fini)], check=True)
        x = _lire(fini)
    utiles = np.flatnonzero(np.abs(x) > 0.01)
    return x[: utiles[-1] + 1] if utiles.size else x


def bruitage(effet: str) -> np.ndarray:
    rng = np.random.default_rng(7)
    if effet == "boom":
        t = np.linspace(0, 0.8, int(SR * 0.8), endpoint=False)
        phase = 2 * np.pi * np.cumsum(90 * np.exp(-t * 3) + 30) / SR
        return 0.55 * np.sin(phase) * np.exp(-t * 4) + 0.15 * rng.standard_normal(t.size) * np.exp(-t * 30)
    if effet == "zoom":
        t = np.linspace(0, 0.35, int(SR * 0.35), endpoint=False)
        bruit = np.convolve(rng.standard_normal(t.size), np.ones(8) / 8, mode="same")
        return 0.35 * bruit * np.sin(np.pi * t / 0.35) ** 2
    if effet == "secousse":
        t = np.linspace(0, 0.25, int(SR * 0.25), endpoint=False)
        return 0.25 * np.sign(np.sin(2 * np.pi * 70 * t)) * np.exp(-t * 12)
    if effet == "coeur":
        t = np.linspace(0, 1.6, int(SR * 1.6), endpoint=False)
        x = np.zeros(t.size)
        for debut in (0.0, 0.22, 0.85, 1.07):
            u = np.clip(t - debut, 0, None)
            x += (t >= debut) * np.sin(2 * np.pi * 55 * u) * np.exp(-u * 18)
        return 0.6 * x
    if effet == "montee":
        t = np.linspace(0, 1.4, int(SR * 1.4), endpoint=False)
        return 0.16 * np.sin(2 * np.pi * (180 * t + 260 * t ** 2)) * (t / 1.4) ** 2
    return np.zeros(1)


def musique(duree: float, ambiance: str = "") -> np.ndarray:
    """Petite boucle sautillante composée ici : aucune question de droits."""
    tempo = 132
    pas = int(SR * 60 / tempo / 2)
    melodie = [72, 0, 76, 79, 0, 76, 74, 0, 72, 0, 77, 81, 0, 77, 76, 74]
    basse = [48, 48, 55, 48, 53, 53, 55, 55]
    if ambiance == "mystere":  # plus lent, en mineur
        pas = int(SR * 60 / 84 / 2)
        melodie = [69, 0, 0, 72, 0, 0, 71, 0, 69, 0, 0, 76, 0, 0, 75, 0]
        basse = [45, 45, 45, 45, 41, 41, 44, 44]
    boucle = np.zeros(pas * len(melodie), dtype=np.float32)
    t = np.arange(pas) / SR
    for i, note in enumerate(melodie):
        if note:
            f = 440 * 2 ** ((note - 69) / 12)
            boucle[i * pas:(i + 1) * pas] += 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 14)
        if i % 2 == 0:
            f = 440 * 2 ** ((basse[i // 2] - 69) / 12)
            boucle[i * pas:(i + 1) * pas] += 0.7 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    n = int(duree * SR)
    return np.tile(boucle, n // boucle.size + 1)[:n]
