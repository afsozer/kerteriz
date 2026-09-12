#!/usr/bin/env python3
"""Azimut Klasik — üç ibre merkezde, baton indeksler; ton/AOD/veriler Azimut ile aynı.
Çıktı: src-klasik/res/... ve preview/klasik-*.png"""
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate as g
from generate import *  # noqa
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = g.ROOT
SRC = ROOT / 'src-klasik'
OUT = SRC / 'res/drawable-nodpi'; OUT.mkdir(parents=True, exist_ok=True)
g.OUT = OUT  # composite() bu yolu okur

def draw_dial_k(ambient=False):
    im = canvas(); d = ImageDraw.Draw(im)
    if not ambient:
        circle(d, (CX, CY), 240, fill=BG)
    for i in range(60):
        deg = i * 6
        if i % 5 == 0:
            col = AMB_TICK if ambient else TICK_MAJ
            if i == 0:  # 12: çift baton, vurgu
                for dx in (-4.5, 4.5):
                    line(d, (CX + dx, 18), (CX + dx, 46), col if ambient else ACCENT, 3.2)
            else:
                line(d, polar(CX, CY, 194, deg), polar(CX, CY, 222, deg), col, 4.2)
        elif not ambient:
            line(d, polar(CX, CY, 215, deg), polar(CX, CY, 222, deg), TICK_MIN, 1.4)
    if not ambient:
        text(d, (CX, 150), 'AZİMUT', font('Barlow-Medium.ttf', 13), DIM)
    return down(im)

def draw_hour_k():
    w, h = 16, 150; piv = (8, 118)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    poly = [sp((8, 1)), sp((13.5, 26)), sp((13.5, piv[1])), sp((13, piv[1] + 20)), sp((8, piv[1] + 30)), sp((3, piv[1] + 20)), sp((2.5, piv[1])), sp((2.5, 26))]
    d.polygon(poly, fill=HAND, outline=HAND_EDGE)
    line(d, (8, 30), (8, piv[1] - 14), (150, 156, 160, 255), 1.2)
    return down(im, w, h), (w, h, piv)

def draw_minute_k():
    w, h = 14, 242; piv = (7, 200)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    poly = [sp((7, 1)), sp((11.5, 30)), sp((11.5, piv[1])), sp((11, piv[1] + 26)), sp((7, piv[1] + 40)), sp((3, piv[1] + 26)), sp((2.5, piv[1])), sp((2.5, 30))]
    d.polygon(poly, fill=HAND, outline=HAND_EDGE)
    line(d, (7, 34), (7, piv[1] - 14), (150, 156, 160, 255), 1.0)
    return down(im, w, h), (w, h, piv)

def draw_second_k():
    # ince amber ibre, ucunda halkada gezen ışıklı nokta (r=226), karşı ağırlık 44
    w, h = 24, 480; piv = (12, 240)
    im = canvas(w, h); d = ImageDraw.Draw(im)
    glow = canvas(w, h); gd = ImageDraw.Draw(glow)
    circle(gd, (12, 14), 7.5, fill=ACCENT[:3] + (150,))
    glow = glow.filter(ImageFilter.GaussianBlur(3 * S)); im.alpha_composite(glow)
    line(d, (12, 14), (12, piv[1] + 44), ACCENT, 1.7)
    circle(d, (12, piv[1] + 36), 4.5, fill=ACCENT)
    circle(d, (12, 14), 3.8, fill=ACCENT)
    circle(d, (12, 14), 1.6, fill=(255, 244, 226, 255))
    return down(im, w, h), (w, h, piv)

def composite_k(dial, tone_rgb, hour=10, minute=9, second=38, temp='24°', batt='%82', date='12 Eyl · Cmt', ambient=False):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 255)); im.alpha_composite(dial)
    if not ambient and tone_rgb:
        tone = Image.open(OUT / 'tone.png').convert('RGBA')
        col = Image.new('RGBA', (W, W), tone_rgb + (255,)); col.putalpha(tone.getchannel('A')); im.alpha_composite(col)
    d = ImageDraw.Draw(im)
    def t(xy, s, name, size, color, alpha=255):
        d.text(xy, s, font=ImageFont.truetype(str(FONTS / name), size), fill=color[:3] + (alpha,), anchor='mm')
    if not ambient:
        t((132, 240), temp, 'Barlow-SemiBold.ttf', 30, HAND); t((348, 240), batt, 'Barlow-SemiBold.ttf', 30, HAND)
    t((240, 318), f'{hour:02d}:{minute:02d}', 'Barlow-SemiBold.ttf', 48, (240, 242, 243, 255), 120 if ambient else 255)
    t((240, 372), date, 'Barlow-Medium.ttf', 19, SUB_TICK, 100 if ambient else 255)
    hh, hm = Image.open(OUT / 'hour.png').convert('RGBA'), (16, 150, (8, 118))
    mh, mm = Image.open(OUT / 'minute.png').convert('RGBA'), (14, 242, (7, 200))
    if ambient:
        for img in (mh, hh):
            a = img.getchannel('A'); img.paste(AMB_HAND, (0, 0, img.width, img.height)); img.putalpha(a)
    rotate_hand(im, hh, hm, (CX, CY), (hour % 12) * 30 + minute * 0.5)
    rotate_hand(im, mh, mm, (CX, CY), minute * 6 + second * 0.1)
    if not ambient:
        rotate_hand(im, Image.open(OUT / 'second.png').convert('RGBA'), (24, 480, (12, 240)), (CX, CY), second * 6)
    im.alpha_composite(Image.open(OUT / 'cap.png').convert('RGBA'), (228, 228))
    return im

if __name__ == '__main__':
    draw_dial_k().save(OUT / 'dial.png'); draw_dial_k(True).save(OUT / 'dial_ambient.png')
    shutil.copy(ROOT / 'src/res/drawable-nodpi/tone.png', OUT / 'tone.png')
    shutil.copy(ROOT / 'src/res/drawable-nodpi/cap.png', OUT / 'cap.png')
    for name, fn in (('hour', draw_hour_k), ('minute', draw_minute_k), ('second', draw_second_k)):
        img, meta = fn(); img.save(OUT / f'{name}.png'); print(name, meta)
    (SRC / 'res/font').mkdir(parents=True, exist_ok=True)
    shutil.copy(FONTS / 'Barlow-SemiBold.ttf', SRC / 'res/font/barlow_semibold.ttf')
    shutil.copy(FONTS / 'Barlow-Medium.ttf', SRC / 'res/font/barlow_medium.ttf')
    dial = Image.open(OUT / 'dial.png').convert('RGBA'); damb = Image.open(OUT / 'dial_ambient.png').convert('RGBA')
    pv = {k: composite_k(dial, v) for k, v in TONES.items()}; aod = composite_k(damb, None, ambient=True)
    for k, v in pv.items(): v.save(PREV / f'klasik-{k}.png')
    aod.save(PREV / 'klasik-aod.png'); pv['gun'].convert('RGB').save(OUT / 'preview.png')
    sheet([pv['gece'], pv['safak'], pv['gun'], aod], ['GECE  21–06', 'ŞAFAK / AKŞAM  06–09 · 18–21', 'GÜN  09–18', 'SÜREKLİ AÇIK'],
          'AZİMUT KLASİK', 'ÜÇ İBRE MERKEZDE · GÜNÜN SAATİNE GÖRE TON').save(PREV / 'klasik-tonlar-ve-aod.png')
    print('ok')
