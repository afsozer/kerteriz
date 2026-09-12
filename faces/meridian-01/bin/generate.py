#!/usr/bin/env python3
"""Generate the original Meridian 01 assets, WFF source and honest design previews.

Asset geometry is in the Watch6 Classic's native 480-pixel coordinate space.
PNG assets are supersampled; live text stays native WFF text on the watch.
"""
from pathlib import Path
from math import sin, cos, radians
from xml.sax.saxutils import escape
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / 'src/res'
PREVIEW = ROOT / 'preview'
FONTS = ROOT / 'assets/fonts'
S = 4
INK = '#E5E8E7'
MUTED = '#949FA2'
THEMES = {'buz': '#9ACDCA', 'kum': '#CFB78D', 'bakir': '#D99A84'}


def font(size, weight='Medium', scale=S):
    return ImageFont.truetype(str(FONTS / f'Barlow-{weight}.ttf'), round(size * scale))


class Canvas:
    def __init__(self, width=480, height=480, background=None):
        self.image = Image.new('RGBA', (width * S, height * S), background or (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.image)

    def line(self, points, fill, width=1):
        self.d.line([(round(x*S), round(y*S)) for x,y in points], fill=fill, width=max(1,round(width*S)))

    def poly(self, points, fill):
        self.d.polygon([(round(x*S),round(y*S)) for x,y in points], fill=fill)

    def circle(self, cx, cy, radius, fill=None, outline=None, width=1):
        self.d.ellipse(tuple(round(v*S) for v in [cx-radius,cy-radius,cx+radius,cy+radius]), fill=fill, outline=outline, width=max(1,round(width*S)))

    def text(self, x, y, text, size, fill, weight='Medium', tracking=0):
        f=font(size,weight)
        widths=[self.d.textlength(c,font=f) for c in text]
        left=x*S-(sum(widths)+tracking*S*(len(text)-1))/2
        for char,w in zip(text,widths):
            self.d.text((round(left),round(y*S)),char,font=f,fill=fill,anchor='lm')
            left+=w+tracking*S

    def export(self, path, scale=2):
        self.image.resize((self.image.width//S*scale,self.image.height//S*scale),Image.Resampling.LANCZOS).save(path)


def polar(radius, angle):
    return (240+radius*sin(radians(angle)),240-radius*cos(radians(angle)))


def radial_bar(angle, inner, outer, width, color, canvas):
    a=radians(angle)
    def p(r,w): return (240+r*sin(a)+w*cos(a),240-r*cos(a)+w*sin(a))
    canvas.poly([p(inner,-width/2),p(outer,-width/2),p(outer,width/2),p(inner,width/2)],color)


def dial(ambient=False):
    c=Canvas()
    if not ambient:
        c.circle(240,240,232,fill='#090D0F')
        c.circle(240,240,208,fill='#000000',outline='#20282B',width=.8)
        c.circle(240,240,232,outline='#293135',width=.7)
        for n in range(60):
            a=n*6
            if n%5:
                radial_bar(a,216,221,.9,'#647075',c)
        for n in range(12):
            a=n*30
            x,y=polar(223,a)
            if n%3:
                c.text(x,y,f'{n*5:02}',11.5,'#9CA8AC','Regular',.3)
            else:
                radial_bar(a,217,224,1.6,'#A8B6B9',c)
    for n in range(12):
        a=n*30
        if n==0:
            # Double baton at twelve, with a separate theme-colored inset.
            for offset in [-4,4]:
                c.poly([(240+offset-1.8,43),(240+offset+1.8,43),(240+offset+1.8,66),(240+offset-1.8,66)],'#879496' if ambient else '#E9EEEE')
        else:
            w=4.2 if n%3==0 else 3
            radial_bar(a,175 if n%3==0 else 181,197,w,'#6E7C7D' if ambient else '#DAE2E3',c)
            if not ambient:radial_bar(a,175 if n%3==0 else 181,197,.8,'#FFFFFF',c)
    if not ambient:
        c.text(240,108,'MERIDIAN',15.5,'#CCD6D7',tracking=3.1)
        c.text(240,130,'01',11,'#7B898D',tracking=2)
        # Small datum lines establish a quiet, precise three-column structure.
        c.line([(124,313),(155,313)],'#2B3639',.8)
        c.line([(325,313),(356,313)],'#2B3639',.8)
        c.text(140,332,'HAVA',11.5,'#879598',tracking=1.8)
        c.text(340,332,'PİL',11.5,'#879598',tracking=1.8)
        c.text(240,400,'LOCAL TIME',10.5,'#68777B',tracking=1.7)
    return c


def accents():
    c=Canvas()
    c.line([(240,43),(240,63)],'#FFFFFF',1.2)
    c.circle(240,83,1.8,fill='#FFFFFF')
    return c


def hand(kind):
    dimensions={'hour':(24,155,127),'minute':(20,201,175),'second':(16,232,192)}
    w,h,pivot=dimensions[kind]
    c=Canvas(w,h)
    x=w/2
    if kind=='second':
        c.line([(x,1),(x,pivot+36)],'#FFFFFF',1.5)
        c.circle(x,pivot+29,4.2,fill='#FFFFFF')
        c.circle(x,pivot+29,2.3,fill='#000000')
    else:
        half=5.6 if kind=='hour' else 3.8
        points=[(x,1),(x+half,14),(x+half,pivot-10),(x+3,pivot+20),(x-3,pivot+20),(x-half,pivot-10),(x-half,14)]
        c.poly([(px+1,py+1) for px,py in points],'#030608')
        c.poly(points,'#F0F4F3')
        c.poly([(x,1),(x, pivot+20),(x-3,pivot+20),(x-half,pivot-10),(x-half,14)],'#9AA8AD')
        # Central graphite groove makes the polished facets distinct at native scale.
        c.line([(x,22),(x,pivot-27)],'#D6E2E4',1)
    return c,dimensions[kind]


def tint(image,color):
    result=Image.new('RGBA',image.size,color)
    result.putalpha(image.getchannel('A'))
    return result


def render(theme='buz', ambient=False, hour=10, minute=9, second=38, battery=76, weather=26, date='11 Eyl · Cum'):
    c=Canvas(background='#000000')
    c.image.alpha_composite(dial(ambient).image)
    if not ambient:c.image.alpha_composite(tint(accents().image,THEMES[theme]))
    c.d=ImageDraw.Draw(c.image)
    c.text(240,159,date,20, '#667476' if ambient else '#AEBABB',tracking=.15)
    if not ambient:
        c.text(140,292,'—' if weather is None else f'{weather}°',28,INK)
        c.text(340,292,f'{battery}%',26,INK)
    c.text(240,369,f'{hour:02}:{minute:02}',40,'#768888' if ambient else '#DCE7E6',weight='Medium',tracking=.7)
    angles={'hour':(hour%12)*30+minute*.5+second/120,'minute':minute*6+second*.1,'second':second*6}
    for kind in ['hour','minute','second']:
        if ambient and kind=='second':continue
        src,(w,h,pivot)=hand(kind)
        layer=Canvas()
        img=src.image
        if kind=='second':img=tint(img,THEMES[theme])
        if ambient:img=tint(img,'#A1ADAD')
        layer.image.alpha_composite(img,(int((240-w/2)*S),int((240-pivot)*S)))
        rot=layer.image.rotate(-angles[kind],resample=Image.Resampling.BICUBIC,center=(240*S,240*S))
        c.image.alpha_composite(rot)
    c.d=ImageDraw.Draw(c.image)
    c.circle(240,240,8,fill='#1B2529',outline='#89999C',width=.8)
    c.circle(240,240,3,fill='#7B9394' if ambient else THEMES[theme])
    return c


def text_part(x,y,w,h,size,color,content,ambient=None,weight='medium',spacing=0):
    variant='' if ambient is None else f'<Variant mode="AMBIENT" target="alpha" value="{ambient}"/>'
    return f'<PartText x="{x}" y="{y}" width="{w}" height="{h}">{variant}<Text align="CENTER"><Font family="barlow_{weight}" size="{size}" color="{color}" letterSpacing="{spacing}">{content}</Font></Text></PartText>'


def write_source():
    def image_part(resource,ambient_alpha=None,alpha=None,tint_color=None):
        attrs=f' alpha="{alpha}"' if alpha is not None else ''
        attrs+=f' tintColor="{tint_color}"' if tint_color else ''
        var=f'<Variant mode="AMBIENT" target="alpha" value="{ambient_alpha}"/>' if ambient_alpha is not None else ''
        return f'<PartImage x="0" y="0" width="480" height="480"{attrs}>{var}<Image resource="{resource}"/></PartImage>'
    scene=[image_part('dial',0),image_part('dial_ambient',255,0),image_part('accent',0,tint_color='[CONFIGURATION.accent.0]')]
    scene.append(text_part(100,143,280,32,20,'#AEBABB','<Template>%d %s · %s<Parameter expression="[DAY]"/><Parameter expression="[MONTH_S]"/><Parameter expression="[DAY_OF_WEEK_S]"/></Template>',140,spacing=.01))
    scene.append('<Group name="live_information" x="0" y="0" width="480" height="480"><Variant mode="AMBIENT" target="alpha" value="0"/>')
    scene.append('<Condition><Expressions><Expression name="weather_valid">[WEATHER.IS_AVAILABLE] &amp;&amp; ![WEATHER.IS_ERROR]</Expression></Expressions><Compare expression="weather_valid">')
    scene.append(text_part(91,272,98,40,28,INK,'<Template>%d°<Parameter expression="round([WEATHER.TEMPERATURE])"/></Template>'))
    scene.append('</Compare><Default>'+text_part(91,272,98,40,28,MUTED,'—')+'</Default></Condition>')
    scene.append(text_part(286,272,108,40,26,INK,'<Template>%d%%<Parameter expression="[BATTERY_PERCENT]"/></Template>'))
    scene.append('</Group>')
    scene.append(text_part(130,341,220,56,40,'#DCE7E6','<Template>%s:%s<Parameter expression="[HOUR_0_23_Z]"/><Parameter expression="[MINUTE_Z]"/></Template>',135,spacing=.018))
    scene.append('<AnalogClock x="0" y="0" width="480" height="480">')
    for kind in ['hour','minute','second']:
        _,(w,h,pivot)=hand(kind)
        attrs=f' tintColor="[CONFIGURATION.accent.0]"' if kind=='second' else ''
        tag=kind.title()+'Hand'
        variant='<Variant mode="AMBIENT" target="alpha" value="0"/>' if kind=='second' else '<Variant mode="AMBIENT" target="tintColor" value="#A1ADAD"/>'
        sweep='<Sweep frequency="5"/>' if kind=='second' else ''
        scene.append(f'<{tag} resource="{kind}" x="{int(240-w/2)}" y="{240-pivot}" width="{w}" height="{h}" pivotX="0.5" pivotY="{pivot/h:.12f}"{attrs}>{variant}{sweep}</{tag}>')
    scene.append('</AnalogClock>')
    scene.append('<PartDraw x="230" y="230" width="20" height="20"><Ellipse x="2" y="2" width="16" height="16"><Fill color="#1B2529"/><Stroke color="#89999C" thickness="0.8"/></Ellipse><Ellipse x="7" y="7" width="6" height="6"><Fill color="[CONFIGURATION.accent.0]"/></Ellipse></PartDraw>')
    options=''.join(f'<ColorOption id="{i}" displayName="theme_{key}" colors="{value}"/>' for i,(key,value) in enumerate(THEMES.items()))
    source=f'''<?xml version="1.0" encoding="utf-8"?>
<WatchFace width="480" height="480">
  <Metadata key="CLOCK_TYPE" value="ANALOG"/>
  <Metadata key="PREVIEW_TIME" value="10:09:38"/>
  <UserConfigurations><ColorConfiguration id="accent" displayName="theme_label" defaultValue="0">{options}</ColorConfiguration></UserConfigurations>
  <Scene backgroundColor="#000000">{''.join(scene)}</Scene>
</WatchFace>'''
    from lxml import etree
    tree=etree.fromstring(source.encode())
    (RES/'raw/watchface.xml').write_bytes(etree.tostring(tree,pretty_print=True,xml_declaration=True,encoding='utf-8'))
    (ROOT/'src/AndroidManifest.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.sozer.meridian01" android:versionCode="1" android:versionName="1.0">
  <uses-sdk android:minSdkVersion="34" android:targetSdkVersion="36"/>
  <uses-feature android:name="android.hardware.type.watch" android:required="true"/>
  <application android:label="@string/watch_face_name" android:hasCode="false" android:allowBackup="false" android:icon="@drawable/preview">
    <meta-data android:name="com.google.android.wearable.standalone" android:value="true"/>
    <property android:name="com.google.wear.watchface.format.version" android:value="2"/>
  </application>
</manifest>
''')
    (RES/'xml/watch_face_info.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<WatchFaceInfo><Preview value="@drawable/preview"/><Editable value="true"/></WatchFaceInfo>
''')
    (RES/'values/strings.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<resources><string name="watch_face_name">Meridian 01</string><string name="theme_label">Vurgu rengi</string><string name="theme_buz">Buz</string><string name="theme_kum">Kum</string><string name="theme_bakir">Bakır</string></resources>
''')
    for weight in ['Medium','Regular']:
        shutil.copyfile(FONTS/f'Barlow-{weight}.ttf',RES/'font'/f'barlow_{weight.lower()}.ttf')


def main():
    for p in [RES/'drawable-nodpi',PREVIEW]:p.mkdir(parents=True,exist_ok=True)
    dial().export(RES/'drawable-nodpi/dial.png')
    dial(True).export(RES/'drawable-nodpi/dial_ambient.png')
    accents().export(RES/'drawable-nodpi/accent.png')
    for kind in ['hour','minute','second']:hand(kind)[0].export(RES/f'drawable-nodpi/{kind}.png')
    for theme in THEMES:render(theme).export(PREVIEW/f'meridian-01-{theme}.png')
    render(ambient=True).export(PREVIEW/'meridian-01-aod.png')
    render().export(RES/'drawable-nodpi/preview.png',1)
    # Three times reveal moving-hand overlaps and legibility, not only a hero pose.
    strip=Image.new('RGB',(1440,530),'#0E1315')
    for i,values in enumerate([(10,9,38),(12,30,0),(6,45,15)]):
        img=render(hour=values[0],minute=values[1],second=values[2]).image.resize((480,480),Image.Resampling.LANCZOS)
        strip.paste(img,(i*480,0))
    ImageDraw.Draw(strip).text((720,508),'YERLEŞİM KONTROLÜ · ÖRNEK VERİ',font=font(14,scale=1),fill='#95A7AA',anchor='mm')
    strip.save(PREVIEW/'layout-check.png')
    write_source()
    print('Generated WFF, 480px preview, 960px design previews and PNG assets.')


if __name__=='__main__':main()
