# Quest shields on the continent map (AetherCoords 1.8.0, Dec 4): one shield
# per zone at its middle: gold ready, navy in progress, white available
# (empty panel = 0, 10+ = 9+); hover lists each quest with its level and
# Elite / Dungeon tags; click opens the zone's map. Same mock as coords_test.
import sys
src = open('coords_test.py').read()
exec(src.split("L.execute('''\nfor _,f in ipairs(FRAMES)")[0])
L.execute('''
for _,f in ipairs(FRAMES) do if f.scripts.OnEvent then EV = f end end
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherCoords"); EV.scripts.OnEvent(EV, "PLAYER_LOGIN")
function Tick() for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 1) end end end
local info = { [100] = { name = "Thousand Needles", parentMapID = 50, mapType = 3 }, [50] = { name = "Kalimdor", parentMapID = 0, mapType = 2 } }
C_Map.GetMapInfo = function(m) return info[m] end
AetherLedger_API = { JournalZones = function() return {
  { map = 100, name = "Thousand Needles",
    ready = { { level = 30, title = "Hand It In" }, { level = 31, title = "Also Done", elite = true } },
    open = { { level = 29, title = "Still Going", dungeon = "Razorfen Downs" } },
    avail = { { level = 30, title = "A" }, { level = 30, title = "B" }, { level = 30, title = "C" }, { level = 30, title = "D" },
              { level = 30, title = "E" }, { level = 30, title = "F" }, { level = 30, title = "G" }, { level = 30, title = "H" },
              { level = 30, title = "I" }, { level = 31, title = "J" }, { level = 32, title = "K" } } },
  { map = 999, name = "Somewhere Unknown", ready = { { level = 20, title = "Lost" } }, open = {} },
} end }
function WorldMapFrame:SetMapID(m) SHOWNMAP = m end
function Badges() local o = {} for _,p in ipairs(AetherCoords_ZoneBadges) do if p.shown then o[#o+1] = p end end return o end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute('WorldMapFrame:Show(); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
n = L.eval('#Badges()')
check(n == 1, "continent map: one badge (Thousand Needles; a zone not on this map is skipped): %d" % n)
if n == 1:
    pt = L.eval('Badges()[1].point')
    check(abs(pt[4] - 500) < 0.5 and abs(pt[5] + 350) < 0.5, "at the zone's middle on the continent (500, -350): %s, %s" % (pt[4], pt[5]))
    got = (L.eval('Badges()[1].ready.text'), L.eval('Badges()[1].open.text'), L.eval('Badges()[1].avail.text'))
    check(got == ("2", "1", "9+"), "numbers: gold 2 ready, navy 1 in progress, white 9+ (11 available): %s" % (got,))
    L.execute('LINES = {}; local p = Badges()[1]; p.scripts.OnEnter(p)')
    lines = [x for x in L.eval('LINES').values()]
    check(lines[:1] == ["Thousand Needles"] and "  [30] Hand It In" in lines
          and "Ready to turn in:" in lines and "In progress:" in lines and "Available to pick up:" in lines,
          "hover: the zone, then ready, in progress and available: %s" % lines[:6])
    check(any("Also Done" in x and "Elite" in x for x in lines), "hover: Elite tag on an elite quest")
    check(any(x.startswith("Shield numbers:") for x in lines), "hover says what the numbers are (Dec 8)")
    check(any("Still Going" in x and "Dungeon: Razorfen Downs" in x for x in lines), "hover: Dungeon tag with the dungeon's name")
    L.execute('local p = Badges()[1]; p:Set({ map = 100, name = "X", ready = {}, open = { 1 }, avail = {} })')
    check(L.eval('Badges()[1].ready.text') == "" and L.eval('Badges()[1].avail.text') == "", "zero: that panel stays empty")
    L.execute('local p = Badges()[1]; p.scripts.OnClick(p)')
    check(L.eval('SHOWNMAP') == 100, "click: the zone's map opens (SetMapID 100)")
L.execute('SHOWNMAP = 100; Tick()')
check(L.eval('#Badges()') == 0, "on a zone map: no badges (continent maps only)")
L.execute('SlashCmdList.AETHERCOORDS("badges off"); SHOWNMAP = 50; Tick()')
check(L.eval('#Badges()') == 0 and L.eval('AetherCoordsDB.badges') == False, "/mc badges off: none, and saved")
L.execute('SlashCmdList.AETHERCOORDS("badges on"); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(L.eval('#Badges()') == 1, "/mc badges on: back")
import os
src = open('/home/claude/brand/AetherCoords/AetherCoords.lua').read()
check("local ARRIVE_YARDS, HUB_YARDS = 30, 40" in src, "markers clear within 30 yards (waypoints) and 40 (quest stops)")
check(os.path.exists('/home/claude/brand/AetherHub/Media/zm_shield_a_green.tga'), "the shield art ships in AetherHub/Media")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
