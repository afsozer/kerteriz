#!/usr/bin/env python3
"""Azimut 03 — pusula/navigasyon ana-digi. İskelet Klasik ile aynı (analog merkezde,
altta dijital gösterge, 9'da hava, 3'te pil); tasarım yeni:
  - 360° kerteriz bezeli (30°'de derece rakamları, 0°'da turuncu kuzey üçgeni)
  - krem 'lume' indeksler, ok uçlu saat ibresi, kılıç dakika ibresi
  - saniye = pusula iğnesi (turuncu ileri uç, gri kuyruk)
  - altta çerçeveli LCD penceresi: kendi çizdiğimiz 7 segment bitmap font + tarih
  - AOD: yalnız dış hatlar (iskelet ibreler), düşük piksel
Çıktı: src-03/res/... ve preview/azimut03-*.png (tasarım önizlemesi, cihaz görüntüsü değil)"""
import sys, shutil, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate as g
from generate import canvas, down, line, circle, text, polar, sp, font, rotate_hand, sheet, S, W, CX, CY, FONTS, PREV
from PIL import Image, ImageDraw, ImageFont

ROOT = g.ROOT
SRC = ROOT / 'src-03'
OUT = SRC / 'res/drawable-nodpi'; OUT.mkdir(parents=True, exist_ok=True)

BEZEL_BG  = (13, 17, 21, 255)
RING      = (44, 53, 61, 255)
TICK_M    = (86, 96, 104, 255)
TICK_5    = (196, 202, 206, 255)
DEG_NUM   = (128, 138, 146, 255)
LUME      = (241, 233, 216, 255)
FRAME     = (206, 211, 214, 255)
ORANGE    = (255, 94, 52, 255)
BRAND     = (112, 122, 130, 255)
WIN_BG    = (5, 7, 9, 255)
WIN_EDGE  = (52, 63, 72, 255)
AMB       = (120, 128, 134, 255)
AMB_DIM   = (70, 76, 80, 255)
AMB_OR    = (150, 70, 45, 255)

# LCD penceresi (480 uzayı)
WIN = (152, 288, 328, 376)          # x0, y0, x1, y1
TIME_BOX = (152, 295, 176, 46)      # PartText x, y, w, h
DATE_BOX = (152, 350, 176, 24)
GW, GH, CW = 28, 44, 12             # rakam ve iki nokta glif boyutu

def rrect(d, box, r, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=outline, width=int(width * S))

def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([sp(p) for p in pts], fill=fill)
    if outline:
        d.line([sp(p) for p in pts + [pts[0]]], fill=outline, width=int(width * S), joint='curve')

def rot_pts(c, pts, deg):
    """yerel (dx, dy; dy<0 dışa) noktaları merkez etrafında döndür"""
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in pts]

# ---------------------------------------------------------------- kadran
def index_pts(r0, r1, hw):
    return [(-hw, -r1), (hw, -r1), (hw, -r0), (-hw, -r0)]

def draw_dial(ambient=False):
    im = canvas(); d = ImageDraw.Draw(im)
    if not ambient:
        circle(d, (CX, CY), 240, fill=BEZEL_BG)
        circle(d, (CX, CY), 205, fill=(0, 0, 0, 255))
        circle(d, (CX, CY), 205, outline=RING, width=1.2)
        circle(d, (CX, CY), 154, outline=(22, 28, 33, 255), width=1)
    # dakika izi / kerteriz bezeli
    for i in range(60):
        deg = i * 6
        if i % 5 == 0:
            if i == 0: continue
            line(d, polar(CX, CY, 224, deg), polar(CX, CY, 238, deg), AMB_DIM if ambient else TICK_5, 2.4)
        elif not ambient:
            line(d, polar(CX, CY, 231, deg), polar(CX, CY, 238, deg), TICK_M, 1.3)
    # kuzey üçgeni
    tri = [polar(CX, CY, 239, -5.2), polar(CX, CY, 239, 5.2), polar(CX, CY, 221, 0)]
    poly(d, tri, fill=None if ambient else ORANGE, outline=AMB_OR if ambient else None, width=1.4)
    if not ambient:
        f = font('Barlow-SemiBold.ttf', 14)
        for k in range(1, 12):
            deg = k * 30
            text(d, polar(CX, CY, 213, deg), f'{deg:03d}' if deg < 100 else str(deg), f, DEG_NUM)
    # saat indeksleri (krem lume)
    for h in range(12):
        deg = h * 30
        r0, r1, hw = (162, 198, 5.5)
        if h == 6: r0 = 178
        shapes = [index_pts(r0, r1, hw)]
        if h == 0:
            shapes = [[(x - 7.5, y) for x, y in index_pts(r0, r1, 4.2)], [(x + 7.5, y) for x, y in index_pts(r0, r1, 4.2)]]
        for s in shapes:
            p = rot_pts((CX, CY), s, deg)
            if ambient: poly(d, p, outline=AMB, width=1.3)
            else: poly(d, p, fill=LUME, outline=(150, 145, 134, 255), width=0.8)
    if not ambient:
        text(d, (CX, 146), 'A Z İ M U T', font('Barlow-Medium.ttf', 13), BRAND)
    # LCD penceresi
    if ambient:
        rrect(d, WIN, 14, outline=AMB_DIM, width=1.2)
    else:
        rrect(d, WIN, 14, fill=WIN_BG, outline=WIN_EDGE, width=1.6)
        rrect(d, (WIN[0] + 3, WIN[1] + 3, WIN[2] - 3, WIN[3] - 3), 11, outline=(16, 20, 24, 255), width=1)
        line(d, (WIN[0] + 22, 348), (WIN[2] - 22, 348), (26, 32, 38, 255), 1)
    return down(im)

# ---------------------------------------------------------------- ikonlar (hava 9'da, pil 3'te)
def draw_icons():
    im = canvas(); d = ImageDraw.Draw(im)
    # termometre
    x, y = 142, 206
    rrect(d, (x - 3, y - 11, x + 3, y + 4), 3, outline=ORANGE, width=1.6)
    circle(d, (x, y + 6), 5, fill=ORANGE)
    line(d, (x, y - 5), (x, y + 4), ORANGE, 1.8)
    # pil
    x, y = 338, 206
    rrect(d, (x - 11, y - 6, x + 9, y + 6), 2, outline=ORANGE, width=1.6)
    rrect(d, (x + 10, y - 2.5, x + 12.5, y + 2.5), 1, fill=ORANGE)
    rrect(d, (x - 8, y - 3, x + 1, y + 3), 1, fill=ORANGE)
    return down(im)

# ---------------------------------------------------------------- 7 segment bitmap font
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd',
       '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}

def draw_glyph(ch, color):
    if ch == ':':
        im = canvas(CW, GH); d = ImageDraw.Draw(im)
        k = math.tan(math.radians(6))
        for yy in (15, 30):
            circle(d, (CW / 2 + (GH / 2 - yy) * k, yy), 2.9, fill=color)
        return down(im, CW, GH)
    im = canvas(GW, GH); d = ImageDraw.Draw(im)
    t, gap, k = 5.2, 1.3, math.tan(math.radians(6))
    L, R, T, M, B = 4.5, GW - 4.5, 3.2, GH / 2, GH - 3.2
    def sl(p): return (p[0] + (GH / 2 - p[1]) * k, p[1])
    def hseg(x1, x2, y):
        x1 += gap; x2 -= gap; h = t / 2
        return [(x1, y), (x1 + h, y - h), (x2 - h, y - h), (x2, y), (x2 - h, y + h), (x1 + h, y + h)]
    def vseg(x, y1, y2):
        y1 += gap; y2 -= gap; h = t / 2
        return [(x, y1), (x + h, y1 + h), (x + h, y2 - h), (x, y2), (x - h, y2 - h), (x - h, y1 + h)]
    segs = {'a': hseg(L, R, T), 'g': hseg(L, R, M), 'd': hseg(L, R, B),
            'f': vseg(L, T, M), 'b': vseg(R, T, M), 'e': vseg(L, M, B), 'c': vseg(R, M, B)}
    for s in SEG[ch]:
        d.polygon([sp(sl(p)) for p in segs[s]], fill=color)
    return down(im, GW, GH)

# ---------------------------------------------------------------- ibreler
def mirror(half):  # sağ yarı (x>=0) → kapalı çokgen
    return half + [(-x, y) for x, y in reversed(half)]

def hour_shape(P):
    outer = mirror([(0, 2), (10, 36), (4.6, 36), (4.6, P - 8), (6.8, P), (4.6, P + 8), (3.8, P + 22), (0, P + 22)])
    inner = mirror([(0, 9), (6.6, 32), (0, 32)]) + []
    shaft = mirror([(0, 40), (2.2, 40), (2.2, P - 14), (0, P - 14)])
    return outer, [inner, shaft]

def minute_shape(P):
    outer = mirror([(0, 2), (5.6, 34), (4.6, P - 8), (6.4, P), (4.6, P + 8), (3.6, P + 28), (0, P + 31)])
    inner = mirror([(0, 12), (3.2, 36), (2.4, P - 16), (0, P - 16)])
    return outer, [inner]

def draw_hand(kind, ambient=False):
    if kind == 'hour': w, h, P = 22, 140, 118; outer, inners = hour_shape(P)
    else: w, h, P = 16, 226, 196; outer, inners = minute_shape(P)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    o = [(x + w / 2, y) for x, y in outer]
    if ambient:
        poly(d, o, outline=AMB, width=1.5)
    else:
        poly(d, o, fill=FRAME, outline=(120, 127, 132, 255), width=0.8)
        for inn in inners:
            poly(d, [(x + w / 2, y) for x, y in inn], fill=LUME)
    return down(im, w, h), (w, h, (w // 2, P))

def draw_second():
    w, h, P = 24, 480, 240
    im = canvas(w, h); d = ImageDraw.Draw(im); c = 12
    line(d, (c, 40), (c, P), ORANGE, 1.8)
    line(d, (c, P), (c, P + 54), (196, 202, 206, 255), 1.8)
    poly(d, [(c, 56), (c + 5.2, 76), (c, 96), (c - 5.2, 76)], fill=ORANGE)
    poly(d, [(c, P + 28), (c + 4.6, P + 42), (c, P + 56), (c - 4.6, P + 42)], fill=(196, 202, 206, 255))
    circle(d, (c, P), 5.5, fill=ORANGE)
    return down(im, w, h), (w, h, (c, P))

def draw_cap():
    im = canvas(24, 24); d = ImageDraw.Draw(im)
    circle(d, (12, 12), 7.5, fill=(10, 12, 14, 255), outline=ORANGE, width=1.8)
    circle(d, (12, 12), 2.2, fill=(206, 211, 214, 255))
    return down(im, 24, 24)

def draw_cap_ambient():
    im = canvas(24, 24); d = ImageDraw.Draw(im)
    circle(d, (12, 12), 6.5, fill=(0, 0, 0, 255), outline=AMB, width=1.4)
    return down(im, 24, 24)

# ---------------------------------------------------------------- önizleme kompoziti
def time_image(s, glyphs):
    ws = [CW if ch == ':' else GW for ch in s]
    im = Image.new('RGBA', (sum(ws), GH), (0, 0, 0, 0)); x = 0
    for ch, wd in zip(s, ws):
        im.alpha_composite(glyphs[ch], (x, 0)); x += wd
    return im

def composite(ambient=False, hour=10, minute=9, second=38, temp='24°', batt='%82', date='Çar 23 Eyl'):
    base = Image.new('RGBA', (W, W), (0, 0, 0, 255))
    base.alpha_composite(Image.open(OUT / ('dial_ambient.png' if ambient else 'dial.png')).convert('RGBA'))
    d = ImageDraw.Draw(base)
    def t(xy, s, name, size, color, alpha=255):
        d.text(xy, s, font=ImageFont.truetype(str(FONTS / name), size), fill=color[:3] + (alpha,), anchor='mm')
    if not ambient:
        base.alpha_composite(Image.open(OUT / 'icons.png').convert('RGBA'))
        t((142, 240), temp, 'Barlow-SemiBold.ttf', 28, LUME); t((338, 240), batt, 'Barlow-SemiBold.ttf', 28, LUME)
    glyphs = {ch: Image.open(OUT / f'lcd_{nm}.png').convert('RGBA') for ch, nm in GLYPH_NAMES.items()}
    ti = time_image(f'{hour:02d}:{minute:02d}', glyphs)
    if ambient:
        a = ti.getchannel('A').point(lambda v: v * 150 // 255); ti.putalpha(a)
    x, y, wd, ht = TIME_BOX
    base.alpha_composite(ti, (x + (wd - ti.width) // 2, y + (ht - ti.height) // 2))
    t((240, DATE_BOX[1] + DATE_BOX[3] / 2), date, 'Barlow-Medium.ttf', 17, (150, 160, 168, 255), 110 if ambient else 255)
    sfx = '_ambient' if ambient else ''
    rotate_hand(base, Image.open(OUT / f'hour{sfx}.png').convert('RGBA'), (22, 140, (11, 118)), (CX, CY), (hour % 12) * 30 + minute * 0.5)
    rotate_hand(base, Image.open(OUT / f'minute{sfx}.png').convert('RGBA'), (16, 226, (8, 196)), (CX, CY), minute * 6 + second * 0.1)
    if not ambient:
        rotate_hand(base, Image.open(OUT / 'second.png').convert('RGBA'), (24, 480, (12, 240)), (CX, CY), second * 6)
    base.alpha_composite(Image.open(OUT / f'cap{sfx}.png').convert('RGBA'), (228, 228))
    return base

GLYPH_NAMES = {**{str(i): str(i) for i in range(10)}, ':': 'colon'}
LCD = (241, 233, 216, 255)

if __name__ == '__main__':
    draw_dial().save(OUT / 'dial.png'); draw_dial(True).save(OUT / 'dial_ambient.png')
    draw_icons().save(OUT / 'icons.png')
    for ch, nm in GLYPH_NAMES.items():
        draw_glyph(ch, ORANGE if ch == ':' else LCD).save(OUT / f'lcd_{nm}.png')
    for kind in ('hour', 'minute'):
        img, meta = draw_hand(kind); img.save(OUT / f'{kind}.png'); print(kind, meta)
        draw_hand(kind, True)[0].save(OUT / f'{kind}_ambient.png')
    img, meta = draw_second(); img.save(OUT / 'second.png'); print('second', meta)
    draw_cap().save(OUT / 'cap.png'); draw_cap_ambient().save(OUT / 'cap_ambient.png')
    (SRC / 'res/font').mkdir(parents=True, exist_ok=True)
    shutil.copy(FONTS / 'Barlow-SemiBold.ttf', SRC / 'res/font/barlow_semibold.ttf')
    shutil.copy(FONTS / 'Barlow-Medium.ttf', SRC / 'res/font/barlow_medium.ttf')
    day = composite(); aod = composite(True)
    evening = composite(hour=19, minute=38, second=12, temp='29°', batt='%75')
    day.save(PREV / 'azimut03-gun.png'); aod.save(PREV / 'azimut03-aod.png'); evening.save(PREV / 'azimut03-aksam.png')
    day.convert('RGB').save(OUT / 'preview.png')
    sheet([day, evening, aod], ['10:09', '19:38', 'SÜREKLİ AÇIK'], 'AZİMUT 03', 'KERTERİZ BEZELİ · PUSULA İĞNESİ · LCD PENCERE').save(PREV / 'azimut03-sunum.png')
    print('ok')
