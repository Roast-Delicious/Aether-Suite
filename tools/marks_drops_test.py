# AetherMarks 1.7.0 (user, Dec 8 20:03): quest item drops built in, learning
# from loot (the loot window's source, the item counter as fallback), and
# learned mobs shared by every character (lists combined).
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
pre = open('marks_test.py').read().split("L.execute(open('/home/claude/brand")[0]
exec(pre)
ok = True
def expect(desc, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("ok   " if good else "FAIL ") + desc + ("" if good else "  got %r want %r" % (got, want)))
L.execute(r'''
OBJ = { {text="Bloodscalp Tusk: 2/9", type="item", finished=false, numRequired=9},
        {text="Weird Gland: 0/5", type="item", finished=false, numRequired=5},
        {text="Odd Horn: 0/5", type="item", finished=false, numRequired=5} }
C_QuestLog = { GetNumQuestLogEntries=function() return 1 end,
  GetInfo=function(i) return {questID=905, isHeader=false} end,
  GetQuestObjectives=function(id) return OBJ end }
GetTime = function() return NOW or 100 end
-- two characters' saved lists
AetherMarksDB = { learned = { ["111"] = { ["Old Thing"] = true } } }
AetherMarksCharDB = { learned = { ["222"] = { ["Other Thing"] = true } }, quest = true }
''')
L.execute(open('/home/claude/aether-suite/AetherMarks/AetherMarks_Drops.lua').read())
src = open('/home/claude/aether-suite/AetherMarks/AetherMarks.lua').read()
src = src.replace("local function Classify(unit)", "function Classify(unit)")
L.execute(src, 'AetherMarks')
L.execute('EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherMarks")')
def quest(unit):
    L.execute('UNITS.nameplate1 = ' + unit)
    return bool(L.eval('{Classify("nameplate1")}')[2])
# sharing
expect("both characters' learned mobs kept", (L.eval('AetherMarksDB.learned["111"] ~= nil'), L.eval('AetherMarksDB.learned["222"] ~= nil')), (True, True))
expect("one list saved for both", L.eval('AetherMarksDB.learned == AetherMarksCharDB.learned'), True)
# built in: a far Bloodscalp Warrior with no quest line on its tooltip
expect("built in: Bloodscalp Warrior (ID) blue before any drop", quest('{guid="Creature-0-1-2-3-587-00001", name="Bloodscalp Warrior"}'), True)
expect("built in: by name when the ID is hidden", quest('{guid=nil, name="Bloodscalp Scout"}'), True)
expect("a mob that doesn't drop it: not blue", quest('{guid="Creature-0-1-2-3-1999-00001", name="Mottled Raptor"}'), False)
# loot window source
expect("unknown mob before its first drop: not blue", quest('{guid="Creature-0-1-2-3-99999-00001", name="Strange Beast"}'), False)
L.execute(r'''
UNITS.target = {guid="Creature-0-1-2-3-99999-00001", name="Strange Beast", dead=true}
UnitIsDead = function(u) return UNITS[u] and UNITS[u].dead or false end
GetNumLootItems = function() return 2 end
GetLootSlotLink = function(s) return s == 1 and "|cffffffff|Hitem:1:0|h[Weird Gland]|h|r" or "|cff9d9d9d|Hitem:2:0|h[Broken Fang]|h|r" end
GetLootSourceInfo = function(s) return "Creature-0-1-2-3-99999-00001", 1 end
EV.scripts.OnEvent(EV, "LOOT_OPENED")
''')
expect("looted Weird Gland: that mob type learned", L.eval('AetherMarksDB.learned["99999"] and AetherMarksDB.learned["99999"]["Weird Gland"] or false'), True)
expect("and by name", L.eval('AetherMarksDB.learned["n:Strange Beast"] and AetherMarksDB.learned["n:Strange Beast"]["Weird Gland"] or false'), True)
expect("gray junk not learned", L.eval('AetherMarksDB.learned["99999"]["Broken Fang"] or false'), False)
expect("another of the same type, far away: blue", quest('{guid="Creature-0-1-2-3-99999-00777", name="Strange Beast"}'), True)
# counter fallback: no loot source from the game
L.execute(r'''
GetLootSourceInfo = nil
UNITS.target = {guid="Creature-0-1-2-3-88888-00001", name="Odd Beast", dead=true}
GetLootSlotLink = function(s) return "|cffffffff|Hitem:3:0|h[Odd Horn]|h|r" end
GetNumLootItems = function() return 1 end
NOW = 200
EV.scripts.OnEvent(EV, "LOOT_OPENED")
''')
expect("no source from the game: nothing learned yet", L.eval('AetherMarksDB.learned["88888"] ~= nil'), False)
L.execute('OBJ[3].text = "Odd Horn: 1/5"; NOW = 202; EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")')
expect("counter went up right after looting: learned", L.eval('AetherMarksDB.learned["88888"] and AetherMarksDB.learned["88888"]["Odd Horn"] or false'), True)
expect("the Odd Beasts are blue now", quest('{guid=nil, name="Odd Beast"}'), True)
# counter going up long after looting: nothing learned
L.execute(r'''
UNITS.target = {guid="Creature-0-1-2-3-77777-00001", name="Late Beast", dead=true}
OBJ[4] = {text="Late Tooth: 0/5", type="item", finished=false, numRequired=5}
EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")
GetLootSlotLink = function(s) return "|cffffffff|Hitem:4:0|h[Late Tooth]|h|r" end
NOW = 300
EV.scripts.OnEvent(EV, "LOOT_OPENED")
OBJ[4].text = "Late Tooth: 1/5"; NOW = 320
EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")
''')
expect("counter up 20 s later: not learned", L.eval('AetherMarksDB.learned["77777"] ~= nil'), False)
# from the ground (user, Dec 26 19:44): a Dry Branch with a dead Greater Duskbat targeted
L.execute(r'''
OBJ = { {text="Dry Branch: 3/6", type="item", finished=false, numRequired=6}, {text="Weird Gland: 0/5", type="item", finished=false, numRequired=5} }
NOW = 500; EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")
AetherMarksDB.learned["1553"] = { ["Duskbat Pelt"] = true }
UNITS.target = {guid="Creature-0-1-2-3-1553-00009", name="Greater Duskbat", dead=true}
GetNumLootItems = function() return 1 end
GetLootSlotLink = function(s) return "|cffffffff|Hitem:9:0|h[Dry Branch]|h|r" end
GetLootSourceInfo = function(s) return "GameObject-0-1-2-3-7777-00001", 1 end
EV.scripts.OnEvent(EV, "LOOT_READY"); EV.scripts.OnEvent(EV, "LOOT_OPENED")
OBJ[1].text = "Dry Branch: 4/6"; NOW = 501; EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE"); EV.scripts.OnEvent(EV, "BAG_UPDATE_DELAYED")
''')
BAT = '{guid="Creature-0-1-2-3-1553-00010", name="Greater Duskbat"}'
expect("a branch from the ground: the dead bat isn't blamed", quest(BAT), False)
L.execute(r'''AetherMarksDB.ground = nil; for _, k in ipairs({ "1553", "n:Greater Duskbat" }) do AetherMarksDB.learned[k] = { ["Duskbat Pelt"] = true, ["Dry Branch"] = true } end''')
expect("the wrong entry (as in his file): blue", quest(BAT), True)
L.execute('NOW = 520; EV.scripts.OnEvent(EV, "LOOT_OPENED")')
expect("the next branch clears it", quest(BAT), False)
expect("what the bat really drops is kept", L.eval('AetherMarksDB.learned["1553"]["Duskbat Pelt"]'), True)
L.execute(r'''GetLootSourceInfo = function() return "Creature-0-1-2-3-1553-00009", 1 end; NOW = 540; EV.scripts.OnEvent(EV, "LOOT_OPENED")''')
expect("a mob that really drops it is learned again", quest(BAT), True)
L.execute(r'''GetLootSourceInfo = function() return "GameObject-0-1-2-3-7777-00002", 1 end; NOW = 560; EV.scripts.OnEvent(EV, "LOOT_OPENED")''')
expect("and then stays learned", quest(BAT), True)
L.execute('UNITS.target = %s; SlashCmdList.AETHERMARKS("forget")' % BAT)
expect("/qm forget: not blue", quest(BAT), False)
# the game hides the source: a corpse looted, then something picked up beside it
L.execute(r'''
GetLootSourceInfo = nil; UNITS.target = {guid="Creature-0-1-2-3-66666-00001", name="Plain Beast", dead=true}
GetLootSlotLink = function(s) return "|cffffffff|Hitem:2:0|h[Broken Fang]|h|r" end
NOW = 600; EV.scripts.OnEvent(EV, "LOOT_OPENED")
GetLootSlotLink = function(s) return "|cffffffff|Hitem:9:0|h[Dry Branch]|h|r" end
NOW = 603; EV.scripts.OnEvent(EV, "LOOT_OPENED")
OBJ[1].text = "Dry Branch: 5/6"; NOW = 603.5; EV.scripts.OnEvent(EV, "QUEST_LOG_UPDATE")
''')
expect("source hidden, corpse looted first: not blamed", quest('{guid="Creature-0-1-2-3-66666-00002", name="Plain Beast"}'), False)
print("ALL OK" if ok else "FAILED")
