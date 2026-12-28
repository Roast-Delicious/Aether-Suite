# Trainers with something new for you glow on both maps (user Dec 28 13:50,
# look 2 of mock/npc_interest.py). Runs the real Pathfinder pins with the real
# Ledger trainer list and the Hub's real rank rule.
import sys, re, time
B = '/home/claude/brand/'
src = open('pfm_test.py').read(); exec(src.split("# Replace seed with a controlled set")[0])
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
hub = open(B + 'AetherHub/AetherHub.lua').read().replace('\r\n', '\n')
cut = lambda a, b: hub[hub.index(a):hub.index(b)]
L.execute(cut('local PROFESSIONS = {', 'local profCache') + cut('local function NextRank(prof)', '-- This character, for settings') + r'''
LEVEL, RANK, MAX, ON, TIPS = 12, 45, 75, {}, {}
KEY, PNAME, KIND = "leatherworking", "Leatherworking", "craft"
AetherHub_Profile = { PROFESSIONS = PROFESSIONS, NextRank = NextRank, Interest = function(k) return ON[k] ~= false end,
  Get = function() return { professions = { { key = KEY, name = PNAME, kind = KIND, rank = RANK, max = MAX } } } end }
UnitLevel = function() return LEVEL end; UnitRace = function() return "Orc", "Orc", 2 end; GetTime = function() return 1 end
GameTooltip.AddLine = function(_, t) TIPS[#TIPS + 1] = t end; GameTooltip.AddDoubleLine = function(_, a) TIPS[#TIPS + 1] = a end
AetherPathfinder_Seed = { [100] = {
 {1,"Rexx","Hunter Trainer",16,2,0.5,0.55}, {2,"Mage Guy","Mage Trainer",16,2,0.5,0.40}, {3,"Low","Journeyman Leatherworker",16,2,0.45,0.5},
 {4,"High","Artisan Leatherworker",16,2,0.55,0.5}, {5,"Ally","Journeyman Leatherworker",16,1,0.40,0.5}, {6,"Hides","Leatherworking Supplies",0,2,0.58,0.56},
 {7,"Sew","Journeyman Tailor",16,2,0.42,0.44}, {8,"Wings","Flight Master",8,2,0.60,0.44} } }
''')
for f in ('AetherPathfinder/AetherPathfinder_Arrange.lua', 'AetherPathfinder/AetherPathfinder.lua', 'AetherLedger/AetherLedger_Trainers.lua'): L.execute(open(B + f).read(), f.split('/')[0])
L.execute(r'''for _,f in ipairs(frames) do if f.events.ADDON_LOADED and f.scripts.OnEvent then f.scripts.OnEvent(f,"ADDON_LOADED","AetherPathfinder"); f.scripts.OnEvent(f,"PLAYER_LOGIN") end end
AetherPathfinderDB.filters.profall = true; AetherPathfinderDB.otherFaction = true; AetherPathfinder_API.SetAllTypes(true)
for _, k in ipairs({ "profall", "class", "prof", "mytrainer", "supplies" }) do AetherPathfinder_API.SetShown(k, true) end
function tick(dt) for _,f in ipairs(frames) do local u=f.scripts.OnUpdate; if u and rawget(f,"parent")==nil and f~=Minimap then u(f, dt or 0.02) end end end
function GLOWS() AetherPathfinder_API.Refresh(); tick(2); tick(2); local o = {}; SEEN = 0
  for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown then SEEN = SEEN + #p.members
    if p.newsGlow then assert(p.halo.shown and p.haloAnim.playing); for _, it in ipairs(p.members) do o[#o+1] = it.npc.name end
    else assert(not p.halo or (not p.halo.shown and not p.haloAnim.playing)) end end end
  table.sort(o); return table.concat(o, " ") end
function TIP(n) for _, p in ipairs(Minimap.kids) do if p.isAetherPin and p.shown and p.npc.name == n then TIPS = {}; AetherPathfinder_API._PinTooltip(p); return table.concat(TIPS, " / ") end end return "" end
''')
g = lambda: L.eval('GLOWS()'); x = L.execute; tip = lambda n: L.eval('TIP("%s")' % n)
expect("nothing new: nobody glows", g(), ""); expect("...with everyone on the minimap", L.eval('SEEN') >= 7, True)
x('RANK = 50'); expect("skill 50, level 12: any trainer of yours can teach Journeyman; not the other faction's, supplies, or a tailor", g(), "High Low")
expect("...its tooltip says why", "You can train Journeyman Leatherworking here" in tip("Low"), True)
x('LEVEL = 9'); expect("level 9: can't train it yet, no glow", g(), ""); x('LEVEL = 12')
x('ON.rankUps = false'); expect("rank reminders off: no glow", g(), ""); x('ON.rankUps = nil')
x('RANK, MAX, LEVEL = 130, 150, 22'); expect("Expert: only the Artisan teaches it", g(), "High")
x('RANK, MAX = 60, 150')
x('''local d = AetherLedgerDB.trainers; d.cat.leatherworking = { ["Boots"] = { l = 0, k = 65, c = 1, by = { Low = true } }, ["Belt"] = { l = 0, k = 70, c = 1, by = { Low = true } } }
AetherLedger_Trainers.Changed()'''); expect("recipes not open yet", g(), "")
x('RANK = 70; AetherLedger_Trainers.Changed()'); expect("two recipes open: their trainer, and one you haven't visited", g(), "High Low")
expect("...how many", "2 new Leatherworking recipes for you" in tip("Low"), True)
x('AetherLedgerDB.trainers.npcs.High = { map = 100, x = .5, y = .5 }; AetherLedger_Trainers.Changed()'); expect("visited, and doesn't teach them: stops glowing", g(), "Low")
x('for _, m in pairs(AetherLedgerDB.trainers.chars) do m.leatherworking.known.Boots = true; m.leatherworking.known.Belt = true end; AetherLedger_Trainers.Changed()'); expect("trained: it stops", g(), "")
x('''AetherLedgerDB.trainers.cat["class:HUNTER:Orc"] = { ["Aspect|Rank 2"] = { l = 24, k = 0, c = 1, by = { Rexx = true } } }; AetherLedger_Trainers.Changed(); GLOWS(); LEVEL = 24; AetherLedger_Trainers.Changed()''')
expect("a new spell: your class trainer only", g(), "Rexx"); expect("...one is one", "1 new spell for you" in tip("Rexx"), True)
x('AetherPathfinderDB.trainerGlow = false'); expect("switched off in the Hub", g(), ""); x('AetherPathfinderDB.trainerGlow = true'); expect("...and back on", g(), "Rexx")
x('local i = AetherPathfinder_API.MakeIcon(Minimap, { name = "Rexx", sub = "Hunter Trainer", forClass = "HUNTER", cats = { classtrainer = true } }); i.isAetherPin = nil; ICONGLOW = i.newsGlow or false'); expect("the Find window's icons don't glow", L.eval('ICONGLOW'), False)
x('T0 = AetherLedger_Trainers; AetherLedger_Trainers = nil'); expect("without the Ledger: no glow, no error", g(), ""); x('AetherLedger_Trainers = T0; GLOWS()')
def cost(n=3000): t = time.perf_counter(); x('for _ = 1, %d do tick(0.034) end' % n); return (time.perf_counter() - t) / n * 1e3
a = cost(); x('AetherPathfinderDB.trainerGlow = false; GLOWS()'); b = cost(); print("     minimap pass: %.3f ms with the glow, %.3f without" % (a, b)); expect("the glow costs next to nothing", a - b < 0.1, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
