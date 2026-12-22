# AetherFrames 1.26.0 (user Dec 21 21:27 "go ahead with the release"): the
# liquid bars. Health = the blood from the user's tube (sloshes, shakes and
# sprays drops off the value end on a hit); mana, rage, energy, focus each
# their own liquid with the mana bar's long ending; rage's fireball and
# energy's tick strike when the numbers are readable; five combo gems in the
# target's ring; crisp bar numbers and coin badges. Hidden (secret) numbers
# must never be compared or added.
import sys
exec(open('frames_aura_test.py').read().split("def icons")[0])
L.execute(r'''
CLOCK=1000; GetTime=function() return CLOCK end
function STEP(sec) for i=1,math.floor(sec/0.02+0.5) do CLOCK=CLOCK+0.02; EV.scripts.OnUpdate(EV,0.02) end end
function HB(f) return f.bars[1].liq end
function PB(f) return f.bars[2].liq end
function FIRE(e, u, ...) EV.scripts.OnEvent(EV, e, u, ...) end
UNITS.player.cls="HUNTER"
UnitClass=function(u) local c=UNITS[u] and UNITS[u].cls or "WARRIOR"; return c, c end
UnitIsDeadOrGhost=function(u) return UNITS[u] and UNITS[u].dead or false end
UnitIsTapDenied=function(u) return UNITS[u] and UNITS[u].tapped or false end
UnitPlayerControlled=function(u) return u~="target" end
STEP(0.2)
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
P, T, PET = 'AetherFramesPlayer', 'AetherFramesTarget', 'AetherFramesPet'

# health: the blood, shown, the plain fill hidden
L.execute('FIRE("UNIT_HEALTH","player"); STEP(0.1)')
check(E('HB(%s).kind' % P) == "blood" and E('HB(%s).shown' % P), "player health is the blood, shown")
check(E('HB(%s).a.tex' % P).endswith("liq_blood") and E('HB(%s).x1.tex' % P).endswith("liq_air"), "blood atlas and its surface")
check(E('HB(%s).fill.alpha' % P) == 0, "the plain fill is hidden under the liquid")
check(E('HB(%s).endMask.tex' % P).endswith("liq_endh"), "blood keeps the hard tube end")
check(E('HB(%s).rim.shown' % P), "the tube's glass end shows at the value")
check(E('HB(%s).endMask.mask' % P) is None, "masks are textures' masks, not chained")
check(E('HB(%s).a.mask ~= nil' % P), "the liquid is masked")

# power kinds follow the power type
for pt, tok, kind in ((0, "MANA", "mana"), (1, "RAGE", "rage"), (3, "ENERGY", "energy"), (2, "FOCUS", "focus")):
    L.execute('UNITS.player.pt=%d; UNITS.player.tok="%s"; FIRE("UNIT_DISPLAYPOWER","player"); STEP(0.1)' % (pt, tok))
    check(E('PB(%s).kind' % P) == kind and E('PB(%s).a.tex' % P).endswith("liq_" + kind), "%s -> %s liquid" % (tok, kind))
check(E('PB(%s).endMask.tex' % P).find("liq_end_") >= 0, "power bars use the long ending (strand frames)")
L.execute('STEP(0.31)')
e1 = E('PB(%s).endMask.tex' % P); L.execute('STEP(0.31)'); e2 = E('PB(%s).endMask.tex' % P)
check(e1 != e2, "the ending's strands move (%s -> %s)" % (e1[-6:], e2[-6:]))

# empty or dead: no liquid, the plain (empty) bar back
L.execute('UNITS.player.pw=0; FIRE("UNIT_POWER_UPDATE","player"); STEP(0.1)')
check(not E('PB(%s).shown' % P) and E('PB(%s).fill.alpha' % P) == 1, "empty power: liquid hidden")
L.execute('UNITS.player.pw=500; FIRE("UNIT_POWER_UPDATE","player"); STEP(0.1)')
check(E('PB(%s).shown' % P), "power back: liquid shown")
L.execute('UNITS.target.dead=true; FIRE("UNIT_HEALTH","target"); STEP(0.1)')
check(not E('HB(%s).shown' % T), "dead target: no liquid")
L.execute('UNITS.target.dead=false; UNITS.target.tapped=true; FIRE("UNIT_HEALTH","target"); STEP(0.1)')
check(not E('HB(%s).shown' % T) and E('HB(%s).fill.alpha' % T) == 1, "someone else's mob: the plain gray bar")
L.execute('UNITS.target.tapped=false; FIRE("UNIT_HEALTH","target"); STEP(0.1)')
check(E('HB(%s).shown' % T), "untapped: the blood again")

# a hit: the blood surges toward the full end, shakes, drops fly off the value end
L.execute('STEP(1.5); S0=HB(%s).s' % P)
L.execute('FIRE("UNIT_COMBAT","player","WOUND","",120,1); STEP(0.04)')
check(E('HB(%s).hitAt' % P) is not None, "a hit lands on the blood")
L.execute('STEP(0.08)')
check(E('HB(%s).s' % P) > E('S0') + 0.05, "it surges toward the full end (tilt %.2f -> %.2f)" % (E('S0'), E('HB(%s).s' % P)))
nd = E('(function() local n=0 for _,d in ipairs(HB(%s).drops) do if d.shown then n=n+1 end end return n end)()' % P)
check(nd >= 6, "drops fly (%d shown)" % nd)
pt = E('(function() for _,d in ipairs(HB(%s).drops) do if d.shown then return d.pts[#d.pts] end end end)()' % P)
check(pt is not None and pt[2] is not None and str(pt[3]) == "RIGHT", "drops ride the value's edge (anchor %s)" % (pt and pt[3]))
L.execute('STEP(1.0)')
nd = E('(function() local n=0 for _,d in ipairs(HB(%s).drops) do if d.shown then n=n+1 end end return n end)()' % P)
check(nd == 0, "drops gone after the burst")
L.execute('FIRE("UNIT_COMBAT","player","DODGE","",0,1); STEP(0.02)')
L.execute('H0=HB(%s).hitAt' % P)
L.execute('FIRE("UNIT_COMBAT","target","WOUND","",50,1); STEP(0.02)')
check(E('HB(%s).hitAt' % T) is not None, "the target's blood sloshes too")
L.execute('FIRE("UNIT_COMBAT","player",S("WOUND"),S(""),S(9),1); STEP(0.02)')
check(E('HB(%s).hitAt' % P) != E('H0'), "a hidden hit still sloshes")
# mirrored target: drops anchored to the fill's left edge
pt = E('(function() for _,d in ipairs(HB(%s).drops) do if d.shown then return d.pts[#d.pts] end end end)()' % T)
check(pt is not None and str(pt[3]) == "LEFT", "target's drops ride its mirrored edge")

# hidden numbers: shown, nothing compared
L.execute('ERRS={}; UNITS.player.hp=S(900); UNITS.player.pw=S(300); FIRE("UNIT_HEALTH","player"); FIRE("UNIT_POWER_UPDATE","player"); STEP(0.2)')
check(E('HB(%s).shown' % P) and E('PB(%s).shown' % P), "hidden numbers: the liquid still shows")
check(E('#ERRS') == 0, "no errors with hidden numbers")

# rage: the fireball when rage comes in (readable numbers only)
L.execute('UNITS.player.pt=1; UNITS.player.tok="RAGE"; UNITS.player.pw=20; UNITS.player.pwm=100; FIRE("UNIT_DISPLAYPOWER","player"); STEP(0.1)')
L.execute('UNITS.player.pw=35; FIRE("UNIT_POWER_UPDATE","player"); STEP(0.1)')
check(E('PB(%s).ball.shown' % P), "rage comes in: the fireball rolls")
L.execute('STEP(0.7)')
check(not E('PB(%s).ball.shown' % P), "the fireball is gone after it lands")
L.execute('UNITS.player.pw=25; FIRE("UNIT_POWER_UPDATE","player"); STEP(0.05)')
check(not E('PB(%s).ball.shown' % P), "spending rage: no fireball")
L.execute('UNITS.player.pw=S(40); FIRE("UNIT_POWER_UPDATE","player"); STEP(0.05)')
check(not E('PB(%s).ball.shown' % P), "hidden rage: no fireball, no error")

# energy: bolts, and the tick's strike
L.execute('UNITS.player.pt=3; UNITS.player.tok="ENERGY"; UNITS.player.pw=40; FIRE("UNIT_DISPLAYPOWER","player"); STEP(0.1)')
check(E('PB(%s).x1.shown' % P) and E('PB(%s).x1.tex' % P).endswith("liq_bolts"), "energy: lightning over the plasma")
L.execute('UNITS.player.pw=60; FIRE("UNIT_POWER_UPDATE","player"); STEP(0.05)')
check(E('PB(%s).big.shown' % P), "an energy tick lands a full-length strike")
L.execute('STEP(0.4)')
check(not E('PB(%s).big.shown' % P), "the strike fades")

# combo gems: rogues (and cat druids) only
check(not E('%s.comboGems.holder.shown' % T), "a hunter: no combo gems")
L.execute('UNITS.player.cls="ROGUE"; CP=3; GetComboPoints=function() return CP end; STEP(0.2)')
full = E('(function() local n=0 for i=1,5 do if (%s.comboGems[i].full.alpha or 0) > 0.99 then n=n+1 end end return n end)()' % T)
check(E('%s.comboGems.holder.shown' % T) and full == 3, "a rogue with 3 points: 3 gems lit (%s)" % full)
L.execute('CP=4; STEP(0.12)')
check(E('%s.comboGems[4].full.w' % T) > E('%s.comboGems[4].size' % T), "the new point pops")
L.execute('CP=0; STEP(0.15)')
mid = E('%s.comboGems[2].full.alpha' % T)
L.execute('STEP(0.4)')
check(0 < mid < 1 and E('%s.comboGems[2].full.alpha' % T) == 0, "the finisher drains them (%.2f -> 0)" % mid)
L.execute('UNITS.player.cls="DRUID"; UNITS.player.tok="MANA"; UNITS.player.pt=0; STEP(0.15)')
check(not E('%s.comboGems.holder.shown' % T), "a druid out of cat form: no gems")
L.execute('UNITS.player.tok="ENERGY"; UNITS.player.pt=3; STEP(0.15)')
check(E('%s.comboGems.holder.shown' % T), "a cat: gems")

# numbers and badges (option 3)
src = open('../AetherFrames/AetherFrames.lua').read()
check(src.count("SetFontObject(THR.BAR_FONT)") == 2 and "FiraSans-SemiBold.ttf" in src, "bar numbers use the crisp font (Fira SemiBold)")
check(E('%s.badge.disc.tex' % P).endswith("badge_coin"), "level badges are coins")
L.execute('''local t=AetherFramesPlayer.badge.text
t.SetTextColor=function(s,r,g,b) s.tc={r,g,b} end; t.SetFontObject=function(s,o) s.fo=o end
FIRE("UNIT_LEVEL","player"); STEP(0.05)''')
tc = E('%s.badge.text.tc' % P)
check(tc is not None and max(tc[1], tc[2], tc[3]) < 0.3, "coin numbers are dark (%s)" % (tc and [round(v, 2) for v in tc.values()]))
check(str(E('%s.badge.text.fo and %s.badge.text.fo.name' % (P, P))) == 'AetherFramesCOIN_FONT', "coin numbers in the coin font (%s)" % E('%s.badge.text.fo and %s.badge.text.fo.name' % (P, P)))

# switched off: plain bars
L.execute('AetherFramesDB.liquidBars=false; UNITS.player.hp=1000; FIRE("UNIT_HEALTH","player"); STEP(0.1)')
check(not E('HB(%s).shown' % P) and E('HB(%s).fill.alpha' % P) == 1, "liquidBars off: the plain bars")
L.execute('AetherFramesDB.liquidBars=nil; FIRE("UNIT_HEALTH","player"); STEP(0.1)')
check(E('HB(%s).shown' % P), "back on")
L.execute('SlashCmdList.AETHERFRAMES("liquid off"); STEP(0.05)')
check(E('AetherFramesDB.liquidBars') is False and not E('HB(%s).shown' % P), "/af liquid off: plain bars at once")
L.execute('SlashCmdList.AETHERFRAMES("liquid on"); STEP(0.05)')
check(E('HB(%s).shown' % P), "/af liquid on: the liquid again")
hub = open('../AetherHub/AetherHub_Pages.lua').read()
check('onoff("liquidBars", "liquid")' in hub, "the Hub has the switch (Frames page)")
check(E('#ERRS') == 0, "no errors")
sys.exit(0 if ok else 1)
