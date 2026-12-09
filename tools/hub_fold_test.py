# AetherHub fold (option A, user Nov 30 16:35): each band shows what most
# people change; the rest sits under a "More options (n)" link that opens in
# place. Checks: every fold starts closed with its count, clicking opens it
# (remembered, page rebuilt), each count matches what opens, the busy pages
# got shorter, the merged panel switch, and what moved or went away.
import re
src = open('hub_pages_test.py').read()
head = src.split('ok = True')[0]
head = head.replace('return n ~= "AetherChat"', 'return true')                 # every addon loaded
head = head.replace('AetherHubDB = { open = {}, devTools = true }', 'AetherHubDB = { devTools = true }')          # folds closed
head = re.sub(r'for _, k in ipairs\(\{ "bars".*?AetherHubDB.open\[k\] = true end\n', '', head, flags=re.S)
head = head.replace("AetherLedgerDB = {}", "AetherLedgerDB = {}\nAetherChatDB = {}\nAetherBarsDB = {}")
exec(head)
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute(r'''
function FIND(text) for _,o in ipairs(FR) do if rawget(o,"text")==text then return o end end end
function CHECKBOX(label) for _,o in ipairs(FR) do local l = rawget(o,"label"); if l and rawget(l,"text") == label then return o end end end
function PAGES() local t = {} for _,o in ipairs(FR) do if rawget(o,"folds") then t[rawget(o,"name")] = o end end return t end
''')
NAMES = ["ActionBar", "Frames", "Map", "Quests", "Bags", "Look", "Debug"]

def pages():
    return {k: v for k, v in L.eval('PAGES()').items()}

# 1. closed: every fold shows its count, nothing in it is built
for name in NAMES: L.execute('AetherHub_Toggle(%r)' % name)
counts = {}
for name, pg in pages().items():
    for f in pg.folds.values():
        check(not f.open, "%s: fold '%s' starts closed" % (name, f.key))
    counts[name] = pg.n
texts = [t for t in L.eval('ALLTEXT').values() if isinstance(t, str)]
for t in ["More options (8)", "More options (4)", "More options (2)", "Size (2)",
          "Your route", "Class & profession quests", "Reports, memory, window dump, learned data"]:
    check(t in texts, "link shown: " + t)
for gone in ["Panel strength in combat", "Macro names on buttons", "Dark edge around button icons", "Threat glow around portraits",
             "Sort Tracker Now", "Check Memory", "Play Mail Fly-In", "Sun or moon by the minimap"]:
    check(gone not in texts and L.eval('FIND(%r) == nil and CHECKBOX(%r) == nil' % (gone, gone)), "folded away: " + gone)
print("   controls showing per tab:", counts)
# Bags gained the bag-window line-up switch and buttons (Pack 1.12.0): 15
LIMIT = {"Bags": 15}
for name in ["ActionBar", "Frames", "Quests", "Bags", "Look"]:
    n = LIMIT.get(name, 14)
    check(counts[name] <= n, "%s: %d controls showing (at most %d)" % (name, counts[name], n))

# 2. clicking a link opens that fold, remembered, and the page is rebuilt
L.execute(r'''
function LINK(key)
  local hit
  for _,o in ipairs(FR) do if rawget(o,"foldKey") == key then hit = o end end   -- the newest (after a rebuild)
  return hit
end''')
L.execute('AetherHub_Toggle("ActionBar")')
check(L.eval('LINK("bars") ~= nil'), "the link is a button")
L.execute('local b = LINK("bars"); rawget(b,"OnClick")(b)')
check(L.eval('AetherHubDB.open and AetherHubDB.open.bars') is True, "click: Action bars' fold is remembered open")
check("Panel strength in combat" in L.eval('ALLTEXT').values() and "Fewer options" in L.eval('ALLTEXT').values(),
      "click: the page is rebuilt with the extras and 'Fewer options'")
L.execute('local b = LINK("bars"); rawget(b,"OnClick")(b)')
check(not L.eval('AetherHubDB.open.bars'), "Fewer options folds it again")

# 3. every count matches what the fold opens
L.execute('AetherHubDB.open = setmetatable({}, { __index = function() return true end })')
for name in NAMES: L.execute('AetherHub_RebuildPage(%r)' % name)
for name, pg in pages().items():
    for f in pg.folds.values():
        check(f.open, "%s: fold '%s' opens" % (name, f.key))
        if f.n is not None:
            check(f.made == f.n, "%s: fold '%s' says %s, opens %s" % (name, f.key, f.n, f.made))
check(not any(isinstance(t, str) and "hit an error" in t for t in L.eval('ALLTEXT').values()), "every page builds open, without an error")

# 4. the merged panel switch, and what moved or went away
L.execute('AetherHub_Toggle("ActionBar")')
L.execute('local cb = CHECKBOX("Dark panels behind your bars and chat"); SENT = {}; cb:SetChecked(false); rawget(cb,"OnClick")(cb)')
check(list(L.eval('SENT').values()) == ["AETHERBARS trim off", "AETHERCHAT trim off"], "one panel switch turns off bars' and chat's panels")
check(L.eval('FIND("Undo Last Align") == nil'), "Undo Last Align button gone (/cb align undo still works)")
check("Learned data" not in L.eval('ALLTEXT').values(), "Learned data band folded into Developer tools")
L.execute('AetherHub_Toggle("Debug")')
check(L.eval('FIND("Play Mail Fly-In") ~= nil'), "Play Mail buttons moved to Developer tools")
dt = list(L.eval('ALLTEXT').values())
check("Errors" in dt and "Your setups" in dt and "Developer tools" in dt, "Help & Debug: Errors, Your setups, Developer tools bands")
print("ALL OK" if ok else "FAILED")
