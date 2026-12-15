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
TOP = 118          # высота шапки
ROW = 112          # высота строки меню: крупная надпись и строка пояснения под ней
BOTTOM = 42        # высота нижней полосы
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
<stop offset="0" stop-color="#3f9bf0"/><stop offset=".2" stop-color="#1668d8"/><stop offset=".55" stop-color="#0a2f9c"/><stop offset="1" stop-color="#030a30"/></linearGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="skin" gradientUnits="userSpaceOnUse" x1="120" y1="200" x2="560" y2="640"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#d9efff"/><stop offset="1" stop-color="#9fd0ff"/></linearGradient>
<linearGradient id="cloth" gradientUnits="userSpaceOnUse" x1="140" y1="220" x2="600" y2="620"><stop offset="0" stop-color="#3f8cf0"/><stop offset=".55" stop-color="#1f5fd0"/><stop offset="1" stop-color="#113fa6"/></linearGradient>
<linearGradient id="pick" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#9fd8ff"/></linearGradient>
<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#bfe6ff" stop-opacity=".55"/><stop offset=".6" stop-color="#7fc4ff" stop-opacity=".16"/><stop offset="1" stop-color="#7fc4ff" stop-opacity="0"/></radialGradient>
<linearGradient id="shade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#020824" stop-opacity="0"/><stop offset="1" stop-color="#020824" stop-opacity=".5"/></linearGradient>
<linearGradient id="deep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020824" stop-opacity="0"/><stop offset="1" stop-color="#020824" stop-opacity=".7"/></linearGradient>
<filter id="blur8" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="blur3" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2"/></filter>
</defs>"""


def water():
    """Толща воды: градиент, острые косые плоскости, лучи с поверхности, блики, взвесь."""
    out = [f'<rect width="{W}" height="{H}" fill="url(#sea)"/>']
    # острые плоскости: большие треугольники и клинья разных синих — на них держится диагональ сцены
    shards = [
        ("0,0 520,0 0,430", "#5fb4ff", .22), ("0,0 250,0 0,640", "#bfe6ff", .12),
        ("1200,0 1200,300 640,0", "#0b3bb6", .55), (f"1200,60 1200,520 760,{H} 520,{H}", "#062a8c", .55),
        (f"0,{H} 0,{H - 200} 430,{H}", "#041a66", .7), (f"300,{H} 1200,{H - 290} 1200,{H}", "#03103f", .6),
        (f"560,0 700,0 250,{H} 150,{H}", "#8fd0ff", .10), (f"820,0 870,0 520,{H} 490,{H}", "#d6efff", .10),
        ("0,300 0,340 1200,120 1200,96", "#bfe6ff", .08),
    ]
    for pts, color, o in shards:
        out.append(f'<polygon points="{pts}" fill="{color}" opacity="{o}"/>')
    # лучи света: клинья от поверхности, медленно «дышат»
    for x, w, lean, o, dur in [(40, 130, 240, .6, 9), (250, 70, 220, .42, 11), (400, 190, 280, .5, 13), (690, 60, 170, .3, 10)]:
        out.append(f'<polygon points="{x},0 {x + w},0 {x + w + lean - 60},{H * .86:.0f} {x + lean - 110},{H * .86:.0f}" fill="url(#ray)" opacity="{o}">'
                   f'<animate attributeName="opacity" values="{o};{o * .4:.2f};{o}" dur="{dur}s" repeatCount="indefinite"/></polygon>')
    # рябь у поверхности
    out.append('<g opacity=".6">')
    for i in range(6):
        y = 8 + i * 10
        x0 = -200 + (i * 137) % 260
        d = f"M{x0} {y}" + "".join(f" q 60 {(-1) ** (j + i) * 7} 120 0" for j in range(13))
        out.append(f'<path d="{d}" fill="none" stroke="#eaf7ff" stroke-opacity="{.55 - i * .07:.2f}" stroke-width="{2.4 - i * .25:.1f}">'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;{(-1) ** i * 60} 0;0 0" dur="{10 + i * 2}s" repeatCount="indefinite"/></path>')
    out.append("</g>")
    out.append(f'<rect y="{H * .5:.0f}" width="{W}" height="{H * .5:.0f}" fill="url(#deep)"/>')
    # взвесь
    for _ in range(40):
        x, y, r = random.uniform(0, W), random.uniform(60, H), random.uniform(.8, 2.4)
        dur = random.uniform(5, 11)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#cfeaff" opacity="{random.uniform(.12, .5):.2f}">'
                   f'<animate attributeName="opacity" values=".05;.6;.05" dur="{dur:.1f}s" begin="-{random.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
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


_clip = [0]


def shaded(shapes, light, dark, dx=-9, dy=-8):
    """Часть фигуры в два тона: тёмная основа и светлая копия со сдвигом к свету, обрезанная по основе.
    Получается мягкая «целлулоидная» тень по нижнему правому краю каждой формы."""
    _clip[0] += 1
    cid = f"c{_clip[0]}"
    return (f'<clipPath id="{cid}">{shapes}</clipPath><g fill="{dark}">{shapes}</g>'
            f'<g clip-path="url(#{cid})"><g fill="{light}" transform="translate({dx} {dy})">{shapes}</g></g>')


def figure():
    """Человек, уходящий в глубину спиной вниз: голова ниже тела, одна рука тянется к поверхности.

    Оригинальная фигура из простых форм, около 7,5 «голов». Фигура неподвижна: полосы — отдельные картинки
    и стартуют не одновременно, движение рвалось бы на стыках. Живыми остаются свет, взвесь и пузырьки.
    """
    _clip[0] = 0
    navy, ink = "#0a2c86", "#051650"
    # — дальние рука и нога (темнее, за телом) —
    far = shaded(chain([(286, 474), (334, 404), (392, 352)], [18, 14, 10]), "#2a6fdc", "#0f3fa8")       # рукав
    far += shaded(chain([(392, 352), (420, 326)], [9, 6]), "#cfe8ff", "#7fb6f2")                           # кисть
    far += shaded(chain([(392, 436), (506, 440), (590, 380)], [26, 18, 12]), "#1c56c2", navy)             # штанина
    far += shaded(chain([(590, 380), (628, 374)], [12, 8]), "#16409c", ink)                               # ботинок
    # — корпус: пиджак, полы тянутся вверх —
    jacket = limb((250, 504), 47, (372, 424), 37)
    jacket += limb((236, 482), 30, (300, 452), 34)
    jacket += '<path d="M322 408 Q 372 330 430 318 Q 426 372 392 430 Z"/>'
    jacket += '<path d="M282 440 Q 300 366 350 344 Q 352 396 330 446 Z"/>'
    body = shaded(jacket, "url(#cloth)", navy)
    # рубашка и галстук, который поднимается вверх
    body += '<path d="M212 498 L 262 470 L 258 520 Z" fill="#eaf6ff"/>'
    body += '<path d="M244 494 Q 262 440 252 396 Q 274 432 268 488 Z" fill="#061a5c"/>'
    # — ближняя нога —
    near_leg = shaded(chain([(374, 414), (474, 350), (482, 234)], [28, 20, 13]), "#2a6fdc", navy)
    near_leg += '<path d="M468 250 Q 452 216 470 194 Q 488 214 500 240 Z" fill="#1c56c2"/>'                # штанина тянется вверх
    near_leg += shaded(chain([(482, 234), (516, 204)], [13, 9]), "#16409c", ink)                         # ботинок
    # — ближняя рука тянется к поверхности —
    arm = shaded(chain([(236, 478), (212, 386), (236, 306)], [20, 15, 11]), "url(#cloth)", navy)
    arm += '<path d="M222 324 Q 214 296 226 278 Q 240 294 250 314 Z" fill="#eaf6ff"/>'                    # манжета
    hand = chain([(238, 300), (250, 266)], [10, 7])
    hand += chain([(250, 268), (262, 240)], [4.5, 3]) + chain([(246, 266), (250, 234)], [4.5, 3])
    hand += chain([(240, 268), (238, 238)], [4.2, 2.8]) + chain([(254, 276), (274, 258)], [4.2, 2.8])
    arm += shaded(hand, "url(#skin)", "#8fc0f4", -4, -4)
    # — шея и голова: человек лежит на спине, лицо смотрит вверх —
    head = limb((218, 520), 16, (194, 538), 14)
    head += '<ellipse cx="172" cy="554" rx="31" ry="36" transform="rotate(-42 172 554)"/>'
    face = shaded(head, "url(#skin)", "#8fc0f4", -7, -6)
    # закрытый глаз, бровь и рот — тонкими штрихами
    face += ('<path d="M150 540 q 8 -7 17 -3" fill="none" stroke="#123a9c" stroke-width="2.6" stroke-linecap="round"/>'
             '<path d="M144 531 q 10 -9 22 -5" fill="none" stroke="#123a9c" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
             '<path d="M170 527 q 5 -3 9 1" fill="none" stroke="#123a9c" stroke-width="2.2" stroke-linecap="round" opacity=".75"/>')
    # волосы: темя и затылок, пряди поднимаются к поверхности слева от лица
    hair = ('<path d="M146 592 C 126 580 118 556 126 532 C 132 548 140 556 150 560 C 156 572 168 584 186 590 '
            'C 200 594 208 586 212 574 C 216 590 208 606 190 610 C 172 612 156 604 146 592 Z"/>'
            '<path d="M128 566 C 104 536 104 494 124 462 C 126 488 132 504 142 514 C 134 484 142 452 164 432 '
            'C 162 462 168 482 178 496 C 170 512 150 526 138 548 C 134 556 132 562 128 566 Z"/>')
    face += shaded(hair, "#1a4cb8", "#061650", -6, -5)
    return f"""
<ellipse cx="350" cy="420" rx="330" ry="290" fill="url(#halo)">
<animate attributeName="opacity" values="1;.6;1" dur="8s" repeatCount="indefinite"/></ellipse>
<g transform="translate(330 420) rotate(-4) scale(1.02) translate(-350 -420)">
<g opacity=".5" filter="url(#blur8)" fill="#bfe6ff" transform="translate(-8 -8)">{jacket}</g>
{far}
{near_leg}
{body}
{arm}
{face}
</g>"""


def bubbles():
    """Пузырьки воздуха: поднимаются от лица к поверхности, покачиваясь."""
    out = []
    for i in range(16):
        x = random.uniform(150, 290) + i * 2
        r = random.choice([2.2, 2.8, 3.4, 4.2, 5.2, 6.5, 8.5])
        dur = random.uniform(6.5, 11.5)
        begin = random.uniform(0, dur)
        sway = random.uniform(8, 26) * random.choice([-1, 1])
        y0 = random.uniform(500, 560)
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
    """[(y_min, y_max, svg)] — шапка: имя крупно, роль, адрес профиля."""
    return [
        (0, H, f'<rect x="{W * .5:.0f}" width="{W * .5:.0f}" height="{H}" fill="url(#shade)"/>'),
        (0, 110, f'<polygon points="36,26 500,26 484,98 20,98" fill="#041a66" opacity=".55"/>'),
        (20, 100, BOLD.path(NAME, 50, 52, 76, spacing=1.2, fill="#ffffff")),
        (70, 110, SEMI.path(ROLE, 15.5, 54, 94, spacing=1.3, fill="#bfe3ff")),
        (10, 50, SEMI.path(HANDLE, 15, 1150, 40, anchor="end", spacing=1.4, fill="#e6f5ff", opacity=".8")),
    ]


def menu():
    """[(y_min, y_max, svg)] — строки меню: огромные плотные надписи со сдвигами, первый пункт выделен светлой плашкой.
    Пояснение — мелкой строкой под надписью, по правому краю: слева от надписей место занято фигурой."""
    out = []
    shift = [0, -54, -14, -78, -30, -62]
    size = 106
    for i, (_key, label, note, _url) in enumerate(ITEMS):
        y0 = TOP + i * ROW
        base = y0 + 76
        x = 1150 + shift[i % len(shift)]
        w = BOLD.width(label, size, 0)
        g = [f'<g transform="rotate(-4.5 {x} {base})">']
        if i == 0:
            # выделенный пункт: светлая скошенная плашка, текст тёмный
            plate = f"{x - w - 44},{base - 84} {x + 34},{base - 92} {x + 16},{base + 8} {x - w - 66},{base + 16}"
            g.append(f'<polygon points="{plate}" fill="#041a66" opacity=".5" transform="translate(10 10)"/>')
            g.append(f'<polygon points="{plate}" fill="url(#pick)"/>')
            g.append(BOLD.path(label, size, x, base, anchor="end", fill="#0a2f9a"))
        else:
            tone = "#ffffff" if i % 2 else "#d4ecff"
            g.append(BOLD.path(label, size, x + 7, base + 7, anchor="end", fill="#041a66", opacity=".85"))
            g.append(BOLD.path(label, size, x, base, anchor="end", fill=tone))
        g.append(SEMI.path(note, 16.5, x - 4, base + 31, anchor="end", spacing=.5, fill="#d6ecff"))
        g.append("</g>")
        out.append((base - 130, base + 80, "\n".join(g)))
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
