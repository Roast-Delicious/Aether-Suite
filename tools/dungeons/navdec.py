# Decoder for ForeverDB_Nav tiles (port of tools/navmesh/NavMesh_reference.lua, GPL-3.0 data).
import re, sys
B64="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
DEC={c:i for i,c in enumerate(B64)}
def num(s,p,n):
    v=0;m=1
    for k in range(n): v+=DEC[s[p+k]]*m; m*=64
    return v
def load(path, inst):
    src=open(path).read()
    i=src.index("ForeverDBNav[%d] = {"%inst); j=src.find("\nForeverDBNav[",i+10); blk=src[i:j if j>0 else None]
    o=float(re.search(r"o = ([\d.]+)",blk).group(1)); T=float(re.search(r"tile = ([\d.]+)",blk).group(1))
    tiles=dict(re.findall(r'\["(\d+_\d+)"\]="([^"]*)"',blk))
    return o,T,tiles
def decode(o,T,key,s):
    tx,ty=map(int,key.split('_')); X1,Y1=o-ty*T,o-tx*T
    s=s; p=0
    nv,np_,zb=num(s,0,3),num(s,3,3),num(s,6,3)-2048
    iw=3 if nv>4095 else 2; p=9
    V=[]
    for k in range(nv):
        V.append((X1-num(s,p,2)/2, Y1-num(s,p+2,2)/2, zb+num(s,p+4,3)/2)); p+=7
    P=[]
    for k in range(np_):
        h=DEC[s[p]]; p+=1; area,n=h%4,h//4+3
        idx=[]
        for j in range(n): idx.append(num(s,p,iw)); p+=iw
        P.append((area,[V[i] for i in idx],(X1,Y1,T)))
    return P
def polys(path,inst):
    o,T,tiles=load(path,inst); out=[]
    for k,s in tiles.items(): out+=decode(o,T,k,s)
    return out
if __name__=="__main__":
    P=polys(sys.argv[1],int(sys.argv[2])); xs=[v[0] for a,p,*_ in P for v in p]; ys=[v[1] for a,p,*_ in P for v in p]; zs=[v[2] for a,p,*_ in P for v in p]
    print(len(P),"polys","X",min(xs),max(xs),"Y",min(ys),max(ys),"Z",min(zs),max(zs))
