"""Draw every picture on the framesmith.dev canvases.

    python3 -m venv .venv && .venv/bin/pip install numpy opencv-python-headless pillow
    .venv/bin/python draw.py            # writes out/*.webp

The finished screens in screens/ are traced into chalk lines, so each drawing
matches its screen exactly. Every random number is seeded: the same inputs give
the same pictures. The eight pages and the steel rule use fonts that ship with macOS.
"""
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from chalk import INK, STEEL, chalk, noise

HERE = Path(__file__).parent
OUT = HERE / 'out'
SAIRA = str(HERE / 'fonts/SairaCondensed-SemiBold.ttf')
HOT = (0x22, 0x5B, 0xFF)   # BGR, like every colour OpenCV touches
DEEP = (0x22, 0x20, 0x1A)


def screen(name):
    return cv2.imread(str(HERE / 'screens' / f'{name}.png'))


t, m, c = screen('framesmith-tandem'), screen('framesmith-marrow'), screen('framesmith-cadence')


def R(img, w):
    return cv2.resize(img, (w, round(img.shape[0] * w / img.shape[1])), interpolation=cv2.INTER_AREA)


def save(name, img):
    if isinstance(img, np.ndarray):
        img = Image.fromarray(img[..., [2, 1, 0, 3]])
    OUT.mkdir(exist_ok=True)
    img.save(OUT / f'{name}.webp', quality=84, alpha_quality=75, method=6)
    print(name, img.size)


# ---- helpers: chalk from guide lines, and a finished screen laid over its drawing
def chalk_from(draw, w, h, unit, seed=1, width=1.15, ink=INK, wobble=.7):
    """draw(e) paints 1px guide lines on an edge map; returns BGRA chalk."""
    e=np.zeros((h,w),np.uint8); draw(e)
    rng=np.random.default_rng(seed)
    dx=(noise((h,w),46*unit,rng)-.5)*2*wobble*unit; dy=(noise((h,w),46*unit,rng)-.5)*2*wobble*unit
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    d=cv2.remap(cv2.distanceTransform(255-e,cv2.DIST_L2,5),X+dx,Y+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r=unit*width*(.62+.7*noise((h,w),22*unit,rng)); a=np.clip((r-d)/(unit*.55)+.5,0,1)
    g=noise((h,w),1.1*unit,rng)*.6+noise((h,w),2.6*unit,rng)*.4; a*=np.clip((g-.27)*5,0,1)
    a=np.maximum(a,((noise((h,w),1.2*unit,rng)>.93)&(d<unit*5))*.35)
    o=np.zeros((h,w,4),np.uint8); o[...,:3]=ink; o[...,3]=(a*255).astype(np.uint8); return o
def blend(b,t):
    b=b.astype(np.float32);t=t.astype(np.float32);k=t[...,3:]/255;al=b[...,3:]/255;na=k+al*(1-k)
    o=np.zeros_like(b);o[...,:3]=np.where(na>0,(t[...,:3]*k+b[...,:3]*al*(1-k))/np.maximum(na,1e-6),0);o[...,3:]=na*255;return o.astype(np.uint8)
def RR(e,x,y,w,h,r=0):
    x,y,w,h,r=map(int,(x,y,w,h,r))
    if r:
        cv2.line(e,(x+r,y),(x+w-r,y),255,1);cv2.line(e,(x+r,y+h),(x+w-r,y+h),255,1);cv2.line(e,(x,y+r),(x,y+h-r),255,1);cv2.line(e,(x+w,y+r),(x+w,y+h-r),255,1)
        for cx,cy,s in((x+r,y+r,180),(x+w-r,y+r,270),(x+w-r,y+h-r,0),(x+r,y+h-r,90)): cv2.ellipse(e,(cx,cy),(r,r),0,s,s+90,255,1)
    else: cv2.rectangle(e,(x,y),(x+w,y+h),255,1)
def P(e,pts,closed=False): cv2.polylines(e,[np.round(np.array(pts)).astype(np.int32)],closed,255,1)


def rmask(h,w,r):
    k=np.zeros((h*2,w*2),np.uint8); r*=2
    cv2.rectangle(k,(r,0),(w*2-r-1,h*2-1),255,-1); cv2.rectangle(k,(0,r),(w*2-1,h*2-r-1),255,-1)
    for x in(r,w*2-r-1):
        for y in(r,h*2-r-1):
            if r: cv2.circle(k,(x,y),r,255,-1)
    return cv2.resize(k,(w,h),interpolation=cv2.INTER_AREA)

def lay(img,unit,radius,cut,pad=20,padx=None,bar=5,over_=18,side='right',ink=INK,**kw):
    """cut: ((x0,y0),(x1,y1)) fractions; the finished screen lies on `side` of that line."""
    h,w=img.shape[:2]; P=int(pad*unit); Q=P if padx is None else int(padx*unit)
    a=chalk(img,unit=unit,frame_radius=radius,**kw)
    H,W=h+2*P,w+2*Q; out=np.zeros((H,W,4),np.uint8)
    out[P:P+h,Q:Q+w,:3]=ink; out[P:P+h,Q:Q+w,3]=a
    if cut is None: return out
    (fx0,fy0),(fx1,fy1)=cut; p0=np.array([fx0*w,fy0*h]); p1=np.array([fx1*w,fy1*h]); d=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-d[1],d[0]])
    X,Y=np.meshgrid(np.arange(w),np.arange(h)); dist=(X-p0[0])*n[0]+(Y-p0[1])*n[1]
    if side=='right' and n[0]<0 or side=='below' and n[1]<0 or side=='left' and n[0]>0 or side=='above' and n[1]>0: dist=-dist
    k=np.clip(dist+.5,0,1)*(rmask(h,w,int(radius*unit))/255.)
    reg=out[P:P+h,Q:Q+w].astype(np.float32); al=reg[...,3:]/255
    k=k[...,None]; na=k+al*(1-k)
    reg[...,:3]=np.where(na>0,(img*k+reg[...,:3]*al*(1-k))/np.maximum(na,1e-6),0); reg[...,3:]=na*255
    out[P:P+h,Q:Q+w]=reg.astype(np.uint8)
    o2=np.array([Q,P]); a0=p0-d*over_*unit+o2; a1=p1+d*over_*unit+o2; b=bar*unit/2
    q=np.array([a0+n*b,a1+n*b,a1-n*b,a0-n*b])
    layer=np.zeros((H,W),np.uint8); cv2.fillPoly(layer,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4)
    kk=layer[...,None]/255.; o=out.astype(np.float32); al=o[...,3:]/255; na=kk+al*(1-kk)
    o[...,:3]=np.where(na>0,(np.array(HOT)*kk+o[...,:3]*al*(1-kk))/np.maximum(na,1e-6),0); o[...,3:]=na*255
    return o.astype(np.uint8)


# ---- the table: scratches, rubbed chalk, and the square holes of a smith's layout table
def steel(n,w,h,holes=None,seed=1,fade=0,y0=60):
    # y0 places the rows evenly about the middle, so a section that crops the picture never slices one
    r=np.random.default_rng(seed); S=2
    L=Image.new('L',(w*S,h*S),0); D=Image.new('L',(w*S,h*S),0); dl=ImageDraw.Draw(L); dd=ImageDraw.Draw(D)
    for k in range(int(w*h/8600)):
        x,y=r.random()*w*S,r.random()*h*S; a=r.normal(-.16,.22)+(math.pi/2 if r.random()<.07 else 0); ln=r.gamma(2,60)*S
        d=dl if r.random()<.6 else dd; v=int(r.uniform(6,17)); b=r.normal(0,ln*.02)
        d.line([(x,y),(x+math.cos(a)*ln/2,y+math.sin(a)*ln/2+b),(x+math.cos(a)*ln,y+math.sin(a)*ln)],fill=v,width=1 if r.random()<.8 else 2)
    li=np.asarray(L.resize((w,h),Image.LANCZOS)).astype(np.float32); da=np.asarray(D.resize((w,h),Image.LANCZOS)).astype(np.float32)*1.5
    # old chalk, rubbed off by a sleeve
    sm=np.zeros((h,w),np.float32)
    for k in range(max(3,int(w*h/330000))):
        m=np.zeros((h,w),np.uint8); x,y=r.random()*w,(.27+.46*r.random())*h; a=r.normal(-.12,.12)  # clear of the edges a section may crop; ln=r.uniform(160,420)
        cv2.line(m,(int(x),int(y)),(int(x+math.cos(a)*ln),int(y+math.sin(a)*ln)),255,int(r.uniform(40,95)),cv2.LINE_AA)
        m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),16); k1=np.zeros((81,81),np.float32); cv2.line(k1,(0,45),(80,35),1,2)
        g=cv2.filter2D((r.random((h,w))>.93).astype(np.float32),-1,k1/k1.sum()*5); sm=np.maximum(sm,m*np.clip(g,0,1.2))
    li=np.clip(li+sm*26,0,60); A=np.maximum(li,da); o=np.zeros((h,w,4),np.uint8); w1=(li>=da)[...,None]; o[...,:3]=np.where(w1,INK,(10,8,6)); o[...,3]=np.clip(A,0,90)
    if holes:
        c=120; sz=24
        for yy in range(y0,h-30,c):
            for xx in range(48,w,c):
                if not holes(xx,yy): continue
                o[yy:yy+sz,xx:xx+sz,:3]=(0x1A,0x17,0x13); o[yy:yy+sz,xx:xx+sz,3]=125
                o[yy+sz:yy+sz+1,xx:xx+sz,:3]=INK; o[yy+sz:yy+sz+1,xx:xx+sz,3]=46; o[yy:yy+sz,xx+sz:xx+sz+1,:3]=INK; o[yy:yy+sz,xx+sz:xx+sz+1,3]=30
    if fade: o[:fade,:,3]=(o[:fade,:,3]*np.linspace(0,1,fade)[:,None]).astype(np.uint8)
    save(n,o)


edges_only = lambda x, y: x < 60 or x > 1340
steel('steel', 1440, 960, seed=3, fade=60, holes=lambda x, y: x < 60 or x > 1360)
steel('steel2', 1440, 960, seed=8, holes=edges_only, y0=48)
steel('steel3', 1440, 2110, seed=12, holes=edges_only)
steel('steel4', 1440, 920, seed=27, holes=edges_only, y0=88)
steel('steelshare', 1200, 630, seed=3, holes=lambda x, y: 700 < x < 800 and y < 500)

# ---- tongs gripping the right end of the hot bar
# Blacksmith's tongs, not scissors: flat jaws along the bar, a plain boss close to its end,
# long reins that run almost parallel, and the ring a smith slides along them to lock the grip.
def tongs():
    Z, w, h = 4, 330, 132
    i = Image.new('RGBA', (w * Z, h * Z), (0, 0, 0, 0))
    g = ImageDraw.Draw(i)
    s = lambda pts: [(x * Z, y * Z) for x, y in pts]
    light, dark, edge = '#87959A', '#65737A', '#AEB9BB'

    def rein(y0, y1, x0, x1, t0, t1, colour):
        up, low = [], []
        for q in np.linspace(0, 1, 40):
            x, y, t = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q ** 1.6, t0 + (t1 - t0) * q
            up.append((x, y - t / 2))
            low.append((x, y + t / 2))
        g.polygon(s(up + low[::-1]), fill=colour)
        g.ellipse([(x1 - t1 / 2) * Z, (y1 - t1 / 2) * Z, (x1 + t1 / 2) * Z, (y1 + t1 / 2) * Z], fill=colour)
        g.line(s([(x, y + 2) for x, y in up[1:]]), fill=edge if colour == light else '#8C999B', width=int(1.4 * Z))

    # the jaws follow the bar's two edges, then close fast behind its end
    g.polygon(s([(0, 106), (0, 125), (62, 125), (78, 116), (106, 82), (122, 66), (104, 50), (88, 70), (60, 106)]), fill=dark)
    rein(60, 52, 104, 288, 17, 11, dark)
    g.polygon(s([(0, 7), (0, 26), (60, 26), (88, 62), (104, 82), (122, 66), (106, 50), (78, 16), (62, 7)]), fill=light)
    g.line(s([(1, 9), (61, 9), (77, 18), (105, 52)]), fill=edge, width=int(1.4 * Z))
    rein(72, 80, 104, 288, 17, 11, light)
    g.ellipse([88 * Z, 47 * Z, 126 * Z, 85 * Z], fill=light)                 # the boss
    g.ellipse([101 * Z, 60 * Z, 113 * Z, 72 * Z], fill='#55636A')            # the rivet
    # the ring
    g.rounded_rectangle([212 * Z, 42 * Z, 227 * Z, 90 * Z], radius=7 * Z, fill='#55636A')
    g.rounded_rectangle([215 * Z, 44 * Z, 219 * Z, 88 * Z], radius=2 * Z, fill='#8C999B')

    a = np.array(i.resize((w * 2, h * 2), Image.LANCZOS))
    r = np.random.default_rng(3)
    grain = noise(a.shape[:2], 2.2, r) * .6 + noise(a.shape[:2], 5, r) * .4
    a[..., :3] = np.clip(a[..., :3] * (1 - .20 * np.clip((grain - .56) * 6, 0, 1))[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(a)


save('tongs', tongs())

# ---- grain that eats into live lettering: flecks in the colour of the ground
def flecks(n,w,h,col,seed):
    r=np.random.default_rng(seed); a=noise((h,w),1.5,r)*.6+noise((h,w),3.4,r)*.4; band=noise((h,w),34,r)
    al=np.clip((a-(.80-.12*band))*9,0,1); o=np.zeros((h,w,4),np.uint8); o[...,:3]=col; o[...,3]=al*235; save(n,o)


flecks('fleck', 1440, 620, STEEL, 5)
flecks('fleckhot', 1240, 420, HOT, 6)

# ---- one design file among the code files
def files():
    u=2; W2,H2=560*u,400*u
    def sheet(e,x,y,w,h): P(e,[(x,y),(x+w-34*u,y),(x+w,y+34*u),(x+w,y+h),(x,y+h)],True); P(e,[(x+w-34*u,y),(x+w-34*u,y+34*u),(x+w,y+34*u)])
    def code(e):
        for x,sd in((14,1),(386,2)):
            r=np.random.default_rng(sd); sheet(e,x*u,64*u,160*u,220*u)
            for k in range(8):
                ind=int(r.integers(0,3))*14; ln=int(r.integers(34,96-ind)); yy=(116+k*18)*u; P(e,[((x+20+ind)*u,yy),((x+20+ind+ln)*u,yy)])
    def design(e):
        sheet(e,186*u,14*u,188*u,270*u); RR(e,208*u,70*u,144*u,190*u,6*u); P(e,[(208*u,94*u),(352*u,94*u)]); RR(e,222*u,108*u,116*u,56*u,4*u)
        for k in range(2): RR(e,(222+k*62)*u,176*u,54*u,36*u,4*u)
        P(e,[(222*u,226*u),(320*u,226*u)]); P(e,[(222*u,240*u),(290*u,240*u)])
    o=blend(chalk_from(code,W2,H2,2,seed=41,width=1.35),chalk_from(design,W2,H2,2,seed=42,ink=HOT,width=2.0))
    i=Image.new('L',(W2,H2),0); g=ImageDraw.Draw(i); F=ImageFont.truetype(SAIRA,30*u)
    for cx,tx in((94,'app.tsx'),(280,'home.json'),(466,'list.tsx')): g.text((cx*u,(330)*u),tx,font=F,fill=255,anchor='mm')
    r=np.random.default_rng(6); gr=noise((H2,W2),2.2,r)*.6+noise((H2,W2),5.2,r)*.4; t_=np.zeros((H2,W2,4),np.uint8); t_[...,:3]=INK; t_[...,3]=(np.asarray(i)/255.*np.clip((gr-.22)*5,0,1)*255).astype(np.uint8)
    return blend(o,t_)[:372*u]


save('files', files())

# ---- eight landing pages: six came back the same
U=3; pw,phh,g=132*U,176*U,20*U; Wd=pw*4+g*3; Hd=phh*2+g; pic=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); dr=ImageDraw.Draw(pic)
se=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf',21*U)
for i in range(8):
    x,y=(i%4)*(pw+g),(i//4)*(phh+g); q=lambda a,b,c,d,f:dr.rectangle((x+a*U,y+b*U,x+c*U-1,y+d*U-1),fill=f)
    if i==2: q(0,0,132,176,'#2E5A70'); q(12,11,30,14,'#DCE8EC'); q(12,40,120,58,'#DCE8EC'); q(12,62,86,80,'#DCE8EC'); q(12,96,74,99,'#8FB0BD'); q(12,118,64,134,'#DCE8EC'); q(80,96,120,164,'#477A93'); continue
    if i==5: q(0,0,132,176,'#DDE3E0'); q(0,0,50,176,'#3F4B4F'); q(12,14,38,17,'#DDE3E0'); [q(12,40+k*14,38-(k%2)*8,43+k*14,'#8C999B') for k in range(5)]; q(62,14,120,74,'#B9C3C2'); q(62,84,88,120,'#B9C3C2'); q(94,84,120,120,'#B9C3C2'); q(62,132,120,135,'#6B797C'); q(62,142,104,145,'#6B797C'); continue
    q(0,0,132,176,'#F2EADC'); q(12,11,34,14,'#3B332A'); q(96,11,120,14,'#B9AC98')
    for k,wd in enumerate(("Crafted","with care")): dr.text((x+12*U,y+(26+k*23)*U),wd,font=se,fill='#2E2720')
    q(12,82,98,85,'#A99C88'); q(12,90,82,93,'#A99C88'); q(12,103,50,115,'#2E2720')
    for k in range(3): q(12+k*37,130,45+k*37,164,'#E2D6C2')
mg=24*U; big=Image.new('RGBA',(Wd+2*mg,Hd+2*mg),(0,0,0,0)); big.paste(pic,(mg,mg))
def grid(e):
    o=4*U
    for c in range(4):
        for x in (mg+c*(pw+g)-o, mg+c*(pw+g)+pw+o): cv2.line(e,(x,int(5*U)),(x,Hd+2*mg-int(5*U)),255,1)
    for r_ in range(2):
        for y in (mg+r_*(phh+g)-o, mg+r_*(phh+g)+phh+o): cv2.line(e,(int(5*U),y),(Wd+2*mg-int(5*U),y),255,1)
cl=chalk_from(grid,Wd+2*mg,Hd+2*mg,U,seed=33,width=.95); bb=cv2.cvtColor(np.array(big),cv2.COLOR_RGBA2BGRA)
save('eight',blend(cl,bb))

# ---- hero: whole rows finished, the rest still drawn, beside a rule marked in real pixels
ph=lambda x: t[116:1804,x:x+780]
hp=lay(ph(158),2,48,((0,.619),(1,.588)),pad=3,padx=13,over_=12,side='above',seed=3)
rw=38; ru=Image.new('RGBA',(rw*2*2,hp.shape[0]*2),(0,0,0,0)); g=ImageDraw.Draw(ru); Z=4
g.rectangle((0,3*Z,rw*Z-1,(3+844)*Z),fill='#7B898E'); g.rectangle((0,3*Z,2*Z,(3+844)*Z),fill='#9AA7AA'); F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',13*Z)
for k in range(1,85):
    yy=(3+k*10)*Z; ln=18 if k%10==0 else 13 if k%5==0 else 8; g.line((rw*Z-ln*Z,yy,rw*Z,yy),fill='#1A2022',width=int(1.3*Z))
    if k%10==0: g.text((3.5*Z,yy-15*Z),str(k*10),font=F,fill='#1A2022')
ra=np.array(ru.resize((rw*2,hp.shape[0]),Image.LANCZOS)); r7=np.random.default_rng(9); gn=noise(ra.shape[:2],2.2,r7)*.6+noise(ra.shape[:2],6,r7)*.4
ra[...,:3]=np.clip(ra[...,:3]*(1-.30*np.clip((gn-.56)*6,0,1))[...,None],0,255).astype(np.uint8); ra=ra[...,[2,1,0,3]]
save('hero',np.hstack([ra,hp]))

# ---- the three screens, each half laid on its drawing
g0 = np.zeros((1688 + 12, 12, 4), np.uint8)
save('tandem', np.hstack([
    lay(ph(1050), 2, 48, ((0, .70), (1, .80)), pad=3, padx=11, over_=10, side='above', seed=5), g0,
    lay(ph(1942), 2, 48, ((0, .84), (1, .74)), pad=3, padx=11, over_=10, side='above', seed=9)]))
save('marrow', lay(R(m, 1640), 1.9, 8, ((.70, 0), (.56, 1)), pad=15, padx=2, over_=14, bar=6, side='left', text_h=30))
save('cadence', lay(R(c, 2440), 2 * 2440 / 2880, 8, ((.25, 0), (.12, 1)), pad=18, padx=2, bar=6, lo=40, hi=90))
save('viewer', lay(R(screen('viewer'), 1700), 1.9, 6, ((0, .80), (1, .69)), pad=4, padx=12, over_=11, bar=6, lo=18, hi=45, side='above'))

# ---- a chalk line across the table
save('rule', chalk_from(lambda e: cv2.line(e, (6, 18), (2874, 18), 255, 1), 2880, 36, 2, seed=31, width=1.0, wobble=1.6))

# ---- the next screen, drawn in steel on the hot plate
cr = R(screen('framesmith-support-dashboard'), 1500)[4:930, 262:1496]
a = chalk(cr, unit=2.1, frame_radius=10, seed=23, lo=14, hi=34, width=1.75)
o = np.zeros(a.shape + (4,), np.uint8)
o[..., :3], o[..., 3] = DEEP, a
save('next', o)

# ---- the five steps, on Marrow's label
U = 2.4
W = int(232 * U)
lab = R(m[296:1686, 240:1445], W)
H = lab.shape[0]
PP = int(9 * U)
CW, CH, K = W + 2 * PP, H + 2 * PP, W / 1205
def s2(e,x,y,w,h):
    cw,ch=w/2,h/3
    C=[(x+cw*(i%2+.5),y+ch*(i//2+.5)) for i in range(6)]; q=min(cw,ch)*.33
    a,b=C[0]; RR(e,a-q*.75,b-q,q*1.5,q*2); [P(e,[(a-q*.5,b-q*.55+k*q*.4),(a+q*.5,b-q*.55+k*q*.4)]) for k in range(4)]            # roast log
    a,b=C[1]; P(e,[(a-q*.7,b-q*.75),(a-q*.7,b+q),(a+q*.7,b+q),(a+q*.7,b-q*.75),(a+q*.5,b-q),(a-q*.5,b-q)],True); P(e,[(a-q*.7,b-q*.75),(a+q*.7,b-q*.75)]); P(e,[(a-q*.3,b-.1*q),(a+q*.3,b-.1*q),(a+q*.3,b+.5*q),(a-q*.3,b+.5*q)],True)   # kraft bag
    a,b=C[2]; [cv2.circle(e,(int(a+dx*q),int(b+dy*q)),int(q*.36),255,1) for dx in(-.55,.55) for dy in(-.55,.55)]; RR(e,a-q*1.1,b-q*1.1,q*2.2,q*2.2)          # cupping sheet
    a,b=C[3]; P(e,[(a-q*.55,b-q*.95),(a-q*.8,b-q*.3),(a-q*.85,b+q*.8),(a-q*.5,b+q),(a+q*.5,b+q),(a+q*.85,b+q*.8),(a+q*.8,b-q*.3),(a+q*.55,b-q*.95)],True); P(e,[(a-q*.65,b-q*.62),(a+q*.65,b-q*.62)]); P(e,[(a-q*.4,b-.1*q),(a+q*.4,b-.1*q)]); P(e,[(a-q*.4,b+.35*q),(a+q*.4,b+.35*q)])  # jute sack
    a,b=C[4]; [cv2.circle(e,(int(a+dx*q),int(b+q*.35)),int(q*.48),255,1) for dx in(-.5,.5)]; P(e,[(a-q*.5,b-q*.1),(a,b-q),(a+q*.5,b-q*.1)]); cv2.ellipse(e,(int(a+q*.45),int(b-q*.85)),(int(q*.42),int(q*.18)),-12,0,360,255,1)  # cherry
    a,b=C[5]
    for k in(1,.72,.42): P(e,[(a+q*1.05*k*math.cos(t)*(1+.14*math.sin(3*t+.6)),b+q*.95*k*math.sin(t)*(1+.12*math.cos(2*t))) for t in np.linspace(0,2*math.pi,60)],True)   # contour map
def s2hot(e,x,y,w,h):
    a,b=x+w*.75,y+h*.5; q=min(w/2,h/3)*.49
    P(e,[(a+q*1.02*math.cos(t),b+q*1.04*math.sin(t)+t*1.2) for t in np.linspace(-.6,2*math.pi-.1,70)])
def foot(e): cv2.rectangle(e,(int(771*K),int(618*K)),(int(837*K),int(662*K)),255,1)
kw=dict(pad=9,seed=6,bar=5,over_=8,extra=foot)
def cv(draw,**k): return chalk_from(lambda e:draw(e,PP,PP,W,H),CW,CH,U,**k)
def q1():
    i=Image.new('L',(CW,CH),0); g=ImageDraw.Draw(i); F=ImageFont.truetype(SAIRA,int(38*U))
    for k,tx in enumerate(('Who is','it for?','What must','it do?')): g.text((PP+W*.13,PP+H*(.10+.20*k)+(H*.03 if k>1 else 0)),tx,font=F,fill=255)
    r=np.random.default_rng(5); gr=noise((CH,CW),1.1*U,r)*.6+noise((CH,CW),2.6*U,r)*.4; o=np.zeros((CH,CW,4),np.uint8); o[...,:3]=INK; o[...,3]=(np.asarray(i)/255.*np.clip((gr-.24)*5,0,1)*255).astype(np.uint8); return o
def corners(e,x,y,w,h):
    for (cx,cy,sx,sy) in((x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)): P(e,[(cx+sx*w*.13,cy),(cx,cy),(cx,cy+sy*w*.13)])
save('step1',blend(cv(corners,seed=2),q1())); save('step2',blend(cv(s2,seed=3),cv(s2hot,seed=4,ink=HOT,width=2)))
save('step3',lay(lab,U,3,None,pad=9,seed=6,extra=foot)); save('step4',lay(lab,U,3,((0,.485),(1,.53)),side='below',**kw))
def tick(e,x,y,w,h): P(e,[(x+w*.79,y+h*.545),(x+w*.865,y+h*.615),(x+w*1.02,y+h*.46)])
save('step5',blend(lay(lab,U,3,((0,-9),(1,-9)),side='below',**kw),cv(tick,seed=8,ink=HOT,width=4.0,wobble=.4)))

# ---- the 404: a page somebody wiped off the table, with the rule still lying beside it
def rule(height, width, per_mark, seed):
    """A steel rule; `per_mark` pixels of picture per 50 px of the page it measures."""
    Z = 3
    i = Image.new('RGBA', (width * Z, height * Z), (0x7B, 0x89, 0x8E, 255))
    g = ImageDraw.Draw(i)
    g.rectangle((0, 0, 3 * Z, height * Z), fill='#9AA7AA')
    f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf', 25 * Z)
    k = 1
    while k * per_mark < height:
        y = k * per_mark * Z
        for q in range(5):
            yy = y - q * per_mark * Z / 5
            g.line((width * Z - (30 if q == 0 and k % 2 == 0 else 22 if q == 0 else 13) * Z, yy, width * Z, yy), fill='#1A2022', width=int(2.4 * Z))
        if k % 2 == 0:
            g.text((6 * Z, y - 28 * Z), str(k * 50), font=f, fill='#1A2022')
        k += 1
    a = np.array(i.resize((width, height), Image.LANCZOS))
    r = np.random.default_rng(seed)
    grain = noise(a.shape[:2], 3, r) * .6 + noise(a.shape[:2], 8, r) * .4
    a[..., :3] = np.clip(a[..., :3] * (1 - .30 * np.clip((grain - .56) * 6, 0, 1))[..., None], 0, 255).astype(np.uint8)
    return a[..., [2, 1, 0, 3]]


def rubbed():
    rng = np.random.default_rng(44)
    u, pad = 1.7, 60
    page = R(m, 1500)
    h, w = page.shape[:2]
    lines = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    lines[pad:pad + h, pad:pad + w] = chalk(page, unit=u, frame_radius=8, seed=15, width=1.5).astype(np.float32) / 255
    H, W = lines.shape
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    wiped, dragged = np.zeros_like(lines), np.zeros_like(lines)

    # each swipe: start, end, half width, all in fractions of the picture
    for (x0, y0), (x1, y1), half in (((.10, .36), (.80, .24), 92), ((.22, .62), (.95, .46), 100), ((.08, .86), (.66, .74), 84)):
        p0, p1 = np.array([x0 * W, y0 * H]), np.array([x1 * W, y1 * H])
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        length = np.linalg.norm(p1 - p0)
        along = (X - p0[0]) * d[0] + (Y - p0[1]) * d[1]
        bow = 34 * np.sin(np.clip(along / length, 0, 1) * math.pi)          # an arm moves in an arc
        across = -(X - p0[0]) * d[1] + (Y - p0[1]) * d[0] + bow
        # fingers: streaks that run with the swipe and end at different points
        streak = np.interp(across.ravel(), np.linspace(-half * 1.6, half * 1.6, 46), rng.random(46)).reshape(H, W).astype(np.float32)
        starts = np.clip((along + 90 * streak) / 150, 0, 1)
        ends = np.clip((length - along + 260 * (streak - .5)) / 240, 0, 1)
        sides = np.clip((half + 34 * (streak - .5) - np.abs(across)) / 40, 0, 1)
        press = starts * ends * sides * (.80 + .20 * streak)
        # chalk carried along the swipe, strongest near where it was picked up
        size = 241
        k = np.zeros((size, size), np.float32)
        mid = size // 2
        for q in range(mid):
            k[int(round(mid + d[1] * q)), int(round(mid + d[0] * q))] = math.exp(-q / 70)
        k /= k.sum()
        carried = cv2.filter2D(lines, -1, cv2.flip(k, -1), borderType=cv2.BORDER_CONSTANT)
        dust = noise((H, W), 4, rng) * .5 + noise((H, W), 12, rng) * .5
        dragged = np.maximum(dragged, press * .44 * np.tanh(carried * 2.1 * (.45 + .9 * streak) * (.45 + 1.1 * dust) / .44))
        wiped = np.maximum(wiped, press)

    a = np.maximum(lines * (1 - wiped * .97), dragged)
    o = np.zeros((H, W, 4), np.uint8)
    o[..., :3], o[..., 3] = INK, np.clip(a * 255, 0, 255)
    o = o[pad - 8:pad + h + 8, pad - 8:pad + w + 8]
    bar = np.zeros((o.shape[0], 74, 4), np.uint8)
    bar[8:8 + h] = rule(h, 74, h / 18, 11)                                  # the page is 900 px tall: 18 marks of 50
    return np.hstack([bar, np.zeros((o.shape[0], 18, 4), np.uint8), o])


save('rubbed', rubbed())
