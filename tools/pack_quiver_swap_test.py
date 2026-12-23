# AetherPack 1.12.7 (user, Dec 23 02:37 video): right-clicking a Heavy Quiver
# (14 slots) with every bag slot full offered to replace the Small Silk Pack
# (10), not the 12-slot quiver being worn; then "Need 10 more free slots".
# Now a quiver replaces the quiver, says up front how much room it needs,
# combines loose arrow stacks, and puts the arrows into the new quiver.
import sys
src = open('pack_swap_lock_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
POPUP = nil; StaticPopupDialogs = {}
bit = bit or { band = function(a, b) return (a % 2 == 1 and b % 2 == 1) and 1 or 0 end }
StaticPopup_Show = function(name, text, _, data) POPUP = { name = name, text = text, data = data } end
IsModifierKeyDown = function() return false end
local function add(id, slots, name, class, sub) BAGITEM[id] = { slots, name }; BAGITEM_ID[name] = id; CLASS1[id] = { class, sub } end
add(3573, 12, "Hunting Quiver", 11, 2); add(7371, 14, "Heavy Quiver", 11, 2); add(8217, 14, "Quickdraw Quiver", 11, 2)
add(4245, 10, "Small Silk Pack", 1, 0); add(5764, 12, "Green Silk Pack", 1, 0); add(4500, 16, "Traveler's Backpack", 1, 0)
local ARROWS = { 103, 200, 200, 8, 200, 200, 200, 200, 200, 200 }
function RESET(freeSlots)
  POPUP = nil; OUT = {}; ERRS = {}; CURSOR = nil; LOCKED = {}
  SLOTS = { [0] = 16, [1] = 12, [2] = 10, [3] = 12, [4] = 12 }
  NAMES = { [1] = "Hunting Quiver", [2] = "Small Silk Pack", [3] = "Green Silk Pack", [4] = "Green Silk Pack" }
  EQUIPPED = { [1] = 3573, [2] = 4245, [3] = 5764, [4] = 5764 }
  for b = 0, 4 do ITEMS[b] = {} end
  for s, n in ipairs(ARROWS) do ITEMS[1][s] = { s, "Jagged Arrow", 6, 1, 3030, n } end
  table.insert(ITEMS[0], { 1, "Heavy Quiver", 11, 2, 7371, 1 })
  local left = freeSlots
  for _, b in ipairs({ 0, 2, 3, 4 }) do for s = (b == 0 and 2 or 1), SLOTS[b] do
    if left > 0 then left = left - 1 else table.insert(ITEMS[b], { s, "Rock", 15, 1, 7000, 1 }) end end end
end
C_Item.GetItemInfoInstant = function(id) local c = CLASS1[id]; if type(c) == "table" then return id, nil, nil, nil, nil, c[1], c[2] end return id, nil, nil, nil, nil, id == 3030 and 6 or 15, 0 end
C_Item.GetItemFamily = function(id) return (id == 3030 or id == 3573 or id == 7371 or id == 8217) and 1 or 0 end
C_Item.GetItemInfo = function(x) local id = tonumber(x) or tonumber(tostring(x):match('item:(%d+)')); return nil, nil, nil, nil, nil, nil, nil, id == 3030 and 200 or 1 end
C_TooltipInfo = { GetBagItem = function(b, s) for _, it in ipairs(ITEMS[b]) do if it[1] == s and BAGITEM[it[5]] then return { lines = { { leftText = it[2] }, { leftText = BAGITEM[it[5]][1] .. " Slot Quiver" } } } end end return { lines = {} } end }
GetInventoryItemID = function(_, inv) return EQUIPPED[inv - 19] end
local function at(b, s) for i, it in ipairs(ITEMS[b] or {}) do if it[1] == s then return it, i end end end
C_Container.GetContainerNumFreeSlots = function(b) local ammo = b ~= 0 and CLASS1[EQUIPPED[b]] and CLASS1[EQUIPPED[b]][1] == 11
  return (SLOTS[b] or 0) - #(ITEMS[b] or {}), ammo and 1 or 0 end
-- like the game: a stack dropped on a stack of the same thing combines
local pick = C_Container.PickupContainerItem
C_Container.PickupContainerItem = function(b, s)
  local to = at(b, s)
  if CURSOR and to then
    local it, i = at(CURSOR[1], CURSOR[2])
    if it ~= to and it[5] == to[5] and it[6] + to[6] <= 200 then
      to[6] = to[6] + it[6]; table.remove(ITEMS[CURSOR[1]], i); LOCKED[CURSOR[1] .. ":" .. CURSOR[2]] = nil; CURSOR = nil; MERGED = (MERGED or 0) + 1 end
    return
  end
  return pick(b, s)
end
function ARROWCOUNT(b) local n, k = 0, 0; for _, it in ipairs(ITEMS[b]) do if it[5] == 3030 then n = n + it[6]; k = k + 1 end end return n, k end
function OFFER(b, s) POPUP = nil; OUT = {}; AetherPack_OfferSwap(b, s); Fire() end
''')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def out(): return list(L.eval('OUT').values())
def names(b): return [it[2] for it in L.eval('ITEMS[%d]' % b).values()]

# the video: no free slot at all
L.execute('RESET(0); OFFER(0, 1)')
check(L.eval('POPUP') is None and any("Free up 9 more bag slots to swap Hunting Quiver for Heavy Quiver" in m for m in out()),
      "bags full: says 9 slots are needed, for the quiver, before anything (%s)" % out())
check(L.eval('ARROWCOUNT(1)') == (1711, 10), "... and nothing moved")

# room for the arrows: the whole swap
L.execute('RESET(9); OFFER(0, 1)')
p = L.eval('POPUP')
check(p is not None and "Replace Hunting Quiver (12 slots) with Heavy Quiver (14 slots)?" in p.text, "9 free slots: offers the quiver's slot, not the Silk Pack's")
check("then what fits goes in the new one" in p.text and "only holds ammo" in p.text, "the popup says the arrows go into the new one")
L.execute('MERGED = 0; StaticPopupDialogs.AETHERPACK_SWAP_BAG.OnAccept(nil, POPUP.data); Fire()')
check(L.eval('NAMES[1]') == "Heavy Quiver" and L.eval('SLOTS[1]') == 14, "the Heavy Quiver is on")
check(L.eval('ARROWCOUNT(1)') == (1711, 9), "all 1,711 arrows are in it, in 9 stacks (%s)" % (L.eval('ARROWCOUNT(1)'),))
check(L.eval('MERGED') == 1 and all(L.eval('ARROWCOUNT(%d)' % b)[0] == 0 for b in (0, 2, 3, 4)), "the loose stacks combined, no arrows left behind")
check("Hunting Quiver" in names(0) and L.eval('NAMES[2]') == "Small Silk Pack" and L.eval('CURSOR') is None, "the old quiver is in your bags, the Silk Pack untouched")

# one as big counts (it can be faster); a smaller one is refused
L.execute('RESET(12); EQUIPPED[1] = 7371; NAMES[1] = "Heavy Quiver"; SLOTS[1] = 14; ITEMS[0][1] = { 1, "Quickdraw Quiver", 11, 2, 8217, 1 }; OFFER(0, 1)')
check(L.eval('POPUP') is not None and "Replace Heavy Quiver" in L.eval('POPUP.text'), "another 14-slot quiver: offered")
L.execute('RESET(12); EQUIPPED[1] = 7371; NAMES[1] = "Heavy Quiver"; SLOTS[1] = 14; ITEMS[0][1] = { 1, "Hunting Quiver", 11, 2, 3573, 1 }; OFFER(0, 1)')
check(L.eval('POPUP') is None and any("as good as Hunting Quiver or bigger" in m for m in out()), "a smaller quiver: says yours is as good or bigger")

# an ordinary bag never gets the quiver's slot, even when it's the smallest
L.execute('RESET(16); SLOTS[2] = 14; ITEMS[0][1] = { 1, "Traveler\'s Backpack", 1, 1, 4500, 1 }; EQUIPPED[1] = 3573; SLOTS[1] = 6; ITEMS[1] = {}; OFFER(0, 1)')
check(L.eval('POPUP') is not None and "Hunting Quiver" not in L.eval('POPUP.text'), "a plain bag: not offered the quiver's slot")
# no ammo bag on: as before, the smallest bag
L.execute('RESET(12); EQUIPPED[1] = 5764; NAMES[1] = "Green Silk Pack"; ITEMS[1] = {}; OFFER(0, 1)')
check(L.eval('POPUP') is not None and "Replace Small Silk Pack" in L.eval('POPUP.text'), "no quiver on: the smallest bag, as before")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
