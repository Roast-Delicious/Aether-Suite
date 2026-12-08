# AetherPack 1.10.2 (user, Dec 8 13:47, video): right-clicking a bag while
# all four bag slots are full only got "No equipment slot is available for
# that item". Now AetherPack offers to replace the smallest bag (fewest
# things on a tie) and does the same swap as a drop.
import sys
src = open('pack_swap_lock_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
POPUP = nil; StaticPopupDialogs = {}
StaticPopup_Show = function(name, text, _, data) POPUP = { name = name, text = text, data = data } end
-- four bags on: 1 quiver (12), 2 Small Black Pouch (10), 3 Woolen Bag (8, one thing in it), 4 Feed Pouch (8, empty... then 2 things)
SLOTS[3] = 8; SLOTS[4] = 8; NAMES[3] = "Woolen Bag"; NAMES[4] = "Old Blanchy's Feed Pouch"
ITEMS[3] = { {1, "Linen Cloth", 7, 1, 2589, 5} }
ITEMS[4] = { {1, "Wool Cloth", 7, 1, 2592, 3}, {2, "Copper Ore", 7, 1, 2770, 2} }
BAGITEM[22243] = { 14, "Small Soul Pouch" }; BAGITEM_ID["Small Soul Pouch"] = 22243
BAGITEM[2657] = { 8, "Woolen Bag" }; BAGITEM_ID["Woolen Bag"] = 2657
EQUIPPED[3] = 2657
table.insert(ITEMS[0], {10, "Small Soul Pouch", 1, 1, 22243, 1})
CLASS1[22243] = 1
local oldInstant = C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant = function(id) if id == 22243 then return id, nil, nil, nil, nil, 1, 1 end return oldInstant(id) end
IsModifierKeyDown = function() return false end
''')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def items(bag): return sorted(it[2] for it in L.eval('ITEMS[%d]' % bag).values())
L.execute('ToggleAllBags(); Fire()')
L.execute('B = AetherPackItem1_10; check = B ~= nil')
check(L.eval('B ~= nil'), "the Small Soul Pouch has a button")
L.execute('POPUP = nil; B.OnClick(B, "RightButton"); Fire()')
p = L.eval('POPUP')
check(p is not None and p.name == "AETHERPACK_SWAP_BAG", "right-click with every bag slot full: a popup")
t = p.text if p else ""
check("Replace Woolen Bag (8 slots) with Small Soul Pouch?" in t, "picks the smallest bag with the fewest things (%r)" % t.split("\n")[2:3])
check("only holds soul shards" in t, "says a soul bag only holds soul shards")
check("drag Small Soul Pouch onto it on the bag bar" in t, "says how to pick a different bag")
L.execute('OUT = {}; StaticPopupDialogs.AETHERPACK_SWAP_BAG.OnAccept(nil, POPUP.data); Fire()')
check(L.eval('NAMES[3]') == "Small Soul Pouch" and L.eval('SLOTS[3]') == 14, "Replace: the Small Soul Pouch is in")
check("Linen Cloth" in items(0) and "Woolen Bag" in items(0), "...the Woolen Bag's cloth and the Woolen Bag itself are in your bags")
check(L.eval('CURSOR == nil'), "...nothing left on the cursor")
# a free bag slot: the game equips it, no popup
L.execute('POPUP = nil; SLOTS[4] = 0; B.OnClick(B, "RightButton"); Fire(); SLOTS[4] = 8')
check(L.eval('POPUP') is None, "a free bag slot: no popup (the game puts it on)")
# at a vendor: right-click sells, no popup
L.execute('table.insert(ITEMS[0], {11, "Woolen Bag", 1, 1, 2657, 1}); ToggleAllBags(); Fire(); W = AetherPackItem1_11')
L.execute('POPUP = nil; MerchantFrame = { IsShown = function() return true end }; if W then W.OnClick(W, "RightButton") end; Fire(); MerchantFrame = nil')
check(L.eval("W ~= nil") and L.eval("POPUP") is None, "at a vendor: no popup")
# not a bag: nothing
L.execute('POPUP = nil; H = AetherPackItem1_6; H.OnClick(H, "RightButton"); Fire()')
check(L.eval('POPUP') is None, "right-click on something that isn't a bag: nothing")
# in combat: nothing
L.execute('POPUP = nil; COMBAT = true; if W then W.OnClick(W, "RightButton") end; Fire(); COMBAT = false')
check(L.eval('POPUP') is None, "in combat: nothing")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
