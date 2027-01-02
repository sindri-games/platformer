import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, sys.path[0]); from areas import A, WAYS
W,H=3200,1800; ROOT=sys.path[0]+"/../.."; T=ROOT+"/assets/textures/"
rng=np.random.default_rng(4)
def noise(w,h,step):
    a=Image.fromarray((rng.random((h//step+2,w//step+2))*255).astype('uint8')).resize((w,h),3); return np.asarray(a,float)/255-.5
def rough(mask,amount,step):
    m=np.asarray(mask); y,x=np.mgrid[0:H,0:W]
    dx=noise(W,H,step)*amount+noise(W,H,step//3)*amount*.5; dy=noise(W,H,step)*amount+noise(W,H,step//3)*amount*.5
    return Image.fromarray(m[np.clip(y+dy,0,H-1).astype(int),np.clip(x+dx,0,W-1).astype(int)])
# night, and the land under it
y=np.linspace(0,1,H)[:,None,None]
top,mid=np.array([14,16,44]),np.array([58,62,112])
sky=top+(mid-top)*np.clip(y/.34,0,1)**1.4
img=np.broadcast_to(sky,(H,W,3)).copy()
stars=rng.random((H,W))>.99955; stars[620:]=0
img[stars]=[200,210,245]
img=Image.fromarray(img.astype('uint8'))
d=ImageDraw.Draw(img)
def ridge(points,colour,r):
    m=Image.new("L",(W,H)); ImageDraw.Draw(m).polygon([*points,(W,H),(0,H)],fill=255)
    img.paste(Image.new("RGB",(W,H),colour),(0,0),rough(m,r,60))
ridge([(0,560),(300,470),(520,520),(800,430),(1100,500),(1500,400),(1900,500),(2300,380),(2650,330),(2850,200),(3000,60),(3110,40),(3200,150)],(44,48,92),40)
ridge([(0,1290),(60,1290),(400,1290),(400,1000),(450,700),(480,610),(520,600),(1000,610),(1500,620),(1880,625),(2240,590),(2450,600),(2580,610),(2830,610),(2960,560),(2960,380),(2985,240),(2950,100),(3000,60),(3110,70),(3170,240),(3200,400)],(9,10,26),26)
base=np.asarray(img).astype(float)
depth=np.clip((np.arange(H)-600)/1100,0,1)[:,None,None]
land=np.asarray(img)[:,:,0]<12
base[land]*=1
tex=noise(W,H,40)*8+noise(W,H,9)*5
base+= (tex*land)[:,:,None]*np.array([.7,.75,1.2])
img=Image.fromarray(np.clip(base,0,255).astype('uint8'))
def art(name,w,h,sky_):
    """The game's own background, as tall as the place."""
    k=max(h/330,.42)
    hh=int(h/k)+1; ww=int(w/k)+1
    s=Image.open(T+f"{name}-sky.png").convert("RGBA"); out=s.resize((ww,hh))
    for part in("far","mid","near"):
        i=Image.open(T+f"{name}-{part}.png").convert("RGBA")
        off=0
        lay=Image.new("RGBA",(ww,hh))
        for x in range(0,ww,i.width): lay.paste(i,(x-90,hh-i.height+ (60 if part=="near" else 20)))
        out=Image.alpha_composite(out,lay)
    return out.resize((w,h),1).convert("RGB")
COL={}
for key,(name,a,tint,planned,sky_,boxes) in A.items():
    m=Image.new("L",(W,H)); dd=ImageDraw.Draw(m)
    for x,y0,w,h in boxes: dd.rounded_rectangle((x,y0,x+w,y0+h),22,fill=255)
    m=rough(m,26,46).filter(ImageFilter.GaussianBlur(3)).point(lambda v:255 if v>127 else 0)
    x0=min(b[0] for b in boxes)-20; y0=min(b[1] for b in boxes)-20; x1=max(b[0]+b[2] for b in boxes)+20; y1=max(b[1]+b[3] for b in boxes)+20
    x0,y0=max(x0,0),max(y0,0)
    p=np.asarray(art(a,x1-x0,y1-y0,sky_)).astype(float)
    mean=p.reshape(-1,3).mean(0); lum=max(mean.mean(),12)
    p=p*(82/lum)*np.array(tint)
    yy=np.linspace(0,1,p.shape[0])[:,None,None]
    p=p*(1.25-.6*yy)
    if planned: p=p*.62+18
    pic=Image.new("RGB",(W,H)); pic.paste(Image.fromarray(np.clip(p,0,255).astype('uint8')),(x0,y0))
    c=mean/mean.max()*np.array(tint); c=np.clip(c/c.max(),0,1); c=c*.75+.25; c=tuple(int(v*235) for v in c); COL[key]=c
    glow=m.filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.30))
    img.paste(Image.new("RGB",(W,H),tuple(int(v*.6) for v in c)),(0,0),glow)
    big=m.filter(ImageFilter.MaxFilter(9)); 
    img.paste(Image.new("RGB",(W,H),(5,5,14)),(0,0),m.filter(ImageFilter.MaxFilter(15)))
    line=big
    if planned:  # a broken line
        yy,xx=np.mgrid[0:H,0:W]; dash=((xx+yy)//16%2*255).astype('uint8'); line=ImageChops.multiply(big,Image.fromarray(dash))
    img.paste(Image.new("RGB",(W,H),c),(0,0),line)
    img.paste(pic,(0,0),m)
    sh=ImageChops.subtract(m,m.filter(ImageFilter.GaussianBlur(14))).point(lambda v:int(v*.9))
    img.paste(Image.new("RGB",(W,H),(4,5,16)),(0,0),ImageChops.multiply(sh,m))
d=ImageDraw.Draw(img)
for a,b,w in WAYS:
    m=Image.new("L",(W,H)); ImageDraw.Draw(m).line([a,b],fill=255,width=w)
    m=rough(m,12,30); img.paste(Image.new("RGB",(W,H),(30,36,66)),(0,0),m)
# the bridge that broke, and a rope that did not
bd=ImageDraw.Draw(img)
for x0,x1,s_ in ((845,900,1),(998,1050,-1)):
    for x in range(x0,x1,9): bd.rectangle((x,602,x+6,608),fill=(120,104,112))
    bd.line((x0,584,x1,588 if s_>0 else 584),fill=(150,140,160),width=2)
# water: the lake, what drips from it, the fall by the mill, the sea
o=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(o)
for i in range(46):
    x=1915+rng.random()*300; y0=745; l=rng.random()*470+60; od.line((x,y0,x,y0+l),fill=(150,220,245,int(40+rng.random()*80)),width=int(1+rng.random()*3))
for i in range(12): x=2222+i*2.4; od.line((x,560,x-3,612),fill=(170,215,250,150),width=2)
od.rectangle((60,1372,372,1400),fill=(30,70,110,140))
for x in (2000,2090,2170,2040): od.polygon([(x-7,745),(x+7,745),(x+60,1290),(x-50,1290)],fill=(255,214,140,13))
for x in (950,): od.polygon([(x-16,610),(x+16,610),(x+44,1060),(x-44,1060)],fill=(190,205,255,26))
o=o.filter(ImageFilter.GaussianBlur(1)); img=Image.alpha_composite(img.convert("RGBA"),o)
img=img.convert("RGB")
# Beside it first: one that is stopped half way must not leave an empty picture on the website.
import os; OUT=ROOT+"/site/map/map.webp"; img.save(OUT+".new","WEBP",quality=84,method=5); os.replace(OUT+".new",OUT)
import json; json.dump(COL,open(sys.path[0]+"/col.json","w"))
