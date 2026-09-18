from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from lxml import etree
import shutil
R=Path(__file__).resolve().parents[1]; S=R/'src-sakura'; res=S/'res'
manifest=(R/'src/AndroidManifest.xml').read_text().replace('com.sozer.azimut','com.sozer.azimutsakura').replace('versionCode="1"','versionCode="3"').replace('versionName="1.0"','versionName="1.2"')
(S/'AndroidManifest.xml').write_text(manifest)
(res/'values/strings.xml').write_text('<resources><string name="watch_face_name">Azimut Sakura</string></resources>')
xml='''<WatchFace width="396" height="396">
<Metadata key="CLOCK_TYPE" value="DIGITAL"/><Metadata key="PREVIEW_TIME" value="10:08:00"/>
<Scene backgroundColor="#000000">
<PartImage x="0" y="0" width="396" height="396"><Variant mode="AMBIENT" target="alpha" value="0"/><Image resource="sakura"/></PartImage>
<!-- Floating date capsule, generous black space separates the flower crescent. -->
<PartDraw x="46" y="117" width="222" height="40"><Variant mode="AMBIENT" target="alpha" value="0"/>
<RoundRectangle x="1" y="1" width="220" height="38" cornerRadiusX="19" cornerRadiusY="19"><Fill color="#1C1119"/><Stroke color="#54303F" thickness="1"/></RoundRectangle>
<Ellipse x="14" y="17" width="6" height="6"><Fill color="#EA99B8"/></Ellipse>
</PartDraw>
<PartText x="73" y="120" width="181" height="33"><Variant mode="AMBIENT" target="alpha" value="85"/>
<Text align="CENTER"><Font family="barlow_semibold" size="22" color="#FBE8EF"><Template>%d %s · %s<Parameter expression="[DAY]"/><Parameter expression="[MONTH_S]"/><Parameter expression="[DAY_OF_WEEK_S]"/></Template></Font></Text></PartText>
<!-- Wide typographic clock with a quiet custom colon. -->
<DigitalClock x="0" y="0" width="396" height="396">
<TimeText x="39" y="161" width="111" height="104" format="hh" hourFormat="24" align="CENTER"><Variant mode="AMBIENT" target="alpha" value="95"/><Font family="barlow_medium" size="94" color="#FBE8EF"/></TimeText>
<TimeText x="167" y="161" width="111" height="104" format="mm" align="CENTER"><Variant mode="AMBIENT" target="alpha" value="95"/><Font family="barlow_semibold" size="94" color="#EC91B3"/></TimeText>
</DigitalClock>
<PartDraw x="152" y="198" width="10" height="29"><Variant mode="AMBIENT" target="alpha" value="95"/>
<Ellipse x="2" y="1" width="5" height="5"><Fill color="#BC738F"/></Ellipse>
<Ellipse x="2" y="21" width="5" height="5"><Fill color="#BC738F"/></Ellipse>
</PartDraw>
<!-- Compact battery rail; fill length is live, not a decorative static meter. -->
<Group name="battery" x="0" y="0" width="396" height="396"><Variant mode="AMBIENT" target="alpha" value="0"/>
<PartDraw x="76" y="278" width="104" height="18">
<RoundRectangle x="0" y="5" width="94" height="6" cornerRadiusX="3" cornerRadiusY="3"><Fill color="#38232D"/></RoundRectangle>
<RoundRectangle x="0" y="5" width="94" height="6" cornerRadiusX="3" cornerRadiusY="3"><Transform target="width" value="94 * [BATTERY_PERCENT] / 100"/><Fill color="#D188A4"/></RoundRectangle>
</PartDraw>
<PartText x="185" y="268" width="78" height="35"><Text align="START"><Font family="barlow_semibold" size="24" color="#FBE8EF"><Template>%d%%<Parameter expression="[BATTERY_PERCENT]"/></Template></Font></Text></PartText>
</Group>
</Scene></WatchFace>'''
(res/'raw/watchface.xml').write_text(xml)
# Catalog preview combines unchanged artwork and new native UI layout.
im=Image.open(res/'drawable-nodpi/sakura.png').convert('RGB'); d=ImageDraw.Draw(im)
d.rounded_rectangle((47,118,267,156),19,fill='#1C1119',outline='#54303F'); d.ellipse((60,134,66,140),fill='#EA99B8')
for value,x,y,size,font,color in [('18 Eyl · Cum',163.5,136.5,22,'barlow_semibold','#FBE8EF'),('10',94.5,213,94,'barlow_medium','#FBE8EF'),('08',222.5,213,94,'barlow_semibold','#EC91B3'),('85%',217,285.5,24,'barlow_semibold','#FBE8EF')]:
    d.text((x,y),value,font=ImageFont.truetype(str(res/'font'/f'{font}.ttf'),size),fill=color,anchor='mm')
for y in (199,219): d.ellipse((154,y,159,y+5),fill='#BC738F')
d.rounded_rectangle((76,283,170,289),3,fill='#38232D'); d.rounded_rectangle((76,283,156,289),3,fill='#D188A4')
im.save(res/'drawable-nodpi/preview.png'); im.save(R/'preview/sakura-preview.png')
# Same relaxed structural schema used by existing project, plus digital-specific checks.
ns='{http://www.w3.org/2001/XMLSchema}'; dst=R/'work/xsd-compatible'
shutil.copytree(R.parents[1]/'vendor/wff-v2',dst,dirs_exist_ok=True)
for p in dst.rglob('*.xsd'):
    t=etree.parse(str(p))
    for el in t.iter(ns+'all'): el.tag=ns+'choice'; el.set('maxOccurs','unbounded')
    for el in list(t.iter(ns+'include')):
        if (p.parent/el.get('schemaLocation')).resolve()==p.resolve(): el.getparent().remove(el)
    p.write_bytes(etree.tostring(t).replace(b'\\_',b'_'))
schema=etree.XMLSchema(etree.parse(str(dst/'watchface.xsd')))
t=etree.parse(str(res/'raw/watchface.xml')); schema.assertValid(t)
assert t.getroot().get('width')=='396' and t.find('.//AnalogClock') is None
assert len(t.findall('.//TimeText'))==2
assert t.find('.//PartImage/Variant').get('value')=='0'
for e in t.iter('Image'): assert (res/'drawable-nodpi'/f"{e.get('resource')}.png").exists()
for e in t.iter('Font'): assert (res/'font'/f"{e.get('family')}.ttf").exists()
print('PASS: WFF structure, 396px digital clock, resources and ambient flower suppression')
