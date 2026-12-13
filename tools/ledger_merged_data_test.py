# AetherLedger 1.25.0 (Dec 13, user "go" 07:15): the quest data comes from the merged list
# (tools/datasources/merged.json: QuestieDB's merged Forever data, forever-db, DonData, Warcraft Wiki),
# not QuestieDB's converted Classic file alone. Checks the shipped AetherLedger_Data / _Plan.
import json, sys
import lupa.lua51 as l
L = l.LuaRuntime(unpack_returned_tuples=True)
B = '/home/claude/brand/'
L.execute(open(B + 'AetherLedger/AetherLedger_Data.lua', encoding='utf-8').read())
L.execute(open(B + 'AetherLedger/AetherLedger_Plan.lua', encoding='utf-8').read())
D, P, DQ = L.globals().AetherLedger_Data, L.globals().AetherLedger_Plan, L.globals().AetherLedger_DungeonQuests
M = json.load(open(B + 'tools/datasources/merged.json'))
ok = True
def expect(what, got, want):
    global ok
    good = got == want
    ok &= good
    print(('ok   ' if good else 'FAIL ') + what + ('' if good else '   got %r, want %r' % (got, want)))
def row(q): return D[q] and [D[q][i] for i in range(1, 9)]

# Forever-new quests QuestieDB's Classic file didn't have (the Wetlands ones that started this)
expect("Carnage (98283): in, level 30, pick up at 22, Alliance", row(98283) and (row(98283)[0], row(98283)[1], row(98283)[2], row(98283)[7]), ("Carnage", 22, 30, "A"))
expect("Bring Back a Bang (88756): in, level 31", D[88756] and D[88756][3], 31)
expect("Gleaning Our Future (98310): in, level 32", D[98310] and D[98310][3], 32)
expect("Carnage has planner spots", P[98283] is not None, True)
# the level the game shows wins (ATT and older data said 14 for The Defias Brotherhood)
expect("The Defias Brotherhood (65): level 18", D[65][3], 18)
# every quest's levels match the merged list
bad = [q for q in D.keys() if str(q) in M and ((M[str(q)].get('level') and D[q][3] != M[str(q)]['level'])
                                               or (M[str(q)].get('minLevel') and D[q][2] != M[str(q)]['minLevel']))]
expect("levels match the merged list for every quest", bad[:5], [])
# quests the merged list says you can't get are left out
flagged = [q for q in D.keys() if set(M.get(str(q), {}).get('flags', [])) & {'not in Forever client', 'giver never offers it (players)'}]
expect("no quest the client lacks or whose giver never offers it", flagged[:5], [])
expect("Bodyguard for Hire (5821, never offered) left out", D[5821], None)
expect("...Gizelton Caravan (5943) still in", D[5943] is not None, True)
expect("Betrayed (3506, deleted from Forever) left out", D[3506], None)
# givers QuestieDB has no spawn for get DonData's spot: still a real map and position
n_new = sum(1 for q in D.keys() if 'forever-new' in M.get(str(q), {}).get('flags', []))
expect("over 1,000 Forever-new quests", n_new > 1000, True)
badpos = [q for q in D.keys() if not (D[q][4] and 0 <= D[q][5] <= 100 and 0 <= D[q][6] <= 100)]
expect("every quest has a map and a position in 0-100", badpos[:5], [])
# dungeon quests: half or more of the objectives inside counts
expect("The Test of Righteousness (1654) is a dungeon quest", DQ[1654], True)
expect("so is Justice and Retribution (97185, Forever)", DQ[97185], True)
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
