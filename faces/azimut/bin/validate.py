#!/usr/bin/env python3
"""Gevşetilmiş XSD 1.0 kopyasıyla yapısal kontrol + Azimut'a özgü kontroller.
Resmî XSD 1.1 doğrulayıcısının ya da cihaz testinin yerine geçmez."""
from pathlib import Path
from lxml import etree
from PIL import Image
import shutil
ROOT=Path(__file__).resolve().parents[1]; import sys
SRC=sys.argv[1] if len(sys.argv)>1 else 'src'
RES=ROOT/SRC/'res'
src=ROOT.parents[1]/'vendor/wff-v2'; dst=ROOT/'work/xsd-compatible'
shutil.copytree(src,dst,dirs_exist_ok=True)
ns='{http://www.w3.org/2001/XMLSchema}'
for p in dst.rglob('*.xsd'):
    t=etree.parse(str(p))
    for el in t.iter(ns+'all'): el.tag=ns+'choice'; el.set('maxOccurs','unbounded')
    for el in t.iter(ns+'include'):
        if (p.parent/el.get('schemaLocation')).resolve()==p.resolve(): el.getparent().remove(el)
    p.write_bytes(etree.tostring(t,encoding='utf-8').replace(b'\\_',b'_'))
schema=etree.XMLSchema(etree.parse(str(dst/'watchface.xsd')))
tree=etree.parse(str(RES/'raw/watchface.xml')); schema.assertValid(tree)
print('PASS: yapısal XSD (gevşetilmiş 1.0 kopyası)')
root=tree.getroot(); assert root.get('width')==root.get('height')=='480'
for el in root.iter():
    r=el.get('resource')
    if r: assert (RES/'drawable-nodpi'/f'{r}.png').is_file(), r
    if el.tag=='Font': assert (RES/'font'/f"{el.get('family')}.ttf").is_file(), el.get('family')
def pivot(h): return (float(h.get('x'))+float(h.get('width'))*float(h.get('pivotX')), float(h.get('y'))+float(h.get('height'))*float(h.get('pivotY')))
exp={'HourHand':(240,132) if SRC=='src' else (240,240),'MinuteHand':(240,240),'SecondHand':(240,240)}
for name,(ex,ey) in exp.items():
    h=root.find(f'.//{name}'); px,py=pivot(h); assert abs(px-ex)<.01 and abs(py-ey)<.01,(name,px,py)
    im=Image.open(RES/'drawable-nodpi'/f"{h.get('resource')}.png"); assert im.size==(int(h.get('width')),int(h.get('height'))),(name,im.size)
sv=root.find('.//SecondHand/Variant[@mode="AMBIENT"]')
if sv is None: sv=root.find('.//AnalogClock[SecondHand]/Variant[@mode="AMBIENT"]')  # 03: ibre takımı topluca gizlenir
assert sv.get('value')=='0'
for g in ('tone','live_information'):
    if SRC=='src-03' and g=='tone': continue  # 03'te ton katmanı yok
    assert root.find(f'.//Group[@name="{g}"]/Variant[@mode="AMBIENT"]').get('value')=='0'
for bf in root.iter('BitmapFont'):
    if bf.get('name'):
        for c in bf: im=Image.open(RES/'drawable-nodpi'/f"{c.get('resource')}.png"); assert im.size==(int(c.get('width')),int(c.get('height'))),c.get('name')
for p in (RES/'drawable-nodpi').glob('*.png'): Image.open(p).verify()
m=etree.parse(str(ROOT/SRC/'AndroidManifest.xml')).getroot(); a='{http://schemas.android.com/apk/res/android}'
assert m.find('application').get(a+'hasCode')=='false' and not m.findall('uses-permission')
print(f'PASS [{SRC}]: kaynaklar, ibre pivotları, görüntü boyutları, AOD, kod/izin yok')
