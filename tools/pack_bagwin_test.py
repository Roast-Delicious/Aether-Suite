# AetherPack 1.11.0 (user, Dec 8 14:52-15:03, mock/bag_windows.py look A):
# one-bag windows all the same width (5 across), the name in blue capitals,
# the count in a pill, navy empty slots; they line up beside the pack in bag
# bar order (bottoms level, new column when one would pass the top), a
# bigger bag is just taller, dragging any moves the stack; Line Up resets.
import sys
src = open('pack_swap_lock_test.py').read()
pre, post = src.split("L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())")
exec(pre)
L.execute(r'''
for i = 0, 3 do CreateFrame("Button", "CharacterBag" .. i .. "Slot") end
SCREEN_H = 1000
UIParent.GetHeight = function() return SCREEN_H end
-- every frame remembers its anchors and can say where it is
local realCF = CreateFrame
CreateFrame = function(...)
  local o = realCF(...)
  rawset(o, "pts", {})
  rawset(o, "SetPoint", function(s, p, rel, rp, x, y) s.pts[#s.pts + 1] = { p, rel, rp, x or 0, y or 0 } end)
  rawset(o, "ClearAllPoints", function(s) s.pts = {} end)
  rawset(o, "StartMoving", function(s) s.moving = true end)
  rawset(o, "StopMovingOrSizing", function(s) s.moving = false end)
  rawset(o, "GetRight", function(s) return s.right end)
  rawset(o, "GetBottom", function(s) return s.bottom end)
  return o
end
-- four bags: 12, 10, 6 and 8 slots (bag 3 and 4 empty)
SLOTS[3] = 6; SLOTS[4] = 8; ITEMS[3] = {}; ITEMS[4] = {}
NAMES[3] = "Woolen Bag"; NAMES[4] = "Old Blanchy's Feed Pouch"
''')
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); OUT={}')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
L.execute(r'''
function OPEN(i) local b = _G["CharacterBag" .. i .. "Slot"]; b.PreClick(b, "LeftButton"); b.PostClick(b, "LeftButton"); Fire() end
function W(bag) return _G["AetherPackBag" .. bag .. "Frame"] end
function ANCHOR(w) local p = w.pts[1]; return p and p[1], p and p[2], p and p[3], p and p[4], p and p[5] end
function IS(bag, point, rel, relPoint) local p = W(bag).pts[1]; return p ~= nil and p[1] == point and p[2] == rel and p[3] == relPoint end
function REL(bag) local p = W(bag).pts[1]; return p and p[2] end
function RP(bag) local p = W(bag).pts[1]; return p and p[3] end
AetherPackFrame:Show(); AetherPackFrame.bottom = 120; AetherPackFrame.right = 1800
for i = 0, 3 do OPEN(i) end
''')
ws = [L.eval('W(%d)' % b) for b in (1, 2, 3, 4)]
check(all(w is not None and w.shown for w in ws), "four bag windows open")
widths = {L.eval('W(%d).w' % b) for b in (1, 2, 3, 4)}
check(len(widths) == 1, "all the same width (%s)" % widths)
check(L.eval('W(4).title.text') == "OLD BLANCHY'S FEED POUCH", "name in capitals (%s)" % L.eval('W(4).title.text'))
check(L.eval('W(1).h') > L.eval('W(3).h'), "a bigger bag is a taller window (12 vs 6 slots)")
check(L.eval('IS(1, "BOTTOMRIGHT", AetherPackFrame, "BOTTOMLEFT")'), "first window beside the pack, bottoms level")
check(L.eval('IS(2, "BOTTOMRIGHT", W(1), "TOPRIGHT") and IS(3, "BOTTOMRIGHT", W(2), "TOPRIGHT")'), "the next ones stack on top, in bag bar order")
# a short screen: a new column to the left
L.execute('SCREEN_H = 330; AetherPack_PlaceBagWindows()')
cols = [L.eval('RP(%d)' % b) for b in (2, 3, 4)]
check("BOTTOMLEFT" in cols, "short screen: a new column to the left (%s)" % cols)
L.execute('SCREEN_H = 1000; AetherPack_PlaceBagWindows()')
# dragging a window moves the stack's first window
L.execute('W(3).right = 1500; W(1).right = 1700; W(1).bottom = 300; W(3).OnDragStart(W(3))')
check(L.eval('W(1).moving') is True and not L.eval('W(3).moving'), "dragging any window moves the whole stack")
L.execute('W(3).OnDragStop(W(3))')
check(list(L.eval('AetherPackDB.bagStack').values()) == [1700, 300], "...its new spot is saved")
check(L.eval('REL(1) == UIParent and W(1).pts[1][4] == 1700 and W(1).pts[1][5] == 300'), "...and the stack stays there")
L.execute('SlashCmdList.AETHERPACK("lineup")')
check(L.eval('AetherPackDB.bagStack') is None and L.eval('REL(1) == AetherPackFrame'), "/pack lineup: back beside the pack")
# pack closed: lower right
L.execute('AetherPackFrame:Hide(); AetherPack_PlaceBagWindows()')
check(L.eval('IS(1, "BOTTOMRIGHT", UIParent, "BOTTOMRIGHT")'), "pack closed: they stack from the lower right")
L.execute('AetherPackFrame:Show(); AetherPack_PlaceBagWindows()')
# icons per row
w5 = L.eval('W(1).w'); L.execute('SlashCmdList.AETHERPACK("bagcols 4")')
check(L.eval('W(1).w') < w5 and len({L.eval('W(%d).w' % b) for b in (1, 2, 3, 4)}) == 1, "/pack bagcols 4: narrower, still all the same width")
L.execute('SlashCmdList.AETHERPACK("bagcols 5")')
# empty slots: navy, not the game's empty art
check(L.eval('AetherPackBag3_1.aetherEmpty and AetherPackBag3_1.aetherEmpty.shown') is True, "an empty slot shows the pack's navy")
check(L.eval('AetherPackBag1_1.aetherEmpty == nil or AetherPackBag1_1.aetherEmpty.shown == false'), "a filled slot doesn't")
# line-up off: each window on its own again
L.execute('SlashCmdList.AETHERPACK("lineup off")')
check(L.eval('REL(2) == UIParent'), "/pack lineup off: windows aren't chained")
L.execute('W(2).OnDragStart(W(2))'); check(L.eval('W(2).moving') is True and not L.eval('W(1).moving'), "...and drag one by one")
L.execute('W(2).OnDragStop(W(2)); SlashCmdList.AETHERPACK("lineup on")')
check(L.eval('REL(2) == W(1)'), "/pack lineup on: chained again")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
