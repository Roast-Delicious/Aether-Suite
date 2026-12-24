# AetherPathfinder (Dec 2026): NPC types per character, following its class
# and professions. A warlock never sees stable masters or ammo; its demon
# trainer is on; its profession trainers and supplies follow what it has
# learned; weapon masters only for weapons it can still learn; a hunter that
# played before keeps its choices; ticking one by hand sticks until Auto.
import sys
src = open('/home/claude/tools/pfm_test.py').read()
head = src.split("def run(label):")[0]
head = head.replace('UnitClass = function() return "Hunter","HUNTER" end',
                    'CLASS = "WARLOCK"; UnitClass = function() return "x", CLASS end')
head = head.replace('UnitGUID = function() return NPC_GUID end',
                    'ME = "Player-1-0001"; UnitGUID = function(u) if u == "player" then return ME end return NPC_GUID end')
# a seed with the NPC types this test needs, and your skills
head = head.replace('''L.execute(open(d+'AetherPathfinder.lua').read(), 'AetherPathfinder')''', r'''L.execute(r"""
AetherPathfinder_Seed = { [100] = {
 {1,"Stab","Stable Master",8192,2,0.5,0.45},
 {2,"Bowy","Bowyer",4,2,0.5,0.46},
 {3,"Demon Guy","Demon Trainer",16,2,0.5,0.47},
 {4,"Lock T","Warlock Trainer",16,2,0.5,0.48},
 {5,"Skin T","Skinning Trainer",16,2,0.5,0.49},
 {6,"Tailor T","Tailoring Trainer",16,2,0.5,0.51},
 {7,"Tailor S","Tailoring Supplies",4,2,0.5,0.52},
 {8,"Reag","Reagents",4,2,0.5,0.53},
 {11870,"Archibald","Weapon Master",16,2,0.5,0.54},
 {2704,"Hanashi","Weapon Master",16,2,0.5,0.55},
}}
PROFS = { { key = "tailoring", name = "Tailoring", rank = 40, max = 75 } }
AetherHub_Profile = { Get = function() return { professions = PROFS } end }
SKILLS = { "Daggers", "Wands" }
GetNumSkillLines = function() return #SKILLS end
GetSkillLineInfo = function(i) return SKILLS[i], false end
""")
L.execute(open(d+'AetherPathfinder.lua').read(), 'AetherPathfinder')''')
exec(head)
E = L.eval
API = 'AetherPathfinder_API'
def shown_on_map():
    L.execute('''
    SHOWN = {}
    AetherPathfinder_API.Refresh()
    AetherPathfinder_API.ForEachOnMap(100, function(npc) end)
    ''')
    # what the map would draw: MainCategory via the pins
    L.execute('tick(2)')
import re
def names():
    shown_on_map()
    return set(n.strip() for n in re.findall(r'([^@]+?)@-?[\d.]+,-?[\d.]+', L.eval('shownPins()')))
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1

L.execute('Minimap.zoom=0')   # 466 yards: everything on map 100 is near
got = names()
chk(E(API + '.Fits("stable")') is False and "Stab" not in got, "warlock: no stable masters")
chk("Bowy" not in got, "warlock: no ammo vendors")
chk("Demon Guy" in got and E(API + '.LabelFor("classpet")') == "Demon Trainer", "warlock: demon trainer on, labeled Demon Trainer")
chk("Lock T" in got, "warlock: its class trainer")
chk("Tailor T" in got and "Skin T" not in got, "your profession trainer only (Tailoring, not Skinning)")
chk("Tailor S" in got and "Reag" not in got, "your profession supplies only")
chk("Archibald" in got, "Archibald teaches swords, which a warlock can still learn")
chk("Hanashi" in got, "Hanashi teaches staves, which a warlock can still learn")
L.execute('SKILLS = { "Daggers", "Wands", "Staves" }; AetherPathfinder_API.ForgetKnown()')
got = names()
chk("Hanashi" not in got and "Archibald" in got, "staves learned: Hanashi drops off, Archibald stays (swords)")
# a new profession: shows up by itself
L.execute('PROFS[#PROFS + 1] = { key = "skinning", name = "Skinning", rank = 1, max = 75 }; AetherPathfinder_API.ForgetKnown()')
chk("Skin T" in names(), "learned Skinning: its trainer appears")
# dropping every profession turns the Auto pair off
L.execute('PROFS = {}; AetherPathfinder_API.ForgetKnown()')
got = names()
chk("Tailor T" not in got and "Tailor S" not in got and E(API + '.Shown("prof")') is False, "no professions: no profession trainers or supplies")
# your own choice sticks, Auto puts it back
L.execute(API + '.SetShown("classpet", false)')
chk("Demon Guy" not in names() and E(API + '.IsAuto("classpet")') is False, "untick the demon trainer: it stays off (not Auto)")
L.execute(API + '.SetAuto("classpet")')
chk("Demon Guy" in names() and E(API + '.IsAuto("classpet")') is True, "Back to Auto: on again")
# another class's types only when asked
L.execute(API + '.SetAllTypes(true)')
chk(E(API + '.Fits("stable")') is False and E(API + '.Shown("stable")') is False, "every type listed: stable masters still Auto off for a warlock")
L.execute(API + '.SetShown("stable", true)')
chk("Stab" in names(), "...and can be ticked")
L.execute(API + '.SetAllTypes(false)')
chk("Stab" not in names(), "back to your class's types: hidden again")
# choices are per character: a hunter that played before keeps its old ones
L.execute('''
CLASS = "HUNTER"; ME = "Player-1-0002"
AetherPathfinderDB.knownFlights = AetherPathfinderDB.knownFlights or {}
AetherPathfinderDB.knownFlights[ME] = { [1] = true }
AetherPathfinderDB.filters.ammo = false
AetherPathfinderDB.filters.prof = true
PROFS = { { key = "leatherworking", name = "Leatherworking", rank = 100, max = 150 } }
AetherPathfinder_API.ForgetKnown()''')
got = names()
chk("Stab" in got and "Bowy" not in got, "existing hunter: stable on, ammo stays off as it had it")
chk(E(API + '.Shown("profall")') is True, "existing hunter: old 'Profession Trainer' on -> All Profession Trainers")
chk(E('AetherPathfinderDB.mine["Player-1-0001"].stable') is True, "the warlock's own choices are still its own")
# a new hunter (no flight paths yet) starts on Auto
L.execute('ME = "Player-1-0003"; AetherPathfinder_API.ForgetKnown()')
chk("Bowy" in names() and E(API + '.IsAuto("ammo")') is True, "new hunter: ammo on Auto (on)")
# choices survive a reload (user, Dec 23 18:13: Hunter Trainer unticked itself)
def relog(): L.execute(API + '.LoadData()')
L.execute('ME = "Player-1-0002"; AetherPathfinderDB.mine[ME] = nil; AetherPathfinderDB.filters.mytrainer = false; AetherPathfinder_API.ForgetKnown()')
chk(E(API + '.Shown("mytrainer")') is False, "an old shared 'off' for the class trainer")
L.execute(API + '.SetShown("mytrainer", true)'); relog()
chk(E(API + '.Shown("mytrainer")') is True, "ticked: still on after a reload")
L.execute(API + '.SetAuto("mytrainer")'); relog()
chk(E(API + '.IsAuto("mytrainer")') is True, "Back to Auto: still Auto after a reload")
L.execute(API + '.SetShown("classpet", false) ' + API + '.SetShown("profall", false) ' + API + '.SetShown("food", true) ' + API + '.SetAllTypes(true) ' + API + '.SetClassChoice("MAGE")'); relog()
chk(E(API + '.Shown("classpet")') is False and E(API + '.Shown("profall")') is False and E(API + '.Shown("food")') is True, "...and so are the other types")
chk(E(API + '.AllTypes()') is True and E(API + '.GetClassChoice()') == "MAGE", "...every type, and the class trainers' class")
L.execute(API + '.SetAllTypes(false)'); relog()
chk(E(API + '.AllTypes()') is False, "...every type off again")
chk(E('AetherPathfinderDB.mine["Player-1-0001"].stable') is True, "another character's choices are kept")
# another character's older per-character table doesn't undo newer choices
L.execute("""AetherPathfinderCharDB = { npcs = {}, filters = {}, allTypes = true, mine = { ["Player-1-0002"] = { classpet = true } } }"""); relog()
chk(E(API + '.Shown("classpet")') is False and E(API + '.AllTypes()') is False, "the account's table wins over an older per-character one")
L.execute("AetherPathfinderCharDB = AetherPathfinderDB; AetherPathfinderDB = nil"); relog()
chk(E(API + '.Shown("classpet")') is False, "no account table: read from the per-character one")
# the Hub copied a setup: only the types that don't follow your class change
L.execute('AetherPathfinderDB.filters.food = false; AetherPathfinderDB.filters.classpet = true; ' + API + '.UseFilters()')
chk(E(API + '.Shown("food")') is False and E(API + '.Shown("classpet")') is False and E(API + '.IsAuto("mytrainer")') is True, "a copied setup: its everyday types, your own class ones")

sys.exit(bad)
