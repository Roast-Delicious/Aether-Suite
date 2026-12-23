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
-- the ring's layers, by their old names: amber, red = fire, blue = the halo when it's blue
function LAYER(f, k)
  if k == "amber" then return f.tring.amber[1].alpha or 0 end
  if k == "red" then return f.tring.fire[1].alpha or 0 end
  if k == "water" then return f.tring.water[1].alpha or 0 end
  if k == "blue" then local c = f.threatHalo.vc; if c and c[3] > 0.9 and c[1] < 0.5 then return f.threatHalo.alpha or 0 end return 0 end
end
function STEP(sec) for i=1,math.floor(sec/0.02+0.5) do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02) end end
-- min and max of a rim layer over sec seconds (after a settle)
function RANGE(f, k, sec)
  STEP(0.3); local mn,mx=9,-9
  for i=1,math.floor(sec/0.02) do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02)
    local a=LAYER(f, k); mn=math.min(mn,a); mx=math.max(mx,a) end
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
check(state(P) == "none" and rng(P, "red") == (0, 0) and rng(P, "amber") == (0, 0) and rng(P, "water") == (1, 1), "no threat: calm water (%s)" % state(P))
check(not E(T + '.threatGem.shown'), "no threat: no gem on the target")

# safe: fighting, Steve tanking, you low
L.execute('TH={player=0, pet=3, T=0}; PCT=40; STEP(0.5)')
check(state(P) == "safe" and rng(P, "amber") == (0, 0) and rng(P, "red") == (0, 0), "40%: safe, calm water")
check(state(PET) == "aggro" and rng(PET, "red") == (1, 1), "Steve tanking: his ring in flames")
check(E(T + '.threatGem.shown') and E(T + '.threatGem.text.text') == "40", "gem shows your % (40)")
rc, cb = list(E(T + '.threatGem.ring.vc').values())[:3], list(E(T + '.ringColor').values())[:3]
check([round(v, 3) for v in rc] == [round(v, 3) for v in cb], "the threat hex's rim matches the target's ring (%s)" % [round(v, 2) for v in rc])

# close: slow amber pulse
L.execute('PCT=85; STEP(0.5)')
mn, mx = rng(P, "amber")
check(state(P) == "close" and mn < 0.35 and mx > 0.7 and rng(P, "red") == (0, 0), "85%%: slow amber pulse (%.2f-%.2f), no red" % (mn, mx))
L.execute('SAMP={}; for i=1,320 do CLOCK=CLOCK+0.01; EV.scripts.OnUpdate(EV,0.01); SAMP[i]=LAYER(AetherFramesPlayer,"amber") end')
s = [E('SAMP')[i] for i in range(1, 321)]
peaks = sum(1 for i in range(1, 319) if s[i] > s[i - 1] and s[i] >= s[i + 1])
check(peaks == 2, "close: a slow pulse, 1.6 s (2 peaks in 3.2 s: %d)" % peaks)
gc = list(E(T + '.threatGem.fill.vc').values())[:3]
check([round(v, 2) for v in gc] == [1.0, 0.5, 0.12] and E(T + '.threatGem.fill.tex').endswith("badge_hex_fill"), "hex fills amber while you're close (%s)" % gc)
h85 = E(T + '.threatGem.fill.h')
check(E(T + '.threatGem.fill.shown') and E(T + '.threatGem.surface.shown') and 0 < h85 < 24, "85%%: the hex filled part way, a lit edge on top (%.1f of 24)" % h85)

# about to pull: fast amber->red
L.execute('TH={player=1, pet=2, T=1}; PCT=98; STEP(0.5)')
amn, amx = rng(P, "amber"); rmn, rmx = rng(P, "red")
check(state(P) == "pull" and amx > 0.9 and rmx > 0.9 and amn < 0.1 and rmn < 0.1, "out-threatened the tank: fast amber<->flames")
L.execute('SAMP={}; for i=1,320 do CLOCK=CLOCK+0.01; EV.scripts.OnUpdate(EV,0.01); SAMP[i]=LAYER(AetherFramesPlayer,"red") end')
s = [E('SAMP')[i] for i in range(1, 321)]
peaks = sum(1 for i in range(1, 319) if s[i] > s[i - 1] and s[i] >= s[i + 1])
check(peaks in (6, 7), "pull: a fast pulse, 0.5 s (6-7 peaks in 3.2 s: %d)" % peaks)

# pulled: one bright flash, then solid red
L.execute('TH={player=3, pet=0, T=3}; PCT=100; STEP(0.1)')
check(state(P) == "aggro" and E('LAYER(%s, "red")' % P) == 1, "pulled: the ring bursts into flame")
check(E(P + '.threatHalo.alpha') > 0.6, "pulled: the halo flashes too (%.2f)" % E(P + '.threatHalo.alpha'))
L.execute('STEP(1.0)')
check(rng(P, "red") == (1, 1) and E(P + '.threatHalo.alpha') < 0.2, "then steady flames, flash gone")
check(E(T + '.threatGem.text.text') == "100" and E(T + '.threatGem.fill.tex').endswith("badge_hex_blood") and not E(T + '.threatGem.surface.shown'), "100: the hex full of blood")

# losing: fast dark-red pulse (no new flash: it was already on you)
L.execute('TH={player=2, pet=3, T=2}; STEP(0.1)')
check(E(P + '.lostAt') is None or E(P + '.lostAt') < E('CLOCK') - 1, "2 after 3: no 'lost' flash (still on you)")
mn, mx = rng(P, "red")
check(state(P) == "losing" and mn < 0.4 and mx > 0.95, "losing it: flames flicker in and out (%.2f-%.2f)" % (mn, mx))

# lost: one blue flash, then dark
L.execute('TH={player=0, pet=3, T=0}; PCT=50; STEP(0.1)')
check(state(P) == "safe" and E('LAYER(%s, "blue")' % P) > 0.6, "lost it: blue flash (%.2f)" % E('LAYER(%s, "blue")' % P))
L.execute('STEP(0.8)')
check(E('LAYER(%s, "blue")' % P) == 0 and rng(P, "red") == (0, 0) and rng(P, "water") == (1, 1), "then calm water again")

# hidden levels: through curves
L.execute('TH={player=S(3), pet=S(1), T=S(3)}; PCT=S(90); STEP(0.3)')
check(state(P) == "hidden" and rng(P, "red") == (1, 1), "hidden 3: flames through a curve")
amn, amx = rng(PET, "amber")
check(state(PET) == "hidden" and amx > 0.9 and amn < 0.1, "hidden 1: amber<->flames through curves (pet)")
check(E(T + '.threatGem.shown') and E(T + '.threatGem.text.text') == "", "hidden %: the gem shows no number")
check([round(v, 2) for v in list(E(T + '.threatGem.fill.vc').values())[:3]] == [0.47, 0.51, 0.59] and E(T + '.threatGem.fill.shown'), "hidden level: a full neutral hex (its halo says 'on you')")

# 2D portraits: the rim art fits the 3D face, so the layers stay off; the halo still shows
L.execute('TH={player=3, pet=0, T=3}; PCT=100; AetherFramesPlayer.faceMode="2d"; STEP(0.3)')
check(rng(P, "red") == (1, 1), "flat portrait: the ring works the same (it's outside the face)")
L.execute('AetherFramesPlayer.faceMode="3d"')

# off
L.execute('SlashCmdList.AETHERFRAMES("threat off"); STEP(0.3)')
check(rng(P, "red") == (0, 0) and rng(P, "water") == (1, 1) and not E(T + '.threatGem.shown'), "/af threat off: calm water, no gem")
L.execute('SlashCmdList.AETHERFRAMES("threat on")')

# the crest itself (Dec 21 13:45-13:55, widened 15:09): the face out to 0.80 of the radius, a
# gold line there, no dark band or blue ring; the target keeps its crest
# Frames 1.28.0 (Dec 22 14:23-14:40): every crest has the ring; the target's
# shows your threat on it, the target-of-target's stays calm water
TT = 'AetherFramesTargetTarget'
check(E(P + '.tring ~= nil') and E(PET + '.tring ~= nil') and E(T + '.tring ~= nil') and E(TT + '.tring ~= nil'), "you, your pet, the target and its target all get the ring")
# Dec 23 (user's clip): the old thin ring, only made invisible in 1.28.0, came
# back gold over the water on the target: SetVertexColor's 4th value is the
# texture's opacity. After a new target nothing may show it, on any crest.
L.execute('''EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); STEP(0.5)
function OLDRING(f) for _, t in ipairs(f.soft or {}) do if type(t.tex)=="string" and t.tex:find("crest%d+_blue") and (t.alpha or 1) > 0 then return true end end return false end''')
check(not any(E('OLDRING(%s)' % f) for f in (P, PET, T, TT)), "a new target: the old thin ring shows on no crest")
check(rng(T, "water") == (1, 1), "... and the water ring is there")
check(abs(E(T + '.portraitBack.w') - 2 * 40 * 0.80) < 0.01, "the target's face fills out to the ring like yours")
L.execute('AetherFramesTarget.shown=true; TH={T=3}; PCT=100; STEP(0.5)')
check(state(T) == "aggro" and rng(T, "red") == (1, 1), "it's on you: the target's ring is fire (%s)" % state(T))
L.execute('TH={T=0}; PCT=90; STEP(0.5)')
check(state(T) == "close" and rng(T, "amber")[1] > 0, "close to pulling it: amber on the target's ring (%s)" % state(T))
L.execute('TH={}; PCT=nil; STEP(0.5)')
check(state(T) == "none" and rng(T, "water") == (1, 1) and rng(T, "red") == (0, 0), "no threat on it: calm water (%s)" % state(T))
check(E(TT + '.threatState') in (None, "none"), "the target-of-target's ring stays calm")
R80 = 40
check(abs(E(P + '.portraitBack.w') - 2 * R80 * 0.80) < 0.01, "the face glow fills out to the ring, 0.80 of the radius (%.1f)" % E(P + '.portraitBack.w'))
# Dec 21 15:07 (flames B): the ring art's box is 1.25 x the crest, centred on
# it, so the flame tips can run past the rim; every layer the same box
box = [(E(P + '.tring.%s[%d].w' % (k, n)), E(P + '.tring.%s[%d].h' % (k, n))) for k in ("water", "amber", "fire") for n in (1, 2)]
check(all(abs(w - 2 * R80 * 1.25) < 0.01 and abs(h - w) < 0.01 for w, h in box), "the ring art spans 1.25 x the crest (%s)" % (box[0],))
check(abs(E(P + '.ringGold.w') - 2 * R80 * 0.80 / 0.97) < 0.01, "the gold line sits at the face's edge")
L.execute('AF_A = AetherFramesPlayer.tring.amber[1].tc; AetherFrames_Flip(AetherFramesPlayer.tring.amber, 2.4, 1.2)')
check([round(v, 3) for v in E(P + '.tring.amber[1].tc').values()] == [0.0, 0.25, 0.5, 0.75], "amber runs on its own loop (frame 9 at half of 2.4 s)")
L.execute('AetherFramesPlayer.faceMode=nil; ' + 'AetherFrames_Crest3DTest(AetherFramesPlayer, true)')
check(E(P + '.ringGold.shown') and not E(P + '.crestRim.shown') and not E(P + '.crestGold3d.shown') and not E(P + '.crestDark.shown'), "3D face: the gold line at the ring, no dark band")
L.execute('AetherFrames_Crest3DTest(AetherFramesPlayer, false)')
check(not E(P + '.ringGold.shown') and E(P + '.crestGold.shown') and E(P + '.crestDark.shown'), "flat face: the usual gold ring and dark disc")
# the flipbook: 16 frames, 4 x 4, frame A then the next frame B
L.execute('FR = AetherFrames_Flip(AetherFramesPlayer.tring.fire, 1.6, 0.1 * 1.6 + 0.0)')
tc1 = [round(v, 3) for v in E(P + '.tring.fire[1].tc').values()]; tc2 = [round(v, 3) for v in E(P + '.tring.fire[2].tc').values()]
check(tc1 == [0.25, 0.5, 0.0, 0.25] and tc2 == [0.5, 0.75, 0.0, 0.25], "flipbook: a tenth of the loop is frame 2 (then frame 3 fading in) %s %s" % (tc1, tc2))
L.execute('AetherFrames_Flip(AetherFramesPlayer.tring.fire, 1.6, 15.5 / 16 * 1.6)')
tc2 = [round(v, 3) for v in E(P + '.tring.fire[2].tc').values()]
check(tc2 == [0.0, 0.25, 0.0, 0.25], "the last frame runs back into the first %s" % tc2)
check(E('#ERRS') == 0, "no errors (%s)" % E('ERRS[1]'))
print("ALL OK" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
