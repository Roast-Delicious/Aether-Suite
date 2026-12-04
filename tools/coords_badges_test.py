# Quest counts on the continent map (AetherCoords, Dec 4): one badge per zone
# with journal quests, at the zone's middle, "?" ready + "..." open counts,
# hover lists them, click opens the zone's map. Same mock as coords_test.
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
  { map = 100, name = "Thousand Needles", ready = { "[30] Hand It In", "[31] Also Done" }, open = { "[29] Still Going" } },
  { map = 999, name = "Somewhere Unknown", ready = { "[20] Lost" }, open = {} },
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
    check((L.eval('Badges()[1].ready.count.text'), L.eval('Badges()[1].open.count.text')) == (2, 1), "counts: 2 ready (?), 1 open (...)")
    L.execute('LINES = {}; local p = Badges()[1]; p.scripts.OnEnter(p)')
    lines = [x for x in L.eval('LINES').values()]
    check(lines[:1] == ["Thousand Needles"] and "  [30] Hand It In" in lines and "  [29] Still Going" in lines
          and "Ready to turn in:" in lines and "In progress:" in lines, "hover: the zone, then its ready and open quests: %s" % lines[:6])
    L.execute('local p = Badges()[1]; p.scripts.OnClick(p)')
    check(L.eval('SHOWNMAP') == 100, "click: the zone's map opens (SetMapID 100)")
L.execute('SHOWNMAP = 100; Tick()')
check(L.eval('#Badges()') == 0, "on a zone map: no badges (continent maps only)")
L.execute('SlashCmdList.AETHERCOORDS("badges off"); SHOWNMAP = 50; Tick()')
check(L.eval('#Badges()') == 0 and L.eval('AetherCoordsDB.badges') == False, "/mc badges off: none, and saved")
L.execute('SlashCmdList.AETHERCOORDS("badges on"); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(L.eval('#Badges()') == 1, "/mc badges on: back")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
