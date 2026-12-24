"""Original, anti-aliased weather symbols (PNG generated at native DPI).
No third-party modules or image assets are required.
"""
from functools import lru_cache
import math
import struct
import zlib

PINK = (244, 168, 207)
WHITE = (248, 244, 255)
MUTED = (185, 175, 204)
CARD = (28, 23, 44)
GOLD = (255, 213, 155)
SIDE = 104

def circle(x, y, cx, cy, r):
    return math.hypot(x-cx, y-cy)-r

def segment(x, y, a, b, c, d):
    dx,dy=c-a,d-b
    t=max(0,min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
    return math.hypot(x-a-t*dx,y-b-t*dy)

def capsule(x,y,a,b,c,d,r):
    return segment(x,y,a,b,c,d)-r

def sun(x,y,cx=0,cy=0):
    x,y=x-cx,y-cy
    r=math.hypot(x,y)
    if abs(r-15)<1.15:
        return PINK
    if 19<=r<=26:
        a=round(math.atan2(y,x)/(math.pi/4))*(math.pi/4)
        cs,sn=math.cos(a),math.sin(a)
        if segment(x,y,20*cs,20*sn,25*cs,25*sn)<1.1:
            return PINK

def cloud_distance(x,y):
    return min(circle(x,y,-18,-1,14),circle(x,y,-3,-12,17),
               circle(x,y,14,-9,16),circle(x,y,26,3,13),
               capsule(x,y,-19,4,26,4,13))

def sample(kind,x,y):
    if kind=="sun":
        return sun(x,y)
    if kind=="moon":
        if circle(x,y,0,0,23)<0 and circle(x,y,13,-11,24)>0:
            return PINK
        return None
    base=sun(x,y,19,-25) if kind=="partly" else None
    distance=cloud_distance(x,y)
    if abs(distance)<1.2:
        return WHITE
    if distance<0:
        return CARD
    if kind in ("rain","storm"):
        for i in (-19,0,19):
            if segment(x,y,i,25,i-6,36)<1.4:
                return PINK
    if kind=="storm":
        for a,b,c,d in ((2,18,-5,29),(-5,29,4,29),(4,29,-2,39)):
            if segment(x,y,a,b,c,d)<1.4:
                return GOLD
    if kind=="snow":
        for i in (-18,0,18):
            if circle(x,y,i,30,2.1)<0:
                return PINK
    if kind=="fog":
        for j in (25,32):
            if segment(x,y,-25,j,25,j)<1.1:
                return MUTED
    return base

def chunk(name,data):
    return struct.pack(">I",len(data))+name+data+struct.pack(">I",zlib.crc32(name+data)&0xffffffff)

@lru_cache(maxsize=64)
def make_icon(kind, pixels):
    """Four-by-four subpixel coverage for smooth edges, at target pixel size."""
    pixels=max(1,int(pixels))
    rows=bytearray()
    offsets=(0.125,0.375,0.625,0.875)
    for py in range(pixels):
        rows.append(0)
        for px in range(pixels):
            r=g=b=n=0
            for oy in offsets:
                y=(py+oy)*SIDE/pixels-SIDE/2
                for ox in offsets:
                    x=(px+ox)*SIDE/pixels-SIDE/2
                    color=sample(kind,x,y)
                    if color is not None:
                        r+=color[0];g+=color[1];b+=color[2];n+=1
            rows.extend((r//n,g//n,b//n,round(n*255/16)) if n else (0,0,0,0))
    header=struct.pack(">IIBBBBB",pixels,pixels,8,6,0,0,0)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b"")
