"""Run with Python 3, NumPy and Pillow to regenerate the looping artwork."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from moon import COUNT
rng=np.random.default_rng(417)
W,H,B=704,256,154
N=32
y,x=np.mgrid[:B,:W]
X=x-W/2
r=np.hypot(X,y-76)
def rgb(a):
    return Image.fromarray(np.uint8(np.clip(a,0,255)))
def ramp(z, stops, colors):
    return np.stack([np.interp(z,stops,c) for c in zip(*colors)],-1)
sky=ramp(y,[0,57,96,118,134,146,153],[(2,6,27),(8,23,66),(24,68,134),(67,117,177),(157,142,191),(253,162,159),(255,211,161)])
sky*=(1-(.36-.29*(y/B)**2)*(X/352)**2)[...,None]
def field(w,h):
    return np.asarray(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((W,B),Image.Resampling.BICUBIC))
dust=sum(field(10*i,3*i)/i**.45 for i in (1,2,4,8,16,32))
sky+=np.exp(-((y-78+.36*X+8*dust)/31)**2)[...,None]*np.maximum(.55+dust[...,None]*.32,0)*[16,18,40]
sky+=rng.normal(0,.7,(B,W,1))
for _ in range(1260):
    u,v=rng.integers(W),rng.integers(135)
    sky[v,u]+=rng.power(.54)*np.array([155,190,204])*(1-v/180)
clouds=field(11,39)+.6*field(33,60)+.35*field(80,94)
density=clouds+abs(X)/330-((y-120)/18)**2
for thresh,col in [(1.22,[126,119,176]),(1.45,[68,79,148]),(2.05,[42,56,121])]:
    mask=(density>thresh)&(y<144)
    sky[mask]=np.array(col)+np.maximum(0,y[mask,None]-113)*[4.5,2,1.5]
stars=[(70,47),(177,81),(219,21),(482,59),(611,32),(543,96),(126,25),(397,15)]
crater=field(75,19)+.5*field(190,52)+.3*field(380,115)
rock=1-.12*(crater>.25)-.1*(crater>1.14)-.05*(crater>1.8)
for _ in range(38):
    rr=np.hypot(X-rng.integers(-36,37),y-76-rng.integers(-35,36))
    rad=rng.choice([1,1,2,3,4,6])
    rock[rr<=rad]*=.89
    rock[(rr>rad)&(rr<=rad+.7)]*=1.05
v,u=np.mgrid[:H-B,:W]
depth=v/(H-B)
u=u-W/2
base=ramp(depth,[0,.035,.12,.29,.48,.74,1],[(16,56,100),(23,70,119),(16,103,143),(3,119,143),(1,99,118),(2,60,84),(2,24,51)])
base*=(1-.31*(u/352)**2)[...,None]
def waves(t):
    q=76*np.log(1+v/8)
    s=u/(1+v*.032)
    a=np.sin(q*.71+1.65*np.sin(.124*s+q*.03+t)-2*t)
    b=np.sin(q*1.19+.16*s-3*t+1.4*np.cos(.18*s-q*.21+t))
    c=np.sin(q*.33-s*.095-t+np.sin(s*.16+t))
    rough=.46*a+.32*b+.22*c+.14*np.cos(s*.5+q*.4-t)
    ocean=base*(.47+.34*(rough>-.38)+.29*(rough>-.04)+.24*(rough>.24))[...,None]
    ocean+=((rough>.52)*(.78-.29*depth))[...,None]*[33,79,62]
    ocean+=((rough>.81)*(.95-.55*depth))[...,None]*[58,62,56]
    dusk=np.exp(-depth*9)*(.18+.35*(rough>.04)+.43*(rough>.34))
    ocean+=dusk[...,None]*[226,92,73]
    shine=np.exp(-(u/(24+57*depth+10*c))**2)
    glint=shine*(.08+.24*(rough>-.15)+.52*(rough>.18)+.63*(rough>.43))
    return ocean,glint[...,None]*(1-.45*depth[...,None])*[203,222,225]
water=[waves(t*2*np.pi/N) for t in range(N)]
def scene(i):
    angle=2*np.pi*i/COUNT
    k=(1-np.cos(angle))/2
    sky2=sky.copy()
    sky2+=(np.exp(-r/52)*.58+np.exp(-abs(r-38)/11)*.32)[...,None]*[51,144,213]*(.25+k)
    z=np.sqrt(np.maximum(0,1-(r/38)**2))
    lit=np.sin(angle)*X/38-np.cos(angle)*z>0
    light=rock[...,None]*[222,246,255]+z[...,None]*[22,17,12]
    shadow=rock[...,None]*[13,29,65]+(r/38)[...,None]**4*[7,17,28]
    disk=np.where(lit[...,None],light,shadow)
    disk[r>37.2]+=[22,42,53]
    sky2[r<=38]=disk[r<=38]
    frames=[]
    for n,(sea,reflection) in enumerate(water):
        frame=rgb(np.vstack([sky2,sea+reflection*(.045+1.16*k**.68)]))
        draw=ImageDraw.Draw(frame)
        for j,(xx,yy) in enumerate(stars):
            f=.5+.5*np.cos(2*np.pi*n/N+j*7.6)
            col=tuple(int(i*(.2+.75*f)) for i in (150,211,255))
            size=1+int(f>.72)
            draw.line((xx-size,yy,xx+size,yy),col)
            draw.line((xx,yy-size,xx,yy+size),col)
            draw.point((xx,yy),(193,226,255))
        frames.append(frame)
    palette=frames[0].quantize(192)
    images=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    images[0].save(f'waves/{i:02}.gif',save_all=True,append_images=images[1:],duration=110,loop=0,optimize=False)
if __name__=='__main__':
    Path("waves").mkdir(exist_ok=True)
    for i in (map(int,sys.argv[1:]) if sys.argv[1:] else range(COUNT)):
        scene(i)
