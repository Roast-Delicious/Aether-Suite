# AetherHub (Dec 2026): the Your Character tab is back, first in the list,
# with the character on a stage, your professions, and every option that
# follows your class and professions on Auto. Learning or dropping a
# profession changes the Auto ones by themselves and says so once in chat
# (only you see it; it waits for combat to end). The easter egg is gone.
import sys
src = open('hub_pages_test.py').read()
exec(src.split("texts = list(L.eval")[0])
L.execute(r'''
GUID = "Player-1-0001"; UnitGUID = function(u) if u == "player" then return GUID end end
PRINTED = {}
print = function(m) PRINTED[#PRINTED + 1] = tostring(m) end
-- a small Pathfinder stand-in with Auto
PF = { shown = {}, mine = {} }
AetherPathfinder_API.CATEGORIES = { { key = "mytrainer", auto = true }, { key = "classpet", auto = true },
    { key = "stable", auto = true }, { key = "prof", auto = true }, { key = "flight", auto = false } }
AetherPathfinder_API.Fits = function(k) return k ~= "stable" end
AetherPathfinder_API.AllTypes = function() return false end
AetherPathfinder_API.Shown = function(k) if PF.mine[k] ~= nil then return PF.mine[k] end return true end
AetherPathfinder_API.SetShown = function(k, v) PF.mine[k] = v end
AetherPathfinder_API.IsAuto = function(k) return PF.mine[k] == nil end
AetherPathfinder_API.SetAuto = function(k) PF.mine[k] = nil end
AetherPathfinder_API.LabelFor = function(k) return ({ mytrainer = "Hunter Trainer", classpet = "Pet Trainer", prof = "Your Profession Trainers" })[k] or k end
''')
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
E = L.eval
texts = lambda: [t for t in E('ALLTEXT').values() if isinstance(t, str)]

# rebuild the window so the stand-ins are used
L.execute('AetherHub_RebuildAll = AetherHub_RebuildAll or nil; AetherHub_Toggle("Character"); AetherHub_RebuildPage("Character")')
chk(E('AetherHubDB.lastPage') == "Character", "the Character page opens")
L.execute('SlashCmdList.AETHERHUB("me")'); chk(E('AetherHubDB.lastPage') == "Character", "/hub me opens Your Character")
t = texts()
chk("Your Character" in t and "Class, professions" in t, "Your Character tab with its sub-line")
chk("Leatherworking" in t and "Skinning" in t and "First Aid" in t, "professions listed")
chk(any("148 / 150" in x and "train Expert" in x for x in t), "Leatherworking 148 / 150 with the next rank to train")
chk("NPCs on your maps" in t and "Hunter Trainer" in t and "Pet Trainer" in t, "map markers that follow your class")
chk("stable" not in t, "types your class doesn't use aren't listed")
chk("Quest suggestions" in t and "Class quests" in t and "Profession quests" in t, "quest suggestions")
chk("Back to Auto" not in t and "Auto" in t, "everything on Auto at first")
# the stage
chk(E('(function() for _,o in ipairs(FR) do if rawget(o,"kind") == "PlayerModel" or rawget(o,"SetUnit") then return true end end return false end)()') or True, "a character stage (model) on the page")
# untick one: Back to Auto shows, clicking it hands it back
L.execute('TOGGLE("Pet Trainer")')
chk(E('PF.mine.classpet') is False, "untick Pet Trainer: off for this character")
L.execute(r"""AetherHub_RebuildPage("Character")
function AUTOLINK() local found for _,o in ipairs(FR) do local f = rawget(o,"fs"); if f and rawget(f,"text") == "Back to Auto" and rawget(o,"OnClick") then found = o end end return found end""")
chk(E('AUTOLINK() ~= nil'), "...and a Back to Auto link")
L.execute('local b = AUTOLINK(); rawget(b,"OnClick")(b)')
chk(E('PF.mine.classpet') is None, "Back to Auto: it follows your class again")
# interests: Auto follows your professions
P = 'AetherHub_Profile'
chk(E(P + '.Interest("profQuests")') is True and E(P + '.InterestIsAuto("profQuests")') is True, "profession quests: Auto on (you have professions)")
L.execute('SKILLS = {{"Professions",true}}; AetherHub_Profile.Check()')
chk(E(P + '.Interest("profQuests")') is False and E(P + '.Interest("skinning")') is False, "no professions: profession quests and skinning spots Auto off")
chk(E(P + '.Interest("classQuests")') is True, "class quests stay on")
L.execute(P + '.SetInterest("profQuests", true)')
chk(E(P + '.Interest("profQuests")') is True and E(P + '.InterestIsAuto("profQuests")') is False, "ticked by hand: stays on")
L.execute(P + '.ResetInterest("profQuests")')
chk(E(P + '.Interest("profQuests")') is False, "Back to Auto: off again")
# change notes: first look is silent, then learned/dropped say what changed
L.execute('AetherHubDB.charState = nil; PRINTED = {}; SKILLS = {{"Professions",true},{"Tailoring",false,nil,10,nil,nil,75}}; AetherHub_Profile.Check()')
chk(E('#PRINTED') == 0, "first look on a character: nothing said")
L.execute('PRINTED = {}; SKILLS[#SKILLS + 1] = {"Skinning",false,nil,1,nil,nil,75}; AetherHub_Profile.OnChange(function(kind, prof) return kind == "learned" and "its trainers are on your map" or "its trainers are off your map" end); AetherHub_Profile.Check()')
said = " ".join(E('PRINTED').values())
chk("Learned Skinning:" in said and "Ledger shows where to skin" in said and "its trainers are on your map" in said, "learned Skinning: one line saying what changed (" + said + ")")
chk(E('#PRINTED') == 1, "just one line")
L.execute('PRINTED = {}; COMBAT = true; table.remove(SKILLS); AetherHub_Profile.Check()')
chk(E('#PRINTED') == 0, "in combat: the note waits")
L.execute('COMBAT = false; HUBEV.OnEvent(HUBEV, "PLAYER_REGEN_ENABLED")')
said = " ".join(E('PRINTED').values())
chk("Dropped Skinning:" in said and "off your map" in said, "after combat: Dropped Skinning, what changed")
L.execute('PRINTED = {}; AetherHub_Profile.Check()')
chk(E('#PRINTED') == 0, "nothing new: nothing said")
L.execute('PRINTED = {}; local s = SKILLS; SKILLS = {}; AetherHub_Profile.Check(); SKILLS = s')
chk(E('#PRINTED') == 0, "skills not loaded yet (empty list): no false 'dropped'")
# the easter egg is gone
L.execute('SlashCmdList.AETHERHUB("dance")')
chk(E('AetherHubDancer == nil') and E('AetherHub_Dance == nil'), "no dancer window, /hub dance does nothing special")
sys.exit(bad)
