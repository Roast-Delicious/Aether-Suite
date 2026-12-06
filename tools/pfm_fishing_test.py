# AetherPathfinder (Dec 6): Fishing Spots. Built-in spots show while your
# Fishing skill is in their range; pools you hover are remembered for every
# character; Auto: on only with Fishing.
import sys
src = open('/home/claude/tools/pfm_test.py').read()
exec(src.split("def run(label):")[0])
L.execute('''FISH = { key = "fishing", name = "Fishing", rank = 40, max = 75 }
PROFS = { FISH }
AetherHub_Profile = { Get = function() return { professions = PROFS } end }
ME = "Player-1-0001"; UnitGUID = function(u) if u == "player" then return ME end return NPC_GUID end
AetherPathfinder_API.ForgetKnown()''')
def names(m):
    L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(%d, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc.name end end)' % m)
    return list(L.eval('OUT').values())
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
E = L.eval
chk(E('AetherPathfinder_API.Shown("fishing")') is True, "with Fishing: Fishing Spots on (Auto)")
L.execute('''NAMES = { [1429] = "Elwynn Forest", [1453] = "Stormwind City", [1434] = "Stranglethorn Vale", [1446] = "Tanaris", [1433] = "Redridge Mountains" }
C_Map.GetMapInfo = function(id) return { name = NAMES[id], mapType = 3 } end
AetherPathfinder_API.Refresh()''')
chk(names(1429) == ["Crystal Lake, Goldshire"], "skill 40: Crystal Lake in Elwynn (green)")
chk(names(1453) == [], "skill 40: Stormwind's spot waits for skill 75")
L.execute('FISH.rank = 100; AetherPathfinder_API.ForgetKnown()')
chk(names(1429) == ["Crystal Lake, Goldshire"] and names(1453) == ["Stormwind"], "skill 100: Elwynn and Stormwind both show (user: 'at 100 I see nothing')")
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(1429, function(npc) if npc.cats and npc.cats.fishing then OUT[1] = tostring(npc.dim) end end)')
chk(E('OUT[1]') == "nil", "green zone: bright")
chk(names(1434) == [], "skill 100 in Stranglethorn (225, can't fish below 130): hidden")
L.execute('FISH.rank = 160; AetherPathfinder_API.ForgetKnown()')
chk(names(1434) == ["Booty Bay docks"], "skill 160 in Stranglethorn: Booty Bay, not the 225 quest fish yet")
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(1434, function(npc) if npc.cats and npc.cats.fishing then OUT[1] = npc.dim end end)')
chk(E('OUT[1]') == 0.5, "...dimmed: some fish get away there")
L.execute('FISH.rank = 310; AetherPathfinder_API.ForgetKnown()')
chk(set(names(1434)) == {"Booty Bay docks", "Savage Coast (Blue Sailfin)"} and names(1446) == ["Lost Rigger Cove (wreckage pools)"], "past 300: everything, Tanaris too")
# pools
L.execute('PX, PY = 0.30, 0.40; C_Map.GetBestMapForUnit = function() return 1434 end; C_Map.GetPlayerMapPosition = function() return { GetXY = function() return PX, PY end } end')
L.execute('AetherPathfinder_API.LearnPool("Oily Blackmouth School")')
chk("Oily Blackmouth School" in names(1434), "hovered a pool: it's on the map")
L.execute('PX = 0.301; AetherPathfinder_API.LearnPool("Floating Debris")')
chk(len(names(1434)) == 3, "a pool right next to it: the same spot")
L.execute('AetherPathfinder_API.LearnPool("Goldshire Guard")')
chk(len(names(1434)) == 3, "not a pool: nothing learned")
# no Fishing: off
L.execute('PROFS = {}; AetherPathfinder_API.ForgetKnown()')
chk(E('AetherPathfinder_API.Shown("fishing")') is False and names(1434) == [], "no Fishing: no fishing spots")
# zone levels on a continent map
def st(z, k): return tuple(L.eval('{AetherPathfinder_API.FishZoneState("%s", %d)}' % (z, k)).values())
chk(st("Elwynn Forest", 100)[:2] == (25, "green"), "Elwynn: 25, green at 100")
chk(st("Redridge Mountains", 100)[:2] == (150, "yellow"), "Redridge: 150 (as Method says), yellow at 100")
chk(st("Stranglethorn Vale", 100)[:2] == (225, "gray"), "Stranglethorn: 225, gray at 100")
chk(st("Feralas", 300)[:2] == (300, "green"), "Feralas: 300")
chk(st("Nowhere", 100) == (), "zones without a level: none")
sys.exit(bad)
