# Mousse at Kodo Rock (user Dec 29 09:53): handed in one part of Call of Earth,
# and the next, from the very manifestation in front of him, was offered with
# a 40-minute trip to Dun Morogh.
src = open('ledger_class_again_test.py').read()
exec(src.split("L.execute('for _, k in ipairs({ \"Mousse\"")[0])
L.execute(r'''MAP = 1412; LEVEL = 9; ON = {}; WAITS = {}; GONE, FOLLOWED = nil, nil
C_QuestLog = C_QuestLog or {}; C_Timer.After = function(s, f) WAITS[#WAITS + 1] = { s, f } end
function run() local w = WAITS; WAITS = {}; for _, t in ipairs(w) do t[2]() end end
AetherLedger_FollowQuest = function(id) FOLLOWED = id end
function texts() local n = {}; for _, t in ipairs(TEXTS) do n[#n + 1] = t end; TEXTS = {}; return table.concat(n, "\n") end''')
D = L.eval('AetherLedger_Data'); P = L.eval('AetherLedger_Plan')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Plan.lua').read()); P = L.eval('AetherLedger_Plan')
at = lambda q: (D[q][4], D[q][5], D[q][6]); to = lambda q: (P[q][5], P[q][6], P[q][7])
check(at(1521) == to(1520) == (1412, 52, 80.4), "Mulgore's manifestation: at Kodo Rock (his spot: 51.9, 80.2)")
check(at(1518) == to(1517) == (1411, 44, 76.2), "Durotar's: at Spirit Rock"); check(at(92468)[0] == 2521 and at(94375)[0] == 1426, "the Skyborne's and the dwarves' stay where they are")
code = open('/home/claude/brand/AetherLedger/AetherLedger.lua').read()
check("if REMIND.Talking() then return CheckSoon(2) end" in code, "a quest or talk window open: the check waits")
check(code.index("REMIND.Talking() then") < code.index("Suggest(false, lvl)"), "...before anything is offered")
check("have then return AetherLedger_FollowQuest(have)" in code, "taken meanwhile: Go carries on with the quest")
import re
i = code.index("function REMIND.Taken()"); j = code.index("function REMIND.Talking()"); k = code.index("\nend\n", j) + 5
row = '{ head = W(), text = W(), Hide = function(s) s.shown = false end, Show = function(s) s.shown = true end, shown = true, action = function() end, '
L.execute(r'''W = function() return { SetText = function(s, x) s.t = x end, GetText = function(s) return s.t end, Hide = function(s) s.shown = false end, Show = function(s) s.shown = true end, IsShown = function(s) return s.shown end } end''')
L.execute('REMIND = {}; LAID = 0; LayoutNotice = function() LAID = LAID + 1 end; InLog = function(id) return ON[id] and id end\n' + code[i:k])
def window(rows, text=""):
    L.execute('notice = W(); notice.shown = true; notice.text = W(); notice.text.t = "%s"; notice.goRoute = W(); notice.rows = { %s }' % (text, ", ".join(row + 'qid = %d, headText = %s }' % (q, h) for q, h in rows)))
window([(1521, '"New:"')]); L.execute('ON = {}; REMIND.Taken()'); check(L.eval('notice.shown'), "not taken: the popup stays")
L.execute('ON = { [1521] = true }; REMIND.Taken()'); check(not L.eval('notice.shown'), "taken: a popup with only that closes")
window([(1521, '"New:"'), (1522, 'nil')]); L.execute('REMIND.Taken()')
check(L.eval('notice.shown and not notice.rows[1].shown and notice.rows[2].shown'), "two offered, one taken: only its row goes"); check(L.eval('notice.rows[2].headText') == "New:", "...and the heading moves to the one left")
window([(1521, '"New:"')], "Your route"); L.execute('REMIND.Taken()'); check(L.eval('notice.shown'), "something else to say: the window stays")
L.execute('QuestFrame, GossipFrame = W(), W()'); check(L.eval('REMIND.Talking()') is False, "windows closed: not talking"); L.execute('QuestFrame.shown = true'); check(L.eval('REMIND.Talking()') is True, "quest window open: talking")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
