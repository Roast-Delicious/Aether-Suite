# Frames 1.30.2 (user, Dec 25 13:35: "mana bar for party members who are far
# away with unit frames dimmed have the mana bar flashing/blinking"): how solid
# the liquid looks, all its layers together, must not change from picture to
# picture. python3 frames_dim_test.py [other AetherFrames.lua]
import sys
src = open('frames_party_test.py').read(); src = src[:src.index("n=L.eval('#CONTAINERS')")]
if len(sys.argv) > 1: src = src.replace("/home/claude/brand/AetherFrames/AetherFrames.lua", sys.argv[1])
src = src.replace("L.execute(src)", "L.execute('do local m = getmetatable(UIParent); m.SetAlphaFromBoolean = function(s, v, a, b) if type(v) == \"table\" then v = v.real end s.alpha = v and a or b end end'); L.execute(src)", 1)
exec(src)
L.execute(r'''
CLOCK=1000; GetTime=function() return CLOCK end
AetherFramesDB.locked = true; AetherFramesDB.liquidBars = true
UNITS.party2.pt=0; UNITS.party2.tok="MANA"; UNITS.party2.pw=60
HIDE=false
local SEC = {}; SEC.__eq = function() error("compared a hidden value") end
issecretvalue=function(v) return type(v)=="table" and rawget(v,"real")~=nil end
FAR = { party1=false, party2=true }
UnitInRange=function(u) local r = not FAR[u]; if HIDE then return { real = r }, true end return r, true end
for _,u in ipairs({"party1","party2"}) do for _,e in ipairs({"UNIT_DISPLAYPOWER","UNIT_POWER_UPDATE","UNIT_HEALTH"}) do EV.scripts.OnEvent(EV,e,u) end end
function LOOK(f, i)                    -- how solid the liquid is, and its lowest and highest over 6 s
  local lo, hi, L = 9, 0, f.bars[i].liq
  for _=1,300 do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02)
    local through = 1
    for _,t in ipairs({L.a,L.b,L.x1,L.x2}) do if t.shown then through = through * (1 - (f.alpha or 1) * (t.alpha or 1)) end end
    local s = 1 - through; if s<lo then lo=s end if s>hi then hi=s end end
  return lo, hi
end
for i=1,60 do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02) end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
for hide in (False, True):
    L.execute('HIDE=%s; for i=1,20 do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02) end' % str(hide).lower()); w = " (distance hidden by the game)" if hide else ""
    check(L.eval('AetherFramesParty2.alpha') == .45 and L.eval('AetherFramesParty1.alpha') == 1, "the far one is dimmed, the near one isn't" + w)
    for i, n in ((2, "mana"), (1, "health")):
        for p, s in ((1, 1.0), (2, .45)):
            lo, hi = L.eval('LOOK(AetherFramesParty%d, %d)' % (p, i)); check(hi - lo < .01 and abs(hi - s) < .01, "%s, %s: steady (%.2f to %.2f)%s" % ("near" if p == 1 else "far", n, lo, hi, w))
# below full health, and just hit: the vial and the full bar change over
L.execute('HIDE=false; UNITS.party2.hp=900; EV.scripts.OnEvent(EV,"UNIT_HEALTH","party2")'); lo, hi = L.eval('LOOK(AetherFramesParty2, 1)'); check(hi - lo < .01, "far, health, just hit: steady (%.2f to %.2f)" % (lo, hi))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
