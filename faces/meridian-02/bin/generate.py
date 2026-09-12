#!/usr/bin/env python3
"""Meridian 02: an offset analog dial with protected information areas.

All design geometry uses the native 480px watch coordinate system. No generated
photograph is used: the preview and deployable assets share these same shapes.
"""
from pathlib import Path
from math import sin, cos, radians, hypot
import shutil, json
from PIL import Image, ImageDraw, ImageFont
from lxml import etree

ROOT=Path(__file__).resolve().parents[1]
RES=ROOT/'src/res'
PRE=ROOT/'preview'
FONTS=ROOT/'assets/fonts'
S=4
CX,CY=202,198
THEMES={'buz':'#A8D6D0','sampanya':'#D4B88D','platin':'#D7E1E5'}
AREAS={'weather':(380,154,78,46),'battery':(375,247,84,43),'time':(110,372,260,52),'date':(100,427,280,30)}
SECOND_RADIUS=164
MAX_HAND_RADIUS=167


def font(size,weight='Medium',scale=S):
    return ImageFont.truetype(str(FONTS/f'Barlow-{weight}.ttf'),round(size*scale))


class Canvas:
    def __init__(self,w=480,h=480,bg=None):
        self.image=Image.new('RGBA',(w*S,h*S),bg or (0,0,0,0))
        self.d=ImageDraw.Draw(self.image)
    def line(self,pts,fill,width=1):
        self.d.line([(round(x*S),round(y*S)) for x,y in pts],fill=fill,width=max(1,round(width*S)))
    def poly(self,pts,fill):
        self.d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=fill)
    def ellipse(self,box,fill=None,outline=None,width=1):
        self.d.ellipse(tuple(round(v*S) for v in box),fill=fill,outline=outline,width=max(1,round(width*S)))
    def circle(self,x,y,r,fill=None,outline=None,width=1):
        self.ellipse((x-r,y-r,x+r,y+r),fill,outline,width)
    def text(self,x,y,text,size,color,weight='Medium',tracking=0):
        f=font(size,weight);ws=[self.d.textlength(ch,font=f) for ch in text]
        cursor=x*S-(sum(ws)+max(0,len(text)-1)*tracking*S)/2
        for ch,w in zip(text,ws):
            self.d.text((round(cursor),round(y*S)),ch,font=f,fill=color,anchor='lm');cursor+=w+tracking*S
    def save(self,path,scale=2):
        self.image.resize((self.image.width//S*scale,self.image.height//S*scale),Image.Resampling.LANCZOS).save(path)


def polar(r,angle):
    a=radians(angle)
    return CX+r*sin(a),CY-r*cos(a)


def baton(c,angle,inner,outer,width,color):
    a=radians(angle)
    def p(r,w):return CX+r*sin(a)+w*cos(a),CY-r*cos(a)+w*sin(a)
    c.poly([p(inner,-width/2),p(outer,-width/2),p(outer,width/2),p(inner,width/2)],color)


def base(ambient=False):
    c=Canvas()
    if not ambient:
        c.circle(CX,CY,170,fill='#081013',outline='#2F444B',width=.65)
        c.circle(CX,CY,156,fill='#000000',outline='#172A30',width=.65)
        # The interrupted inner chapter ring leaves a clean opening for numerals.
        for n in range(60):
            if n%5:baton(c,n*6,160,164,.8,'#5C737A')
        # A short vertical datum unifies the two pieces of peripheral information.
        c.line([(414,211),(414,229)],'#3C535B',1)
        c.text(407,110,'02',14,'#759397',tracking=2)
        c.text(CX,280,'MERIDIAN',12.5,'#A4B9BB',tracking=2.3)
    for n in range(12):
        a=n*30
        if n%3==0:
            x,y=polar(137,a)
            c.text(x,y,'12' if n==0 else str(n),18.5,'#748A8E' if ambient else '#CDDADC','Medium',.1)
            baton(c,a,157,166,1.7,'#667E83' if ambient else '#E1EBEC')
        else:
            baton(c,a,149,162,2.1,'#667E83' if ambient else '#D8E3E5')
    return c


def accent():
    c=Canvas()
    # Two small details, rather than a lit background, carry the selected color.
    c.line([(398,126),(416,126)],'#FFFFFF',1.3)
    c.line([(CX-11,298),(CX+11,298)],'#FFFFFF',.8)
    return c


HAND_DIMS={'hour':(22,126,105),'minute':(16,154,136),'second':(18,348,174)}


def hand(kind,ambient=False):
    w,h,p=HAND_DIMS[kind];c=Canvas(w,h);x=w/2
    if kind=='second':
        # A short, tangential seconds marker has no line crossing the clock.
        y=p-SECOND_RADIUS
        c.line([(x-5,y),(x+5,y)],'#FFFFFF',2)
        c.line([(x-2,y+3),(x+2,y+3)],'#FFFFFF',.6)
        return c
    half=5 if kind=='hour' else 3.2
    points=[(x,1),(x+half,11),(x+half,p-8),(x+2.8,p+16),(x-2.8,p+16),(x-half,p-8),(x-half,11)]
    c.poly(points,'#A8B6B9' if ambient else '#EDF3F3')
    c.poly([(x,1),(x,p+16),(x-2.8,p+16),(x-half,p-8),(x-half,11)],'#70878E' if ambient else '#849CA4')
    c.line([(x,18),(x,p-19)],'#18282E' if ambient else '#DAE6E9',.7)
    return c


def tint(im,color):
    new=Image.new('RGBA',im.size,color);new.putalpha(im.getchannel('A'));return new


def render(theme='buz',ambient=False,hour=10,minute=9,second=42,weather=24,battery=83,date='12 Eyl · Cmt'):
    c=Canvas(bg='#000000');c.image.alpha_composite(base(ambient).image)
    if not ambient:c.image.alpha_composite(tint(accent().image,THEMES[theme]))
    c.d=ImageDraw.Draw(c.image)
    if not ambient:
        c.text(419,177,'—' if weather is None else f'{weather}°',28,'#EDF1EF','SemiBold')
        c.text(417,268.5,f'%{battery}',25,'#C7D3D5','Medium')
    c.text(240,398,f'{hour:02}:{minute:02}',46,'#859A9B' if ambient else '#F0F4F2','SemiBold',.7)
    c.text(240,442,date,18,'#5D7074' if ambient else '#9BADB0','Medium',.3)
    angles={'hour':hour%12*30+minute*.5+second/120,'minute':minute*6+second*.1,'second':second*6}
    for kind in ['hour','minute','second']:
        if ambient and kind=='second':continue
        w,h,p=HAND_DIMS[kind];im=hand(kind,ambient).image
        if kind=='second':im=tint(im,THEMES[theme])
        layer=Canvas();layer.image.alpha_composite(im,(round((CX-w/2)*S),round((CY-p)*S)))
        c.image.alpha_composite(layer.image.rotate(-angles[kind],resample=Image.Resampling.BICUBIC,center=(CX*S,CY*S)))
    c.d=ImageDraw.Draw(c.image)
    c.circle(CX,CY,6.8,fill='#112128',outline='#8BA5AB',width=.65)
    c.circle(CX,CY,2.3,fill='#789A9B' if ambient else THEMES[theme])
    return c


def pt(area,size,color,content,ambient=0,weight='medium',tracking=0):
    x,y,w,h=AREAS[area]
    return f'<PartText name="{area}" x="{x}" y="{y}" width="{w}" height="{h}"><Variant mode="AMBIENT" target="alpha" value="{ambient}"/><Text align="CENTER"><Font family="barlow_{weight}" size="{size}" color="{color}" letterSpacing="{tracking}">{content}</Font></Text></PartText>'


def write_wff():
    def ip(name,alpha=255,aod=0,tintcolor=None):
        color=f' tintColor="{tintcolor}"' if tintcolor else ''
        return f'<PartImage x="0" y="0" width="480" height="480" alpha="{alpha}"{color}><Variant mode="AMBIENT" target="alpha" value="{aod}"/><Image resource="{name}"/></PartImage>'
    layers=[ip('dial'),ip('dial_ambient',0,255),ip('accent',tintcolor='[CONFIGURATION.accent.0]')]
    layers.append('<Group name="live" x="0" y="0" width="480" height="480"><Variant mode="AMBIENT" target="alpha" value="0"/><Condition><Expressions><Expression name="weather_ok">[WEATHER.IS_AVAILABLE] &amp;&amp; ![WEATHER.IS_ERROR]</Expression></Expressions><Compare expression="weather_ok">')
    layers.append(pt('weather',28,'#EDF1EF','<Template>%d°<Parameter expression="round([WEATHER.TEMPERATURE])"/></Template>',weight='semibold'))
    layers.append('</Compare><Default>'+pt('weather',28,'#95A9AB','—',weight='semibold')+'</Default></Condition>')
    layers.append(pt('battery',25,'#C7D3D5','<Template>%%%d<Parameter expression="[BATTERY_PERCENT]"/></Template>'))
    layers.append('</Group>')
    layers.append(pt('time',46,'#F0F4F2','<Template>%s:%s<Parameter expression="[HOUR_0_23_Z]"/><Parameter expression="[MINUTE_Z]"/></Template>',145,'semibold',.015))
    layers.append(pt('date',18,'#9BADB0','<Template>%d %s · %s<Parameter expression="[DAY]"/><Parameter expression="[MONTH_S]"/><Parameter expression="[DAY_OF_WEEK_S]"/></Template>',150,'medium',.016))
    for ambient in [False,True]:
        alpha=0 if ambient else 255;variant=255 if ambient else 0
        layers.append(f'<AnalogClock x="0" y="0" width="480" height="480" alpha="{alpha}"><Variant mode="AMBIENT" target="alpha" value="{variant}"/>')
        for kind in ['hour','minute','second']:
            if ambient and kind=='second':continue
            w,h,p=HAND_DIMS[kind];tag=kind.title()+'Hand';resource=kind+('_ambient' if ambient else '')
            color=' tintColor="[CONFIGURATION.accent.0]"' if kind=='second' else ''
            inside='<Sweep frequency="5"/>' if kind=='second' else ''
            layers.append(f'<{tag} resource="{resource}" x="{int(CX-w/2)}" y="{CY-p}" width="{w}" height="{h}" pivotX="0.5" pivotY="{p/h:.12f}"{color}>{inside}</{tag}>')
        layers.append('</AnalogClock>')
    layers.append(f'<PartDraw x="{CX-8}" y="{CY-8}" width="16" height="16"><Ellipse x="1" y="1" width="14" height="14"><Fill color="#112128"/><Stroke color="#8BA5AB" thickness="0.65"/></Ellipse><Ellipse x="5.7" y="5.7" width="4.6" height="4.6"><Fill color="[CONFIGURATION.accent.0]"/></Ellipse></PartDraw>')
    options=''.join(f'<ColorOption id="{i}" displayName="theme_{name}" colors="{color}"/>' for i,(name,color) in enumerate(THEMES.items()))
    xml=f'<WatchFace width="480" height="480"><Metadata key="CLOCK_TYPE" value="ANALOG"/><Metadata key="PREVIEW_TIME" value="10:09:42"/><UserConfigurations><ColorConfiguration id="accent" displayName="theme_label" defaultValue="0">{options}</ColorConfiguration></UserConfigurations><Scene backgroundColor="#000000">{"".join(layers)}</Scene></WatchFace>'
    tree=etree.fromstring(xml.encode());(RES/'raw/watchface.xml').write_bytes(etree.tostring(tree,pretty_print=True,xml_declaration=True,encoding='utf-8'))
    (ROOT/'src/AndroidManifest.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.sozer.meridian02" android:versionCode="1" android:versionName="2.0">
  <uses-sdk android:minSdkVersion="34" android:targetSdkVersion="36"/>
  <uses-feature android:name="android.hardware.type.watch" android:required="true"/>
  <application android:label="@string/watch_face_name" android:hasCode="false" android:allowBackup="false" android:icon="@drawable/preview">
    <meta-data android:name="com.google.android.wearable.standalone" android:value="true"/>
    <property android:name="com.google.wear.watchface.format.version" android:value="2"/>
  </application>
</manifest>
''')
    (RES/'xml/watch_face_info.xml').write_text('<WatchFaceInfo><Preview value="@drawable/preview"/><Editable value="true"/></WatchFaceInfo>')
    (RES/'values/strings.xml').write_text('''<resources><string name="watch_face_name">Meridian 02</string><string name="theme_label">Vurgu rengi</string><string name="theme_buz">Buz</string><string name="theme_sampanya">Şampanya</string><string name="theme_platin">Platin</string></resources>''')
    for weight in ['Medium','SemiBold']:shutil.copyfile(FONTS/f'Barlow-{weight}.ttf',RES/f'font/barlow_{weight.lower()}.ttf')


def main():
    base().save(RES/'drawable-nodpi/dial.png');base(True).save(RES/'drawable-nodpi/dial_ambient.png')
    accent().save(RES/'drawable-nodpi/accent.png')
    for kind in HAND_DIMS:
        hand(kind).save(RES/f'drawable-nodpi/{kind}.png')
        if kind!='second':hand(kind,True).save(RES/f'drawable-nodpi/{kind}_ambient.png')
    for theme in THEMES:render(theme).save(PRE/f'meridian-02-{theme}.png')
    render(ambient=True).save(PRE/'meridian-02-aod.png')
    render().save(RES/'drawable-nodpi/preview.png',1)
    times=[(0,0),(3,15),(6,30),(9,45),(12,30),(18,45)]
    board=Image.new('RGB',(1440,1000),'#10181B')
    for i,(hh,mm) in enumerate(times):
        shot=render(hour=hh,minute=mm,second=30).image.resize((480,480),Image.Resampling.LANCZOS)
        board.paste(shot,(i%3*480,i//3*500))
    board.save(PRE/'layout-check.png')
    write_wff()
    (ROOT/'docs/geometry.json').write_text(json.dumps({'center':[CX,CY],'hand_radius_bound':MAX_HAND_RADIUS,'information_areas':AREAS},indent=2))
    print('Generated Meridian 02 assets, WFF and previews.')


if __name__=='__main__':main()
