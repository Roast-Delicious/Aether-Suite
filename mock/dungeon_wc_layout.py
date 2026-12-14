# Wailing Caverns, researched layout (Dec 14): schematic from Icy Veins' route, Warcraft
# Wiki (subzones + walkthrough, Winding Chasm page) and Millenium. Not to scale.
import math
from collections import deque
exec(open('dm.py').read().split("s=1.55")[0])
N={'ent':(.09,.84),'wind':(.20,.72),'gw':(.28,.56),'gully':(.38,.58),'ge':(.50,.62),'kpool':(.13,.40),
   'climb':(.09,.24),'pit':(.24,.15),'isl':(.47,.33),'wc1':(.60,.74),'wc2':(.70,.60),'pyt':(.62,.47),
   'wc3':(.70,.36),'skum':(.78,.46),'crag':(.84,.22),'verd':(.92,.14),'dpool':(.84,.70)}
EDGES=[('ent','wind'),('wind','gw'),('gw','gully'),('gully','ge'),('gw','kpool'),('kpool','climb'),('climb','pit'),
       ('gully','isl'),('ge','wc1'),('wc1','wc2'),('wc2','pyt'),('pyt','wc3'),('wc3','skum'),('skum','crag'),
       ('crag','verd'),('dpool','ge')]
DROPS=[('pit','gully'),('verd','dpool')]          # one-way jumps
ROOMS=[('ent',.05,.045),('gully',.17,.13),('kpool',.07,.06),('pit',.10,.075),('isl',.085,.07),('pyt',.055,.05),
       ('skum',.055,.05),('crag',.11,.10),('dpool',.06,.05),('wc1',.04,.04)]
POOLS=[('kpool',.055,.045),('isl',.075,.06),('dpool',.05,.04)]
RIVER=['kpool','gw','gully','ge','dpool']
B2=[('Lady Anacondra',20,(.33,.49)),('Kresh',20,(.13,.41)),('Lord Cobrahn',20,(.24,.14)),('Lord Pythas',21,(.62,.46)),
    ('Skum',21,(.78,.46)),('Lord Serpentis',21,(.81,.25)),('Verdan the Everliving',21,(.91,.15)),('Mutanus the Devourer',22,(.47,.31))]
ANA=[(.25,.50),(.41,.47),(.47,.55)]               # her other torch rings
AREAS=[('Screaming Gully',(.38,.76)),('Pit of Fangs',(.24,.04)),("Dreamer's Rock",(.47,.20)),('Winding Chasm',(.70,.84)),
       ('Crag of the Everliving',(.84,.035))]
def cave2(w,h,s,killed=2,pins=True):
    S=2; W,H=w*S,h*S; im=Image.new('RGBA',(W,H),PANEL+(255,)); d=ImageDraw.Draw(im)
    P=lambda k:(N[k][0]*W,N[k][1]*H)
    for a,b in EDGES: d.line([P(a),P(b)],fill=ROCK,width=int(24*s*S),joint='curve')
    for k in N: x,y=P(k); r=12*s*S; d.ellipse([x-r,y-r,x+r,y+r],fill=ROCK)
    for k,rx,ry in ROOMS: x,y=P(k); d.ellipse([x-rx*W,y-ry*H,x+rx*W,y+ry*H],fill=ROCK2 if k in('gully','crag') else ROCK)
    d.line([P(k) for k in RIVER],fill=WATER,width=int(10*s*S),joint='curve')
    for k,rx,ry in POOLS: x,y=P(k); d.ellipse([x-rx*W,y-ry*H,x+rx*W,y+ry*H],fill=WATER)
    x,y=P('isl'); d.ellipse([x-.03*W,y-.035*H,x+.03*W,y+.035*H],fill=ROCK2)
    im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
    Q=lambda k:(N[k][0]*w,N[k][1]*h)
    for a,b in DROPS:                               # dashed drop with an arrowhead
        (x1,y1),(x2,y2)=Q(a),Q(b); L=math.hypot(x2-x1,y2-y1); n=int(L/(10*s))
        for i in range(0,n,2):
            f1,f2=i/n,min(1,(i+1)/n); d.line([x1+(x2-x1)*f1,y1+(y2-y1)*f1,x1+(x2-x1)*f2,y1+(y2-y1)*f2],fill=DIM,width=int(2*s))
        a=math.atan2(y2-y1,x2-x1); ex,ey=x2-math.cos(a)*14*s,y2-math.sin(a)*14*s
        d.polygon([(ex,ey),(ex-math.cos(a-.5)*9*s,ey-math.sin(a-.5)*9*s),(ex-math.cos(a+.5)*9*s,ey-math.sin(a+.5)*9*s)],fill=DIM)
        mx,my=(x1+x2)/2,(y1+y2)/2; d.text((mx+8*s,my),"jump",font=F(11*s),fill=DIM,anchor='lm')
    for t,(x,y) in AREAS: d.text((x*w,y*h),t,font=F(11.5*s),fill=(120,130,148),anchor='mm')
    ex,ey=Q('ent'); d.ellipse([ex-9*s,ey-9*s,ex+9*s,ey+9*s],outline=GREEN,width=max(2,int(2.5*s)))
    d.text((ex,ey+20*s),"Entrance",font=F(12*s,'SemiBold'),fill=GREEN,anchor='mm')
    qx,qy=ex+24*s,ey-16*s                          # Naralex's disciple: starts the escort
    d.ellipse([qx-9*s,qy-9*s,qx+9*s,qy+9*s],fill=NAVY,outline=GOLD,width=max(2,int(2*s)))
    d.text((qx,qy),"!",font=F(12*s,'Bold'),fill=GOLD,anchor='mm')
    if pins: im.alpha_composite(pin_layer(w,h,s,killed))
    return im
def pin_layer(w,h,s,killed=2):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for x,y in ANA:
        if killed<1: diamond(d,x*w,y*h,7*s,None,BLUE,max(1,int(1.5*s)))
    for i,(n,l,(x,y)) in enumerate(B2):
        boss_pin(d,x*w,y*h,i+1,s,'dead' if i<killed else ('next' if i==killed else 'live'))
    return im
# routing (one-way drops count only forward)
G={}
for a,b in EDGES: G.setdefault(a,[]).append(b); G.setdefault(b,[]).append(a)
for a,b in DROPS: G.setdefault(a,[]).append(b)
def route(a,b):
    prev={a:None}; q=deque([a])
    while q:
        n=q.popleft()
        for m in G.get(n,[]):
            if m not in prev: prev[m]=n; q.append(m)
    p=[b]
    while prev[p[-1]]: p.append(prev[p[-1]])
    return p[::-1]
