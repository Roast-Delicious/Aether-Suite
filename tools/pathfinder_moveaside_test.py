# AetherPathfinder on the minimap: main NPCs stay on their spots, icons are
# nudged off a quest marker only when they cover it, the rest stack (user,
# Dec 27 02:38-02:51; piles and their lists are from Dec 9).
# Runs the real minimap layout with a mock minimap.
import lupa, sys
src = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
arr = open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrange.lua').read()
def cut(a, b): return src[src.index(a):src.index(b)]
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(arr)
L.execute('NPCGo = { News = function() end, CheckNews = function() end, Glow = function() end, Raise = function() end, Lit = function(n) return n end, Share = function() end, Shine = function() return false end }')   # the trainer glow: pfm_trainer_glow_test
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
world = cut('local SPOT = ', '-- ---------- world map ----------')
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
MARKS = { { x = 0.535, y = 0.50, kind = "?" } }   -- his "?" 5 yards north of him: his icon covers it
REBUILD(); LAYOUT()
''')
expect("two icons drawn", L.eval('SHOWN()'), 2)
L.execute('for _, p in ipairs(PINS) do if PAINTED[p] == "Smitts" then S = p elseif PAINTED[p] == "Far one" then F = p end end')
expect("Smitts' icon is nudged clear of the \"?\" (4 wide, 6.5 tall each way)",
       L.eval('math.max(math.abs(S.x) - 4, 0) ^ 2 + math.max(math.abs(S.y - 35) - 6.5, 0) ^ 2') >= 6.6 ** 2 - 1e-6, True)
expect("...only a little (his spot is still under his icon or right at its edge)",
       L.eval('math.sqrt(S.x ^ 2 + (S.y - 30) ^ 2)') < 9, True)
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
expect("...nudged beside the \"?\"", L.eval('math.abs(P.x) + math.abs(P.y) > 6'), True)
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

# A quest giver right on his "?" goes beside it; no dot on the "?"
L.execute('''
NPCS = { { id = 9, name = "Giver", x = 0.515, y = 0.50, cat = FOOD } }
MARKS = { { x = 0.515, y = 0.50, kind = "?" } }
REBUILD(); LAYOUT()
G = PINS[1]
''')
expect("a quest giver on his \"?\" sits right beside it", 10.6 - 1e-6 <= L.eval('math.sqrt(G.x ^ 2 + (G.y - 15) ^ 2)') < 12, True)
expect("...with no dot on the \"?\"", L.eval('G.lead == nil or not G.lead.shown or not G.lead.dot.shown'), True)

# Dec 27: extras stack near you too, with no lines
L.execute('''
NPCS = { { id = 21, name = "Forge", x = 0.510, y = 0.50, cat = FOOD }, { id = 22, name = "Anvil", x = 0.5101, y = 0.5001, cat = FOOD } }
MARKS = {}; REBUILD(); LAYOUT()
''')
expect("10 yards away, two extras stay one pile, no line",
       (L.eval('SHOWN()'), L.eval('PINS[1].pile.count.text'), L.eval('PINS[1].lead == nil or not PINS[1].lead.shown')), (1, "2", True))

# The user's 02:36 shot (Dec 27): the Crossroads, 0.442 units per yard. All
# three moved off Helbrim's "!" with lines; two of them never touched it.
L.execute('''
FLY = { order = 1, label = "Flight Master", color = { 1, 1, 1 }, keep = true, key = "flight" }
GEN = { order = 2, label = "General Goods", color = { 1, 1, 1 }, keep = true, key = "general" }
STB = { order = 3, label = "Stable Master", color = { 1, 1, 1 }, keep = true, key = "stable" }
local function At(east, north) return 0.5 + north / 1000, 0.5 - east / 1000 end
local function N(id, name, cat, e, n) local x, y = At(e, n); return { id = id, name = name, x = x, y = y, cat = cat } end
NPCS = { N(3481, "Barg", GEN, 3.1, 4.5), N(3482, "Tari'qa", GEN, 3.6, 1.8), N(3615, "Devrak", FLY, -4.5, -7.2), N(9981, "Sikwa", STB, 6.3, 13.1) }
local hx, hy = At(-8.9, 0); local tx, ty = At(-4.5, -23.9)
MARKS = { { x = hx, y = hy, kind = "!" }, { x = tx, y = ty, kind = "!" } }
for _, p in ipairs(PINS) do p.gx = nil end
REBUILD(); LAYOUT()
BY, LINES = {}, 0
for _, p in ipairs(PINS) do if p.shown then BY[p.npc.id] = p; if p.lead and p.lead.shown then LINES = LINES + 1 end end end
''')
expect("Crossroads: no lead lines at all", L.eval('LINES'), 0)
expect("...Barg and Tari'qa share one plain General Goods icon on their spot",
       (L.eval('SHOWN()'), L.eval('BY[3481].sameKind'), abs(L.eval('BY[3481].x') - 3.35) < .01, abs(L.eval('BY[3481].y') - 3.15) < .01), (3, True, True, True))
expect("...Sikwa is on her spot", (round(L.eval('BY[9981].x'), 1), round(L.eval('BY[9981].y'), 1)), (6.3, 13.1))
expect("...Devrak is nudged off the \"!\", his spot still under his icon",
       0 < L.eval('math.sqrt((BY[3615].x + 4.5) ^ 2 + (BY[3615].y + 7.2) ^ 2)') < 6.6, True)
expect("...main icons stay bright next to your arrow", L.eval('BY[3615].alpha >= 0.8 and BY[3481].alpha >= 0.8'), True)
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
