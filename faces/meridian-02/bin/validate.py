#!/usr/bin/env python3
"""Check WFF structure and prove separation between hands and live information."""
from pathlib import Path
import json, math, shutil
from lxml import etree
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
RES=ROOT/'src/res'
COPY=ROOT/'work/xsd-compatible'
shutil.copytree(ROOT.parents[1]/'vendor/wff-v2',COPY,dirs_exist_ok=True)
NS='{http://www.w3.org/2001/XMLSchema}'
# libxml2 does not implement XSD 1.1. Never edit the upstream vendor files.
# This structural check is deliberately weaker than Google's official validator.
for p in COPY.rglob('*.xsd'):
    t=etree.parse(str(p))
    for e in t.iter(NS+'all'):e.tag=NS+'choice';e.set('maxOccurs','unbounded')
    for e in list(t.iter(NS+'include')):
        if (p.parent/e.get('schemaLocation')).resolve()==p.resolve():e.getparent().remove(e)
    p.write_bytes(etree.tostring(t,encoding='utf-8').replace(b'\\_',b'_'))
schema=etree.XMLSchema(etree.parse(str(COPY/'watchface.xsd')))
tree=etree.parse(str(RES/'raw/watchface.xml'))
schema.assertValid(tree)
print('PASS: WFF v2 structure (relaxed XSD 1.0 adaptation, not official validator).')

geometry=json.loads((ROOT/'docs/geometry.json').read_text());cx,cy=geometry['center']
radius=geometry['hand_radius_bound']
actual_max=0
for tag in ['HourHand','MinuteHand','SecondHand']:
    for hand in tree.iter(tag):
        x,y,w,h=map(float,[hand.get('x'),hand.get('y'),hand.get('width'),hand.get('height')])
        px,py=map(float,[hand.get('pivotX'),hand.get('pivotY')])
        assert abs(x+w*px-cx)<.0001 and abs(y+h*py-cy)<.0001
        image=Image.open(RES/f'drawable-nodpi/{hand.get("resource")}.png').convert('RGBA')
        sx,sy=image.width/w,image.height/h
        for index,alpha in enumerate(image.getchannel('A').get_flattened_data()):
            if alpha:
                iy,ix=divmod(index,image.width)
                # Include the whole nonzero-alpha source pixel, not just its center.
                for dx,dy in [(0,0),(1,0),(0,1),(1,1)]:
                    actual_max=max(actual_max,math.hypot((ix+dx)/sx-w*px,(iy+dy)/sy-h*py))
assert actual_max<radius,(actual_max,radius)
print(f'PASS: every visible hand pixel lies within {actual_max:.2f}px of the shared pivot; conservative bound {radius}px.')

report={}
for name,(x,y,w,h) in geometry['information_areas'].items():
    closest_x=min(max(cx,x),x+w);closest_y=min(max(cy,y),y+h)
    distance=math.hypot(closest_x-cx,closest_y-cy)
    clearance=distance-radius
    assert clearance>4,(name,clearance)
    report[name]=round(clearance,2)
    for node in tree.xpath(f'//PartText[@name="{name}"]'):
        assert list(map(float,[node.get(a) for a in ['x','y','width','height']]))==[x,y,w,h]
print('PASS: minimum clearances for EVERY hand angle:',report)

for node in tree.iter():
    resource=node.get('resource')
    if resource:assert (RES/f'drawable-nodpi/{resource}.png').exists()
    if node.tag=='Font':assert (RES/f'font/{node.get("family")}.ttf').exists()
assert tree.find('.//Group[@name="live"]/Variant').get('value')=='0'
clocks=tree.findall('.//AnalogClock')
assert len(clocks)==2
assert clocks[1].get('alpha')=='0' and clocks[1].find('Variant').get('value')=='255'
assert clocks[1].find('SecondHand') is None
assert tree.find('.//Condition/Expressions/Expression').text=='[WEATHER.IS_AVAILABLE] && ![WEATHER.IS_ERROR]'
manifest=etree.parse(str(ROOT/'src/AndroidManifest.xml'))
assert not manifest.findall('.//uses-permission')
assert manifest.find('.//application').get('{http://schemas.android.com/apk/res/android}hasCode')=='false'
print('PASS: asset links, AOD branch, weather availability, resource-only manifest.')
(ROOT/'docs/validation.json').write_text(json.dumps({'structural_schema':'relaxed XSD 1.0 adaptation','max_visible_hand_radius':actual_max,'conservative_radius':radius,'clearances_px':report,'device_test':False},indent=2))
