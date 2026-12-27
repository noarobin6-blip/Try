"""Personnages et décors originaux de Biscotteville, dessinés en SVG.

Pour remplacer un dessin par une image (IA ou autre), déposer un PNG dans
univers/images/ : `<perso>_ferme.png` et `<perso>_ouvert.png` (fond
transparent), ou `decor_<nom>.png` (1080x1920).
"""

import io
from pathlib import Path

import resvg_py
from PIL import Image

IMAGES = Path(__file__).resolve().parent.parent / "univers" / "images"
T = 'stroke="#1c1420" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"'


def _png(svg: str) -> Image.Image:
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGBA")


def _svg(corps: str, w: int, h: int, sortie_w: int, sortie_h: int) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{sortie_w}" height="{sortie_h}">{corps}</svg>')


def _biquette(ouvert: bool) -> str:
    bouche = (f'<ellipse cx="300" cy="412" rx="46" ry="38" fill="#5a1030" {T}/>'
              '<ellipse cx="300" cy="432" rx="26" ry="14" fill="#ff6f91"/>'
              if ouvert else f'<path d="M252 404 Q300 432 352 396" fill="none" {T}/>')
    return f'''
    <path d="M150 800 Q150 520 300 500 Q450 520 450 800 Z" fill="#ff3d8b" {T}/>
    <path d="M240 512 L300 640 L360 512 Z" fill="#fff" {T}/>
    <path d="M180 570 L410 790 L450 790 L450 735 L225 535 Z" fill="#2449c9" {T}/>
    <path d="M203 551 L440 768" stroke="#fff" stroke-width="22"/>
    <path d="M215 540 L450 752" stroke="#e8323c" stroke-width="18"/>
    <path d="M205 190 Q120 40 60 90 Q120 90 165 225 Z" fill="#e8b04a" {T}/>
    <path d="M395 190 Q480 40 540 90 Q480 90 435 225 Z" fill="#e8b04a" {T}/>
    <path d="M165 265 Q30 250 40 345 Q110 355 185 320 Z" fill="#f4ede4" {T}/>
    <path d="M435 265 Q570 250 560 345 Q490 355 415 320 Z" fill="#f4ede4" {T}/>
    <path d="M165 280 Q165 140 300 140 Q435 140 435 280 Q430 470 300 490 Q170 470 165 280 Z" fill="#fffaf3" {T}/>
    <path d="M230 150 Q260 90 300 140 Q340 90 370 150 Q300 190 230 150 Z" fill="#fff" {T}/>
    <ellipse cx="300" cy="385" rx="105" ry="80" fill="#f7d9c4" {T}/>
    <ellipse cx="270" cy="355" rx="9" ry="13" fill="#1c1420"/>
    <ellipse cx="330" cy="355" rx="9" ry="13" fill="#1c1420"/>
    {bouche}
    <path d="M178 225 L285 225 Q285 310 230 308 Q180 305 178 225 Z" fill="#17131f" {T}/>
    <path d="M315 225 L422 225 Q420 305 370 308 Q315 310 315 225 Z" fill="#17131f" {T}/>
    <path d="M285 238 Q300 225 315 238" fill="none" {T}/>
    <path d="M198 243 L238 243" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
    <path d="M335 243 L375 243" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
    <path d="M270 480 Q290 560 305 520 Q320 555 335 478" fill="#fffaf3" {T}/>
    '''


def _jeanmi(ouvert: bool) -> str:
    bouche = (f'<ellipse cx="300" cy="370" rx="52" ry="62" fill="#5a1030" {T}/>'
              '<ellipse cx="300" cy="405" rx="30" ry="20" fill="#ff6f91"/>'
              if ouvert else f'<path d="M255 375 Q278 355 300 375 Q322 395 345 372" fill="none" {T}/>')
    return f'''
    <path d="M250 700 L235 785 M350 700 L365 785" fill="none" stroke="#1c1420" stroke-width="18" stroke-linecap="round"/>
    <path d="M200 440 Q90 420 80 320 M400 440 Q510 420 520 320" fill="none" stroke="#1c1420" stroke-width="18" stroke-linecap="round"/>
    <rect x="190" y="40" width="220" height="680" rx="110" fill="#e9a94f" {T}/>
    <path d="M225 115 Q300 90 375 150 M222 520 Q300 495 378 555 M222 600 Q300 575 378 635" fill="none" stroke="#ffe0a3" stroke-width="30" stroke-linecap="round"/>
    <circle cx="258" cy="240" r="46" fill="#fff" {T}/><circle cx="348" cy="232" r="54" fill="#fff" {T}/>
    <circle cx="264" cy="245" r="14" fill="#1c1420"/><circle cx="342" cy="238" r="14" fill="#1c1420"/>
    <path d="M215 180 Q245 150 285 170 M325 160 Q365 140 400 172" fill="none" {T}/>
    {bouche}
    <path d="M462 190 Q445 225 465 232 Q486 226 462 190 Z" fill="#6fd3ff" {T}/>
    '''


def _gerard(ouvert: bool) -> str:
    bec = (f'<path d="M240 330 L300 300 L360 330 L300 350 Z" fill="#ffab2e" {T}/>'
           f'<path d="M258 372 L342 372 L300 430 Z" fill="#e07c14" {T}/>'
           if ouvert else f'<path d="M240 335 L300 305 L360 335 L300 392 Z" fill="#ffab2e" {T}/>')
    return f'''
    <path d="M250 700 L235 780 M235 780 L200 795 M235 780 L260 798 M350 700 L365 780 M365 780 L340 798 M365 780 L400 795" fill="none" stroke="#e8663c" stroke-width="18" stroke-linecap="round"/>
    <ellipse cx="300" cy="540" rx="190" ry="200" fill="#8c93a8" {T}/>
    <path d="M130 480 Q60 620 170 690 Q200 580 185 500 Z" fill="#6b728a" {T}/>
    <path d="M470 480 Q540 620 430 690 Q400 580 415 500 Z" fill="#6b728a" {T}/>
    <ellipse cx="300" cy="420" rx="130" ry="70" fill="#4fb59a" opacity="0.85"/>
    <circle cx="300" cy="270" r="150" fill="#9aa1b6" {T}/>
    <circle cx="245" cy="245" r="44" fill="#ffe14d" {T}/><circle cx="355" cy="245" r="44" fill="#ffe14d" {T}/>
    <circle cx="252" cy="255" r="15" fill="#1c1420"/><circle cx="348" cy="255" r="15" fill="#1c1420"/>
    <path d="M188 178 L292 222 M412 178 L308 222" fill="none" stroke="#1c1420" stroke-width="22" stroke-linecap="round"/>
    {bec}
    <path d="M300 440 L268 475 L300 610 L332 475 Z" fill="#c92a3a" {T}/>
    '''


PERSOS = {"biquette": _biquette, "jeanmi": _jeanmi, "gerard": _gerard}


def perso(nom: str, ouvert: bool) -> Image.Image:
    fichier = IMAGES / f"{nom}_{'ouvert' if ouvert else 'ferme'}.png"
    if fichier.exists():
        im = Image.open(fichier).convert("RGBA")
        return im.resize((int(im.width * 800 / im.height), 800), Image.LANCZOS)
    return _png(_svg(PERSOS[nom](ouvert), 600, 820, 600, 820))


# ---------------------------------------------------------------- décors

def _maison(x, y, w, h, mur, toit):
    fen = "".join(
        f'<rect x="{x + 25 + i * (w - 50) / 2}" y="{y + 40 + j * 110}" width="{(w - 50) / 2 - 20}" '
        f'height="70" rx="10" fill="#bfe8ff" {T}/>'
        for i in range(2) for j in range(max(1, int((h - 60) // 110))))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{mur}" {T}/>'
            f'<path d="M{x - 20} {y} L{x + w / 2} {y - 110} L{x + w + 20} {y} Z" fill="{toit}" {T}/>{fen}')


def _place(nuit: bool) -> str:
    ciel = ("#140f33", "#4a2a6e") if nuit else ("#6ec9ff", "#ffe3b8")
    astre = ('<circle cx="860" cy="260" r="110" fill="#e8e4ff"/><circle cx="910" cy="230" r="100" fill="#1c1544"/>'
             if nuit else '<circle cx="860" cy="260" r="120" fill="#ffe45c"/>')
    etoiles = "".join(f'<circle cx="{(i * 331) % 1080}" cy="{(i * 197) % 700}" r="{3 + i % 4}" fill="#fff"/>'
                      for i in range(60)) if nuit else ""
    colonnes = "".join(f'<rect x="{330 + i * 120}" y="920" width="60" height="380" fill="#fff7e8" {T}/>' for i in range(4))
    return f'''
    <defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{ciel[0]}"/><stop offset="1" stop-color="{ciel[1]}"/></linearGradient></defs>
    <rect width="1080" height="1920" fill="url(#c)"/>{etoiles}{astre}
    {_maison(-60, 900, 280, 400, "#ff9aa2", "#c94a5a")}{_maison(860, 860, 280, 440, "#8fd9c4", "#2f8f7a")}
    <rect x="270" y="820" width="540" height="480" fill="#f3d9a6" {T}/>{colonnes}
    <path d="M240 830 L540 600 L840 830 Z" fill="#e9bd73" {T}/>
    <text x="540" y="890" font-family="DejaVu Sans" font-weight="bold" font-size="64" text-anchor="middle" fill="#1c1420">MAIRIE</text>
    <path d="M540 600 L540 440" {T}/>
    <rect x="540" y="440" width="50" height="90" fill="#2449c9"/><rect x="590" y="440" width="50" height="90" fill="#fff"/><rect x="640" y="440" width="50" height="90" fill="#e8323c"/>
    <rect y="1300" width="1080" height="620" fill="{'#3b3357' if nuit else '#c9b8a6'}"/>
    <path d="M0 1300 H1080 M0 1470 H1080 M0 1690 H1080" stroke="#1c1420" stroke-width="6" opacity="0.25"/>
    '''


def _bureau() -> str:
    rayons = "".join(f'<path d="M540 900 L{540 + dx} -200" stroke="#ff7fb0" stroke-width="70" opacity="0.35"/>'
                     for dx in range(-900, 901, 300))
    return f'''
    <rect width="1080" height="1920" fill="#ffb3cf"/>{rayons}
    <rect x="310" y="380" width="460" height="380" rx="14" fill="#e8b04a" {T}/>
    <rect x="345" y="415" width="390" height="310" fill="#fff7e8" {T}/>
    <text x="540" y="560" font-family="DejaVu Sans" font-weight="bold" font-size="120" text-anchor="middle" fill="#ff3d8b">BOSS</text>
    <text x="540" y="670" font-family="DejaVu Sans" font-weight="bold" font-size="56" text-anchor="middle" fill="#1c1420">DEPUIS HIER</text>
    <rect y="1330" width="1080" height="590" fill="#8a4f2d" {T}/>
    <rect y="1330" width="1080" height="70" fill="#b06a3b" {T}/>
    '''


def _rue() -> str:
    return f'''
    <rect width="1080" height="1920" fill="#ffd27a"/>
    <circle cx="180" cy="300" r="110" fill="#fff3c4"/>
    {_maison(-40, 760, 380, 560, "#b9a2ff", "#6a4fc4")}{_maison(330, 640, 420, 680, "#ffc2a1", "#d9694a")}{_maison(740, 800, 400, 520, "#9fe0ff", "#3b88b5")}
    <rect x="380" y="1140" width="320" height="180" fill="#7a3d1d" {T}/>
    <rect x="360" y="1070" width="360" height="90" rx="20" fill="#fff" {T}/>
    <text x="540" y="1138" font-family="DejaVu Sans" font-weight="bold" font-size="52" text-anchor="middle" fill="#7a3d1d">BOULANGERIE</text>
    <rect y="1320" width="1080" height="600" fill="#6d6875"/>
    <path d="M60 1640 H300 M420 1640 H660 M780 1640 H1020" stroke="#ffe45c" stroke-width="28"/>
    '''


def decor(nom: str) -> Image.Image:
    fichier = IMAGES / f"decor_{nom}.png"
    if fichier.exists():
        return Image.open(fichier).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    corps = {"place": lambda: _place(False), "place_nuit": lambda: _place(True),
             "bureau": _bureau, "rue": _rue}[nom]()
    return _png(_svg(corps, 1080, 1920, 1080, 1920)).convert("RGB")
