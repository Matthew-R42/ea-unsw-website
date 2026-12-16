# NOTE (16 Dec 2026): sun-body.webp and sun-rays.webp were redrawn afterwards from the output of this script (site yellow, navy
# bulb enlarged and centred, rounder disc, even rays). Running it again would bring back the old lemon and cyan sun.
# Splits the hand-drawn sun (vault EA_sun-transparent.webp) into assets/wie/sun-body.webp + sun-rays.webp.
# Needs Pillow + numpy. Run from a scratch folder, then copy the two WebPs into assets/wie/ and bump their ?v=.
# Usage: python3 sun_layers.py EA_sun-transparent.webp 1.25 12 235 1
#   args: disc scale, gap between disc and rays, minimum ray length, bulb line growth (px each side)
# Rays are lengthened (middle stretched) to the minimum length and re-spaced evenly (360/9 degrees).
import sys, numpy as np
from PIL import Image, ImageFilter
from collections import deque
SCALE=float(sys.argv[2]); GAP=float(sys.argv[3])
im=Image.open(sys.argv[1]).convert('RGBA'); a=np.array(im); H,W=a.shape[:2]
r,g,b,al=[a[...,i].astype(int) for i in range(4)]
yellow=(al>128)&(r>200)&(g>200)&(b<120); op=al>20
def flood(ok,start):
    s=np.zeros_like(ok); q=deque([start]); s[start]=1
    while q:
        y,x=q.popleft()
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and ok[ny,nx] and not s[ny,nx]: s[ny,nx]=1;q.append((ny,nx))
    return s
disc=flood(yellow,(750,1150)); ys,xs=np.nonzero(disc)
cx=(xs.min()+xs.max())/2; cy=(ys.min()+ys.max())/2
body=~flood(~disc,(0,0))
body=np.array(Image.fromarray((body*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(31)))>0
# thicken the bulb drawn inside the disc
GROW=int(sys.argv[5]) if len(sys.argv)>5 else 0
if GROW:
    interior=~flood(~disc,(0,0))
    interior=np.array(Image.fromarray((interior*255).astype(np.uint8)).filter(ImageFilter.MinFilter(41)))>0
    cyan=(al>128)&(b>150)&(r<120)
    bulb=cyan&interior
    col=a[bulb].mean(0).astype(np.uint8); col[3]=255
    grown=np.array(Image.fromarray((bulb*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*GROW+1)))>0
    soft=np.array(Image.fromarray((grown*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(float)/255
    add=grown&~bulb&interior
    for k in range(3):
        ch=a[...,k].astype(float); ch=np.where(add,ch*(1-soft)+col[k]*soft,ch); a[...,k]=ch.astype(np.uint8)
    print('bulb px',bulb.sum(),'added',add.sum(),'colour',col)
Y,X=np.mgrid[0:H,0:W]; D=np.hypot(X-cx,Y-cy)
bodyR=D[body&op].max()
# ray components
rays=op&~body; lab=np.zeros((H,W),int); comps=[]
for y0,x0 in zip(*np.nonzero(rays)):
    if lab[y0,x0]: continue
    c=[(y0,x0)]; lab[y0,x0]=len(comps)+1; i=0
    while i<len(c):
        y,x=c[i]; i+=1
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                ny,nx=y+dy,x+dx
                if 0<=ny<H and 0<=nx<W and rays[ny,nx] and not lab[ny,nx]: lab[ny,nx]=len(comps)+1; c.append((ny,nx))
    comps.append(c)
comps=[np.array(c) for c in comps if len(c)>2000]
rmin=min(np.hypot(c[:,1]-cx,c[:,0]-cy).min() for c in comps)
shift=max(0,bodyR*SCALE+GAP-rmin); print('bodyR',bodyR,'rmin',rmin,'shift',shift,'rays',len(comps))
# body layer, scaled about centre
bl=a.copy(); bl[...,3]=np.where(body&op,bl[...,3],0)
bimg=Image.fromarray(bl).crop((int(cx-bodyR-4),int(cy-bodyR-4),int(cx+bodyR+4),int(cy+bodyR+4)))
bimg=bimg.resize((round(bimg.width*SCALE),)*2,Image.LANCZOS)
outR=int(max(np.hypot(c[:,1]-cx,c[:,0]-cy).max() for c in comps)+shift+6)
S=2*outR; rayc=Image.new('RGBA',(S,S)); bodyc=Image.new('RGBA',(S,S))
bodyc.alpha_composite(bimg,dest=(outR-bimg.width//2,outR-bimg.height//2))
TARGET=float(sys.argv[4]) if len(sys.argv)>4 else 0
angs=[np.degrees(np.arctan2(c[:,0].mean()-cy,c[:,1].mean()-cx)) for c in comps]
order=np.argsort(angs); step=360/len(comps)
srt=np.array(angs)[order]; off=np.mean(srt-step*np.arange(len(comps)))
newang={int(order[i]):off+step*i for i in range(len(comps))}
for ci,c in enumerate(comps):
    y0,x0=c.min(0); y1,x1=c.max(0)
    m=np.zeros((H,W),bool); m[c[:,0],c[:,1]]=1
    rl=a.copy(); rl[...,3]=np.where(m,rl[...,3],0)
    piece=Image.fromarray(rl).crop((x0,y0,x1+1,y1+1))
    my,mx=c.mean(0)
    ang=np.arctan2(my-cy,mx-cx)
    # principal axis length
    P=c[:,::-1]-c[:,::-1].mean(0); ev,evec=np.linalg.eigh(np.cov(P.T)); ax=evec[:,1]
    proj=P@ax; L=proj.max()-proj.min()
    extra=0
    if TARGET and L<TARGET:
        extra=TARGET-L
        deg=np.degrees(np.arctan2(ax[1],ax[0]))
        # piece centre in crop coords
        pc=(mx-x0,my-y0)
        big=Image.new('RGBA',(piece.width*3,piece.height*3)); off=(piece.width,piece.height)
        big.alpha_composite(piece,dest=off)
        rot=big.rotate(deg,resample=Image.BICUBIC,center=(pc[0]+off[0],pc[1]+off[1]))
        bb=rot.getbbox(); rot=rot.crop(bb)
        w=rot.width; l=int(w*0.3); r=int(w*0.7)
        mid=rot.crop((l,0,r,rot.height)).resize((r-l+int(round(extra)),rot.height),Image.BICUBIC)
        new=Image.new('RGBA',(w+int(round(extra)),rot.height))
        new.alpha_composite(rot.crop((0,0,l,rot.height)),dest=(0,0))
        new.alpha_composite(mid,dest=(l,0))
        new.alpha_composite(rot.crop((r,0,w,rot.height)),dest=(l+mid.width,0))
        back=new.rotate(-deg,resample=Image.BICUBIC,expand=True)
        bb=back.getbbox(); back=back.crop(bb)
        # place so its centre sits at the old centre pushed outward by extra/2 (inner end stays put)
        ncx=mx+np.cos(ang)*extra/2; ncy=my+np.sin(ang)*extra/2
        piece=back; x0=ncx-back.width/2; y0=ncy-back.height/2
    else:
        pass
    delta=newang[ci]-np.degrees(ang)
    if 'ncx' not in dir() or extra==0: ncx,ncy=mx,my
    rad=np.hypot(ncx-cx,ncy-cy); na=np.radians(newang[ci])
    rotp=piece.rotate(-delta,resample=Image.BICUBIC,expand=True); rotp=rotp.crop(rotp.getbbox())
    # piece centre offset from its own centre: use bbox centre as approximation of centroid
    pcx,pcy=(x0+piece.width/2,y0+piece.height/2)
    rad=np.hypot(pcx-cx,pcy-cy); pa=np.arctan2(pcy-cy,pcx-cx)+np.radians(delta)
    ncx2=cx+rad*np.cos(pa); ncy2=cy+rad*np.sin(pa)
    piece=rotp; x0=ncx2-rotp.width/2; y0=ncy2-rotp.height/2
    ang=na
    print('ray %4.0f -> %4.0f deg, length %3.0f extra %3.0f'%(angs[ci],newang[ci],L,extra))
    dx=shift*np.cos(ang); dy=shift*np.sin(ang)
    rayc.alpha_composite(piece,dest=(int(round(x0-cx+outR+dx)),int(round(y0-cy+outR+dy))))
for img,n in((bodyc,'sun-body.webp'),(rayc,'sun-rays.webp')):
    img.resize((640,640),Image.LANCZOS).save(n,'WEBP',quality=88,method=6)
both=Image.new('RGBA',(S,S),(4,50,60,255)); both.alpha_composite(rayc.rotate(17)); both.alpha_composite(bodyc)
both.resize((500,500)).save('check.png')
