# See-through trainer glows (user Dec 29 11:42), and two side by side aren't
# twice as solid (his Durotar clip, Razor Hill).
import sys
from lupa.lua51 import LuaRuntime
s = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read(); L = LuaRuntime(); bad = 0
i = s.index('NPCGo.TINTS, NPCGo.BLUE'); j = s.index('function NPCGo.Raise(pin)')
L.execute('PIN_SIZE = 13.2; NPCGo = {}\n' + s[i:j] + '''
P = function(k) local p = { newsGlow = k }; p.halo = { SetVertexColor = function(_, r, g, b, a) p.a = a; SETS = (SETS or 0) + 1 end }; return p end
RUN = function(...) local n, o = 0, {}; for _, q in ipairs({ ... }) do n = NPCGo.Lit(n, q[1], q[2], q[3]) end; NPCGo.Share(n); for i, q in ipairs({ ... }) do o[i] = q[1].a end; return unpack(o) end''')
def expect(label, good, got=''):
    global bad; bad += not good; print(('ok   ' if good else 'FAIL ') + label + ('' if good else '   got %r' % (got,)))
H = L.eval('NPCGo.HAZE'); near = lambda a, b: abs(a - b) < 1e-6
a = L.eval('RUN({ P("on"), 0, 0 })'); expect('one alone: see-through (%d%%)' % (H * 100), near(a, H) and H < 1, a)
a = L.eval('RUN({ P("on"), 0, 0 }, { P("on"), 0, 14 })'); expect('two side by side: together as strong as one', near(1 - (1 - a[0]) * (1 - a[1]), H), a)
a = L.eval('RUN({ P("on"), 0, 0 }, { P("on"), 0, 60 })'); expect('two apart: each its own', near(a[0], H) and near(a[1], H), a)
a = L.eval('RUN({ P("on"), 0, 0 }, { P(false), 0, 5 })'); a = a[0] if isinstance(a, tuple) else a; expect("a neighbor that doesn't glow changes nothing", near(a, H), a)
a = L.eval('RUN({ P("new"), 0, 0 })'); expect('one that breathes: a bit above the steady strength, half of that below', H < a <= 1 and a / 2 < H, a)
L.execute('Q = P("on"); RUN({ Q, 0, 0 }); SETS = 0; for _ = 1, 50 do RUN({ Q, 0, 0 }) end'); expect('nothing repainted while nothing changes', L.eval('SETS') == 0)
expect('both maps go through it', s.count('NPCGo.Share(glowing)') == 1 and s.count('DrawGroups(') >= 3)
# The class color (Dec 31 09:05): navy edge under the color, and a pin used again for another NPC
L.execute('''TEX = function() return { SetTexture = function() end, SetPoint = function() end, SetSize = function(t, w) t.w = w end, SetShown = function(t, v) t.shown = v end,
  SetVertexColor = function(t, r, g, b, a) t.r, t.g, t.b, t.a = r, g, b, a end } end
CreateFrame = function() return { SetAllPoints = function() end, CreateTexture = function(_, _, _, _, sub) local t = TEX(); t.sub = sub; return t end } end
RAID_CLASS_COLORS = { HUNTER = { r = .67, g = .83, b = .45 } }
TR = { cats = { classtrainer = true }, forClass = "HUNTER" }; PR = { cats = { prof = true } }; Q = {}
GO = function(on, npc) NPCGo.Glow(Q, on, NPCGo.Tint(npc)); NPCGo.Share(NPCGo.Lit(0, Q, 0, 0)) end''')
L.execute('GO("on", TR)'); expect('class trainer: its class color over a navy edge, the edge underneath and wider', L.eval('Q.halo.r == .67 and near(Q.halo.a, .8) and Q.haloEdge.shown and Q.haloEdge.b < .2 and near(Q.haloEdge.a, .8) and Q.haloEdge.sub < Q.halo.sub and Q.haloEdge.w > Q.halo.w'.replace('near(Q.halo.a, .8)', 'math.abs(Q.halo.a - .8) < 1e-6').replace('near(Q.haloEdge.a, .8)', 'math.abs(Q.haloEdge.a - .8) < 1e-6')))
L.execute('GO("on", PR)'); expect('the same pin for a profession trainer: blue, no edge, the old size and strength', L.eval('Q.halo.b == .85 and not Q.haloEdge.shown and math.abs(Q.halo.w - 13.2 * 3.7) < 1e-6 and math.abs(Q.halo.a - NPCGo.HAZE) < 1e-6'))
L.execute('GO(false, TR)'); expect('no glow: both gone', L.eval('not Q.halo.shown and not Q.haloEdge.shown')); L.execute('GO("new", TR)'); expect('...and back, with something to learn', L.eval('Q.halo.r == .67 and Q.haloEdge.shown and Q.halo.shown'))
print('FAILED' if bad else 'PASS'); sys.exit(bad)
