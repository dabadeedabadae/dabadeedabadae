#!/usr/bin/env python3
"""Собирает меню профиля: одна подводная сцена, нарезанная на горизонтальные полосы (menu/*.svg).

Зачем полосы: в README на GitHub ссылки внутри картинки не работают, поэтому каждая строка меню — отдельная
картинка в своей ссылке. Все полосы — окна (viewBox) в одну и ту же сцену, поэтому фигура и свет не рвутся на стыках.

Текст превращается в кривые шрифтом Barlow Condensed (SIL OFL, tools/fonts/): так он одинаков на любой машине.

Запуск:  python3 tools/build_menu.py     (нужен пакет fonttools)
Что править: ITEMS (подписи, пояснения, ссылки), NAME и ROLE. После запуска обновятся menu/*.svg и кусок README
между <!-- menu:start --> и <!-- menu:end -->.
"""
import math
import random
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "tools" / "fonts"
OUT = ROOT / "menu"

NAME = "YELNUR AYAGAN"
ROLE = "SOFTWARE DEVELOPER · PYTHON · PHP · FLUTTER · ML"
HANDLE = "github.com/dabadeedabadae"

# (файл, подпись, пояснение, ссылка)
ITEMS = [
    ("about", "ABOUT", "Builds products end to end: backend, web, mobile, a bit of ML", "#about-me"),
    ("projects", "PROJECTS", "All repositories: FitCast, DoSmart, Legal AI and more", "https://github.com/dabadeedabadae?tab=repositories"),
    ("stack", "STACK", "Python · PHP · TypeScript · Go · Flutter · Swift · PostgreSQL", "#tech-stack"),
    ("fitcast", "FITCAST", "Capstone: a digital wardrobe from photos of real clothes", "https://github.com/dabadeedabadae/fitcast"),
    ("legal-ai", "LEGAL AI", "AI assistant that answers legal questions", "https://github.com/dabadeedabadae/legal-ai-module"),
    ("linkedin", "LINKEDIN", "Open to an internship or a junior developer role", "https://www.linkedin.com/in/yelnur-ayagan"),
]

W = 1200
TOP = 150          # высота шапки
ROW = 94           # высота строки меню
BOTTOM = 46        # высота нижней полосы
H = TOP + ROW * len(ITEMS) + BOTTOM

INK = "#04103a"


class Type:
    """Текст → кривые SVG."""

    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size, spacing=0.0):
        k = size / self.upm
        return sum(self.glyphs[self.cmap.get(ord(c), ".notdef")].width * k + spacing for c in text) - spacing

    def path(self, text, size, x, y, anchor="start", spacing=0.0, **attrs):
        k = size / self.upm
        if anchor == "end":
            x -= self.width(text, size, spacing)
        elif anchor == "middle":
            x -= self.width(text, size, spacing) / 2
        parts, pen_x = [], 0.0
        for c in text:
            g = self.glyphs[self.cmap.get(ord(c), ".notdef")]
            pen = SVGPathPen(self.glyphs)
            g.draw(pen)
            d = pen.getCommands()
            if d:
                parts.append(f'<path transform="translate({pen_x:.1f} 0)" d="{d}"/>')
            pen_x += g.width + spacing / k
        a = "".join(f' {key.replace("_", "-")}="{val}"' for key, val in attrs.items())
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})"{a}>{"".join(parts)}</g>'


BOLD = Type(FONTS / "BarlowCondensed-ExtraBoldItalic.ttf")
SEMI = Type(FONTS / "BarlowCondensed-SemiBoldItalic.ttf")


def defs():
    return f"""<defs>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#4aa3ee"/><stop offset=".22" stop-color="#1f6fd6"/><stop offset=".58" stop-color="#0c3596"/><stop offset="1" stop-color="#040c34"/></linearGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="body" gradientUnits="userSpaceOnUse" x1="200" y1="200" x2="460" y2="520"><stop offset="0" stop-color="#0c2f86"/><stop offset=".5" stop-color="#061a5c"/><stop offset="1" stop-color="{INK}"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#bfe6ff" stop-opacity=".95"/><stop offset=".6" stop-color="#5fb4ff" stop-opacity=".25"/><stop offset="1" stop-color="#5fb4ff" stop-opacity="0"/></linearGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#8fd0ff" stop-opacity=".42"/><stop offset="1" stop-color="#8fd0ff" stop-opacity="0"/></radialGradient>
<linearGradient id="shade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#020824" stop-opacity="0"/><stop offset="1" stop-color="#020824" stop-opacity=".62"/></linearGradient>
<filter id="blur8" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="blur3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>"""


def water():
    """Толща воды: градиент, лучи с поверхности, блики, косые плоскости."""
    out = [f'<rect width="{W}" height="{H}" fill="url(#sea)"/>']
    # лучи света: узкие клинья от поверхности, медленно «дышат»
    for i, (x, w, lean, o, dur) in enumerate([(60, 150, 230, .55, 9), (300, 90, 200, .4, 11), (470, 210, 260, .5, 13),
                                               (760, 70, 150, .32, 10), (900, 160, 210, .38, 12)]):
        out.append(f'<polygon points="{x},0 {x + w},0 {x + w + lean - 40},{H * .82:.0f} {x + lean - 90},{H * .82:.0f}" fill="url(#ray)" opacity="{o}">'
                   f'<animate attributeName="opacity" values="{o};{o * .45:.2f};{o}" dur="{dur}s" repeatCount="indefinite"/></polygon>')
    # рябь у поверхности
    out.append('<g opacity=".55">')
    for i in range(7):
        y = 10 + i * 11
        x0 = -200 + (i * 137) % 260
        d = f"M{x0} {y}" + "".join(f" q 60 {(-1) ** (j + i) * 7} 120 0" for j in range(13))
        out.append(f'<path d="{d}" fill="none" stroke="#dff3ff" stroke-opacity="{.5 - i * .06:.2f}" stroke-width="{2.2 - i * .2:.1f}">'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;{(-1) ** i * 60} 0;0 0" dur="{10 + i * 2}s" repeatCount="indefinite"/></path>')
    out.append("</g>")
    # косые плоскости в глубине: придают сцене движение по диагонали
    for x, y, w, h, o in [(-80, 300, 520, 90, .10), (120, 520, 620, 60, .08), (560, 96, 700, 44, .10), (-40, 660, 460, 40, .07)]:
        out.append(f'<polygon points="{x},{y + h} {x + w},{y} {x + w},{y + h * .45:.0f} {x},{y + h * 1.45:.0f}" fill="#9fd4ff" opacity="{o}"/>')
    # взвесь: мелкие частицы
    for _ in range(46):
        x, y, r = random.uniform(0, W), random.uniform(60, H), random.uniform(.8, 2.2)
        dur = random.uniform(5, 11)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#cfeaff" opacity="{random.uniform(.12, .5):.2f}">'
                   f'<animate attributeName="opacity" values=".05;.55;.05" dur="{dur:.1f}s" begin="-{random.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
    return "\n".join(out)


def limb(p1, r1, p2, r2):
    """Сужающийся сегмент тела: два круга и четырёхугольник по внешним касательным."""
    (x1, y1), (x2, y2) = p1, p2
    d = math.hypot(x2 - x1, y2 - y1) or 1
    a = math.atan2(y2 - y1, x2 - x1)
    b = math.acos(max(-1, min(1, (r1 - r2) / d)))
    pts = []
    for (cx, cy, r), sign in (((x1, y1, r1), 1), ((x2, y2, r2), 1), ((x2, y2, r2), -1), ((x1, y1, r1), -1)):
        pts.append(f"{cx + r * math.cos(a + sign * b):.1f},{cy + r * math.sin(a + sign * b):.1f}")
    return (f'<polygon points="{" ".join(pts)}"/><circle cx="{x1:.1f}" cy="{y1:.1f}" r="{r1}"/>'
            f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{r2}"/>')


def chain(points, radii):
    return "".join(limb(points[i], radii[i], points[i + 1], radii[i + 1]) for i in range(len(points) - 1))


def body_parts():
    """Силуэт человека, который медленно уходит в глубину спиной вниз: голова ниже, руки и ноги тянутся к поверхности.

    Пропорции — около 7,5 «голов»; все точки в координатах сцены. Дальние рука и нога рисуются отдельно (темнее).
    """
    chest, pelvis = (270, 452), (356, 390)
    far = chain([(288, 432), (304, 364), (332, 312), (346, 288)], [13, 10, 7, 4.5])            # дальняя рука
    far += chain([(364, 398), (452, 386), (520, 322), (548, 312)], [19, 13, 8.5, 5.5])         # дальняя нога
    near = limb(chest, 35, pelvis, 27)                                                         # корпус
    near += limb((262, 446), 30, (300, 424), 30)                                               # плечи и грудь
    near += limb((252, 466), 12, (232, 484), 10.5)                                             # шея
    near += chain([(262, 440), (226, 382), (214, 322), (221, 294)], [14, 10.5, 7.5, 5])        # ближняя рука
    near += chain([(350, 384), (420, 326), (430, 236), (454, 214)], [20, 14, 9, 6])            # ближняя нога
    # голова запрокинута; волосы поднимаются к поверхности
    near += '<ellipse cx="216" cy="498" rx="23" ry="27" transform="rotate(-40 216 498)"/>'
    near += ('<path d="M198 502 C 178 472 184 440 200 420 C 203 438 209 446 216 451 C 213 430 222 414 237 406 '
             'C 236 426 242 438 249 447 C 253 454 250 464 244 471 C 228 464 210 474 198 502 Z"/>')
    # полы куртки и штанина тоже тянутся вверх
    near += '<path d="M318 384 Q 352 330 392 322 Q 388 356 366 390 Z"/>'
    near += '<path d="M290 404 Q 300 356 330 338 Q 334 370 322 400 Z"/>'
    near += '<path d="M416 250 Q 404 224 420 206 Q 432 224 444 244 Z"/>'
    return far, near


def figure():
    # Фигура неподвижна: полосы — отдельные картинки и стартуют не одновременно, движение рвалось бы на стыках.
    # Живым остаётся то, что на стыках незаметно: свечение, лучи, взвесь и пузырьки.
    far, near = body_parts()
    return f"""
<ellipse cx="340" cy="400" rx="270" ry="230" fill="url(#halo)">
<animate attributeName="opacity" values="1;.55;1" dur="8s" repeatCount="indefinite"/></ellipse>
<g>
<g transform="translate(330 405) scale(1.16) rotate(-3) translate(-340 -400)">
<g fill="#0a2a7a">{far}</g>
<g fill="#bfe6ff" opacity=".9" transform="translate(-5 -4)" filter="url(#blur3)">{near}</g>
<g fill="url(#body)">{near}</g>
</g>
</g>"""


def bubbles():
    """Пузырьки воздуха: поднимаются от лица к поверхности, покачиваясь."""
    out = []
    for i in range(16):
        x = random.uniform(190, 300) + i * 2
        r = random.choice([2.2, 2.8, 3.4, 4.2, 5.2, 6.5, 8.5])
        dur = random.uniform(6.5, 11.5)
        begin = random.uniform(0, dur)
        sway = random.uniform(8, 26) * random.choice([-1, 1])
        y0 = random.uniform(470, 520)
        out.append(
            f'<circle cx="{x:.0f}" cy="{y0:.0f}" r="{r}" fill="#e9f7ff" fill-opacity=".10" stroke="#e9f7ff" stroke-opacity=".8" stroke-width="{max(1, r * .22):.1f}">'
            f'<animate attributeName="cy" values="{y0:.0f};-20" dur="{dur:.1f}s" begin="-{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{x:.0f};{x + sway:.0f};{x - sway * .4:.0f};{x + sway * .7:.0f}" dur="{dur:.1f}s" begin="-{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.86;1" dur="{dur:.1f}s" begin="-{begin:.1f}s" repeatCount="indefinite"/></circle>')
    # редкие пузырьки по всей сцене
    for _ in range(10):
        x, r, dur = random.uniform(560, W - 40), random.choice([1.8, 2.4, 3.2]), random.uniform(12, 20)
        out.append(f'<circle cx="{x:.0f}" cy="{H + 10}" r="{r}" fill="none" stroke="#d6efff" stroke-opacity=".5" stroke-width="1">'
                   f'<animate attributeName="cy" values="{H + 10};-10" dur="{dur:.1f}s" begin="-{random.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
    return "\n".join(out)


def header():
    """[(y_min, y_max, svg)] — шапка: имя, роль, адрес профиля."""
    x = 1136
    return [
        (0, H, f'<rect x="{W * .42:.0f}" width="{W * .58:.0f}" height="{H}" fill="url(#shade)"/>'),
        (20, 100, BOLD.path(NAME, 58, x, 84, anchor="end", spacing=1.5, fill="#ffffff")),
        (90, 126, SEMI.path(ROLE, 19, x - 2, 116, anchor="end", spacing=1.6, fill="#bfe3ff")),
        (126, 142, f'<polygon points="{x - 430},132 {x + 6},132 {x + 2},137 {x - 434},137" fill="#7fd0ff"/>'),
        (24, 52, SEMI.path(HANDLE, 16, 44, 44, spacing=1.4, fill="#e6f5ff", opacity=".85")),
    ]


def menu():
    """[(y_min, y_max, svg)] — строки меню; запас по высоте учитывает наклон строки."""
    out = []
    for i, (_key, label, note, _url) in enumerate(ITEMS):
        y0 = TOP + i * ROW
        base = y0 + 62
        x = 1136 - i * 14            # строки ступенькой уходят влево: меню стоит по диагонали
        size = 74
        w = BOLD.width(label, size, 1.0)
        g = [f'<g transform="rotate(-3.2 {x} {base})">']
        # номер и тонкая линия-указатель
        g.append(SEMI.path(f"{i + 1:02d}", 22, x - w - 22, base - 34, anchor="end", spacing=1, fill="#7fd0ff"))
        g.append(f'<polygon points="{x - w - 150},{base - 18} {x - w - 20},{base - 18} {x - w - 22},{base - 15} {x - w - 152},{base - 15}" fill="#7fd0ff" opacity=".7"/>')
        # подпись: тень со сдвигом и сам текст
        g.append(BOLD.path(label, size, x + 5, base + 5, anchor="end", spacing=1.0, fill="#0a2f9a"))
        g.append(BOLD.path(label, size, x, base, anchor="end", spacing=1.0, fill="#ffffff"))
        g.append(SEMI.path(note, 19.5, x - 2, base + 25, anchor="end", spacing=.5, fill="#cfe9ff"))
        # стрелка: строка — ссылка
        g.append(f'<polygon points="{x + 16},{base - 44} {x + 34},{base - 28} {x + 12},{base - 18}" fill="#7fd0ff"/>')
        g.append("</g>")
        out.append((base - 80, base + 70, "\n".join(g)))
    return out


def scene(y=0, h=None):
    """Сцена для окна [y, y+h]: вода, фигура и пузырьки целиком, текст — только тот, что попадает в окно."""
    h = H if h is None else h
    text = [svg for (top, bottom, svg) in header() + menu() if bottom >= y and top <= y + h]
    return "\n".join([defs(), water(), figure(), bubbles(), *text])


def strip(y, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y} {W} {h}" width="{W}" height="{h}" role="img" aria-label="{title}">\n'
            f"<title>{title}</title>\n{body}\n</svg>\n")


def readme_block():
    parts = [f'<a href="https://github.com/dabadeedabadae"><img src="./menu/00-top.svg" width="100%" align="top" alt="{NAME} — {ROLE.lower()}" /></a>']
    for i, (key, label, note, url) in enumerate(ITEMS):
        parts.append(f'<a href="{url}"><img src="./menu/{i + 1:02d}-{key}.svg" width="100%" align="top" alt="{label} — {note}" /></a>')
    # Нижняя полоса тоже в ссылке: картинку без ссылки GitHub сам делает ссылкой на её файл.
    parts.append('<a href="https://github.com/dabadeedabadae"><img src="./menu/99-bottom.svg" width="100%" align="top" alt="" /></a>')
    # Одной строкой и без пробелов между тегами: иначе между полосами появляются щели.
    return '<p align="center">' + "".join(parts) + "</p>"


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()

    def write(name, y, h, title):
        random.seed(7)   # частицы и пузырьки должны совпадать во всех полосах
        (OUT / name).write_text(strip(y, h, title, scene(y, h)), encoding="utf-8")

    write("preview.svg", 0, H, f"{NAME} — profile menu")
    write("00-top.svg", 0, TOP, NAME)
    for i, (key, label, note, _url) in enumerate(ITEMS):
        write(f"{i + 1:02d}-{key}.svg", TOP + i * ROW, ROW, f"{label} — {note}")
    write("99-bottom.svg", H - BOTTOM, BOTTOM, "")
    readme = ROOT / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        block = f"<!-- menu:start -->\n{readme_block()}\n<!-- menu:end -->"
        if "<!-- menu:start -->" in text:
            text = re.sub(r"<!-- menu:start -->.*?<!-- menu:end -->", lambda _m: block, text, flags=re.S)
            readme.write_text(text, encoding="utf-8")
    total = sum(p.stat().st_size for p in OUT.glob("*.svg"))
    print(f"Сцена {W}×{H}, полос {len(ITEMS) + 2}, всего {total // 1024} КБ")


if __name__ == "__main__":
    main()
