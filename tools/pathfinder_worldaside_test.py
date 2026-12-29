# AetherPathfinder 1.18.0 (Dec 9): on the world map, NPC icons move off the
# map's quest pins, Ledger's quest marks and your arrow, with a lead line;
# stacked icons become one pile (user 08:43 "yes" to the world map too).
import lupa, sys
src = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
arr = open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrange.lua').read()
def cut(a, b): return src[src.index(a):src.index(b)]
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(arr)
L.execute('NPCGo = { News = function() end, CheckNews = function() end, Glow = function() end, Raise = function() end, Lit = function(n) return n end, Share = function() end, Shine = function() return false end }')   # the trainer glow: pfm_trainer_glow_test
L.execute(r'''
db = {}
UNDER_ARROW_PX, PIN_SIZE, PIN_BORDER = 12, 13.2, 1.4
function IsSecret() return false end
function AetherFontFile() return "x" end
function Round() end
function NeedsDiscovery() return false end
function LabelFor(cat) return cat.label end
function SetBlinking() end
function LayoutFishZones() end
PAINTED = {}
function Paint(pin, cat, npc) PAINTED[pin] = npc.name end
local Obj
local function new(parent, extra)
  local o = extra or {}
  o.shown, o.alpha, o.level, o.parent = o.shown ~= false, 1, o.level or 5, parent
  return setmetatable(o, { __index = function(t, k)
    local f = Obj[k]
    if f then return f end
    if type(k) == "string" and k:match("^%u") then return function() end end
  end })
end
NEW = new
Obj = {
  CreateTexture = function(self) return new(self) end,
  CreateLine = function(self) return new(self) end,
  CreateFontString = function(self) return new(self) end,
  GetFrameLevel = function(self) return self.level end,
  SetFrameLevel = function(self, l) self.level = l end,
  GetParent = function(self) return self.parent end,
  SetPoint = function(self, _, _, _, x, y) self.x, self.y = x, y end,
  SetStartPoint = function(self, _, _, x, y) self.sx, self.sy = x, y end,
  SetEndPoint = function(self, _, _, x, y) self.ex, self.ey = x, y end,
  SetAlpha = function(self, a) self.alpha = a end,
  SetScale = function(self, s) self.scale = s end,
  SetShown = function(self, v) self.shown = v and true or false end,
  Show = function(self) self.shown = true end,
  Hide = function(self) self.shown = false end,
  IsShown = function(self) return self.shown end,
  SetText = function(self, t) self.text = t end,
}
function CreateFrame(_, _, parent) return new(parent) end
-- a 1000 x 800 canvas at screen (0, 800) .. (1000, 0), zoom 1
CHILDREN = {}
canvas = new(nil)
canvas.GetWidth = function() return 1000 end
canvas.GetHeight = function() return 800 end
canvas.GetLeft = function() return 0 end
canvas.GetTop = function() return 800 end
canvas.GetEffectiveScale = function() return 1 end
canvas.GetChildren = function() return unpack(CHILDREN) end
unpack = unpack or table.unpack
mapFrame = new(nil); mapFrame.GetMapID = function() return 1431 end
PLAYER = nil
C_Map = { GetPlayerMapPosition = function() if not PLAYER then return nil end
  return { x = PLAYER[1], y = PLAYER[2], GetXY = function() return PLAYER[1], PLAYER[2] end } end }
MARKS = {}
AetherLedger_API = { QuestMarks = function() return MARKS end }
function GetCanvasScale() return 1 end
NPCS = {}
function ForEachOnMap(map, fn) for _, n in ipairs(NPCS) do fn(n) end end
function MainCategory(npc) return npc.cat end
pins, usedPins = {}, 0
function GetPin(i) if not pins[i] then pins[i] = new(canvas, { level = 10, isAetherPin = true }) end return pins[i] end
function QUESTPIN(x, y)   -- one of the map's own quest pins at map x, y (0-1)
  local p = new(canvas, { pinTemplate = "QuestPinTemplate", level = 50 })
  p.GetCenter = function() return x * 1000, 800 - y * 800 end
  p.GetEffectiveScale = function() return 1 end
  return p
end
''')
L.execute('local ShowPileTooltip\n' + cut('local function IsQuestPin', '-- On a zone map, a badge')
          + cut('local AE_BLUE = ', '-- Colors a marker for its category')
          + cut('local SPOT = ', '-- ==========================================\n-- FILTER BUTTON')
          + '\nLAYOUT = LayoutPins')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))

L.execute('''
CAT = { order = 1, label = "Vendor", color = { 1, 1, 1 } }
NPCS = { { id = 1, name = "On the pin", x = 0.50, y = 0.50, cat = CAT },
         { id = 2, name = "Clear", x = 0.20, y = 0.20, cat = CAT } }
CHILDREN = { QUESTPIN(0.502, 0.50) }
LAYOUT()
for i = 1, usedPins do local p = pins[i]; if PAINTED[p] == "On the pin" then A = p else B = p end end
''')
# map 0.5, 0.5 = (500, 400) in icon units; the quest pin at (502, 400)
expect("two icons", L.eval('usedPins'), 2)
expect("the icon on the map's quest pin moved off it",
       L.eval('math.max(math.abs(A.x - 502) - 5, 0) ^ 2 + math.max(math.abs(A.y + 400) - 5, 0) ^ 2') >= 6.6 ** 2 - 1e-6, True)
expect("...a dead-center icon ends up off its spot; the quest pin marks it, so no dot",
       (L.eval('A.lead.shown'), L.eval('A.lead.dot.shown')), (True, False))
expect("the other icon stays at (200, -160) with no line",
       (L.eval('B.x'), L.eval('B.y'), L.eval('B.lead == nil or not B.lead.shown')), (200, -160, True))

L.execute('''
CHILDREN = {}
MARKS = { { x = 0.2005, y = 0.20, kind = "!" } }
LAYOUT()
for i = 1, usedPins do local p = pins[i]; if PAINTED[p] == "Clear" then B = p end end
''')
expect("a Ledger \"!\" on an icon moves it too", L.eval('math.abs(B.x - 200.5) >= 9.1 - 1e-6 or math.abs(B.y + 160) >= 13.1 - 1e-6'), True)

L.execute('''
MARKS = {}
PLAYER = { 0.20, 0.20 }
NPCS = { { id = 1, name = "A", x = 0.200, y = 0.200, cat = CAT },
         { id = 2, name = "B", x = 0.201, y = 0.201, cat = CAT },
         { id = 3, name = "C", x = 0.80, y = 0.80, cat = CAT } }
LAYOUT()
for i = 1, usedPins do local p = pins[i]; if p.pile and p.pile.bubble.shown then P = p end end
''')
expect("two stacked icons on your arrow: one pile of 2, plus the far one", (L.eval('usedPins'), L.eval('P.pile.count.text')), (2, "2"))
expect("...the pile stays on its spot under your arrow and fades (Dec 9 18:44)", (L.eval('P.lead == nil or not P.lead.shown'), L.eval('P.alpha') < 0.5), (True, True))
expect("...and shows at the map's zoom (scale 1)", L.eval('P.lead.scale'), 1)
L.execute('''
GetCanvasScale = function() return 2 end
CHILDREN = { QUESTPIN(0.9, 0.9) }
LAYOUT()
for i = 1, usedPins do local p = pins[i]; if p.pile and p.pile.bubble.shown then P = p end end
''')
expect("zoomed in 2x: icons at half scale", L.eval('P.scale'), 0.5)
expect("pins sit just under the map's quest pins", L.eval('P.level') < 50, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
