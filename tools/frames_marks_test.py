# Unit frame marks (user, Dec 23 08:47-10:38): a skull and crossbones on top
# of the crest for an elite, a rare, a rare elite, and a boss; the rares'
# blood star heats up and cools (switch: /af rareglow, the Hub). A mob's hex
# rims take its level color; a boss has red rims and a skull for its level.
src = open('frames_portrait_test.py').read()
exec(src[:src.index("ok = True")])
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
T = L.eval('AetherFramesTarget')
check(T.marks is not None and T.marks.elite is not None, "target has its marks")
check(L.eval('AetherFramesPlayer.marks') is None, "the player's frame has none")

def show(cls, player=False, lvl=None):
    L.execute('CLS = %r; ISPLAYER = %s' % (cls, 'true' if player else 'false'))
    if lvl is not None: L.execute('UNITS.target.lvl = %d' % lvl)
    L.execute('UnitClassification = function(u) return u == "target" and CLS or "normal" end')
    L.execute('UnitIsPlayer = function(u) if u == "target" then return ISPLAYER end return true end')
    L.execute('EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
    m = T.marks
    return ([k for k in ('elite', 'rare', 'rareelite', 'worldboss', 'glow') if m[k].shown], bool(T.badge.skull.shown))
def ring(): return tuple(round(v, 2) for v in list(T.ringColor.values())[:3])
def disc(): return tuple(round(v, 2) for v in list(T.badge.disc.vc.values())[:3])

me = L.eval('UNITS.player.lvl')
check(show('normal', lvl=me - 5) == ([], False), "normal: no marks")
check(ring() == disc(), "the ring takes the level bubble's color %s" % (ring(),))
check(show('elite') == (['elite'], False), "elite: its skull alone")
check(T.badge.text.text.endswith('+'), "elite: '+' after the level")
check(show('rare') == (['rare', 'glow'], False), "rare: the ghost and its star")
check(show('rareelite') == (['rareelite', 'glow'], False), "rare elite: its skull and star")
check(show('worldboss') == (['worldboss'], True), "boss: horned skull, skull badge")
check(ring() == (1, 0.13, 0.13) and T.badge.text.text == "", "boss: red ring, no number under the skull")
show('elite', lvl=me + 6)
check(ring() == (1, 0.13, 0.13), "a mob 6 levels up: red ring")
show('elite', lvl=me)
check(ring() == (1, 0.69, 0), "a mob at your level: the ring in Aether gold")
check(show('elite', player=True) == ([], False), "a player target: no marks ...")
check(ring() == (0.3, 0.7, 1), "... and the usual blue ring")
fr = open('/home/claude/brand/AetherFrames/AetherFrames.lua').read()
check("Chevron(" not in fr and "sideChev" not in fr, "no chevrons left in AetherFrames")
# the star: blood at 0, burning halfway, blood again; nothing for the others
show('rare')
seen = []
for _ in range(60):
    L.execute('EV.scripts.OnUpdate(EV, 0.05)'); seen.append(L.eval('AetherFramesTarget.marks.glow.alpha'))
check(min(seen) < 0.03 and max(seen) > 0.97, "the star goes from blood to burning and back (%.2f to %.2f)" % (min(seen), max(seen)))
check(max(abs(a - b) for a, b in zip(seen, seen[1:])) < 0.12, "... smoothly")
ups = sum(1 for a, b, c in zip(seen, seen[1:], seen[2:]) if b > a and b >= c)
check(ups <= 1, "... once in 3 seconds")
L.execute('SlashCmdList.AETHERFRAMES("rareglow off")')
check(show('rare') == (['rare'], False), "/af rareglow off: the star stays painted")
L.execute('SlashCmdList.AETHERFRAMES("rareglow on")')
check(show('rareelite') == (['rareelite', 'glow'], False), "/af rareglow on: it glows again")
check(L.eval('AetherFramesTargetTarget == nil or AetherFramesTargetTarget.marks.rare ~= nil'), "the target of target has them too")
import os, struct
M = '/home/claude/brand/AetherHub/Media/'
for n in ('elite', 'rare', 'rareelite', 'boss', 'rareglow'):
    for end, size in (('', 128), ('_s', 64)):
        f = M + 'mark_%s%s.tga' % (n, end)
        check(os.path.exists(f) and struct.unpack('<HH', open(f, 'rb').read(16)[12:16]) == (size, size), "art: mark_%s%s" % (n, end))
check(os.path.exists(M + 'badge_skull.tga'), "art: badge_skull")
check(not [n for n in ('wings', 'upright', 'crown') if os.path.exists(M + 'mark_%s.tga' % n) or 'mark_' + n in fr], "the gold leaves and crown are gone")
print("ALL OK" if ok else "FAILED")
