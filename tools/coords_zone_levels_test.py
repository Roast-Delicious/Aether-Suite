# Zone levels on the continent map (AetherCoords 1.11.0, Dec 23 04:53, "why
# are we using two icons when we could use one?"): one small shield for every
# zone: a mark where there are quests, blank where there are none; no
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
-- the look: whose art, and the level color its banner is tinted with
mt.SetVertexColor = function(t, r, g, b) t.tint = { r, g, b } end; mt.SetTexCoord = function(t, a, b, c, d) t.tc = { a, b, c, d } end
function LOOK(p)
  local side = p.art.texture:match("zm_axes_(%a)$")
  assert(p.cloth.texture:match("zm_cloth_" .. side .. "$") and p.face.texture:match("zm_face_" .. side .. "$"))
  for k, c in pairs(AetherCoords_ZM.TINT) do c = c[side] or c; if c[1] == p.cloth.tint[1] and c[3] == p.cloth.tint[3] then return side .. " " .. k end end end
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
def nums(): return L.eval('Badges()[1].mark.text') or ""
L.execute('WorldMapFrame:Show(); COMING = nil; AetherLedger_API.ComingQuests = function(m) if COMING then return COMING[1], COMING[2] end end; API = AetherLedger_API'); again()
base = None
check(n() == 1 and nums() == "", "no quests: one shield, blank")
b = L.eval('Badges()[1]'); small = b.scale
check(all(near(p, q) for p, q in zip(spot(b), (500 * small / 0.744, 350 * small / 0.744))), "on the zone's middle: %s" % (spot(b),))
check(L.eval('LOOK(Badges()[1])') == 'a green', "level 30 in 24-35, Alliance: green flag")
check(L.eval('Badges()[1].trim.shown') == True, "... with a gold edge")
t = tip()
check(t[0] == "Thousand Needles" and "Levels 24–35" in t[1] and "you: 30" in t[1] and t[2] == "Green: your level range", "hover: zone, range, meaning")
check("No quests for you here right now." in t and not any("to hand in" in x for x in t), "... and why it's blank: %s" % t[3:])
L.execute('COMING = { 36, 16 }'); check("No quests for you yet. 16 open at level 36." in tip(), "quests to come: says when")
L.execute('COMING = { 31, 1 }'); check("No quests for you yet. 1 opens at level 31." in tip(), "one: opens")
for lvl, kind in ((40, 'gray'), (35, 'green'), (24, 'green'), (23, 'gold'), (20, 'gold'), (19, 'red'), (1, 'red')):
    check(L.eval('AetherCoords_ZoneKind(24, 35, %d)' % lvl) == kind, "level %d for 24-35: %s" % (lvl, kind))
again('LEVEL = 40'); check(n() == 0, "outleveled, no quests: no shield")
again('SHIELD = true; SlashCmdList.AETHERCOORDS("badges on")')
check(n() == 1 and nums() == "?" and L.eval('LOOK(Badges()[1])') == 'a gray', "outleveled, a quest there: the shield, gray flag")
again('LEVEL = 30; FACTION = "Horde"')
b = L.eval('Badges()[1]')
check(abs(small - b.scale) < 1e-6, "with quests: the same small size")
check(L.eval('LOOK(Badges()[1])') == 'h green', "a Horde character: the skull shield")
check(L.eval('Badges()[1].trim.shown') == False, "... no gold edge on its banner")
again('SHIELD = false'); check(L.eval('LOOK(Badges()[1])') == 'h green' and nums() == "" and near(L.eval('Badges()[1].scale') / small * 100, 100), "the quest gone: blank again, the old mark cleared")
again('SHIELD = true; FACTION = "Alliance"; LEVEL = 19')
check(L.eval('LOOK(Badges()[1])') == 'a red', "level 19: red flag")
t = tip(); check("Levels 24–35" in t[1] and "Ready to turn in:" in t, "one tooltip: levels and quests")
again('SlashCmdList.AETHERCOORDS("levels off")')
check(L.eval('LOOK(Badges()[1])') == 'a city' and L.eval('AetherCoordsDB.zoneLevels') == False and not any("Levels" in x for x in tip()), "/mc levels off: quest shields only, a plain flag; saved")
again('SHIELD = false'); check(n() == 0, "... and no blank ones")
again('SHIELD = true; SlashCmdList.AETHERCOORDS("badges off")'); check(n() == 0, "both off: nothing")
again('SlashCmdList.AETHERCOORDS("levels on")')
check(n() == 1 and nums() == "" and not any("No quests" in x for x in tip()), "levels on, quest shields off: a blank one that doesn't claim there are no quests")
L.execute('SHOWNMAP = 100; Tick()'); check(n() == 0, "on a zone map: none (continent maps only)")
# two shields too close: Ironforge and Dun Morogh sideways, Alterac and Hillsbrad up and down (the user's map)
def pair(a, b, dx, dy):
    L.execute("""
    LEVEL = 35; info[%d] = { name = "A", parentMapID = 50, mapType = 3 }; info[%d] = { name = "B", parentMapID = 50, mapType = 3 }
    AetherCoords_SpotFix[50] = { [%d] = { 0.30, 0.30 }, [%d] = { 0.30 + %r / 1000, 0.30 + %r / WorldMapFrame.ScrollContainer.Child:GetHeight() } }
    API.JournalZones = function() return { { map = %d, name = "A", ready = {}, open = {}, avail = { { level = 35, title = "A" } } }, { map = %d, name = "B", ready = {}, open = {}, avail = { { level = 35, title = "B" } } } } end
    """ % (a, b, a, b, dx, dy, a, b)); again('SlashCmdList.AETHERCOORDS("badges on")')
    P = {q.zone.map: q for q in L.eval('Badges()').values()}; p, q = P[a].point, P[b].point
    return p[4] * .744, -p[5] * .744, q[4] * .744, -q[5] * .744, P
x1, y1, x2, y2, P = pair(1455, 1426, -9, 14)
check(near(x1 - x2, 20.8) and near(y2 - y1, 14) and near(x1 + x2, 591), "9 apart sideways, 14 down: evenly out to 21 sideways (%.1f)" % (x1 - x2))
check(P[1455].kind == 'city' and P[1426].kind == 'gray', "a city's plain flag; Dun Morogh's gray one at 35")
x1, y1, x2, y2, P = pair(1416, 1424, -3, 28)
check(near(y2 - y1, 28) and near(x1 - x2, 20.8), "Alterac over Hillsbrad, 28 down: at this size sideways is shorter, so its banner hangs beside the next shield (%.1f)" % (x1 - x2))
x1, y1, x2, y2, P = pair(1416, 1424, -3, 36)
check(near(y2 - y1, 47.6) and near(x2 - x1, -3), "36 down: 48, so the banner clears the next gem (%.1f)" % (y2 - y1))
L.execute('SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(near(-{q.zone.map: q for q in L.eval('Badges()').values()}[1424].point[5] * .744, y2), "they stay put when the map is drawn again")
# Eastern Kingdoms, the sixteen zones on the user's own map (Dec 23 shot, blade centers read off it): 20% bigger, and still
# no shield's face covers another's
XY = [(557, 18), (903, 533), (966, 838), (580, 892), (395, 1505), (856, 1541), (131, 1770), (553, 1812), (941, 138), (618, 1100), (670, 1308), (734, 1795), (884, 1968), (1059, 1111), (1136, 1322), (1067, 1772)]
L.execute("FIX = {}; JZ = {}; H = WorldMapFrame.ScrollContainer.Child:GetHeight()")
for i, (x, y) in enumerate(XY): L.execute("info[%d] = { name = 'Z', parentMapID = 50, mapType = 3 }; FIX[%d] = { %r / 1000, %r / H }; JZ[#JZ + 1] = { map = %d, name = 'Z', ready = {}, open = {}, avail = { { level = 35, title = 'A' } } }" % (7000 + i, 7000 + i, 100 + x / 4.254, 60 + y / 4.254, 7000 + i))
L.execute("AetherCoords_SpotFix[50] = FIX; API.JournalZones = function() return JZ end"); again()
Q = [(q.point[4] * .744, -q.point[5] * .744) for q in L.eval('Badges()').values() if q.zone.map >= 7000]; k = 30 / 73 * .744
over = [(i, j) for i in range(16) for j in range(i) if abs(Q[i][0] - Q[j][0]) < 61 * k and abs(Q[i][1] - Q[j][1]) < 73 * k]
check(len(Q) == 16 and not over, "his Eastern Kingdoms, 16 zones: no shield covers another %s" % (over or ""))
# the banners in the wind
L.execute("WIND = function(s) AetherCoords_ZM.driver.scripts.OnUpdate(AetherCoords_ZM.driver, s) end; F0 = {}; for i, p in ipairs(Badges()) do F0[i] = p.cloth.tc[1] .. ':' .. p.cloth.tc[3] end")
check(len(set(L.eval('F0').values())) > 8, "each zone's banner starts at its own moment")
L.execute("WIND(0.07); N = 0; for i, p in ipairs(Badges()) do if p.cloth.tc[1] .. ':' .. p.cloth.tc[3] ~= F0[i] then N = N + 1 end; assert(p.trim.tc[1] == p.cloth.tc[1] and p.trim.tc[3] == p.cloth.tc[3]) end"); check(L.eval('N') == n(), "a fifteenth of a second on: every banner moved, its gold edge with it")
L.execute("local p = Badges()[1]; local s = {}; C = 0; for i = 1, 60 do WIND(1 / 15 + 1e-6); local t = p.cloth.tc; assert(t[1] >= 0 and t[2] <= 1 and t[3] >= 0 and t[4] <= 1); local k = t[1] .. ':' .. t[3]; if not s[k] then s[k] = true; C = C + 1 end end"); check(L.eval('C') == 60, "four seconds: all 60 frames")
again('SlashCmdList.AETHERCOORDS("wind off")'); check(L.eval('AetherCoords_ZM.driver.shown') == False and L.eval('AetherCoordsDB.flagWind') == False, "/mc wind off: they hang still, nothing runs; saved")
again('SlashCmdList.AETHERCOORDS("wind on")'); check(L.eval('AetherCoords_ZM.driver.shown') == True, "/mc wind on: again")
L.execute('SHOWNMAP = 100; Tick()'); check(L.eval('AetherCoords_ZM.driver.shown') == False, "a zone's map has no shields: nothing runs")
L.execute("function Quick() for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 0.001) end end end; SHOWNMAP = 50; Quick()"); check(n() > 10, "back on the continent: the shields are there on the very next frame")
L.execute('SHOWNMAP = 100; Quick()'); check(n() == 0, "... and gone as fast")
import time; L.execute('SHOWNMAP = 50; Tick()'); t0 = time.perf_counter(); L.execute('for _ = 1, 3000 do WIND(1 / 15 + 1e-6) end'); ms = (time.perf_counter() - t0) / 3
print("     a step of the wind, %d banners: %.3f ms, 15 a second" % (n(), ms)); check(ms < 1, "cheap")
from PIL import Image
for side in 'ah':
    for c in ('gray', 'green', 'gold', 'red', 'city'):
        im = Image.open('/home/claude/brand/AetherHub/Media/zm_shield_%s_%s.tga' % (side, c)).convert('RGBA')
        check(im.size == (128, 128) and im.getbbox()[2] <= 112 and im.getbbox()[3] <= 126, "art: zm_shield_%s_%s" % (side, c))
for f, z in (('axes_a', 128), ('axes_h', 128), ('face_a', 128), ('face_h', 128), ('cloth_a', 512), ('cloth_h', 512), ('trim_a', 512)):
    check(Image.open('/home/claude/brand/AetherHub/Media/zm_%s.tga' % f).size == (z, z), "art: zm_" + f)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
