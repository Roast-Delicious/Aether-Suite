# AetherPathfinder 1.21.0 (user Dec 16 03:54, A and B of mock/npc_directions.py):
# directions to an NPC. A: click an NPC's icon on the world map (left:
# AetherLedger's directions, right: an AetherCoords waypoint; a pile: pick from
# a list). B: the Find an NPC window: search by name or job, or pick a type;
# nearest first, with the trip time. Loads the whole addon on a mock world.
import re, sys, lupa.lua51 as l
src = open('ledger_full_test.py').read()
mock = src.split("L.execute(r'''", 1)[1].split("''')", 1)[0]
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(mock)
L.execute(r'''
UnitFactionGroup = function() return "Alliance" end
UnitClass = function() return "Hunter", "HUNTER", 3 end
UnitGUID = function() return "Player-1-1" end
-- a small world on Kalimdor (instance 1): Teldrassil, Darnassus, Ashenvale; Elwynn on 0
WORLD = { [1438] = {1, 0, 0, 3000}, [1457] = {1, 2000, -400, 800}, [1440] = {1, -6000, 1000, 5000}, [1429] = {0, -9000, 0, 4000} }
NAMES = { [1438] = "Teldrassil", [1457] = "Darnassus", [1440] = "Ashenvale", [1429] = "Elwynn Forest" }
PLAYER = { map = 1438, x = 0.56, y = 0.58 }
unpack = unpack or table.unpack
tinsert = table.insert
UISpecialFrames = {}
issecretvalue = function() return false end
GetNumSkillLines = function() return 0 end
MENUS = {}
MenuUtil = { CreateContextMenu = function(owner, gen)
  local m = { items = {} }
  local root = { CreateTitle = function(_, t) m.title = t end, CreateDivider = function() end,
    CreateButton = function(_, t, fn) m.items[#m.items + 1] = { text = t, fn = fn }; return {} end,
    CreateCheckbox = function() end, CreateRadio = function() end }
  gen(owner, root); MENUS[#MENUS + 1] = m end }
TT = {}
GameTooltip = setmetatable({ AddLine = function(_, t) TT[#TT + 1] = t end, AddDoubleLine = function(_, t) TT[#TT + 1] = t end,
  SetOwner = function() TT = {} end, Show = function() end, Hide = function() end }, { __index = function() return function() end end })
STARTS = {}
AetherLedger_PlaceWaypoint = function(...) PLACED = { ... } end
AetherLedger_Travel = {
  Start = function(dest) STARTS[#STARTS + 1] = dest end,
  -- trip time: walking 5 yd/s on the same land; "Fly to X" past 1000 yards
  Trip = function(_, to)
    local here = { C_Map.GetWorldPosFromMapPos(PLAYER.map, CreateVector2D(PLAYER.x, PLAYER.y)) }
    local there = { C_Map.GetWorldPosFromMapPos(to.map, CreateVector2D(to.x, to.y)) }
    if not there[1] or here[1] ~= there[1] then return nil end
    local dx, dy = here[2].x - there[2].x, here[2].y - there[2].y
    local d = math.sqrt(dx * dx + dy * dy)
    if d > 1000 then return 60 + d / 30, "Fly to " .. NAMES[to.map] end
    return d / 5, "Walk" end,
  PlaceName = function(map, x, y, fb) if map == 1438 and x > 0.5 and x < 0.6 then return "Dolanaar" end return fb end }
''')
for f in ['AetherPathfinder/AetherPathfinder_Data.lua', 'AetherPathfinder/AetherPathfinder_Mail.lua',
          'AetherPathfinder/AetherPathfinder_Fish.lua', 'AetherPathfinder/AetherPathfinder_Arrange.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
L.execute(r'''
AetherPathfinder_Seed = {
  [1438] = { {10051,"Seriadne","Stable Master",8193,1,0.5663,0.5962}, {3601,"Dazalar","Hunter Trainer",19,1,0.5668,0.5949},
             {3610,"Jeena Featherbow","Bowyer",16388,1,0.5589,0.5921}, {6736,"Innkeeper Keldamyr","Innkeeper",135,1,0.5562,0.5979},
             {3838,"Vesprystus","Hippogryph Master",11,1,0.584,0.9402}, {9999,"Gorgut","Stable Master",8193,2,0.5,0.5} },
  [1457] = { {10056,"Alassin","Stable Master",8193,1,0.3927,0.1005}, {4205,"Dorion","Hunter Trainer",19,1,0.4221,0.0727} },
  [1440] = { {10052,"Maluressian","Stable Master",8193,1,0.3651,0.5036} },
  [1429] = { {9999001,"Erma","Stable Master",8193,1,0.4285,0.6595}, {1301,"Julia Gallina","Wine Vendor",5,1,0.5993,0.777},
             {9999002,"Hattie","Hatter",5,1,0.45,0.45} },
}
AetherPathfinder_Mailboxes = { [1438] = { {1,1,0.553,0.598} }, [1457] = { {2,1,0.4,0.4} } }
''')
# loaded the way WoW does: (addon name, addon table)
load = L.eval('function(src, name) local f = assert(loadstring(src, name)); f("AetherPathfinder", {}) end')
load(open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read(), "AetherPathfinder.lua")
load(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Find.lua').read(), "AetherPathfinder_Find.lua")
L.execute(r'''
-- a world map for SetupMap to hook (showing Teldrassil)
MAPID = 1438
WorldMapFrame = CreateFrame("Frame")
WorldMapFrame.GetMapID = function() return MAPID end
WorldMapFrame.ScrollContainer = CreateFrame("Frame")
WorldMapFrame.ScrollContainer.Child = CreateFrame("Frame")
WorldMapFrame.ScrollContainer.Child.GetFrameLevel = function() return 10 end
WorldMapFrame.ScrollContainer.Child.GetChildren = function() end
for _, f in ipairs(FR) do local h = rawget(f, "OnEvent"); if h and f.ev and f.ev.ADDON_LOADED then h(f, "ADDON_LOADED", "AetherPathfinder") end end
for _, f in ipairs(FR) do local h = rawget(f, "OnEvent"); if h and f.ev and f.ev.PLAYER_LOGIN then h(f, "PLAYER_LOGIN") end end
Fire()
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
check(E('AetherPathfinder_API ~= nil and AetherPathfinder_API.ForEachFindable ~= nil'), "the addon loads, with the finder's API")

# ---------- B: Find an NPC ----------
# Riverglades' built-in people (1.21.10) aren't in this mock world
L.execute('local all = AetherPathfinder_API.ForEachFindable; AetherPathfinder_API.ForEachFindable = function(fn) all(function(npc, m) if m ~= 2548 and m ~= 2521 and m ~= 2652 then fn(npc, m) end end) end')
def search(q, chip=None):
    L.execute('AetherPathfinder_FindTest.SetQuery(%r); AetherPathfinder_FindTest.SetChip(%s)' % (q, repr(chip) if chip else 'nil'))
    L.execute('RES, TOT = AetherPathfinder_FindTest.Search(); AetherPathfinder_FindTest.Trips()')
    n = E('#RES')
    return [E('RES[%d].npc.name' % (i + 1)) for i in range(n)], E('TOT')
names, tot = search("stable")
check(names[:3] == ["Seriadne", "Alassin", "Maluressian"], "\"stable\": nearest first, by the trip: %s" % names)
check("Gorgut" not in names, "the other faction's stable master isn't listed")
check("Erma" in names and names[-1] == "Erma", "another continent's comes last")
check(E('RES[1].words') == "Walk" and E('RES[3].words') == "Fly to Ashenvale", "each with the trip AetherLedger would plan")
names2, _ = search("", "Stable master")
check(names2 == names, "the Stable master type finds the same")
names, _ = search("arrows")
check(names == ["Jeena Featherbow"], "\"arrows\" finds the bowyer (one of the ammo words): %s" % names)
names, _ = search("jeen")
check(names == ["Jeena Featherbow"], "a part of a name")
names, _ = search("flight")
check(names == ["Vesprystus"], "\"flight\" finds the hippogryph master (its type's name)")
names, _ = search("", "Mailbox")
check(names == ["Mailbox", "Mailbox"], "mailboxes, though they aren't shown on the map (%s)" % names)
names, _ = search("", "Your trainers")
check(names[:2] == ["Dazalar", "Dorion"], "Your trainers: the hunter trainers, nearest first")
names, tot = search("")
check(names == [] and tot == 0, "nothing typed, no type picked: no list")

# the window
# the lag (user Dec 16 06:22): no trip plans while searching; one a frame after
L.execute('NT = 0; NF = 0; T0 = AetherLedger_Travel.Trip; AetherLedger_Travel.Trip = function(...) NT = NT + 1; return T0(...) end')
L.execute('AetherLedger_Travel.Flights = function() NF = NF + 1; return { "known" } end')
L.execute('PLAYER.x = PLAYER.x + 0.05; AetherPathfinder_FindTest.SetQuery("hunter"); AetherPathfinder_FindTest.SetChip(nil); RES = AetherPathfinder_FindTest.Search()')
check(E('NT') == 0 and E('NF') == 1, "searching plans no trips (and looks up your flights once)")
check(E('AetherPathfinder_FindTest.Pending()') == 2, "the shown results wait for theirs")
L.execute('TICK = AetherPathfinder_FindTest.Window and nil')
L.execute('AetherPathfinder_FindTest.Trips()')
check(E('NT') == 2 and E('RES[1].words') == "Walk", "then each gets its trip (%d plans)" % E('NT'))
L.execute('RES = AetherPathfinder_FindTest.Search()')
check(E('AetherPathfinder_FindTest.Pending()') == 0 and E('RES[1].words') == "Walk", "searching again: trips remembered, none planned again")
L.execute('PLAYER.x = PLAYER.x + 0.03; RES = AetherPathfinder_FindTest.Search(); PLAYER.x = PLAYER.x - 0.03')
check(E('AetherPathfinder_FindTest.Pending()') == 2, "after you move, they're worked out again")
L.execute('AetherLedger_Travel.Trip = T0; AetherLedger_Travel.Flights = nil; PLAYER.x = PLAYER.x - 0.05')
L.execute('AetherPathfinder_Find("stable"); AetherPathfinder_FindTest.Refresh(); AetherPathfinder_FindTest.Trips()')   # (the mock's Show doesn't run OnShow)
W = 'AetherPathfinder_FindTest.Window()'
check(E(W + '.shown') and E(W + '.box.text') == "stable", "/pfm find stable opens the window with the search in it")
check(E(W + '.rows[1].shown') and E(W + '.rows[1].name.text') == "Seriadne", "first row: Seriadne")
check("Dolanaar, Teldrassil" in E(W + '.rows[1].where.text'), "where: %s" % E(W + '.rows[1].where.text'))
check(E(W + '.rows[1].trip.text').startswith("Walk  ~"), "trip: %s" % E(W + '.rows[1].trip.text'))
# Pathfinder 1.21.9 (user Dec 22 09:03: "Walk ~1 min" to a vendor 15 yards away)
L.execute('P0 = { PLAYER.x, PLAYER.y }; PLAYER.x, PLAYER.y = 0.5662, 0.5961; AetherPathfinder_FindTest.Search(); AetherPathfinder_FindTest.Refresh(); AetherPathfinder_FindTest.Trips(); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.rows[1].trip.text').startswith("Right here, ~"), "beside him: %s" % E(W + '.rows[1].trip.text'))
L.execute('PLAYER.x, PLAYER.y = P0[1], P0[2]; AetherPathfinder_FindTest.Search(); AetherPathfinder_FindTest.Refresh(); AetherPathfinder_FindTest.Trips(); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.rows[1].trip.text').startswith("Walk  ~"), "back away: %s" % E(W + '.rows[1].trip.text'))
check(E(W + '.rows[4].shown') and not E(W + '.rows[5].shown'), "four found, four rows")
check(E(W + '.count.text') == "4 found", "count: %s" % E(W + '.count.text'))
# as tall as what it found (user Dec 16 09:23)
H4 = E(W + ':GetHeight()'); TOP = E(W + '.rowsTop')
check(abs(H4 - (-(TOP - 4 * 56) + 8)) < 0.01 and H4 < E(W + '.fullH'), "four found: the window fits four rows (%s, full %s)" % (H4, E(W + '.fullH')))
L.execute('AetherPathfinder_FindTest.SetQuery("jeen"); AetherPathfinder_FindTest.Refresh(); AetherPathfinder_FindTest.Trips()')
check(E(W + ':GetHeight()') < H4, "one found: shorter still")
L.execute('AetherPathfinder_FindTest.SetQuery("stable"); AetherPathfinder_FindTest.Refresh(); AetherPathfinder_FindTest.Trips()')
L.execute(W + '.rows[2].go.OnClick(' + W + '.rows[2].go)')
check(E('#STARTS') == 1 and E('STARTS[1].name') == "Alassin" and E('STARTS[1].sub') == "Stable Master" and E('STARTS[1].map') == 1457
      and abs(E('STARTS[1].x') - 0.3927) < 1e-9, "Directions: AetherLedger plans the trip to Alassin (the job apart, for the title)")
check(E('PLACED and PLACED[1]') == 1457 and abs(E('PLACED[2]') - 0.3927) < 1e-9 and E('PLACED[4]') == "Alassin (Stable Master)" and E('PLACED[5]') == "Alassin",
      "...and a star on Alassin (Ledger's: it goes when you arrive or close them)")
check(not E(W + '.shown'), "and the window closes")
# without AetherLedger: a waypoint
L.execute('SAVED_T = AetherLedger_Travel; AetherLedger_Travel = nil; WAYPOINTS = {}; AetherPathfinder_Find("stable"); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.rows[1].go.text') == "Waypoint", "without AetherLedger the button says Waypoint")
L.execute(W + '.rows[1].go.OnClick(' + W + '.rows[1].go)')
check(E('#WAYPOINTS') == 1 and E('WAYPOINTS[1].note') == "Seriadne (Stable Master)", "and adds a waypoint there")
L.execute('AetherLedger_Travel = SAVED_T')

# ---------- A: on the world map ----------
src = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
check('pin.world = true' in src and 'pin:SetScript("OnClick", function(self, button) NPCGo.PinClick(self, button) end)' in src
      and 'pin:RegisterForClicks("LeftButtonUp", "RightButtonUp")' in src, "world map pins take left and right clicks")
L.execute(r"""
STARTS, WAYPOINTS, MENUS = {}, {}, {}
local seri = { id = 10051, name = "Seriadne", sub = "Stable Master", cats = { stable = true }, x = 0.5663, y = 0.5962 }
local inn = { id = 6736, name = "Innkeeper Keldamyr", sub = "Innkeeper", cats = { inn = true }, x = 0.5562, y = 0.5979 }
ONE = { world = true, npc = seri, members = { { npc = seri } } }
PILE = { world = true, npc = seri, members = { { npc = seri, cat = { label = "Stable Master", color = { 0.85, 0.6, 0.3 } } }, { npc = inn, cat = { label = "Innkeeper", color = { 0.9, 0.45, 0.85 } } } } }
MINI = { npc = seri, members = { { npc = seri } } }
""")
API_ = 'AetherPathfinder_API'
L.execute(API_ + '._PinClick(ONE, "LeftButton")')
check(E('#STARTS') == 1 and E('STARTS[1].name') == "Seriadne" and E('STARTS[1].sub') == "Stable Master" and E('STARTS[1].map') == 1438,
      "click an NPC's icon: directions there (on the map you're looking at)")
L.execute(API_ + '._PinClick(ONE, "RightButton")')
check(E('#WAYPOINTS') == 1 and E('WAYPOINTS[1].map') == 1438 and E('#STARTS') == 1, "right-click: a waypoint, no directions")
L.execute(API_ + '._PinClick(PILE, "LeftButton")')
check(E('#MENUS') == 1 and E('MENUS[1].title') == "Directions to..." and E('#MENUS[1].items') == 2
      and "Innkeeper Keldamyr" in E('MENUS[1].items[2].text'), "click a pile: a list of who's in it")
L.execute('MENUS[1].items[2].fn()')
check(E('#STARTS') == 2 and E('STARTS[2].name') == "Innkeeper Keldamyr" and E('STARTS[2].sub') == "Innkeeper", "pick one: directions to them")
L.execute(API_ + '._PinClick(PILE, "RightButton")')
check(E('MENUS[2].title') == "Add a waypoint at...", "right-click a pile: pick where to put a waypoint")
# the star is under the NPC's icon: a right-click there takes it off and ends the trip (Dec 29)
L.execute('''API0 = AetherCoords_API; N1 = ONE.npc; N2 = PILE.members[2].npc; REMOVED, ENDED = {}, 0
STARS = { { map = 1438, x = N1.x, y = N1.y }, { map = 1438, x = N1.x, y = N1.y }, { map = 1438, x = 0.1, y = 0.1 }, { map = 1440, x = N1.x, y = N1.y } }
AetherCoords_API = setmetatable({ List = function() local t = {}; for i, w in ipairs(STARS) do t[i] = w end; return t end,
  Remove = function(wp) for i, w in ipairs(STARS) do if w == wp then table.remove(STARS, i); REMOVED[#REMOVED + 1] = w end end end }, { __index = API0 })
AetherLedger_Travel.WaypointRemoved = function(wp) if wp.map == 1438 and wp.x == N1.x then ENDED = ENDED + 1 end end; WN, MN = #WAYPOINTS, #MENUS''')
L.execute(API_ + '._PinClick(ONE, "RightButton")')
check(E('#REMOVED') == 2 and E('#STARS') == 2 and E('ENDED') >= 1 and E('#WAYPOINTS == WN'), "right-click an NPC with a waypoint on it: off it goes, doubles too, the trip ends, none is added")
L.execute(API_ + '._PinClick(ONE, "RightButton")'); check(E('#WAYPOINTS == WN + 1'), "...no waypoint there: a right-click adds one, as before")
L.execute('STARS = { { map = 1438, x = N2.x, y = N2.y } }; ' + API_ + '._PinClick(PILE, "RightButton")')
check(E('#STARS') == 0 and E('#MENUS == MN'), "a pile with a waypoint on one of them: off, no list to pick from")
L.execute('AetherCoords_API = API0; AetherLedger_Travel.WaypointRemoved = nil')
L.execute('MAPID = 1440; ' + API_ + '._PinClick(ONE, "LeftButton")')
check(E('STARTS[3].map') == 1440, "the map open now is the one the spot is on")
L.execute('MAPID = 1438')
# tooltips
L.execute(API_ + '._PinTooltip(ONE)')
tt = [E('TT[%d]' % (i + 1)) for i in range(E('#TT'))]
check("Click: directions here" in tt and "Right-click: add a waypoint" in tt, "the icon's tooltip says what a click does")
L.execute(API_ + '._PinTooltip(PILE)')
tt = [E('TT[%d]' % (i + 1)) for i in range(E('#TT'))]
check("Click: pick who to go to" in tt, "a pile's tooltip too")
L.execute(API_ + '._PinTooltip(MINI)')
tt = [E('TT[%d]' % (i + 1)) for i in range(E('#TT'))]
check(not any(t and "Click" in t for t in tt), "minimap icons don't offer clicks")
# without AetherLedger: a click adds a waypoint, and says so
L.execute('SAVED_T = AetherLedger_Travel; AetherLedger_Travel = nil; WAYPOINTS = {}; ' + API_ + '._PinTooltip(ONE)')
tt = [E('TT[%d]' % (i + 1)) for i in range(E('#TT'))]
check("Click: add a waypoint" in tt and "Click: directions here" not in tt, "without AetherLedger: click adds a waypoint")
L.execute(API_ + '._PinClick(ONE, "LeftButton"); AetherLedger_Travel = SAVED_T')
check(E('#WAYPOINTS') == 1, "and does")
# the NPCs button's menu offers the finder
menu_src = src[src.index('local function OpenFilterMenu'):src.index('root:CreateTitle("Show on Map")')]
check('Find an NPC...' in menu_src, "the NPCs menu on the world map opens Find an NPC")
L.execute('FB = nil; for _, f in ipairs(FR) do if rawget(f, "text") == "Find" and rawget(f, "OnClick") then FB = f end end')
check(E('FB ~= nil'), "a Find button on the world map")
check(E('FB.pt[1]') == "LEFT" and E('FB.pt[2]') == "RIGHT" and E('rawget(FB.anchor, "text")') == "NPCs", "right beside NPCs")
L.execute('AetherPathfinder_FindTest.Window():Hide(); FB.OnClick(FB)')
check(E('AetherPathfinder_FindTest.Window().shown'), "one click opens Find an NPC")
# a small Blizzard button in the corner (cities): NPCs and Find move right of it
L.execute(r"""
local sc = WorldMapFrame.ScrollContainer
sc.GetLeft = function() return 100 end; sc.GetTop = function() return 800 end
sc.GetEffectiveScale = function() return 1 end; sc.GetChildren = function() return sc.Child end
BLZ = CreateFrame("Button")
BLZ.IsVisible = function() return BLZ.vis end
BLZ.GetLeft = function() return 102 end; BLZ.GetRight = function() return 134 end
BLZ.GetTop = function() return 798 end; BLZ.GetBottom = function() return 766 end
BLZ.GetEffectiveScale = function() return 1 end
BLZ.IsMouseEnabled = function() return true end
-- AetherCoords' cursor readout: small, near the corner when the mouse is, not clickable
POP = CreateFrame("Frame")
POP.IsVisible = function() return true end
POP.GetLeft = function() return 112 end; POP.GetRight = function() return 160 end
POP.GetTop = function() return 790 end; POP.GetBottom = function() return 770 end
POP.GetEffectiveScale = function() return 1 end
POP.IsMouseEnabled = function() return false end
POP.GetFrameStrata = function() return "TOOLTIP" end
BIG = CreateFrame("Frame")          -- the map's border: big, ignored
BIG.IsVisible = function() return true end
BIG.GetLeft = function() return 90 end; BIG.GetRight = function() return 900 end
BIG.GetTop = function() return 830 end; BIG.GetBottom = function() return 100 end
BIG.GetEffectiveScale = function() return 1 end
WorldMapFrame.GetChildren = function() return BLZ, BIG, POP end
BLZ.vis = false
AetherPathfinder_API._ClearCorner()
NPCB = FB.anchor
""")
check(E('NPCB.pt[3]') == 8 or E('NPCB.pt') is None, "nothing in the corner (the cursor's coordinates there): NPCs stays at the corner")
L.execute('BLZ.vis = true; AetherPathfinder_API._ClearCorner()')
check(E('NPCB.pt[1]') == "TOPLEFT" and abs(E('NPCB.pt[3]') - 4) < 0.01 and abs(E('NPCB.pt[4]') - (-38)) < 0.01,
      "a small Blizzard button there: NPCs goes under it (%s, %s)" % (E('NPCB.pt[3]'), E('NPCB.pt[4]')))
check(E('FB.pt[1]') == "TOPLEFT" and E('FB.pt[2]') == "BOTTOMLEFT" and E('FB.anchor == NPCB') and E('FB.pt[4]') == -4,
      "and Find under NPCs")
L.execute('BLZ.vis = false; AetherPathfinder_API._ClearCorner()')
check(abs(E('NPCB.pt[3]') - 8) < 0.01 and E('FB.pt[1]') == "LEFT" and E('FB.pt[2]') == "RIGHT", "and side by side again when it's gone")
L.execute('SlashCmdList.AETHERPATHFINDER("find innkeeper"); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.box.text') == "innkeeper" and E(W + '.rows[1].name.text') == "Innkeeper Keldamyr", "/pfm find innkeeper")
# Pathfinder 1.21.8 (user Dec 22 08:49: the wine merchant didn't come up)
L.execute('SlashCmdList.AETHERPATHFINDER("find wine"); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.rows[1].name.text') == "Julia Gallina", "find wine: Julia Gallina, Wine Vendor (%s)" % E(W + '.rows[1].name.text'))
check(E('AetherPathfinder_API.MainCategory({ cats = { food = true } }).key') == "food", "wine vendors count as Food & Drink")
L.execute('SlashCmdList.AETHERPATHFINDER("find hatter"); AetherPathfinder_FindTest.Refresh()')
check(E(W + '.rows[1].name.text') == "Hattie" and not E(W + '.rows[1].icon.shown'), "a vendor no map type covers is still found (no icon)")
check(E('AetherPathfinder_API.MainCategory({ cats = { bank = true } }).key') == "bank", "a type that isn't shown on the map still counts in the finder")
# opens with its top level with the world map's (user Dec 16 09:28)
L.execute("""local w = AetherPathfinder_FindTest.Window(); w:Hide(); w.moved = nil
WorldMapFrame.IsShown = function() return true end
WorldMapFrame.ScrollContainer.GetTop = function() return 760 end
WorldMapFrame.ScrollContainer.GetEffectiveScale = function() return 1 end
UIParent.GetEffectiveScale = function() return 1 end
local h = rawget(w, "OnShow"); w:Show(); if h then h(w) end""")
check(E(W + '.pt[1]') == "TOP" and E(W + '.pt[2]') == "BOTTOMLEFT" and E(W + '.pt[4]') == 760, "opens level with the map's top (%s)" % E(W + '.pt[4]'))
# the quest log's search finds nothing: a button to Find an NPC with the words
L.execute("""
QuestScrollFrame = CreateFrame("Frame")
QuestScrollFrame.SearchBox = CreateFrame("EditBox")
QuestScrollFrame.SearchBox.GetText = function(s) return s.qtext or "" end
QuestScrollFrame.NoSearchResultsText = QuestScrollFrame:CreateFontString()
QuestScrollFrame.NoSearchResultsText:SetText("No results found")
QuestScrollFrame.NoSearchResultsText.IsVisible = function(s) return s.vis end
AetherPathfinder_FindTest.QuestSearch.Hook()
QS = AetherPathfinder_FindTest.QuestSearch
SB = QuestScrollFrame.SearchBox
SB.qtext = "fishing trainer"; QuestScrollFrame.NoSearchResultsText.vis = true
SB.OnTextChanged(SB); for _, fn in ipairs(TIMERS) do fn() end; TIMERS = {}
""")
check(E('QS.Button() ~= nil and QS.Button().shown'), "quest search found nothing: the Find button shows")
check(E('QS.Button().text.text') == "Find an NPC: \u201cfishing trainer\u201d", "with your words: %s" % E('QS.Button().text.text'))
check(E('QS.Button().pt[1]') == "TOP" and E('QS.Button().anchor == QuestScrollFrame.NoSearchResultsText'), "under \"No results found\"")
L.execute('AetherPathfinder_FindTest.Window():Hide(); QS.Button().OnClick(QS.Button())')
check(E(W + '.shown') and E(W + '.box.text') == "fishing trainer", "click: Find an NPC opens with \"fishing trainer\"")
L.execute('QuestScrollFrame.NoSearchResultsText.vis = false; SB.OnTextChanged(SB); for _, fn in ipairs(TIMERS) do fn() end; TIMERS = {}')
check(not E('QS.Button().shown'), "quests found: no button")
L.execute('SB.qtext = ""; QuestScrollFrame.NoSearchResultsText.vis = true; QS.Check()')
check(not E('QS.Button().shown'), "nothing typed: no button")
ok_all = ok
print("ALL OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
