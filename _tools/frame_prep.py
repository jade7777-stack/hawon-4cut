import sys, json
from PIL import Image, ImageFilter
import numpy as np
def segs(v, minlen):
    out=[];start=None
    for i,x in enumerate(list(v)+[False]):
        if x and start is None: start=i
        if not x and start is not None:
            if i-start>=minlen: out.append((start,i))
            start=None
    return out
def blobs(mask, minlen, fill_lo):
    res=[]
    for c0,c1 in segs(mask.any(0), minlen):
        sub=mask[:,c0:c1]
        for r0,r1 in segs(sub.mean(1)>0.3, minlen):
            m=mask[r0:r1,c0:c1]
            cols=np.where(m.mean(0)>0.3)[0]; 
            if not len(cols): continue
            x0,x1=c0+cols[0],c0+cols[-1]+1
            m2=mask[r0:r1,x0:x1]
            if m2.mean()>=fill_lo: res.append(dict(x=int(x0),y=int(r0),w=int(x1-x0),h=int(r1-r0),fill=float(m2.mean())))
    return res
src,out,logo_p=sys.argv[1:4]
im=Image.open(src).convert('RGBA'); a=np.array(im)
r,g,b=[a[...,i].astype(int) for i in range(3)]
green=(g>170)&(g-r>90)&(g-b>90)
slots=[s for s in blobs(green,60,0.8)]
slots.sort(key=lambda s:(round(s['y']/60),s['x']))
m=Image.fromarray((green*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
alpha=255-np.array(m); a[...,3]=np.minimum(a[...,3],alpha)
spill=(alpha<255)&(a[...,1].astype(int)>np.maximum(a[...,0],a[...,2]).astype(int)+30)
a[...,1][spill]=np.maximum(a[...,0],a[...,2])[spill]
res=Image.fromarray(a)
white=((r>246)&(g>246)&(b>246)).astype('uint8')*255
H=im.height; white[:int(H*0.45)]=0
sm=Image.fromarray(white).resize((im.width//4,im.height//4)).point(lambda v:255 if v>200 else 0).filter(ImageFilter.MinFilter(13))
smn=np.array(sm)>0
def run(v,i):
    a=i
    while a>0 and v[a-1]: a-=1
    b=i
    while b<len(v)-1 and v[b+1]: b+=1
    return a,b+1
circles=[]
for _ in range(4):
    if smn.sum()<30: break
    ys,xs=np.where(smn)
    # 남은 흰 영역 중 가장 위쪽-왼쪽 덩어리의 중심 찾기
    cx=int(np.median(xs[xs<xs.min()+40])) if len(xs) else 0
    colv=smn[:,cx]; cy=int(np.where(colv)[0].mean())
    y0,y1=run(colv,cy); x0,x1=run(smn[(y0+y1)//2,:],cx)
    cx=(x0+x1)//2; y0,y1=run(smn[:,cx],(y0+y1)//2)
    smn[max(0,y0-2):y1+2,max(0,x0-2):x1+2]=False
    if (x1-x0)<8 or (y1-y0)<8 or abs((x1-x0)-(y1-y0))>6: continue
    pad=6*4
    circles.append(dict(x=x0*4-pad,y=y0*4-pad,w=(x1-x0)*4+2*pad,h=(y1-y0)*4+2*pad))
circle=circles
for circle in circles:
    if logo_p=='-': break
    lg=Image.open(logo_p).convert('RGBA'); lg=lg.crop(lg.getbbox())
    d=min(circle['w'],circle['h']); s=d*0.86/max(lg.size)
    lg=lg.resize((round(lg.width*s),round(lg.height*s)),Image.LANCZOS)
    res.alpha_composite(lg,(circle['x']+(circle['w']-lg.width)//2,circle['y']+(circle['h']-lg.height)//2))
res.save(out)
for s in slots: s.pop('fill')
print(json.dumps(dict(w=im.width,h=im.height,slots=slots,circles=circles)))
