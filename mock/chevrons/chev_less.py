import sys; sys.path.insert(0,'/tmp/chev'); from boxes import B
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src=cv2.imread('/mnt/user-data/uploads/eae33eb2-image.png')
hsv=cv2.cvtColor(src,cv2.COLOR_BGR2HSV)
H,S,V=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
gold=(H>=10)&(H<=28)&(S>90)&(V>70)
dark=V<60
masks={}
for k,(x0,y0,x1,y1) in B.items():
    m=np.zeros(src.shape[:2],np.uint8)
    g=gold[y0:y1,x0:x1].astype(np.uint8)
    if k in('pf_top','pf_left','bar1','meter'):   # faded ones over wood: hue test is unreliable, take the box
        g=np.ones_like(g)
    else:
        g=cv2.dilate(g,np.ones((3,3),np.uint8),iterations=2)
        g=g|(cv2.dilate(g,np.ones((3,3),np.uint8),2)&dark[y0:y1,x0:x1].astype(np.uint8))
        g=cv2.dilate(g,np.ones((3,3),np.uint8),iterations=1)
    m[y0:y1,x0:x1]=g; masks[k]=m
allm=np.zeros(src.shape[:2],np.uint8)
for m in masks.values(): allm|=m
clean=cv2.inpaint(src,allm*255,5,cv2.INPAINT_TELEA)
SHIFT={'win_top':'L','win_bot':'L','win_left':'U','xp_l':'L','xp_r':'R','mm_top':'L','mm_bot':'L','mm_left':'U','mm_right':'U'}
for k,d in SHIFT.items():
    x0,y0,x1,y1=B[k]; w=x1-x0; h=y1-y0; m=masks[k][y0:y1,x0:x1].astype(bool)
    if d=='L': blk=src[y0:y1,x0-w:x0]
    elif d=='R': blk=src[y0:y1,x1:x1+w]
    else: blk=src[y0-h:y0,x0:x1]
    reg=clean[y0:y1,x0:x1]; reg[m]=blk[m]
def compose(keep, notch=False):
    out=clean.copy()
    for k in keep:
        m=masks[k].astype(bool); out[m]=src[m]
    if notch:
        im=Image.fromarray(cv2.cvtColor(out,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(im)
        S=2560/2419; cx=int(497*S); y=int(166*S)   # window top edge centre
        d.polygon([(cx-7,y),(cx,y-7),(cx+7,y),(cx,y+7)],fill=(255,176,0),outline=(0,0,0))
        out=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
    return out
ALL=list(B)
OPT={
 'A':('Today',ALL,False),
 'B':('Minimap + XP mark',['mm_top','mm_bot','mm_left','mm_right','xp_up','xp_dn'],False),
 'C':('Top only',['win_top','mm_top','pf_top','xp_up','xp_dn'],False),
 'D':('Minimap only',['mm_top','mm_bot','mm_left','mm_right'],False),
 'E':('None (gold notch)',[],True),
}
imgs={}
for k,(t,keep,n) in OPT.items():
    o=compose(keep,n); cv2.imwrite(f'/tmp/chev/full_{k}.png',o); imgs[k]=o
    print(k,t,len(keep)+(0 if not n else 0))
# zoom grid: 3 crops per option at 1.5x
S=2560/2419
crops=[('Window',(0,140,700,320)),('Win bottom',(440,900,620,980)),('Minimap',(2160,40,2560,430)),('Frame',(860,1120,1110,1280)),('XP L',(1300,1385,1420,1435)),('XP mid',(1720,1370,1820,1450)),('XP R',(2150,1385,2250,1435))]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
rows=[]
for k,(t,keep,n) in OPT.items():
    pil=Image.fromarray(cv2.cvtColor(imgs[k],cv2.COLOR_BGR2RGB))
    parts=[]
    for name,(x0,y0,x1,y1) in crops:
        c=pil.crop((x0,y0,x1,y1)); h=260; c=c.resize((int(c.width*h/c.height),h),Image.LANCZOS); parts.append(c)
    w=sum(p.width for p in parts)+12*len(parts)
    row=Image.new('RGB',(w,h+44),(18,24,38)); d=ImageDraw.Draw(row)
    d.text((10,8),f"{k}  {t}  ({len(keep)} chevrons)",fill=(255,176,0),font=font)
    x=0
    for p in parts: row.paste(p,(x,44)); x+=p.width+12
    rows.append(row)
W=max(r.width for r in rows); grid=Image.new('RGB',(W,sum(r.height+12 for r in rows)),(10,14,24)); y=0
for r in rows: grid.paste(r,(0,y)); y+=r.height+12
grid.save('/tmp/chev/chevron_options.png'); print(grid.size)
