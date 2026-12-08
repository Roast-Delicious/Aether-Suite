# (harness from pack_recipes_test) AetherPack 1.8.0 (user, Dec 8 04:16-04:17): a "Recipes & books" section
# (recipes were mixed in with Trade goods), with marks read from each
# item's tooltip: already known -> gray check + dimmed icon; needs more
# skill -> the skill in small red ("125"); ready to learn -> as usual.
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
        {5,"Bloodscalp Tusk",12,1,1524,4}, {6,"Hearthstone",15,1,6948,1}, {7,"Broken Fang",15,0,2,3,10}, {8,"Ornate Bow",2,3,9999,1},
        {9,"Pattern: Red Linen Robe",9,1,2598,1}, {10,"Grimoire of Sacrifice",9,1,9214,1} },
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
ITEM_SPELL_KNOWN = "Already known"
TIPS = {
  [3681] = { {"Recipe: Murloc Fin Soup", 1,1,1}, {"Already known", 1,0.13,0.13}, {"Requires Cooking (90)", 1,1,1} },
  [2598] = { {"Pattern: Red Linen Robe", 1,1,1}, {"Requires Tailoring (125)", 1,0.13,0.13} },
  [9214] = { {"Grimoire of Sacrifice", 1,1,1}, {"Requires Level 16", 1,1,1} },
  [8888] = { {"Cutthroat's Hat", 1,1,1}, {"Soulbound", 1,1,1}, {"Head", 1,1,1, "Leather", 1,1,1} },
  [9999] = { {"Ornate Bow", 1,1,1}, {"Ranged", 1,1,1, "Bow", 1,0.13,0.13}, {"Requires Level 25", 1,0.13,0.13} },
  [6948] = { {"Hearthstone", 1,1,1}, {"Soulbound", 1,1,1} },
}
C_TooltipInfo = { GetBagItem = function(b, s)
  local info = C_Container.GetContainerItemInfo(b, s); if not info then return nil end
  local lines = {}
  for _, l in ipairs(TIPS[info.itemID] or {}) do lines[#lines+1] = { leftText = l[1], leftColor = { r = l[2], g = l[3], b = l[4] },
      rightText = l[5], rightColor = l[5] and { r = l[6], g = l[7], b = l[8] } or nil } end
  return { lines = lines }
end }
""")
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN")')
def sections():
    L.execute("""RES={} for _,f in ipairs(FR) do local t = rawget(f,"text"); t = type(t)=="table" and t.text or nil; if f.kind=="Button" and t and f.shown and f.parent==AetherPackFrame then RES[#RES+1]=t end end""")
    return [t.replace("|cff9d9d9d","").replace("|r","").replace("|cff4da6ff","") for t in L.eval('RES').values()]
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
L.execute('SetItemButtonTexture = function(b, i) b.tex = i; if type(b.icon) ~= "table" then b.icon = { SetAlpha = function(self, a) self.alpha = a end, SetVertexColor = function(self, r, g, bb) self.vc = { r, g, bb } end } end end')
L.execute('IsAltKeyDown = function() return ALT end; IsShiftKeyDown = function() return false end; IsControlKeyDown = function() return false end; ALT = false')
L.execute('ToggleAllBags(); Fire()')
band = lambda n: L.eval('%s.aetherBand and %s.aetherBand[1].shown' % (n, n))
vc = lambda n: tuple(L.eval('%s.icon.vc' % n).values())
check(band('AetherPackItem1_4') is True, "soulbound hat: the B3 line")
check(L.eval('#AetherPackItem1_4.aetherBand') == 8, "gap + blue line, four sides each")
check(L.eval('AetherPackItem1_4.aetherFrame[5][1].alpha') == 0, "the frame's faint inner line steps aside")
check(L.eval('AetherPackItem1_1.aetherFrame[5][1].alpha') in (None, 1), "...but not on an item that isn't bound")
check(band('AetherPackItem1_6') is True, "soulbound Hearthstone: navy band")
check(not band('AetherPackItem1_1'), "food (not bound): no band")
check(vc('AetherPackItem1_8') == (1, 0.35, 0.35), "bow you can't use (red Bow, red level): art tinted red")
check(vc('AetherPackItem1_4') == (1, 1, 1), "hat you can wear: not tinted")
check(vc('AetherPackItem3_2') == (1, 1, 1), "a known recipe (red 'Already known') isn't 'can't use'")
check(vc('AetherPackItem1_9') == (1, 1, 1), "a recipe needing more skill: the red number, not the tint")
L.execute('B = AetherPackItem1_6; ALT = true; B.OnClick(B, "LeftButton"); ALT = false; Fire()')
check(L.eval('B.aetherWash.shown') is True and L.eval('B.aetherBand[1].shown') is True, "locked Hearthstone: gold wash, band still there")
L.execute('ALT = true; B.OnClick(B, "LeftButton"); ALT = false; Fire()')
check(L.eval('B.aetherWash.shown') is False, "unlocked: wash gone")
# reach the level: the tint goes
L.execute('TIPS[9999] = { {"Ornate Bow",1,1,1}, {"Ranged",1,1,1,"Bow",1,1,1}, {"Requires Level 25",1,1,1} }; EV.OnEvent(EV, "PLAYER_LEVEL_UP"); Fire()')
check(vc('AetherPackItem1_8') == (1, 1, 1), "level up: the bow isn't red any more")
# switched off
L.execute('SlashCmdList.AETHERPACK("marks off"); Fire()')
check(not band('AetherPackItem1_4'), "/pack marks off: no band")
L.execute('SlashCmdList.AETHERPACK("marks on"); Fire()')
check(band('AetherPackItem1_4') is True, "/pack marks on: back")
# tooltips aren't read on every refresh
L.execute('N = 0; local g = C_TooltipInfo.GetBagItem; C_TooltipInfo.GetBagItem = function(...) N = N + 1; return g(...) end; EV.OnEvent(EV, "ITEM_LOCK_CHANGED"); Fire()')
check(L.eval('N') == 0, "a lock change refreshes without reading tooltips again")
# Dec 8 (option 1): what the marks mean, in the item's tooltip
L.execute("""
TT = { lines = {} }
function TT:GetOwner() return self.owner end
function TT:AddLine(t) self.lines[#self.lines + 1] = t end
function TT:Show() end
GameTooltip = TT
function HOVER(b) TT.owner = b; TT.lines = {}; TT.aetherBuild = (TT.aetherBuild or 0) + 1; AetherPack_TestAddMarkLines(TT) end
""")
def tip(n):
    L.execute('HOVER(%s)' % n)
    return [t for t in L.eval('TT.lines').values() if t != " "]
lines = tip('AetherPackItem1_4')
check(lines == ["|cff4da6ffBlue inner line:|r soulbound"], "soulbound hat: 'Blue inner line: soulbound' (%s)" % lines)
lines = tip('AetherPackItem1_1')
check(lines == [], "plain food: nothing added")
L.execute('ALT = true; AetherPackItem1_6.OnClick(AetherPackItem1_6, "LeftButton"); ALT = false; Fire()')
lines = tip('AetherPackItem1_6')
check(lines == ["|cff4da6ffBlue inner line:|r soulbound", "|cffffb000Gold padlock:|r locked, can't be sold. Alt-click to unlock."], "locked Hearthstone: band + padlock lines")
lines = tip('AetherPackItem1_9')
check(lines in (["|cffaab0bbGray check:|r you already know this"], ["|cffff5959Red number:|r the skill you need to learn it"]), "a recipe: its check or number explained (%s)" % lines)
L.execute('TIPS[9999] = { {"Ornate Bow",1,1,1}, {"Requires Level 99",1,0.13,0.13} }; EV.OnEvent(EV, "PLAYER_LEVEL_UP"); Fire()')
lines = tip('AetherPackItem1_8')
check(lines == ["|cffff5959Red tint:|r you can't use this yet"], "a bow you can't use: red tint explained")
L.execute('SlashCmdList.AETHERPACK("marktips off")')
check(tip('AetherPackItem1_4') == [], "/pack marktips off: no lines")
L.execute('SlashCmdList.AETHERPACK("marktips on")')
L.execute('TT.owner = UIParent or {}; TT.lines = {}; AetherPack_TestAddMarkLines(TT)')
check(len(L.eval('TT.lines')) == 0, "a tooltip not from AetherPack: left alone")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
