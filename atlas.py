"""Offline SE Queensland map, 0.2 degree cells only."""
from pathlib import Path
from PIL import Image, ImageDraw
import math
import time

def cell(packet):
    lon, lat = packet.get("longitude"), packet.get("latitude")
    if isinstance(lon,(int,float)) and isinstance(lat,(int,float)):
        if 151 <= lon < 154.6 and -29.8 < lat <= -25.8:
            return f"{math.floor(lon*5)-755},{-129-math.ceil(lat*5)}"


def draw(folder, cells):
    im = Image.open(Path(__file__).with_name("seq.png")).convert("RGB")
    p = ImageDraw.Draw(im,"RGBA")
    for x in range(0,720,40):
        p.line((x,0,x,900),(225,255,255,18))
    for y in range(0,900,45):
        p.line((0,y,720,y),(225,255,255,18))
    for key in cells:
        i,j = map(int,key.split(","))
        x,y = i*40,j*45
        p.rectangle((x,y,x+39,y+44),(255,123,45,145),outline="#ffaf54",width=2)
    for name,x,y in [("Gympie",152.66,-26.19),("Noosa",153.09,-26.39),
                     ("Brisbane",153.03,-27.47),("Toowoomba",151.95,-27.56),
                     ("Gold Coast",153.43,-28.0),("Byron Bay",153.62,-28.65),
                     ("Warwick",152.03,-28.22),("Grafton",152.94,-29.69)]:
        x,y = (x-151)*200,(-25.8-y)*225
        p.ellipse((x-4,y-4,x+4,y+4),"white")
        p.text((x+10,y-12),name,font_size=21,stroke_width=2,stroke_fill="#111b20")
    out=Image.new("RGB",(720,1070),"#101819")
    out.paste(im,(0,86))
    p=ImageDraw.Draw(out)
    p.text((22,12),"LAST HUMAN   /   APRS",font_size=30,fill="#ff883d")
    p.text((22,51),time.strftime("%d %b %H:%M UTC",time.gmtime())+"    -    Last 60 minutes",font_size=20)
    p.rectangle((22,1006,42,1026),fill="#ff883d")
    p.text((54,1002),f"Active areas: {len(cells)}   /   ~20 km grid   /   Relays possible",font_size=21)
    p.text((22,1038),"Natural Earth   /   Reported positions, not receiver range",font_size=17)
    tmp=folder/"map.tmp"
    out.save(tmp,"WEBP",quality=85)
    tmp.replace(folder/"map.webp")
