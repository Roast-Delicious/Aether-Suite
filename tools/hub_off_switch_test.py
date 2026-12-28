# Switches that wouldn't stay off (Dec 28): "(not v) and false or nil" is
# always nil in Lua, so "off" was saved as "on". Clicks the real Hub boxes and
# runs the real /ledger command, off and on again; and Restore Defaults puts
# the Hub's two back on. Also: nobody writes that line again.
import re, glob
src = open('ledger_full_test.py').read()
pre = src.split("for f in ['AetherHub/AetherHub.lua'")[0]
pre = pre.replace('L.execute(open("/mnt/user-data/uploads/54619117#1--SavedVariables/AetherLedger.lua").read().replace("AetherLedgerDB","JAY",1))',
                  'L.execute("JAY={characters={Jay={completed={},questLog={}}}}")')
exec(pre)
B = '/home/claude/brand/'; ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L.execute(r'''
C_AddOns={IsAddOnLoaded=function() return true end, GetAddOnMetadata=function(n) return "9.9" end}
for _,k in ipairs({"AETHERSKINS","AETHERPACK","AETHERITEMID"}) do SlashCmdList[k]=function() end end
-- the box reads the pack's own copy, which /pack marktips saves
SlashCmdList.AETHERPACK=function(m) if m:match("^marktips") then AetherPackDB.markTips = (m == "marktips on") end end
AetherSkinsDB={}; AetherPackDB={}; AetherItemIDDB={}; UISpecialFrames={}; tinsert=table.insert
EditModeManagerFrame={}; ShowUIPanel=function() end; GameTooltip=CreateFrame("Frame")
''')
L.execute(open(B + 'AetherHub/AetherHub.lua').read().replace('local ADDON_NAME = ...', 'local ADDON_NAME = "AetherHub"'))
pages = open(B + 'AetherHub/AetherHub_Pages.lua').read()
# keep what each page's Restore Defaults runs
pages = pages.replace('local AddDefaults, AddDropdown', 'local realAddDefaults = I.AddDefaults; RESTORE = {}\nI.AddDefaults = function(p, what, a, k, run) RESTORE[what] = run; return realAddDefaults(p, what, a, k, run) end\nlocal AddDefaults, AddDropdown', 1)
L.execute(pages)
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") then HUBEV=o end end; HUBEV.OnEvent(HUBEV,"ADDON_LOADED","AetherHub"); AetherHub_Toggle(); for _, p in ipairs({ "bags", "skins" }) do SlashCmdList.AETHERHUB(p) end')
L.execute(r'''function BOX(text, on) for _,o in ipairs(FR) do local l=rawget(o,"label"); if type(l)=="table" and rawget(l,"text")==text then o.checked=on; o.OnClick(o); return o.checked end end; return "no such box" end''')
for text, key, page in (("Animate Bobby, the Aether mascot", "wispBlink", "Windows & Minimap"), ("Explain marks in tooltips (bags, map, quest tracker)", "markTips", "Bags & Items")):
    L.globals().TEXT = text; get = lambda: L.eval('AetherHubDB.' + key)
    expect(text + ": off is saved, and the box stays empty", (L.eval('BOX(TEXT, false)'), get()), (False, False))
    expect("...on again", (L.eval('BOX(TEXT, true)'), get()), (True, None))
    L.eval('BOX(TEXT, false)'); L.eval('function(w) RESTORE[w]() end')(page)
    expect("...off, then Restore Defaults: back on", get(), None)
led = open(B + 'AetherLedger/AetherLedger.lua').read()
i = led.index('    elseif cmd == "cleanup auto on"'); body = led[i:led.index('    elseif cmd == "cleanup" then', i)].replace('    elseif', 'if', 1) + ' end'
L.execute('AetherLedgerDB = {}; function CLEAN(cmd) local PREFIX = ""; ' + body + ' end')
for c, want in (("cleanup auto off", False), ("cleanup auto on", None), ("cleanup auto", False), ("cleanup auto", None)):
    L.eval('CLEAN')(c); expect("/ledger " + c, L.eval('AetherLedgerDB.cleanupNearFull'), want)
bad = [f.split('/')[-1] for f in glob.glob(B + 'Aether*/*.lua') for l in open(f, encoding='utf-8') if re.search(r'\band false or nil\b', l.split('--')[0])]
expect("no switch is saved that way anywhere", bad, [])
print("PASS" if ok else "FAILED"); raise SystemExit(0 if ok else 1)
