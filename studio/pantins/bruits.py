"""Bruitages fabriqués par calcul, communs à tous les films."""
import pathlib, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
import assembler as A
SR = A.SR; g = np.random.default_rng(4)
def filtre(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def temps(d): return np.arange(int(d * SR)) / SR
def grince(d=0.85, f=410):
    t = temps(d); u = t / d; fr = f * (1 + 0.35 * np.sin(np.pi * u) + 0.05 * np.sin(2 * np.pi * 23 * t)); ph = np.cumsum(fr) / SR
    x = sum(np.sin(2 * np.pi * ph * k) / k for k in (1, 2, 3, 5, 7)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (38 + 30 * u) * t)))
    return filtre(x + 0.15 * g.normal(size=t.size), 300, 4200) * np.sin(np.pi * u) ** 0.6
def coup(f=74): t = temps(0.5); return np.sin(2 * np.pi * f * t * (1 + 0.5 * np.exp(-t * 60))) * np.exp(-t * 14) + 0.5 * filtre(g.normal(size=t.size), 200, 1400) * np.exp(-t * 55)
def tic(h=1): t = temps(0.09); return filtre(g.normal(size=t.size), 1500 * h, 5200) * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * 900 * h * t) * np.exp(-t * 80)
def pas_neige(): t = temps(0.2); return filtre(g.normal(size=t.size), 900, 5200) * np.sin(np.pi * t / 0.2) ** 2 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 95 * t)))
def cloche(f=294): t = temps(4.5); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((0.5, .5, .7), (1, 1, 1), (1.19, .6, 1.4), (1.5, .4, 1.7), (2, .5, 2.2), (2.74, .3, 3)))
def aboi(): t = temps(0.2); f = 330 + 240 * np.sin(np.pi * t / 0.2); p = np.cumsum(f) / SR; return filtre(np.sign(np.sin(2 * np.pi * p)) + 0.6 * g.normal(size=t.size), 350, 2600) * np.sin(np.pi * t / 0.2) ** 0.7
def feu(d): x = filtre(g.normal(size=int(d * SR)), 80, 500) * 0.25; [x.__setitem__(slice(i, i + 220), x[i:i + 220] + g.uniform(.3, 1.2) * g.normal(size=len(x[i:i + 220])) * np.exp(-np.arange(len(x[i:i + 220])) / 40)) for i in g.integers(0, len(x) - 300, int(d * 9))]; return x
def vent(d, a=0.13): t = temps(d); return filtre(g.normal(size=t.size), 160, 720) * (0.55 + 0.45 * np.sin(2 * np.pi * a * t) * np.sin(2 * np.pi * 0.31 * a * t + 1))
def porte(): return np.concatenate([grince(0.7, 190), grince(0.9, 150)])
def ding(): t = temps(0.9); return np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 7) + .5 * np.sin(2 * np.pi * 1980 * t) * np.exp(-t * 9)
def souffle(d=0.6): t = temps(d); return filtre(g.normal(size=t.size), 350, 2200) * np.sin(np.pi * t / d) ** 2
def salle(d=1.7): t = temps(d); return g.normal(size=t.size) * np.exp(-t * 5 / d)
def galop(): t = temps(0.11); return np.sin(2 * np.pi * 95 * t * (1 + np.exp(-t * 80))) * np.exp(-t * 45) + .5 * filtre(g.normal(size=t.size), 250, 1800) * np.exp(-t * 70)
def grogne(d=1.0): t = temps(d); f = 58 + 10 * np.sin(2 * np.pi * 3.1 * t); p = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * p * k) / k ** .7 for k in range(1, 14)); return filtre(x * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) + .5 * g.normal(size=t.size), 70, 1500) * np.sin(np.pi * t / d) ** .5
def halete(n=4): return np.concatenate([np.concatenate([souffle(.11) * (1.0 if k % 2 else .6), np.zeros(int(.03 * SR))]) for k in range(n * 2)])
def fouette(d=.22): t = temps(d); u = t / d; x = g.normal(size=t.size); return (filtre(x, 300, 1500) * (1 - u) + filtre(x, 1500, 7000) * u) * np.sin(np.pi * u) ** 1.5
def siffle(d=.7, a=1500, b=500): t = temps(d); f = a + (b - a) * (t / d) ** 1.3; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** .5
def boing(): t = temps(.45); f = 190 + 120 * np.exp(-t * 6) * np.sin(2 * np.pi * 14 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def poc(f=420): t = temps(.09); return np.sin(2 * np.pi * f * t * (1 - 2 * t)) * np.exp(-t * 50)
def coup_feu(): t = temps(1.3); return np.tanh(3 * g.normal(size=t.size) * np.exp(-t * 26)) + .7 * filtre(g.normal(size=t.size), 90, 900) * np.exp(-t * 5)
def scratch(): t = temps(.35); f = 900 * np.sin(np.pi * t / .35) + 200; return filtre(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + g.normal(size=t.size), 400, 5000) * np.sin(np.pi * t / .35)
def fanfare(): return np.concatenate([sum(np.sin(2 * np.pi * f * k * temps(d)) / k for k in range(1, 7)) * np.minimum(1, temps(d) * 60) * np.exp(-temps(d) * 2.4) for f, d in ((392, .13), (392, .11), (523, .42))])
def grillons(d): t = temps(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 31 * t) > .1) * (np.sin(2 * np.pi * 1.7 * t) > 0) * .5 + np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 27 * t) > .2) * (np.sin(2 * np.pi * 1.25 * t + 1) > .1) * .4
def cigale(d): t = temps(d); return filtre(g.normal(size=t.size), 4500, 7500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 21 * t)))
