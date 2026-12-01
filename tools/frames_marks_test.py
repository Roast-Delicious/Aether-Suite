# Unit frame marks (user, Dec 1 06:21): no chevrons on any frame; a mob's
# ring takes its level color; elite gold wings + upright feather, rare a
# crown, rare elite wings + crown, boss wings + upright, red ring, skull.
src = open('frames_portrait_test.py').read()
exec(src[:src.index("ok = True")])
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
T = L.eval('AetherFramesTarget')
check(T.marks is not None and T.marks.wings is not None, "target has its marks")
check(L.eval('AetherFramesPlayer.marks') is None, "the player's frame has none")

def show(cls, player=False, lvl=None):
    L.execute('CLS = %r; ISPLAYER = %s' % (cls, 'true' if player else 'false'))
    if lvl is not None: L.execute('UNITS.target.lvl = %d' % lvl)
    L.execute('UnitClassification = function(u) return u == "target" and CLS or "normal" end')
    L.execute('UnitIsPlayer = function(u) if u == "target" then return ISPLAYER end return true end')
    L.execute('EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
    m = T.marks
    return (bool(m.wings.shown), bool(m.upright.shown), bool(m.crown.shown), bool(T.badge.skull.shown))
def ring(): return tuple(round(v, 2) for v in list(T.crestBlue.vc.values())[:3])
def disc(): return tuple(round(v, 2) for v in list(T.badge.disc.vc.values())[:3])

me = L.eval('UNITS.player.lvl')
check(show('normal', lvl=me - 5) == (False, False, False, False), "normal: no marks")
check(ring() == disc(), "the ring takes the level bubble's color %s" % (ring(),))
check(show('elite') == (True, True, False, False), "elite: wings + upright feather")
check(T.badge.text.text.endswith('+'), "elite: '+' after the level")
check(show('rare') == (False, False, True, False), "rare: crown only")
check(show('rareelite') == (True, False, True, False), "rare elite: wings, crown at noon (no upright)")
check(show('worldboss') == (True, True, False, True), "boss: wings, upright, skull badge")
check(ring() == (1, 0.13, 0.13) and T.badge.text.text == "", "boss: red ring, no number under the skull")
show('elite', lvl=me + 6)
check(ring() == (1, 0.13, 0.13), "a mob 6 levels up: red ring")
show('elite', lvl=me)
check(ring() == (1, 0.69, 0), "a mob at your level: the ring in Aether gold")
check(show('elite', player=True) == (False, False, False, False), "a player target: no marks ...")
check(ring() == (0.3, 0.7, 1), "... and the usual blue ring")
fr = open('/home/claude/brand/AetherFrames/AetherFrames.lua').read()
check("Chevron(" not in fr and "sideChev" not in fr, "no chevrons left in AetherFrames")
import os
for n in ('mark_wings', 'mark_upright', 'mark_crown', 'badge_skull'):
    check(os.path.exists('/home/claude/brand/AetherHub/Media/%s.tga' % n), "art: %s.tga" % n)
print("ALL OK" if ok else "FAILED")
