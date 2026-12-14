# Dungeon maps (user Dec 14 06:19): mockups on the user's Wailing Caverns screenshots.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/home/claude/brand/AetherHub/Media/Fonts/FiraSans-'
def F(n,w='Regular'): return ImageFont.truetype(FD+w+'.ttf',int(n))
GOLD=(255,176,0); BLUE=(77,166,255); TXT=(230,236,245); DIM=(154,163,181)
NAVY=(19,40,74); PANEL=(12,20,36); ROCK=(58,66,78); ROCK2=(74,84,98); WATER=(30,70,110); GREEN=(60,200,90)
UP='/mnt/user-data/uploads/'
def OPEN(p): return Image.open(p).convert('RGBA').resize((2420,1512),Image.LANCZOS)
def SAVE(im,p): im.resize((2560,1600),Image.LANCZOS).convert('RGB').save(p)
CH={'ent':(.15,.86,.07,.06),'first':(.29,.70,.12,.09),'ana':(.12,.50,.08,.08),'pool':(.45,.50,.14,.12),
    'cob':(.27,.25,.09,.08),'nar':(.49,.12,.08,.06),'pyt':(.68,.23,.09,.08),'skum':(.66,.58,.07,.06),
    'serp':(.84,.40,.08,.08),'verd':(.84,.77,.11,.11)}
TUN=[('ent','first'),('first','ana'),('first','pool'),('ana','cob'),('cob','nar'),('nar','pyt'),('pool','pyt'),
     ('pool','skum'),('skum','serp'),('serp','verd'),('skum','verd')]
WAT=[(.46,.53,.08,.06),(.66,.60,.06,.045)]
BOSSES=[('Lady Anacondra',20,'ana',(.12,.47)),('Lord Cobrahn',20,'cob',(.27,.23)),('Kresh',20,'pool',(.46,.53)),
        ('Lord Pythas',21,'pyt',(.68,.21)),('Skum',21,'skum',(.66,.60)),('Lord Serpentis',21,'serp',(.84,.38)),
        ('Verdan the Everliving',21,'verd',(.86,.76)),('Mutanus the Devourer',22,'nar',(.49,.11))]
KILLED=3
def diamond(d,cx,cy,r,fill,outline,w):
    d.polygon([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],fill=fill,outline=outline,width=w)
def boss_pin(d,cx,cy,n,s,state):
    r=13*s
    if state=='next':
        diamond(d,cx,cy,r+5*s,None,BLUE,max(1,int(1.5*s)))
    if state=='dead':
        diamond(d,cx,cy,r,(40,46,56),(110,118,130),max(1,int(2*s)))
        d.line([(cx-5*s,cy),(cx-1*s,cy+4*s),(cx+6*s,cy-5*s)],fill=(150,158,170),width=max(1,int(2.5*s)))
    else:
        diamond(d,cx,cy,r,BLUE,(220,236,255),max(1,int(2*s)))
        d.text((cx,cy+0.5*s),str(n),font=F(13*s,'Bold'),fill=(8,16,30),anchor='mm')
def cave(w,h,s,title=True):
    S=2; W,H=w*S,h*S
    im=Image.new('RGBA',(W,H),PANEL+(255,)); d=ImageDraw.Draw(im)
    def P(x,y): return (x*W,y*H)
    for a,b in TUN:
        (x1,y1),(x2,y2)=P(*CH[a][:2]),P(*CH[b][:2]); d.line([x1,y1,x2,y2],fill=ROCK,width=int(26*s*S))
    for k,(cx,cy,rx,ry) in CH.items():
        d.ellipse([ (cx-rx)*W,(cy-ry)*H,(cx+rx)*W,(cy+ry)*H ],fill=ROCK2 if k in('pool','verd') else ROCK)
    for cx,cy,rx,ry in WAT: d.ellipse([(cx-rx)*W,(cy-ry)*H,(cx+rx)*W,(cy+ry)*H],fill=WATER)
    im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
    ex,ey=CH['ent'][0]*w,CH['ent'][1]*h+4*s
    d.ellipse([ex-10*s,ey-10*s,ex+10*s,ey+10*s],outline=GREEN,width=max(2,int(2.5*s)))
    d.text((ex,ey+22*s),"Entrance",font=F(12*s,'SemiBold'),fill=GREEN,anchor='mm')
    # quest marker look for a quest spot (Naralex's disciple starts the escort)
    qx,qy=.41*w,.17*h
    d.ellipse([qx-10*s,qy-10*s,qx+10*s,qy+10*s],fill=NAVY,outline=GOLD,width=max(2,int(2*s)))
    d.text((qx,qy),"!",font=F(13*s,'Bold'),fill=GOLD,anchor='mm')
    for i,(n,l,c,(x,y)) in enumerate(BOSSES):
        boss_pin(d,x*w,y*h,i+1,s,'dead' if i<KILLED else ('next' if i==KILLED else 'live'))
    return im
def boss_list(d,x,y,s,width,compact=False):
    for i,(n,l,c,p) in enumerate(BOSSES):
        st='dead' if i<KILLED else ('next' if i==KILLED else 'live')
        boss_pin(d,x+12*s,y+11*s,i+1,s*0.7,st)
        col=DIM if st=='dead' else TXT
        d.text((x+32*s,y),n,font=F(15*s,'SemiBold' if st=='next' else 'Regular'),fill=col)
        d.text((x+width,y),str(l),font=F(14*s),fill=DIM,anchor='ra')
        y+=24*s
    return y
def header(d,x,y,s):
    d.text((x,y),"Wailing Caverns",font=F(20*s,'SemiBold'),fill=GOLD)
    x2=x+d.textlength("Wailing Caverns",font=F(20*s,'SemiBold'))+14*s
    d.text((x2,y+4*s),"Levels 15–24",font=F(14*s),fill=DIM)
    x3=x2+d.textlength("Levels 15–24",font=F(14*s))+10*s
    f=F(12*s,'SemiBold'); tw=d.textlength("solo",font=f)
    d.rounded_rectangle([x3,y+3*s,x3+tw+12*s,y+22*s],radius=4*s,fill=(12,28,52,235),outline=BLUE,width=max(1,int(1.5*s)))
    d.text((x3+6*s,y+4.5*s),"solo",font=f,fill=BLUE)
def quests(d,x,y,s):
    d.text((x,y),"Your quests here",font=F(16*s,'SemiBold'),fill=GOLD); y+=28*s
    for t,o in (("[17] Deviate Hides","0/20 Deviate Hide"),("[21] The Glowing Shard","Drops from Mutanus (8)")):
        d.text((x,y),t,font=F(14*s,'SemiBold'),fill=(150,150,150)); d.text((x+12*s,y+19*s),o,font=F(13*s),fill=DIM); y+=44*s
    return y
def label(im,text):
    d=ImageDraw.Draw(im); f=F(40,'Bold'); w=d.textlength(text,font=f)
    d.rounded_rectangle([20,20,60+w,90],radius=10,fill=(0,0,0,210)); d.text((40,28),text,font=f,fill=GOLD)
def zoom(im,box,fac=2):
    c=im.crop(box); return c.resize((int(c.width*fac),int(c.height*fac)),Image.LANCZOS)
s=1.55   # the user's shots: about 1.55 px per UI unit

# A: inside the Map & Quest Log (M) when you're in a dungeon
A=OPEN(UP+'0b9ad85e-image.png'); d=ImageDraw.Draw(A)
d.rectangle([112,204,940,244],fill=(8,14,26)); x=132
for t in ("World","Kalimdor","The Barrens","Wailing Caverns"):
    d.text((x,224),t,font=F(17*1.0),fill=GOLD,anchor='lm'); x+=d.textlength(t,font=F(17))+20
    if t!="Wailing Caverns": d.text((x-14,224),"›",font=F(20),fill=DIM,anchor='mm'); x+=8
mp=cave(984,652,s); A.alpha_composite(mp,(28,264)); d=ImageDraw.Draw(A)
d.text((44,890),"Last kill: Kresh  ·  next: Lord Pythas",font=F(15),fill=DIM)
d.rectangle([1020,200,1462,914],fill=PANEL+(255,))
header(d,1040,262,1.0)
d.text((1040,306),"Bosses",font=F(16*s,'SemiBold'),fill=GOLD)
y=boss_list(d,1040,342,s,400)
d.line([1040,y+6,1440,y+6],fill=(60,70,90),width=2)
quests(d,1040,y+20,s)
label(A,"A  In the map (M)"); SAVE(A,'out_dm_A.png')

# B: its own Aether window, opened from the minimap or /dungeon
B=OPEN(UP+'400cd5ff-image.png'); d=ImageDraw.Draw(B)
bx,by,bw,bh=380,190,1300,760
d.rounded_rectangle([bx,by,bx+bw,by+bh],radius=8,fill=PANEL+(250,),outline=GOLD,width=2)
d.rectangle([bx+2,by+2,bx+bw-2,by+50],fill=(20,32,56))
header(d,bx+18,by+12,s*0.85); d.text((bx+bw-24,by+26),"×",font=F(26),fill=DIM,anchor='mm')
B.alpha_composite(cave(820,680,s*0.9),(bx+14,by+64)); d=ImageDraw.Draw(B)
d.text((bx+860,by+70),"Bosses",font=F(16*s,'SemiBold'),fill=GOLD)
y=boss_list(d,bx+860,by+106,s*0.95,410)
d.line([bx+860,y+6,bx+1280,y+6],fill=(60,70,90),width=2); quests(d,bx+860,y+20,s*0.95)
label(B,"B  Its own window"); SAVE(B,'out_dm_B.png')

# C: no drawing, a boss checklist under the tracker (every dungeon on day one)
C=OPEN(UP+'400cd5ff-image.png'); d=ImageDraw.Draw(C)
x0,y0=1893,885
d.text((x0,y0),"Wailing Caverns",font=F(17*1.0*1.1),fill=GOLD)
d.text((x0+190,y0+3),"3 of 8 bosses",font=F(15),fill=DIM)
d.line([x0,y0+30,x0+380,y0+30],fill=GOLD+(160,),width=2)
y=y0+40
for i,(n,l,c,p) in enumerate(BOSSES):
    st='dead' if i<KILLED else ('next' if i==KILLED else 'live')
    boss_pin(d,x0+12,y+12,i+1,1.05,st)
    d.text((x0+34,y),n,font=F(16,'SemiBold' if st=='next' else 'Regular'),fill=DIM if st=='dead' else TXT,
           stroke_width=2,stroke_fill=(0,0,0))
    d.text((x0+375,y),str(l),font=F(15),fill=DIM,anchor='ra'); y+=29
label(C,"C  Boss checklist under the tracker"); SAVE(C,'out_dm_C.png')

# D: A + C together (my pick)
D=OPEN('out_dm_A.png'); Cc=OPEN('out_dm_C.png')
D.paste(Cc.crop((1880,875,2290,1165)),(1880,875)); label(D,"D  Map (M) + checklist: my pick")
SAVE(D,'out_dm_D.png')
# zooms
zoom(OPEN('out_dm_A.png'),(28,190,1470,920),1.3).convert('RGB').save('out_dm_A_zoom.png')
zoom(OPEN('out_dm_C.png'),(1860,830,2300,1170),2).convert('RGB').save('out_dm_C_zoom.png')
