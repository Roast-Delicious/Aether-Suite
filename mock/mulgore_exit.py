# Where the directions now leave the Barrens for Thunder Bluff, on the user's own map (Dec 30 12:49).
from PIL import Image, ImageDraw, ImageFont
R='/home/claude/aether-suite/'; im=Image.open('/mnt/user-data/uploads/54fd94a4-image.png').convert('RGB'); s=im.size[0]/2420
X0,Y0,X1,Y1=[v*s for v in (25,260,1013,918)]
P=lambda x,y:(X0+(X1-X0)*x/100,Y0+(Y1-Y0)*y/100)
g=Image.open(R+'AetherHub/Media/gate.tga').convert('RGBA'); cw,ch=g.size[0]//8,g.size[1]//16
gate=g.crop((0,0,cw,ch)).resize((int(58*s),int(58*s)),3)
star=im.crop([int(v*s) for v in (228,490,280,540)])
d=ImageDraw.Draw(im); F=lambda n:ImageFont.truetype(R+'AetherHub/Media/Fonts/FiraSans-Bold.ttf',int(n*s))
def dash(a,b,c):
    import math; L=math.dist(a,b); n=int(L/(9*s))
    for i in range(0,n,2): t,u=i/n,min(1,(i+1)/n); d.line([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)],fill=c,width=int(4*s))
you,st,ta,tb=P(51.3,33.3),P(34.12,27.73),P(41.7,58.8),P(23.13,38.6)
dash(you,st,(77,166,255)); dash(you,ta,(150,150,150))
def label(x,y,t,c):
    f=F(17); b=d.textbbox((0,0),t,font=f); w=b[2]+16*s; h=26*s; d.rounded_rectangle((x,y,x+w,y+h),int(6*s),fill=(8,16,34),outline=c,width=2); d.text((x+8*s,y+3*s),t,font=f,fill=c)
for p in (st,ta): im.paste(gate,(int(p[0]-gate.size[0]/2),int(p[1]-gate.size[1]/2)),gate)
label(st[0]-250*s,st[1]+34*s,'1  Your exit: about 3,500 yards',(77,166,255))
label(ta[0]-265*s,ta[1]+34*s,'2  Taurajo road: about 4,400 yards',(200,200,200))
label(tb[0]-60*s,tb[1]+30*s,'Zamah (Thunder Bluff)',(255,176,0))
im.crop([int(v*s) for v in (15,250,1020,925)]).save('/mnt/user-data/outputs/mulgore_exits.png')
