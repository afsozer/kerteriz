#!/usr/bin/env python3
"""Kutup 01 yapısal WFF v2 doğrulama betiği.

Gevşetilmiş XSD 1.0 kopyasıyla şema denetimi + kaynak/font/boyut/pivot/Arc/AOD/OPR kontrolleri.
Resmî XSD 1.1 doğrulayıcısının veya gerçek cihaz testinin yerine geçmez.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = sys.argv[1] if len(sys.argv) > 1 else 'src'
RES = ROOT / SRC / 'res'

schema_src = ROOT.parents[1] / 'vendor' / 'wff-v2'
schema_dst = ROOT / 'work' / 'xsd-compatible'
shutil.copytree(schema_src, schema_dst, dirs_exist_ok=True)

NS = '{http://www.w3.org/2001/XMLSchema}'
for p in schema_dst.rglob('*.xsd'):
    t = etree.parse(str(p))
    for el in t.iter(NS + 'all'):
        el.tag = NS + 'choice'
        el.set('maxOccurs', 'unbounded')
    for el in t.iter(NS + 'include'):
        if (p.parent / el.get('schemaLocation')).resolve() == p.resolve():
            el.getparent().remove(el)
    p.write_bytes(etree.tostring(t, encoding='utf-8').replace(b'\\_', b'_'))

schema = etree.XMLSchema(etree.parse(str(schema_dst / 'watchface.xsd')))
tree = etree.parse(str(RES / 'raw' / 'watchface.xml'))
schema.assertValid(tree)
print('PASS: yapısal XSD (gevşetilmiş 1.0 kopyası)')

root = tree.getroot()
assert root.get('width') == root.get('height') == '480', 'kadran boyutu 480x480 olmalı'

# Kaynak ve font kontrolleri
for el in root.iter():
    res_name = el.get('resource')
    if res_name:
        png = RES / 'drawable-nodpi' / f'{res_name}.png'
        assert png.is_file(), f'eksik görsel: {png}'
    if el.tag == 'Font':
        fam = el.get('family')
        ttf = RES / 'font' / f'{fam}.ttf'
        assert ttf.is_file(), f'eksik font: {ttf}'

# İbre pivotları ve görüntü boyutları
def pivot_xy(el) -> tuple[float, float]:
    return (
        float(el.get('x')) + float(el.get('width')) * float(el.get('pivotX')),
        float(el.get('y')) + float(el.get('height')) * float(el.get('pivotY')),
    )

for hand_tag in ('HourHand', 'MinuteHand', 'SecondHand'):
    hands = root.findall(f'.//{hand_tag}')
    assert hands, f'eksik {hand_tag}'
    for h in hands:
        px, py = pivot_xy(h)
        assert abs(px - 240.0) < 0.01 and abs(py - 240.0) < 0.01, (hand_tag, px, py)
        im = Image.open(RES / 'drawable-nodpi' / f"{h.get('resource')}.png")
        assert im.size == (int(h.get('width')), int(h.get('height'))), (hand_tag, h.get('resource'), im.size)

# PartImage boyut eşleşmesi
for pi in root.iter('PartImage'):
    img_el = pi.find('Image')
    if img_el is not None:
        im = Image.open(RES / 'drawable-nodpi' / f"{img_el.get('resource')}.png")
        assert im.size == (int(pi.get('width')), int(pi.get('height'))), (img_el.get('resource'), im.size)

# PartDraw -> Arc yerel koordinat sınır kontrolü
for pd in root.iter('PartDraw'):
    pw, ph = float(pd.get('width')), float(pd.get('height'))
    for arc in pd.findall('Arc'):
        cx, cy = float(arc.get('centerX')), float(arc.get('centerY'))
        aw, ah = float(arc.get('width')), float(arc.get('height'))
        assert cx - aw / 2 >= 0 and cy - ah / 2 >= 0, ('Arc negatif sınır', cx, cy, aw, ah)
        assert cx + aw / 2 <= pw and cy + ah / 2 <= ph, ('Arc taşma', cx, cy, aw, ah, pw, ph)

# AOD kontrolleri
live_grp = root.find('.//Group[@name="live_information"]')
assert live_grp.find('Variant[@mode="AMBIENT"]').get('value') == '0'
active_clk = root.find('.//AnalogClock[SecondHand]')
assert active_clk.find('Variant[@mode="AMBIENT"]').get('value') == '0'
for res_name in ('dial', 'accent', 'sheen', 'cap', 'cap_accent'):
    matches = root.xpath(f'.//PartImage[Image/@resource="{res_name}"]')
    assert matches and matches[0].find('Variant[@mode="AMBIENT"]').get('value') == '0', res_name

# PNG bütünlüğü
for p in (RES / 'drawable-nodpi').glob('*.png'):
    with Image.open(p) as im:
        im.verify()

# AOD OPR (ortalama piksel parlaklığı < %12)
aod_preview = ROOT / 'preview' / 'kutup-01-aod.png'
if aod_preview.is_file():
    arr = np.array(Image.open(aod_preview).convert('RGB'), dtype=np.float32) / 255.0
    opr = float(arr.mean() * 100.0)
    print(f'AOD OPR (ortalama parlaklık): %{opr:.2f}')
    assert opr < 12.0, f'AOD OPR çok yüksek: %{opr:.2f}'

# Manifest ve watch_face_info.xml kontrolleri
assert (RES / 'xml' / 'watch_face_info.xml').is_file(), 'eksik res/xml/watch_face_info.xml'
manifest = etree.parse(str(ROOT / SRC / 'AndroidManifest.xml')).getroot()
A = '{http://schemas.android.com/apk/res/android}'
app = manifest.find('application')
assert app.get(A + 'hasCode') == 'false'
assert not manifest.findall('uses-permission')
assert manifest.find('uses-sdk').get(A + 'minSdkVersion') == '34'
prop = app.find('property')
assert prop.get(A + 'name') == 'com.google.wear.watchface.format.version' and prop.get(A + 'value') == '2'

print(f'PASS [{SRC}]: kaynaklar, ibre pivotları, Arc sınırları, AOD/OPR, manifest temiz')
