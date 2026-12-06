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
chk(names(1429) == ["Crystal Lake, Goldshire"], "skill 40: Crystal Lake in Elwynn")
chk(names(1453) == [], "skill 40: not Stormwind's 75-150 spot yet")
L.execute('FISH.rank = 90; AetherPathfinder_API.ForgetKnown()')
chk(names(1429) == [] and names(1453) == ["Stormwind"], "skill 90: Stormwind, Elwynn's gone")
L.execute('FISH.rank = 240; AetherPathfinder_API.ForgetKnown()')
chk(names(1434) == ["Savage Coast (Blue Sailfin)"], "skill 240: Stranglethorn's Savage Coast, not Booty Bay")
L.execute('FISH.rank = 310; AetherPathfinder_API.ForgetKnown()')
chk(names(1446) == ["Lost Rigger Cove (wreckage pools)"], "past 300: Tanaris")
# pools
L.execute('PX, PY = 0.30, 0.40; C_Map.GetBestMapForUnit = function() return 1434 end; C_Map.GetPlayerMapPosition = function() return { GetXY = function() return PX, PY end } end')
L.execute('AetherPathfinder_API.LearnPool("Oily Blackmouth School")')
chk("Oily Blackmouth School" in names(1434), "hovered a pool: it's on the map")
L.execute('PX = 0.301; AetherPathfinder_API.LearnPool("Floating Debris")')
chk(len(names(1434)) == 1, "a pool right next to it: the same spot")
L.execute('AetherPathfinder_API.LearnPool("Goldshire Guard")')
chk(names(1434) == ["Oily Blackmouth School"], "not a pool: nothing learned")
# no Fishing: off
L.execute('PROFS = {}; AetherPathfinder_API.ForgetKnown()')
chk(E('AetherPathfinder_API.Shown("fishing")') is False and names(1434) == [], "no Fishing: no fishing spots")
sys.exit(bad)
