exec(open('wc2.py').read())
BOSSES=[(n,l,None,p) for n,l,p in B2]; KILLED=2
s=1.55
# D: the map on M plus the checklist under the tracker
A=OPEN(UP+'0b9ad85e-image.png'); d=ImageDraw.Draw(A)
d.rectangle([112,204,940,244],fill=(8,14,26)); x=132
for t in ("World","Kalimdor","The Barrens","Wailing Caverns"):
    d.text((x,224),t,font=F(17),fill=GOLD,anchor='lm'); x+=d.textlength(t,font=F(17))+20
    if t!="Wailing Caverns": d.text((x-14,224),"›",font=F(20),fill=DIM,anchor='mm'); x+=8
A.alpha_composite(cave2(984,652,s),(28,264)); d=ImageDraw.Draw(A)
d.text((44,890),"Last kill: Kresh  ·  next: Lord Cobrahn",font=F(15),fill=DIM)
d.rectangle([1020,200,1462,914],fill=PANEL+(255,))
header(d,1040,262,1.0); d.text((1040,306),"Bosses",font=F(16*s,'SemiBold'),fill=GOLD)
y=boss_list(d,1040,342,s,400); d.line([1040,y+6,1440,y+6],fill=(60,70,90),width=2); quests(d,1040,y+20,s)
x0,y0=1893,885
d.text((x0,y0),"Wailing Caverns",font=F(18.7),fill=GOLD); d.text((x0+190,y0+3),"2 of 8 bosses",font=F(15),fill=DIM)
d.line([x0,y0+30,x0+380,y0+30],fill=GOLD+(160,),width=2); y=y0+40
for i,(n,l,c,p) in enumerate(BOSSES):
    st='dead' if i<KILLED else ('next' if i==KILLED else 'live')
    boss_pin(d,x0+12,y+12,i+1,1.05,st)
    d.text((x0+34,y),n,font=F(16,'SemiBold' if st=='next' else 'Regular'),fill=DIM if st=='dead' else TXT,stroke_width=2,stroke_fill=(0,0,0))
    d.text((x0+375,y),str(l),font=F(15),fill=DIM,anchor='ra'); y+=29
label(A,"D  Real Wailing Caverns route (schematic)"); SAVE(A,'out_wc2_D.png')
zoom(OPEN('out_wc2_D.png'),(28,190,1470,920),1.3).convert('RGB').save('out_wc2_D_zoom.png')
# path: last kill Kresh -> Lord Serpentis
W,H=980,650; HD=int(40*s)
base=Image.new('RGBA',(W,H+HD),PANEL+(255,)); base.alpha_composite(cave2(W,H,s,pins=False),(0,HD)); PL=pin_layer(W,H,s)
r=route('kpool','crag'); pts=[(N[k][0]*W,N[k][1]*H+HD) for k in r]; pts[-1]=(.81*W,.25*H+HD)
segs=[]; tot=0
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    L=math.hypot(x2-x1,y2-y1); segs.append((x1,y1,x2,y2,L,tot)); tot+=L
def at(t):
    for x1,y1,x2,y2,L,o in segs:
        if t<=o+L: f=(t-o)/L; return x1+(x2-x1)*f,y1+(y2-y1)*f,math.atan2(y2-y1,x2-x1)
def chevron(d,x,y,a,r,col):
    w=int(3*s)
    for off in (-5*s,5*s):
        cx,cy=x+math.cos(a)*off,y+math.sin(a)*off
        p2=(cx,cy)
        for q in ((cx+math.cos(a+2.55)*r,cy+math.sin(a+2.55)*r),(cx+math.cos(a-2.55)*r,cy+math.sin(a-2.55)*r)):
            d.line([q,p2],fill=col,width=w)
            for e in (q,p2): d.ellipse([e[0]-w/2,e[1]-w/2,e[0]+w/2,e[1]+w/2],fill=col)
frames=[]; GAP=34*s
for k in range(12):
    im=base.copy(); d=ImageDraw.Draw(im); t=26*s+(k/12)*GAP
    while t<tot-26*s:
        x,y,a=at(t); chevron(d,x,y,a,7*s,GOLD); t+=GAP
    im.alpha_composite(PL,(0,HD)); d=ImageDraw.Draw(im)
    x,y=.81*W,.25*H+HD; d.polygon([(x,y-22*s),(x+22*s,y),(x,y+22*s),(x-22*s,y)],outline=GOLD,width=int(2*s))
    d.rectangle([0,0,W,HD],fill=(10,18,32,255))
    d.text((14,20*s),"From  Kresh (last kill)",font=F(14*s),fill=TXT,anchor='lm')
    tx=14+d.textlength("From  Kresh (last kill)",font=F(14*s))+10; d.polygon([(tx,17*s),(tx+12,17*s),(tx+6,24*s)],fill=DIM)
    d.text((W/2+20,20*s),"To  Lord Serpentis",font=F(14*s,'SemiBold'),fill=GOLD,anchor='lm')
    d.text((W-14,20*s),"Clear ×",font=F(13*s),fill=DIM,anchor='rm')
    frames.append(im.convert('RGB'))
frames[0].save('out_wc2_path.gif',save_all=True,append_images=frames[1:],duration=90,loop=0); frames[0].save('out_wc2_path.png')
print(r)
