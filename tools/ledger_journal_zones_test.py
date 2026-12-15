# Journal by zone for the continent map's quest counts (AetherLedger, Dec 4):
# collapsed zones are read and closed again; dungeons count on their entrance zone.
# Directions to an unfinished quest (AetherLedger 1.10.6, Nov 29): our objective
# spot beats the game's quest area on a neighboring zone (Deepmoss Spider Eggs).
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetText" then return function(s) return s.text end end
  if k=="GetStringHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
FR={}; CreateFrame=function(_, name) local o=Obj(); FR[#FR+1]=o; if name then _G[name]=o end; o.ev={}; o.RegisterEvent=function(s,e) s.ev[e]=true end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
TIMERS={}; C_Timer={After=function(t,fn) TIMERS[#TIMERS+1]=fn end}
InCombatLockdown=function() return false end; IsInInstance=function() return false end
GetTime=function() return 0 end
LEVEL=17; UnitLevel=function() return LEVEL end; UnitXP=function() return 0 end; UnitXPMax=function() return 100 end
UnitName=function() return "Soup" end; GetRealmName=function() return "" end
UnitClass=function() return "Hunter","HUNTER",3 end; UnitRace=function() return "Human","Human",1 end
UnitFactionGroup=function() return "Alliance" end
strlower=string.lower; strtrim=function(s) return s end; SlashCmdList={}; hooksecurefunc=function() end
-- fake world: map -> { continent, north edge, west edge, size in yards }
WORLD={[101]={1,0,0,4000},[102]={1,0,-4000,4000},[103]={1,-30000,0,4000},[201]={0,0,0,4000}}
NAMES={[101]="Zone A",[102]="Zone B",[103]="Far Zone",[201]="Other Continent",[1]="Kalimdor",[0]="EK"}
CreateVector2D=function(x,y) return {x=x,y=y,GetXY=function(s) return s.x,s.y end} end
PLAYER={map=101,x=0.50,y=0.50}
C_Map={GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=1414} end,
  GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function(m) return CreateVector2D(PLAYER.x,PLAYER.y) end,
  GetWorldPosFromMapPos=function(m,v) local w=WORLD[m]; if not w then return nil end
     return w[1], {x=w[2]-v.y*w[4], y=w[3]-v.x*w[4]} end}
C_QuestLog={}
COMPLETED={}
GetQuestsCompleted=function() return COMPLETED end
LOG={}
GetNumQuestLogEntries=function() return #LOG end
GetQuestLogTitle=function(i) return unpack(LOG[i]) end
GetNumQuestLeaderBoards=function() return 0 end
AetherPathfinder_API={FlightMasters=function() return {} end}
''')
# quests: [id]={name, req, level, map, x, y, giver, side, races, classes, top, len, preAny, preAll, notWith}
L.execute(r'''
AetherLedger_Data = {
 -- hub H1 in Zone A at 50,50 (where you stand): two quests
 [1]={"Here One",14,17,101,50.0,50.0,"Gus","A",0,0,17,1},
 [2]={"Here Two",14,17,101,51.0,50.5,"Gus","A",0,0,17,1},
 -- hub H2 in Zone A at 80,50 (1200 yards east): five quests, one elite
 [3]={"East A",14,17,101,80.0,50.0,"Ena","A",0,0,17,1},
 [4]={"East B",14,17,101,80.5,50.0,"Ena","A",0,0,17,1},
 [5]={"East C",14,18,101,80.0,51.0,"Ena","A",0,0,18,1},
 [6]={"East D",14,18,101,81.0,50.5,"Bo","A",0,0,18,1},
 [7]={"East Elite",14,19,101,80.2,50.2,"Ena","A",0,0,19,1},
 -- hub H3 in Far Zone: six quests but 30000 yards away
 [8]={"Far 1",14,17,103,50,50,"Far","A",0,0,17,1},[9]={"Far 2",14,17,103,50,50,"Far","A",0,0,17,1},
 [10]={"Far 3",14,17,103,50,50,"Far","A",0,0,17,1},[11]={"Far 4",14,17,103,50,50,"Far","A",0,0,17,1},
 [12]={"Far 5",14,17,103,50,50,"Far","A",0,0,17,1},[13]={"Far 6",14,17,103,50,50,"Far","A",0,0,17,1},
 -- hub H4 in Zone B at 50,50: follow-up of East A opens there
 [14]={"Follow Up",14,18,102,50,50,"Zed","A",0,0,18,1,{3}},
 -- Horde-only quest next to you: not for Soup
 [15]={"Horde Thing",14,17,101,50,50,"Gus","H",0,0,17,1},
}
AetherLedger_Plan = {
 [7]={1,101,82,52,101,80.2,50.2},          -- elite
 [3]={0,101,82,50,102,50,50},              -- East A is handed in at Zone B's hub (Zed)
}
AetherLedger_Zones = {}
''')

for f in ['AetherLedger/AetherLedger.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
L.execute(r"""
-- a journal with headers, one collapsed (Ashenvale) and a dungeon (Blackfathom Deeps)
ENTRIES = {
  { "Zone A", true }, { "Ready Here", false, false, 17, 1, 101, 3 }, { "Going Here", false, false, 17, nil, 102 },
  { "Ashenvale", true, true }, { "Ash Quest", false, false, 22, nil, 201 },
  { "Blackfathom Deeps", true }, { "BFD Quest", false, false, 24, 1, 301 },
}
local function Visible()
  local v, hidden = {}, false
  for _, e in ipairs(ENTRIES) do
    if e[2] then hidden = e[3]; v[#v + 1] = e elseif not hidden then v[#v + 1] = e end
  end
  return v
end
GetNumQuestLogEntries = function() return #Visible() end
GetQuestLogTitle = function(i)
  local e = Visible()[i]; if not e then return end
  if e[2] then return e[1], nil, nil, true, e[3] end
  return e[1], e[4], e[7], false, nil, e[5], nil, e[6]
end
EXPANDED = 0; ExpandQuestHeader = function(i) if i == 0 then for _, e in ipairs(ENTRIES) do if e[2] then e[3] = false end end end; EXPANDED = EXPANDED + 1 end
CollapseQuestHeader = function(i) local e = Visible()[i]; if e and e[2] then e[3] = true end end
C_QuestLog = {}
C_Map.GetMapInfo = function(m) return { name = ({ [101] = "Zone A", [102] = "Ashenvale", [103] = "Far Zone" })[m] or ("Zone" .. m), mapType = 3, parentMapID = 1414 } end
""")
L.execute(r"""
AetherLedger_Data[900] = { "Ash Giver", 20, 22, 102, 50, 50, "Ash", "A", 0, 0, 22, 1 }
""")
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger.lua').read())
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
z = L.eval('AetherLedger_API.JournalZones()')
zones = {z[i].name: (len(z[i].ready), len(z[i].open)) for i in range(1, len(z) + 1)}
expect("Zone A: 1 ready, 1 open", zones.get("Zone A"), (1, 1))
expect("a collapsed zone (Ashenvale) is read too", zones.get("Ashenvale, Blackfathom Deeps") or zones.get("Ashenvale"), (1, 1))
expect("...the dungeon counts on its entrance zone (Blackfathom Deeps -> Ashenvale), on the same badge",
       "Ashenvale, Blackfathom Deeps" in zones, True)
expect("...and Ashenvale is collapsed again afterwards (your journal looks the same)", L.eval('ENTRIES[4][3]'), True)
L.execute('JZ = {}; for _, z in ipairs(AetherLedger_API.JournalZones()) do JZ[z.name] = z end')
expect("a quest carries its level and title", (L.eval('JZ["Zone A"].ready[1].level'), L.eval('JZ["Zone A"].ready[1].title')), (17, "Ready Here"))
expect("a group quest is Elite", L.eval('JZ["Zone A"].ready[1].elite'), True)
expect("a normal quest isn't", L.eval('JZ["Zone A"].open[1].elite'), None)
L.execute('for _, q in ipairs(JZ["Ashenvale, Blackfathom Deeps"].ready) do if q.title == "BFD Quest" then BFD = q end end')
expect("a quest under a dungeon's header: Dungeon, with its name (and not Elite)", (L.eval('BFD.dungeon'), L.eval('BFD.elite')), ("Blackfathom Deeps", None))
# available within 2 levels of 17: Zone A's 7 Alliance quests (17-19), Far Zone's 6; not the Horde one,
# not Follow Up (needs East A), not Ash Giver (22)
expect("available in Zone A: 7 (levels 17-19, not the Horde quest)", L.eval('#JZ["Zone A"].avail'), 7)
expect("a zone with only quests to pick up gets a shield too (Far Zone: 6)", L.eval('JZ["Far Zone"] and #JZ["Far Zone"].avail'), 6)
expect("...sorted by level", [L.eval('JZ["Zone A"].avail[%d].level' % i) for i in (1, 7)], [17, 19])
expect("Ash Giver (22) is out of the band, Follow Up is locked", L.eval('JZ["Ashenvale, Blackfathom Deeps"].avail and #JZ["Ashenvale, Blackfathom Deeps"].avail or 0'), 0)
# Forever says level 0 for quests in the journal: our data's level is used
L.execute('ENTRIES[3] = { "East A", false, false, 0, nil, 3 }; GetTime = function() return 100 end')
L.execute('JZ = {}; for _, z in ipairs(AetherLedger_API.JournalZones()) do JZ[z.name] = z end')
expect("level 0 from the game -> our data's level (East A, 17)", L.eval('JZ["Zone A"].open[1].level'), 17)
expect("...and a quest in your journal isn't also counted as available (6 now)", L.eval('#JZ["Zone A"].avail'), 6)
# the game's own tag: Dungeon (81) / Elite (1)
L.execute('GetQuestTagInfo = function(id) if id == 3 then return 81, "Dungeon" end end; GetTime = function() return 200 end')
L.execute('JZ = {}; for _, z in ipairs(AetherLedger_API.JournalZones()) do JZ[z.name] = z end')
expect("the game's Dungeon tag counts too", L.eval('JZ["Zone A"].open[1].dungeon'), "Zone A")
# Ledger 1.27.8 (Dec 14, Blocked action x138 ... Button:SetPassThroughButtons(), in combat): no
# opening or closing headers in a fight; the map shows the last count instead.
L.execute('ENTRIES[4][3] = true; EXPANDED = 0; InCombatLockdown = function() return true end')
L.execute('JZ = {}; for _, z in ipairs(AetherLedger_API.JournalZones()) do JZ[z.name] = z end')
expect("in combat: no header is opened", L.eval('EXPANDED'), 0)
expect("...Ashenvale stays collapsed", L.eval('ENTRIES[4][3]'), True)
expect("...and the last count is shown (Ashenvale still on it)", L.eval('JZ["Ashenvale, Blackfathom Deeps"] ~= nil'), True)
L.execute('InCombatLockdown = function() return false end; EXPANDED = 0')
L.execute('JZ = {}; for _, z in ipairs(AetherLedger_API.JournalZones()) do JZ[z.name] = z end')
expect("after the fight: read in full again", L.eval('EXPANDED'), 1)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
