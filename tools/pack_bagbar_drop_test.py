# AetherPack 1.10.2 (user, Dec 8 14:03, video): dragging a bag onto a bag on
# the bag bar that still holds things did nothing. The game refuses that
# drop and puts the new bag straight back in your bags, so by the time our
# hooks ran the cursor was empty. Now the bag you were holding as you
# reached the slot is remembered and picked up again for the swap.
import sys
src = open('pack_swap_lock_test.py').read()
pre, post = src.split("L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())")
exec(pre)
L.execute(r'''
for i = 0, 3 do CreateFrame("Button", "CharacterBag" .. i .. "Slot") end
-- the game: a bag can't go into a slot whose bag holds things; the new bag
-- snaps back into your bags (cursor cleared), with no message
local realPut = PutItemInBag
PutItemInBag = function(inv)
  local bag = inv - 19
  if #(ITEMS[bag] or {}) > 0 then ClearCursor(); return end
  return realPut(inv)
end
''')
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); OUT={}')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def items(bag): return sorted(it[2] for it in L.eval('ITEMS[%d]' % bag).values())
def last(): o = L.eval('OUT'); return o[len(o)] if len(o) else None
S = 'CharacterBag1Slot'   # bag 2 (Small Black Pouch, a potion and a recipe in it)
check(L.eval('rawget(%s, "PostClick") ~= nil and rawget(%s, "OnReceiveDrag") ~= nil and rawget(%s, "OnEnter") ~= nil' % (S, S, S)), "hooks on the bag bar slot")
# click-drop: pick up the backpack, point at the slot, click
L.execute('OUT = {}; C_Container.PickupContainerItem(0, 9); %s.OnEnter(%s); %s.PreClick(%s, "LeftButton"); PutItemInBag(21); %s.PostClick(%s, "LeftButton"); Fire()' % ((S,) * 6))
check(L.eval('NAMES[2]') == "Traveler's Backpack" and L.eval('SLOTS[2]') == 16, "click-drop: the game bounced it, we swapped anyway (bag 2 is the Traveler's Backpack)")
bp = items(0)
check("Healing Potion" in bp and "Recipe: Murloc Fin Soup" in bp and "Small Black Pouch" in bp, "...the old bag and its things are in your bags")
check("Swapped Small Black Pouch" in (last() or ""), "...chat says so (%s)" % last())
check(L.eval('CURSOR == nil'), "...nothing left on the cursor")
# drag-release on a slot, after swapping back: the Small Black Pouch onto the backpack's slot
L.execute('table.insert(ITEMS[2], {1, "Linen Cloth", 7, 1, 2589, 5})')
L.execute('local s; for _, it in ipairs(ITEMS[0]) do if it[2] == "Small Black Pouch" then s = it[1] end end; PSLOT = s')
L.execute('OUT = {}; C_Container.PickupContainerItem(0, PSLOT); %s.OnEnter(%s); PutItemInBag(21); %s.OnReceiveDrag(%s); Fire()' % ((S,) * 4))
check(L.eval('NAMES[2]') == "Small Black Pouch" and "Linen Cloth" in items(0), "drag-release: bounced, swapped anyway")
# no bag held: a plain click does nothing to the bags
L.execute('OUT = {}; N0 = #ITEMS[0]; %s.OnEnter(%s); %s.PreClick(%s, "LeftButton"); %s.PostClick(%s, "LeftButton"); Fire()' % ((S,) * 6))
check(L.eval('#ITEMS[0] == N0') and L.eval('NAMES[2]') == "Small Black Pouch", "a plain click (nothing held): no swap")
# held something that isn't a bag: nothing
L.execute('OUT = {}; C_Container.PickupContainerItem(0, 1); %s.OnEnter(%s); ClearCursor(); %s.PostClick(%s, "LeftButton"); Fire()' % ((S,) * 4))
check(L.eval('NAMES[2]') == "Small Black Pouch", "holding food, not a bag: no swap")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
