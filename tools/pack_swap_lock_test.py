# AetherPack 1.7.0 (user, Dec 7 18:01-18:03): (1) swap a bag that still
# holds things in one drop: its items move to free slots in your other bags,
# then the new bag goes in; (2) Alt-click locks an item so it can't be sold
# (padlock badge, a guard over it at a vendor, Sell junk skips it).
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true; local f=rawget(s,"OnShow"); if f then f(s) end end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="SetShown" then return function(s,v) s.shown=v and true or false end end
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetText" then return function(s) return s.text end end
  if k=="SetID" then return function(s,v) s.id=v end end
  if k=="GetID" then return function(s) return s.id end end
  if k=="SetAlpha" then return function(s,a) s.alpha=a end end
  if k=="SetPoint" then return function(s,a,b,c,x,y) s.pos={x,y} end end
  if k=="SetSize" then return function(s,w,h) s.w=w; s.h=h end end
  if k=="SetWidth" then return function(s,w) s.w=w end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if k=="SetTextColor" then return function(s,r,g,b) s.color={r,g,b} end end
  if k=="CreateAnimationGroup" or k=="CreateAnimation" then return function() local g=Obj(); g.Play=function(s) s.playing=true end; g.Stop=function(s) s.playing=false end; g.IsPlaying=function(s) return s.playing end; return g end end
  if k=="SetScript" then return function(s,n,f) s[n]=f end end
  if k=="HookScript" then return function(s,n,f) local o=rawget(s,n); s[n]=function(...) if o then o(...) end f(...) end end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
FR={}; CreateFrame=function(kind, name, parent, tmpl) local o=Obj(); o.kind=kind; o.tmpl=tmpl; o.parent=parent; FR[#FR+1]=o; if name then _G[name]=o end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert; GameTooltip=Obj(); SlashCmdList={}
TIMERS={}; C_Timer={After=function(t,fn) TIMERS[#TIMERS+1]=fn end}
function Fire() for _=1,40 do local t=TIMERS; TIMERS={}; if #t==0 then break end for _,f in ipairs(t) do f() end end end
COMBAT=false; InCombatLockdown=function() return COMBAT end
strlower=string.lower; strtrim=function(s) return (s:gsub("^%s+",""):gsub("%s+$","")) end
CopyTable=function(t) local o={} for k,v in pairs(t) do o[k]=v end return o end
GetMoney=function() return MONEY or 123456 end; NOW=0; GetTime=function() return NOW end
CLASS='HUNTER'; UnitClass=function() return 'Hunter', CLASS end
MainMenuBarBackpackButton=Obj(); FormatLargeNumber=function(n) return tostring(n) end
GetCoinTextureString=function(c) return c.."c" end
SetItemButtonTexture=function(b,t) b.icon=t end; SetItemButtonCount=function(b,c) b.count=c end
SetItemButtonDesaturated=function() end; SetItemButtonQuality=function(b,q) b.q=q end
hooksecurefunc=function(name, fn) local o=_G[name]; _G[name]=function(...) local r=o(...); fn(...); return r end end
ToggleAllBags=function() ContainerFrameCombinedBags:Show() end; ContainerFrameCombinedBags=Obj(); OpenAllBags=function() end; CloseAllBags=function() end; ToggleBackpack=function() end; ToggleBag=function() end; OpenBackpack=function() end; CloseBackpack=function() end
-- bags: 0 backpack 16 slots, 1 = quiver 12 slots, 2 = 10 slots
ITEMS = {
  [0]={ {1,"Roasted Quail",0,1,4604,5}, {2,"Heavy Leather",7,1,4234,8}, {3,"Ragged Wolf Tail",15,0,1,1,30}, {4,"Cutthroat's Hat",4,2,8888,1},
        {5,"Bloodscalp Tusk",12,1,1524,4}, {6,"Hearthstone",15,1,6948,1}, {7,"Broken Fang",15,0,2,3,10}, {8,"Ornate Bow",2,3,9999,1} },
  [1]={ {1,"Jagged Arrow",6,1,3030,200}, {2,"Jagged Arrow",6,1,3030,200} },
  [2]={ {1,"Healing Potion",0,1,929,3}, {2,"Recipe: Murloc Fin Soup",9,1,3681,1} },
}
SLOTS={[0]=16,[1]=12,[2]=10,[3]=0,[4]=0}
local function find(bag,slot) for _,it in ipairs(ITEMS[bag] or {}) do if it[1]==slot then return it end end end
C_Container={
  GetContainerNumSlots=function(b) return SLOTS[b] or 0 end,
  GetContainerNumFreeSlots=function(b) local n=0; return n, b==1 and 1 or 0 end,
  GetContainerItemInfo=function(b,s) local it=find(b,s); if not it then return nil end
     return {iconFileID=100+it[5], stackCount=it[6], quality=it[4], hyperlink="|cff|Hitem:"..it[5].."|h["..it[2].."]|h|r", itemID=it[5]} end,
  GetContainerItemQuestInfo=function(b,s) return {isQuestItem=false} end,
  UseContainerItem=function(b,s) SOLD=SOLD or {}; SOLD[#SOLD+1]=find(b,s)[2]; for i,it in ipairs(ITEMS[b]) do if it[1]==s then table.remove(ITEMS[b],i) end end end,
}
local CLS={} for _,list in pairs(ITEMS) do for _,it in ipairs(list) do CLS[it[5]]=it[3] end end
C_Item={GetItemInfoInstant=function(id) return id,nil,nil,nil,nil,CLS[id],0 end,
        GetItemInfo=function(link) local id=tonumber(link:match("item:(%d+)")); local p=0; for _,list in pairs(ITEMS) do for _,it in ipairs(list) do if it[5]==id then p=it[7] or 0 end end end; return nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,p end}
''')
L.execute(r"""
-- bag items: 4500 Traveler's Backpack (16 slots), 5571 Small Black Pouch (10)
NAMES = { [1] = "Light Quiver", [2] = "Small Black Pouch" }
BAGITEM = { [4500] = { 16, "Traveler's Backpack" }, [5571] = { 10, "Small Black Pouch" } }
table.insert(ITEMS[0], {9, "Traveler's Backpack", 1, 1, 4500, 1})
CLASS1 = { [4500] = 1, [5571] = 1 }
local oldInstant = C_Item.GetItemInfoInstant
C_Item.GetItemInfoInstant = function(id) if CLASS1[id] then return id, nil, nil, nil, nil, 1, 0 end return oldInstant(id) end
C_Item.GetItemFamily = function(id) return id == 3030 and 1 or 0 end
local function find(bag, slot) for i, it in ipairs(ITEMS[bag] or {}) do if it[1] == slot then return it, i end end end
LOCKED = {}
C_Container.GetContainerItemInfo = function(b, s) local it = find(b, s); if not it then return nil end
   return { iconFileID = 100 + it[5], stackCount = it[6], quality = it[4], isLocked = LOCKED[b .. ":" .. s] or false,
            hyperlink = "|cff|Hitem:" .. it[5] .. "|h[" .. it[2] .. "]|h|r", itemID = it[5] } end
C_Container.GetContainerNumFreeSlots = function(b) local n = SLOTS[b] or 0; for _ in ipairs(ITEMS[b] or {}) do n = n - 1 end; return n, b == 1 and 1 or 0 end
C_Container.GetBagName = function(b) return NAMES[b] end
C_Container.ContainerIDToInventoryID = function(b) return 19 + b end
CURSOR = nil
CursorHasItem = function() return CURSOR ~= nil end
GetCursorInfo = function() if CURSOR then local it = find(CURSOR[1], CURSOR[2]); return "item", it[5] end end
ClearCursor = function() if CURSOR then LOCKED[CURSOR[1] .. ":" .. CURSOR[2]] = nil end; CURSOR = nil end
MOVES = 0
C_Container.PickupContainerItem = function(b, s)
  if not CURSOR then
    if find(b, s) then CURSOR = { b, s }; LOCKED[b .. ":" .. s] = true end
    return
  end
  local it, i = find(CURSOR[1], CURSOR[2])
  if find(b, s) then return end                      -- (tests only drop on empty slots)
  table.remove(ITEMS[CURSOR[1]], i); it[1] = s; ITEMS[b] = ITEMS[b] or {}; table.insert(ITEMS[b], it)
  LOCKED[CURSOR[1] .. ":" .. CURSOR[2]] = nil; CURSOR = nil; MOVES = MOVES + 1
end
PutItemInBag = function(inv)
  local bag = inv - 19
  if #(ITEMS[bag] or {}) > 0 then return end         -- the game refuses: cursor keeps the bag
  local it, i = find(CURSOR[1], CURSOR[2])
  local bi = BAGITEM[it[5]]
  local oldID = EQUIPPED[bag]
  -- the old bag goes where the new one was
  it[5], it[2] = oldID, BAGITEM[oldID][2]
  LOCKED[CURSOR[1] .. ":" .. CURSOR[2]] = nil; CURSOR = nil
  SLOTS[bag] = bi[1]; NAMES[bag] = bi[2]; EQUIPPED[bag] = BAGITEM_ID[bi[2]]
end
EQUIPPED = { [2] = 5571 }
BAGITEM_ID = { ["Traveler's Backpack"] = 4500, ["Small Black Pouch"] = 5571 }
ERRS = {}; UIErrorsFrame = { AddMessage = function(_, m) ERRS[#ERRS + 1] = m end }
ALT = false; IsAltKeyDown = function() return ALT end; IsShiftKeyDown = function() return false end; IsControlKeyDown = function() return false end
""")
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); OUT={}')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
def items(bag): return sorted(it[2] for it in L.eval('ITEMS[%d]' % bag).values())
def last(): o = L.eval('OUT'); return o[len(o)] if len(o) else None

# --- the bag isn't empty: not enough room first
L.execute('SAVED = ITEMS[0]; ITEMS[0] = {}; for s = 1, 15 do table.insert(ITEMS[0], {s, "Rock "..s, 15, 1, 7000 + s, 1}) end; table.insert(ITEMS[0], {16, "Traveler\'s Backpack", 1, 1, 4500, 1})')
L.execute('C_Container.PickupContainerItem(0, 16); R = AetherPack_SwapInto(2)')
check(L.eval('R') is True and "Need 2 more free slots" in (last() or ""), "no room: says how many slots are missing (%s)" % last())
check(L.eval('CURSOR ~= nil') and items(2) == ["Healing Potion", "Recipe: Murloc Fin Soup"], "...nothing moved, the bag stays on your cursor")
L.execute('ClearCursor(); ITEMS[0] = SAVED')

# --- in combat
L.execute('C_Container.PickupContainerItem(0, 9); COMBAT = true; R = AetherPack_SwapInto(2); COMBAT = false; ClearCursor()')
check(L.eval('R') is True and "combat" in (last() or ""), "in combat: refused with a message")

# --- the swap
L.execute('OUT = {}; C_Container.PickupContainerItem(0, 9); R = AetherPack_SwapInto(2); Fire()')
check(L.eval('R') is True, "a bag dropped on a bag with things in it: swap started")
check(items(2) == [] and L.eval('SLOTS[2]') == 16 and L.eval('NAMES[2]') == "Traveler's Backpack", "the new bag is in (16 slots)")
bp = items(0)
check("Healing Potion" in bp and "Recipe: Murloc Fin Soup" in bp, "the old bag's things are in the backpack")
check("Small Black Pouch" in bp, "the old bag landed in your bags")
check(items(1) == ["Jagged Arrow", "Jagged Arrow"], "the quiver got nothing but arrows")
check(L.eval('CURSOR == nil') and "Swapped Small Black Pouch for Traveler's Backpack" in (last() or ""), "chat: %s" % last())
# an empty bag: the game swaps it itself
L.execute('ITEMS[3] = {}; SLOTS[3] = 6; table.insert(ITEMS[0], {16, "Traveler\'s Backpack", 1, 1, 4500, 1}); C_Container.PickupContainerItem(0, 16); R = AetherPack_SwapInto(3); ClearCursor()')
check(L.eval('R') is False, "an empty bag: left to the game")
L.execute('R = AetherPack_SwapInto(2)')
check(L.eval('R') is False, "nothing on the cursor: nothing happens")

# --- locks
L.execute('ToggleAllBags(); Fire()')
L.execute('B = AetherPackItem1_6; ALT = true; B.OnClick(B, "LeftButton"); ALT = false; Fire()')
check(L.eval('AetherPackDB.locked[6948]') is True, "Alt-click locks (Hearthstone)")
check(L.eval('B.aetherLock and B.aetherLock.shown') is True, "...the padlock shows")
check(L.eval('B.aetherGuard.shown') is False, "...no guard away from a vendor")
L.execute('T = AetherPackItem1_3; ALT = true; T.OnClick(T, "LeftButton"); ALT = false')
check(L.eval('AetherPackDB.locked[1]') is True, "lock a gray item (Ragged Wolf Tail)")
L.execute('EV.OnEvent(EV, "MERCHANT_SHOW"); Fire()')
check(L.eval('B.aetherGuard.shown') is True, "at a vendor: the guard covers the locked item")
L.execute('ERRS = {}; B.aetherGuard.OnClick(B.aetherGuard, "RightButton")')
check(L.eval('ERRS[1]') == "Hearthstone is locked. Alt-click it to unlock.", "right-click at a vendor: not sold, says it's locked")
L.execute('SOLD = {}; AetherPackFrame.sell.OnClick(AetherPackFrame.sell); Fire()')
sold = list(L.eval('SOLD').values())
check(sold == ["Broken Fang"], "Sell junk skips the locked gray item (sold %s)" % sold)
L.execute('EV.OnEvent(EV, "MERCHANT_CLOSED"); Fire()')
check(L.eval('B.aetherGuard.shown') is False, "vendor closed: guard gone")
L.execute('ALT = true; B.OnClick(B, "LeftButton"); ALT = false; Fire()')
check(L.eval('AetherPackDB.locked[6948]') is None and L.eval('B.aetherLock.shown') is False, "Alt-click again unlocks")
L.execute('OUT = {}; SlashCmdList.AETHERPACK("locks")')
check("Ragged Wolf Tail" in (last() or "") or "item 1" in (last() or ""), "/pack locks lists them: %s" % last())
L.execute('SlashCmdList.AETHERPACK("lock off")')
check(L.eval('AetherPack_IsLocked(1)') is False, "switched off: nothing counts as locked")
L.execute('SlashCmdList.AETHERPACK("lock on"); SlashCmdList.AETHERPACK("unlockall")')
check(L.eval('next(AetherPackDB.locked)') is None, "/pack unlockall")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
