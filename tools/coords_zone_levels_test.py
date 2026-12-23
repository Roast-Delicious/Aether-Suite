# Zone levels on the continent map (AetherCoords 1.11.0, Dec 23 04:53, "why
# are we using two icons when we could use one?"): one shield for every zone:
# numbers where there are quests; blank and smaller where there are none; no
# shield on an outleveled zone without quests. Its flag is the level color.
# Horde and Alliance art; shields too close together step apart. Mock: coords_test.
import sys, os
src = open('coords_test.py').read()
exec(src.split("L.execute('''\nfor _,f in ipairs(FRAMES)")[0])
L.execute('''
for _,f in ipairs(FRAMES) do if f.scripts.OnEvent then EV = f end end
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherCoords"); EV.scripts.OnEvent(EV, "PLAYER_LOGIN")
function Tick() for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 1) end end end
-- Thousand Needles (1441, 24-35) plays the mock's zone 100
local w, m = C_Map.GetWorldPosFromMapPos, C_Map.GetMapPosFromWorldPos
C_Map.GetWorldPosFromMapPos = function(id, v) return w(id == 1441 and 100 or id, v) end
info = { [1441] = { name = "Thousand Needles", parentMapID = 50, mapType = 3 }, [100] = { name = "Old", mapType = 3 },
               [50] = { name = "Kalimdor", parentMapID = 0, mapType = 2 } }
C_Map.GetMapInfo = function(id) return info[id] end
LEVEL = 30; UnitLevel = function() return LEVEL end
SHIELD = false
AetherLedger_API = { JournalZones = function()
  if not SHIELD then return {} end
  return { { map = 1441, name = "Thousand Needles", ready = { { level = 30, title = "X" } }, open = {} } } end }
local mt = getmetatable(New()); mt.SetTexture = function(s, t) s.texture = t end
FACTION = 'Alliance'; UnitFactionGroup = function() return FACTION end
function Badges() local o = {} for _,p in ipairs(AetherCoords_ZoneBadges) do if p.shown then o[#o+1] = p end end return o end
''')
ok = True
def check(c, msg):
    global ok
    print(("ok   " if c else "FAIL ") + msg); ok = ok and c
def again(lua=""): L.execute(lua + ' SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
def near(a, b): return abs(a - b) < 0.5
def n(): return L.eval('#Badges()')
def tip(): L.execute('LINES = {}; local p = Badges()[1]; p.scripts.OnEnter(p)'); return list(L.eval('LINES').values())
def spot(b): return b.point[4] * b.scale, -b.point[5] * b.scale          # on the map, in units
def nums(): return [L.eval('Badges()[1].%s.text' % k) or "" for k in ("ready", "open", "avail")]
L.execute('WorldMapFrame:Show(); COMING = nil; AetherLedger_API.ComingQuests = function(m) if COMING then return COMING[1], COMING[2] end end; API = AetherLedger_API'); again()
base = None
check(n() == 1 and nums() == ["", "", ""], "no quests: one shield, blank")
b = L.eval('Badges()[1]'); small = b.scale
check(all(near(p, q) for p, q in zip(spot(b), (500 * small / 0.62, 350 * small / 0.62))), "on the zone's middle: %s" % (spot(b),))
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_a_green'), "level 30 in 24-35, Alliance: green flag")
t = tip()
check(t[0] == "Thousand Needles" and "Levels 24–35" in t[1] and "you: 30" in t[1] and t[2] == "Green: your level range", "hover: zone, range, meaning")
check("No quests for you here right now." in t and not any("Shield numbers" in x for x in t), "... and why it's blank: %s" % t[3:])
L.execute('COMING = { 36, 16 }'); check("No quests for you yet. 16 open at level 36." in tip(), "quests to come: says when")
L.execute('COMING = { 31, 1 }'); check("No quests for you yet. 1 opens at level 31." in tip(), "one: opens")
for lvl, kind in ((40, 'gray'), (35, 'green'), (24, 'green'), (23, 'gold'), (20, 'gold'), (19, 'red'), (1, 'red')):
    check(L.eval('AetherCoords_ZoneKind(24, 35, %d)' % lvl) == kind, "level %d for 24-35: %s" % (lvl, kind))
again('LEVEL = 40'); check(n() == 0, "outleveled, no quests: no shield")
again('SHIELD = true; SlashCmdList.AETHERCOORDS("badges on")')
check(n() == 1 and nums()[0] == "1" and L.eval('Badges()[1].art.texture').endswith('_gray'), "outleveled, a quest there: the shield, gray flag")
again('LEVEL = 30; FACTION = "Horde"')
b = L.eval('Badges()[1]')
check(near(small / b.scale, 0.62) and near(small / b.scale * 100, 62), "with quests: full size (blank ones are 62%)")
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_h_green'), "a Horde character: the skull shield")
again('SHIELD = false'); check(L.eval('Badges()[1].art.texture').endswith('zm_shield_h_green') and nums() == ["", "", ""] and near(L.eval('Badges()[1].scale') / small * 100, 100), "the quest gone: blank and small again, the old number cleared")
again('SHIELD = true; FACTION = "Alliance"; LEVEL = 19')
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_a_red'), "level 19: red flag")
t = tip(); check("Levels 24–35" in t[1] and "Ready to turn in:" in t, "one tooltip: levels and quests")
again('SlashCmdList.AETHERCOORDS("levels off")')
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_a_city') and L.eval('AetherCoordsDB.zoneLevels') == False and not any("Levels" in x for x in tip()), "/mc levels off: quest shields only, a plain flag; saved")
again('SHIELD = false'); check(n() == 0, "... and no blank ones")
again('SHIELD = true; SlashCmdList.AETHERCOORDS("badges off")'); check(n() == 0, "both off: nothing")
again('SlashCmdList.AETHERCOORDS("levels on")')
check(n() == 1 and nums() == ["", "", ""] and not any("No quests" in x for x in tip()), "levels on, quest shields off: a blank one that doesn't claim there are no quests")
L.execute('SHOWNMAP = 100; Tick()'); check(n() == 0, "on a zone map: none (continent maps only)")
# two shields too close: Ironforge and Dun Morogh sideways, Alterac and Hillsbrad up and down (the user's map)
def pair(a, b, dx, dy):
    L.execute("""
    LEVEL = 35; info[%d] = { name = "A", parentMapID = 50, mapType = 3 }; info[%d] = { name = "B", parentMapID = 50, mapType = 3 }
    AetherCoords_SpotFix[50] = { [%d] = { 0.30, 0.30 }, [%d] = { 0.30 + %r / 1000, 0.30 + %r / WorldMapFrame.ScrollContainer.Child:GetHeight() } }
    API.JournalZones = function() return { { map = %d, name = "A", ready = {}, open = {}, avail = { { level = 35, title = "A" } } }, { map = %d, name = "B", ready = {}, open = {}, avail = { { level = 35, title = "B" } } } } end
    """ % (a, b, a, b, dx, dy, a, b)); again('SlashCmdList.AETHERCOORDS("badges on")')
    P = {q.zone.map: q for q in L.eval('Badges()').values()}; p, q = P[a].point, P[b].point
    return p[4], -p[5], q[4], -q[5], P
x1, y1, x2, y2, P = pair(1455, 1426, -19, 28)
check(near(x1 - x2, 28) and near(y2 - y1, 28) and near(x1 + x2, 581), "19 apart sideways, 28 down: evenly out to 28 sideways (%.1f)" % (x1 - x2))
check(P[1455].art.texture.endswith('_city') and P[1426].art.texture.endswith('_gray'), "a city's plain flag; Dun Morogh's gray one at 35")
x1, y1, x2, y2, P = pair(1416, 1424, -3, 50)
check(near(y2 - y1, 60) and near(x2 - x1, -3), "Alterac over Hillsbrad, 50 down: 60, so the flag clears the next gem (%.1f)" % (y2 - y1))
L.execute('SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(near(-{q.zone.map: q for q in L.eval('Badges()').values()}[1424].point[5], y2), "they stay put when the map is drawn again")
from PIL import Image
for side in 'ah':
    for c in ('gray', 'green', 'gold', 'red', 'city'):
        im = Image.open('/home/claude/brand/AetherHub/Media/zm_shield_%s_%s.tga' % (side, c)).convert('RGBA')
        check(im.size == (256, 256) and im.getbbox()[2] <= 148 and im.getbbox()[3] <= 168, "art: zm_shield_%s_%s" % (side, c))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
