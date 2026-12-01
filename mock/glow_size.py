import numpy as np
from PIL import Image, ImageDraw, ImageFont
src = np.asarray(Image.open('/mnt/user-data/uploads/1fa20edd-image.png').convert('RGB')).astype(float)/255
def glow(d):
    n=d; c=(n-1)/2; yy,xx=np.mgrid[0:n,0:n]; r=np.hypot(xx-c,yy-c)/(n/2)
    a=np.clip(np.exp(-(r/0.48)**2)-np.exp(-(1/0.48)**2),0,1); return a/a.max()
# crop around Darwin Tempest (the character on the left), pointer over his chest
cx,cy=100,200; W,H=200,200
crop=src[cy-H//2:cy+H//2, cx-W//2:cx+W//2]
col=np.array([0.47,0.75,1.0])
opts=OPTS if "OPTS" in globals() else [("Now",240,0.78),("A",80,0.45),("B",64,0.35),("C",96,0.30),("D",48,0.55)]
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def panel(d,al):
    img=crop.copy(); g=glow(d)*al
    x0=W//2+7-d//2; y0=H//2+6-d//2   # tip at center; glow under the hand
    gx0,gy0=max(0,-x0),max(0,-y0); x1,y1=min(W,x0+d),min(H,y0+d)
    sub=g[gy0:gy0+(y1-max(0,x0) if False else y1-max(0,y0)), gx0:gx0+(x1-max(0,x0))]
    img[max(0,y0):y1, max(0,x0):x1]+=sub[...,None]*col
    im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
    # pointer arrow
    dr=ImageDraw.Draw(im); px,py=W//2,H//2
    dr.polygon([(px,py),(px,py+16),(px+4,py+12),(px+8,py+19),(px+10,py+18),(px+7,py+11),(px+12,py+11)],fill=(230,190,90),outline=(40,25,10))
    return im
cards=[]
for name,d,al in opts:
    im=panel(d,al); z=im.resize((W*2,H*2),Image.LANCZOS)
    c=Image.new('RGB',(W*2+20,H+H*2+80),(18,18,22)); dr=ImageDraw.Draw(c)
    dr.text((10,8),f"{name}",font=font,fill=(255,176,0) if name!="Now" else (200,200,200))
    dr.text((60,10),f"{d} px, {int(al*100)}% strength" if name!="Now" else "what you see today",font=small,fill=(210,210,210))
    c.paste(im,(10,32)); dr.text((W+20,40),"actual size",font=small,fill=(150,150,150))
    c.paste(z,(10,H+44)); dr.text((10,H+H*2+50),"zoom x2",font=small,fill=(150,150,150))
    cards.append(c)
out=Image.new('RGB',(sum(c.width for c in cards)+10*(len(cards)+1),cards[0].height+20),(10,10,12))
x=10
for c in cards: out.paste(c,(x,10)); x+=c.width+10
out.save(globals().get('OUT','/home/claude/aether-suite/mock/out_glow_size.png')); print(out.size)
