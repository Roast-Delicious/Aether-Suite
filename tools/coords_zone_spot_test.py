# AetherCoords 1.9.8 (Dec 21): a zone's shield and axe go on the zone's own
# land. Darkshore's map-area middle was in Felwood (user 08:48: "Axes are
# misaligned"; their /run: "Darkshore -> Felwood", every other zone right).
import sys
src = open('coords_axes_test.py').read()
exec(src.split("ok = True")[0])
L.execute('''
CALLS = 0
-- the zone (1441) is only the strip left of x = 0.4 on this continent; the
-- middle of its map area belongs to a neighbor
C_Map.GetMapInfoAtPosition = function(m, x, y)
  CALLS = CALLS + 1
  if x < 0.4 then return { mapID = 1441, parentMapID = 50 } end
  return { mapID = 1448, parentMapID = 50 }
end
''')
ok = True
def check(c, msg):
    global ok
    print(("ok   " if c else "FAIL ") + msg); ok = ok and c
L.execute('WorldMapFrame:Show(); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
pt = L.eval('Axes()[1].point')
check(pt[4] < 400, "the axe moves onto the zone's own land (x %.1f < 400; was 500)" % pt[4])
x, y = L.eval('AetherCoords_ZoneSpot(1441, 50)')
check(L.eval('C_Map.GetMapInfoAtPosition(50, %r, %r).mapID' % (x, y)) == 1441, "its spot is inside the zone (%.3f, %.3f)" % (x, y))
L.execute('SHIELD = true; SlashCmdList.AETHERCOORDS("badges on"); SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
b = [p for p in L.eval('AetherCoords_ZoneBadges').values() if p.shown]
check(len(b) == 1 and b[0].point[4] < 400, "the quest shield moves with it")
pa = L.eval('Axes()[1].point')
check(abs(pa[4] - b[0].point[4] - 22) < 0.5, "the axe still sits beside the shield")
n = L.eval('CALLS')
L.execute('SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()')
check(L.eval('CALLS') == n, "worked out once, then kept (no new lookups: %d)" % (L.eval('CALLS') - n))
# Dec 21 09:00: hand-placed spots win (Felwood's middle is drawn as Mount
# Hyjal; Darkshore's axe goes under its shield)
fx, fy = L.eval('AetherCoords_ZoneSpot(1448, 1414)')
check((round(fx, 4), round(fy, 4)) == (0.4815, 0.3211), "Felwood on Kalimdor: the hand-placed spot (%.4f, %.4f)" % (fx, fy))
check(L.eval('AetherCoords_SpotFix[1414][1439][4]') == -26, "Darkshore: axe under its shield")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
