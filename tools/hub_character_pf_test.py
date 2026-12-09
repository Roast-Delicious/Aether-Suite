# Your Character with the real AetherPathfinder on a warlock: its trainers by
# name, no hunter-only types, the profession and weapon master rows.
import sys
src=open('hub_pages_test.py').read()
exec(src.split("texts = list(L.eval")[0])
L.execute(r'''
UnitClass=function() return "Warlock","WARLOCK",9 end
GUID = "Player-1-0009"; UnitGUID = function(u) if u == "player" then return GUID end end
AetherPathfinder_API = nil
UnitFactionGroup = UnitFactionGroup or function() return "Horde" end
''')
d='/home/claude/brand/AetherPathfinder/'
for f in ['AetherPathfinder_Raw.lua','AetherPathfinder_Build.lua','AetherPathfinder_Arrange.lua','AetherPathfinder.lua']:
    try:
        L.execute(open(d+f).read().replace('local ADDON_NAME = ...','local ADDON_NAME = "AetherPathfinder"'))
    except Exception as e: print("load", f, str(e)[:200])
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") and o ~= HUBEV then pcall(o.OnEvent, o, "ADDON_LOADED", "AetherPathfinder") end end')
L.execute('AetherHub_Toggle("Character"); AetherHub_RebuildPage("Character")')
t=[x for x in L.eval('ALLTEXT').values() if isinstance(x,str)]
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
for k in ["Warlock Trainer", "Demon Trainer", "Weapon Masters", "Your Profession Trainers", "Your Profession Supplies", "All Profession Trainers", "Show NPC types for other classes"]:
    chk(k in t, "shown: " + k)
for k in ["Stable Master", "Ammo / Bows / Guns"]:
    chk(k not in t, "not for a warlock: " + k)
chk(not any("hit an error" in x for x in t), "the page builds without an error")
L.execute('AetherHub_Toggle("Map")')
t = [x for x in L.eval('ALLTEXT').values() if isinstance(x, str)]
chk("Flight Master" in t and "Open Your Character" in t, "Map & Waypoints: the other types, and a button to Your Character")
sys.exit(bad)
