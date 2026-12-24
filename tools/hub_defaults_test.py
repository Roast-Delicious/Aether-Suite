# AetherHub 1.17.0 (Nov 29): the user's settings as Aether's defaults.
# Fresh install gets them (fitted to the screen), existing settings are left
# alone, Restore puts them back but keeps class/profession picks and learned
# data, the Edit Mode popup only on a fresh install with a layout baked in,
# and the user's own layout string is captured at logout.
src = open('hub_copy_test.py').read()
pre = src.split("ok = True")[0]
exec(pre)
L.execute(open('/home/claude/brand/AetherHub/AetherHub_Defaults.lua').read())
L.execute(r'''
SCREEN={AetherHub_Defaults.screen[1],AetherHub_Defaults.screen[2]}
UIParent.GetWidth=function() return SCREEN[1] end; UIParent.GetHeight=function() return SCREEN[2] end
NAME="Newbie"
function FRESH()
  AetherBarsDB=nil; AetherBarsCharDB=nil; CleanBarsDB=nil
  AetherFramesDB=nil; AetherPackDB=nil; AetherMeterDB=nil; AetherMeterCharDB=nil
  AetherChatDB=nil; AetherItemIDDB=nil; AetherItemIDCharDB=nil; AetherLensDB=nil
  AetherPathfinderDB=nil; PathfinderMapDB=nil; AetherLedgerDB=nil
  AetherHubDB=nil; AetherHubCharDB=nil; AetherHubCharsDB=nil
end
ALL={"AetherBars","AetherFrames","AetherPack","AetherMeter","AetherChat","AetherItemID","AetherPathfinder","AetherLedger"}
''')
ok = True
W0, H0 = L.eval('AetherHub_Defaults.screen[1]'), L.eval('AetherHub_Defaults.screen[2]')
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
D = 'AetherHub_Defaults.data'

# 1. fresh install, same screen
L.execute('FRESH(); SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")')
check(E('AetherFramesDB.scale') == E(D + '.AetherFrames.scale'), "fresh: Frames scale from the defaults")
check(E('AetherPackDB.pos[1]') == E(D + '.AetherPack.pos[1]'), "fresh, same screen: bag window where the defaults have it")
check(E('AetherMeterDB.dock') is True and E('AetherMeterDB.dockSpot') is None, "fresh: Meter docked, no stale dock spot")
check(E('AetherChatDB.fit') is True and E('AetherChatDB.fontSize') is None, "fresh: Chat settings, font size left to Chat")
check(E('AetherItemIDDB.statPicks') is None, "fresh: no stat picks (class)")
check(E('AetherPathfinderDB.trainerClass') is None, "fresh: trainer filter not set to hunter")
check(E('AetherBarsDB.noDim191') is None and E('AetherBarsDB.align.MainActionBar[1]') == E(D + '.AetherBars.align.MainActionBar[1]'), "fresh: bar layout in, one-time markers out")
check(E('AetherHubDB.size[1]') == E(D + '.AetherHub.size[1]'), "fresh: Hub window size")
check(E('AetherHubDB.interests == nil or next(AetherHubDB.interests["Newbie-91"] or {}) == nil'), "fresh: no professions or interests")
check(E('AetherHub_Defaults.editModeName') == "MAIN" and len(E('AetherHub_Defaults.editMode') or "") > 1000, "the defaults carry Roast's Edit Mode layout (Dec 15)")
for a, k in (("AetherPack", "locked"), ("AetherPathfinder", "fishSpots"), ("AetherItemID", "statWeights")):
    check(E(D + '.' + a + '.' + k) is None, "defaults leave out personal %s.%s" % (a, k))

# Pathfinder's per-character types follow a restore and a copy (Dec 23)
L.execute(r"""USED=0; AetherPathfinder_API={UseFilters=function() USED=USED+1 end}
FRESH(); AetherHubDB={size={500,500}, defaultsPending={addons={AetherFrames=true}, hub={}}}; AetherPathfinderDB={filters={}}
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")""")
check(E('USED') == 0, "another page's restore leaves the map's types alone")
L.execute(r"""AetherHubDB.defaultsPending=true; SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")""")
check(E('USED') == 1, "restore defaults: the map's types follow")
L.execute(r"""AetherHubCharsDB.chars["Other-X"]={t=1,data={AetherPathfinder={filters={food=true}}}}; AetherHubCharsDB.pending={from="Other-X"}
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")""")
check(E('USED') == 2, "copied setup: the map's types follow")
L.execute('AetherPathfinder_API=nil')

# 2. existing settings untouched
L.execute(r'''
FRESH(); AetherFramesDB={scale=1.3}; AetherBarsDB={size=40}; AetherHubDB={size={500,500}}
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")
''')
check(E('AetherFramesDB.scale') == 1.3 and E('AetherFramesDB.pos') is None, "existing Frames settings left alone")
check(E('AetherBarsDB.size') == 40 and E('AetherBarsDB.align') is None, "existing Bars settings left alone")
check(E('AetherHubDB.size[1]') == 500, "existing Hub size left alone")
check(E('AetherPackDB.pos ~= nil'), "an addon new to an old install still gets its defaults")

# 3. a smaller screen: right-side window keeps its distance from the right edge
L.execute('FRESH(); SCREEN={1365.33,768}; SESSION(); for _,a in ipairs(ALL) do LOADED(a) end')
x0, y0 = E(D + '.AetherPack.pos[1]'), E(D + '.AetherPack.pos[2]')
x1, y1 = E('AetherPackDB.pos[1]'), E('AetherPackDB.pos[2]')
def fit(v, a, b):   # the Hub's rule: near the start, the middle, or the end keeps its distance
    return v if v < a / 3 else (v + (b - a) if v > a * 0.6 else v + (b - a) / 2)
check(abs(fit(x0, W0, 1365.33) - x1) < 0.01, "small screen: bag window keeps its distance from its nearest edge or the middle (x %.1f)" % x1)
check(abs(fit(y0, H0, 768) - y1) < 0.01, "small screen: ... and up and down (y %.1f)" % y1)
pl0 = E(D + '.AetherFrames.pos.player[1]'); pl1 = E('AetherFramesDB.pos.player[1]')
check(abs((pl1 - 1365.33 / 2) - (pl0 - W0 / 2)) < 0.01, "small screen: player frame same distance from the middle")
xw = E(D + '.AetherBars.xp.w'); xl0 = E(D + '.AetherBars.xp.left'); xl1 = E('AetherBarsDB.xp.left')
check(abs((xl1 + xw / 2 - 1365.33 / 2) - (xl0 + xw / 2 - W0 / 2)) < 0.01, "small screen: XP bar's middle keeps its place")
check(E('AetherBarsDB.xp.bottom') == E(D + '.AetherBars.xp.bottom'), "small screen: XP bar height above the bottom kept")
check(E('AetherHubDB.size[2]') <= 728, "small screen: Hub window fits (%s tall)" % E('AetherHubDB.size[2]'))
check(E('AetherHub_Defaults.data.AetherPack.pos[1]') == x0, "the defaults table itself isn't changed")

# 4. restore: back to defaults, class picks and learned data kept
L.execute(r'''
SCREEN={AetherHub_Defaults.screen[1],AetherHub_Defaults.screen[2]}
FRESH(); AetherFramesDB={scale=1.4, locked=false}; AetherItemIDDB={enabled=false, delay=9, statPicks={["Newbie-91"]={INT=true}}, known={k=1}}
AetherPathfinderDB={trainerClass="MAGE", npcs={[1]={}}}; AetherLedgerDB={suggest=false, learned={quests={[5]={}}}, characters={x={}}}
AetherHubDB={size={400,400}, interests={["Newbie-91"]={cooking=true}}}
AetherBarsDB={size=10}; AetherBarsCharDB={size=12, cdLearned={z=1}}
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")
RELOADS=0; local o = AetherHub_AskReload; AetherHub_AskReload = function(w) ASKED = w; o(w) end; AetherHub_Defaults_API.Restore()
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")
''')
check(E('RELOADS') == 0 and E('ASKED') == "Aether's default settings will be restored.", "restore never calls ReloadUI, asks for /reload")
check(E('AetherBarsCharDB.size') == E(D + '.AetherBars.size') and E('AetherBarsCharDB.cdLearned.z') == 1, "restore: per-character Bars table too, learned cooldowns kept")
check(E('AetherFramesDB.scale') == E(D + '.AetherFrames.scale') and E('AetherFramesDB.pos ~= nil'), "restore: Frames back to defaults")
check(E('AetherItemIDDB.delay') == E(D + '.AetherItemID.delay') and E('AetherItemIDDB.statPicks["Newbie-91"].INT') is True and E('AetherItemIDDB.known.k') == 1,
      "restore: ItemID settings back, stat picks and known recipes kept")
check(E('AetherPathfinderDB.trainerClass') == "MAGE" and E('AetherPathfinderDB.npcs[1] ~= nil'), "restore: trainer class and learned NPCs kept")
check(E('AetherLedgerDB.suggest') == E(D + '.AetherLedger.suggest') and E('AetherLedgerDB.learned.quests[5] ~= nil') and E('AetherLedgerDB.characters.x ~= nil'),
      "restore: Ledger switch back, learned quests and quest memory kept")
check(E('AetherHubDB.size[1]') == E(D + '.AetherHub.size[1]') and E('AetherHubDB.interests["Newbie-91"].cooking') is True, "restore: Hub size back, interests kept")
check(E('AetherHubDB.defaultsPending') is None, "restore pending cleared at login")
check(any("default settings restored" in p for p in E('PRINTED').values()), "chat says it restored")

# 4b. one page's Restore Defaults...: only that page's addons (and its Hub keys)
L.execute(r'''
FRESH(); AetherFramesDB={scale=1.4}; AetherPackDB={scale=0.7}; AetherHubDB={size={400,400}, minimapAngle=10}
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")
AetherHub_Defaults_API.Restore({"AetherFrames"}, {"minimapAngle"})
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")
''')
check(E('AetherFramesDB.scale') == E(D + '.AetherFrames.scale'), "page restore: that page's addon back to the Aether defaults")
check(E('AetherPackDB.scale') == 0.7, "page restore: other pages' addons untouched")
check(E('AetherHubDB.minimapAngle') == E(D + '.AetherHub.minimapAngle') and E('AetherHubDB.size[1]') == 400, "page restore: only that page's Hub settings")
check(any("this page's settings are back" in p for p in E('PRINTED').values()), "chat says the page was restored")

# 5. Edit Mode: popup on a fresh install only (when a layout is baked in); capture at logout
L.execute(r'''
AetherHub_Defaults.editMode="AETHERSTRING"
FRESH(); SESSION(); for _,a in ipairs(ALL) do LOADED(a) end
POPUP=AetherHubDB.editModePopup
TIMERS={}; EVENT("PLAYER_LOGIN")
''')
check(E('POPUP') is True, "fresh install with a baked layout: popup queued")
L.execute('for _,fn in ipairs(TIMERS) do fn() end')
check(E('AetherHubEditModeText ~= nil and AetherHubEditModeText.edit:GetText()') == "AETHERSTRING", "popup shows the Aether layout string")
L.execute(r'''
AetherHubEditModeText.edit:SetText("")
AetherHubDB.editModePopup=nil
SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; TIMERS={}; EVENT("PLAYER_LOGIN"); for _,fn in ipairs(TIMERS) do fn() end
''')
check(E('AetherHubEditModeText.edit:GetText()') == "", "no popup on later logins")
L.execute(r'''
C_EditMode={GetLayouts=function() return {activeLayout=3, layouts={{layoutName="Jay's", layoutType=0}}} end,
  ConvertLayoutInfoToString=function(l) return "STR:"..l.layoutName end}
EVENT("PLAYER_LOGOUT")
''')
check(E('AetherHubDB.editModeExport.text') == "STR:Jay's" and E('AetherHubDB.editModeExport.name') == "Jay's", "logout keeps your active Edit Mode layout's string")
check(E('AetherHubDB.screen[1]') == W0, "logout keeps your screen size in UI units")
L.execute('C_EditMode.GetLayouts=function() return {activeLayout=1, layouts={}} end; AetherHubDB.editModeExport=nil; EVENT("PLAYER_LOGOUT")')
check(E('AetherHubDB.editModeExport') is None, "a Blizzard preset isn't captured")
print("ALL OK" if ok else "SOME FAILED")
