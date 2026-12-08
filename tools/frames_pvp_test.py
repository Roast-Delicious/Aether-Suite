# AetherFrames 1.18.0: PvP swords (user, Dec 8 11:22-11:50, mock/pvp_mmswords.py B).
# The minimap's flame swords by your crest while you're flagged, with the
# time left in front while it wears off; on a flagged player you target;
# /af pvptest; /af pvp off; hidden values never break it.
import sys
exec(open('frames_aura_test.py').read().split("def icons")[0])
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute(r'''
NOW = 1000; GetTime = function() return NOW end
PVP = {}; TIMER = { run = false, ms = 301000 }
UnitIsPVP = function(u) return PVP[u] end
UnitIsPVPFreeForAll = function() return false end
IsPVPTimerRunning = function() return TIMER.run end
GetPVPTimer = function() return TIMER.ms end
function TICK(n) for i = 1, (n or 1) do EV.scripts.OnUpdate(EV, 0.1) end end
AetherFramesPlayer.shown = true
''')
P = 'AetherFramesPlayer.pvp'
def shown(f='Player'): return bool(L.eval('AetherFrames%s.pvp.shown' % f))
def text(): return L.eval(P + '.time.text')
check(L.eval(P) is not None and L.eval('AetherFramesTarget.pvp') is not None, "swords built on your frame and the target's")
check(L.eval('AetherFramesPet.pvp') is None, "none on the pet frame")
check(L.eval(P + '.tex[3].tex or ""').endswith("mm_sword_x_gold") and L.eval(P + '.tex[4].tex or ""').endswith("mm_sword_x_silver"), "the minimap's sword flipbooks")
L.execute('TICK()'); check(not shown(), "not flagged: no swords")
L.execute('PVP.player = true; TIMER.run = false; TIMER.ms = 301000; TICK()')
check(shown() and text() == "", "flagged for good (PvP on): swords, no time")
L.execute('TIMER.run = true; TIMER.ms = 272400; TICK()')
check(shown() and text() == "4:33", "wearing off: time in front (%r)" % text())
L.execute('TIMER.ms = 45000; TICK()'); check(text() == "0:45", "last minute: 0:45")
L.execute('TIMER.run = true; TIMER.ms = 301000; TICK()'); check(shown() and text() == "", "in a PvP zone (301000): no time")
# flipbook steps
L.execute('local p = %s; p.scripts.OnUpdate(p, 0.0); A = p.tex[3].tc[1]; p.scripts.OnUpdate(p, 0.25); B = p.tex[3].tc[1]' % P)
check(L.eval('A ~= B'), "the fire moves (flipbook steps)")
check(L.eval(P + '.tex[3].tc[1] ~= %s.tex[4].tc[1] or %s.tex[3].tc[3] ~= %s.tex[4].tc[3]' % (P, P, P)), "silver runs 9 frames behind gold")
# off switch
L.execute('SlashCmdList.AETHERFRAMES("pvp off"); TICK()'); check(not shown(), "/af pvp off hides them")
L.execute('SlashCmdList.AETHERFRAMES("pvp on"); TICK()'); check(shown(), "/af pvp on shows them again")
# test mode without a flag
L.execute('PVP.player = false; TIMER.run = false; TICK()'); check(not shown(), "flag gone: hidden")
L.execute('SlashCmdList.AETHERFRAMES("pvptest"); TICK()'); check(shown() and text() == "5:00", "/af pvptest: 5:00 without a flag (%r)" % text())
L.execute('NOW = NOW + 61.2; TICK()'); check(text() == "3:59", "test counts down (%r)" % text())
L.execute('SlashCmdList.AETHERFRAMES("pvptest"); TICK()'); check(not shown(), "/af pvptest again stops it")
L.execute('SlashCmdList.AETHERFRAMES("pvptest"); NOW = NOW + 301; TICK()'); check(not shown(), "test ends by itself at 0:00")
# target: players only, no time
L.execute('UNITS.target={name="Bob",lvl=30,hp=1,hpm=1,pw=0,pwm=0,pt=0,tok="MANA"}; UnitIsPlayer=function(u) return true end; PVP.target = true; AetherFramesTarget.shown=true; EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); TICK()')
check(shown('Target') and L.eval('AetherFramesTarget.pvp.time.text') == "", "flagged player targeted: swords, no time")
L.execute('UnitIsPlayer=function(u) return u ~= "target" end; TICK()'); check(not shown('Target'), "flagged NPC (a guard): no swords")
# hidden values
L.execute('UnitIsPlayer=function() return true end; PVP.player = S(true); PVP.target = S(true); TIMER.run = S(true); TIMER.ms = S(5000); TICK()')
check(not shown() and not shown('Target'), "hidden (secret) answers: hidden, no error")
# placement: down and left of your crest, down and right of the mirrored target's
px, py = L.eval('AetherFramesPlayer.pvp.pts[1][4]'), L.eval('AetherFramesPlayer.pvp.pts[1][5]')
pcx, pcy = L.eval('AetherFramesPlayer.cx'), L.eval('AetherFramesPlayer.cy')
tx = L.eval('AetherFramesTarget.pvp.pts[1][4]'); tw, tcx = L.eval('AetherFramesTarget.w'), L.eval('AetherFramesTarget.cx')
check(px < pcx and -py > pcy, "yours: down and left of your crest (%.1f,%.1f vs %.1f,%.1f)" % (px, -py, pcx, pcy))
check(tx > tw - tcx, "target's (mirrored): down and to its outer side")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
