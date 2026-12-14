from PIL import Image, ImageDraw, ImageFont
import math
src=Image.open('/mnt/user-data/uploads/ed6c41dc-image.png').convert('RGB')
px=src.load()
# warlock inset colour, sampled from the tracker icon (centre of the disc, away from the dots)
s=2560/2420
ic=(int(1906*s),int(518*s))
cands=[px[ic[0]+dx,ic[1]+dy] for dx in range(-9,10) for dy in (-8,-7,7,8)]
cands=[c for c in cands if c[2]>c[1]+60]
P=tuple(sorted(cands,key=lambda c:c[2])[len(cands)//2]); print('purple',P)
def pin(img):
    p=img.load(); cx,cy=529,603
    # find pin centre: centroid of navy pixels near the guess
    pts=[(x,y) for x in range(cx-25,cx+26) for y in range(cy-25,cy+26) if sum(p[x,y])<160 and p[x,y][2]>p[x,y][0]]
    mx=sum(a for a,_ in pts)/len(pts); my=sum(b for _,b in pts)/len(pts)
    for x in range(int(mx)-20,int(mx)+21):
        for y in range(int(my)-20,int(my)+21):
            r,g,b=p[x,y]
            if math.hypot(x-mx,y-my)<15 and sum((r,g,b))<170 and b>=r:   # the navy fill, not the gold ring/dots
                p[x,y]=P
    return (mx,my)
def title(img):
    p=img.load()
    # title row "Tome of the Cabal" after "[30] "; gold text pixels -> purple, keep brightness
    x0=2078; x1=int(2125*s); y0=int(507*s); y1=int(530*s)
    for x in range(x0,x1):
        for y in range(y0,y1):
            r,g,b=p[x,y]
            if r>120 and g>70 and b<90 and r>b+60:
                k=r/255
                q=(min(255,int(P[0]*1.25*k+20)),min(255,int(P[1]*1.25*k+20)),min(255,int(P[2]*1.25*k+20)))
                p[x,y]=q
A=src.copy(); pin(A)
B=src.copy(); pin(B); title(B)
A.save('A_full.png'); B.save('B_full.png')
# comparison sheet: tracker row and map pin, 1:1 and 3x
def crop(img,b): return img.crop(b)
TR=(int(1885*s),int(503*s),int(2290*s),int(560*s)); MP=(440,540,640,670)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
rows=[('Now',src),('A: map pin gets the class inset',A),('B: A + quest name in class color',B)]
W=1100; H=60+len(rows)*230
sheet=Image.new('RGB',(W,H),(18,22,34)); d=ImageDraw.Draw(sheet)
d.text((20,15),'Class quest colour: tracker and world map (1:1, pin at 3x on the right)',font=fb,fill=(255,176,0))
y=60
for name,img in rows:
    d.text((20,y),name,font=f,fill=(230,230,230))
    t=crop(img,TR); m=crop(img,MP)
    sheet.paste(t,(20,y+35)); sheet.paste(m,(20+t.width+30,y+35))
    m2=m.resize((m.width*2//2*1,m.height),Image.NEAREST)
    pz=img.crop((499,573,559,633)).resize((180,180),Image.NEAREST)
    sheet.paste(pz,(20+t.width+30+m.width+40,y+20))
    y+=230
sheet.save('sheet.png'); print(sheet.size)
