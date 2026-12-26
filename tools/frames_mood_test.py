# Your target's name and badge (user, Dec 26): the badge says how it feels
# about you, the name why it matters (AetherMarks' colors, a lighter purple).
import sys, time
src = open('frames_test.py').read().split("for name in [")[0]
src = src.replace("SlashCmdList={}\n", """SlashCmdList={}
function M.SetTextColor(s,r,g,b) s.tc={r,g,b} end
function M.GetStringWidth(s) if HIDDEN then return SECRET end return 6 * #(s.text or '') end
SECRET = setmetatable({}, {__lt=function() error('secret') end, __le=function() error('secret') end, __add=function() error('secret') end, __eq=function() error('secret') end})
issecretvalue = function(v) return rawequal(v, SECRET) end
UnitPlayerControlled = function(u) return u ~= 'target' or PLAYER end
UnitIsTapDenied = function(u) return u == 'target' and TAPPED end
UnitIsPlayer = function(u) return u ~= 'target' or PLAYER or false end
UnitIsEnemy = function(a, u) if SECRETS then return SECRET end return u == 'target' and REACT < 4 end
UnitReaction = function(u) if SECRETS then return SECRET end return u == 'target' and REACT or 5 end
REACT = 2; PLAYER = false
AetherMarks_NameColor = function(u) MC = (MC or 0) + 1; if KIND == 'named' then return {0.64,0.21,0.93}, 'named' elseif KIND == 'quest' then return {0.54,0.81,0.94}, 'quest' elseif KIND == 'rare' then return {1,0.5,0}, 'rare' end end
""", 1)
exec(src)
L.execute('AetherFramesTarget.shown = true')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print("ok  " if good else "FAIL", label, got)
def go(lua='', ev='UNIT_FACTION'):
    L.execute(lua + '\nEV.scripts.OnEvent(EV, "%s", "target")' % ev)
def name(): return tuple(round(v, 2) for v in L.eval('AetherFramesTarget.nameFS.tc').values())
def badge(): return L.eval("(function() local m = AetherFramesTarget.mood; return m and m.shown and m.tex:match('mood_(%a+)') or nil end)()")
WHITE, PURPLE = (0.91, 0.91, 0.93), (0.73, 0.41, 1.0)
go();                          expect('hostile', (badge(), name()), ('hostile', WHITE))
go('REACT = 4');               expect('neutral', (badge(), name()), ('neutral', WHITE))
go('REACT = 5');               expect('friendly', (badge(), name()), ('friendly', WHITE))
go("REACT = 2; KIND = 'named'"); expect('one-of-a-kind quest mob', (badge(), name()), ('hostile', PURPLE))
go("KIND = 'quest'");          expect('quest mob', name(), (0.54, 0.81, 0.94))
go("KIND = 'rare'");           expect('rare', name(), (1.0, 0.5, 0.0))
L.execute("KIND = 'named'; AetherFrames_RefreshTargetName()"); expect('your quests change: recolored', name(), PURPLE)
go('TAPPED = true');           expect('tapped: gray name, badge stays', (badge(), name()), ('hostile', (0.6, 0.6, 0.6)))
L.execute('AetherFrames_RefreshTargetName()'); expect('tapped stays gray after a quest change', name(), (0.6, 0.6, 0.6))
go('TAPPED = false; PLAYER = true'); expect('enemy player: no badge, the old red', (badge(), name()), (None, (1.0, 0.42, 0.42)))
wide = L.eval('AetherFramesTarget.nameFS.w')
go("PLAYER = false; KIND = nil"); expect('a long name leaves room for the badge', wide - L.eval('AetherFramesTarget.nameFS.w'), 19)
x = lambda: L.eval('AetherFramesTarget.mood.pts[1][4]')
expect('beside the first letter (name reads right to left edge)', x(), -(6 * len('Bloodfen Raptor') + 4))
go("UNITS.target.name = ('x'):rep(80)"); expect('very long name: at the end of the space', x(), -(wide - 19 + 4))
go('HIDDEN = true');           expect('hidden width: no error, end of the space', x(), -(wide - 19 + 4))
go('HIDDEN = false; SECRETS = true'); expect('hidden reaction: no badge, no error', badge(), None)
go('SECRETS = false; AetherMarks_NameColor = nil'); expect('without AetherMarks', (badge(), name()), ('hostile', WHITE))
L.execute('SlashCmdList.AETHERFRAMES("badge off")'); expect('/af badge off', (badge(), name()), (None, (1.0, 0.42, 0.42)))
L.execute('SlashCmdList.AETHERFRAMES("badge on")'); expect('/af badge on', badge(), 'hostile')
expect('only the target gets one', L.eval('AetherFramesPlayer.mood == nil and AetherFramesPet.mood == nil'), True)
def t(v):
    L.execute('SlashCmdList.AETHERFRAMES("badge %s")' % v); b = 1e9
    for _ in range(5):
        a = time.perf_counter(); L.execute('for i = 1, 4000 do EV.scripts.OnEvent(EV, "UNIT_FACTION", "target") end'); b = min(b, time.perf_counter() - a)
    return b / 4000 * 1e6
off, on = t('off'), t('on'); print('one refresh: %.1f us off, %.1f us on' % (off, on)); expect('cheap', on - off < 60, True)
import os
for n in ('friendly', 'neutral', 'hostile'): expect('art ' + n, os.path.getsize('../AetherHub/Media/mood_%s.tga' % n), 18 + 32 * 32 * 4)
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
