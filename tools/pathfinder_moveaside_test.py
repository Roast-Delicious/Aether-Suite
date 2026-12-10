# AetherPathfinder 1.18.0 (Dec 9): on the minimap, NPC icons move off quest
# markers and your arrow with a lead line back; stacked icons become one pile
# with a count and a list (user 08:33-08:55; replaces 1.17.0's fades).
# Runs the real minimap layout with a mock minimap.
import lupa, sys
src = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
arr = open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrange.lua').read()
def cut(a, b): return src[src.index(a):src.index(b)]
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(arr)
L.execute(r'''
db = { minimap = true }
UNDER_ARROW_PX, UNDER_ARROW_ALPHA, PIN_SIZE, PIN_BORDER = 12, 0.3, 13.2, 1.4
function IsSecret() return false end
function wipe(t) for k in pairs(t) do t[k] = nil end return t end
function GetCVar() return "0" end
function GetMinimapShape() return "ROUND" end
function AetherFontFile() return "x" end
function Round() end
function NeedsDiscovery() return false end
function LabelFor(cat) return cat.label end
-- a forgiving widget: remembers points, alpha, shown, text, lines
local Obj
local function new(parent)
  local o = { shown = true, alpha = 1, level = 5, parent = parent }
  return setmetatable(o, { __index = function(t, k)
    local f = Obj[k]
    if f then return f end
    if type(k) == "string" and k:match("^%u") then return function() end end   -- methods only
  end })
end
Obj = {
  CreateTexture = function(self) return new(self) end,
  CreateLine = function(self) return new(self) end,
  CreateFontString = function(self) return new(self) end,
  CreateMaskTexture = function(self) return new(self) end,
  GetFrameLevel = function(self) return self.level end,
  SetFrameLevel = function(self, l) self.level = l end,
  GetParent = function(self) return self.parent end,
  SetPoint = function(self, _, _, _, x, y) self.x, self.y = x, y end,
  SetStartPoint = function(self, _, _, x, y) self.sx, self.sy = x, y end,
  SetEndPoint = function(self, _, _, x, y) self.ex, self.ey = x, y end,
  SetAlpha = function(self, a) self.alpha = a end,
  Show = function(self) self.shown = true end,
  Hide = function(self) self.shown = false end,
  SetShown = function(self, v) self.shown = v and true or false end,
  IsShown = function(self) return self.shown end,
  SetText = function(self, t) self.text = t end,
}
function CreateFrame(_, _, parent) return new(parent) end
Minimap = new(nil)
Minimap.GetWidth = function() return 140 end
Minimap.IsVisible = function() return true end
Minimap.GetZoom = function() return 0 end
C_Minimap = { GetViewRadius = function() return 70 end }   -- 140 yards across: 1 px per yard
C_Map = { GetBestMapForUnit = function() return 1436 end,
          GetMapInfo = function(m) return { mapType = 3, parentMapID = 13 } end,
          GetWorldPosFromMapPos = function(m, v) return 0, { x = v.x * 1000, y = v.y * 1000 } end,
          GetPlayerMapPosition = function() return { x = 0.5, y = 0.5, GetXY = function() return 0.5, 0.5 end } end }
function CreateVector2D(x, y) return { x = x, y = y } end
MARKS = {}
AetherLedger_API = { QuestMarks = function(map) return MARKS end }
function MakePin(parent) local p = new(parent); p.level = 10; return p end
PAINTED = {}
function Paint(pin, cat, npc) PAINTED[pin] = npc.name end
function SetBlinking() end
function MainCategory(npc) return npc.cat end
NPCS = {}
function ForEachNPC(map, fn) for _, n in ipairs(NPCS) do fn(n) end end
''')
visuals = cut('local AE_BLUE = ', '-- Colors a marker for its category')
world = cut('local QUEST_CLEAR = ', '-- ---------- world map ----------')
pile_tip = cut('ShowPileTooltip = function(pin)', '-- ==========================================\n-- FILTER BUTTON')
body = cut('local MINIMAP_YARDS', 'local miniDriver')
keep = body[:body.index('local function AllMapIDs()')] + 'local function AllMapIDs() return { [1436] = true } end\n' + body[body.index('local questNear = {}'):]
L.execute('local ShowPileTooltip\n' + visuals + world + keep + pile_tip + r'''
REBUILD = RebuildNearby; LAYOUT = LayoutMiniPins; PINS = miniPins; TIP = ShowPileTooltip; ZONEOF = ZoneMapOf; _G.BUBBLE_SIZE, _G.COUNT_SIZE = BUBBLE, COUNT_FONT
function SHOWN() local n = 0 for _, p in ipairs(miniPins) do if p.shown then n = n + 1 end end return n end
''')
L.execute(r'''
TIPLINES = {}
GameTooltip = { SetOwner = function() TIPLINES = {} end, AddLine = function(_, t) TIPLINES[#TIPLINES + 1] = t end,
  AddDoubleLine = function(_, a, b) TIPLINES[#TIPLINES + 1] = a .. " | " .. b end, Show = function() end }
''')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))

# You stand at map 0.5, 0.5 = world (500, 500) = the minimap's center; 1 px per
# yard. World x points north, y west: map x +0.01 = 10 px north.
L.execute('''
FOOD = { order = 5, label = "Food & drink", color = { 1, 1, 1 } }
INN  = { order = 3, label = "Innkeeper", color = { 1, 1, 1 } }
NPCS = { { id = 1, name = "Smitts", x = 0.53, y = 0.50, cat = FOOD },
         { id = 2, name = "Far one", x = 0.50, y = 0.46, cat = FOOD } }
MARKS = { { x = 0.535, y = 0.50, kind = "?" } }   -- Smitts' "?" 5 yards north of him
REBUILD(); LAYOUT()
''')
expect("two icons drawn", L.eval('SHOWN()'), 2)
L.execute('for _, p in ipairs(PINS) do if PAINTED[p] == "Smitts" then S = p elseif PAINTED[p] == "Far one" then F = p end end')
expect("Smitts' icon stepped off his \"?\" (now >= 11 px away)",
       L.eval('math.sqrt(S.x ^ 2 + (S.y - 35) ^ 2)') >= 11, True)
expect("...with a lead line to where he stands (0, 30)",
       (L.eval('S.lead.shown'), L.eval('S.lead.dot.x'), L.eval('S.lead.dot.y')), (True, 0, 30))
expect("...the line starts at the icon's edge and ends at him",
       (round(L.eval('math.sqrt((S.lead.edge.sx - S.x) ^ 2 + (S.lead.edge.sy - S.y) ^ 2)'), 3), L.eval('S.lead.edge.ex'), L.eval('S.lead.edge.ey')),
       (6.6, 0, 30))
expect("the far icon stays put, no line, solid",
       (L.eval('F.x'), L.eval('F.y'), L.eval('F.lead == nil or not F.lead.shown'), L.eval('F.alpha')), (40, 0, True, 1))
expect("the far icon is solid; icons fade only near your arrow", L.eval('F.alpha'), 1)

# The Darkshire inn, zoomed out: three NPCs within a couple of yards of you,
# Smitts with your "?".
L.execute('''
NPCS = { { id = 1, name = "Tavernkeep Smitts", x = 0.5505, y = 0.5000, cat = FOOD },
         { id = 2, name = "Innkeeper Trelayne", x = 0.5498, y = 0.5003, cat = INN },
         { id = 3, name = "Barkeep Hann", x = 0.5502, y = 0.4997, cat = FOOD } }
MARKS = { { x = 0.5506, y = 0.5000, kind = "?" } }
REBUILD(); LAYOUT()
P = PINS[1]
''')
expect("three stacked NPCs show as ONE pile", L.eval('SHOWN()'), 1)
expect("...with the count 3", (L.eval('P.pile.bubble.shown'), L.eval('P.pile.count.text')), (True, "3"))
L.execute('CREATED_FONT = nil')
expect("...big enough to read (bubble 10.5, number 8.5)", (L.eval('BUBBLE_SIZE'), L.eval('COUNT_SIZE')), (10.5, 8.5))
expect("...with one lead line", L.eval('P.lead.shown'), True)
# Dec 9 09:07-09:08: spread out more, and never on the quest marker
expect("the NPC with your \"?\" is on top", L.eval('PAINTED[P]'), "Tavernkeep Smitts")
L.execute('TIP(P)')
tips = [L.eval('TIPLINES[%d]' % i) for i in range(1, L.eval('#TIPLINES') + 1)]
expect("hover: \"3 here\", Smitts marked, the others by filter order",
       tips, ["3 here", "Tavernkeep Smitts  |cffffb000?|r | Food & drink", "Innkeeper Trelayne | Innkeeper",
              "Barkeep Hann | Food & drink"])

# Dec 10 07:59: three auctioneers (one kind) = one plain icon, no rings or count
L.execute('''
AUC = { order = 4, label = "Auctioneer", color = { 1, 0.8, 0.2 }, keep = true, key = "auction" }
NPCS = { { id = 31, name = "Redmuse", x = 0.5500, y = 0.5000, cat = AUC },
         { id = 32, name = "Lotholin", x = 0.5502, y = 0.5002, cat = AUC },
         { id = 33, name = "Buckslatch", x = 0.5498, y = 0.4998, cat = AUC } }
MARKS = {}; REBUILD(); LAYOUT()
A = PINS[1]
''')
expect("three auctioneers: one icon", L.eval('SHOWN()'), 1)
expect("...plain: no rings, no count", L.eval('A.pile == nil or not A.pile.bubble.shown'), True)
L.execute('TIP(A)')
tips = [L.eval('TIPLINES[%d]' % i) for i in range(1, L.eval('#TIPLINES') + 1)]
expect("...hover names them all", (tips[0], len(tips)), ("Auctioneer (3)", 4))

# 1.18.2 (Dec 9 09:27, option B): two icons of room, lines at least two icons long
# A lone quest giver right on his "?": the line stops at the "?", no dot on it
L.execute('''
NPCS = { { id = 9, name = "Giver", x = 0.515, y = 0.50, cat = FOOD } }
MARKS = { { x = 0.515, y = 0.50, kind = "?" } }
REBUILD(); LAYOUT()
G = PINS[1]
''')
expect("a quest giver on his \"?\" moves off it", L.eval('math.sqrt(G.x ^ 2 + (G.y - 15) ^ 2)') >= 13.6, True)
expect("...no dot on the \"?\", the line stops 6 short of it",
       (L.eval('G.lead.dot.shown'), round(L.eval('math.sqrt(G.lead.edge.ex ^ 2 + (G.lead.edge.ey - 15) ^ 2)'), 3)), (False, 6.0))

# Dec 9 18:44 (fluid): near you a pile opens up, nothing moves off your arrow
L.execute('''
NPCS = { { id = 21, name = "Forge", x = 0.510, y = 0.50, cat = FOOD }, { id = 22, name = "Anvil", x = 0.5101, y = 0.5001, cat = FOOD } }
MARKS = {}; REBUILD(); LAYOUT(); LAYOUT(); LAYOUT(); LAYOUT(); LAYOUT(); LAYOUT(); LAYOUT(); LAYOUT()
''')
expect("10 yards away, two stacked icons open up: 2 icons", L.eval('SHOWN()'), 2)
expect("...one steps aside with its own line", L.eval('(PINS[1].lead and PINS[1].lead.shown or false) ~= (PINS[2].lead and PINS[2].lead.shown or false)'), True)
L.execute('NPCS = { { id = 23, name = "Underfoot", x = 0.5003, y = 0.50, cat = FOOD } }; MARKS = {}; REBUILD(); LAYOUT()')
expect("an icon under your arrow stays put and fades (no line)",
       (round(L.eval('PINS[1].x'), 1), round(L.eval('PINS[1].y'), 1), L.eval('PINS[1].lead == nil or not PINS[1].lead.shown'), L.eval('PINS[1].alpha') < 0.5), (0.0, 0.3, True, True))

# Walk away: the pile breaks up into single icons again, no lines left over
L.execute('NPCS = { { id = 1, name = "Tavernkeep Smitts", x = 0.53, y = 0.50, cat = FOOD } }; MARKS = {}; REBUILD(); LAYOUT()')
expect("one icon again: no pile, no line",
       (L.eval('SHOWN()'), L.eval('PINS[1].pile.bubble.shown'), L.eval('PINS[1].lead.shown')), (1, False, False))

# Without AetherLedger: only your arrow is kept clear
L.execute('AetherLedger_API = nil; NPCS = { { id = 1, name = "Tavernkeep Smitts", x = 0.5003, y = 0.50, cat = FOOD } }; REBUILD(); LAYOUT()')
L.execute('AetherLedger_API = { QuestMarks = function() error("boom") end }; REBUILD(); LAYOUT()')
expect("a Ledger error doesn't break the minimap", L.eval('PINS[1].shown'), True)
# ZoneMapOf: a town map goes up to its zone
L.execute('C_Map.GetMapInfo = function(m) if m == 2000 then return { mapType = 5, parentMapID = 1436 } end return { mapType = 3, parentMapID = 13 } end')
expect("town map -> its zone", L.eval('ZONEOF(2000)'), 1436)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
