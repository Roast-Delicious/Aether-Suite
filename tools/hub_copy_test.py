# AetherHub: copy settings from another character (Nov 27). Same mock as
# skins_hub_test. Plays three sessions in one Lua state: Jay logs in and out
# (snapshot), Soup copies from Jay (pending + reload, applied as each addon
# loads, per-character picks at login), then a brand-new character starts
# from Jay on its own.
src = open('ledger_full_test.py').read()
pre = src.split("for f in ['AetherHub/AetherHub.lua'")[0]
pre = pre.replace('L.execute(open("/mnt/user-data/uploads/54619117#1--SavedVariables/AetherLedger.lua").read().replace("AetherLedgerDB","JAY",1))',
                  'L.execute("JAY={characters={Jay={completed={},questLog={}}}}")')
exec(pre)
hubsrc = open('/home/claude/brand/AetherHub/AetherHub.lua').read().replace('local ADDON_NAME = ...', 'local ADDON_NAME = "AetherHub"')
L.globals().HUBSRC = hubsrc
L.globals().PAGESRC = open('/home/claude/brand/AetherHub/AetherHub_Pages.lua').read()
L.execute(r'''
C_AddOns={IsAddOnLoaded=function() return true end, GetAddOnMetadata=function(n) return "9.9" end}
UISpecialFrames={}; tinsert=table.insert
EditModeManagerFrame={}; ShowUIPanel=function() end
GameTooltip=CreateFrame("Frame")
NAME="Jay"; UnitName=function() return NAME end; GetRealmName=function() return "91" end
UnitLevel=function() return NAME=="Jay" and 39 or 6 end
UnitClass=function() return "Hunter","HUNTER",3 end
UnitFactionGroup=function() return NAME=="Jay" and "Horde" or "Alliance" end
time=os.time
RELOADS=0; ReloadUI=function() RELOADS=RELOADS+1 end
PRINTED={}; print=function(...) local t={} for i=1,select("#",...) do t[#t+1]=tostring((select(i,...))) end PRINTED[#PRINTED+1]=table.concat(t," ") end
function SESSION()
  local before = #FR
  assert(loadstring(HUBSRC))()
  assert(loadstring(PAGESRC))()
  for i=before+1,#FR do local o=FR[i]; if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") then HUBEV=o end end
  HUBEV.OnEvent(HUBEV,"ADDON_LOADED","AetherHub")
end
function LOADED(a) HUBEV.OnEvent(HUBEV,"ADDON_LOADED",a) end
function EVENT(e) HUBEV.OnEvent(HUBEV,e) end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval

# --- 1. Jay plays and logs out
L.execute(r'''
AetherBarsDB={size=40, cdLearned={x=1}, heldBars={PetActionButton={500,900,200,170}}}; AetherBarsCharDB=AetherBarsDB
AetherCoordsDB={decimals=2, waypoints={{1}}}; AetherCoordsCharDB=AetherCoordsDB
AetherItemIDDB={enabled=true, statPicks={["Jay-91"]={AGI=true}}, known={["Jay-91"]={}}}; AetherItemIDCharDB=AetherItemIDDB
AetherLedgerDB={suggest=false, tooltipSpot="B", characters={Jay={}}, manualWatch={}}
AetherFramesDB={scale=1.2}
AetherHubCharDB={interests={["Jay-91"]={dungeons=true}}, panels={opacityInCombat=0.9}}
AetherHubCharsDB=nil
SESSION(); for _,a in ipairs({"AetherBars","AetherCoords","AetherItemID","AetherLedger","AetherFrames"}) do LOADED(a) end
EVENT("PLAYER_LOGIN"); EVENT("PLAYER_LOGOUT")
''')
snap = 'AetherHubCharsDB.chars["Jay-91"].data'
check(E(snap+'.AetherBars.size') == 40 and E(snap+'.AetherBars.cdLearned') is None, "snapshot: Bars settings in, learned cooldowns out")
check(E(snap+'.AetherBars.heldBars.PetActionButton[3]') == 200, "snapshot: the pet bar's held spot comes along (Dec 15)")
check(E(snap+'.AetherCoords.decimals') == 2 and E(snap+'.AetherCoords.waypoints') is None, "snapshot: Coords settings in, waypoints out")
check(E(snap+'.AetherLedger.suggest') is False and E(snap+'.AetherLedger.characters') is None and E(snap+'.AetherLedger.tooltipSpot') == "B", "snapshot: Ledger switches only (no quest memory)")
check(E(snap+'.AetherItemID["@statPicks"].AGI') is True and E(snap+'.AetherItemID.known') is None, "snapshot: Jay's stat ticks kept apart, recipes out")
check(E(snap+'.AetherHub.interests.dungeons') is True and E(snap+'.AetherHub.panels.opacityInCombat') == 0.9, "snapshot: Hub interests and panels")

# --- 2. Soup logs in (own settings), copies from Jay
L.execute(r'''
NAME="Soup"
AetherBarsDB={size=40, cdLearned={x=1}}             -- account file: Jay logged out last
AetherBarsCharDB={size=30, cdLearned={y=1}}          -- Soup's own file
AetherCoordsDB={decimals=2}; AetherCoordsCharDB={decimals=1, waypoints={{9}}}
AetherItemIDDB={enabled=true, statPicks={["Jay-91"]={AGI=true}}}; AetherItemIDCharDB={enabled=false, statPicks={}}
AetherLedgerDB={suggest=true, characters={Jay={}, Soup={}}}
AetherHubCharDB={interests={["Soup-91"]={}}}
SESSION(); for _,a in ipairs({"AetherBars","AetherCoords","AetherItemID","AetherLedger"}) do LOADED(a) end
EVENT("PLAYER_LOGIN")
''')
check(E('AetherBarsCharDB.size') == 30, "no copy until asked: Soup keeps her own bars")
lst = E('(function() local t={} for _,o in ipairs(AetherHub_Copy.List(false)) do t[#t+1]=o[2] end return table.concat(t,"|") end)()')
check(lst == "Jay (level 39 Hunter)", "list shows the other character with level and class: " + str(lst))
L.execute('local o = AetherHub_AskReload; AetherHub_AskReload = function(w) ASKED = w; o(w) end; STARTED = AetherHub_Copy.Start("Jay-91")')
check(E('STARTED') is True and E('RELOADS') == 0 and E('AetherHubCharsDB.pending.from') == "Jay-91", "Copy marks it pending, never calls ReloadUI (Forever blocks it)")
check(E('ASKED') == "The settings from Jay are ready to copy.", "... and asks you to type /reload: " + str(E('ASKED')))
check(E('AetherHubCharsDB.chars["Soup-91"] ~= nil'), "Soup's own snapshot taken before copying")

# --- 3. after the reload
L.execute(r'''
SESSION(); for _,a in ipairs({"AetherBars","AetherCoords","AetherItemID","AetherLedger"}) do LOADED(a) end
''')
check(E('AetherBarsCharDB.size') == 40 and E('AetherBarsDB.size') == 40, "Bars: Jay's size in both of Soup's tables")
check(E('AetherBarsCharDB.cdLearned.y') == 1 and E('AetherBarsCharDB.cdLearned.x') is None, "Bars: Soup's learned cooldowns kept")
check(E('AetherBarsCharDB.heldBars.PetActionButton[4]') == 170, "Bars: Jay's held pet-bar spot, so chat and the meter keep full height with no pet yet (Dec 15)")
check(E('AetherCoordsCharDB.decimals') == 2 and E('AetherCoordsCharDB.waypoints[1][1]') == 9, "Coords: Jay's decimals, Soup's waypoints")
check(E('AetherLedgerDB.suggest') is False and E('AetherLedgerDB.characters.Soup') is not None, "Ledger: Jay's switch, quest memory untouched")
L.execute('EVENT("PLAYER_LOGIN")')
check(E('AetherItemIDDB.statPicks["Soup-91"].AGI') is True, "at login: Jay's stat ticks become Soup's")
check(E('AetherHubDB.interests["Soup-91"].dungeons') is True, "at login: Jay's interests become Soup's")
check(E('AetherHubCharsDB.pending') is None, "pending cleared")
check(any("settings copied from Jay" in p for p in E('PRINTED').values()), "chat says it copied")

# --- 4. a brand-new character starts from Jay
L.execute(r'''
AetherHub_Copy.SetNewFrom("Jay-91")
NAME="Roast"; PRINTED={}
AetherBarsDB={size=30}; AetherBarsCharDB=nil; AetherHubCharDB=nil
SESSION(); LOADED("AetherBars")
''')
check(E('AetherBarsDB.size') == 40 and E('AetherBarsCharDB') is None, "new character: Jay's bars from the start (its own file left empty)")
L.execute('EVENT("PLAYER_LOGIN")')
check(any("new character: settings copied from Jay" in p for p in E('PRINTED').values()), "new character: chat says so")
L.execute(r'''
NAME="Roast"; PRINTED={}; AetherBarsDB={size=30}; AetherHubCharDB={x=1}
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
''')
check(E('AetherBarsDB.size') == 30, "only the first login copies (an existing character is left alone)")

# --- 5. saved setups (user, Nov 30 04:49): Soup saves a named copy, changes
# her settings, and the saved copy stays; Jay copies it; delete removes it.
L.execute(r"""
NAME="Soup"; PRINTED={}; RELOADS=0
date=function() return {month=11, day=30} end
AetherBarsDB={size=55}; AetherBarsCharDB={size=55}; AetherHubCharDB={x=1}
AetherHubCharsDB.pending=nil
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
DEFNAME = AetherHub_Copy.DefaultName()
SKEY = AetherHub_Copy.Save("  Soup, Nov 30|  ")
""")
check(E('DEFNAME') == "Soup, Nov 30", "default name is name + date: " + str(E('DEFNAME')))
check(E('SKEY') == "saved:Soup, Nov 30" and E('AetherHubCharsDB.saves["Soup, Nov 30"].data.AetherBars.size') == 55, "Save: cleaned name, this character's settings now")
L.execute('AetherBarsDB.size=20; AetherBarsCharDB.size=20; EVENT("PLAYER_LOGOUT")')
check(E('AetherHubCharsDB.chars["Soup-91"].data.AetherBars.size') == 20 and E('AetherHubCharsDB.saves["Soup, Nov 30"].data.AetherBars.size') == 55, "logout replaces Soup's snapshot, not the saved setup")
check(E('AetherHub_Copy.Exists("Soup, Nov 30")') is True and E('AetherHub_Copy.Exists("nope")') is False, "Exists (asks before replacing)")
lst = E('(function() local t={} for _,o in ipairs(AetherHub_Copy.List(false)) do t[#t+1]=o[2] end return table.concat(t,"|") end)()')
check(lst.endswith("|Saved: Soup, Nov 30") and "Soup (" not in lst, "Soup's list: other characters, then her saved setup: " + lst)
L.execute(r"""
NAME="Jay"; PRINTED={}; RELOADS=0
AetherBarsDB={size=40}; AetherBarsCharDB={size=40}; AetherHubCharDB={x=1}
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
JLIST = (function() local t={} for _,o in ipairs(AetherHub_Copy.List(false)) do t[#t+1]=o[2] end return table.concat(t,"|") end)()
STARTED = AetherHub_Copy.Start("saved:Soup, Nov 30")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check("Saved: Soup, Nov 30" in E('JLIST') and "Soup (" in E('JLIST'), "Jay sees Soup and the saved setup: " + E('JLIST'))
check(E('STARTED') is True and E('AetherBarsDB.size') == 55 and E('AetherBarsCharDB.size') == 55, "Jay copies the saved setup (55), not Soup's latest (20)")
check(any('settings copied from the saved setup "Soup, Nov 30"' in p for p in E('PRINTED').values()), "chat names the saved setup")
L.execute(r"""
AetherHub_Copy.SetNewFrom("saved:Soup, Nov 30")
NAME="Fresh"; PRINTED={}; AetherBarsDB={size=30}; AetherBarsCharDB=nil; AetherHubCharDB=nil
SESSION(); LOADED("AetherBars")
""")
check(E('AetherBarsDB.size') == 55, "a new character can start from a saved setup")
L.execute('EVENT("PLAYER_LOGIN"); DEL = AetherHub_Copy.Delete("saved:Soup, Nov 30"); NOTDEL = AetherHub_Copy.Delete("Jay-91")')
check(E('DEL') is True and E('AetherHubCharsDB.saves["Soup, Nov 30"]') is None and E('AetherHubCharsDB.newFrom') is None, "Delete removes it (and the new-character pick)")
check(E('NOTDEL') is False and E('AetherHubCharsDB.chars["Jay-91"]') is not None, "Delete never touches a character")
check(E('AetherHub_Copy.Save("   ")') is None, "blank name saves nothing")

# --- 6. key bindings + Edit Mode layout ride along (user, Nov 30 06:35)
L.execute(r"""
C_Timer = C_Timer or {}; C_Timer.After = function(_, f) f() end
COMBAT=false; InCombatLockdown=function() return COMBAT end
-- a tiny bindings system: BINDS[key] = command
CMDS = { "MOVEFORWARD", "JUMP", "ACTIONBUTTON1", "TOGGLEWORLDMAP" }
function GetNumBindings() return #CMDS end
function GetBinding(i)
  local c = CMDS[i]; local keys = {}
  for k, v in pairs(BINDS) do if v == c then keys[#keys+1] = k end end
  table.sort(keys)
  return c, "cat", unpack(keys)
end
function SetBinding(k, c) BINDS[k] = c end
SAVEDSET=nil; function SaveBindings(w) SAVEDSET=w end
function GetCurrentBindingSet() return 1 end
LAYOUT="SOUPLAYOUT"
-- the account's custom layouts (shared by every character); ACTIVE counts
-- Blizzard's two presets first, like the game
LAYOUTS={ { layoutName="Soup UI" }, { layoutName="Jay UI" } }; ACTIVE=3; SWITCHES=0
C_EditMode={ GetLayouts=function() return { layouts=LAYOUTS, activeLayout=ACTIVE } end,
             SetActiveLayout=function(i) ACTIVE=i; SWITCHES=SWITCHES+1 end,
             ConvertLayoutInfoToString=function(l) return l.layoutName=="Jay UI" and "JAYLAYOUT" or LAYOUT end }
REAPPLIED=0; AetherBars_Reapply=function() REAPPLIED=REAPPLIED+1 end
Enum = Enum or {}; Enum.EditModePresetLayoutsMeta = { NumValues = 2 }

NAME="Soup"; PRINTED={}
BINDS={ W="MOVEFORWARD", SPACE="JUMP", ["1"]="ACTIONBUTTON1", M="TOGGLEWORLDMAP" }
AetherBarsDB={size=55}; AetherBarsCharDB={size=55}; AetherHubCharDB={x=1}
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
AetherHub_Copy.Save("Soup Keys")
""")
check(E('#AetherHubCharsDB.saves["Soup Keys"].binds') == 4, "saved setup keeps the key bindings")
check(E('AetherHubCharsDB.saves["Soup Keys"].editMode') == "SOUPLAYOUT", "saved setup keeps the Edit Mode layout text")
check(E('AetherHubCharsDB.saves["Soup Keys"].editModeName') == "Soup UI", "... and its name")
L.execute(r"""
NAME="Jay"; PRINTED={}; SAVEDSET=nil
BINDS={ W="MOVEFORWARD", SPACE="JUMP", F="ACTIONBUTTON1", ["1"]="TOGGLEWORLDMAP" }
ACTIVE=4    -- Jay uses his own layout
AetherBarsDB={size=40}; AetherBarsCharDB={size=40}; AetherHubCharDB={x=1}
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
AetherHub_Copy.Start("saved:Soup Keys")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check(E('BINDS["1"]') == "ACTIONBUTTON1" and E('BINDS.M') == "TOGGLEWORLDMAP" and E('BINDS.F') is None, "Jay's bindings replaced by the saved ones (old F unbound)")
check(E('SAVEDSET') == 1, "bindings saved to the set in use")
pr = list(E('PRINTED').values())
check(any('key bindings copied from the saved setup "Soup Keys"' in x for x in pr), "chat says the bindings came over")
check(E('ACTIVE') == 3 and E('SWITCHES') == 1, "Jay switched to the saved setup's layout (Soup UI) (Dec 15)")
check(any('Edit Mode layout "Soup UI" from the saved setup "Soup Keys" is in use' in x for x in pr), "chat says the layout is in use")
check(E('_G.AetherHubEditModeText == nil or not AetherHubEditModeText:IsShown()'), "no text box when the account has the layout")
check(E('REAPPLIED') >= 1, "the bars settle on the new layout (AetherBars_Reapply)")
check(E('AetherHubCharsDB.chars["Jay-91"].editModeName') == "Soup UI", "Jay's snapshot now names Soup UI")
# a layout this account doesn't have: the text opens to import
L.execute(r"""
AetherHubCharsDB.saves["Far"] = { t=1, data={ AetherBars={size=40} }, editMode="FARLAYOUT", editModeName="Other Account UI" }
PRINTED={}; SWITCHES=0
AetherHub_Copy.Start("saved:Far")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check(E('SWITCHES') == 0 and E('AetherHubEditModeText:IsShown() and AetherHubEditModeText.edit:GetText()') == "FARLAYOUT", "layout not on this account: its text opens to import")
L.execute('AetherHubEditModeText:Hide()')
# already in use: nothing to switch
L.execute(r"""
PRINTED={}; SWITCHES=0; ACTIVE=3
AetherHub_Copy.Start("saved:Soup Keys")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check(E('SWITCHES') == 0 and E('ACTIVE') == 3, "same layout already in use: no switch")
# the game doesn't answer at logout: the snapshot keeps the last good read
L.execute(r"""
ACTIVE=4; EVENT("EDIT_MODE_LAYOUTS_UPDATED")
local real = C_EditMode.GetLayouts; C_EditMode.GetLayouts = function() error("not now") end
EVENT("PLAYER_LOGOUT")
C_EditMode.GetLayouts = real
""")
check(E('AetherHubCharsDB.chars["Jay-91"].editModeName') == "Jay UI" and E('AetherHubCharsDB.chars["Jay-91"].editMode') == "JAYLAYOUT", "logout read fails: snapshot keeps the layout read earlier (Dec 15: Roast's had none)")
# Blizzard's own list (presets first) is used when the game has it
L.execute(r"""
EditModeManagerFrame.layoutInfo = { layouts={ {layoutName="Modern"}, {layoutName="Classic"}, {layoutName="Soup UI"}, {layoutName="Jay UI"} }, activeLayout=4 }
PRINTED={}; SWITCHES=0
AetherHub_Copy.Start("saved:Soup Keys")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
EditModeManagerFrame.layoutInfo = nil
""")
check(E('ACTIVE') == 3 and E('SWITCHES') == 1, "Blizzard's list: switches to index 3 (Soup UI) with no preset guessing")
check(E('AetherHubCharsDB.chars["Jay-91"].binds ~= nil'), "Jay's own snapshot now has bindings too")
# combat: bindings wait until it ends
L.execute(r"""
BINDS={ Q="JUMP" }; SAVEDSET=nil; PRINTED={}; COMBAT=true; ACTIVE=4
AetherHub_Copy.Start("saved:Soup Keys")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check(E('BINDS.Q') == "JUMP" and E('SAVEDSET') is None, "in combat: bindings not touched yet")
check(any("when combat ends" in x for x in E('PRINTED').values()), "chat says they'll come when combat ends")
check(E('ACTIVE') == 4, "in combat: layout not switched yet")
L.execute('COMBAT=false; EVENT("PLAYER_REGEN_ENABLED")')
check(E('BINDS.Q') is None and E('BINDS.SPACE') == "JUMP" and E('SAVEDSET') == 1, "combat ends: bindings copied")
check(E('ACTIVE') == 3, "combat ends: the layout switch that waited happens too")
# an old save without bindings: says so, leaves bindings alone
L.execute(r"""
AetherHubCharsDB.saves["Old"] = { t=1, data={ AetherBars={size=12} } }
BINDS={ Z="JUMP" }; SAVEDSET=nil; PRINTED={}
AetherHub_Copy.Start("saved:Old")
SESSION(); LOADED("AetherBars"); EVENT("PLAYER_LOGIN")
""")
check(E('BINDS.Z') == "JUMP" and E('SAVEDSET') is None, "old save without bindings: yours stay")
check(any('no key bindings in the saved setup "Old"' in x for x in E('PRINTED').values()), "chat says that save has no bindings")
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
