# AetherHub 1.36.0: the Start here page (user, Dec 8 08:39-08:50,
# mock/hub_start_here.py). A character's first Hub visit lands on it; it
# copies a setup, holds the most-changed settings, and links to every page.
# (harness from hub_pages_test) AetherHub Release C (Nov 25): the eight pages of layout B. Same mock as
# hub_debug_test. Builds every page (no errors), checks the main controls
# are there, that every new control sends the right slash command, the
# per-page Restore Defaults..., the footer buttons and the waypoint list.
import sys
src = open('ledger_full_test.py').read()
pre = src.split("for f in ['AetherHub/AetherHub.lua'")[0]
pre = pre.replace('L.execute(open("/mnt/user-data/uploads/54619117#1--SavedVariables/AetherLedger.lua").read().replace("AetherLedgerDB","JAY",1))',
                  'L.execute("JAY={characters={Jay={completed={},questLog={}}}}")')
exec(pre)
L.execute(r'''
hooksecurefunc = function(obj, name, fn)
  if type(obj) == "string" then fn = name; name = obj; obj = _G end
  local orig = obj[name]
  if not orig then return end
  obj[name] = function(...) local r = { orig(...) }; fn(...); return unpack(r) end
end
''')
L.execute(r'''
C_AddOns={IsAddOnLoaded=function(n) return n ~= "AetherChat" end, GetAddOnMetadata=function(n) return "9.9" end}
SENT={}
DEFAULT_CHAT_FRAME = { AddMessage = function() end }
for _,k in ipairs({"AETHERBARS","AETHERCHAT","AETHERITEMID","AETHERMARKS","AETHERPATHFINDER","AETHERSKINS","AETHERLEDGER","AETHERMETER",
                   "AETHERFRAMES","AETHERCOORDS","AETHERWAY","AETHERPACK"}) do
  SlashCmdList[k]=function(msg) SENT[#SENT+1]=k.." "..msg end
end
collectgarbage = function() end
UpdateAddOnMemoryUsage = function() end
GetAddOnMemoryUsage = function() return 100 end
UnitName = function() return "Jay" end; UnitLevel = function() return 36 end
date = function() return "2026-11-25 16:00" end
UISpecialFrames={}; tinsert=table.insert
EditModeManagerFrame={}; ShowUIPanel=function() end
GameTooltip=CreateFrame("Frame")
AetherFramesDB = { tot = true, aggroFade = true, hitNumbers = false }
AetherCoordsDB = { decimals = 1, waypoints = { { map = 1, x = 0.67, y = 0.582, note = "Cork Gizelton" }, { map = 2, x = 0.26, y = 0.42, note = "" } } }
C_Map = C_Map or {}; C_Map.GetMapInfo = function(id) return { name = ({ "Desolace", "Thousand Needles" })[id] or "?" } end
AetherMeterDB = { opacityInCombat = 0.7, opacityOutCombat = 0.25 }
AetherPackDB = { deposit = true, depositPulse = "item" }
AetherLedgerDB = {}
AetherSkinsDB = { windows = true, minimap = true }
-- every "More options" fold open, so all controls are built (fold tests: hub_fold_test.py)
AetherHubDB = { open = {} }
for _, k in ipairs({ "bars", "chat", "meter", "xp", "frames", "portraits", "framefade", "coords", "npcs",
    "suggest", "route", "special", "profs", "tracker", "marks", "details", "bags", "itemid", "minimap",
    "setups", "dev" }) do AetherHubDB.open[k] = true end
''')
L.execute('wipe = wipe or function(t) for k in pairs(t) do t[k] = nil end return t end')
L.execute(open('/home/claude/brand/AetherHub/AetherHub.lua').read().replace('local ADDON_NAME = ...', 'local ADDON_NAME = "AetherHub"')); L.execute(open('/home/claude/brand/AetherHub/AetherHub_Pages.lua').read())
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") then HUBEV=o end end; HUBEV.OnEvent(HUBEV,"ADDON_LOADED","AetherHub"); HUBEV.OnEvent(HUBEV,"PLAYER_LOGIN"); AetherHub_Toggle()')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute(r'''
function FIND(text) for _,o in ipairs(FR) do if rawget(o,"text")==text then return o end end end
function FINDALL(text) local n = 0 for _,o in ipairs(FR) do if rawget(o,"text")==text then n = n + 1 end end return n end
function CLICK(text, k) local b=FIND(text); if not b then return false end; SENT={}; local f=rawget(b,"OnClick"); f(b, k or "LeftButton"); return true end
function YES() local b = FIND(YES_TEXT or "Yes"); SENT={}; rawget(b,"OnClick")(b) end
function CHECKBOX(label) for _,o in ipairs(FR) do local l = rawget(o,"label"); if l and rawget(l,"text") == label then return o end end end
function TOGGLE(label) local cb = CHECKBOX(label); if not cb then return false end; SENT={}; cb:SetChecked(not cb:GetChecked()); rawget(cb,"OnClick")(cb); return true end
''')

texts = list(L.eval('ALLTEXT').values())
check("Start here" in texts and "First steps, copy a setup" in texts, "Start here tab with its sub-line")
check(L.eval('AetherHubDB.lastPage') == "Start", "a character that never opened the Hub lands on Start here")
for t in ["The settings most people change", "Where to find the rest", "Open Edit Mode", "Align Bars...", "Your bars:"]:
    check(t in texts, "Start: " + t)
for lab in ["Show the damage meter", "Your coordinates under the minimap", "Open AetherPack instead of Blizzard's bags"]:
    check(L.eval('CHECKBOX(%r) ~= nil' % lab), "Start: check '" + lab + "'")
check(any(isinstance(t, str) and t.startswith("Fade bars when you're not fighting") for t in texts), "Start: fade-bars slider")
check(any(isinstance(t, str) and t.startswith("Frame size") for t in texts), "Start: frame size slider")
# the same settings as their own pages
check(L.eval('TOGGLE("Your coordinates under the minimap")') and any("AETHERCOORDS minimap" in s for s in L.eval('SENT').values()), "coordinates check sends /mc minimap")
check(L.eval('TOGGLE("Open AetherPack instead of Blizzard\'s bags")') and any("AETHERPACK replace" in s for s in L.eval('SENT').values()), "bags check sends /pack replace")
# links go to the pages
L.execute('LINKS = {} for _, o in ipairs(FR) do if rawget(o, "pageKey") then LINKS[#LINKS + 1] = o end end')
keys = [L.eval('LINKS[%d].pageKey' % i) for i in range(1, L.eval('#LINKS') + 1)]
check(keys == ["ActionBar", "Frames", "Map", "Quests", "Bags", "Look", "Character", "Debug"], "a link to each page (%s)" % keys)
L.execute('local b = LINKS[3]; rawget(b, "OnClick")(b)')
check(L.eval('AetherHubDB.lastPage') == "Map", "clicking 'Map & Waypoints' opens it")
# later visits open the last page, not Start
L.execute('AetherHub_Toggle(); AetherHub_Toggle()')
check(L.eval('AetherHubDB.lastPage') == "Map", "opening again: the last page, not Start here")
# serial commas in the new text
check("Copies bars, frames, chat, map, and bag settings. Class and profession choices stay with each character." in " ".join(t for t in texts if isinstance(t, str)).replace("|cff9aa0aa", "").replace("|r", "") or "Welcome to Aether. These are the settings most people change first; everything else is on the pages at the left." in texts, "copy note or welcome line present")
check(L.eval('AetherHubCharDB.startSeen') is True, "startSeen saved for this character")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
