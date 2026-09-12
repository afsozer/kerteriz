#!/usr/bin/env python3
"""Structural XSD check and focused checks for this resource-only watch face.

libxml2 supports XSD 1.0, so a COPY of the official XSD 1.1 schema is relaxed.
This is not a substitute for a Wear OS rendering test or Google's validator.
"""
from pathlib import Path
from lxml import etree
from PIL import Image
import shutil

ROOT=Path(__file__).resolve().parents[1]
RES=ROOT/'src/res'
src=ROOT.parents[1]/'vendor/wff-v2'; dst=ROOT/'work/xsd-compatible'
shutil.copytree(src,dst,dirs_exist_ok=True)
ns='{http://www.w3.org/2001/XMLSchema}'
for p in dst.rglob('*.xsd'):
    t=etree.parse(str(p))
    for el in t.iter(ns+'all'):
        el.tag=ns+'choice';el.set('maxOccurs','unbounded')
    for el in t.iter(ns+'include'):
        if (p.parent/el.get('schemaLocation')).resolve()==p.resolve():el.getparent().remove(el)
    p.write_bytes(etree.tostring(t,encoding='utf-8').replace(b'\\_',b'_'))
schema=etree.XMLSchema(etree.parse(str(dst/'watchface.xsd')))
tree=etree.parse(str(RES/'raw/watchface.xml'))
schema.assertValid(tree)
print('PASS: structural XSD check (explicitly relaxed XSD 1.0 copy).')

root=tree.getroot()
assert root.get('width')==root.get('height')=='480'
for el in root.iter():
    resource=el.get('resource')
    if resource:assert (RES/'drawable-nodpi'/f'{resource}.png').is_file(),resource
    if el.tag=='Font':assert (RES/'font'/f"{el.get('family')}.ttf").is_file()
for name in ['HourHand','MinuteHand','SecondHand']:
    hands=list(root.iter(name));assert len(hands)==1
    h=hands[0]
    assert abs(float(h.get('x'))+float(h.get('width'))*float(h.get('pivotX'))-240)<.001
    assert abs(float(h.get('y'))+float(h.get('height'))*float(h.get('pivotY'))-240)<.001
assert root.find('.//SecondHand/Variant[@mode="AMBIENT"]').get('value')=='0'
assert root.find('.//Group[@name="live_information"]/Variant').get('value')=='0'
for p in (RES/'drawable-nodpi').glob('*.png'):
    im=Image.open(p);im.verify()
manifest=etree.parse(str(ROOT/'src/AndroidManifest.xml'))
android='{http://schemas.android.com/apk/res/android}'
assert manifest.getroot().find('application').get(android+'hasCode')=='false'
assert not manifest.getroot().findall('uses-permission')
print('PASS: resources, native dimensions, shared hand pivots, ambient behavior, no code/permissions.')
