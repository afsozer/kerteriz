#!/usr/bin/env python3
"""Azimut — Galaxy Watch6 Classic (480x480) regülatör kadranı için varlık üretimi.

Tüm PNG'ler 4x süperörnekleme ile çizilip LANCZOS ile 480 uzayına indirilir.
Üretilenler: src/res/drawable-nodpi/*.png, preview/*.png
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'src/res/drawable-nodpi'
PREV = ROOT / 'preview'
FONTS = ROOT / 'assets/fonts'
OUT.mkdir(parents=True, exist_ok=True); PREV.mkdir(exist_ok=True)

S = 4            # süperörnekleme
W = 480
CX = CY = 240
SUB = (240, 132) # saat alt kadranı merkezi
SUB_R = 58

# renkler
BG        = (0, 0, 0, 255)
SUB_BG    = (11, 14, 16, 255)
TICK_MIN  = (98, 108, 114, 255)
TICK_MAJ  = (214, 220, 223, 255)
NUM       = (200, 208, 212, 255)
SUB_RING  = (58, 66, 71, 255)
SUB_TICK  = (174, 182, 186, 255)
HAND      = (230, 233, 234, 255)
HAND_EDGE = (120, 128, 132, 255)
ACCENT    = (240, 179, 106, 255)
DIM       = (125, 135, 140, 255)
AMB_TICK  = (96, 104, 108, 255)
AMB_NUM   = (110, 118, 122, 255)
AMB_HAND  = (154, 164, 168, 255)

def font(name, size):
    return ImageFont.truetype(str(FONTS / name), int(size * S))

def polar(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return (cx + r * math.cos(a), cy + r * math.sin(a))

def sp(p):  # 480 uzayı -> süperörnek
    return tuple(v * S for v in p)

def canvas(w=W, h=W):
    return Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))

def down(im, w=W, h=W):
    return im.resize((w, h), Image.LANCZOS)

def line(d, p1, p2, color, width):
    d.line([sp(p1), sp(p2)], fill=color, width=int(width * S))

def text(d, xy, s, f, color, anchor='mm'):
    d.text(sp(xy), s, font=f, fill=color, anchor=anchor)

def circle(d, c, r, fill=None, outline=None, width=1):
    x, y = sp(c); rr = r * S
    d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill, outline=outline, width=int(width * S))

# ---------------------------------------------------------------- kadran
def draw_dial(ambient=False):
    im = canvas(); d = ImageDraw.Draw(im)
    if not ambient:
        circle(d, (CX, CY), 240, fill=BG)
    # dakika halkası
    for i in range(60):
        deg = i * 6
        if i % 5 == 0:
            line(d, polar(CX, CY, 208, deg), polar(CX, CY, 222, deg), AMB_TICK if ambient else TICK_MAJ, 2.6)
        elif not ambient:
            line(d, polar(CX, CY, 215, deg), polar(CX, CY, 222, deg), TICK_MIN, 1.4)
    fnum = font('Barlow-SemiBold.ttf', 20)
    for i in range(1, 13):
        deg = i * 30
        label = f'{i*5:02d}'
        text(d, polar(CX, CY, 186, deg), label, fnum, AMB_NUM if ambient else NUM)
    # saat alt kadranı
    if not ambient:
        circle(d, SUB, SUB_R, fill=SUB_BG, outline=SUB_RING, width=1.2)
    else:
        circle(d, SUB, SUB_R, outline=AMB_TICK, width=1.0)
    for i in range(12):
        deg = i * 30
        if i % 3 == 0:
            continue
        line(d, polar(SUB[0], SUB[1], 50, deg), polar(SUB[0], SUB[1], 56, deg), AMB_TICK if ambient else SUB_TICK, 1.8)
    fsub = font('Barlow-SemiBold.ttf', 15)
    for label, deg in (('12', 0), ('3', 90), ('6', 180), ('9', 270)):
        text(d, polar(SUB[0], SUB[1], 44, deg), label, fsub, AMB_NUM if ambient else TICK_MAJ)
    if not ambient:
        text(d, (CX, 206), 'AZİMUT', font('Barlow-Medium.ttf', 12), DIM)
    return down(im)

# ---------------------------------------------------------------- ton katmanı (beyaz radyal; XML'de tintColor ile renklenir)
def draw_tone():
    im = canvas(); px = im.load()
    n = W * S; cx = cy = n / 2
    # merkez tarafta alfa 0, kenara doğru artan hale: kadranın çevresi tonlanır
    for y in range(0, n, 2):
        for x in range(0, n, 2):
            r = math.hypot(x - cx, y - cy) / (n / 2)
            if r > 1: continue
            a = int(60 * max(0.0, (r - 0.35) / 0.65) ** 1.6)
            for dy in (0, 1):
                for dx in (0, 1):
                    px[x + dx, y + dy] = (255, 255, 255, a)
    return down(im)

# ---------------------------------------------------------------- ibreler
def draw_minute():
    # görüntü: 14 x 262, pivot (7, 215); uç 214, karşı ağırlık 46
    w, h = 14, 262; piv = (7, 215)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    tip = (7, 1); base_l = (2.5, piv[1]); base_r = (11.5, piv[1])
    poly = [sp(tip), sp(base_r), sp((11.5, piv[1] + 30)), sp((7, piv[1] + 46)), sp((2.5, piv[1] + 30)), sp(base_l)]
    d.polygon(poly, fill=HAND, outline=HAND_EDGE)
    # ince orta çizgi (derinlik)
    line(d, (7, 40), (7, piv[1] - 12), (170, 176, 179, 255), 0.8)
    return down(im, w, h), (w, h, piv)

def draw_hour():
    # görüntü: 10 x 60, pivot (5, 46); uç 46, karşı 14
    w, h = 12, 60; piv = (6, 46)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    poly = [sp((6, 1)), sp((10, piv[1] - 4)), sp((9.5, piv[1] + 8)), sp((6, piv[1] + 14)), sp((2.5, piv[1] + 8)), sp((2, piv[1] - 4))]
    d.polygon(poly, fill=HAND, outline=HAND_EDGE)
    circle(d, piv, 2.6, fill=ACCENT)
    return down(im, w, h), (w, h, piv)

def draw_second_dot():
    # görüntü: 24 x 480, pivot (12, 240); nokta merkezi (12, 8) → r = 232
    w, h = 24, 480; piv = (12, 240)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    glow = canvas(w, h); gd = ImageDraw.Draw(glow)
    circle(gd, (12, 8), 7.5, fill=ACCENT[:3] + (150,))
    glow = glow.filter(ImageFilter.GaussianBlur(3 * S))
    im.alpha_composite(glow)
    circle(d, (12, 8), 3.8, fill=ACCENT)
    circle(d, (12, 8), 1.6, fill=(255, 244, 226, 255))
    return down(im, w, h), (w, h, piv)

def draw_cap():
    w = h = 24
    im = canvas(w, h); d = ImageDraw.Draw(im)
    circle(d, (12, 12), 9, fill=(26, 31, 34, 255), outline=(154, 164, 168, 255), width=1)
    circle(d, (12, 12), 3.5, fill=ACCENT)
    return down(im, w, h)

# ---------------------------------------------------------------- önizleme kompoziti (cihaz görüntüsü DEĞİL)
def rotate_hand(base, hand, meta, pivot_on_dial, deg):
    w, h, piv = meta
    k = 3
    layer = Image.new('RGBA', (W * k, W * k), (0, 0, 0, 0))
    big = hand.resize((w * k, h * k), Image.LANCZOS)
    layer.alpha_composite(big, (int(round((pivot_on_dial[0] - piv[0]) * k)), int(round((pivot_on_dial[1] - piv[1]) * k))))
    layer = layer.rotate(-deg, resample=Image.BICUBIC, center=(pivot_on_dial[0] * k, pivot_on_dial[1] * k), expand=False)
    base.alpha_composite(layer.resize((W, W), Image.LANCZOS))

def composite(dial, tone_rgb, hour=10, minute=9, second=38, temp='24°', batt='%82', date='12 Eyl · Cmt', ambient=False):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 255))
    im.alpha_composite(dial)
    if not ambient and tone_rgb:
        tone = Image.open(OUT / 'tone.png').convert('RGBA')
        col = Image.new('RGBA', (W, W), tone_rgb + (255,)); col.putalpha(tone.getchannel('A'))
        im.alpha_composite(col)
    d = ImageDraw.Draw(im)
    def t(xy, s, name, size, color, alpha=255):
        f = ImageFont.truetype(str(FONTS / name), size)
        d.text(xy, s, font=f, fill=color[:3] + (alpha,), anchor='mm')
    if not ambient:
        t((132, 240), temp, 'Barlow-SemiBold.ttf', 30, HAND)
        t((348, 240), batt, 'Barlow-SemiBold.ttf', 30, HAND)
    t((240, 318), f'{hour:02d}:{minute:02d}', 'Barlow-SemiBold.ttf', 48, (240, 242, 243, 255), 120 if ambient else 255)
    t((240, 372), date, 'Barlow-Medium.ttf', 19, SUB_TICK, 100 if ambient else 255)
    mh, mm = Image.open(OUT / 'minute.png').convert('RGBA'), (14, 262, (7, 215))
    hh, hm = Image.open(OUT / 'hour.png').convert('RGBA'), (12, 60, (6, 46))
    if ambient:
        for img in (mh, hh):
            a = img.getchannel('A'); img.paste(AMB_HAND, (0, 0, img.width, img.height)); img.putalpha(a)
    rotate_hand(im, hh, hm, SUB, (hour % 12) * 30 + minute * 0.5)
    rotate_hand(im, mh, mm, (CX, CY), minute * 6 + second * 0.1)
    if not ambient:
        sd, sm = Image.open(OUT / 'second_dot.png').convert('RGBA'), (24, 480, (12, 240))
        rotate_hand(im, sd, sm, (CX, CY), second * 6)
    im.alpha_composite(Image.open(OUT / 'cap.png').convert('RGBA'), (228, 228))
    return im

TONES = {'gece': (59, 78, 168), 'safak': (208, 122, 58), 'gun': (77, 142, 166)}

def sheet(images, labels, title, sub):
    n = len(images); cw = 300; gap = 52; pad = 66
    Wd = pad * 2 + n * cw + (n - 1) * gap; Hd = 700
    im = Image.new('RGB', (Wd, Hd), (18, 24, 27)); d = ImageDraw.Draw(im)
    d.text((pad, 42), title, font=ImageFont.truetype(str(FONTS / 'Barlow-SemiBold.ttf'), 34), fill=(235, 238, 240))
    d.text((Wd - pad, 52), sub, font=ImageFont.truetype(str(FONTS / 'Barlow-Medium.ttf'), 18), fill=(150, 160, 165), anchor='ra')
    f = ImageFont.truetype(str(FONTS / 'Barlow-SemiBold.ttf'), 22)
    for i, (img, lab) in enumerate(zip(images, labels)):
        x = pad + i * (cw + gap); y = 150
        bezel = Image.new('RGBA', (cw + 16, cw + 16), (0, 0, 0, 0)); bd = ImageDraw.Draw(bezel)
        bd.ellipse([0, 0, cw + 15, cw + 15], fill=(28, 32, 35)); bd.ellipse([4, 4, cw + 11, cw + 11], fill=(8, 9, 10))
        im.paste(bezel, (x - 8, y - 8), bezel)
        small = img.resize((cw, cw), Image.LANCZOS)
        mask = Image.new('L', (cw, cw), 0); ImageDraw.Draw(mask).ellipse([0, 0, cw - 1, cw - 1], fill=255)
        im.paste(small, (x, y), mask)
        d.text((x + cw / 2, y + cw + 48), lab, font=f, fill=(225, 230, 232), anchor='mm')
    d.text((Wd / 2, Hd - 40), 'TASARIM ÖNİZLEMESİ · HAVA, PİL VE TARİH DEĞERLERİ ÖRNEKTİR · CİHAZ EKRAN GÖRÜNTÜSÜ DEĞİLDİR',
           font=ImageFont.truetype(str(FONTS / 'Barlow-Medium.ttf'), 15), fill=(120, 130, 135), anchor='mm')
    return im

if __name__ == '__main__':
    draw_dial().save(OUT / 'dial.png')
    draw_dial(ambient=True).save(OUT / 'dial_ambient.png')
    draw_tone().save(OUT / 'tone.png')
    for name, fn in (('minute', draw_minute), ('hour', draw_hour), ('second_dot', draw_second_dot)):
        img, meta = fn(); img.save(OUT / f'{name}.png'); print(name, meta)
    draw_cap().save(OUT / 'cap.png')
    # fontlar
    (ROOT / 'src/res/font').mkdir(parents=True, exist_ok=True)
    shutil.copy(FONTS / 'Barlow-SemiBold.ttf', ROOT / 'src/res/font/barlow_semibold.ttf')
    shutil.copy(FONTS / 'Barlow-Medium.ttf', ROOT / 'src/res/font/barlow_medium.ttf')
    dial = Image.open(OUT / 'dial.png').convert('RGBA')
    damb = Image.open(OUT / 'dial_ambient.png').convert('RGBA')
    previews = {k: composite(dial, v) for k, v in TONES.items()}
    aod = composite(damb, None, ambient=True)
    for k, v in previews.items(): v.save(PREV / f'azimut-{k}.png')
    aod.save(PREV / 'azimut-aod.png')
    previews['gun'].convert('RGB').save(OUT / 'preview.png')
    sheet([previews['gece'], previews['safak'], previews['gun'], aod],
          ['GECE  21–06', 'ŞAFAK / AKŞAM  06–09 · 18–21', 'GÜN  09–18', 'SÜREKLİ AÇIK'],
          'AZİMUT', 'REGÜLATÖR DÜZENİ · GÜNÜN SAATİNE GÖRE TON').save(PREV / 'azimut-tonlar-ve-aod.png')
    print('ok')
