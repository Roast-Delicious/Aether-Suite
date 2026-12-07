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
chk(names(1453) == [], "skill 40: no built-in Stormwind spot (cities come from the data file)")
L.execute('FISH.rank = 100; AetherPathfinder_API.ForgetKnown()')
chk(names(1429) == ["Crystal Lake, Goldshire"], "skill 100: Elwynn shows (user: 'at 100 I see nothing'); city spots come from the data file")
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
# pool spots from the Classic spawn data (Dec 7: none showed in Westfall at 104)
L.execute(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Fish.lua').read())
L.execute('PROFS = { FISH }; FISH.rank = 104; NAMES[1436] = "Westfall"; AetherPathfinder_API.ForgetKnown(); AetherPathfinder_API.Refresh()')
wf = names(1436)
chk(len(wf) == 6 and all("Oily Blackmouth" in n for n in wf), "Westfall at 104: six pool spots along the coast (%d)" % len(wf))
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(1436, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('OUT[1].sub') == "Fishing pools spawn here (8 spots)" and E('OUT[1].dim') is None, "pool pin: what it is, bright in a green zone")
chk(all(0 < E('OUT[%d].x' % i) < 1 and 0 < E('OUT[%d].y' % i) < 1 for i in range(1, len(wf) + 1)), "coordinates are 0-1")
chk(names(1434) == ["Oily Blackmouth School"], "Stranglethorn at 104 (gray): only the pool you hovered, no built-in pool spots")
L.execute('FISH.rank = 160; AetherPathfinder_API.ForgetKnown()')
chk(len(names(1434)) == 1 + 8 + 1, "Stranglethorn at 160: Booty Bay, eight pool spots, the hovered pool")
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(2548, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('#OUT') == 8 and E('OUT[1].sub') == "Caught here in WoW Forever" and E('OUT[1].name').startswith("Firefin Snapper"), "Riverglades (new Forever zone): eight spots from Forever catches")
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(2482, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('#OUT') == 3 and E('OUT[1].name') == "Elemental Water", "Mount Hyjal: Elemental Water at the summit lake and two Firefin spots")
L.execute('FISH.rank = 104; AetherPathfinder_API.ForgetKnown(); OUT = {}; AetherPathfinder_API.ForEachOnMap(1436, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('OUT[1].lines[1][1]') == "Fishing 75 here: every catch lands (you: 104)" and E('OUT[1].lines[1][2]') < 0.2, "Westfall pin: the zone's fishing level, green")
chk(E('OUT[1].lines[2][1]') == "You can fish here at any skill" and E('OUT[1].source') == "From the game's pool spawn points", "...where you can start, and where the spot comes from")
L.execute('NAMES[1433] = "Redridge Mountains"; OUT = {}; AetherPathfinder_API.ForEachOnMap(1433, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('OUT[1].lines[1][1]') == "Fishing 150 here: every catch lands (you: 104)" and E('OUT[1].lines[1][2]') == 1 and E('OUT[1].lines[2][1]') == "You can start fishing here at 55", "Redridge at 104: 150 in gold (some get away), start at 55")
L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(2548, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('OUT[1].lines[1][1]') == "This zone's fishing level isn't known yet" and E('OUT[1].source') == "From Wowhead's WoW Forever map", "Riverglades: level not known yet, Wowhead source")
L.execute('NAMES[1453] = "Stormwind City"; OUT = {}; AetherPathfinder_API.ForEachOnMap(1453, function(npc) if npc.cats and npc.cats.fishing then OUT[#OUT+1] = npc end end)')
chk(E('#OUT') == 6 and E('OUT[1].x') > 0.58 and E('OUT[1].lines[1][1]') == "Fishing 75 here: every catch lands (you: 104)", "Stormwind: six spots from Forever catches, off the trainer's marker, with the level (user Dec 7 06:52)")
sys.exit(bad)
