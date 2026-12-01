# Quest learning (AetherLedger 1.10.0, Nov 29): quests missing from our data
# are learned from any character (account-wide) and merged into the data
# tables as gap-fill only. Accept / objectives / turn-in / chain / class
# quests / item starts / second character / Clear.
import lupa.lua51 as l
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
FR={}; CreateFrame=function() local o={}; FR[#FR+1]=o; o.RegisterEvent=function() end
  o.SetScript=function(s,n,fn) s[n]=fn end; return o end
TIMERS={}; C_Timer={After=function(t,fn) TIMERS[#TIMERS+1]=fn end}
function RUN() local t=TIMERS; TIMERS={}; for _,fn in ipairs(t) do fn() end end
NOW=100; GetTime=function() return NOW end; time=function() return 1000 end
InCombatLockdown=function() return false end
LEVEL=17; UnitLevel=function() return LEVEL end
NAME="Soup"; UnitName=function(u) if u=="player" then return NAME end return TALK and TALK.name end
GetRealmName=function() return "" end
CLASS={"Hunter","HUNTER",3}; UnitClass=function() return unpack(CLASS) end
FACTION="Alliance"; UnitFactionGroup=function() return FACTION end
TALK=nil  -- { name=, guid= }
UnitExists=function(u) return TALK ~= nil end
UnitGUID=function(u) return TALK and TALK.guid end
PLAYER={map=1436,x=0.5,y=0.5}
C_Map={GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function() return {GetXY=function() return PLAYER.x,PLAYER.y end} end,
  GetMapInfo=function(m) return {mapType=3, parentMapID=1415} end}
ONMAP={}   -- map -> list
C_QuestLog={GetQuestsOnMap=function(m) return ONMAP[m] or {} end}
LOG={}     -- { {title, level, group, isHeader, _, complete, _, id} }
GetNumQuestLogEntries=function() return #LOG end
GetQuestLogTitle=function(i) return unpack(LOG[i]) end
AetherLedgerDB=nil
AetherLedger_Data={ [12]={"The People's Militia",9,12,1436,56.3,47.5,"Gryan Stoutmantle","A",0,0,17,3} }
AetherLedger_Plan={ [12]={0,0,0,0,1436,56.33,47.52} }
AetherLedger_Zones={ [12]={1436,1436} }
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Learn.lua').read())
L.execute(r'''
EV=FR[1].OnEvent
function E(ev,a,b) EV(FR[1],ev,a,b) end
E("ADDON_LOADED","AetherLedger")
''')
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
ev = L.eval
# 1. Soup takes a Forever-only quest from an NPC at 40,60 in Westfall
L.execute(r'''
TALK={name="Salty Pete", guid="Creature-0-1-2-3-4-5"}
PLAYER.x, PLAYER.y = 0.40, 0.60
E("QUEST_DETAIL")
LOG={ {"Westfall",nil,nil,true}, {"Lost Shipping Crate",18,0,false,nil,0,nil,38} }
E("QUEST_ACCEPTED",38)
RUN()
D=AetherLedger_Data[38]
''')
expect("new quest has giver data", ev('D ~= nil'), True)
expect("name", ev('D and D[1]'), "Lost Shipping Crate")
expect("req = level taken at", ev('D and D[2]'), 17)
expect("quest level", ev('D and D[3]'), 18)
expect("giver spot", ev('D and (D[4]..":"..D[5]..","..D[6])'), "1436:40,60")
expect("giver name", ev('D and D[7]'), "Salty Pete")
expect("side Alliance", ev('D and D[8]'), "A")
expect("not a class quest", ev('D and D[10]'), 0)
expect("tracker home zone", ev('AetherLedger_Zones[38][1]'), 1436)
# 2. objectives appear on the map
L.execute(r'''
ONMAP[1436]={ {questID=38, x=0.30, y=0.70} }
E("PLAYER_LOGIN"); RUN()
''')
expect("objective spot learned", ev('AetherLedger_Plan[38] and (AetherLedger_Plan[38][2]..","..AetherLedger_Plan[38][3]..","..AetherLedger_Plan[38][4])'), "1436,30,70")
# 3. turn in somewhere else, then take a follow-up from the same NPC
L.execute(r'''
TALK={name="Dock Boss", guid="Creature-0-1-2-3-9-9"}
PLAYER.map, PLAYER.x, PLAYER.y = 1437, 0.55, 0.25
E("QUEST_COMPLETE"); NOW=110; E("QUEST_TURNED_IN",38)
LOG={ {"Wetlands",nil,nil,true}, {"Crate Two",19,0,false,nil,0,nil,39} }
NOW=120; E("QUEST_DETAIL"); E("QUEST_ACCEPTED",39); RUN()
''')
expect("turn-in spot", ev('AetherLedger_Plan[38][5]..","..AetherLedger_Plan[38][6]..","..AetherLedger_Plan[38][7]'), "1437,55,25")
expect("turn-in zone for tracker", ev('AetherLedger_Zones[38][2]'), 1437)
expect("turn-in NPC kept", ev('AetherLedgerDB.learned.quests[38].turn[4]'), "Dock Boss")
expect("follow-up needs the first", ev('AetherLedger_Data[39][13] and AetherLedger_Data[39][13][1]'), 38)
# 4. built-in quest: only gaps filled, nothing overwritten
L.execute(r'''
TALK={name="Somebody Else", guid="Creature-0-1"}
PLAYER.map, PLAYER.x, PLAYER.y = 1436, 0.10, 0.10
LOG={ {"Westfall",nil,nil,true}, {"The People's Militia",12,0,false,nil,0,nil,12} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",12); RUN()
ONMAP[1436]={ {questID=12, x=0.46, y=0.33} }
NOW=200; E("QUEST_LOG_UPDATE")
''')
expect("built-in giver untouched", ev('AetherLedger_Data[12][7]'), "Gryan Stoutmantle")
expect("built-in spot untouched", ev('AetherLedger_Data[12][5]'), 56.3)
expect("missing objective filled", ev('AetherLedger_Plan[12][2]..","..AetherLedger_Plan[12][3]'), "1436,46")
expect("built-in turn-in untouched", ev('AetherLedger_Plan[12][6]'), 56.33)
# 5. class quest under the class heading; item-started quest
L.execute(r'''
TALK={name="Hunter Trainer", guid="Creature-0-7"}
LOG={ {"Hunter",nil,nil,true}, {"Taming the Beast",10,0,false,nil,0,nil,6062} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",6062); RUN()
TALK=nil
LOG={ {"Westfall",nil,nil,true}, {"A Torn Letter",18,0,false,nil,0,nil,500} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",500); RUN()
''')
expect("class quest kind", ev('AetherLedger_Data[6062][16]'), "c")
expect("class quest only for hunters (bit 3)", ev('AetherLedger_Data[6062][10]'), 4)
expect("item quest: no giver entry", ev('AetherLedger_Data[500] == nil'), True)
expect("item quest still learned", ev('AetherLedgerDB.learned.quests[500].kind'), "item")
# 6. a second character (Horde) sees the same table, and adds its side
L.execute(r'''
NAME="Jay"; FACTION="Horde"; LEVEL=39
TALK={name="Salty Pete", guid="Creature-0-1-2-3-4-5"}
LOG={ {"Westfall",nil,nil,true}, {"Lost Shipping Crate",18,0,false,nil,0,nil,38} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",38); RUN()
''')
expect("both factions", ev('AetherLedger_Data[38][8]'), "AH")
expect("lowest level kept", ev('AetherLedger_Data[38][2]'), 17)
n, nc, _ = L.eval('AetherLedger_Learn.Count()')
expect("count", (n, nc), (5, 2))
expect("summary", ev('AetherLedger_Learn.Summary()'), "5 quests learned by 2 characters (shared by all your characters).")
# 7. a fresh session merges what's saved
L.execute(r'''
SAVED=AetherLedgerDB
AetherLedger_Data={ [12]={"The People's Militia",9,12,1436,56.3,47.5,"Gryan Stoutmantle","A",0,0,17,3} }
AetherLedger_Plan={ [12]={0,0,0,0,1436,56.33,47.52} }
AetherLedger_Zones={ [12]={1436,1436} }
FR={}
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Learn.lua').read())
L.execute('AetherLedgerDB=SAVED; EV=FR[1].OnEvent; E("ADDON_LOADED","AetherLedger")')
expect("merged on load", ev('AetherLedger_Data[38] and AetherLedger_Data[38][7]'), "Salty Pete")
expect("merged plan on load", ev('AetherLedger_Plan[38][5]'), 1437)
# 8. clear
L.execute('AetherLedger_Learn.Clear()')
expect("clear removes learned entries", ev('AetherLedger_Data[38] == nil and AetherLedger_Plan[38] == nil'), True)
expect("clear keeps built-in", ev('AetherLedger_Data[12] ~= nil and AetherLedger_Plan[12] ~= nil'), True)
expect("clear empties the store", ev('next(AetherLedgerDB.learned.quests) == nil'), True)
# 9. chat line once per new quest; switch off; shared quests keep no player as giver
L.execute(r'''
OUT={}; NAME="Soup"; FACTION="Alliance"; LEVEL=17
TALK={name="Old Gil", guid="Creature-0-55"}
LOG={ {"Westfall",nil,nil,true}, {"Gil's Errand",17,0,false,nil,0,nil,700} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",700); RUN()
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",700); RUN()
''')
lines = [v for v in L.eval('OUT').values() if "learned a new quest" in v]
expect("one chat line for a new quest", len(lines), 1)
expect("chat line names it", "Gil's Errand" in (lines[0] if lines else ""), True)
L.execute(r'''
OUT={}; AetherLedgerDB.learnNotice=false
LOG={ {"Westfall",nil,nil,true}, {"Quiet One",17,0,false,nil,0,nil,701} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",701); RUN()
''')
expect("switch off: no chat line", len([v for v in L.eval('OUT').values() if "learned" in v]), 0)
L.execute(r'''
TALK={name="Jaybuddy", guid="Player-91-0001"}
PLAYER.x, PLAYER.y = 0.90, 0.90
LOG={ {"Westfall",nil,nil,true}, {"Shared Thing",17,0,false,nil,0,nil,702} }
E("QUEST_DETAIL"); E("QUEST_ACCEPTED",702); RUN()
''')
expect("shared quest: still learned", ev('AetherLedgerDB.learned.quests[702] ~= nil'), True)
expect("shared quest: the player isn't the giver", ev('AetherLedgerDB.learned.quests[702].giver'), None)
expect("shared quest: no giver entry", ev('AetherLedger_Data[702] == nil'), True)
# Dec 1 05:01: a finished delivery's hand-in, from where the map marks it,
# on another zone of the same continent ("Trek to Ashenvale" from Auberdine).
L.execute(r"""
TALK=nil
C_Map.GetMapInfo=function(m) if m==1415 then return {mapType=2, parentMapID=947} end return {mapType=3, parentMapID=1415} end
C_Map.GetMapChildrenInfo=function(m) if m==1415 then return {{mapID=1436},{mapID=1437}} end return {} end
LOG={ {"Westfall",nil,nil,true}, {"Trek Away",19,nil,false,nil,1,nil,801} }
ONMAP[1436]={}; ONMAP[1437]={ {questID=801, x=0.25, y=0.40} }
NOW=500; E("PLAYER_LOGIN"); RUN()
""")
expect("finished delivery: hand-in learned from the other zone's map", ev('AetherLedger_Plan[801] and (AetherLedger_Plan[801][5]..","..AetherLedger_Plan[801][6]..","..AetherLedger_Plan[801][7])'), "1437,25,40")
print("ALL OK" if ok else "SOME FAILED")
