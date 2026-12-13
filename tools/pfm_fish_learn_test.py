# AetherPathfinder 1.20.3 (Dec 13): learned pools come only from a pool you
# point at in the world. Before, hovering Pathfinder's own pool pins on the
# world map ("Oily Blackmouth, Floating Debris") saved a "pool" where you
# stood, out on dry land (user's Duskwood screenshot, 68.4, 58.0).
import sys
src = open('/home/claude/tools/pfm_test.py').read()
exec(src.split("def run(label):")[0])
L.execute('''FISH = { key = "fishing", name = "Fishing", rank = 211, max = 225 }
PROFS = { FISH }
AetherHub_Profile = { Get = function() return { professions = PROFS } end }
ME = "Player-1-0001"; UnitGUID = function(u) if u == "player" then return ME end return NPC_GUID end
NAMES = { [1431] = "Duskwood" }
C_Map.GetMapInfo = function(id) return { name = NAMES[id], mapType = 3 } end
PX, PY = 0.684, 0.580
C_Map.GetBestMapForUnit = function() return 1431 end
C_Map.GetPlayerMapPosition = function() return { GetXY = function() return PX, PY end } end
AetherPathfinder_API.ForgetKnown(); AetherPathfinder_API.Refresh()''')
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
E = L.eval
def learned():
    L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(1431, function(npc) if npc.id and npc.id:find("^pool:") then OUT[#OUT+1] = npc.name end end)')
    return list(E('OUT').values())
# names only our pins use
L.execute('AetherPathfinder_API.LearnPool("Oily Blackmouth, Floating Debris")')
L.execute('AetherPathfinder_API.LearnPool("Oily Blackmouth, Floating Debris +2")')
L.execute('AetherPathfinder_API.LearnPool("Stonescale Eel +3")')
chk(learned() == [], "our own pin names (comma, +N): nothing learned")
L.execute('AetherPathfinder_API.LearnPool("Floating Debris")')
chk(learned() == ["Floating Debris"], "a real pool name still learns")
# where the tooltip comes from
L.execute('''UIParent = UIParent or {}; WorldFrame = WorldFrame or {}; MAPPIN = {}
FOCUS = WorldFrame; GetMouseFoci = function() return { FOCUS } end
function TIP(owner) return { GetOwner = function() return owner end } end''')
chk(E('AetherPathfinder_API.OverTheWorld(TIP(UIParent))') is True, "pool in the world (UIParent's tooltip, mouse on the world): counts")
chk(E('AetherPathfinder_API.OverTheWorld(TIP(MAPPIN))') is False, "tooltip owned by a map pin: doesn't count")
L.execute('FOCUS = MAPPIN')
chk(E('AetherPathfinder_API.OverTheWorld(TIP(UIParent))') is False, "mouse over a window or the map: doesn't count")
L.execute('GetMouseFoci = function() return {} end')
chk(E('AetherPathfinder_API.OverTheWorld(TIP(UIParent))') is True, "mouse over nothing (the world, no frame): counts")
# old bad spots are cleaned up on load, good ones stay
L.execute('''AetherPathfinderDB = { fishSpots = { [1431] = {
    { 0.684, 0.580, "Oily Blackmouth, Floating Debris" },
    { 0.300, 0.300, "Floating Debris" },
    { 0.400, 0.700, "Oily Blackmouth, Floating Debris +2" } },
  [1436] = { { 0.5, 0.5, "Stonescale Eel, Oily Blackmouth +3" } } } }
AetherPathfinderCharDB = {}
AetherPathfinder_API.LoadData(); AetherPathfinder_API.Refresh()''')
chk(learned() == ["Floating Debris"], "on load: pin-name spots removed, the real pool kept")
chk(E('AetherPathfinderDB.fishSpots[1436]') is None, "a zone left with no spots is removed")
sys.exit(bad)
