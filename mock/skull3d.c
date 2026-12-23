// A sculpted skull and crossbones (user Dec 23 08:51: "something scary/less
// cartoony"). Original: signed-distance shapes, ray marched, lit.
//   gcc -O3 -march=native -ffast-math -fopenmp mock/skull3d.c -o /tmp/sk/s -lm
//   /tmp/sk/s out.raw size jaw(0-1) mat(0 bone,1 iron,2 pale) bonesmat(0,1,2,3 gold) eyes(0 none,1 ember,2 blue,3 red) horns(0/1) bones(0/1)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{float x,y,z;}V; typedef float F;
static V v(F x,F y,F z){V a={x,y,z};return a;} static V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static V sb(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} static V mu(V a,F s){return v(a.x*s,a.y*s,a.z*s);}
static F dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static F ln(V a){return sqrtf(dt(a,a));} static V nm(V a){return mu(a,1/ln(a));} static F cl(F x,F a,F b){return x<a?a:x>b?b:x;} static F mx(F a,F b){return a>b?a:b;} static F mn(F a,F b){return a<b?a:b;}
static F sm(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);} static F mixf(F a,F b,F t){return a+(b-a)*t;} static V mixv(V a,V b,F t){return ad(mu(a,1-t),mu(b,t));}
static F su(F a,F b,F k){F h=cl(.5f+.5f*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h);} static F ss(F a,F b,F k){return -su(-a,b,k);}   // union; a minus b
static F el(V p,V c,V r){V q=sb(p,c);F a=ln(v(q.x/r.x,q.y/r.y,q.z/r.z)),b=ln(v(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z)));return b>1e-6f?a*(a-1)/b:-r.x;}
static F cap(V p,V a,V b,F r1,F r2){V pa=sb(p,a),ba=sb(b,a);F h=cl(dt(pa,ba)/dt(ba,ba),0,1);return ln(sb(pa,mu(ba,h)))-mixf(r1,r2,h);}
static F hs(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static F ns(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);F a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define H(i,j,k) hs(X+i,Y+j,Z+k)
return mixf(mixf(mixf(H(0,0,0),H(1,0,0),a),mixf(H(0,1,0),H(1,1,0),a),b),mixf(mixf(H(0,0,1),H(1,0,1),a),mixf(H(0,1,1),H(1,1,1),a),b),c);}
static F fb(V p){return .5f*ns(p)+.25f*ns(mu(p,2.03f))+.125f*ns(mu(p,4.1f))+.0625f*ns(mu(p,8.3f));}
static F jaw=.2f;static int sigil=0;static int mat=0,bmat=0,eyes=0,horns=0,bones=1;static __thread int part;
static V rot(V p,F a){return v(p.x*cosf(a)-p.y*sinf(a),p.x*sinf(a)+p.y*cosf(a),p.z);}
static V tilt(V p){F a=.16f;return v(p.x,p.y*cosf(a)+p.z*sinf(a),-p.y*sinf(a)+p.z*cosf(a));}
static F tooth(V p,V c,V r,F rd){V q=sb(p,c);F x=fabsf(q.x)-r.x,y=fabsf(q.y)-r.y,z=fabsf(q.z)-r.z;return ln(v(mx(x,0),mx(y,0),mx(z,0)))+mn(mx(x,mx(y,z)),0)-rd;}
// one tooth of an arch: at angle a on a circle R about z0, turned to face out, narrower toward its tip (tp) which points down
static F tth(V p,F a,F R,F z0,F y,F l,F tp){V q=sb(p,v(R*sinf(a),y,z0+R*cosf(a)));F c=cosf(a),s=sinf(a);q=v(q.x*c-q.z*s,q.y,q.x*s+q.z*c);F t=cl(-q.y/l,-1,1),w=1-tp*.5f*(t+.4f);if(w<.25f)w=.25f;q.x/=w;q.z-=.012f*t;return tooth(q,v(0,0,0),v(.032f,l-.015f,.020f),.015f)*.7f;}
static F skull(V P){V p=v(fabsf(P.x),P.y,P.z);
 F d=el(p,v(0,.42f,-.12f),v(.80f,.72f,.92f));
 d=su(d,el(p,v(0,.24f,.42f),v(.60f,.34f,.36f)),.18f);
 d=ss(d,el(p,v(1.02f,.16f,.30f),v(.30f,.40f,.42f)),.14f);                                    // temples
 d=su(d,el(p,v(0,-.46f,.36f),v(.45f,.46f,.42f)),.14f);                                       // upper jaw
 d=su(d,cap(p,v(.10f,.05f,.79f),v(.58f,.24f,.55f),.10f,.12f),.09f);                          // brow, low in the middle
 d=su(d,cap(p,v(.25f,-.42f,.62f),v(.64f,-.24f,.38f),.10f,.12f),.10f);                        // cheekbone
 d=su(d,cap(p,v(.64f,-.24f,.38f),v(.76f,-.10f,-.15f),.10f,.06f),.06f);
 d=su(d,cap(p,v(.62f,.18f,.50f),v(.66f,-.22f,.38f),.08f,.09f),.07f);                         // outer rim of the socket
 V q=sb(p,v(.335f,-.075f,.80f));q=rot(q,-.30f);d=ss(d,el(q,v(0,0,0),v(.255f,.205f,.52f)),.05f); // sockets
 V n=sb(p,v(.075f,-.40f,.85f));n=rot(n,.30f);d=ss(d,el(n,v(0,0,0),v(.075f,.175f,.34f)),.03f);   // nose
 d=ss(d,el(p,v(.60f,-.68f,.42f),v(.17f,.26f,.34f)),.10f);
 d=su(d,el(p,v(0,-.12f,.10f),v(.56f,.44f,.34f)),.03f);                                    // hollow cheeks
 d=su(d,el(p,v(0,-.70f,.42f),v(.395f,.155f,.345f)),.07f);                                    // the gum the teeth sit in
 for(int i=0;i<5;i++)d=su(d,tth(p,.137f+i*.272f,.372f,.385f,-.850f,i==2?.140f:i>2?.090f:.112f,i==2?.85f:.22f),.016f);
 F J=-.06f-jaw*.34f;V j=v(p.x,p.y-J,p.z+jaw*.10f);
 F m=el(j,v(0,-1.19f,.52f),v(.27f,.15f,.20f));
 m=su(m,cap(j,v(.20f,-1.17f,.54f),v(.56f,-.92f,.02f),.115f,.11f),.09f);
 m=su(m,cap(v(p.x,p.y,p.z),v(.56f,-.92f+J,.02f-jaw*.1f),v(.66f,-.26f,-.10f),.10f,.075f),.08f);
 m=su(m,el(j,v(0,-1.075f,.42f),v(.36f,.10f,.325f)),.07f);
 for(int i=0;i<5;i++)m=su(m,tth(v(j.x,-j.y,j.z),.128f+i*.262f,.338f,.385f,.965f,i==2?.115f:.090f,i==2?.7f:.18f),.014f);
 d=mn(d,m);
 if(horns){V a=v(.48f,.74f,.25f),b=v(.98f,.98f,.22f),c=v(1.26f,1.34f,.28f),e=v(1.20f,1.86f,.46f);F h=su(cap(p,a,b,.20f,.145f),su(cap(p,b,c,.145f,.095f),cap(p,c,e,.095f,.012f),.05f),.07f);h+=.012f*sinf(26*(p.x+p.y*.6f));d=su(d,h,.07f);}
 return d+.018f*(fb(mu(P,4))-.45f)+.006f*(ns(mu(P,24))-.5f);}
static F bone(V p,F a){p=rot(sb(p,v(0,-.62f,-.62f)),a);p.x=fabsf(p.x);F L=1.55f;F s=cap(p,v(0,0,0),v(L,0,0),.115f,.135f);s=su(s,ln(sb(p,v(L+.05f,.125f,0)))-.185f,.09f);s=su(s,ln(sb(p,v(L+.02f,-.125f,0)))-.17f,.09f);return s+.020f*(fb(mu(p,4))-.45f);}
static F mp(V P){V T=tilt(P);F a=skull(T);part=0;F thr=el(T,v(0,-.80f-jaw*.12f,-.02f),v(.55f,.46f+jaw*.12f,.22f));if(thr<a){a=thr;part=2;}if(bones){F b=mn(bone(P,.60f),bone(v(P.x,P.y,P.z+.27f),-.60f));if(b<a){part=1;return b;}}return a;}
static V nrm(V p){F e=.0025f;return nm(v(mp(v(p.x+e,p.y,p.z))-mp(v(p.x-e,p.y,p.z)),mp(v(p.x,p.y+e,p.z))-mp(v(p.x,p.y-e,p.z)),mp(v(p.x,p.y,p.z+e))-mp(v(p.x,p.y,p.z-e))));}
static F sh(V o,V d){F r=1,t=.03f;for(int i=0;i<40&&t<3;i++){F h=mp(ad(o,mu(d,t)));if(h<.001f)return 0;r=mn(r,9*h/t);t+=cl(h,.02f,.2f);}return r;}
static F ao(V p,V n){F o=0,s=1;for(int i=1;i<=6;i++){F h=.045f*i;o+=(h-mp(ad(p,mu(n,h))))*s;s*=.82f;}return cl(1-1.5f*o,0,1);}
// an upside-down pentagram on the forehead: 1 glowing, 2 glowing in a circle, 3 painted blood (Dec 23 09:30)
static F star(V t){F x=t.x,y=t.y-.60f,R=.40f,b=9;if(t.z<0)return 9;for(int k=0;k<5;k++){F a=-1.5707963f+k*1.2566371f,e=a+2.5132741f;F ax=R*cosf(a),ay=R*sinf(a),bx=R*cosf(e)-ax,by=R*sinf(e)-ay,h=cl(((x-ax)*bx+(y-ay)*by)/(bx*bx+by*by),0,1);b=mn(b,hypotf(x-ax-bx*h,y-ay-by*h));}if(sigil==2)b=mn(b,fabsf(hypotf(x,y)-R*1.02f));return b;}
int main(int c,char**a){int N=atoi(a[2]);jaw=atof(a[3]);mat=atoi(a[4]);bmat=atoi(a[5]);eyes=atoi(a[6]);horns=atoi(a[7]);bones=atoi(a[8]);if(c>9)sigil=atoi(a[9]);
 unsigned char*O=calloc(N*N,4);V ec=eyes==1?v(1,.42f,.06f):eyes==2?v(.22f,.62f,1):v(1,.08f,.05f);
#pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<N;y++)for(int x=0;x<N;x++){F A=0;V S=v(0,0,0);for(int k=0;k<4;k++){F u=((x+.25f+.5f*(k&1))/N-.5f)*4.3f,w=(.5f-(y+.25f+.5f*(k>>1))/N)*4.3f-.12f;V ro=v(u*.86f,w*.86f-.12f,5),rd=nm(v(u*.028f,w*.028f+.012f,-1));F t=2.5f;int hit=0;for(int i=0;i<320;i++){F h=mp(ad(ro,mu(rd,t)));if(h<.0009f){hit=1;break;}t+=h*.42f;if(t>8)break;}
  if(!hit)continue;V p=ad(ro,mu(rd,t));mp(p);int pt=part;if(pt==2){S=ad(S,v(.045f,.03f,.03f));A+=1;continue;}V n=nrm(p);int M=pt?bmat:mat;F oc=ao(p,n);
  V L1=nm(v(-.62f,1.0f,.52f)),L2=nm(v(.95f,.15f,-.30f));F d1=mx(dt(n,L1),0)*sh(ad(p,mu(n,.01f)),L1),d2=powf(mx(dt(n,L2),0),1.3f);
  F f=fb(mu(p,3.1f)),g=fb(ad(mu(p,7),v(9,3,1)));V al;F sp=.12f,gl=18;
  F cr=fabsf(fb(ad(mu(p,2.3f),v(4,7,2)))-.47f);F crack=1-sm(.002f,.013f,cr);crack*=sm(.44f,.58f,ns(ad(mu(p,1.7f),v(3,1,8))));
  if(M==0||M==2){al=mixv(M==2?v(.26f,.29f,.36f):v(.27f,.165f,.085f),M==2?v(.72f,.80f,.92f):v(.80f,.65f,.42f),sm(.30f,.66f,f*.6f+g*.5f));al=mixv(M==2?v(.02f,.03f,.06f):v(.045f,.02f,.01f),al,sm(.30f,.92f,oc));al=mu(al,1-.80f*crack);}
  else if(M==1){al=mixv(v(.022f,.025f,.033f),v(.085f,.092f,.115f),sm(.3f,.65f,f));sp=1.3f;gl=26;al=mu(al,1-.6f*crack);}
  else {al=mixv(v(.30f,.095f,.002f),v(.95f,.36f,.004f),sm(.25f,.6f,f*.5f+g*.5f));al=mixv(v(.12f,.05f,.0f),al,sm(.15f,.8f,oc));sp=.9f;gl=30;}
  V hv=nm(sb(L1,rd));F s1=powf(mx(dt(n,hv),0),gl)*sp*sh(ad(p,mu(n,.01f)),L1);
  V C=v(al.x*(d1*1.75f+.045f*oc+d2*.40f*oc),al.y*(d1*1.62f+.055f*oc+d2*.55f*oc),al.z*(d1*1.38f+.085f*oc+d2*.95f*oc));C=ad(C,mu(v(1,.93f,.8f),s1));if(M==1)C=ad(C,mu(v(.45f,.55f,.75f),d2*.38f*oc));
  if(eyes&&!pt)for(int s=-1;s<=1;s+=2){V E=v(s*.33f,-.16f,.50f);V l=sb(E,p);F r=ln(l);V tp=tilt(p);F q=ln(v((fabsf(tp.x)-.335f)/.20f,(tp.y+.075f)/.15f,0));F in=(tp.z<.70f)?1-sm(.10f,.95f,q):0;C=ad(C,mu(ec,in*in*1.1f));F core=(tp.z<.70f)?1-sm(.12f,.46f,q):0;C=ad(C,mu(ad(ec,v(.35f,.30f,.18f)),core*2.2f));C=ad(C,v(al.x*ec.x*.016f/(r*r+.03f),al.y*ec.y*.016f/(r*r+.03f),al.z*ec.z*.016f/(r*r+.03f)));}
  if(sigil&&!pt){V t2=tilt(p);F q=star(t2)+.016f*(ns(mu(p,sigil>=3?17:9))-.5f);if(sigil>=3){int W=sigil==4;F k=1-sm(W?.046f:.034f,W?.070f:.056f,q);for(int i=0;i<4;i++){F X=(i-1.5f)*.17f+.03f,L=(W?.17f:.10f)+(W?.22f:.10f)*hs(i,3,1);F tp=.60f-.22f+fabsf(X)*.5f;F dr=fabsf(t2.x-X-(W?.012f*sinf(t2.y*19+i):0))-(W?.026f:.017f);if(W){F bl=hypotf(t2.x-X,t2.y-(tp-L))-.040f;if(t2.z>0)k=mx(k,1-sm(0,.02f,bl));}if(t2.z>0&&t2.y<tp&&t2.y>tp-L)k=mx(k,1-sm(0,.02f,dr));}F li=.30f*d1+.05f+.10f*d2;C=mixv(C,W?v(.10f+1.15f*li,.006f*li,.008f*li):v(.80f*li,.004f*li,.004f*li),k);C=ad(C,mu(v(1,.7f,.6f),k*s1*(W?4.f:1.2f)));}
   else{F k=1-sm(.030f,.050f,q),co=1-sm(.0f,.026f,q),gw=expf(-mx(q-.035f,0)*13);F bu=1-sm(.040f,.105f,q);C=mu(C,1-.72f*bu);C=mixv(C,v(.02f,0,0),k);C=ad(C,v(.92f*k+.6f*co+.10f*gw,.004f*k+.035f*co,.004f*k+.018f*co));}}
  C=v(C.x/(1+.35f*C.x),C.y/(1+.35f*C.y),C.z/(1+.35f*C.z));S=ad(S,v(powf(cl(C.x,0,1),.4545f),powf(cl(C.y,0,1),.4545f),powf(cl(C.z,0,1),.4545f)));A+=1;}
  unsigned char*q=O+4*(y*N+x);if(A>0){q[0]=255*S.x/A;q[1]=255*S.y/A;q[2]=255*S.z/A;q[3]=255*A/4;}}
 FILE*f=fopen(a[1],"wb");fwrite(O,4,N*N,f);fclose(f);return 0;}
