import os
# AetherFrames 1.26.0 (user Dec 21 21:27 "go ahead with the release"; 1.26.1 blood states Dec 22 04:02 "go"): the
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
check(E('HB(%s).a.tex' % P).endswith("liq_blood") and E('HB(%s).x1.tex' % P).endswith("liq_blood_full"), "blood: the vial and the full bar")
check(E('HB(%s).fill.alpha' % P) == 0, "the plain fill is hidden under the liquid")
check(E('HB(%s).endMask.tex' % P).endswith("liq_endh"), "blood keeps the hard tube end")
check(E('HB(%s).rim.shown' % P), "the tube's glass end shows at the value")
check(E('HB(%s).endMask.mask' % P) is None, "masks are textures' masks, not chained")
check(E('HB(%s).a.mask ~= nil' % P), "the liquid is masked")
pa = E('HB(%s).a.pts[#HB(%s).a.pts]' % (P, P)); pt_ = E('HB(%s).a.pts[#HB(%s).a.pts]' % (T, T))
check(str(pa[3]) == "RIGHT" and str(pt_[3]) == "LEFT" and abs(E('HB(%s).a.w' % P) - E('%s.bars[1].sbw' % P) * 1.10) < 1e-6, "the vial's struck end rides the health edge (mirrored on the target)")

# power kinds follow the power type
for pt, tok, kind in ((0, "MANA", "mana"), (1, "RAGE", "rage"), (3, "ENERGY", "energy"), (2, "FOCUS", "focus")):
    L.execute('UNITS.player.pt=%d; UNITS.player.tok="%s"; FIRE("UNIT_DISPLAYPOWER","player"); STEP(0.1)' % (pt, tok))
    check(E('PB(%s).kind' % P) == kind and E('PB(%s).a.tex' % P).endswith("liq_" + kind), "%s -> %s liquid" % (tok, kind))
# Frames 1.27.5: the long ending's 32 frames are 32 mask objects, each with
# its own file, set once. Swapping the file on one mask blinked the bar out
# for a frame (user Dec 22 09:21); one atlas stepped by texture coordinates
# went blank in game (10:02). Each step moves which mask is attached.
Lp = 'PB(%s)' % P
check(E(Lp + '.ends') is not None and E('#' + Lp + '.ends') == 31 and E(Lp + '.ends[0].tex').endswith("liq_end_00")
      and E(Lp + '.ends[31].tex').endswith("liq_end_31"), "power bars: 32 ending masks, one file each")
L.execute('''local L = AetherFramesPlayer.bars[2].liq
MASKFILES = 0
for k = 0, 31 do local m = L.ends[k]; local st = m.SetTexture; m.SetTexture = function(...) MASKFILES = MASKFILES + 1; return st(...) end end
local st = L.endMask.SetTexture; L.endMask.SetTexture = function(...) MASKFILES = MASKFILES + 1; return st(...) end''')
L.execute('STEP(0.31)')
k1 = E(Lp + '.endIdx'); m1 = E(Lp + '.curMask == ' + Lp + '.ends[%d]' % k1)
L.execute('STEP(0.31)')
k2 = E(Lp + '.endIdx'); m2 = E(Lp + '.curMask == ' + Lp + '.ends[%d]' % k2)
check(k1 != k2 and m1 and m2, "the ending's strands move: mask %d, then %d" % (k1, k2))
check(E(Lp + '.a.mask == ' + Lp + '.curMask') and E(Lp + '.glass.mask == ' + Lp + '.curMask'), "...on the liquid and the glass")
check(E('MASKFILES') == 0, "...and no mask's file changes (%d SetTexture calls)" % E('MASKFILES'))
check(E('#' + Lp + '.masked') == 7, "seven textures carry the ending (%d)" % E('#' + Lp + '.masked'))
L.execute('AetherFramesTarget.shown=true; UNITS.target.pw=40; UNITS.target.pwm=100; FIRE("UNIT_POWER_UPDATE","target"); STEP(0.31)')
check(E('PB(%s).ends[5].tex' % T).endswith("liq_endm_05") and E('PB(%s).curMask == PB(%s).ends[PB(%s).endIdx]' % (T, T, T)), "the target's: the mirrored files")
check(E('HB(%s).ends' % P) is None and E('HB(%s).curMask == HB(%s).endMask' % (P, P)), "health bars keep the one hard-end mask")
check(all(os.path.exists('../AetherHub/Media/liq_end_%02d.tga' % k) and os.path.exists('../AetherHub/Media/liq_endm_%02d.tga' % k) for k in range(32))
      and not os.path.exists('../AetherHub/Media/liq_ends.tga'), "the 64 frame files are in Media; the atlas is archived")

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

# a hit: the strike plays (the blood slammed toward the full end), drops fly off the value end
L.execute('STEP(1.5); S0=HB(%s).pos' % P)
L.execute('FIRE("UNIT_COMBAT","player","WOUND","",120,1); STEP(0.04)')
check(E('HB(%s).hitAt' % P) is not None, "a hit lands on the blood")
L.execute('STEP(0.08)')
check(E('HB(%s).mode' % P) == "out" and E('HB(%s).pos' % P) > 16, "the strike plays (cell %.1f -> %.1f)" % (E('S0'), E('HB(%s).pos' % P)))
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

# the full blood bar at rest (Frames 1.27.3, user Dec 22 09:13): yours turned
# over with the sealed end on the right ("Full bar fixed"), the target's its
# mirror image (end on the left). The art has the end on the left, hanging.
L.execute('AetherFramesTarget.shown=true; for i=1,10 do CLOCK=CLOCK+0.1; EV.scripts.OnUpdate(EV,0.1) end')
# Frames 1.27.6 (Dec 22 13:55): the blood is 10% longer than the bar, anchored
# at the value end, so its far end (a curved tube end) lies under the crest
for nm, F in (("yours", P), ("the target's", T), ("your pet's", PET)):
    w, sbw = E('HB(%s).x1.w' % F), E('%s.bars[1].sbw' % F)
    check(w is not None and abs(w - sbw * 1.10) < 1e-6 and E('HB(%s).a.w' % F) == w, "%s blood runs 10%% past the bar's start, under the crest (%.1f of %.1f)" % (nm, w or 0, sbw))
ptc, ttc = E('HB(%s).x1.tc' % P), E('HB(%s).x1.tc' % T)
check(ptc is not None and ptc[1] > ptc[2] and ptc[3] > ptc[4], "your full bar: end on the right, blood at the bottom (%s)" % (ptc and list(ptc.values())))
check(ttc is not None and ttc[1] < ttc[2] and ttc[3] > ttc[4], "target's: its mirror image, end on the left (%s)" % (ttc and list(ttc.values())))
ptc2, ttc2 = E('HB(%s).x2.tc' % P), E('HB(%s).x2.tc' % T)
check(ptc2[1] > ptc2[2] and ptc2[3] > ptc2[4] and ttc2[1] < ttc2[2] and ttc2[3] > ttc2[4], "the blend cell turns the same way")

# numbers and badges (option 3)
src = open('../AetherFrames/AetherFrames.lua').read()
check(src.count("SetFontObject(THR.BAR_FONT)") == 2 and "FiraSans-SemiBold.ttf" in src, "bar numbers use the crisp font (Fira SemiBold)")
check(E('%s.badge.disc.tex' % P).endswith("badge_hex_rim") and E('%s.badge.face.tex' % P).endswith("badge_hex_face"), "level badges are hexes (1.27.0, option E)")
L.execute('''local t=AetherFramesPlayer.badge.text
t.SetTextColor=function(s,r,g,b) s.tc={r,g,b} end; t.SetFontObject=function(s,o) s.fo=o end
FIRE("UNIT_LEVEL","player"); STEP(0.05)''')
tc = E('%s.badge.text.tc' % P)
check(tc is not None and [round(v, 2) for v in tc.values()] == [1.0, 0.86, 0.45], "level numbers are gold (%s)" % (tc and [round(v, 2) for v in tc.values()]))
check([round(v, 2) for v in list(E('%s.badge.disc.vc' % P).values())[:3]] == [0.3, 0.7, 1], "your level hex has a blue rim")

# switched off: plain bars
L.execute('AetherFramesDB.liquidBars=false; UNITS.player.hp=1000; FIRE("UNIT_HEALTH","player"); STEP(0.1)')
check(not E('HB(%s).shown' % P) and E('HB(%s).fill.alpha' % P) == 1, "liquidBars off: the plain bars")
L.execute('AetherFramesDB.liquidBars=nil; FIRE("UNIT_HEALTH","player"); STEP(0.1)')
check(E('HB(%s).shown' % P), "back on")
# the blood is the user's tube in order (user Dec 22 03:26): the calm vial
# rocks gently at rest; health lost plays the strike forward (the blood
# slammed to the full end, the value end emptied) and back (pooling in)
L.execute('STEP(4.0)')
cells = [E('HB(%s).pos' % P)] + [E('(function() STEP(0.5); return HB(%s).pos end)()' % P) for _ in range(10)]
check(all(1 <= c <= 16.01 for c in cells) and max(cells) - min(cells) > 3, "at rest: rocking through the calm vial (cells %.1f-%.1f)" % (min(cells), max(cells)))
L.execute('FIRE("UNIT_COMBAT","player","WOUND","",50,1); STEP(0.6)')
check(E('HB(%s).mode' % P) == "out" and 30 < E('HB(%s).pos' % P) < 65, "a hit: the strike plays forward (cell %.1f)" % E('HB(%s).pos' % P))
L.execute('STEP(0.7)')
check(E('HB(%s).mode' % P) == "back", "then plays back: the blood pools in (cell %.1f)" % E('HB(%s).pos' % P))
L.execute('STEP(1.2)')
check(E('HB(%s).mode' % P) is None and E('HB(%s).pos' % P) <= 16.01, "and the vial is calm again (cell %.1f)" % E('HB(%s).pos' % P))
L.execute('FIRE("UNIT_COMBAT","player","WOUND","",50,1); STEP(1.3); FIRE("UNIT_COMBAT","player","WOUND","",50,1); STEP(0.05)')
check(E('HB(%s).mode' % P) == "out", "a hit while it pools back strikes again")
L.execute('STEP(4.0); UNITS.player.hp=1400; FIRE("UNIT_HEALTH","player"); STEP(0.05)')
L.execute('UNITS.player.hp=1300; H1=HB(%s).hitAt; FIRE("UNIT_HEALTH","player"); STEP(0.15)' % P)
check(E('HB(%s).hitAt' % P) != E('H1') and E('HB(%s).mode' % P) == "out", "readable health loss plays it too (no hit event)")
L.execute('STEP(4.0); UNITS.player.hp=1450; H2=HB(%s).hitAt; FIRE("UNIT_HEALTH","player"); STEP(0.1)' % P)
check(E('HB(%s).hitAt' % P) == E('H2') and E('HB(%s).mode' % P) is None, "healing doesn't strike")
# the states (user Dec 22 03:43): full -> the full bright bar; a hit -> the
# strike, settling into the partially empty vial; healed to full -> it fills
L.execute('UNITS.player.hp=UNITS.player.hpm; FIRE("UNIT_HEALTH","player"); STEP(2.5)')
check(E('HB(%s).fullA' % P) == 1 and E('HB(%s).x1.alpha' % P) == 1, "full health at rest: the full bright bar")
L.execute('UNITS.player.hp=UNITS.player.hpm-300; FIRE("UNIT_COMBAT","player","WOUND","",300,1); FIRE("UNIT_HEALTH","player"); STEP(0.2)')
check(E('HB(%s).fullA' % P) == 0 and E('HB(%s).mode' % P) == "out", "a hit: the full bar gives way to the strike")
L.execute('STEP(3.0)')
check(E('HB(%s).mode' % P) is None and E('HB(%s).fullA' % P) == 0 and E('HB(%s).pos' % P) <= 16.01, "then rests as the partially empty vial")
L.execute('UNITS.player.hp=UNITS.player.hpm-100; FIRE("UNIT_HEALTH","player"); STEP(0.3)')
check(E('HB(%s).healAt' % P) is not None and E('HB(%s).fullA' % P) == 0 and E('HB(%s).mode' % P) is None, "healed, not full: the blood pools in, still the vial")
L.execute('UNITS.player.hp=UNITS.player.hpm; FIRE("UNIT_HEALTH","player"); STEP(0.4)')
mid = E('HB(%s).fullA' % P)
L.execute('STEP(0.6)')
check(0 < mid < 1 and E('HB(%s).fullA' % P) == 1, "healed to full: the vial fills into the full bar (%.2f -> 1)" % mid)
L.execute('UNITS.player.hp=S(900); FIRE("UNIT_COMBAT","player",S("WOUND"),S(""),S(9),1); FIRE("UNIT_HEALTH","player"); STEP(0.2)')
check(E('HB(%s).fullA' % P) == 0, "a hidden hit leaves full too")
L.execute('STEP(3.0); UNITS.player.hp=1458; UNITS.player.hpm=1458; FIRE("UNIT_HEALTH","player"); STEP(1.0)')
check(E('HB(%s).fullA' % P) == 1, "numbers readable again at full: the full bar")
# mana: a slow drift out of combat, full flow in it (user Dec 22 03:25)
L.execute('UNITS.player.pt=0; UNITS.player.tok="MANA"; UNITS.player.pw=800; FIRE("UNIT_DISPLAYPOWER","player"); COMBAT=false; UnitAffectingCombat=function(u) return COMBAT end; STEP(4); M0=PB(%s).flow; STEP(1); MR=PB(%s).flow-M0' % (P, P))
check(0.08 < E('MR') < 0.16, "mana out of combat: a slow drift (%.2f)" % E('MR'))
L.execute('COMBAT=true; STEP(4); M1=PB(%s).flow; STEP(1); MC=PB(%s).flow-M1' % (P, P))
check(E('MC') > 0.9, "mana in combat: full flow (%.2f)" % E('MC'))
L.execute('COMBAT=false; STEP(5); M2=PB(%s).flow; STEP(1); MR2=PB(%s).flow-M2' % (P, P))
check(E('MR2') < 0.16, "after combat: back to the drift (%.2f)" % E('MR2'))
L.execute('SlashCmdList.AETHERFRAMES("liquid off"); STEP(0.05)')
check(E('AetherFramesDB.liquidBars') is False and not E('HB(%s).shown' % P), "/af liquid off: plain bars at once")
L.execute('SlashCmdList.AETHERFRAMES("liquid on"); STEP(0.05)')
check(E('HB(%s).shown' % P), "/af liquid on: the liquid again")
hub = open('../AetherHub/AetherHub_Pages.lua').read()
check('onoff("liquidBars", "liquid")' in hub, "the Hub has the switch (Frames page)")
check(E('#ERRS') == 0, "no errors")
sys.exit(0 if ok else 1)
