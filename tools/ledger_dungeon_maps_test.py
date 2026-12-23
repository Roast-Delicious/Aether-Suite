# AetherLedger 1.27.0 (user Dec 14, design D + path + learning, "Go" 07:19): dungeon maps.
# Checks the data (bosses for every dungeon, Wailing Caverns' map and path network), which
# dungeon you're in, kills from ENCOUNTER_END / BOSS_KILL (and the after-fight target backup),
# learning (areas, moves, kill order, bosses not in the list), the checklist under the tracker,
# the map on the world map (pins, the path's arrows, World Map / Dungeon Map), and /ledger dungeon.
import lupa.lua51 as l, sys, math
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT = {}
print = function(...) OUT[#OUT+1] = table.concat({...}, " ") end
strlower = string.lower; strtrim = function(s) return (s:gsub("^%s+", ""):gsub("%s+$", "")) end
LEVEL = 30
UnitLevel = function() return LEVEL end; UnitName = function(u) if u == "target" then return TARGET end return "Roast" end
GetRealmName = function() return "Forever" end
UnitIsDead = function(u) return u == "target" and TARGET_DEAD or false end
time = function() return NOW end; NOW = 100000
INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }
GetInstanceInfo = function() return unpack(INST) end
SUB = "Screaming Gully"; GetSubZoneText = function() return SUB end
TIMERS = {}
C_Timer = { After = function(t, f) TIMERS[#TIMERS+1] = f end }
function RUN() local t = TIMERS; TIMERS = {}; for _, f in ipairs(t) do f() end end
GameTooltip = { SetOwner = function() end, AddLine = function(self, t) TIP[#TIP+1] = t end, Show = function() end, Hide = function() end }
TIP = {}
LOG = { {header="Wailing Caverns"}, {id=959, title="Trouble at the Docks", level=18} }
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG end,
  GetInfo = function(i) local q = LOG[i]; if not q then return nil end
             if q.header then return { isHeader = true, title = q.header } end
             return { questID = q.id, title = q.title, level = q.level } end,
  IsComplete = function() return false end,
}
-- frames: plain tables with the methods the module uses (no catch-all __index)
FRAMES = {}
local F = {}
F.__index = F
function F:SetScript(k, fn) self.scripts[k] = fn end
function F:GetScript(k) return self.scripts[k] end
function F:HookScript(k, fn) local old = self.scripts[k]; self.scripts[k] = function(...) if old then old(...) end fn(...) end end
function F:Show() self.shown = true end
function F:Hide() self.shown = false end
function F:SetShown(v) self.shown = v and true or false end
function F:IsShown() return self.shown end
function F:SetSize(w, h) self.w, self.h = w, h end
function F:SetWidth(w) self.w = w end
function F:SetHeight(h) self.h = h end
function F:GetWidth() return self.w or 0 end
function F:GetHeight() return self.h or 0 end
function F:SetPoint(...) self.points[#self.points+1] = {...} end
function F:ClearAllPoints() self.points = {} end
function F:SetAllPoints(t) t = t or self.parent; if t then self.w, self.h = t.w, t.h end end
function F:SetFrameLevel(n) self.level = n end
function F:GetFrameLevel() return self.level or 1 end
function F:SetFrameStrata() end
function F:EnableMouse() end
function F:GetParent() return self.parent end
function F:SetParent(p) self.parent = p end
function F:GetEffectiveScale() return 1 end
function F:GetLeft() return 0 end
function F:GetTop() return self.h or 0 end
function F:RegisterEvent(e) EVENTS[e] = EVENTS[e] or {}; table.insert(EVENTS[e], self) end
function F:SetBackdrop() end
function F:SetBackdropColor() end
function F:SetBackdropBorderColor() end
-- textures and font strings
function F:SetTexture(t) self.tex = t end
function F:SetColorTexture() end
function F:SetVertexColor(r, g, b) self.color = { r, g, b } end
function F:SetTexCoord(...) self.coord = {...} end
function F:SetRotation(r) self.rot = r end
function F:SetAlpha(a) self.alpha = a end
function F:SetFont() return true end
function F:SetFontObject() end
function F:SetJustifyH() end
function F:SetTextColor(r, g, b) self.tcolor = { r, g, b } end
function F:SetShadowColor() end
function F:SetShadowOffset() end
function F:SetSpacing() end
function F:SetText(t) self.text_ = t end
function F:GetText() return self.text_ end
function F:GetStringWidth() return #(self.text_ or "") * 6 end
function F:GetStringHeight() return 14 end
local function New(parent, kind)
  local f = setmetatable({ scripts = {}, points = {}, parent = parent, kind = kind, shown = (kind == "Frame" or kind == "Button") }, F)
  FRAMES[#FRAMES+1] = f
  return f
end
function F:CreateTexture() return New(self, "Texture") end
function F:CreateFontString() return New(self, "FontString") end
EVENTS = {}
CreateFrame = function(kind, name, parent) local f = New(parent, kind); if name then _G[name] = f end; return f end
function FIRE(e, ...) for _, f in ipairs(EVENTS[e] or {}) do f.scripts.OnEvent(f, e, ...) end end
-- the world map: its canvas and quest side
WorldMapFrame = CreateFrame("Frame"); WorldMapFrame.shown = false
WorldMapFrame.ScrollContainer = CreateFrame("Frame", nil, WorldMapFrame); WorldMapFrame.ScrollContainer:SetSize(980, 650)
QuestMapFrame = CreateFrame("Frame", nil, WorldMapFrame); QuestMapFrame:SetSize(430, 700)
ToggleWorldMap = function() WorldMapFrame:Show(); WorldMapFrame.scripts.OnShow(WorldMapFrame) end
AetherLedgerDB = {}
-- the tracker module the checklist hangs under
TRK = CreateFrame("Frame"); TRK:SetSize(300, 200); TRK.Header = CreateFrame("Frame", nil, TRK)
AetherLedger_DungeonLevels = { ["Wailing Caverns"] = {15, 24} }
AetherLedger_Tracker = { DungeonLevels = function(n) local r = AetherLedger_DungeonLevels[n]; if r then return n, r[1], r[2] end end,
                         SoloOn = function() return true end, SoloMargin = function() return 15 end }
''')
B = '/home/claude/brand/AetherLedger/'
L.execute(open(B + 'AetherLedger_DungeonData.lua').read())
L.execute(open(B + 'AetherLedger_Dungeon.lua').read())
E = L.eval
D = 'AetherLedger_Dungeon'

# --- data
expect("bosses for 31 dungeons and raids", E('(function() local n = 0 for _ in pairs(AetherLedger_DungeonBosses) do n = n + 1 end return n end)()'), 31)
wc = [E('AetherLedger_DungeonBosses[43][%d][1]' % i) for i in range(1, 9)]
expect("Wailing Caverns: the guides' route order", wc, ["Lady Anacondra", "Kresh", "Lord Cobrahn", "Lord Pythas", "Skum",
       "Lord Serpentis", "Verdan the Everliving", "Mutanus the Devourer"])
expect("...with ForeverDB's levels", [E('AetherLedger_DungeonBosses[43][%d][2]' % i) for i in range(1, 9)], [20, 20, 20, 21, 21, 21, 21, 22])
expect("The Deadmines has Edwin VanCleef (ForeverDB marks him not elite)", E('(function() for _, b in ipairs(AetherLedger_DungeonBosses[36]) do if b[1] == "Edwin VanCleef" then return true end end end)()'), True)
expect("Scarlet Monastery's bosses carry their wing", E('AetherLedger_DungeonBosses[189][1][3]'), "Graveyard")
expect("Uldaman: the game's spelling, with quotes", E('AetherLedger_DungeonBosses[70][2][1]'), 'Eric "The Swift"')
expect("Wailing Caverns has a map (texture fits the art)", E('(function() local m = AetherLedger_DungeonMaps[43]; return m.w <= m.texW and m.h <= m.texH end)()'), True)
expect("Lady Anacondra: four spawn spots", E('#AetherLedger_DungeonMaps[43].spots["Lady Anacondra"]'), 4)

# --- routes on the path network
def route(frm, to):
    L.execute('R, RD = AetherLedger_Dungeon.Route(43, %s, %s)' % (frm, to))
    return E('R')
r = route('{ AetherLedger_DungeonMaps[43].start }', 'AetherLedger_DungeonMaps[43].spots["Lord Serpentis"]')
expect("entrance -> Serpentis: a way", r is not None and E('#R') >= 3, True)
expect("...starts at the entrance and ends at him", (round(E('R[1][1]')), round(E('R[1][2]')), round(E('R[#R][1]')), round(E('R[#R][2]'))), (-163, 133, -120, -25))
dist = E('RD')
expect("...a walking distance, not a straight line (%d yd)" % dist, dist > math.hypot(-163 + 120, 133 + 25) * 1.5, True)
r = route('AetherLedger_DungeonMaps[43].spots["Kresh"]', 'AetherLedger_DungeonMaps[43].spots["Lady Anacondra"]')
expect("Kresh -> Anacondra: the nearest of her four spots", r is not None, True)
for b in wc:
    r = route('{ AetherLedger_DungeonMaps[43].start }', 'AetherLedger_DungeonMaps[43].spots[%r]' % b)
    expect("every boss can be reached from the entrance: " + b, r is not None, True)

# --- which dungeon
expect("in Wailing Caverns", E('(AetherLedger_Dungeon.Current())'), 43)
L.execute('INST = { "Westfall", "none", 0, "", 0, 0, false, 0 }')
expect("outside: no dungeon", E('AetherLedger_Dungeon.Current()'), None)
L.execute('INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }')
L.execute('FIRE("PLAYER_ENTERING_WORLD"); RUN()')

# --- kills
L.execute('FIRE("ENCOUNTER_END", 585, "Lady Anacondra", 1, 5, 0)')
expect("a wipe isn't a kill", E('AetherLedger_Dungeon and AetherLedgerDB.dungeonRun["Roast-Forever"].killed["Lady Anacondra"]'), None)
L.execute('FIRE("ENCOUNTER_END", 585, "Lady Anacondra", 1, 5, 1)')
expect("ENCOUNTER_END with success: killed", E('AetherLedgerDB.dungeonRun["Roast-Forever"].killed["Lady Anacondra"]'), True)
expect("...the area she died in is learned", E('AetherLedgerDB.dungeonData[43].kills["Lady Anacondra"].areas["Screaming Gully"]'), 1)
expect("...next: Kresh", E('AetherLedger_Dungeon.Next(43, AetherLedgerDB.dungeonRun["Roast-Forever"].killed)'), "Kresh")
L.execute('SUB = "Screaming Gully"; FIRE("BOSS_KILL", 587, "Kresh")')
expect("BOSS_KILL counts too", E('AetherLedgerDB.dungeonRun["Roast-Forever"].killed["Kresh"]'), True)
L.execute('FIRE("BOSS_KILL", 587, "Kresh")')
expect("...once per run", E('#AetherLedgerDB.dungeonRun["Roast-Forever"].order'), 2)
# a hidden name in combat: the after-fight target check catches it
L.execute('issecretvalue = function(v) return v == "SECRET" end')
L.execute('FIRE("ENCOUNTER_END", 586, "SECRET", 1, 5, "SECRET")')
expect("a hidden name isn't read", E('AetherLedgerDB.dungeonRun["Roast-Forever"].killed["Lord Cobrahn"]'), None)
L.execute('SUB = "Pit of Fangs"; TARGET = "Lord Cobrahn"; TARGET_DEAD = true; FIRE("PLAYER_REGEN_ENABLED")')
expect("...after the fight, the dead boss in your target counts", E('AetherLedgerDB.dungeonRun["Roast-Forever"].killed["Lord Cobrahn"]'), True)
L.execute('issecretvalue = nil; TARGET = "Deviate Ravager"; FIRE("PLAYER_REGEN_ENABLED")')
expect("...a dead non-boss in your target doesn't", E('#AetherLedgerDB.dungeonRun["Roast-Forever"].order'), 3)
# a boss our list doesn't have
L.execute('FIRE("BOSS_KILL", 0, "Mad Magglish")')
bl = E('(function() local t = {} for _, b in ipairs(AetherLedger_Dungeon.Bosses(43)) do t[#t+1] = b.name .. (b.extra and "+" or "") end return table.concat(t, ",") end)()')
expect("a boss not in the list is added after the list", bl.split(",")[-1], "Mad Magglish+")

# --- moves between areas (unnamed spots are tunnels)
L.execute('SUB = "Screaming Gully"; FIRE("ZONE_CHANGED_INDOORS"); SUB = ""; FIRE("ZONE_CHANGED_INDOORS"); SUB = "Winding Chasm"; FIRE("ZONE_CHANGED_INDOORS")')
expect("moves are learned (through a tunnel)", E('AetherLedgerDB.dungeonData[43].moves["Screaming Gully>Winding Chasm"]'), 1)
L.execute('AetherLedgerDB.dungeonLearn = false; SUB = "Screaming Gully"; FIRE("ZONE_CHANGED_INDOORS")')
expect("learning off: no new moves", E('AetherLedgerDB.dungeonData[43].moves["Winding Chasm>Screaming Gully"]'), None)
L.execute('AetherLedgerDB.dungeonLearn = nil')

# --- your usual order (the last run's) picks the next boss
L.execute('NOW = NOW + 3600; FIRE("PLAYER_ENTERING_WORLD"); RUN()')
expect("a new run after an hour away: nothing killed", E('#AetherLedgerDB.dungeonRun["Roast-Forever"].order'), 0)
expect("...the last run's order was learned", E('AetherLedgerDB.dungeonData[43].order[3]'), "Lord Cobrahn")
L.execute('FIRE("BOSS_KILL", 1, "Lady Anacondra"); FIRE("BOSS_KILL", 1, "Kresh")')
expect("...next follows it", E('AetherLedger_Dungeon.Next(43, AetherLedgerDB.dungeonRun["Roast-Forever"].killed)'), "Lord Cobrahn")

# --- the checklist under the tracker
L.execute('TRK:Show(); AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
expect("checklist shown in a dungeon", E('AetherLedgerBossList:IsShown()'), True)
expect("...title and count", (E('AetherLedgerBossList.title:GetText()'), E('AetherLedgerBossList.count:GetText()')), ("Wailing Caverns", "2 of 9 bosses"))
rows = E('AetherLedgerBossList.rows')
expect("...one row per boss", sum(1 for i in range(1, 12) if rows[i] and rows[i].shown), 9)
expect("...Anacondra checked and gray", (rows[1].mark.check.shown, tuple(rows[1].name.tcolor.values())), (True, (0.43, 0.46, 0.51)))
expect("...Cobrahn is next (outlined)", rows[3].mark.frame.shown, True)
expect("...as wide as the counter (wider ran under the icons, user Dec 14 07:44)", E('AetherLedgerBossList:GetWidth()'), 236)
L.execute('ObjectiveTrackerFrame = CreateFrame("Frame"); ObjectiveTrackerFrame:SetSize(300, 60); ObjectiveTrackerFrame.Header = CreateFrame("Frame", nil, ObjectiveTrackerFrame)')
L.execute('TRK:Hide(); AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
expect("no quests on the tracker: still shown, under the tracker's header", (E('AetherLedgerBossList:IsShown()'), E('AetherLedgerBossList:GetParent() == ObjectiveTrackerFrame')), (True, True))
L.execute('ObjectiveTrackerFrame:Hide(); AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
expect("tracker hidden too: hidden", E('AetherLedgerBossList:IsShown()'), False)
L.execute('TRK:Show(); ObjectiveTrackerFrame:Show()')
L.execute('INST = { "Westfall", "none", 0, "", 0, 0, false, 0 }; AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
expect("outside a dungeon: hidden", E('AetherLedgerBossList:IsShown()'), False)
L.execute('INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }; AetherLedgerDB.bossList = false; AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
expect("switched off: hidden", E('AetherLedgerBossList:IsShown()'), False)
L.execute('AetherLedgerDB.bossList = nil')
# a long list (Blackrock Depths): killed ones hidden, at most 10 rows
L.execute('INST = { "Blackrock Depths", "party", 1, "Normal", 5, 0, false, 230 }; FIRE("PLAYER_ENTERING_WORLD"); RUN(); FIRE("BOSS_KILL", 1, "Lord Roccor"); AetherLedger_Dungeon.PlaceFrom(TRK, TRK.Header)')
n = sum(1 for i in range(1, 30) if rows[i] and rows[i].shown)
expect("Blackrock Depths: 10 rows", n, 10)
left = E('#AetherLedger_DungeonBosses[230]') - 1 - 10
expect("...and a line for the rest", E('AetherLedgerBossList.more:GetText()'), "+%d more  ·  1 killed, hidden" % left)
L.execute('INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }; FIRE("PLAYER_ENTERING_WORLD"); RUN()')
expect("back in Wailing Caverns after another dungeon: a new run", E('#AetherLedgerDB.dungeonRun["Roast-Forever"].order'), 0)
L.execute('FIRE("BOSS_KILL", 1, "Lady Anacondra"); FIRE("BOSS_KILL", 1, "Kresh")')

# --- the map
L.execute('ToggleWorldMap()')
expect("the map opens on the dungeon", E('AetherLedgerDungeonMap:IsShown()'), True)
expect("...with the art", E('AetherLedgerDungeonMap.art.tex'), "Interface\\AddOns\\AetherLedger\\Media\\dungeon_43")
expect("...and the quest side", E('AetherLedgerDungeonSide:IsShown()'), True)
npins = E('(function() local n = 0 for _, f in ipairs(FRAMES) do if f.parent == AetherLedgerDungeonMap and f.boss and f.shown then n = n + 1 end end return n end)()')
expect("...a marker per boss spot (Anacondra x4: 11)", npins, 11)
expect("...the side lists your quests there", E('AetherLedgerDungeonSide.qText:GetText()'), "[18] Trouble at the Docks")
expect("...and the levels", E('AetherLedgerDungeonSide.levels:GetText()'), "Levels 15-24")
expect("From sits right of Pathfinder's NPCs button", E('AetherLedgerDungeonMap.from.points[1][4]') >= 70, True)
expect("the quest side keeps clear of the skin's border (top, right)",
       (E('AetherLedgerDungeonSide.name.points[1][3]') <= -30, E('AetherLedgerDungeonSide.rows[1].points[2][4]') <= -30), (True, True))
L.execute('AetherLedger_Dungeon.Target("Lord Serpentis")')
expect("pick a boss: a way", E('AetherLedger_Dungeon.Track().target'), "Lord Serpentis")
expect("...the header names it", E('AetherLedgerDungeonMap.to:GetText()'), "To  Lord Serpentis")
L.execute('AetherLedgerDungeonMap.scripts.OnUpdate(AetherLedgerDungeonMap, 0.1)')
ch = [f for f in E('FRAMES').values() if f.kind == "Texture" and f.tex == "Interface\\AddOns\\AetherLedger\\Media\\dg_chev" and f.shown]
expect("...gold arrows along it (%d)" % len(ch), len(ch) > 5, True)
expect("...turned along the way", all(f.rot is not None for f in ch), True)
expect("...from the last kill", E('AetherLedgerDungeonMap.from.text:GetText()').startswith("From  Kresh (last kill)"), True)
L.execute('AetherLedgerDungeonMap.from.scripts.OnClick()')
expect("From: the entrance", E('AetherLedgerDungeonMap.from.text:GetText()').startswith("From  the entrance"), True)
L.execute('FIRE("BOSS_KILL", 1, "Lord Serpentis")')
expect("killing the picked boss: the arrows go on to the next boss", (E('AetherLedger_Dungeon.target'), E('AetherLedger_Dungeon.Track().target')), (None, "Lord Cobrahn"))
expect("...from where he died", E('AetherLedgerDungeonMap.from.text:GetText()').startswith("From  Lord Serpentis (last kill)"), True)
L.execute('AetherLedgerDungeonMap.world.scripts.OnClick()')
expect("World Map: the dungeon map steps aside", E('AetherLedgerDungeonMap:IsShown()'), False)
dm = [f for f in E('FRAMES').values() if f.kind == "Button" and f.text and f.text.text_ == "Dungeon Map"]
expect("...and Dungeon Map can bring it back", len(dm) == 1 and dm[0].shown, True)
L.execute('WorldMapFrame.scripts.OnShow(WorldMapFrame)')
expect("...it stays aside while you're in this dungeon", E('AetherLedgerDungeonMap:IsShown()'), False)
dm[0].scripts.OnClick()
expect("Dungeon Map: back", E('AetherLedgerDungeonMap:IsShown()'), True)
L.execute('AetherLedgerDB.dungeonMap = false; WorldMapFrame.scripts.OnShow(WorldMapFrame)')
expect("map switched off: the normal map", E('AetherLedgerDungeonMap:IsShown()'), False)
L.execute('AetherLedgerDB.dungeonMap = nil; INST = { "Blackrock Depths", "party", 1, "Normal", 5, 0, false, 230 }; WorldMapFrame.scripts.OnShow(WorldMapFrame)')
expect("a dungeon without a drawn map: the normal map", E('AetherLedgerDungeonMap:IsShown()'), False)

# --- "you (about)": the dot walks the arrows at your speed (Ledger 1.27.1)
L.execute('INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }; AetherLedgerDB.dungeonMap = nil; D_ = AetherLedger_Dungeon')
L.execute('D_.hidden = nil; D_.Show(true); SPEED = 0; GetUnitSpeed = function() return SPEED, 7, 7, 4.7 end; COMBAT = false; UnitAffectingCombat = function() return COMBAT end')
L.execute('D_.Target("Lord Pythas")')
expect("pick Pythas: the dot starts at the last kill", E('D_.Track().dist'), 0)
L.execute('D_.Step(5)')
expect("standing still: the dot waits", E('D_.Track().dist'), 0)
L.execute('SPEED = 7; D_.Step(5)')
expect("running 5 s at 7 yd/s: 35 yards along the arrows", E('D_.Track().dist'), 35)
L.execute('COMBAT = true; D_.Step(5); COMBAT = false')
expect("in a fight: the dot waits (pulls aren't the way)", E('D_.Track().dist'), 35)
L.execute('issecretvalue = function(v) return v == 7 end; D_.Step(5); issecretvalue = nil')
expect("a hidden speed: the dot waits", E('D_.Track().dist'), 35)
L.execute('AetherLedgerDungeonMap.scripts.OnUpdate(AetherLedgerDungeonMap, 0.05)')
expect("the dot shows on the map", E('AetherLedgerDungeonMap.you.shown'), True)
# only arrows ahead of the dot: fewer than at the start
ahead = E('(function() local n = 0 for _, f in ipairs(FRAMES) do if f.tex and f.tex:find("dg_chev") and f.shown then n = n + 1 end end return n end)()')
L.execute('D_.Track().dist = 0; AetherLedgerDungeonMap.scripts.OnUpdate(AetherLedgerDungeonMap, 0.05)')
all_ = E('(function() local n = 0 for _, f in ipairs(FRAMES) do if f.tex and f.tex:find("dg_chev") and f.shown then n = n + 1 end end return n end)()')
expect("the arrows behind the dot are gone (%d ahead of %d)" % (ahead, all_), 0 < ahead < all_, True)
L.execute('D_.Track().dist = 35')
expect("the footer says where you are", E('AetherLedgerDungeonMap.foot:GetText()').startswith("|cff4da6ffYou're in:"), True)
# learning where an area begins: the dot's spot when the game says you came in
L.execute('SUB = "Screaming Gully"; FIRE("ZONE_CHANGED_INDOORS"); SUB = "Winding Chasm"; FIRE("ZONE_CHANGED_INDOORS")')
expect("coming into an area: where it begins is learned", E('AetherLedgerDB.dungeonData[43].borders["Screaming Gully>Winding Chasm"][3]'), 1)
L.execute('AetherLedgerDB.dungeonData[43].borders["Screaming Gully>Winding Chasm"][3] = 2')
L.execute('D_.Track().dist = 300; SUB = "Screaming Gully"; FIRE("ZONE_CHANGED_INDOORS"); SUB = "Winding Chasm"; FIRE("ZONE_CHANGED_INDOORS")')
expect("...once learned, coming in snaps the dot back there", E('math.floor(D_.Track().dist + 0.5)'), 35)
# labels: the area's spot from samples
L.execute('for i = 1, 3 do D_.Sample("Winding Chasm") end; D_.Draw()')
lab = E('(function() for _, f in ipairs(AetherLedgerDungeonMap.labels) do if f.shown and f.text_ == "Winding Chasm" then return true end end end)()')
expect("an area seen 3 times gets its name on the map", lab, True)
# pace: a kill of the boss the arrows led to
L.execute('D_.Track().walked = D_.Track().len * 1.5; FIRE("BOSS_KILL", 1, "Lord Pythas")')
expect("killing the boss the arrows led to teaches your pace (walked 1.5x)", E('math.floor(AetherLedgerDB.dungeonData[43].pace.v * 100 + 0.5)'), 125)
L.execute('SPEED = 7; D_.Step(10)')
expect("...the dot then moves slower (70 yd walked -> 56 along)", E('D_.Track().dist'), 56)
L.execute('AetherLedgerDungeonMap.clear.scripts.OnClick()')
expect("Clear: no arrows, no dot", (E('D_.Track()'), E('AetherLedgerDungeonMap.you.shown')), (None, False))
L.execute('FIRE("BOSS_KILL", 1, "Skum")')
expect("...a kill brings them back (to the next boss)", E('D_.Track() ~= nil'), True)

# --- forget
L.execute('INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }; AetherLedger_Dungeon.Forget()')
expect("Clear Dungeon Learning forgets the learned data", E('next(AetherLedgerDB.dungeonData)'), None)
# --- Dec 23 07:59: a reset starts a new run (the last run's bosses stayed checked)
L.execute(r"""
NOWR = 1000000; time = function() return NOWR end; issecretvalue = nil; INSTANCE_RESET_SUCCESS = "%s has been reset."
U = {}; UnitGUID = function(u) return U[u] and U[u].guid end; UnitName = function(u) if U[u] then return U[u].name end return "Roast" end
UnitIsDead = function(u) return U[u] and U[u].dead or false end; GetRealmName = function() return "Forever" end
AetherLedgerDB.dungeonRun = {}
function OUT() INST = { "Westfall", "none", 0, "", 0, 0, false, 0 }; FIRE("PLAYER_ENTERING_WORLD", false, false) end
function IN() INST = { "Wailing Caverns", "party", 1, "Normal", 5, 0, false, 43 }; FIRE("PLAYER_ENTERING_WORLD", false, false) end
function SEE(name, copy, dead) U.mouseover = { name = name, guid = copy and ("Creature-0-51-43-" .. copy .. "-3670-0000AB") or nil, dead = dead or false }; FIRE("UPDATE_MOUSEOVER_UNIT") end
function DONE() local r = AetherLedgerDB.dungeonRun["Roast-Forever"]; return r and table.concat(r.order, ",") or "none" end
""")
L.execute('IN(); SEE("Deviate Ravager", 11); FIRE("BOSS_KILL", 1, "Skum"); NOWR = NOWR + 60; FIRE("BOSS_KILL", 2, "Lord Serpentis")')
expect("two bosses killed", E('DONE()'), "Skum,Lord Serpentis")
L.execute('NOWR = NOWR + 60; OUT(); NOWR = NOWR + 60; IN(); SEE("Deviate Ravager", 11)')
expect("out and back in the same copy (a corpse run): still killed", E('DONE()'), "Skum,Lord Serpentis")
L.execute('NOWR = NOWR + 60; OUT(); NOWR = NOWR + 60; IN(); SEE("Deviate Ravager", 12)')
expect("another copy (a mob's id says so): a new run", E('DONE()'), "")
L.execute('FIRE("BOSS_KILL", 1, "Skum"); NOWR = NOWR + 60; OUT(); FIRE("CHAT_MSG_SYSTEM", "The Deadmines has been reset.")')
expect("another dungeon's reset: kept", E('DONE()'), "Skum")
L.execute('FIRE("CHAT_MSG_SYSTEM", "Wailing Caverns has been reset.")')
expect("the game's reset message: gone", E('DONE()'), "none")
L.execute('IN(); FIRE("BOSS_KILL", 1, "Skum"); FIRE("BOSS_KILL", 2, "Lord Serpentis"); NOWR = NOWR + 60; OUT(); NOWR = NOWR + 60; IN(); NOWR = NOWR + 60; FIRE("BOSS_KILL", 3, "Kresh"); SEE("Lord Serpentis", nil, false)')
expect("no ids to read: last run's boss alive: a new run, this visit's kill kept", E('DONE()'), "Kresh")
L.execute('NOWR = NOWR + 60; SEE("Kresh", nil, false)')
expect("a boss killed on this visit and raised again: no reset", E('DONE()'), "Kresh")
L.execute('NOWR = NOWR + 60; OUT(); NOWR = NOWR + 60; IN(); NOWR = NOWR + 60; FIRE("BOSS_KILL", 3, "Kresh")')
expect("the same boss killed again on a later visit: a new run with it", (E('DONE()'), E('AetherLedgerDB.dungeonRun["Roast-Forever"].at.Kresh') == E('NOWR')), ("Kresh", True))
L.execute('NOWR = NOWR + 45 * 60; FIRE("BOSS_KILL", 4, "Skum")')
expect("45 minutes between bosses, never left: the same run", E('DONE()'), "Kresh,Skum")
L.execute('NOWR = NOWR + 60; FIRE("PLAYER_ENTERING_WORLD", false, true); SEE("Kresh", nil, false)')
expect("a /reload isn't a new visit", E('DONE()'), "Kresh,Skum")
L.execute('issecretvalue = function(v) return true end; SEE("Kresh", 99, false); FIRE("CHAT_MSG_SYSTEM", "Wailing Caverns has been reset."); issecretvalue = nil')
expect("hidden values: left alone", E('DONE()'), "Kresh,Skum")

sys.exit(0 if ok else 1)
