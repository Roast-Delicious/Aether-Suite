# AetherPathfinder 1.17.0 (Dec 9): NPC icons fade over quest markers on the
# minimap (user 07:50 "fade marker when on top"). Markers come from
# AetherLedger's QuestMarks and are placed the same way as the icons.
import lupa, sys
src = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
def cut(a, b): return src[src.index(a):src.index(b)]
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
db = { minimap = true }
UNDER_ARROW_PX, UNDER_ARROW_ALPHA, PIN_SIZE = 12, 0.3, 13.2
function IsSecret() return false end
function wipe(t) for k in pairs(t) do t[k] = nil end return t end
function GetCVar() return "0" end
function GetMinimapShape() return "ROUND" end
function CreateFrame() return {} end
Minimap = { GetWidth = function() return 140 end, IsVisible = function() return true end, GetZoom = function() return 0 end,
            GetFrameLevel = function() return 1 end }
C_Minimap = { GetViewRadius = function() return 70 end }   -- 140 yards across: 1 px per yard
C_Map = { GetBestMapForUnit = function() return 1436 end,
          GetMapInfo = function(m) return { mapType = 3, parentMapID = 13 } end,
          GetWorldPosFromMapPos = function(m, v) return 0, { x = v.x * 1000, y = v.y * 1000 } end,
          GetPlayerMapPosition = function() return { x = 0.5, y = 0.5, GetXY = function() return 0.5, 0.5 end } end }
function CreateVector2D(x, y) return { x = x, y = y } end
MARKS = {}
AetherLedger_API = { QuestMarks = function(map) return MARKS end }
function MakePin() local p = { alpha = 1 }
  function p:SetAlpha(a) self.alpha = a end
  function p:ClearAllPoints() end
  function p:SetPoint(_, _, _, x, y) self.x, self.y = x, y end
  function p:Show() self.shown = true end
  function p:Hide() self.shown = false end
  function p:SetFrameLevel() end
  return p end
function Paint() end
function SetBlinking() end
function MainCategory() return {} end
NPCS = {}
function ForEachNPC(map, fn) for _, n in ipairs(NPCS) do fn(n) end end
''')
body = cut('local MINIMAP_YARDS', 'local miniDriver')
fade = cut('local QUEST_FADE_ALPHA', '-- World map: which of our icons')
# the sections between (flight sync etc.) aren't needed: keep the parts we use
keep = body[:body.index('local function AllMapIDs()')] + 'local function AllMapIDs() return { [1436] = true } end\n' + body[body.index('local questNear = {}'):]
L.execute(fade + keep + '\nREBUILD = RebuildNearby; LAYOUT = LayoutMiniPins; PINS = miniPins; ZONEOF = ZoneMapOf')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
# You stand at map 0.5, 0.5 = world (500, 500). World x points north, y west.
# NPC A: 30 yd north (0.53, 0.5); NPC B: 40 yd west... both on the minimap.
L.execute('''
NPCS = { { id = 1, x = 0.53, y = 0.50 }, { id = 2, x = 0.50, y = 0.46 } }
MARKS = { { x = 0.535, y = 0.50 } }   -- a "!" 5 yards from NPC A
REBUILD(); LAYOUT()
''')
expect("both NPC icons drawn", L.eval('PINS[1].shown and PINS[2].shown'), True)
alphas = sorted([L.eval('PINS[1].alpha'), L.eval('PINS[2].alpha')])
expect("the icon on the quest marker fades to 40%, the other stays solid", alphas, [0.4, 1])
L.execute('MARKS = { { x = 0.56, y = 0.50 } }; REBUILD(); LAYOUT()')   # 30 yards from A
expect("a marker 30 px away doesn't fade it", sorted([L.eval('PINS[1].alpha'), L.eval('PINS[2].alpha')]), [1, 1])
L.execute('MARKS = {}; AetherLedger_API = nil; REBUILD(); LAYOUT()')
expect("without AetherLedger: nothing fades", sorted([L.eval('PINS[1].alpha'), L.eval('PINS[2].alpha')]), [1, 1])
L.execute('AetherLedger_API = { QuestMarks = function() error("boom") end }; REBUILD(); LAYOUT()')
expect("a Ledger error doesn't break the minimap", L.eval('PINS[1].shown'), True)
# ZoneMapOf: a town map goes up to its zone
L.execute('C_Map.GetMapInfo = function(m) if m == 2000 then return { mapType = 5, parentMapID = 1436 } end return { mapType = 3, parentMapID = 13 } end')
expect("town map -> its zone", L.eval('ZONEOF(2000)'), 1436)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
