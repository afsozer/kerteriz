#!/usr/bin/env python3
"""Kutup 01 — Kerteriz serisi için klasik fasetli saatçilik kadranı (WFF v2).

4x supersampling (NumPy + Pillow) ile üretilen varlıklar:
  - dial.png: mikro-sunray + azurage tornalı koyu kadran, metalik chapter ring, 3D faset indeksler, bi-compax oyuklar
  - accent.png: saat 12 kutup işareti ve ince atmosferik parlama (tintColor ile boyanır)
  - sheen.png: bilek hareketiyle dönen jiroskop çift-koni safir yansıması
  - hour.png / minute.png / second.png / cap*.png + AOD dış hat takımı
  - src/res/raw/watchface.xml, src/AndroidManifest.xml, src/res/values/strings.xml
  - preview/kutup-01-*.png (tasarım önizlemesi; cihaz ekran görüntüsü değildir)
"""
from __future__ import annotations

import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
OUT = SRC / 'res' / 'drawable-nodpi'
FONT_OUT = SRC / 'res' / 'font'
RAW_OUT = SRC / 'res' / 'raw'
VAL_OUT = SRC / 'res' / 'values'
XML_OUT = SRC / 'res' / 'xml'
FONTS = ROOT / 'assets' / 'fonts'
PREV = ROOT / 'preview'

for d in (OUT, FONT_OUT, RAW_OUT, VAL_OUT, XML_OUT, PREV):
    d.mkdir(parents=True, exist_ok=True)

W = 480
S = 4
CX = CY = W / 2.0

THEMES = [
    ('0', 'theme_kutup', 'Kutup', '#7EC8E3', (126, 200, 227, 255)),
    ('1', 'theme_kehribar', 'Kehribar', '#D8A45B', (216, 164, 91, 255)),
    ('2', 'theme_zumrut', 'Zümrüt', '#52B788', (82, 183, 136, 255)),
    ('3', 'theme_kizil', 'Kızıl', '#E06D53', (224, 109, 83, 255)),
]

WIN = (167, 320, 313, 368)  # x0, y0, x1, y1
SUB_L = (122, 240)
SUB_R = (358, 240)
SUB_R_OUTER = 37.0
SUB_ARC_R = 31.5

# Renk paleti
RING_EDGE = (56, 68, 82, 255)
TICK_5 = (206, 215, 226, 255)
TICK_M = (88, 100, 114, 255)
MINUTE_NUM = (135, 148, 164, 255)
BRAND_COL = (132, 145, 160, 255)
DATE_COL = (174, 184, 196, 255)
FACET_L = (232, 238, 245, 255)
FACET_R = (134, 147, 162, 255)
LUME = (244, 238, 219, 255)
SUB_TRACK = (32, 40, 52, 255)
SUB_TICK = (66, 78, 94, 255)
WIN_FRAME = (52, 64, 78, 255)
WIN_HIGHLIGHT = (76, 91, 108, 255)
TEXT_PRI = (238, 242, 246, 255)
TEXT_DIGI = (241, 245, 249, 255)

AMB_LINE = (138, 148, 160, 255)
AMB_DIM = (72, 80, 90, 255)
AMB_WIN = (56, 65, 75, 255)


def sp(pt: tuple[float, float]) -> tuple[float, float]:
    return (pt[0] * S, pt[1] * S)


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return (cx + r * math.sin(rad), cy - r * math.cos(rad))


def rot_pts(center: tuple[float, float], pts: list[tuple[float, float]], deg: float) -> list[tuple[float, float]]:
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    cx, cy = center
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def canvas(w: int = W, h: int = W) -> Image.Image:
    return Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))


def down(im: Image.Image, w: int = W, h: int = W) -> Image.Image:
    return im.resize((w, h), Image.Resampling.LANCZOS)


def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size * S)


def line(d: ImageDraw.ImageDraw, p0: tuple[float, float], p1: tuple[float, float], fill: tuple[int, ...], width: float = 1.0) -> None:
    d.line([sp(p0), sp(p1)], fill=fill, width=max(1, round(width * S)))


def circle(d: ImageDraw.ImageDraw, c: tuple[float, float], r: float, fill=None, outline=None, width: float = 1.0) -> None:
    x, y = c
    box = [(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S]
    d.ellipse(box, fill=fill, outline=outline, width=max(1, round(width * S)) if outline else 0)


def rrect(d: ImageDraw.ImageDraw, box: tuple[float, float, float, float], r: float, fill=None, outline=None, width: float = 1.0) -> None:
    x0, y0, x1, y1 = box
    d.rounded_rectangle(
        [x0 * S, y0 * S, x1 * S, y1 * S],
        radius=r * S,
        fill=fill,
        outline=outline,
        width=max(1, round(width * S)) if outline else 0,
    )


def poly(d: ImageDraw.ImageDraw, pts: list[tuple[float, float]], fill=None, outline=None, width: float = 1.0) -> None:
    spts = [sp(p) for p in pts]
    if fill is not None:
        d.polygon(spts, fill=fill)
    if outline is not None:
        d.line(spts + [spts[0]], fill=outline, width=max(1, round(width * S)), joint='curve')


def text(d: ImageDraw.ImageDraw, xy: tuple[float, float], s: str, fnt: ImageFont.FreeTypeFont, fill: tuple[int, ...]) -> None:
    d.text(sp(xy), s, font=fnt, fill=fill, anchor='mm')


def _sunray_dial_base() -> Image.Image:
    """NumPy ile 4x çözünürlükte mikro-sunray + azurage tornalı koyu kadran zemini."""
    size = W * S
    coords = (np.arange(size, dtype=np.float32) + 0.5) / S - CX
    yy, xx = np.meshgrid(coords, coords, indexing='ij')
    rr = np.sqrt(xx * xx + yy * yy)
    theta = np.arctan2(xx, -yy)  # 0 = 12 yönü

    img = np.zeros((size, size, 4), dtype=np.float32)

    # 1) Dış chapter ring (r = 204..240)
    ring_mask = (rr >= 204.0) & (rr <= 240.0)
    t_ring = np.clip((rr - 204.0) / 36.0, 0.0, 1.0)
    # Dairesel fırça dokusu
    brush = np.sin(rr * 3.1) * 1.1 + np.sin(rr * 7.3) * 0.6
    r_ch = 15.0 + 7.0 * (1.0 - t_ring) + brush
    g_ch = 19.0 + 8.0 * (1.0 - t_ring) + brush
    b_ch = 26.0 + 10.0 * (1.0 - t_ring) + brush * 1.1
    # Dış kenarda hafif koyulaşma (238..240)
    outer_shade = np.clip((240.2 - rr) / 2.2, 0.0, 1.0)
    img[ring_mask, 0] = r_ch[ring_mask] * outer_shade[ring_mask]
    img[ring_mask, 1] = g_ch[ring_mask] * outer_shade[ring_mask]
    img[ring_mask, 2] = b_ch[ring_mask] * outer_shade[ring_mask]
    img[ring_mask, 3] = 255.0

    # 2) Ana kadran (r < 205): derin obsidian + mikro sunray fırçası
    main_mask = rr < 205.0
    t_main = np.clip(rr / 205.0, 0.0, 1.0)
    sunray = (
        np.sin(theta * 96.0 + 0.4) * 0.45
        + np.sin(theta * 173.0 - 1.1) * 0.35
        + np.sin(theta * 293.0 + 2.3) * 0.25
    ) * 2.2
    # Üst merkezden hafif ışık düşüşü
    light = np.exp(-((xx * 0.8) ** 2 + ((yy + 36.0) * 0.7) ** 2) / (155.0 ** 2))
    r_m = 7.0 + 7.5 * light + (1.0 - t_main) * 2.0 + sunray * 0.85
    g_m = 10.0 + 10.0 * light + (1.0 - t_main) * 3.0 + sunray * 0.95
    b_m = 16.0 + 15.0 * light + (1.0 - t_main) * 5.0 + sunray * 1.15
    img[main_mask, 0] = r_m[main_mask]
    img[main_mask, 1] = g_m[main_mask]
    img[main_mask, 2] = b_m[main_mask]
    img[main_mask, 3] = 255.0

    # 3) İç plaka (r < 164): eşmerkezli dairesel tornalama (azurage)
    inner_mask = rr < 164.0
    azurage = np.sin(rr * 2.4) * 1.6 + np.sin(rr * 4.8) * 0.5
    img[inner_mask, 0] = img[inner_mask, 0] * 0.84 + azurage[inner_mask] * 0.85
    img[inner_mask, 1] = img[inner_mask, 1] * 0.84 + azurage[inner_mask] * 0.95
    img[inner_mask, 2] = img[inner_mask, 2] * 0.84 + azurage[inner_mask] * 1.10

    # 4) Bi-compax oyuk alt-kadranlar (Saat 9 ve Saat 3)
    for scx, scy in (SUB_L, SUB_R):
        sxx = xx - (scx - CX)
        syy = yy - (scy - CY)
        srr = np.sqrt(sxx * sxx + syy * syy)
        smask = srr <= SUB_R_OUTER
        s_az = np.sin(srr * 2.6) * 1.4
        # İç üst gölge (kuzeyden gelen ışığın iç duvara düşen gölgesi)
        top_shadow = np.clip((syy / SUB_R_OUTER), -1.0, 1.0)
        rim_shade = np.where(srr > SUB_R_OUTER - 3.5, -2.5 * (-top_shadow), 0.0)
        img[smask, 0] = 4.5 + s_az[smask] * 0.8 + rim_shade[smask]
        img[smask, 1] = 6.5 + s_az[smask] * 0.9 + rim_shade[smask]
        img[smask, 2] = 10.5 + s_az[smask] * 1.1 + rim_shade[smask]

    np.clip(img, 0, 255, out=img)
    return Image.fromarray(img.astype(np.uint8), mode='RGBA')


def _draw_faceted_index(d: ImageDraw.ImageDraw, deg: float, r0: float, r1: float, hw: float, dx: float = 0.0, ambient: bool = False) -> None:
    """3D iki yüzlü fasetli uygulanmış saat indeksi (4x tuval)."""
    # Hafif konik saatçilik kesimi: dışa doğru az daha geniş, iç uç hafif sivri pahlı
    tip = (dx, -r0 + 2.0)
    l_in = (dx - hw * 0.92, -r0)
    r_in = (dx + hw * 0.92, -r0)
    l_out = (dx - hw, -r1)
    r_out = (dx + hw, -r1)
    m_in = (dx, -r0 + 0.5)
    m_out = (dx, -r1)

    if ambient:
        outline_pts = rot_pts((CX, CY), [tip, r_in, r_out, l_out, l_in], deg)
        poly(d, outline_pts, outline=AMB_LINE, width=1.2)
        return

    # Alt gölge (sağ-aşağı 1.4px kaymalı)
    shadow_local = [tip, r_in, r_out, l_out, l_in]
    shadow_pts = [(px + 1.1, py + 1.3) for px, py in rot_pts((CX, CY), shadow_local, deg)]
    poly(d, shadow_pts, fill=(0, 0, 0, 145))

    # Sol parlak faset + sağ gölgeli faset
    left_pts = rot_pts((CX, CY), [tip, m_in, m_out, l_out, l_in], deg)
    right_pts = rot_pts((CX, CY), [tip, r_in, r_out, m_out, m_in], deg)
    poly(d, left_pts, fill=FACET_L)
    poly(d, right_pts, fill=FACET_R)

    # Dış metalik kenar çizgisi
    full_pts = rot_pts((CX, CY), [tip, r_in, r_out, l_out, l_in], deg)
    poly(d, full_pts, outline=(46, 55, 66, 200), width=0.6)

    # Ortada ince sıcak fildişi lume şeridi
    lw = max(1.1, hw * 0.24)
    lume_local = [(-lw + dx, -r0 - 3.0), (lw + dx, -r0 - 3.0), (lw + dx, -r1 + 3.0), (-lw + dx, -r1 + 3.0)]
    poly(d, rot_pts((CX, CY), lume_local, deg), fill=LUME)


def draw_dial(ambient: bool = False) -> Image.Image:
    im = canvas() if ambient else _sunray_dial_base()
    d = ImageDraw.Draw(im)

    if not ambient:
        # Pah halkaları
        circle(d, (CX, CY), 204.5, outline=RING_EDGE, width=1.1)
        circle(d, (CX, CY), 164.0, outline=(36, 46, 58, 255), width=0.9)

        # Alt-kadran çevre pahları ve mikro ölçek tikleri
        for cx_s, cy_s in (SUB_L, SUB_R):
            circle(d, (cx_s, cy_s), SUB_R_OUTER, outline=(42, 52, 66, 255), width=1.1)
            circle(d, (cx_s, cy_s), SUB_R_OUTER - 1.4, outline=(12, 16, 22, 200), width=0.8)
            for k in range(11):
                ang = -135.0 + k * 27.0
                r_in = 25.2 if k % 5 == 0 else 26.4
                r_out = 28.0
                line(d, polar(cx_s, cy_s, r_in, ang), polar(cx_s, cy_s, r_out, ang), SUB_TICK, 1.2 if k % 5 == 0 else 0.85)

    # Dış dakika rayı tikleri
    for i in range(60):
        deg = i * 6.0
        if i % 5 == 0:
            if i == 0:
                continue  # Saat 12'de kutup işareti var
            if ambient:
                line(d, polar(CX, CY, 227, deg), polar(CX, CY, 237, deg), AMB_DIM, 1.8)
            else:
                line(d, polar(CX, CY, 225, deg), polar(CX, CY, 238, deg), TICK_5, 2.0)
        elif not ambient:
            line(d, polar(CX, CY, 231, deg), polar(CX, CY, 238, deg), TICK_M, 1.1)

    if not ambient:
        f_num = font('Barlow-SemiBold.ttf', 12.2)
        for k in range(1, 12):
            deg = k * 30.0
            text(d, polar(CX, CY, 214.0, deg), f'{k * 5:02d}', f_num, MINUTE_NUM)
    else:
        # AOD saat 12 boş üçgen işareti
        tri = [polar(CX, CY, 238, -5.0), polar(CX, CY, 238, 5.0), polar(CX, CY, 223, 0)]
        poly(d, tri, outline=AMB_LINE, width=1.2)

    # 12 saat indeksi
    for h in range(12):
        deg = h * 30.0
        if h == 0:
            _draw_faceted_index(d, 0.0, 172.0, 201.0, 3.7, dx=-6.0, ambient=ambient)
            _draw_faceted_index(d, 0.0, 172.0, 201.0, 3.7, dx=+6.0, ambient=ambient)
        elif h in (3, 9):
            _draw_faceted_index(d, deg, 176.0, 201.0, 4.8, ambient=ambient)
        elif h == 6:
            _draw_faceted_index(d, deg, 178.0, 201.0, 4.8, ambient=ambient)
        else:
            _draw_faceted_index(d, deg, 173.0, 201.0, 4.8, ambient=ambient)

    if not ambient:
        text(d, (CX, 112.0), 'K U T U P', font('Barlow-SemiBold.ttf', 11.5), BRAND_COL)

    # Saat 6 pahlı dijital pencere
    if ambient:
        rrect(d, WIN, 10.0, outline=AMB_WIN, width=1.0)
    else:
        rrect(d, WIN, 10.0, fill=(3, 5, 8, 255), outline=WIN_FRAME, width=1.4)
        # İç derinlik gölgesi (üst iç çizgi) ve alt yakalanmış ışık
        rrect(d, (WIN[0] + 2.0, WIN[1] + 2.0, WIN[2] - 2.0, WIN[3] - 2.0), 8.2, outline=(12, 16, 22, 230), width=1.0)
        line(d, (WIN[0] + 18, WIN[3]), (WIN[2] - 18, WIN[3]), WIN_HIGHLIGHT, 1.0)

    return down(im)


def draw_accent() -> Image.Image:
    """Tema rengiyle tintColor üzerinden boyanan beyaz+alfa katmanı."""
    size = W * S
    coords = (np.arange(size, dtype=np.float32) + 0.5) / S - CX
    yy, xx = np.meshgrid(coords, coords, indexing='ij')
    rr = np.sqrt(xx * xx + yy * yy)

    # Ana kadranın üst-merkezinde çok zarif atmosferik parıltı (max alpha ~20/255)
    glow = np.exp(-((xx * 0.9) ** 2 + ((yy + 24.0) * 0.85) ** 2) / (150.0 ** 2))
    alpha = np.where(rr < 203.0, glow * 20.0, 0.0)

    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[..., 0] = 255
    arr[..., 1] = 255
    arr[..., 2] = 255
    arr[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, mode='RGBA')

    d = ImageDraw.Draw(im)
    # Saat 12 kutup elması / üçgeni (fasetli iki yarı: sol tam beyaz, sağ hafif kırık alfa)
    top_l = polar(CX, CY, 238.0, -5.0)
    top_m = polar(CX, CY, 238.0, 0.0)
    top_r = polar(CX, CY, 238.0, 5.0)
    tip = polar(CX, CY, 222.5, 0.0)
    poly(d, [top_l, top_m, tip], fill=(255, 255, 255, 255))
    poly(d, [top_m, top_r, tip], fill=(215, 215, 215, 255))

    # Dijital pencere alt kenarında ince zarif vurgu çizgisi
    line(d, (CX - 14.0, WIN[3]), (CX + 14.0, WIN[3]), (255, 255, 255, 175), 1.6)
    return down(im)


def draw_sheen() -> Image.Image:
    """Gyro ile dönen çift-koni (butterfly sunray) safir ışık yansıması."""
    size = W * S
    coords = (np.arange(size, dtype=np.float32) + 0.5) / S - CX
    yy, xx = np.meshgrid(coords, coords, indexing='ij')
    rr = np.sqrt(xx * xx + yy * yy)
    theta = np.arctan2(xx, -yy)

    # Çift koni (35° eğimli diagonal parlama bandı)
    phi0 = math.radians(32.0)
    lobe = np.maximum(0.0, np.cos(2.0 * (theta - phi0))) ** 5
    # Merkez pim altında yumuşak geçiş, 203px sınırında keskin ama anti-aliased bitiş
    radial = np.clip((rr - 14.0) / 36.0, 0.0, 1.0) * np.clip((203.0 - rr) / 8.0, 0.0, 1.0)
    alpha = lobe * radial * 28.0

    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[..., 0] = 248
    arr[..., 1] = 252
    arr[..., 2] = 255
    arr[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    return down(Image.fromarray(arr, mode='RGBA'))


def _mirror(half: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return half + [(-x, y) for x, y in reversed(half)]


def _draw_dauphine(kind: str, ambient: bool = False) -> tuple[Image.Image, tuple[int, int, tuple[int, int]]]:
    if kind == 'hour':
        w, h, P = 24, 144, 120
        tip_y, belly_y, belly_w, tail_y, tail_w = 4.0, 108.0, 7.6, 141.0, 2.2
        lume_y0, lume_y1, lume_w = 24.0, 96.0, 1.4
    else:
        w, h, P = 20, 212, 182
        tip_y, belly_y, belly_w, tail_y, tail_w = 4.0, 168.0, 5.8, 209.0, 1.8
        lume_y0, lume_y1, lume_w = 22.0, 154.0, 1.0

    cx = w / 2.0
    left_half = [(cx, tip_y), (cx - belly_w, belly_y), (cx - tail_w, tail_y), (cx, tail_y)]
    right_half = [(cx, tip_y), (cx, tail_y), (cx + tail_w, tail_y), (cx + belly_w, belly_y)]
    full = [(cx, tip_y), (cx + belly_w, belly_y), (cx + tail_w, tail_y), (cx - tail_w, tail_y), (cx - belly_w, belly_y)]

    im = canvas(w, h)
    d = ImageDraw.Draw(im)

    if ambient:
        poly(d, full, outline=AMB_LINE, width=1.4)
        line(d, (cx, tip_y + 10.0), (cx, belly_y), AMB_DIM, 0.8)
        return down(im, w, h), (w, h, (w // 2, P))

    # Yumuşak alt gölge katmanı
    sh = canvas(w, h)
    sd = ImageDraw.Draw(sh)
    poly(sd, [(px + 1.2, py + 1.6) for px, py in full], fill=(0, 0, 0, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=1.4 * S))
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)

    # İki yüzlü 3D Dauphine gradyan dolgusu
    poly(d, left_half, fill=(241, 245, 250, 255))
    poly(d, right_half, fill=(138, 151, 166, 255))
    poly(d, full, outline=(52, 62, 74, 210), width=0.65)
    # Orta sırt keskinlik çizgisi + ince sıcak fildişi lume şeridi
    line(d, (cx, tip_y + 2.0), (cx, tail_y - 2.0), (205, 214, 224, 180), 0.7)
    lume_pts = [(cx, lume_y0), (cx + lume_w, lume_y0 + 6.0), (cx + lume_w, lume_y1), (cx - lume_w, lume_y1), (cx - lume_w, lume_y0 + 6.0)]
    poly(d, lume_pts, fill=LUME)

    return down(im, w, h), (w, h, (w // 2, P))


def draw_second() -> tuple[Image.Image, tuple[int, int, tuple[int, int]]]:
    """Beyaz+alfa saniye ibresi (WFF'de tema rengiyle tint edilir)."""
    w, h, P = 24, 256, 204
    cx = w / 2.0
    im = canvas(w, h)
    d = ImageDraw.Draw(im)

    # İnce konik iğne gövde (ucu r=198 -> y=6, kuyruk r=40 -> y=244)
    needle = [
        (cx, 6.0),
        (cx + 0.65, 22.0),
        (cx + 1.15, P - 8.0),
        (cx + 1.45, 232.0),
        (cx - 1.45, 232.0),
        (cx - 1.15, P - 8.0),
        (cx - 0.65, 22.0),
    ]
    poly(d, needle, fill=(255, 255, 255, 255))
    # Kuyrukta açık elmas kutup karşı ağırlığı
    diamond = [(cx, 230.0), (cx + 4.4, 240.0), (cx, 250.0), (cx - 4.4, 240.0)]
    poly(d, diamond, fill=(255, 255, 255, 235), outline=(220, 220, 220, 255), width=0.8)
    diamond_in = [(cx, 234.5), (cx + 2.0, 240.0), (cx, 245.5), (cx - 2.0, 240.0)]
    poly(d, diamond_in, fill=(0, 0, 0, 0))
    # İç elmas oyuğu (temiz alpha=0 için maskeleme)
    im_arr = np.array(im)
    hole = Image.new('L', im.size, 0)
    hd = ImageDraw.Draw(hole)
    hd.polygon([sp(p) for p in diamond_in], fill=255)
    im_arr[np.array(hole) > 128, 3] = 0
    im = Image.fromarray(im_arr, mode='RGBA')
    d = ImageDraw.Draw(im)

    circle(d, (cx, P), 4.8, fill=(255, 255, 255, 255))
    return down(im, w, h), (w, h, (w // 2, P))


def draw_cap() -> tuple[Image.Image, Image.Image, Image.Image]:
    w = 26
    c = (13.0, 13.0)

    im_base = canvas(w, w)
    d = ImageDraw.Draw(im_base)
    circle(d, c, 9.2, fill=(0, 0, 0, 120))
    circle(d, c, 8.2, fill=(30, 36, 44, 255), outline=(145, 158, 174, 255), width=1.1)
    circle(d, c, 2.4, fill=(224, 232, 240, 255))

    im_acc = canvas(w, w)
    da = ImageDraw.Draw(im_acc)
    circle(da, c, 5.2, outline=(255, 255, 255, 255), width=1.35)

    im_amb = canvas(w, w)
    damb = ImageDraw.Draw(im_amb)
    circle(damb, c, 7.2, fill=(0, 0, 0, 255), outline=AMB_LINE, width=1.3)
    circle(damb, c, 2.0, fill=AMB_DIM)

    return down(im_base, w, w), down(im_acc, w, w), down(im_amb, w, w)


# ---------------------------------------------------------------- WFF XML / Manifest
def write_wff_files() -> None:
    manifest = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.sozer.kutup01" android:versionCode="1" android:versionName="1.0">
  <uses-sdk android:minSdkVersion="34" android:targetSdkVersion="36"/>
  <uses-feature android:name="android.hardware.type.watch" android:required="true"/>
  <application android:label="@string/watch_face_name" android:hasCode="false" android:allowBackup="false" android:icon="@drawable/preview">
    <property android:name="com.google.wear.watchface.format.version" android:value="2"/>
    <meta-data android:name="com.google.android.wearable.standalone" android:value="true"/>
  </application>
</manifest>
'''
    (SRC / 'AndroidManifest.xml').write_text(manifest, encoding='utf-8')

    strings = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
  <string name="watch_face_name">Kutup 01</string>
  <string name="theme_label">Renk teması</string>
  <string name="theme_kutup">Kutup</string>
  <string name="theme_kehribar">Kehribar</string>
  <string name="theme_zumrut">Zümrüt</string>
  <string name="theme_kizil">Kızıl</string>
</resources>
'''
    (VAL_OUT / 'strings.xml').write_text(strings, encoding='utf-8')

    watch_face_info = '''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo>
  <Preview value="@drawable/preview"/>
  <Editable value="true"/>
</WatchFaceInfo>
'''
    (XML_OUT / 'watch_face_info.xml').write_text(watch_face_info, encoding='utf-8')

    color_opts = '\n'.join(
        f'      <ColorOption id="{cid}" displayName="{dname}" colors="{hexcol}"/>'
        for cid, dname, _, hexcol, _ in THEMES
    )
    watchface = f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="480" height="480">
  <Metadata key="CLOCK_TYPE" value="ANALOG"/>
  <Metadata key="PREVIEW_TIME" value="10:09:38"/>
  <UserConfigurations>
    <ColorConfiguration id="accent" displayName="theme_label" defaultValue="0">
{color_opts}
    </ColorConfiguration>
  </UserConfigurations>
  <Scene backgroundColor="#000000">
    <PartImage x="0" y="0" width="480" height="480">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <Image resource="dial"/>
    </PartImage>
    <PartImage x="0" y="0" width="480" height="480" alpha="0">
      <Variant mode="AMBIENT" target="alpha" value="255"/>
      <Image resource="dial_ambient"/>
    </PartImage>
    <PartImage x="0" y="0" width="480" height="480" tintColor="[CONFIGURATION.accent.0]">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <Image resource="accent"/>
    </PartImage>
    <PartImage x="0" y="0" width="480" height="480" pivotX="0.5" pivotY="0.5">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <Gyro angle="0.65 * clamp([ACCELEROMETER_ANGLE_X], -60, 60) + 0.35 * clamp([ACCELEROMETER_ANGLE_Y], -60, 60)"/>
      <Image resource="sheen"/>
    </PartImage>
    <PartText x="110" y="127" width="260" height="26">
      <Variant mode="AMBIENT" target="alpha" value="95"/>
      <Text align="CENTER">
        <Font family="barlow_medium" size="17" color="#AEB8C4" letterSpacing="0.015">
          <Template>%d %s · %s<Parameter expression="[DAY]"/><Parameter expression="[MONTH_S]"/><Parameter expression="[DAY_OF_WEEK_S]"/></Template>
        </Font>
      </Text>
    </PartText>
    <Group name="live_information" x="0" y="0" width="480" height="480">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <PartDraw x="86" y="204" width="72" height="72">
        <Arc centerX="36" centerY="36" width="63" height="63" startAngle="-135" endAngle="135" direction="CLOCKWISE">
          <Stroke color="#202834" thickness="2.8" cap="ROUND"/>
        </Arc>
      </PartDraw>
      <Condition>
        <Expressions>
          <Expression name="weather_valid">[WEATHER.IS_AVAILABLE] &amp;&amp; ![WEATHER.IS_ERROR]</Expression>
        </Expressions>
        <Compare expression="weather_valid">
          <PartDraw x="86" y="204" width="72" height="72">
            <Arc centerX="36" centerY="36" width="63" height="63" startAngle="-135" endAngle="135" direction="CLOCKWISE">
              <Stroke color="[CONFIGURATION.accent.0]" thickness="3.0" cap="ROUND"/>
              <Transform target="endAngle" value="-135 + 270 * clamp((round([WEATHER.TEMPERATURE]) + 10) / 55, 0, 1)"/>
            </Arc>
          </PartDraw>
          <PartText x="86" y="224" width="72" height="32">
            <Text align="CENTER">
              <Font family="barlow_semibold" size="20" color="#EEF2F6" letterSpacing="0">
                <Template>%d°<Parameter expression="round([WEATHER.TEMPERATURE])"/></Template>
              </Font>
            </Text>
          </PartText>
        </Compare>
        <Default>
          <PartText x="86" y="224" width="72" height="32">
            <Text align="CENTER">
              <Font family="barlow_semibold" size="20" color="#6E7A88" letterSpacing="0">—</Font>
            </Text>
          </PartText>
        </Default>
      </Condition>
      <PartDraw x="322" y="204" width="72" height="72">
        <Arc centerX="36" centerY="36" width="63" height="63" startAngle="-135" endAngle="135" direction="CLOCKWISE">
          <Stroke color="#202834" thickness="2.8" cap="ROUND"/>
        </Arc>
      </PartDraw>
      <PartDraw x="322" y="204" width="72" height="72">
        <Arc centerX="36" centerY="36" width="63" height="63" startAngle="-135" endAngle="135" direction="CLOCKWISE">
          <Stroke color="[CONFIGURATION.accent.0]" thickness="3.0" cap="ROUND"/>
          <Transform target="endAngle" value="-135 + 2.7 * [BATTERY_PERCENT]"/>
        </Arc>
      </PartDraw>
      <PartText x="322" y="224" width="72" height="32">
        <Text align="CENTER">
          <Font family="barlow_semibold" size="20" color="#EEF2F6" letterSpacing="0">
            <Template>%%%d<Parameter expression="[BATTERY_PERCENT]"/></Template>
          </Font>
        </Text>
      </PartText>
    </Group>
    <PartText x="167" y="321" width="146" height="46">
      <Variant mode="AMBIENT" target="alpha" value="125"/>
      <Text align="CENTER">
        <Font family="barlow_semibold" size="35" color="#F1F5F9" letterSpacing="0.02">
          <Template>%s:%s<Parameter expression="[HOUR_0_23_Z]"/><Parameter expression="[MINUTE_Z]"/></Template>
        </Font>
      </Text>
    </PartText>
    <AnalogClock x="0" y="0" width="480" height="480">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <HourHand resource="hour" x="228" y="120" width="24" height="144" pivotX="0.5" pivotY="0.833333333333"/>
      <MinuteHand resource="minute" x="230" y="58" width="20" height="212" pivotX="0.5" pivotY="0.858490566038"/>
      <SecondHand resource="second" x="228" y="36" width="24" height="256" pivotX="0.5" pivotY="0.796875" tintColor="[CONFIGURATION.accent.0]">
        <Sweep frequency="15"/>
      </SecondHand>
    </AnalogClock>
    <PartImage x="227" y="227" width="26" height="26">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <Image resource="cap"/>
    </PartImage>
    <PartImage x="227" y="227" width="26" height="26" tintColor="[CONFIGURATION.accent.0]">
      <Variant mode="AMBIENT" target="alpha" value="0"/>
      <Image resource="cap_accent"/>
    </PartImage>
    <AnalogClock x="0" y="0" width="480" height="480" alpha="0">
      <Variant mode="AMBIENT" target="alpha" value="255"/>
      <HourHand resource="hour_ambient" x="228" y="120" width="24" height="144" pivotX="0.5" pivotY="0.833333333333"/>
      <MinuteHand resource="minute_ambient" x="230" y="58" width="20" height="212" pivotX="0.5" pivotY="0.858490566038"/>
    </AnalogClock>
    <PartImage x="227" y="227" width="26" height="26" alpha="0">
      <Variant mode="AMBIENT" target="alpha" value="255"/>
      <Image resource="cap_ambient"/>
    </PartImage>
  </Scene>
</WatchFace>
'''
    (RAW_OUT / 'watchface.xml').write_text(watchface, encoding='utf-8')


# ---------------------------------------------------------------- Önizleme render'ı
def _tint_img(im: Image.Image, rgba: tuple[int, int, int, int]) -> Image.Image:
    arr = np.array(im, dtype=np.float32)
    r, g, b, _ = rgba
    arr[..., 0] = arr[..., 0] * (r / 255.0)
    arr[..., 1] = arr[..., 1] * (g / 255.0)
    arr[..., 2] = arr[..., 2] * (b / 255.0)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGBA')


def _rotate_hand(base: Image.Image, hand: Image.Image, pivot: tuple[int, int], center: tuple[float, float], deg: float) -> None:
    w, h = hand.size
    px, py = pivot
    pad = max(w, h) + 20
    tmp = Image.new('RGBA', (pad * 2, pad * 2), (0, 0, 0, 0))
    tmp.alpha_composite(hand, (pad - px, pad - py))
    rot = tmp.rotate(-deg, resample=Image.Resampling.BICUBIC, center=(pad, pad))
    base.alpha_composite(rot, (round(center[0] - pad), round(center[1] - pad)))


def _draw_arc_preview(base: Image.Image, center: tuple[int, int], ratio: float, color: tuple[int, int, int, int]) -> None:
    """270° alt-kadran yayını (-135° .. +135°) 4x supersampling ile çizer."""
    im = canvas()
    d = ImageDraw.Draw(im)
    cx_s, cy_s = center
    r = SUB_ARC_R

    def arc_pts(a0: float, a1: float, steps: int = 72) -> list[tuple[float, float]]:
        return [sp(polar(cx_s, cy_s, r, a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]

    # Arka iz yayı
    d.line(arc_pts(-135.0, 135.0), fill=SUB_TRACK, width=round(2.8 * S), joint='curve')
    for end_pt in (polar(cx_s, cy_s, r, -135.0), polar(cx_s, cy_s, r, 135.0)):
        circle(d, end_pt, 1.4, fill=SUB_TRACK)

    # Aktif yay
    ratio = max(0.0, min(1.0, ratio))
    if ratio > 0.0:
        end_deg = -135.0 + 270.0 * ratio
        d.line(arc_pts(-135.0, end_deg), fill=color, width=round(3.0 * S), joint='curve')
        for end_pt in (polar(cx_s, cy_s, r, -135.0), polar(cx_s, cy_s, r, end_deg)):
            circle(d, end_pt, 1.5, fill=color)

    base.alpha_composite(down(im))


def composite(
    accent_rgba: tuple[int, int, int, int] = (126, 200, 227, 255),
    ambient: bool = False,
    hour: int = 10,
    minute: int = 9,
    second: int = 38,
    temp_c: int = 18,
    batt: int = 84,
    date_str: str = '4 Ara · Cum',
    gyro_deg: float = -12.0,
) -> Image.Image:
    base = Image.new('RGBA', (W, W), (0, 0, 0, 255))
    dial_im = Image.open(OUT / ('dial_ambient.png' if ambient else 'dial.png')).convert('RGBA')
    base.alpha_composite(dial_im)

    if not ambient:
        acc_im = _tint_img(Image.open(OUT / 'accent.png').convert('RGBA'), accent_rgba)
        base.alpha_composite(acc_im)
        sheen_im = Image.open(OUT / 'sheen.png').convert('RGBA').rotate(-gyro_deg, resample=Image.Resampling.BICUBIC, center=(240, 240))
        base.alpha_composite(sheen_im)

    d = ImageDraw.Draw(base)

    def draw_txt(xy: tuple[float, float], s: str, fname: str, size: int, col: tuple[int, int, int], alpha: int = 255) -> None:
        f = ImageFont.truetype(str(FONTS / fname), size)
        d.text(xy, s, font=f, fill=col + (alpha,), anchor='mm')

    draw_txt((240, 140), date_str, 'Barlow-Medium.ttf', 17, DATE_COL[:3], 95 if ambient else 255)

    if not ambient:
        t_ratio = max(0.0, min(1.0, (temp_c + 10.0) / 55.0))
        _draw_arc_preview(base, SUB_L, t_ratio, accent_rgba)
        draw_txt((122, 240), f'{temp_c}°', 'Barlow-SemiBold.ttf', 20, TEXT_PRI[:3], 255)

        _draw_arc_preview(base, SUB_R, batt / 100.0, accent_rgba)
        draw_txt((358, 240), f'%{batt}', 'Barlow-SemiBold.ttf', 20, TEXT_PRI[:3], 255)

    draw_txt((240, 344), f'{hour:02d}:{minute:02d}', 'Barlow-SemiBold.ttf', 35, TEXT_DIGI[:3], 125 if ambient else 255)

    sfx = '_ambient' if ambient else ''
    _rotate_hand(base, Image.open(OUT / f'hour{sfx}.png').convert('RGBA'), (12, 120), (CX, CY), (hour % 12) * 30.0 + minute * 0.5)
    _rotate_hand(base, Image.open(OUT / f'minute{sfx}.png').convert('RGBA'), (10, 182), (CX, CY), minute * 6.0 + second * 0.1)

    if not ambient:
        sec_im = _tint_img(Image.open(OUT / 'second.png').convert('RGBA'), accent_rgba)
        _rotate_hand(base, sec_im, (12, 204), (CX, CY), second * 6.0)
        base.alpha_composite(Image.open(OUT / 'cap.png').convert('RGBA'), (227, 227))
        cap_acc = _tint_img(Image.open(OUT / 'cap_accent.png').convert('RGBA'), accent_rgba)
        base.alpha_composite(cap_acc, (227, 227))
    else:
        base.alpha_composite(Image.open(OUT / 'cap_ambient.png').convert('RGBA'), (227, 227))

    return base


def _circle_mask_card(im: Image.Image) -> Image.Image:
    """Önizleme sunumunda saat çerçevesini temiz daire içine oturtur."""
    mask = Image.new('L', (W * 2, W * 2), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, W * 2 - 1, W * 2 - 1], fill=255)
    mask = mask.resize((W, W), Image.Resampling.LANCZOS)
    out = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    out.paste(im.convert('RGBA'), (0, 0), mask)
    # İnce dış kasa kenarı
    od = ImageDraw.Draw(out)
    od.ellipse([0, 0, W - 1, W - 1], outline=(42, 50, 62, 255), width=2)
    return out


def make_sheet(panels: list[Image.Image], labels: list[str], title: str, subtitle: str) -> Image.Image:
    n = len(panels)
    card_w = 340
    gap = 36
    pad_x = 56
    top_h = 108
    bot_h = 92
    cw = pad_x * 2 + n * card_w + (n - 1) * gap
    ch = top_h + card_w + bot_h

    im = Image.new('RGBA', (cw, ch), (11, 15, 20, 255))
    d = ImageDraw.Draw(im)
    f_title = ImageFont.truetype(str(FONTS / 'Barlow-SemiBold.ttf'), 28)
    f_sub = ImageFont.truetype(str(FONTS / 'Barlow-Medium.ttf'), 14)
    f_lbl = ImageFont.truetype(str(FONTS / 'Barlow-SemiBold.ttf'), 16)
    f_foot = ImageFont.truetype(str(FONTS / 'Barlow-Regular.ttf'), 13)

    d.text((pad_x, 42), title, font=f_title, fill=(235, 240, 245, 255), anchor='lm')
    d.text((cw - pad_x, 42), subtitle, font=f_sub, fill=(130, 144, 160, 255), anchor='rm')
    d.line([(pad_x, 76), (cw - pad_x, 76)], fill=(28, 36, 46, 255), width=1)

    for i, (panel, lbl) in enumerate(zip(panels, labels)):
        x = pad_x + i * (card_w + gap)
        y = top_h
        card = _circle_mask_card(panel).resize((card_w, card_w), Image.Resampling.LANCZOS)
        im.alpha_composite(card, (x, y))
        d.text((x + card_w // 2, y + card_w + 30), lbl, font=f_lbl, fill=(208, 216, 226, 255), anchor='mm')

    d.text(
        (cw // 2, ch - 26),
        'TASARIM ÖNİZLEMESİ · HAVA, PİL VE TARİH DEĞERLERİ ÖRNEKTİR · CİHAZ EKRAN GÖRÜNTÜSÜ DEĞİLDİR',
        font=f_foot,
        fill=(102, 114, 128, 255),
        anchor='mm',
    )
    return im


def main() -> None:
    draw_dial(False).save(OUT / 'dial.png')
    draw_dial(True).save(OUT / 'dial_ambient.png')
    draw_accent().save(OUT / 'accent.png')
    draw_sheen().save(OUT / 'sheen.png')

    for kind in ('hour', 'minute'):
        img, meta = _draw_dauphine(kind, False)
        img.save(OUT / f'{kind}.png')
        print(kind, meta)
        _draw_dauphine(kind, True)[0].save(OUT / f'{kind}_ambient.png')

    sec_img, sec_meta = draw_second()
    sec_img.save(OUT / 'second.png')
    print('second', sec_meta)

    cap_b, cap_a, cap_amb = draw_cap()
    cap_b.save(OUT / 'cap.png')
    cap_a.save(OUT / 'cap_accent.png')
    cap_amb.save(OUT / 'cap_ambient.png')

    shutil.copy(FONTS / 'Barlow-Medium.ttf', FONT_OUT / 'barlow_medium.ttf')
    shutil.copy(FONTS / 'Barlow-SemiBold.ttf', FONT_OUT / 'barlow_semibold.ttf')

    write_wff_files()

    p_kutup = composite(THEMES[0][4], False, 10, 9, 38, 18, 84, '4 Ara · Cum', -14.0)
    p_kehribar = composite(THEMES[1][4], False, 19, 38, 12, 14, 62, '4 Ara · Cum', 18.0)
    p_zumrut = composite(THEMES[2][4], False, 10, 9, 38, 22, 91, '4 Ara · Cum', -6.0)
    p_kizil = composite(THEMES[3][4], False, 10, 9, 38, 26, 48, '4 Ara · Cum', 8.0)
    p_aod = composite(THEMES[0][4], True, 10, 9, 38, 18, 84, '4 Ara · Cum', 0.0)

    p_kutup.save(PREV / 'kutup-01-kutup.png')
    p_kehribar.save(PREV / 'kutup-01-kehribar.png')
    p_zumrut.save(PREV / 'kutup-01-zumrut.png')
    p_kizil.save(PREV / 'kutup-01-kizil.png')
    p_aod.save(PREV / 'kutup-01-aod.png')

    p_kutup.convert('RGB').save(OUT / 'preview.png')

    sheet = make_sheet(
        [p_kutup, p_kehribar, p_zumrut, p_aod],
        ['KUTUP (10:09)', 'KEHRİBAR (19:38)', 'ZÜMRÜT (10:09)', 'SÜREKLİ AÇIK'],
        'KUTUP 01',
        'FASETLİ DAUPHİNE · GYRO SAFİR PARILTI · GÜÇ REZERVİ',
    )
    sheet.save(PREV / 'kutup-01-sunum.png')
    print('ok')


if __name__ == '__main__':
    main()
