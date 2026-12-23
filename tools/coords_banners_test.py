# Zone levels on the continent map (AetherCoords 1.10.0, Dec 23, "all in
# one"): a zone's level color is a flag, hanging from its quest shield, or on
# a small war banner when it has no quests; gray ones step back; Horde and
# Alliance art; shields too close together step apart. Mock: coords_test.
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
function Banners() local o = {} for _,p in ipairs(AetherCoords_ZoneBanners) do if p.shown then o[#o+1] = p end end return o end
''')
ok = True
def check(c, msg):
    global ok
    print(("ok   " if c else "FAIL ") + msg); ok = ok and c
def again(lua=""): L.execute(lua + ' SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
def near(a, b): return abs(a - b) < 0.5
L.execute('WorldMapFrame:Show()'); again()
check(L.eval('#Banners()') == 1 and L.eval('#Badges()') == 0, "no quests: one war banner, no shield")
pt = L.eval('Banners()[1].point')
check(near(pt[4], 500) and near(pt[5], -350), "on the zone's middle (500, -350): %s, %s" % (pt[4], pt[5]))
check(L.eval('Banners()[1].tex.texture').endswith('zm_banner_a_green'), "level 30 in 24-35, Alliance: green, blue and gold")
check(L.eval('Banners()[1]:GetWidth()') == 32, "32 units")
L.execute('LINES = {}; local p = Banners()[1]; p.scripts.OnEnter(p)')
lines = list(L.eval('LINES').values())
check(lines[0] == "Thousand Needles" and "Levels 24–35" in lines[1] and "you: 30" in lines[1] and lines[2] == "Green: your level range", "hover: zone, range, meaning: %s" % lines)
for lvl, kind in ((40, 'gray'), (35, 'green'), (24, 'green'), (23, 'gold'), (20, 'gold'), (19, 'red'), (1, 'red')):
    check(L.eval('AetherCoords_ZoneKind(24, 35, %d)' % lvl) == kind, "level %d for 24-35: %s" % (lvl, kind))
again('LEVEL = 40')
check(L.eval('Banners()[1]:GetWidth()') == 26 and near(L.eval('Banners()[1].alpha or Banners()[1].curAlpha or 0'), 0.65) and L.eval('Banners()[1].tex.texture').endswith('_gray'), "outleveled: smaller, fainter, gray")
again('LEVEL = 30; FACTION = "Horde"')
check(L.eval('Banners()[1].tex.texture').endswith('zm_banner_h_green') and L.eval('Banners()[1]:GetWidth()') == 32, "a Horde character: the skull banner")
# quests in the zone: one marker, the flag on the shield
again('SHIELD = true; SlashCmdList.AETHERCOORDS("badges on")')
check(L.eval('#Banners()') == 0 and L.eval('#Badges()') == 1, "quests there: the shield alone, no second marker")
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_h_green'), "its flag in the level color, Horde art")
again('FACTION = "Alliance"; LEVEL = 19')
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_a_red'), "back on the Alliance, level 19: red flag")
L.execute('LINES = {}; local p = Badges()[1]; p.scripts.OnEnter(p)')
lines = list(L.eval('LINES').values())
check("Levels 24–35" in lines[1] and "Ready to turn in:" in lines, "one tooltip: levels and quests: %s" % lines[:5])
again('SlashCmdList.AETHERCOORDS("levels off")')
check(L.eval('Badges()[1].art.texture').endswith('zm_shield_a_city') and L.eval('AetherCoordsDB.zoneLevels') == False, "/mc levels off: the shield stays, a plain flag; saved")
L.execute('LINES = {}; local p = Badges()[1]; p.scripts.OnEnter(p)')
check(not any("Levels" in x for x in L.eval('LINES').values()), "... and no levels in its tooltip")
again('SlashCmdList.AETHERCOORDS("badges off")')
check(L.eval('#Banners()') == 0 and L.eval('#Badges()') == 0, "both off: nothing")
again('SlashCmdList.AETHERCOORDS("levels on")')
check(L.eval('#Banners()') == 1 and L.eval('#Badges()') == 0, "/mc levels on, shields off: the banner")
L.execute('SHOWNMAP = 100; Tick()')
check(L.eval('#Banners()') == 0, "on a zone map: none (continent maps only)")
# a city in its zone (Ironforge and Dun Morogh on the user's map: 19 x 28 units apart)
L.execute("""
LEVEL = 35; info[1426] = { name = "Dun Morogh", parentMapID = 50, mapType = 3 }; info[1455] = { name = "Ironforge", parentMapID = 50, mapType = 3 }
AetherCoords_SpotFix[50] = { [1426] = { 0.30, 0.30 }, [1455] = { 0.30 + 19 / 1000, 0.30 - 28 / WorldMapFrame.ScrollContainer.Child:GetHeight() } }
AetherLedger_API = { JournalZones = function() return {
  { map = 1426, name = "Dun Morogh", ready = {}, open = { { level = 10, title = "A" } } }, { map = 1455, name = "Ironforge", ready = {}, open = {}, avail = { { level = 35, title = "B" } } } } end }
""")
again('SlashCmdList.AETHERCOORDS("badges on")')
P = {b.zone.map: b for b in L.eval('Badges()').values()}
d, i = P[1426].point, P[1455].point
check(i[4] - d[4] >= 27.5 and near(i[5] - d[5], 28), "Ironforge and Dun Morogh step apart sideways (%.1f units, were 19)" % (i[4] - d[4]))
check(near(i[4] + d[4], 619), "... evenly")
check(P[1455].art.texture.endswith('zm_shield_a_city') and P[1426].art.texture.endswith('zm_shield_a_gray'), "a city gets the plain flag, Dun Morogh a gray one at 35")
x = i[4]; L.execute('SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(near({b.zone.map: b for b in L.eval('Badges()').values()}[1455].point[4], x), "they stay put when the map is drawn again")
from PIL import Image
for side in 'ah':
    for c in ('gray', 'green', 'gold', 'red', 'city'):
        im = Image.open('/home/claude/brand/AetherHub/Media/zm_shield_%s_%s.tga' % (side, c)).convert('RGBA')
        check(im.size == (256, 256) and im.getbbox()[2] <= 148 and im.getbbox()[3] <= 168, "art: zm_shield_%s_%s" % (side, c))
        if c != 'city':
            im = Image.open('/home/claude/brand/AetherHub/Media/zm_banner_%s_%s.tga' % (side, c)).convert('RGBA')
            check(im.size == (128, 128) and im.getbbox()[2] <= 96 and im.getbbox()[3] <= 96, "art: zm_banner_%s_%s" % (side, c))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
