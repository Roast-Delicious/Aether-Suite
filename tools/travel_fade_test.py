# The directions window stays dim when a fight starts (user, Jan 2 05:01).
import os, sys, lupa.lua51 as l
s = open(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'AetherLedger', 'AetherLedger_Travel.lua')).read()
i = s.index('local WAKE_SECONDS = 10'); j = s.index('-- Dec 7 (mockup B)', i)
L = l.LuaRuntime()
L.execute("""NOW, FIGHT, A = 100, false, nil
GetTime = function() return NOW end; InCombatLockdown = function() return FIGHT end
AetherMeterDB = { opacityInCombat = 0.9, opacityOutCombat = 0.25 }
win = { SetAlpha = function(_, a) A = a end }""")
L.execute(s[i:j] + '\nApply, WakeUp = ApplyAlpha, Wake\nHover = function(v) hovered = v; ApplyAlpha() end\nTrip = function(t) trip = t end')
bad = 0
def expect(what, got, want):
    global bad
    ok = abs(got - want) < 1e-6; bad += not ok
    print(('ok   ' if ok else 'FAIL ') + what + ('' if ok else ': %r, not %r' % (got, want)))
g = L.globals()
g.Apply(); expect('out of a fight: dim', g.A, .25)
g.FIGHT = True; g.Apply(); expect('a fight starts: still dim', g.A, .25)
g.Hover(True); expect('mouse over it in a fight: solid', g.A, 1); g.Hover(False); expect('...and dim again', g.A, .25)
g.WakeUp(); expect('a step is done in a fight: solid', g.A, 1); g.NOW = 111; g.Apply(); expect('...for 10 seconds', g.A, .25)
L.execute('AetherMeterDB = nil'); g.Apply(); expect('no meter: 30%', g.A, .3)
print('FAILED' if bad else 'PASS'); sys.exit(1 if bad else 0)
