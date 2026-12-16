# Route markers (user, Nov 30 17:18, option A): AetherLedger's next three
# hubs numbered 1-3 on the world map, hub 1 on the minimap (on the rim when
# further), click = Go. Same mock as coords_test.
src = open('coords_test.py').read()
exec(src.split("L.execute('''\nfor _,f in ipairs(FRAMES)")[0])
L.execute('''
for _,f in ipairs(FRAMES) do if f.scripts.OnEvent then EV = f end end
EV.scripts.OnEvent(EV, "ADDON_LOADED", "AetherCoords"); EV.scripts.OnEvent(EV, "PLAYER_LOGIN")
function Tick() for _,f in ipairs(FRAMES) do if f.scripts.OnUpdate then f.scripts.OnUpdate(f, 1) end end end
function RPins(parent) local o = {} for _,p in ipairs(parent.kids) do if rawget(p,"isAetherPin") and rawget(p,"entry") and p.shown then o[#o+1] = p end end
  table.sort(o, function(a, b) return a.entry.n < b.entry.n end) return o end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
L.execute('''
WENT = {}
AetherCoords_API.SetRoute({
  { map = 100, x = 0.20, y = 0.30, name = "Freewind Post", go = function() WENT[#WENT+1] = 1 end },
  { map = 100, x = 0.70, y = 0.60, name = "Shimmering Flats", go = function() WENT[#WENT+1] = 2 end },
  { map = 100, x = 0.80, y = 0.90, name = "Mirage Raceway" },
  { map = 100, x = 0.10, y = 0.10, name = "a fourth one" } })
WorldMapFrame:Show(); SHOWNMAP = 100
''')
L.execute('for _,f in ipairs(FRAMES) do if f.scripts.OnShow and f == WorldMapFrame then f.scripts.OnShow(f) end end; Tick()')
canvas = 'WorldMapFrame.ScrollContainer.Child'
n = L.eval('#RPins(%s)' % canvas)
if n == 0:   # the layout runs from the map's own hooks; call it through a map change
    L.execute('SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
    n = L.eval('#RPins(%s)' % canvas)
check(n == 3, "world map: three numbered markers (a fourth stop is left off): %d" % n)
if n == 3:
    nums = [L.eval('RPins(%s)[%d].num.text' % (canvas, i)) for i in (1, 2, 3)]
    check(nums == [1, 2, 3], "numbered 1, 2, 3: %s" % nums)
    check(L.eval('RPins(%s)[1].w' % canvas) == 22 and L.eval('RPins(%s)[2].w' % canvas) == 18, "hub 1 bigger (22) than hubs 2-3 (18)")
    check(L.eval('RPins(%s)[1].glow.shown' % canvas) and not L.eval('RPins(%s)[2].glow.shown' % canvas), "hub 1 glows, the others don't")
    check(abs(L.eval('RPins(%s)[1].alpha' % canvas) - 0.5) < 1e-6 and abs(L.eval('RPins(%s)[3].alpha' % canvas) - 0.4) < 1e-6, "faded: hub 1 at 50%, hubs 2-3 at 40% (Dec 1 04:41)")
    pt = L.eval('RPins(%s)[1].point' % canvas)
    check(abs(pt[4] - 200) < 0.5 and abs(pt[5] + 210) < 0.5, "hub 1 placed at its map spot (200, -210): %s, %s" % (pt[4], pt[5]))
    L.execute('local p = RPins(%s)[2]; p.scripts.OnClick(p)' % canvas)
    check(list(L.eval('WENT').values()) == [2], "click a marker: directions to that hub (Go)")
    L.execute('local p = RPins(%s)[1]; p.scripts.OnEnter(p)' % canvas)
    lines = list(L.eval('LINES').values())
    check(lines and lines[0].startswith("Next quest hub: Freewind Post") and "Click for directions" in lines, "tooltip: Next quest hub: Freewind Post ... Click for directions")
# minimap: only hub 1, on the rim when far
L.execute('Tick()')
mm = L.eval('#RPins(Minimap)')
check(mm == 1 and L.eval('RPins(Minimap)[1].entry.n') == 1, "minimap: hub 1 only")
if mm == 1:
    pt = L.eval('RPins(Minimap)[1].point')
    import math
    d = math.hypot(pt[4], pt[5])
    check(abs(d - (70 - 17 / 2)) < 0.6, "far away: on the rim (%.1f from the center)" % d)
# player standing close: inside the map, not on the rim
L.execute('PLAYER.x, PLAYER.y = 0.23, 0.30; Tick()   -- 60 yards: close, but past the 40-yard hub arrival (Coords 1.8.0)')
pt = L.eval('RPins(Minimap)[1].point'); d = math.hypot(pt[4], pt[5])
check(d < 40, "close by: inside the minimap (%.1f from the center)" % d)
# right-click removes a marker (user, Nov 30 20:15), and it stays off when Ledger plans again
L.execute('PLAYER.x, PLAYER.y = 0.5, 0.5; SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
L.execute('local p = RPins(%s)[1]; p.scripts.OnEnter(p)' % canvas)
check("Right-click to remove" in list(L.eval('LINES').values()), "tooltip: Right-click to remove")
L.execute('local p = RPins(%s)[1]; p.scripts.OnClick(p, "RightButton"); SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()' % canvas)
nums = [L.eval('RPins(%s)[%d].entry.n' % (canvas, i)) for i in range(1, L.eval('#RPins(%s)' % canvas) + 1)]
check(nums == [2, 3], "right-click hub 1: gone; 2 and 3 keep their numbers: %s" % nums)
check(list(L.eval('WENT').values()) == [2], "right-click doesn't start directions")
L.execute('Tick()')
check(L.eval('#RPins(Minimap)') == 1 and L.eval('RPins(Minimap)[1].entry.n') == 2, "minimap now shows hub 2")
L.execute('''AetherCoords_API.SetRoute({
  { map = 100, x = 0.20, y = 0.30, name = "Freewind Post" },
  { map = 100, x = 0.70, y = 0.60, name = "Shimmering Flats" } }); SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()''')
nums = [L.eval('RPins(%s)[%d].entry.n' % (canvas, i)) for i in range(1, L.eval('#RPins(%s)' % canvas) + 1)]
check(nums == [2], "a new plan with the same hub: it stays removed: %s" % nums)
# cleared
L.execute('AetherCoords_API.SetRoute({}); Tick(); SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
check(L.eval('#RPins(%s)' % canvas) == 0 and L.eval('#RPins(Minimap)') == 0, "SetRoute({}) clears every marker")
# Dec 1 02:49: see-through on hover; walk over it or talk to its NPC and it's gone
L.execute('''AetherCoords_API.SetRoute({
  { map = 100, x = 0.40, y = 0.40, name = "Camp A", npc = "Gus" },
  { map = 100, x = 0.60, y = 0.40, name = "Camp B", npc = "Ena" },
  { map = 100, x = 0.80, y = 0.40, name = "Camp C", npc = "Rok" } })
PLAYER.x, PLAYER.y = 0.5, 0.9; SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()''')
L.execute('local p = RPins(%s)[1]; p.scripts.OnEnter(p)' % canvas)
check(L.eval('RPins(%s)[1].alpha' % canvas) == 1, "route marker: solid under the mouse")
L.execute('Tick(); SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
check(L.eval('RPins(%s)[1].alpha' % canvas) == 1, "... and stays solid while the map redraws")
L.execute('local p = RPins(%s)[1]; p.scripts.OnLeave(p)' % canvas)
check(abs(L.eval('RPins(%s)[1].alpha' % canvas) - 0.5) < 1e-6, "faded again when the mouse leaves")
# walk onto Camp A
L.execute('PLAYER.x, PLAYER.y = 0.405, 0.40; Tick(); SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
nums = [L.eval('RPins(%s)[%d].entry.name' % (canvas, i)) for i in range(1, L.eval('#RPins(%s)' % canvas) + 1)]
check(nums == ["Camp B", "Camp C"], "walked onto hub 1 (10 yd): its marker is gone: %s" % nums)
# talk to Ena (Camp B's quest giver) from afar
L.execute('PLAYER.x, PLAYER.y = 0.5, 0.9; NPCNAME = "Ena"; UnitName = function(u) if u == "npc" then return NPCNAME end end')
L.execute('for _,f in ipairs(FRAMES) do if f.scripts.OnEvent and f ~= EV then f.scripts.OnEvent(f, "GOSSIP_SHOW") end end; SHOWNMAP = 50; Tick(); SHOWNMAP = 100; Tick()')
nums = [L.eval('RPins(%s)[%d].entry.name' % (canvas, i)) for i in range(1, L.eval('#RPins(%s)' % canvas) + 1)]
check(nums == ["Camp C"], "talked to Ena: Camp B's marker is gone: %s" % nums)
# waypoints: walk over one, talk to another's NPC; a third stays
L.execute('''OUT = {}
W1 = AetherCoords_API.AddWaypoint(100, 0.30, 0.70, "Herbs")
W2 = AetherCoords_API.AddWaypoint(100, 0.90, 0.10, "Quests: Camp Z", "Dorn")
W3 = AetherCoords_API.AddWaypoint(100, 0.10, 0.10, "Far spot")
PLAYER.x, PLAYER.y = 0.303, 0.70; Tick()''')
def notes(): return [L.eval('AetherCoordsDB.waypoints[%d].note' % i) for i in range(1, L.eval('#AetherCoordsDB.waypoints') + 1)] if L.eval('AetherCoordsDB.waypoints') else []
check("Herbs" not in notes() and "Far spot" in notes(), "walked onto a waypoint (6 yd): removed: %s" % notes())
check(any("reached" in str(x) for x in L.eval('OUT').values()), "chat says you've reached it")
L.execute('NPCNAME = "Dorn"; for _,f in ipairs(FRAMES) do if f.scripts.OnEvent and f ~= EV then f.scripts.OnEvent(f, "QUEST_DETAIL") end end')
check("Quests: Camp Z" not in notes() and "Far spot" in notes(), "talked to Dorn: his waypoint removed, the other stays: %s" % notes())
L.execute('local wps = AetherCoordsDB.waypoints; local p; for _,q in ipairs(Minimap.kids) do if rawget(q,"wp") and q.shown then p = q end end; if p then p.scripts.OnEnter(p); A1 = p.alpha; Tick(); A2 = p.alpha; p.scripts.OnLeave(p); A3 = p.alpha end')
check(L.eval('A1') == 1 and L.eval('A2') == 1 and L.eval('A3') is not None and L.eval('A3') in (0.7, 0.95), "waypoint star: solid under the mouse, near full strength after (Dec 16), also on the minimap (%s, %s, %s)" % (L.eval('A1'), L.eval('A2'), L.eval('A3')))
print("ALL OK" if ok else "FAILED")
