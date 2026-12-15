"""Trace a finished screen into a chalk line drawing that registers with it exactly."""
import cv2, numpy as np
INK=(0xEC,0xF2,0xEF)  # BGR chalk
STEEL=(0x2C,0x29,0x22)

def noise(shape, scale, rng):
    h,w=shape
    n=rng.random((int(h/scale)+3,int(w/scale)+3)).astype(np.float32)
    return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)

def edges(img, lo=24, hi=60):
    s=cv2.bilateralFilter(img,7,30,7)
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB)
    e=np.zeros(img.shape[:2],np.uint8)
    for c in range(3): e|=cv2.Canny(lab[:,:,c],lo,hi)
    return e

def simplify(e, unit, text_h=20, min_len=14):
    """Small text becomes one drawn stroke; specks go; big shapes and big letters stay."""
    h,w=e.shape; u=unit
    joined=cv2.morphologyEx(e,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(int(7*u),int(2*u)|1)))
    n,lab,st,_=cv2.connectedComponentsWithStats(joined,connectivity=8)
    out=e.copy(); strokes=[]
    for i in range(1,n):
        x,y,ww,hh,a=st[i]
        if hh<=text_h*u and ww>=8*u and a/(ww*hh)>.45 and hh>=5*u:
            out[lab==i]=0; strokes.append((x,y+hh/2,ww,hh))
    n,lab,st,_=cv2.connectedComponentsWithStats(out,connectivity=8)
    keep=np.zeros(n,bool)
    for i in range(1,n):
        keep[i]=max(st[i][2],st[i][3])>=min_len*u
    out=np.where(keep[lab],255,0).astype(np.uint8)
    return out,strokes

def chalk(img, unit=2.0, width=1.15, seed=7, text=True, text_h=20, wobble=.7, lo=24, hi=60, frame_radius=0, min_len=14, extra=None):
    rng=np.random.default_rng(seed); h,w=img.shape[:2]
    e,strokes=simplify(edges(img,lo,hi),unit,text_h,min_len)
    if extra: extra(e)
    if frame_radius is not None:
        m=int(unit*1.6); r=int(frame_radius*unit)
        box=np.zeros_like(e); cv2.rectangle(box,(m+r,m),(w-m-r,h-m),255,-1); cv2.rectangle(box,(m,m+r),(w-m,h-m-r),255,-1)
        for cx in(m+r,w-m-r):
            for cy in(m+r,h-m-r):
                if r: cv2.circle(box,(cx,cy),r,255,-1)
        e|=cv2.morphologyEx(box,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    if text:
        for x,y,ww,hh in strokes:
            xs=np.arange(x+unit*2,x+ww-unit*2,unit*3)
            if len(xs)<2: continue
            ys=y+(rng.random(len(xs))-.5)*unit*1.2
            cv2.polylines(e,[np.stack([xs,ys],1).astype(np.int32)],False,255,1)
    # hand wobble
    dx=(noise((h,w),46*unit,rng)-.5)*2*wobble*unit; dy=(noise((h,w),46*unit,rng)-.5)*2*wobble*unit
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    d=cv2.distanceTransform(255-e,cv2.DIST_L2,5)
    d=cv2.remap(d,X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    dens=cv2.blur((e>0).astype(np.float32),(int(9*unit)|1,int(9*unit)|1))
    r=unit*width*(.62+.7*noise((h,w),22*unit,rng))*np.clip(1.15-dens*2.6,.5,1)
    a=np.clip((r-d)/(unit*.55)+.5,0,1)
    grain=noise((h,w),1.1*unit,rng)*.6+noise((h,w),2.6*unit,rng)*.4
    a*=np.clip((grain-.27)*5,0,1)
    dust=(noise((h,w),1.2*unit,rng)>.93)&(d<unit*5)
    a=np.maximum(a,dust*.35)
    return (a*255).astype(np.uint8)
