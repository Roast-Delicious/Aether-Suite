# AetherHub 1.39.0 (user, Dec 8 15:44): D1 search in the sidebar (results
# as a page, click to go: the page opens, its fold too, the setting flashes
# gold), F1 a Legend page with every mark, E "Show developer tools" (off by
# default) on Help & Debug.
import sys
src = open('hub_pages_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
function FIND(text) for _,o in ipairs(FR) do if rawget(o,"text")==text then return o end end end
function CHECKBOX(label) for _,o in ipairs(FR) do local l = rawget(o,"label"); if l and rawget(l,"text") == label then return o end end end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
texts = list(L.eval('ALLTEXT').values())
check("Legend" in texts and "What the marks mean" in texts, "a Legend tab")
check(L.eval('AetherHubSearch ~= nil'), "a search field in the sidebar")
check(sum(1 for t in texts if t == "Search") <= 1, "no Search tab (only its page title)")
# search
L.execute('HUB = AetherHubFrame; AetherHub_Toggle("Map"); OUT0 = AetherHubDB.lastPage')
L.execute('AetherHubSearch:SetText("fade"); rawget(AetherHubSearch, "OnTextChanged")(AetherHubSearch)')
check(L.eval('AetherHubDB.lastPage') == "Map", "searching doesn't change your last page")
L.execute('RES = nil; for _, o in ipairs(FR) do if rawget(o, "entry") then RES = RES or {}; RES[#RES + 1] = o end end')
labels = [L.eval('RES[%d].entry.label' % i) for i in range(1, L.eval('RES and #RES or 0') + 1)]
# (Dec 21: the unit frames don't fade any more, so their four fading settings went)
check(len(labels) >= 3 and "Bar opacity out of combat" in labels, "\"fade\" finds the fading settings (%d)" % len(labels))
check("Never fade bars in combat" in labels and "Portraits fade too" not in labels, "...including folded ones (Never fade bars in combat), none for the unit frames")
e = 'RES[1].entry'
L.execute('ENTRY = nil; for _, b in ipairs(RES) do if b.entry.label == "Never fade bars in combat" then ENTRY = b.entry end end')
PG = L.eval('ENTRY.pages[1]'); FOLD = L.eval('ENTRY.fold[ENTRY.pages[1]]')
check(PG is not None and FOLD is not None, "it knows the page and the fold (%s, %s)" % (PG, FOLD))
# fold closed, then go
L.execute('AetherHubDB.open = {}; AetherHub_RebuildPage(%r)' % PG)
L.execute('K = AetherHub_GoTo(ENTRY)')
check(L.eval('K') == PG and L.eval('AetherHubDB.lastPage') == PG, "click: its page opens (%s)" % PG)
check(L.eval('AetherHubDB.open[%r]' % FOLD) is True, "...its fold opens")
check(L.eval('AetherHubSearch.text') == "" or L.eval('AetherHubSearch:GetText()') == "", "...and the search clears")
# tip-only match
L.execute('AetherHubSearch:SetText("threat"); rawget(AetherHubSearch, "OnTextChanged")(AetherHubSearch)')
L.execute('TH = 0; for _, o in ipairs(FR) do local e = rawget(o, "entry"); if e and (e.label:lower():find("threat") or (e.tip and e.tip:lower():find("threat"))) then TH = TH + 1 end end')
check(L.eval('TH') > 0, "\"threat\" finds settings by name or hover text (%s rows)" % L.eval('TH'))
L.execute('AetherHubSearch:SetText(""); rawget(AetherHubSearch, "OnTextChanged")(AetherHubSearch)')
check(L.eval('AetherHubDB.lastPage') == PG, "clearing the search goes back")
# legend
L.execute('AetherHub_Toggle("Legend")')
check(L.eval('AetherHubDB.lastPage') == "Legend", "/hub legend page opens")
texts = list(L.eval('ALLTEXT').values())
for t in ["Bags (AetherPack)", "Maps (AetherCoords)", "Quest tracker (AetherLedger)", "Unit frames (AetherFrames)"]:
    check(t in texts, "legend band: " + t)
check(any(isinstance(t, str) and "Blue inner line:" in t for t in texts), "legend: soulbound line explained")
check(any(isinstance(t, str) and "Burning swords" in t for t in texts), "legend: PvP swords explained")
L.execute('BOB = 0; RED = 0; for _, o in ipairs(FR) do local b = rawget(o, "bobby"); if b then BOB = BOB + 1; if b.body.vc then RED = RED + 1 end end end')
check(L.eval('BOB') >= 7, "legend: Bobby in every bag sample slot (%s)" % L.eval('BOB'))
# developer tools: off by default
L.execute('AetherHubDB.devTools = nil; AetherHub_RebuildPage("Debug"); AetherHub_Toggle("Debug")')
L.execute('DEV = 0; for _, o in ipairs(FR) do if rawget(o, "text") == "Developer tools" and (rawget(o, "shown") ~= false) then DEV = DEV + 1 end end')
L.execute('CB = CHECKBOX("Show developer tools")')
check(L.eval('CB ~= nil'), "Show developer tools switch on Help & Debug")
L.execute('BEFORE = 0; for _, t in pairs(ALLTEXT) do if t == "Developer tools" then BEFORE = BEFORE + 1 end end')
L.execute('CB:SetChecked(true); rawget(CB, "OnClick")(CB)')
L.execute('AFTER = 0; for _, t in pairs(ALLTEXT) do if t == "Developer tools" then AFTER = AFTER + 1 end end')
check(L.eval('AetherHubDB.devTools') is True and L.eval('AFTER') > L.eval('BEFORE'), "turning it on brings the Developer tools band (%s -> %s)" % (L.eval('BEFORE'), L.eval('AFTER')))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
