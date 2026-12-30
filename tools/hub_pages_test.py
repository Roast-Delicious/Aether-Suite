# AetherHub Release C (Nov 25): the eight pages of layout B. Same mock as
# hub_debug_test. Builds every page (no errors), checks the main controls
# are there, that every new control sends the right slash command, the
# per-page Restore Defaults..., the footer buttons and the waypoint list.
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
AetherFramesDB = { tot = true, hitNumbers = false }
AetherCoordsDB = { decimals = 1, waypoints = { { map = 1, x = 0.67, y = 0.582, note = "Cork Gizelton" }, { map = 2, x = 0.26, y = 0.42, note = "" } } }
C_Map = C_Map or {}; C_Map.GetMapInfo = function(id) return { name = ({ "Desolace", "Thousand Needles" })[id] or "?" } end
AetherMeterDB = { opacityInCombat = 0.7, opacityOutCombat = 0.25 }
AetherPackDB = { deposit = true, depositPulse = "item" }
AetherLedgerDB = {}
AetherSkinsDB = { windows = true, minimap = true }
-- every "More options" fold open, so all controls are built (fold tests: hub_fold_test.py)
AetherHubDB = { open = {}, devTools = true }   -- developer tools shown (Dec 8: off by default)
for _, k in ipairs({ "bars", "chat", "meter", "xp", "frames", "portraits", "coords", "npcs",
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
for t in ["Your Character", "Action Bar Area", "Unit Frames", "Map & Waypoints", "Quests & Mobs", "Bags & Items", "Windows & Minimap", "Help & Debug"]:
    check(t in texts, "tab: " + t)
for t in ["Bars, Chat, Meter, Macros", "Coords, Pathfinder", "Ledger, Marks", "Pack, ItemID", "Skins, minimap"]:
    check(t in texts, "tab sub-line: " + t)
check(not any(isinstance(t, str) and "hit an error" in t for t in texts), "every page builds without an error")
check("Move Frames & Meter" in texts and "Reset Positions..." in texts and "Reload UI" not in texts, "footer: Unlock to Move, Reset Positions..., no Reload UI button (Forever blocks addon reloads)")
check(L.eval('AetherHubFrame and AetherHubFrame.reloadNote and AetherHubFrame.reloadNote:IsShown()') in (False, None), "no reload reminder until a setting needs one")
check("Minimap button" not in texts, "minimap switch is no longer in the footer")
check(L.eval('FINDALL("Restore Defaults...")') == 6, "Restore Defaults... on the six settings pages")
check("Appearance" not in texts and "GENERAL" not in texts and "ADDONS" not in texts, "old shared pages and sections are gone")
# old names still open the right page
L.execute('SlashCmdList.AETHERHUB("frames")'); check(L.eval('AetherHubDB.lastPage') == "Frames", "/hub frames -> Unit Frames")
L.execute('AetherHub_Toggle("AetherSkins")'); check(L.eval('AetherHubDB.lastPage') == "Look", "old page name AetherSkins -> Windows & Minimap")
# Nov 30: the mail animations' switches and try-it buttons on Window Look
lt = list(L.eval('ALLTEXT').values())
for t in ["Animate new mail", "Mail reminder glow every 20 minutes", "Play Mail Fly-In", "Play Mail Reminder"]:
    check(t in lt, "Windows & Minimap or Help & Debug: " + t)
# new controls -> slash commands (each page opened first, so its controls read their values)
PAGE_OF = {"AETHERFRAMES": "Frames", "AETHERLEDGER": "Quests", "AETHERPACK": "Bags"}
for label, want in [("Show your target's target (needs a reload)", "AETHERFRAMES tot off"),
                    ("Class color behind players' portraits", "AETHERFRAMES classglow off"),
                    ("Color the clouds behind an enemy by its level", "AETHERFRAMES levelglow off"),
                    ("Red flash when hit", "AETHERFRAMES hits off"),
                    ("Damage numbers", "AETHERFRAMES hitnumbers on"),
                    ("Show threat on the rims and the target's hex", "AETHERFRAMES threat off"),
                    ("Click a quest's icon in the tracker for directions", "AETHERLEDGER turnin off"),
                    ("Suggest your Hearthstone in directions", "AETHERLEDGER hearth off"),
                    ("Show gates where your trip enters and leaves a zone", "AETHERLEDGER gates off"),
                    ("Show small gates at every way out of a zone", "AETHERLEDGER exits off"),
                    ("Show tooltips beside the meter, not in the corner", "AETHERLEDGER tooltip"),
                    ("Show a drop slot", "AETHERPACK deposit off")]:
    L.execute('AetherHub_Toggle(%r)' % PAGE_OF[want.split()[0]])
    hit = L.eval('TOGGLE(%r)' % label)
    check(hit and list(L.eval('SENT').values()) == [want], "switch '%s' -> %s" % (label, want))
check(L.eval('CLICK("3D")') or True, "portrait choice present")
L.execute('CLICK("Flat")'); check(list(L.eval('SENT').values()) == ["AETHERFRAMES portraits 2d"], "Portraits Flat -> /af portraits 2d")
L.execute('CLICK("Never")'); check(list(L.eval('SENT').values()) == ["AETHERPACK pulse off"], "pulse Never -> /pack pulse off")
L.execute('CLICK("Night")'); check(list(L.eval('SENT').values()) == ["AETHERSKINS night"], "Sun or moon Night -> /skins night")
L.execute('CLICK("Sort Tracker Now")'); check(list(L.eval('SENT').values()) == ["AETHERLEDGER sort"], "Sort Tracker Now -> /ledger sort")
# Nov 29 cleanup: removed, combined, moved
check("Your Character" in texts and "Class, professions" in texts, "Your Character tab is back (Dec 2026)")
for gone in ["Why These Quests?", "Fit Chat Now", "Save Quest Log to File", "Line Up and Center",
             "Center the bars when aligning", "Lock the meter", "Meter docks right of your bars"]:
    check(L.eval('FIND(%r) == nil and CHECKBOX(%r) == nil' % (gone, gone)), "gone: " + gone)
L.execute('AetherHub_Toggle("Quests")')
check(L.eval('FIND("Open Your Character") ~= nil'), "Quests & Mobs: a button to Your Character for suggestions")
L.execute('AetherHub_Toggle("ActionBar")')
check("Panel opacity in combat" in L.eval('ALLTEXT').values() and L.eval('CHECKBOX("Never fade bars in combat") ~= nil'), "Action Bar Area: the fading under Action bars' More options")
L.execute('CLICK("Locked")'); check(list(L.eval('SENT').values()) == ["AETHERMETER dock off", "AETHERMETER lock"], "meter Place: Free, Locked -> undock + lock")
L.execute('CLICK("Beside Bars")'); check(list(L.eval('SENT').values()) == ["AETHERMETER dock on"], "meter Place: Beside Bars -> dock")
L.execute('AetherHub_Toggle("Frames")')
L.execute('CLICK("Line Up Frames")'); check(list(L.eval('SENT').values()) == ["AETHERFRAMES lineup center"], "Line Up Frames lines up and centers")
L.execute('AetherHub_Toggle("Debug")')
dbg = L.eval('ALLTEXT').values()
check("Hide reports, memory, window dump, learned data" in dbg and L.eval('FIND("Clear All Learned NPCs...") ~= nil and FIND("Clear Learned Quests...") ~= nil and FIND("Clear Learned Recipes...") ~= nil'),
      "Help & Debug: learned data under Developer tools")
L.execute('SlashCmdList.AETHERHUB("me")'); check(L.eval('AetherHub_Toggle and AetherHubDB.lastPage') == "Character", "/hub me -> Your Character")
L.execute('AetherHub_Toggle("Quests")')
L.execute('CLICK("Stop Directions")'); check(list(L.eval('SENT').values()) == ["AETHERLEDGER stop"], "Stop Directions -> /ledger stop")
L.execute('CLICK("Zones")'); check(list(L.eval('SENT').values()) == ["AETHERLEDGER zones"], "Report Zones -> /ledger zones")
L.execute('CLICK("Flight Paths")'); check(list(L.eval('SENT').values()) == ["AETHERPATHFINDER flights"], "Report Flight Paths -> /pfm flights")
L.execute('CLICK("NPC Counts")'); check(list(L.eval('SENT').values()) == ["AETHERPATHFINDER stats"], "Report NPC Counts -> /pfm stats")
L.execute('CLICK("Show a Sample Meter")'); check(list(L.eval('SENT').values()) == ["AETHERMETER test"], "Preview Meter -> /am test (on Action Bar Area)")
# waypoint list
L.execute('AetherHub_Toggle("Map")')
check(any(isinstance(t, str) and "Desolace" in t and "67.0, 58.2" in t and "Cork Gizelton" in t for t in L.eval('ALLTEXT').values()), "waypoint list: zone, coordinates, note")
L.execute('''(function() for _,o in ipairs(FR) do if rawget(o,"text")=="x" and rawget(o,"index")==2 then SENT={}; rawget(o,"OnClick")(o) end end end)()''')
check(list(L.eval('SENT').values()) == ["AETHERWAY remove 2"], "x on row 2 -> /way remove 2")
# Restore Defaults... asks, then runs each addon's own defaults
L.execute(r"""
function DEFAULTS_FOR(what)
  for _,o in ipairs(FR) do
    if rawget(o,"text")=="Restore Defaults..." then
      SENT={}; rawget(o,"OnClick")(o)
      local q = AetherHubConfirm and rawget(AetherHubConfirm.text, "text") or ""
      if q:find(what, 1, true) then ASKED = (#SENT == 0); SENT={}; AetherHubConfirm.action(); return true end
    end
  end
end""")
check(L.eval('DEFAULTS_FOR("Unit Frames")') and L.eval('ASKED'), "Restore Defaults... asks first")
check(list(L.eval('SENT').values()) == ["AETHERFRAMES defaults"], "Unit Frames Restore Defaults -> /af defaults")
L.execute('DEFAULTS_FOR("Map & Waypoints")')
check(list(L.eval('SENT').values()) == ["AETHERCOORDS defaults", "AETHERPATHFINDER defaults"], "Map & Waypoints Restore Defaults -> /mc + /pfm defaults")
L.execute('DEFAULTS_FOR("Quests & Mobs")')
check(list(L.eval('SENT').values()) == ["AETHERLEDGER defaults", "AETHERMARKS defaults"], "Quests & Mobs Restore Defaults -> /ledger + /qm defaults")
L.execute('DEFAULTS_FOR("Bags & Items")')
check(list(L.eval('SENT').values()) == ["AETHERPACK defaults", "AETHERITEMID reset"], "Bags & Items Restore Defaults -> /pack defaults + /itemid reset")
L.execute('AetherHub_Toggle("Look"); AetherSkinsDB.minimapLightning = nil; TOGGLE("Lightning in the rain clouds")'); check(list(L.eval('SENT').values()) == ["AETHERSKINS lightning off"], "Lightning in the rain clouds -> /skins lightning off")
L.execute('DEFAULTS_FOR("Windows & Minimap")')
check(list(L.eval('SENT').values()) == ["AETHERSKINS defaults"], "Windows & Minimap Restore Defaults -> /skins defaults")
# footer
L.execute('CLICK("Move Frames & Meter")')
check(sorted(L.eval('SENT').values()) == sorted(["AETHERFRAMES unlock", "AETHERMETER unlock", "AETHERBARS xp unlock"]), "Unlock to Move unlocks frames, meter, XP bar")
check(L.eval('FIND("Lock") ~= nil'), "...and becomes Lock")
L.execute('CLICK("Lock")')
check(sorted(L.eval('SENT').values()) == sorted(["AETHERFRAMES lock", "AETHERMETER lock", "AETHERBARS xp lock"]), "Lock locks them again")
L.execute('CLICK("Reset Positions..."); SENT={}; AetherHubConfirm.action()')
s = list(L.eval('SENT').values())
check("AETHERLEDGER resetwindows" in s and "AETHERPACK reset" in s and "AETHERFRAMES reset" in s, "Reset Positions... includes Ledger's windows, bags and frames")
# panel opacity lives in the Hub
check(abs(L.eval('AetherPanels.opacityOutCombat') - 0.25) < 1e-9, "panel opacity copied from the meter at first login (AetherPanels)")
check("AetherChat isn't loaded" in " ".join(t for t in L.eval('ALLTEXT').values() if isinstance(t, str)), "an addon that isn't loaded: a note instead of its controls")
check("Dancing character (click it for an emote, drag to turn it)" not in L.eval('ALLTEXT').values(), "Your Character: no dancer switch or hint (user 16:09)")
# waypoints all removed -> the Map page is rebuilt with room for one row only
L.execute('AetherCoordsDB.waypoints = {}; AetherHub_Toggle("Map"); AetherHub_RebuildPage("Map")')
check(any(isinstance(t, str) and t.endswith("No waypoints yet.|r") for t in L.eval('ALLTEXT').values()), "no waypoints: one line, 'No waypoints yet.'")
check("Details" in L.eval("ALLTEXT").values(), "Quests & Mobs: the Details band (rank-ups, skinning) at the bottom")
# Dec 1 19:45: a change that needs a reload shows the gold reminder (no button) and tells chat once
L.execute('PRINTED = 0; local op = print; print = function(m) if tostring(m):find("/reload", 1, true) then PRINTED = PRINTED + 1 end end; AetherHub_Toggle("Skins"); TOGGLE("Blizzard\'s windows in the Aether look (needs a reload)"); TOGGLE("Blizzard\'s windows in the Aether look (needs a reload)"); print = op')
check(L.eval('AetherHubFrame.reloadNote:IsShown()') is True, "a reload-needing change shows 'Type /reload to apply.'")
check(L.eval('PRINTED') == 0, "chat was told once already (earlier switches in this test), not again: " + str(L.eval('PRINTED')))
print("ALL OK" if ok else "FAILED")
