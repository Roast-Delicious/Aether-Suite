# No dungeon quests in suggestions (AetherLedger 1.20.1, user Dec 8 17:09):
# not as stops, in plans or their speed, in the zone scores, or popped up
# by themselves; your journal's dungeon quests (by header) aren't stops.
# Class quests are exempt (Dec 8 18:45): they pop up and stay stops.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'ledger_planner_test.py')).read()
exec(src[:src.index('def route():')])
def route():
    r = L.eval('AetherLedger_Planner.Route(AetherLedger_API.Plan())')
    return [r[i] for i in range(1, len(r) + 1)] if r else []
def ids(r):
    out = set()
    for s in r:
        for it in (s.items or {}).values() if s.items else []:
            out.add(it.id)
    return out
plan = open('/home/claude/aether-suite/AetherLedger/AetherLedger_Plan.lua').read()
expect("the data lists dungeon quests", 'AetherLedger_DungeonQuests = {' in plan and '[1654]=true' in plan, True)
L.execute('''
LEVEL=20
for k in pairs(AetherLedger_Data) do AetherLedger_Data[k]=nil end
for k in pairs(AetherLedger_Plan) do AetherLedger_Plan[k]=nil end
AetherLedger_DungeonQuests={[502]=true,[503]=true,[600]=true}
AetherLedger_Data[501]={"Outdoor One",15,20,101,50,50,"Gus","A",0,0,20,1}
AetherLedger_Data[504]={"Outdoor Two",15,20,101,50,50,"Gus","A",0,0,20,1}
AetherLedger_Data[505]={"Outdoor Three",15,20,101,50,50,"Gus","A",0,0,20,1}
AetherLedger_Data[502]={"Into the Mines",15,20,101,50,50,"Gus","A",0,0,20,1}
AetherLedger_Data[503]={"Deeper Still",15,20,101,50,50,"Gus","A",0,0,20,1}
AetherLedger_Data[600]={"Test in the Keep",15,20,101,52,50,"Pal","A",0,4,20,1,nil,nil,nil,"c"}
AetherLedger_Data[601]={"Test Outside",15,20,101,52,50,"Pal","A",0,4,20,1,nil,nil,nil,"c"}
''')
L.execute('AetherLedger_API.PlanAgain()')
r = route()
names = set()
for s in r:
    its = s.hub['items'] if s.hub else None
    for i in range(1, len(its) + 1) if its else []:
        names.add(its[i].id)
expect("stops: the outdoor quests only", sorted(names), [501, 504, 505])
ops = L.eval('(function() local r = AetherLedger_Planner.Route(); return r and r.options end)()')
expect("plans count only outdoor quests (3, not 5)", ops[1].quests if ops and ops[1] else None, 3)
# the popup: a new class quest done in a dungeon doesn't pop up; the other does
L.execute('AetherLedgerNotice = AetherLedgerNotice; AetherLedger_Suggest(false)')
n = L.eval('AetherLedgerNotice')
texts = [n.rows[i].text.text for i in range(1, 7) if n and n.rows[i] and n.rows[i].shown] if n else []
expect("new class quest outdoors: suggested", any('Test Outside' in (t or '') for t in texts), True)
expect("new class quest inside a dungeon: still pops up (Dec 8 18:45), marked", any('Test in the Keep' in (t or '') and 'done in a dungeon' in t for t in texts), True)
L.execute('if AetherLedgerNotice then AetherLedgerNotice:Hide() end; AetherLedger_Suggest(true)')
n = L.eval('AetherLedgerNotice')
texts = [n.rows[i].text.text for i in range(1, 7) if n.rows[i] and n.rows[i].shown]
expect("when you ask: listed, marked", any('Test in the Keep' in t and 'done in a dungeon' in t for t in texts), True)
# your journal: a quest under a dungeon header isn't a stop
L.execute('''LOG={ {"The Deadmines",nil,nil,true}, {"Red Mines",20,nil,false,nil,1,nil,700} }
AetherLedger_Data[700]={"Red Mines",15,20,101,60,60,"Zed","A",0,0,20,1}''')
L.execute('AetherLedger_API.PlanAgain()')
r = route()
names = set()
for s in r:
    its = s.hub['items'] if s.hub else None
    for i in range(1, len(its) + 1) if its else []:
        names.add(its[i].id)
expect("journal quest under a dungeon header: not a stop", 700 in names, False)
# a class quest in your journal under a dungeon header stays a stop (Dec 8 18:45)
L.execute('''LOG={ {"Shadowfang Keep",nil,nil,true}, {"Test in the Keep",20,nil,false,nil,1,nil,600} }
COMPLETED={}''')
L.execute('AetherLedger_API.PlanAgain()')
names = set()
for s in route():
    its = s.hub['items'] if s.hub else None
    for i in range(1, len(its) + 1) if its else []:
        if its[i].kind != "pick": names.add(its[i].id)
expect("journal class quest in a dungeon: still a stop", 600 in names, True)
L.execute('''LOG={ {"The Deadmines",nil,nil,true}, {"Red Mines",20,nil,false,nil,1,nil,700} }''')
lq = L.eval('AetherLedger_Internal.LogQuests()')
expect("marked dungeon by LogQuests", lq[700].dungeon if lq and lq[700] else None, True)
print("ALL OK" if ok else "FAILED")
