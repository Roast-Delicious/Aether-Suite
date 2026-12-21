# Zone level axes on the continent map (AetherCoords 1.9.0, Dec 7): a battle
# axe per zone, gray / green / gold / red for your level, beside the quest
# shield when the zone has one; hover gives the range. Same mock as coords_test.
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
local info = { [1441] = { name = "Thousand Needles", parentMapID = 50, mapType = 3 }, [100] = { name = "Old", mapType = 3 },
               [50] = { name = "Kalimdor", parentMapID = 0, mapType = 2 } }
C_Map.GetMapInfo = function(id) return info[id] end
LEVEL = 30; UnitLevel = function() return LEVEL end
SHIELD = false
AetherLedger_API = { JournalZones = function()
  if not SHIELD then return {} end
  return { { map = 1441, name = "Thousand Needles", ready = { { level = 30, title = "X" } }, open = {} } } end }
local mt = getmetatable(New()); mt.SetTexture = function(s, t) s.texture = t end
function Axes() local o = {} for _,p in ipairs(AetherCoords_ZoneAxes) do if p.shown then o[#o+1] = p end end return o end
''')
ok = True
def check(c, msg):
    global ok
    print(("ok   " if c else "FAIL ") + msg); ok = ok and c
L.execute('WorldMapFrame:Show(); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
n = L.eval('#Axes()')
check(n == 1, "continent map: one axe (only Thousand Needles is on this mock continent): %d" % n)
if n == 1:
    pt = L.eval('Axes()[1].point')
    check(abs(pt[4] - 500) < 0.5 and abs(pt[5] + 350) < 0.5, "no shield: on the zone's middle (500, -350): %s, %s" % (pt[4], pt[5]))
    check(L.eval('Axes()[1].tex.texture').endswith('zl_axe_green'), "level 30 in 24-35: green")
    L.execute('local p = Axes()[1]; p.scripts.OnEnter(p)')
    lines = list(L.eval('LINES').values())
    check(lines[0] == "Thousand Needles" and "Levels 24–35" in lines[1] and "you: 30" in lines[1], "hover: zone, then range and your level: %s" % lines)
    check(L.eval('Axes()[1]:GetWidth()') == 24, "24 units (F, Dec 21)")
    check(lines[2] == "Green: your level range", "hover says what the green means (Dec 8): %s" % lines[2:])
for lvl, kind in ((40, 'gray'), (35, 'green'), (24, 'green'), (23, 'gold'), (20, 'gold'), (19, 'red'), (1, 'red')):
    got = L.eval('AetherCoords_AxeKind(24, 35, %d)' % lvl)
    check(got == kind, "level %d for 24-35: %s (%s)" % (lvl, kind, got))
L.execute('SHIELD = true; SlashCmdList.AETHERCOORDS("badges on"); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
pt = L.eval('Axes()[1].point')
check(abs(pt[4] - 524) < 0.5 and abs(pt[5] + 358) < 0.5, "with a quest shield: beside it, lower right (524, -358): %s, %s" % (pt[4], pt[5]))
L.execute('SHOWNMAP = 100; Tick()')
check(L.eval('#Axes()') == 0, "on a zone map: no axes (continent maps only)")
L.execute('SlashCmdList.AETHERCOORDS("levels off"); SHOWNMAP = 50; Tick()')
check(L.eval('#Axes()') == 0 and L.eval('AetherCoordsDB.zoneLevels') == False, "/mc levels off: none, and saved")
L.execute('SlashCmdList.AETHERCOORDS("levels on"); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(L.eval('#Axes()') == 1, "/mc levels on: back")
for c in ('gray', 'green', 'gold', 'red'):
    check(os.path.exists('/home/claude/brand/AetherHub/Media/zl_axe_%s.tga' % c), "art ships: zl_axe_%s.tga" % c)
from PIL import Image
for c in ('gray', 'green', 'gold', 'red'):
    im = Image.open('/home/claude/brand/AetherHub/Media/zl_axe_%s.tga' % c).convert('RGBA')
    check(im.size == (128, 128) and im.getpixel((0, 0))[3] == 0 and len(set(map(tuple, __import__('numpy').array(im).reshape(-1, 4).tolist()))) > 2000,
          "zl_axe_%s: 128 px painted art, clear corners (Dec 21 F)" % c)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
