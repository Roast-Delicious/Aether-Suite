# Picking a quest on the world map = clicking it in the tracker (user Dec 18
# 04:30): directions to the turn-in when ready, else to the quest's area;
# only while the map is open; once per pick when both fire.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
CreateFrame=function(_, name) local o=Obj(); if name then _G[name]=o end; o.RegisterEvent=function() end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
C_Timer={After=function() end}
InCombatLockdown=function() return false end; IsInInstance=function() return false end
NOW=0; GetTime=function() return NOW end
UnitLevel=function() return 20 end; UnitXP=function() return 0 end; UnitXPMax=function() return 100 end
UnitName=function() return "Roast" end; GetRealmName=function() return "" end
UnitClass=function() return "Hunter","HUNTER",3 end; UnitRace=function() return "Human","Human",1 end
UnitFactionGroup=function() return "Alliance" end
strlower=string.lower; strtrim=function(s) return s end; SlashCmdList={}
HOOKS={}; hooksecurefunc=function(t,n,fn) HOOKS[n]=fn end
C_SuperTrack={SetSuperTrackedQuestID=function() end}
C_Map={GetMapInfo=function(m) return {name="Zone"..m} end, GetBestMapForUnit=function() return 56 end}
READY={}
C_QuestLog={ReadyForTurnIn=function(q) return READY[q] end, IsComplete=function(q) return READY[q] end,
  GetTitleForQuestID=function() return "Quest" end}
GetQuestsCompleted=function() return {} end
GetNumQuestLogEntries=function() return 0 end
AetherPathfinder_API={FlightMasters=function() return {} end}
AetherLedger_Data={}; AetherLedger_Plan={}; AetherLedger_Zones={}
WorldMapFrame=Obj()
''')
for f in ['AetherLedger/AetherLedger.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
L.execute('''CALLS={}
AetherLedger_GoToTurnIn=function(q) CALLS[#CALLS+1]="turnin "..q; return true end
AetherLedger_GoToQuest=function(q) CALLS[#CALLS+1]="quest "..q; return true end''')
expect("hooked the game's follow", L.eval('HOOKS.SetSuperTrackedQuestID ~= nil'), True)
L.execute('WorldMapFrame:Show(); READY[101]=true; HOOKS.SetSuperTrackedQuestID(101)')
expect("map pick, ready: directions to the turn-in", L.eval('CALLS[1]'), "turnin 101")
L.execute('NOW=5; HOOKS.SetSuperTrackedQuestID(202)')
expect("map pick, unfinished: directions to its area", L.eval('CALLS[2]'), "quest 202")
L.execute('NOW=5.2; AetherLedger_FollowQuest(202)')
expect("the tracker's click for the same pick: not twice", L.eval('#CALLS'), 2)
L.execute('NOW=10; WorldMapFrame:Hide(); HOOKS.SetSuperTrackedQuestID(303)')
expect("map closed (the game picking on its own): nothing", L.eval('#CALLS'), 2)
L.execute('NOW=11; WorldMapFrame:Show(); HOOKS.SetSuperTrackedQuestID(0)')
expect("unfollowing (0): nothing", L.eval('#CALLS'), 2)
L.execute('NOW=12; AetherLedger_FollowQuest(303)')
expect("tracker click with the map closed still works", L.eval('CALLS[3]'), "quest 303")
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
