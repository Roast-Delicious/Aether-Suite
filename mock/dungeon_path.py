import math
src=open('dm.py').read().split("s=1.55")[0]; exec(src)
from collections import deque
G={}
for a,b in TUN: G.setdefault(a,[]).append(b); G.setdefault(b,[]).append(a)
def route(a,b):
    prev={a:None}; q=deque([a])
    while q:
        n=q.popleft()
        for m in G[n]:
            if m not in prev: prev[m]=n; q.append(m)
    p=[b]
    while prev[p[-1]]: p.append(prev[p[-1]])
    return p[::-1]
W,H=980,650; s=1.55
FROM,TO='pool','serp'   # last kill Kresh -> Lord Serpentis (6)
pts=[(CH[k][0]*W,CH[k][1]*H) for k in route(FROM,TO)]
pts[0]=(.46*W,.53*H); pts[-1]=(.84*W,.38*H)
segs=[]; tot=0
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    L=math.hypot(x2-x1,y2-y1); segs.append((x1,y1,x2,y2,L,tot)); tot+=L
def at(t):
    for x1,y1,x2,y2,L,o in segs:
        if t<=o+L: f=(t-o)/L; return x1+(x2-x1)*f,y1+(y2-y1)*f,math.atan2(y2-y1,x2-x1)
def chevron(d,x,y,a,r,col):
    for off in (-5*s,5*s):   # flat double chevron
        cx,cy=x+math.cos(a)*off,y+math.sin(a)*off
        p1=(cx+math.cos(a+2.55)*r,cy+math.sin(a+2.3)*r); p2=(cx,cy); p3=(cx+math.cos(a-2.55)*r,cy+math.sin(a-2.3)*r)
        w=int(3*s)
        for q in (p1,p3):
            d.line([q,p2],fill=col,width=w)
            for e in (q,p2): d.ellipse([e[0]-w/2,e[1]-w/2,e[0]+w/2,e[1]+w/2],fill=col)
HD=int(40*s)
base=Image.new('RGBA',(W,H+HD),PANEL+(255,)); base.alpha_composite(cave(W,H,s),(0,HD))
pts=[(x,y+HD) for x,y in pts]
segs=[]; tot=0
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    L=math.hypot(x2-x1,y2-y1); segs.append((x1,y1,x2,y2,L,tot)); tot+=L
frames=[]
GAP=34*s
for k in range(12):
    im=base.copy(); d=ImageDraw.Draw(im)
    t=22*s+(k/12)*GAP
    while t<tot-24*s:
        x,y,a=at(t); fade=min(1,(t)/(60*s))
        chevron(d,x,y,a,7*s,(255,176,0,int(255*fade))); t+=GAP
    # the picked boss: gold outline (picked, not a quest ring)
    x,y=.84*W,.38*H+HD
    d.polygon([(x,y-22*s),(x+22*s,y),(x,y+22*s),(x-22*s,y)],outline=GOLD,width=int(2*s))
    # header strip
    d.rectangle([0,0,W,40*s],fill=(10,18,32,235))
    d.text((14,20*s),"From  Kresh (last kill)",font=F(14*s),fill=TXT,anchor='lm')
    tx=14+d.textlength("From  Kresh (last kill)",font=F(14*s))+10; d.polygon([(tx,17*s),(tx+12,17*s),(tx+6,24*s)],fill=DIM)
    d.text((W/2+20,20*s),"To  Lord Serpentis",font=F(14*s,'SemiBold'),fill=GOLD,anchor='lm')
    d.text((W-14,20*s),"Clear ×",font=F(13*s),fill=DIM,anchor='rm')
    d.text((14,H+HD-14),"Click a boss to get there; click the map to say \"I'm here\".",font=F(13*s),fill=DIM,anchor='lb')
    frames.append(im.convert('RGB'))
frames[0].save('out_dm_path.gif',save_all=True,append_images=frames[1:],duration=90,loop=0)
frames[0].save('out_dm_path.png')
