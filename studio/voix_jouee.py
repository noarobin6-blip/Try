#!/usr/bin/env python3
"""Voix jouée, phrase par phrase, avec VoxCPM2 (Apache 2.0) : même timbre, intention différente à chaque phrase.
VOX=<modèle> python voix_jouee.py histoires/x.json   (scènes : « voix », « jeu » en anglais, « texte »)
Timbre : univers/voix/<voix>.wav. Résultat au même endroit que voix_qwen (une phrase déjà faite n'est pas refaite)."""
import json, os, sys, time; from pathlib import Path
import torch, soundfile as sf
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "studio")); import voix_qwen as V
from voxcpm import VoxCPM
def charger(): torch.set_num_threads(int(os.environ.get("FILS", 4))); return VoxCPM.from_pretrained(os.environ["VOX"], load_denoiser=False)
def dire(m, voix, jeu, texte, graine=1, cfg=1.9, pas=14):
    torch.manual_seed(graine); return m.generate(text=f"({jeu}; talking fast, lively pace, spontaneous natural human speech, warm chesty voice)" + texte, reference_wav_path=str(R / f"univers/voix/{voix}.wav"), cfg_value=cfg, inference_timesteps=pas)
def juge(voix):
    """Note d'une prise : même personne (empreinte), texte bien dit (Whisper), mélodie vivante."""
    import difflib, numpy as np, warnings; from scipy.signal import resample_poly; from resemblyzer import VoiceEncoder; from faster_whisper import WhisperModel; warnings.filterwarnings("ignore")
    v = VoiceEncoder("cpu", verbose=False); a = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); nu = lambda t: "".join(c for c in t.lower().replace("œ", "oe") if c.isalnum())
    lire = lambda x, sr: (lambda y: (y / max(abs(y).max(), 1e-6) * .7).astype(np.float32))(resample_poly(x, 16000, sr)); x, sr = sf.read(R / f"univers/voix/{voix}.wav"); ref = v.embed_utterance(lire(x, sr))
    def note(w, sr, texte):
        y = lire(w, sr); F = []
        for i in range(0, len(y) - 800, 200):
            z = y[i:i + 800] * np.hanning(800)
            if np.sqrt((z ** 2).mean()) < .012: continue
            c = np.fft.irfft(abs(np.fft.rfft(z, 2048)) ** 2); c /= c[0]; k = 50 + c[50:210].argmax()
            if c[k] > .5: F.append(16000 / k)
        st = 12 * np.log2(np.array(F or [100]) / np.median(F or [100])); mel = float(np.percentile(st, 92) - np.percentile(st, 8)); dit = " ".join(g.text for g in a.transcribe(y, language="fr", beam_size=3)[0]); ok = difflib.SequenceMatcher(None, nu(texte), nu(dit), autojunk=False).ratio(); ide = float(ref @ v.embed_utterance(y)); deb = len(nu(texte)) / (len(y) / 16000)
        return dict(note=2.2 * min(ok, .97) + 1.3 * min(ide, .88) + .025 * min(mel, 14) - .07 * max(0, 14.5 - deb) - .1 * max(0, deb - 18), texte=round(ok, 2), voix=round(ide, 2), melodie=round(mel, 1), debit=round(deb, 1), dit=dit)
    return note
if __name__ == "__main__":  # deux prises par phrase, jusqu'à quatre si aucune n'est bonne ; la meilleure est gardée
    S = [s for s in json.load(open(sys.argv[1]))["scenes"] if "jeu" in s]; m = n = None
    for i, s in enumerate(S):
        f = Path(V.cle(s["voix"], s["texte"]))
        if f.exists(): continue
        m = m or charger(); n = n or juge(s["voix"]); t = time.time(); best = None; sr = m.tts_model.sample_rate
        for g in range(4):
            w = dire(m, s["voix"], s["jeu"], s["texte"], 1 + g + s.get("graine", 0)); q = n(w, sr, s["texte"])
            if best is None or q["note"] > best[0]["note"]: best = (q, w)
            if g and best[0]["texte"] > .9 and best[0]["voix"] > .76: break
        f.parent.mkdir(parents=True, exist_ok=True); sf.write(f, best[1], sr); q = best[0]; print(f"{i + 1}/{len(S)}", g + 1, "prises", {k: q[k] for k in ("texte", "voix", "melodie", "debit")}, f"{len(best[1]) / sr:.1f} s en {time.time() - t:.0f} s", "" if q["texte"] > .88 else q["dit"], flush=True)
