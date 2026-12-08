# AetherPack 1.8.0 (user, Dec 8 04:16-04:17): a "Recipes & books" section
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
}
C_TooltipInfo = { GetBagItem = function(b, s)
  local info = C_Container.GetContainerItemInfo(b, s); if not info then return nil end
  local lines = {}
  for _, l in ipairs(TIPS[info.itemID] or {}) do lines[#lines+1] = { leftText = l[1], leftColor = { r = l[2], g = l[3], b = l[4] } } end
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
L.execute('SetItemButtonTexture = function(b, i) b.tex = i; if type(b.icon) ~= "table" then b.icon = { SetAlpha = function(self, a) self.alpha = a end } end end')
L.execute('ToggleAllBags(); Fire()')
secs = sections()
names = [t.split(" (")[0].split("  ")[0] for t in secs]
check(any(t.startswith("Recipes & books") for t in secs), "a Recipes & books section (%s)" % secs)
ti = [i for i, t in enumerate(secs) if t.startswith("Trade goods")]
ri = [i for i, t in enumerate(secs) if t.startswith("Recipes & books")]
check(ti and ri and ri[0] > ti[0], "...right after Trade goods")
state = lambda b, s: L.eval('AetherPack_RecipeState(%d, %d)' % (b, s))
check(state(2, 2) == "known", "Murloc Fin Soup: already known")
check(state(0, 9) == "125", "Red Linen Robe: needs Tailoring 125")
check(state(0, 10) is None, "Grimoire (needs a level, not a skill): ready, no mark")
check(L.eval('AetherPackItem3_2.aetherKnown.shown') is True and L.eval('AetherPackItem3_2.aetherSkill.shown') is False, "known: gray check")
check(abs(L.eval('AetherPackItem3_2.icon.alpha') - 0.45) < 1e-6, "...and the icon dimmed")
check(L.eval('AetherPackItem1_9.aetherSkill.text') == "125" and L.eval('AetherPackItem1_9.aetherSkill.shown') is True and L.eval('AetherPackItem1_9.aetherKnown.shown') is False, "needs skill: red 125, no check")
check(L.eval('AetherPackItem1_10.aetherKnown') is None, "ready to learn: nothing added")
# learn the robe: marks follow
L.execute('TIPS[2598] = { {"Pattern: Red Linen Robe",1,1,1}, {"Already known",1,0.13,0.13} }; EV.OnEvent(EV, "NEW_RECIPE_LEARNED"); Fire()')
check(L.eval('AetherPackItem1_9.aetherKnown.shown') is True and L.eval('AetherPackItem1_9.aetherSkill.shown') is False, "after learning it: check, no skill note")
# a known recipe that turns into something else in the slot: marks cleared
L.execute('for i, it in ipairs(ITEMS[2]) do if it[1] == 2 then table.remove(ITEMS[2], i) end end; EV.OnEvent(EV, "BAG_UPDATE_DELAYED"); Fire()')
check(L.eval('AetherPackItem3_2.shown') is False, "slot emptied: its button (check and all) is put away")
L.execute('UB = nil; for _, f in ipairs(FR) do if f == AetherPackItem3_2 then UB = f end end')
L.execute('SlashCmdList.AETHERPACK(""); SlashCmdList.AETHERPACK(""); Fire()')
# shown again as an empty slot (Free slots unfolded): no stale marks
L.execute('AetherPackDB.collapsed = AetherPackDB.collapsed or {}; AetherPackDB.collapsed.empty = false; AetherPack_Layout(); Fire()')
if L.eval('AetherPackItem3_2.shown'):
    check(L.eval('AetherPackItem3_2.aetherKnown.shown') is False and abs(L.eval('AetherPackItem3_2.icon.alpha') - 1) < 1e-6, "as an empty slot: no check, icon not dimmed")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
