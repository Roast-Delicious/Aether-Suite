# AetherPack 1.12.0 (user, Dec 8 15:07-15:09): Tidy moves soul shards, ammo,
# and crafting reagents into free slots of the bags made for them; the
# right-click "replace a bag?" box picks the reagent slot for a reagent bag
# (and a soul bag when a reagent bag sits there), and never offers the same
# bag or one at least as big (the Woolen-for-Woolen swap in the 14:33 video).
import sys
src = open('pack_swap_lock_test.py').read()
pre, post = src.split("L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())")
exec(pre)
L.execute(r'''
bit = bit or { band = function(a, b) local r, p = 0, 1; while a > 0 and b > 0 do if a % 2 == 1 and b % 2 == 1 then r = r + p end; a, b, p = math.floor(a / 2), math.floor(b / 2), p * 2 end; return r end }
Enum = { BagIndex = { ReagentBag = 5 } }
-- bags: 0 backpack 16; 1 quiver 12 (arrows); 2 Small Black Pouch 10; 3 Small Soul Pouch 14 (empty); 4 Woolen Bag 8; 5 reagent slot: Linen Reagent Bag 6
SLOTS[3] = 14; SLOTS[4] = 8; SLOTS[5] = 6
NAMES[3] = "Small Soul Pouch"; NAMES[4] = "Woolen Bag"; NAMES[5] = "Linen Reagent Bag"
ITEMS[3] = {}; ITEMS[4] = { {1, "Linen Cloth", 7, 1, 2589, 5} }; ITEMS[5] = {}
EQUIPPED = { [1] = 2101, [2] = 5571, [3] = 22243, [4] = 2657, [5] = 30001 }
BAGITEM[22243] = { 14, "Small Soul Pouch" }; BAGITEM_ID["Small Soul Pouch"] = 22243
BAGITEM[2657] = { 8, "Woolen Bag" }; BAGITEM_ID["Woolen Bag"] = 2657
BAGITEM[30001] = { 6, "Linen Reagent Bag" }; BAGITEM_ID["Linen Reagent Bag"] = 30001
BAGITEM[30002] = { 10, "Spidersilk Sack" }; BAGITEM_ID["Spidersilk Sack"] = 30002
CLASS1[22243] = 1; CLASS1[2657] = 1; CLASS1[30001] = 1; CLASS1[30002] = 1
SUB = { [22243] = 1, [30001] = 11, [30002] = 11 }
TIPSIZE = { [22243] = "14 Slot Soul Bag", [2657] = "8 Slot Bag", [30001] = "6 Slot Reagent Bag", [30002] = "10 Slot Reagent Bag", [4500] = "16 Slot Bag", [5571] = "10 Slot Bag" }
local oldFree = C_Container.GetContainerNumFreeSlots
C_Container.GetContainerNumFreeSlots = function(b) local n = oldFree(b); local t = 0; if b == 1 then t = 1 elseif b == 3 and NAMES[3] == "Small Soul Pouch" then t = 4 elseif b == 5 and NAMES[5] == "Small Soul Pouch" then t = 4 end; return n, t end
GetInventoryItemID = function(_, inv) return EQUIPPED[inv - 19] end
C_Item.GetItemFamily = function(id) if id == 3030 then return 1 end if id == 6265 then return 4 end if id == 22243 then return 4 end return 0 end
REAGENTS = { [2589] = true, [2770] = true }
local oldGI = C_Item.GetItemInfo
C_Item.GetItemInfo = function(x) local id = type(x) == "number" and x or tonumber(tostring(x):match("item:(%d+)")); local r = { oldGI("item:" .. (id or 0)) }; r[17] = REAGENTS[id] or false; return unpack(r, 1, 17) end
GetItemInfo = C_Item.GetItemInfo
C_TooltipInfo = { GetBagItem = function(b, s)
  for _, it in ipairs(ITEMS[b] or {}) do if it[1] == s then return { lines = { { leftText = it[2] }, { leftText = TIPSIZE[it[5]] or "" } } } end end end }
local oldInstant = C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant = function(id) if CLASS1[id] then return id, nil, nil, nil, nil, 1, SUB[id] or 0 end return oldInstant(id) end
IsModifierKeyDown = function() return false end
''')
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); OUT={}')
L.execute('function BTN(bag, slot) for _, f in ipairs(FR) do if rawget(f, "aetherBag") == bag and rawget(f, "aetherSlot") == slot and rawget(f, "OnClick") then return f end end end')
L.execute('POPUP = nil; StaticPopupDialogs = {}; StaticPopup_Show = function(name, text, _, data) POPUP = { name = name, text = text, data = data } end')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def items(bag): return sorted(it[2] for it in L.eval('ITEMS[%d]' % bag).values())
def last(): o = L.eval('OUT'); return o[len(o)] if len(o) else None

# --- Tidy: shards and arrows and reagents in the backpack and the Woolen Bag
L.execute(r'''
table.insert(ITEMS[0], {10, "Soul Shard", 15, 1, 6265, 1}); table.insert(ITEMS[0], {11, "Soul Shard", 15, 1, 6265, 1})
table.insert(ITEMS[0], {12, "Jagged Arrow", 6, 1, 3030, 200})
table.insert(ITEMS[0], {13, "Copper Ore", 7, 1, 2770, 3})
''')
check(L.eval('AetherPack_TidyCount()') == 5, "Tidy finds 5 (2 shards, an arrow stack, the ore, the cloth): %s" % L.eval('AetherPack_TidyCount()'))
L.execute('AetherPack_Layout(); Fire()')
check(L.eval('AetherPackFrame.tidy.shown') is True, "the Tidy button shows")
L.execute('OUT = {}; SlashCmdList.AETHERPACK("tidy"); Fire()')
check(items(3) == ["Soul Shard", "Soul Shard"], "shards went into the soul pouch")
check(items(1).count("Jagged Arrow") == 3, "the arrows went into the quiver")
check(sorted(items(5)) == ["Copper Ore", "Linen Cloth"], "the ore and the cloth went into the reagent bag")
check("Healing Potion" in items(2) and "Hearthstone" in items(0), "nothing else moved")
check("Tidied 5 items" in (last() or ""), "chat says so (%s)" % last())
L.execute('AetherPack_Layout()')
check(L.eval('AetherPack_TidyCount()') == 0 and L.eval('AetherPackFrame.tidy.shown') is False, "then the button hides")

# --- right-click: every slot full
L.execute('table.insert(ITEMS[0], {14, "Woolen Bag", 1, 1, 2657, 1}); AetherPack_Layout(); Fire()')
L.execute('B = BTN(0, 14); POPUP = nil; OUT = {}; ERRS = {}; B.OnClick(B, "RightButton"); Fire()')
check(L.eval('B ~= nil') and L.eval('POPUP') is None, "a spare Woolen Bag: no popup (no bag is smaller than 8 slots but itself)")
check("None of your bags is smaller than Woolen Bag" in (last() or ""), "...says so (%s)" % last())
# a reagent bag: the reagent slot
L.execute('table.insert(ITEMS[0], {15, "Spidersilk Sack", 1, 1, 30002, 1}); AetherPack_Layout(); Fire()')
L.execute('B = BTN(0, 15); POPUP = nil; B.OnClick(B, "RightButton"); Fire()')
t = L.eval('POPUP and POPUP.text') or ""
check("Replace Linen Reagent Bag (6 slots) in the reagent slot with Spidersilk Sack (10 slots)?" in t, "a bigger reagent bag: the reagent slot (%r)" % t.split("\n")[2:3])
check(L.eval('POPUP and POPUP.data.target') == 5, "...target is the reagent slot")
# a soul bag with a reagent bag in the reagent slot: the reagent slot, keeping regular slots for ordinary bags
L.execute('table.insert(ITEMS[0], {16, "Small Soul Pouch", 1, 1, 22243, 1}); NAMES[3] = "Old Toolbox"; EQUIPPED[3] = 4500; SLOTS[3] = 16; AetherPack_Layout(); Fire()')
L.execute('B = BTN(0, 16); POPUP = nil; B.OnClick(B, "RightButton"); Fire()')
check(L.eval('POPUP and POPUP.data.target') == 5, "a soul bag: offered the reagent slot (reagent bag in it)")
L.execute('OUT = {}; StaticPopupDialogs.AETHERPACK_SWAP_BAG.OnAccept(nil, POPUP.data); Fire()')
check(L.eval('NAMES[5]') == "Small Soul Pouch" and L.eval('SLOTS[5]') == 14, "Replace: the pouch is in the reagent slot")
bp = items(0) + items(2) + items(4)
check("Copper Ore" in bp and "Linen Cloth" in bp and "Linen Reagent Bag" in bp, "...the reagents and the old reagent bag are in your other bags")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
