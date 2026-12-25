# Hub 1.67.0 (user, Dec 25 13:09: a friend saw no Copy from list; "use roast as
# default (Jay showing as default on my machine), and allow them to install"):
# Roast's setup is in the list for everyone and picked first; picking it puts
# every Aether setting in place and brings the Edit Mode layout.
src = open('hub_defaults_test.py').read().split("# 1. fresh install")[0]
exec(src)
LST = '(function() local t={} for _,o in ipairs(AetherHub_Copy.List(false)) do t[#t+1]=o[2] end return table.concat(t,"|") end)()'
RUN = 'SESSION(); for _,a in ipairs(ALL) do LOADED(a) end; EVENT("PLAYER_LOGIN")'
# a player who had Aether before, one character
L.execute('FRESH(); AetherHubDB={size={500,500}}; AetherFramesDB={scale=1.4}; AetherPackDB={locked={[7]=true},scale=2}; ' + RUN)
check(E(LST) == "Roast's setup (default)", "one character, no saves: Roast's setup is in the list (%s)" % E(LST))
check(E('AetherHub_Copy.Default()') == "aether:", "...and picked")
check("key bindings" in E('AetherHub_Copy.Ask("aether:")') and "stay" in E('AetherHub_Copy.Ask("aether:")'), "the question says key bindings stay")
check(E('#AetherHub_Copy.List(true)') == 1, "not offered in New characters start with")
check(E('AetherHub_Copy.Start("aether:")') is True and E('AetherHubDB.defaultsPending') is True, "picked: ready for the reload")
L.execute('SHOWN=nil; TM={}; C_Timer={After=function(s,f) TM[#TM+1]=f end}; ' + RUN)
check(E('AetherFramesDB.scale') == E(D + '.AetherFrames.scale') and E('AetherFramesDB.liquidBars') is True, "after it: Roast's frames, liquid bars too")
check(E('AetherPackDB.locked[7]') is True, "...their own locked items stay")
check(E('AetherHubDB.aetherLayout') is None and E('AetherHubDB.defaultsPending') is None, "...once only")
L.execute('''EditModeManagerFrame=nil; C_EditMode={GetLayouts=function() return {layouts={}, activeLayout=1} end, SetActiveLayout=function(i) ACT=i end}
TEXTS={}; OLDCF=CreateFrame; CreateFrame=function(k,n,...) local f=OLDCF(k,n,...); if n then NAMES=NAMES or {}; NAMES[n]=f end
  pcall(function() local st=f.SetText; rawset(f,"SetText",function(s,t,...) TEXTS[#TEXTS+1]=t; if st then return st(s,t,...) end end) end); return f end
for _,f in ipairs(TM) do local okk,err=pcall(f); if not okk then ERR=err end end''')
check(E('NAMES ~= nil and NAMES.AetherHubEditModeText ~= nil'), "a new account: the import window opens (%s)" % E('tostring(ERR)'))
check(E('(function() for _,t in ipairs(TEXTS) do if t==AetherHub_Defaults.editMode then return true end end return false end)()'), "...with the whole layout text to copy")
# an account that has the layout: switched to, no import window
L.execute('AetherHub_Copy.Start("aether:"); TM={}; ' + RUN + '; ACT=nil; C_EditMode.GetLayouts=function() return {layouts={{layoutName="Other"},{layoutName="MAIN"}}, activeLayout=1} end; for _,f in ipairs(TM) do pcall(f) end')
check(E('ACT') == 4, "an account that has MAIN: switched to it (%s)" % E('ACT'))
# his account: Roast himself, not Jay
L.execute('AetherHubCharsDB.chars["Jay-"]={t=1,data={}}; AetherHubCharsDB.chars["Roast-"]={t=1,data={}}; ')
check(E('AetherHub_Copy.Default()') == "Roast-", "his account: Roast picked, not Jay")
check(E(LST).split("|")[0] == "Roast's setup (default)" and "Jay" in E(LST), "...Jay still in the list")
# the last pick counts
L.execute('AetherHub_Copy.Start("aether:"); AetherHub_Copy.Start("Jay-")')
check(E('AetherHubDB.defaultsPending') is None and E('AetherHubCharsDB.pending.from') == "Jay-", "Roast's setup, then Jay: only Jay")
L.execute('AetherHub_Copy.Start("aether:")')
check(E('AetherHubCharsDB.pending') is None and E('AetherHubDB.defaultsPending') is True, "...and the other way round")
# fitted to a smaller screen
L.execute('FRESH(); SCREEN={1365.33,768}; ' + RUN)
check(0 <= E('AetherPackDB.bagStack[1]') <= 1365.33 and 0 <= E('AetherPackDB.pos[2]') <= 768 and E('AetherPackDB.bagStack[1]') != E(D + '.AetherPack.bagStack[1]'), "small screen: the bag stack is fitted too")
# the page a new player lands on
okp = ok; page = open('hub_start_test.py').read(); page = page[:page.index("texts = list(L.eval")]
page = page.replace("L.execute('wipe = wipe or", "L.execute(open('/home/claude/brand/AetherHub/AetherHub_Defaults.lua').read())\nL.execute('wipe = wipe or", 1)
exec(page); ok = okp
texts = [str(t) for t in L.eval('ALLTEXT').values()]
for t in ("Install a setup", "Install Setup...", "Roast's setup (default)", "Start with a finished setup"): check(any(t in x for x in texts), "a new player's Start here: " + t)
check(L.eval('CLICK("Install Setup...")') is True, "...the button works"); L.execute('for _,o in ipairs(FR) do if type(rawget(o,"action"))=="function" and rawget(o,"yes") then o.yes.OnClick(o.yes) break end end'); check(L.eval('AetherHubDB.defaultsPending') is True and L.eval('AetherHubDB.aetherLayout') is True, "...Yes: ready for the reload")
print("ALL OK" if ok else "FAILED"); import sys; sys.exit(0 if ok else 1)
