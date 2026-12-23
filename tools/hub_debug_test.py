# AetherHub: the Debug page (Nov 25). Same mock as skins_hub_test (built from
# ledger_full_test's, without the user's SavedVariables). Fakes each addon's
# slash command printing to the chat frame, then checks the page's buttons,
# that their output lands in the copy box, the memory report and the full report.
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
C_AddOns={IsAddOnLoaded=function(n) return n ~= "AetherPack" end, GetAddOnMetadata=function(n) return "9.9" end}
SENT={}
CHATLINES={}
DEFAULT_CHAT_FRAME = { AddMessage = function(self, t) CHATLINES[#CHATLINES+1] = t end }
local _print = print
print = function(...) local t = table.concat({...}, " "); DEFAULT_CHAT_FRAME:AddMessage(t) end
for _,k in ipairs({"AETHERBARS","AETHERCHAT","AETHERITEMID","AETHERMARKS","AETHERPATHFINDER","AETHERSKINS","AETHERLEDGER","AETHERMETER"}) do
  SlashCmdList[k]=function(msg) SENT[#SENT+1]=k.." "..msg; print("|cff4da6ff"..k..":|r report line for "..msg) end
end
MEM = { AetherHub = 405.4, AetherCoords = 78, AetherLedger = 3152 }
collectgarbage = function() GC = (GC or 0) + 1 end
UpdateAddOnMemoryUsage = function() end
GetAddOnMemoryUsage = function(n) return MEM[n] or 100 end
UnitName = function() return "Jay" end; UnitLevel = function() return 36 end
date = function() return "2026-11-25 04:10" end
UISpecialFrames={}; tinsert=table.insert
-- the game's error handler (Nov 30 error catcher hooks it)
GAMEERRS={}; ERRH=function(e) GAMEERRS[#GAMEERRS+1]=e end
geterrorhandler=function() return ERRH end; seterrorhandler=function(f) ERRH=f end
debugstack=function() return "Interface\\AddOns\\AetherPack\\AetherPack.lua:12: in function Layout\n[C]: in function pcall" end
InCombatLockdown=function() return COMBAT end; GetZoneText=function() return "Redridge Mountains" end
time=function() return 1000 end
EditModeManagerFrame={}; ShowUIPanel=function() end
GameTooltip=CreateFrame("Frame")
''')
L.execute('AetherHubDB = AetherHubDB or {}; AetherHubDB.open = setmetatable({}, { __index = function() return true end }); AetherHubDB.devTools = true')  # every fold open, developer tools shown (Dec 8: off by default)
L.execute(open('/home/claude/brand/AetherHub/AetherHub.lua').read().replace('local ADDON_NAME = ...', 'local ADDON_NAME = "AetherHub"')); L.execute(open('/home/claude/brand/AetherHub/AetherHub_Pages.lua').read())
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") then HUBEV=o end end; HUBEV.OnEvent(HUBEV,"ADDON_LOADED","AetherHub"); AetherHub_Toggle()')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute(r'''
function FIND(text) for _,o in ipairs(FR) do if rawget(o,"text")==text then return o end end end
function CLICK(text) local b=FIND(text); if not b then return false end; SENT={}; local f=rawget(b,"OnClick"); f(b,"LeftButton"); return true end
function BOXTEXT() for _,o in ipairs(FR) do if rawget(o,"multi") or rawget(o,"isBox") then return o.text end end end
''')
L.execute('SlashCmdList.AETHERHUB("debug")')
check(L.eval('AetherHubDB.lastPage') == "Debug", "/hub debug opens the Debug page")
texts = list(L.eval('ALLTEXT').values())
check("Help & Debug" in texts, "Help & Debug tab (Release C)")
check("Your setups" in texts, "band: Your setups (was Settings from another character, Nov 27)")
check("New characters start with:" in texts, "New characters start with: dropdown")
for b in ["Bars", "Chat", "Marks", "Pathfinder", "Skins", "Ledger", "Zones", "Tracker", "NPC Counts", "Flight Paths",
          "Check Memory", "Show Window Dump", "Copy Full Report", "Clear"]:
    check(b in texts, "button: " + b)
# Saved setups (Nov 30): Save This Setup... asks for a name, then the setup is
# in Copy from with a Delete Saved Setup... button when picked
check("Save This Setup..." in texts, "button: Save This Setup...")
check("Delete Saved Setup..." not in texts, "no Delete button before anything is saved")
L.execute(r"""
C_Timer = C_Timer or {}; C_Timer.After = function(_, f) f() end
CLICK("Save This Setup...")
ASK = _G.AetherHubAskName
""")
check(L.eval('ASK ~= nil and ASK.edit:GetText() ~= ""'), "Save asks for a name, filled in: " + str(L.eval('ASK and ASK.edit:GetText()')))
L.execute(r"""
ASK.edit:SetText("Raid Night")
for _,o in ipairs(FR) do if rawget(o,"text")=="Save" then rawget(o,"OnClick")(o) end end
""")
check(L.eval('AetherHubCharsDB.saves["Raid Night"] ~= nil'), "Save button saves it under the typed name")
texts = list(L.eval('ALLTEXT').values())
check("Delete Saved Setup..." in texts, "page rebuilt with the saved setup picked: Delete Saved Setup... shows")
box = L.eval('(function() for _,o in ipairs(FR) do if rawget(o,"text")=="Pick a report above, or Copy Full Report." then return o end end end)()')
check(box is not None, "copy box shows its starting hint")
L.execute('CHATLINES = {}')
check(L.eval('CLICK("Skins")') and list(L.eval('SENT').values()) == ["AETHERSKINS debug"], "Report: Skins runs /skins debug")
t = box.text
check("== AetherSkins debug ==" in t and "AETHERSKINS: report line for debug" in t, "its output is in the copy box")
check("|c" not in t and "|r" not in t, "color codes stripped for copying")
check(L.eval('#CHATLINES') == 1, "it still prints in chat too")
L.execute('CLICK("Ledger")')
check(list(L.eval('SENT').values()) == ["AETHERLEDGER status"] and "report line for status" in box.text, "Report: Ledger -> /ledger status, in the box")
L.execute('CLICK("Check Memory")')
t = box.text
check("== Memory ==" in t and "AetherLedger" in t and "3152 KB" in t and "AetherCoords" in t and "78 KB" in t, "Check Memory lists each addon's KB")
check("AetherPack" not in t, "addons that aren't loaded are left out")
check(L.eval('GC or 0') >= 1, "memory cleaned up first (real numbers, not garbage)")
L.execute('CLICK("Copy Full Report")')
t = box.text
for part in ["== Aether report ==", "Jay, level 36", "== Versions ==", "AetherHub 9.9", "AetherPack not loaded", "== Memory ==",
             "== AetherBars debug ==", "AETHERBARS: report line for debug", "== AetherSkins debug ==", "== AetherLedger status ==",
             "== AetherLedger zones ==", "== AetherPathfinder flights =="]:
    check(part in t, "full report has: " + part)
check(L.eval('CLICK("Clear")') and box.text == "", "Clear empties the box")
L.execute('CLICK("Show Window Dump")')
check("type /skins tree" in box.text, "Show Window Dump with nothing saved: explains")
L.execute('AetherSkinsDB = { lastTree = { name = "CharacterFrame", lines = { "Frame CharacterFrame 338x424", "  Frame .Inset 330x350" } } }; CLICK("Show Window Dump")')
check("== Window dump: CharacterFrame ==" in box.text and "Frame .Inset" in box.text, "Show Window Dump shows the saved dump")
L.execute('CLICK("Copy Full Report")')
check("== Window dump: CharacterFrame ==" in box.text, "full report includes the window dump")

# --- error catcher (Nov 30 12:07, "a light way")
check(L.eval('AetherHub_Errors.Count()') == 0, "errors: nothing caught yet")
L.execute('COMBAT=true; ERRH("Interface\\\\AddOns\\\\AetherPack\\\\AetherPack.lua:12: attempt to index nil")')
check(L.eval('#GAMEERRS') == 1, "errors: the game's own handler still gets the error")
check(L.eval('AetherHub_Errors.Count()') == 1, "errors: an Aether Lua error is recorded")
L.execute('ERRH("Interface\\\\AddOns\\\\AetherPack\\\\AetherPack.lua:12: attempt to index nil")')
check(L.eval('AetherHub_Errors.Count()') == 1 and L.eval('AetherHubDB.errors.list[1].count') == 2, "errors: a repeat is counted, not added")
L.execute('debugstack=function() return "Interface\\\\AddOns\\\\SomeoneElse\\\\x.lua:1" end; ERRH("Interface\\\\AddOns\\\\SomeoneElse\\\\x.lua:1: oops")')
check(L.eval('AetherHub_Errors.Count()') == 1, "errors: other addons' errors are left out")
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_ACTION_BLOCKED and rawget(o,"OnEvent") then o.OnEvent(o,"ADDON_ACTION_BLOCKED","AetherBars","SetPoint()") end end')
check(L.eval('AetherHub_Errors.Count()') == 2 and L.eval('AetherHubDB.errors.list[1].kind') == "Blocked action", "errors: a blocked action (the quiet chat line) is recorded")
tabtxt = ([t for t in L.eval('ALLTEXT').values() if isinstance(t, str) and t.startswith("Help & Debug")] or [None])[-1]
check(tabtxt is not None and "(2)" in tabtxt, "errors: the Help & Debug tab shows the count: " + str(tabtxt))
texts = list(L.eval('ALLTEXT').values())
check("Show Error Report" in texts and "Clear Errors..." in texts, "errors: Show Error Report and Clear Errors... buttons")
L.execute('CLICK("Show Error Report")')
box = L.eval('(function() for _,o in ipairs(FR) do local t=rawget(o,"text") if type(t)=="string" and t:find("Aether errors: 2") then return t end end end)()')
check(box is not None and "Blocked action x1" in box and "(in combat)" in box and "AetherPack.lua:12" in box, "errors: the report lists both, newest first, with combat and the line")
tabtxt = ([t for t in L.eval('ALLTEXT').values() if isinstance(t, str) and t.startswith("Help & Debug")] or [None])[-1]
check(tabtxt == "Help & Debug", "errors: viewing the report clears the tab's count: " + str(tabtxt))
n0 = L.eval('AetherHub_Errors.Count()')
L.execute('debugstack=function() return "[C]: in function RunScript\\nInterface/AddOns/Blizzard_ChatFrameBase/Shared/SlashCommands.lua:1235" end; ERRH(\'[string "local P=AetherLedger_Planner P.debug=..."]:1: \\\'=\\\' expected near <eof>\')')
check(L.eval('AetherHub_Errors.Count()') == n0, "errors: a /run typed in chat that names Aether is left out (Nov 30 13:36)")
L.execute('for i = 1, 60 do ERRH("Interface\\\\AddOns\\\\AetherBars\\\\b.lua:" .. i .. ": e") end')
check(L.eval('AetherHub_Errors.Count()') == 50, "errors: only the last 50 are kept")
# Nov 30: the Aether logo as the Hub's corner crest; the title moves right of it
check(L.eval('AetherHubFrame.crest ~= nil'), "Hub: corner crest made")
# Dec 23 07:09/08:21: the game's "Disable / Ignore" popup turned all of Aether off on one character
L.execute("""SAID = {}; local P = print; print = function(m) SAID[#SAID + 1] = tostring(m) end; TNOW = 5000; GetTime = function() return TNOW end
function FORBID(a, e) for _, o in ipairs(FR) do if rawget(o, "ev") and o.ev.ADDON_ACTION_BLOCKED and rawget(o, "OnEvent") then o.OnEvent(o, e or "ADDON_ACTION_FORBIDDEN", a, "RunMacroText()") end end end
FORBID("AetherHub"); FORBID("AetherHub")""")
said = list(L.eval('SAID').values())
check(len(said) == 1 and "press |cffffb000Ignore|r" in said[0] and "all of Aether" in said[0], "the popup names the Hub: chat says Ignore, once: %s" % said)
L.execute('SAID = {}; TNOW = TNOW + 61; FORBID("AetherLedger"); FORBID("SomeoneElse"); FORBID("AetherBars", "ADDON_ACTION_BLOCKED")')
said = list(L.eval('SAID').values())
check(len(said) == 1 and "AetherLedger" in said[0] and "that addon" in said[0], "another Aether addon: named; other addons and quiet blocks: nothing")
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
