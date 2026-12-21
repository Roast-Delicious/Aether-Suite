# AetherFrames 1.24.0 (Dec 21, user picked C of mock/threat_rims.py; 13:04
# "Everything stays solid. We rework the threat indicator"): frames never
# fade; the rim of your crest (your pet's, your party's) shows the threat
# state and the target's gem shows your %.
#   safe dark | close (80%+) slow amber pulse | pull (1) fast amber->red |
#   pulled: one bright red flash, then solid red (3) | losing (2) fast
#   dark-red pulse | lost: one blue flash | hidden levels drive the layers
#   through curves (no "close", no flashes)
import math, sys
exec(open('frames_aura_test.py').read().split("def icons")[0])
L.execute(r'''
AetherFramesPet.shown=true
TH={}; PCT=nil
UnitThreatSituation=function(u,m) if m then return TH["T"] end return TH[u] end
UnitDetailedThreatSituation=function(u,m) return false, TH["T"], PCT, PCT, 0 end
CLOCK=1000; GetTime=function() return CLOCK end
C_CurveUtil={CreateCurve=function() local c={pts={}}
  function c:AddPoint(x,y) self.pts[#self.pts+1]={x,y} end
  function c:ClearPoints() self.pts={} end
  function c:Evaluate(x) if getmetatable(x)==SM then x=x.v end
    local p=self.pts; if x<=p[1][1] then return p[1][2] end
    for i=2,#p do if x<=p[i][1] then local a,b=p[i-1],p[i]; return a[2]+(b[2]-a[2])*(x-a[1])/(b[1]-a[1]) end end
    return p[#p][2] end
  return c end}
AetherFramesPlayer.faceMode="3d"; AetherFramesPet.faceMode="3d"
function STEP(sec) for i=1,math.floor(sec/0.02+0.5) do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02) end end
-- min and max of a rim layer over sec seconds (after a settle)
function RANGE(f, k, sec)
  STEP(0.3); local mn,mx=9,-9
  for i=1,math.floor(sec/0.02) do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02)
    local a=f.rimFX[k].alpha or 0; mn=math.min(mn,a); mx=math.max(mx,a) end
  return mn, mx
end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
P, PET, T = 'AetherFramesPlayer', 'AetherFramesPet', 'AetherFramesTarget'
def rng(f, k, sec=3.2):
    return tuple(round(v, 2) for v in E('{RANGE(%s, "%s", %s)}' % (f, k, sec)).values())
def state(f): return E(f + '.threatState')

# frames are solid, always
L.execute('STEP(0.3)')
check(E(P + '.curAlpha') == 1 and E(T + '.curAlpha') == 1, "out of combat: frames solid (no fading)")
check(E('AetherFramesDB.alpha') is None and E('AetherFramesDB.aggroFade') is None, "old fade settings removed from the saved settings")

# out of combat: no threat, nothing on the rims, no gem
L.execute('TH={}; PCT=nil; STEP(0.5)')
check(state(P) == "none" and rng(P, "red") == (0, 0) and rng(P, "amber") == (0, 0), "no threat: plain dark rim (%s)" % state(P))
check(not E(T + '.threatGem.shown'), "no threat: no gem on the target")

# safe: fighting, Steve tanking, you low
L.execute('TH={player=0, pet=3, T=0}; PCT=40; STEP(0.5)')
check(state(P) == "safe" and rng(P, "amber") == (0, 0) and rng(P, "red") == (0, 0), "40%: safe, dark rim")
check(state(PET) == "aggro" and rng(PET, "red") == (1, 1), "Steve tanking: his rim solid red")
check(E(T + '.threatGem.shown') and E(T + '.threatGem.text.text') == "40", "gem shows your % (40)")

# close: slow amber pulse
L.execute('PCT=85; STEP(0.5)')
mn, mx = rng(P, "amber")
check(state(P) == "close" and mn < 0.35 and mx > 0.7 and rng(P, "red") == (0, 0), "85%%: slow amber pulse (%.2f-%.2f), no red" % (mn, mx))
L.execute('SAMP={}; for i=1,320 do CLOCK=CLOCK+0.01; EV.scripts.OnUpdate(EV,0.01); SAMP[i]=AetherFramesPlayer.rimFX.amber.alpha end')
s = [E('SAMP')[i] for i in range(1, 321)]
peaks = sum(1 for i in range(1, 319) if s[i] > s[i - 1] and s[i] >= s[i + 1])
check(peaks == 2, "close: a slow pulse, 1.6 s (2 peaks in 3.2 s: %d)" % peaks)
gc = list(E(T + '.threatGem.ring.vc').values())[:3]
check([round(v, 2) for v in gc] == [1.0, 0.5, 0.12], "gem amber while you're close (%s)" % gc)

# about to pull: fast amber->red
L.execute('TH={player=1, pet=2, T=1}; PCT=98; STEP(0.5)')
amn, amx = rng(P, "amber"); rmn, rmx = rng(P, "red")
check(state(P) == "pull" and amx > 0.9 and rmx > 0.9 and amn < 0.1 and rmn < 0.1, "out-threatened the tank: fast amber<->red")
L.execute('SAMP={}; for i=1,320 do CLOCK=CLOCK+0.01; EV.scripts.OnUpdate(EV,0.01); SAMP[i]=AetherFramesPlayer.rimFX.red.alpha end')
s = [E('SAMP')[i] for i in range(1, 321)]
peaks = sum(1 for i in range(1, 319) if s[i] > s[i - 1] and s[i] >= s[i + 1])
check(peaks in (6, 7), "pull: a fast pulse, 0.5 s (6-7 peaks in 3.2 s: %d)" % peaks)

# pulled: one bright flash, then solid red
L.execute('TH={player=3, pet=0, T=3}; PCT=100; STEP(0.1)')
w = E(P + '.rimFX.red.vc')
check(state(P) == "aggro" and E(P + '.rimFX.red.alpha') == 1 and w[2] > 0.5, "pulled: red rim, bright flash at first (green %.2f)" % w[2])
check(E(P + '.threatHalo.alpha') > 0.6, "pulled: the halo flashes too (%.2f)" % E(P + '.threatHalo.alpha'))
L.execute('STEP(1.0)')
w = E(P + '.rimFX.red.vc')
check(abs(w[2] - 0.20) < 0.02 and rng(P, "red") == (1, 1), "then solid red, flash gone")
check(E(T + '.threatGem.text.text') == "100" and [round(v, 2) for v in list(E(T + '.threatGem.ring.vc').values())[:3]] == [0.92, 0.2, 0.18], "gem red at 100")

# losing: fast dark-red pulse (no new flash: it was already on you)
L.execute('TH={player=2, pet=3, T=2}; STEP(0.1)')
check(E(P + '.lostAt') is None or E(P + '.lostAt') < E('CLOCK') - 1, "2 after 3: no 'lost' flash (still on you)")
mn, mx = rng(P, "red")
check(state(P) == "losing" and mn < 0.4 and mx > 0.95, "losing it: red pulses dark to bright (%.2f-%.2f)" % (mn, mx))

# lost: one blue flash, then dark
L.execute('TH={player=0, pet=3, T=0}; PCT=50; STEP(0.1)')
check(state(P) == "safe" and E(P + '.rimFX.blue.alpha') > 0.6, "lost it: blue flash (%.2f)" % E(P + '.rimFX.blue.alpha'))
L.execute('STEP(0.8)')
check(E(P + '.rimFX.blue.alpha') == 0 and rng(P, "red") == (0, 0), "then the plain dark rim")

# hidden levels: through curves
L.execute('TH={player=S(3), pet=S(1), T=S(3)}; PCT=S(90); STEP(0.3)')
check(state(P) == "hidden" and rng(P, "red") == (1, 1), "hidden 3: red rim through a curve")
amn, amx = rng(PET, "amber")
check(state(PET) == "hidden" and amx > 0.9 and amn < 0.1, "hidden 1: amber<->red pulse through curves (pet)")
check(E(T + '.threatGem.shown') and E(T + '.threatGem.text.text') == "", "hidden %: the gem shows no number")
check([round(v, 2) for v in list(E(T + '.threatGem.ring.vc').values())[:3]] == [0.47, 0.51, 0.59], "hidden level: a neutral gem (its halo says 'on you')")

# 2D portraits: the rim art fits the 3D face, so the layers stay off; the halo still shows
L.execute('TH={player=3, pet=0, T=3}; PCT=100; AetherFramesPlayer.faceMode="2d"; STEP(0.3)')
check(not E(P + '.rimFX.red.shown') and E(P + '.threatHalo.alpha') > 0.1, "flat portrait: no rim layer over the face, halo instead")
L.execute('AetherFramesPlayer.faceMode="3d"')

# off
L.execute('SlashCmdList.AETHERFRAMES("threat off"); STEP(0.3)')
check(rng(P, "red") == (0, 0) and not E(T + '.threatGem.shown'), "/af threat off: plain rims, no gem")
L.execute('SlashCmdList.AETHERFRAMES("threat on")')
check(E('#ERRS') == 0, "no errors (%s)" % E('ERRS[1]'))
print("ALL OK" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
