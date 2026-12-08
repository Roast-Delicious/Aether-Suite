# AetherPack 1.10.3 (user, Dec 8 14:20 video): after a Small Soul Pouch went
# in, a second bag swap tried to put cloth in it ("Only Soul Shards can be
# placed in that", then "The bag swap stopped"). The game called the new
# pouch a plain bag. BagType now also asks the bag item's family.
import sys
src = open('pack_swap_lock_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
bit = bit or { band = function(a, b) local r, p = 0, 1; while a > 0 and b > 0 do if a % 2 == 1 and b % 2 == 1 then r = r + p end; a, b, p = math.floor(a / 2), math.floor(b / 2), p * 2 end; return r end }
-- bag 3: an equipped Small Soul Pouch (14), empty; the game's free-slots call says type 0
SLOTS[3] = 14; ITEMS[3] = {}; NAMES[3] = "Small Soul Pouch"; EQUIPPED[3] = 22243
BAGITEM[22243] = { 14, "Small Soul Pouch" }; BAGITEM_ID["Small Soul Pouch"] = 22243; CLASS1[22243] = 1
local oldFree = C_Container.GetContainerNumFreeSlots
C_Container.GetContainerNumFreeSlots = function(b) local n, t = oldFree(b); if b == 3 then return n, 0 end return n, t end
GetInventoryItemID = function(_, inv) return EQUIPPED[inv - 19] end
local oldFam = C_Item.GetItemFamily
C_Item.GetItemFamily = function(id) if id == 22243 then return 4 end if id == 6265 then return 4 end return oldFam(id) end
-- fill the backpack so the only free room is the soul pouch's and 1 slot
ITEMS[0] = {}; for s = 1, 15 do table.insert(ITEMS[0], {s, "Rock "..s, 15, 1, 7000 + s, 1}) end
table.insert(ITEMS[0], {16, "Traveler\'s Backpack", 1, 1, 4500, 1})
''')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def items(bag): return sorted(it[2] for it in L.eval('ITEMS[%d]' % bag).values())
def last(): o = L.eval('OUT'); return o[len(o)] if len(o) else None
# bag 2 (Small Black Pouch) holds a potion and a recipe; only the quiver (arrows) and the soul pouch have room
L.execute('OUT = {}; C_Container.PickupContainerItem(0, 16); R = AetherPack_SwapInto(2); Fire()')
check(items(3) == [], "nothing but shards goes in the soul pouch")
check("Need 2 more free slots" in (last() or ""), "says there isn't room instead (%s)" % last())
check(items(2) == ["Healing Potion", "Recipe: Murloc Fin Soup"], "nothing moved")
L.execute('ClearCursor()')
# a soul shard in the old bag can go to the soul pouch
L.execute('ITEMS[2] = { {1, "Soul Shard", 15, 1, 6265, 1} }; OUT = {}; C_Container.PickupContainerItem(0, 16); R = AetherPack_SwapInto(2); Fire()')
check(items(3) == ["Soul Shard"] and L.eval('NAMES[2]') == "Traveler's Backpack", "a soul shard does go in the soul pouch, and the swap finishes")
# the real case from the video: a second Small Soul Pouch sits inside the bag being emptied
L.execute('''
GetItemFamily_old = C_Item.GetItemFamily
ITEMS[2] = { {1, "Small Soul Pouch", 1, 1, 22243, 1} }
ITEMS[0] = {}; for s = 1, 15 do table.insert(ITEMS[0], {s, "Rock "..s, 15, 1, 7000 + s, 1}) end
table.insert(ITEMS[0], {16, "Traveler\'s Backpack", 1, 1, 4500, 1})
ITEMS[3] = {}; SLOTS[2] = 16; NAMES[2] = "Traveler\'s Backpack"; EQUIPPED[2] = 4500
''')
L.execute('OUT = {}; C_Container.PickupContainerItem(0, 16); R = AetherPack_SwapInto(2); Fire(); ClearCursor()')
check(items(3) == [], "a spare Small Soul Pouch is never planned into the equipped soul pouch")
check("Need 1 more free slot" in (last() or ""), "...no room for it elsewhere: says so (%s)" % last())
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
