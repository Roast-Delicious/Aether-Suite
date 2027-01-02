from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
CreateFont = CreateFont or function(n) local f = setmetatable({}, {__index=function() return function() end end}); if n then _G[n] = f end; return f end
local M = {}
M.__index = function(t,k) return M[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function New() return setmetatable({scripts={}, shown=false}, M) end
function M.SetScript(s,k,f) s.scripts[k]=f end
function M.HookScript(s,k,f) local o=s.scripts[k]; s.scripts[k]=function(...) if o then o(...) end f(...) end end
function M.Show(s) s.shown=true; end
function M.Hide(s) local was=s.shown; s.shown=false; if was and s.scripts.OnHide then s.scripts.OnHide(s) end end
function M.IsShown(s) return s.shown end
function M.SetText(s,t) s.text=t end
function M.SetTextColor(s,r,g,b) s.color={r,g,b} end
function M.GetStringHeight() return 12 end
function M.CreateFontString() return New() end
function M.GetOwner(s) return s.owner end
function M.GetRight() return 500 end
FRAMES = {}
CreateFrame = function() local f = New(); FRAMES[#FRAMES+1]=f; return f end
UIParent = New(); function UIParent:GetRight() return 1920 end
GameTooltip = New()
function GameTooltip:SetBagItem(bag, slot) end
function GameTooltip:SetInventoryItem() end
hooksecurefunc = function(obj, name, fn) local o=obj[name]; obj[name]=function(...) local r={o(...)}; fn(...); return table.unpack(r) end end
TIMERS = {}
C_Timer = { NewTimer = function(t, fn) local h = {fn=fn, t=t}; function h:Cancel() self.cancelled=true end; TIMERS[#TIMERS+1]=h; return h end }
function RunTimers() for _,h in ipairs(TIMERS) do if not h.cancelled and not h.done then h.done=true; h.fn() end end end
SlashCmdList = {}
UnitName = function() return "Tester" end; GetRealmName = function() return "Forever" end
strsplit = function(sep, str) local o={} for p in string.gmatch(str,"([^"..sep.."]+)") do o[#o+1]=p end return table.unpack(o) end
strlower, strtrim = string.lower, function(s) return (s:gsub("^%s+",""):gsub("%s+$","")) end
geterrorhandler = function() return function(e) print("ERROR", e) end end
GetItemQualityColor = function() return 1,1,1 end
GetCoinTextureString = function(c) return string.format("%dg %ds %dc", c//10000, (c//100)%100, c%100) end
SpellName = nil
C_Spell = { GetSpellName = function(id) return "Recipe#"..id end }
ITEMS = {
  [5000] = { name="Gnoll Paw", class=12, price=0 },
  [5001] = { name="Raptor Hide", class=12, price=0 },
  [2318] = { name="Light Leather", class=7, price=15 },
  [1307] = { name="Gold Pickup Schedule", class=12, price=0 },
}
C_Item = {
  GetItemInfo = function(id) id = tonumber(id) or tonumber(tostring(id):match("item:(%d+)")) or id; local it = ITEMS[id]; return it.name, nil, 1, nil,nil,nil,nil,nil,nil,nil, it.price end,
  GetItemInfoInstant = function(id) return id,nil,nil,nil,nil, ITEMS[id].class end,
  GetItemCount = function(id, bank) return bank and 12 or 8 end,
}
BAG = {}
C_Container = { GetContainerItemInfo = function(bag, slot) return BAG[bag..":"..slot] end }
LOG = {}
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG end,
  GetInfo = function(i) return LOG[i] end,
  GetQuestObjectives = function(id) for _,q in ipairs(LOG) do if q.questID==id then return q.obj end end end,
  IsQuestFlaggedCompleted = function(id) return id == 123 end,
}
GetProfessions = function() return 1 end
GetProfessionInfo = function(i) return "Leatherworking", nil, 60 end
''')
L.execute(open('/home/claude/brand/AetherItemID/AetherItemID_Data.lua').read())
L.execute('AetherItemID_QuestNeeds[5000] = {768}; AetherItemID_QuestNeeds[5001] = {9999}; AetherItemID_QuestNames[9999]="Raptor Thieves"')
L.execute('AetherLensCharDB = { enabled = true, delay = 1.5, known = { ["Tester-Forever"] = { ["Recipe#2160"] = true } } }')
L.execute(open('/home/claude/brand/AetherItemID/AetherItemID.lua').read() + "\nTEST_Describe = Describe", "AetherItemID")
L.execute('''
for _,f in ipairs(FRAMES) do if f.scripts.OnEvent then EV=f end end
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherItemID")
function Window() return AetherLensFrame end
function Lines()
  local w = FRAMES[1]  -- the window is the first frame created
  if not w.shown then return "(window hidden)" end
  local out = {}
  for i = 1, 40 do
    local ok = true
  end
  return nil
end
''')
def describe(item, count, bound):
    lines = L.eval(f'TEST_Describe({item}, {count}, nil, {bound})')
    out=[]
    for i in range(1, len(lines)+1):
        t, c, ind = lines[i][1], lines[i][2], (lines[i][3] or 0)
        col = {(1,0.25,0.25):"RED",(1,0.55,0.1):"ORANGE",(0.35,1,0.35):"GREEN",(1,0.82,0):"GOLD",(0.6,0.6,0.6):"GRAY",(1,1,0.35):"YELLOW"}.get((c[1],c[2],c[3]),"")
        out.append("   "+"  "*ind + t + (f"   [{col}]" if col else ""))
    return "\n".join(out)
print("1) Quest item, quest not in log:"); print(describe(5000, 3, "true"))
L.execute('LOG = { {questID=9999, title="Raptor Thieves", obj={ {text="Raptor Hide: 4/10", finished=false} } } }')
print("2) Quest item, quest in log:"); print(describe(5001, 4, "true"))
L.execute('LOG = {}')
print("3) Light Leather, you're a leatherworker:"); print(describe(2318, 20, "false"))
print("4) Item that starts a quest you've done:"); print(describe(1307, 1, "true"))
# hover flow
L.execute('''
BAG["0:1"] = { itemID = 2318, stackCount = 20, isBound = false }
GameTooltip.owner = "slot1"; GameTooltip:Show()
GameTooltip:SetBagItem(0, 1); GameTooltip:SetBagItem(0, 1); GameTooltip:SetBagItem(0, 1)
''')
print("hover: timers started =", L.eval('#TIMERS'), "(expect 1 despite 3 refreshes); window shown before 1s:", L.eval('FRAMES[1].shown'))
L.execute('RunTimers()'); print("after 1s: window shown:", L.eval('FRAMES[1].shown'))
L.execute('GameTooltip:Hide()'); print("tooltip hidden: window shown:", L.eval('FRAMES[1].shown'))
L.execute('GameTooltip:Show(); GameTooltip:SetBagItem(0, 1); GameTooltip:Hide(); RunTimers()'); print("moved away before 1s: window shown:", L.eval('FRAMES[1].shown'))
# Dec 15 (user: a loot window reagent showed no recipes): any item tooltip,
# not only bags and bank, opens the details (older tooltips: OnTooltipSetItem)
L.execute('''
TIMERS = {}; FRAMES[1]:Hide()
GameTooltip.owner = "lootrow1"; GameTooltip:Show()
function GameTooltip:GetItem() return "Light Leather", "|cffffffff|Hitem:2318::::::::7:::::|h[Light Leather]|h|r" end
GameTooltip.scripts.OnTooltipSetItem(GameTooltip); GameTooltip.scripts.OnTooltipSetItem(GameTooltip)
''')
n = L.eval('#TIMERS')
L.execute('RunTimers()')
shown = L.eval('FRAMES[1].shown')
print(("ok   " if n == 1 and shown else "FAIL ") + "loot window item: details open (timers %s, shown %s)" % (n, shown))
L.execute('GameTooltip:Hide()')
L.execute('''
C_TradeSkillUI = {
  GetBaseProfessionInfo = function() return { professionName = "Leatherworking" } end,
  GetAllRecipeIDs = function() return {1, 2} end,
  GetRecipeInfo = function(id) return ({ {name="Recipe#2163", learned=true}, {name="Forever-only Hide Bag", learned=true} })[id] end,
  GetRecipeSchematic = function(id) return { reagentSlotSchematics = { { reagents = { {itemID = 2318} } } } } end,
}
EV.scripts.OnEvent(EV, "TRADE_SKILL_SHOW")
''')
print("5) After opening the Leatherworking window:"); print(describe(2318, 20, "false"))

# Jan 1 clip: Linen Cloth listed bandages under Cooking. The game said "Cooking" while it still listed First Aid's recipes.
L.execute("""
C_TradeSkillUI.GetBaseProfessionInfo = function() return { professionName = "Cooking" } end
C_TradeSkillUI.GetAllRecipeIDs = function() return {3275, 3276, 99001, 99002} end
C_TradeSkillUI.GetRecipeInfo = function(id) return { name = id > 99000 and "Forever "..id or "Recipe#"..id, learned = true } end
C_TradeSkillUI.GetRecipeSchematic = function() return { reagentSlotSchematics = { { reagents = { {itemID = 2589} } } } } end
C_TradeSkillUI.GetProfessionInfoByRecipeID = function(id) if id == 99002 then return { professionName = "Forever Tailoring", parentProfessionName = "Tailoring" } end end
EV.scripts.OnEvent(EV, "TRADE_SKILL_LIST_UPDATE")""")
got = tuple(L.eval('AetherItemIDDB.learned[2589]["%s"]' % n) for n in ("Recipe#3275", "Recipe#3276", "Forever 99001", "Forever 99002"))
print(("ok   " if got == ("First Aid", "First Aid", "First Aid", "Tailoring") else "FAIL ") + "recipes go by their own profession, not the tab the game names: %s" % (got,))
L.execute('C_TradeSkillUI.GetProfessionInfoByRecipeID = nil; C_TradeSkillUI.GetAllRecipeIDs = function() return {99003} end; EV.scripts.OnEvent(EV, "TRADE_SKILL_LIST_UPDATE")')
got = L.eval('AetherItemIDDB.learned[2589]["Forever 99003"]'); print(("ok   " if got == "Cooking" else "FAIL ") + "nothing else known: the open window's name (%s)" % got)
L.execute("""KEEP = { Tester = { ["Linen Bandage"] = true } }; AetherItemIDCharDB = nil; AetherItemIDDB = { known = KEEP, learned = { [2589] = { ["Linen Bandage"] = "Cooking" } } }
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherItemID")""")
print(("ok   " if L.eval('next(AetherItemIDDB.learned) == nil and AetherItemIDDB.known == KEEP') else "FAIL ") + "the old list starts over once, known recipes stay")
L.execute('AetherItemIDDB.learned[1] = {}; EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherItemID")'); print(("ok   " if L.eval('AetherItemIDDB.learned[1] ~= nil') else "FAIL ") + "...only once")
print("migrated delay:", L.eval('AetherItemIDDB.delay'), " old table cleared:", L.eval('AetherLensCharDB') is None, " commands:", L.eval('SLASH_AETHERITEMID1'), L.eval('SLASH_AETHERITEMID2'), L.eval('SLASH_AETHERITEMID3'))
L.execute('OUT={}; print=function(s) OUT[#OUT+1]=s end; SlashCmdList.AETHERITEMID("")')
print(L.eval('table.concat(OUT, "\\n")'))
