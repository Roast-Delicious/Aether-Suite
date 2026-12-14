# AetherLedger travel planner, Nov 28 faction audit: Forever's Alliance,
# Skyborne and neutral routes, the one-way Auberdine -> Menethil -> Southshore
# loop, and rides on the same continent (tram, Teldrassil boat).
import lupa, sys
src = open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read()
part = src[src.index('local PREFIX'):src.index('-- ==========================================\n-- AETHER LOOK')]
L = lupa.LuaRuntime()
L.execute(r'''
FACTION = "Alliance"
UnitFactionGroup = function() return FACTION end
CreateVector2D = function(x, y) return { x = x, y = y, GetXY = function(v) return v.x, v.y end } end
-- a fake world: map -> continent and where its corner sits (yards)
WORLD = {
  [1453] = { 0, 0, 0, 1000 },        -- Stormwind City
  [1426] = { 0, 4000, 0, 2000 },     -- Dun Morogh (Ironforge)
  [1455] = { 0, 4814, 278, 600 },    -- Ironforge, inside Dun Morogh (Dec 14: the tram's Tinker Town end, IF 76.3, 51.3 = DM 63.6, 29.3)
  [1437] = { 0, 6000, -1000, 2000 }, -- Wetlands
  [1424] = { 0, 9000, 0, 2000 },     -- Hillsbrad Foothills
  [1439] = { 1, 0, 0, 2000 },        -- Darkshore
  [1438] = { 1, -4000, -3000, 2000 },-- Teldrassil
  [1413] = { 1, 4000, -9000, 8000 }, -- The Barrens (Ratchet ~8500 yd from Auberdine)
}
NAMES = { [1453]="Stormwind City", [1426]="Dun Morogh", [1455]="Ironforge", [1437]="Wetlands", [1424]="Hillsbrad Foothills", [1439]="Darkshore", [1438]="Teldrassil", [1413]="The Barrens" }
C_Map = {
  GetWorldPosFromMapPos = function(m, v) local w = WORLD[m]; if not w then return nil end
    return w[1], CreateVector2D(w[2] + v.x * w[4], w[3] + v.y * w[4]) end,
  GetMapInfo = function(m) return { name = NAMES[m] or ("Map" .. tostring(m)) } end,
  GetMapChildrenInfo = function() return {} end,       -- Zephras Isle / Riverglades not in this test world
  GetBestMapForUnit = function() return HERE[1] end,
  GetPlayerMapPosition = function() return CreateVector2D(HERE[2], HERE[3]) end,
}
''')
L.execute(part + '\nPLAN = Plan')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
def plan(here, dest):
    L.execute('HERE = { %d, %f, %f }' % here)
    L.execute('STEPS, WHY = PLAN({ name = "X", map = %d, x = %f, y = %f })' % dest)
    if L.eval('STEPS') is None: return ["(none) " + str(L.eval('WHY'))]
    return [L.eval('STEPS[%d].kind' % i) + ": " + L.eval('STEPS[%d].text' % i) for i in range(1, int(L.eval('#STEPS')) + 1)]
s = plan((1453, 0.5, 0.5), (1439, 0.4, 0.5))
expect("Stormwind -> Darkshore: the new Stormwind Harbor boat", s[:2],
       ["walk: Go to the Auberdine boat in Stormwind Harbor (Stormwind City 22, 57)", "ride: Take the boat to Auberdine"])
s = plan((1439, 0.33, 0.42), (1438, 0.40, 0.50))
expect("Auberdine -> Darnassus (same continent): the Rut'theran boat, not a swim",
       [x for x in s if x.startswith("ride")], ["ride: Take the boat to Rut'theran Village"])
s = plan((1453, 0.5, 0.5), (1426, 0.60, 0.30))
expect("Stormwind -> Ironforge (same continent): the Deeprun Tram", [x for x in s if x.startswith("ride")], ["ride: Take the tram to Ironforge"])
s = plan((1437, 0.10, 0.60), (1439, 0.4, 0.5))
expect("Menethil -> Darkshore: the loop boat, staying aboard past Southshore",
       [x for x in s if x.startswith("ride")], ["ride: Take the boat to Auberdine (stay aboard past Southshore)"])
s = plan((1424, 0.50, 0.70), (1437, 0.10, 0.60))
expect("Southshore -> Menethil: no boat back that way (one-way loop)", [x for x in s if "Menethil" in x and x.startswith("ride")], [])
s = plan((1453, 0.5, 0.5), (1453, 0.65, 0.45))
expect("a short walk stays a walk", [x.split(":")[0] for x in s], ["walk"])
L.execute('FACTION = "Alliance"')
# Nov 29 (user screenshot): at Stormwind's flight master with Menethil known,
# it sent Soup to fly to Wetlands and take the slow three-port boat.
L.execute('''AetherPathfinder_API = { FlightMasters = function() return {
  { name = "Dungar Longdrink", map = 1453, x = 0.71, y = 0.72, known = true },
  { name = "Shellei Brondir", map = 1437, x = 0.09, y = 0.60, known = true },
  { name = "Caylais Moonfeather", map = 1439, x = 0.36, y = 0.45, known = false },
} end }''')
s = plan((1453, 0.71, 0.72), (1439, 0.6, 0.6))
expect("at the Stormwind flight master -> Darkshore: Harbor boat, no flight to Wetlands", s[:2],
       ["walk: Go to the Auberdine boat in Stormwind Harbor (Stormwind City 22, 57)", "ride: Take the boat to Auberdine"])
expect("... and no flight at all on the way", [x for x in s if x.startswith("fly")], [])
s = plan((1453, 0.71, 0.72), (1437, 0.5, 0.5))
expect("Stormwind -> deep in Wetlands: still flies (long trip, known path)", [x.split(":")[0] + ":" + x.split(":")[1] for x in s if x.startswith("fly")],
       ["fly: Fly to Wetlands (Shellei Brondir), about 5 min in the air (estimate)"])
s = plan((1453, 0.71, 0.72), (1453, 0.40, 0.70))
expect("short walk across Stormwind: walk, no flight", [x.split(":")[0] for x in s], ["walk"])
# Nov 29 (user): from Auberdine, Ratchet known: flying there wins for a spot
# well inside its reach, walking for one much nearer Auberdine
L.execute('''AetherPathfinder_API = { FlightMasters = function() return {
  { name = "Caylais Moonfeather", map = 1439, x = 0.36, y = 0.45, known = true },
  { name = "Bragok", map = 1413, x = 0.685, y = 0.81, known = true },
} end }''')
s = plan((1439, 0.33, 0.42), (1413, 0.55, 0.6))
expect("Auberdine -> Barrens spot 2,000 yd from Ratchet (9,200 from Auberdine): fly to Ratchet",
       [x.split(":")[0] + ":" + x.split(":")[1] for x in s if x.startswith("fly")], ["fly: Fly to The Barrens (Bragok), about 9 min in the air (estimate)"])
s = plan((1439, 0.33, 0.42), (1413, 0.12, 0.85))
expect("Auberdine -> spot 5,300 yd away, 4,500 from Ratchet: walking is still faster", [x.split(":")[0] for x in s], ["walk"])
# Dec 10 (user screenshot): Trade District -> Lago Blackwrench (Ironforge 48, 9)
# with Ironforge's flight master known: take the tram, don't fly.
L.execute('''AetherPathfinder_API = { FlightMasters = function() return {
  { name = "Dungar Longdrink", map = 1453, x = 0.71, y = 0.72, known = true },
  { name = "Gryth Thurden", map = 1426, x = 0.55, y = 0.34, known = true },
} end }''')
s = plan((1453, 0.645, 0.74), (1426, 0.55, 0.33))
print("   ", s)
expect("Trade District -> Ironforge: the Deeprun Tram, no flight", ([x for x in s if x.startswith("ride")], [x for x in s if x.startswith("fly")]),
       (["ride: Take the tram to Ironforge"], []))
L.execute('AetherPathfinder_API = nil')
L.execute('FACTION = "Horde"')
s = plan((1453, 0.5, 0.5), (1439, 0.4, 0.5))
expect("Horde: no Alliance boats offered", s, ["(none) no zeppelin, boat or skyship route known to Darkshore"])
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
