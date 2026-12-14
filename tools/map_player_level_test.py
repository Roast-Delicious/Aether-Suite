# Pathfinder 1.20.4 / Coords 1.9.2 (user Dec 14 11:42): on the world map the
# player marker goes over our icons (Pathfinder's NPC icons, Coords' zone shields),
# not under. Runs Pathfinder's PinLevel and Coords' TopLevel, taken from the
# addon files, on a mock map canvas.
import re, sys, lupa.lua51 as l
L = l.LuaRuntime(unpack_returned_tuples=True)
src_p = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
src_c = open('/home/claude/brand/AetherCoords/AetherCoords.lua').read()
def grab(src, head):
    i = src.index(head); j = src.index('\nend\n', i) + 5
    return src[i:j]
L.execute('''
function Child(level, template, quest) return { lvl = level, pinTemplate = template, questID = quest,
  GetFrameLevel = function(s) return s.lvl end } end
canvas = { kids = {}, GetFrameLevel = function() return 10 end, GetChildren = function(s) return unpack(s.kids) end }
''')
L.execute(grab(src_p, 'local function IsQuestPin(child)') + grab(src_p, 'local function PinLevel()') + '\nPinLevel_ = PinLevel')
L.execute(grab(src_c, 'local function TopLevel(canvas)') + '\nTopLevel_ = TopLevel')
ok = True
def expect(name, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
E = L.eval
# the continent map: map layers, flight points, the player marker; no quest markers
L.execute('canvas.kids = { Child(11, "MapExplorationPinTemplate"), Child(14, "FlightPointPinTemplate"), Child(20, "GroupMembersPinTemplate") }')
p, c = E('PinLevel_()'), E('TopLevel_(canvas)')
expect("Pathfinder's icons under the player marker (%d < 20)" % p, p < 20, True)
expect("...still over the flight points (%d > 14)" % p, p > 14, True)
expect("Coords' shields under the player marker (%d < 20)" % c, c < 20, True)
expect("...still over the flight points (%d > 14)" % c, c > 14, True)
# a zone map with quest markers below the player marker: under both
L.execute('canvas.kids = { Child(11, "MapExplorationPinTemplate"), Child(16, "QuestPinTemplate", 1), Child(20, "GroupMembersPinTemplate") }')
expect("with quest markers too: Pathfinder under them", E('PinLevel_()') < 16, True)
# no player marker (another continent): as before
L.execute('canvas.kids = { Child(11, "MapExplorationPinTemplate"), Child(14, "FlightPointPinTemplate") }')
expect("no player marker: Pathfinder on top as before", E('PinLevel_()'), 34)
expect("no player marker: Coords on top as before", E('TopLevel_(canvas)'), 39)
sys.exit(0 if ok else 1)
