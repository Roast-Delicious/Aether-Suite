# Which hunter trainer is the shortest trip (user, Jan 2 04:54: Toast, a level 27
# Horde hunter in Hillsbrad, was sent to Ogromm in the Swamp of Sorrows). The real
# planner, exits and trainers, on travel_docks_test's map of the world.
import lupa.lua51 as l, os, re, sys, time
D = os.path.dirname(os.path.realpath(__file__)) + '/'; A = D + '../'
R = lambda p: open(A + p).read()
L = l.LuaRuntime(unpack_returned_tuples=True)
Q = chr(39) * 3
standins = lambda f: re.search(r'^L\.execute\(r' + Q + r'(.*?)' + Q + r'\)', open(D + f).read(), re.S | re.M).group(1)      # the game, and the world's map
L.execute(standins('travel_level_test.py')); L.execute(standins('travel_docks_test.py'))
L.execute("""Z[1435] = {0,-2222.9,-9620.8,2293.8,1529.2,"Swamp of Sorrows",36,43}; Z[1412] = {1,2047.9,-272.9,5137.5,3425,"Mulgore",5,10}; Z[1456] = {1,516.7,-850,1043.8,695.8,"Thunder Bluff"}
Z[1416] = {0,783.3,1500,2800,1866.7,"Alterac Mountains",27,39}; Z[1430] = {0,-833.3,-9866.7,2500,1666.7,"Deadwind Pass",50,60}
UnitFactionGroup = function() return "Horde" end; LVL = 27; PLAYER = { map = 1424, x = 0.46, y = 0.407 }""")
L.execute(R('AetherLedger/AetherLedger_Exits.lua')); L.execute(R('AetherLedger/AetherLedger_Travel.lua'))
L.execute("TR = {}"); cur = None
for line in R('AetherPathfinder/AetherPathfinder_Data.lua').split('\n'):
    m = re.match(r'\s*\[(\d+)\]\s*=\s*\{', line); cur = int(m.group(1)) if m else cur
    m = re.match(r'\{\d+,"([^"]+)","Hunter Trainer",\d+,(\d),([\d.]+),([\d.]+)\}', line)
    if m and m.group(2) in '23': L.execute('TR[#TR+1] = { name = "%s", map = %d, x = %s, y = %s }' % (m.group(1), cur, m.group(3), m.group(4)))
L.execute("""function BEST() local b, bt, bk, bw; OUT = {}
  for _, n in ipairs(TR) do local t, w, k = AetherLedger_Travel.Trip(nil, n, n.name); OUT[#OUT+1] = ("%-18s %-5d %s min  %s  risk %d"):format(n.name, n.map, t and math.floor(t / 60 + .5) or "-", w or "", (k or 0) / 1e6)
    if t and AetherLedger_Travel.Beats(t, k or 0, bt, bk, 1) then b, bt, bk, bw = n, t, k or 0, w end end
  return b.name, b.map, bw end""")
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
for what, fms in (("no flights known", "FMS = {}"), ("Undercity and Tarren Mill known", 'FMS = { { name = "Michael Garrett", map = 1458, x = .632, y = .485 }, { name = "Zarise", map = 1424, x = .601, y = .186 } }')):
    L.execute(fms); t = time.perf_counter(); b = L.eval('BEST()'); t = (time.perf_counter() - t) * 1000
    print('\n'.join('     ' + v for v in L.eval('OUT').values())); print('     %.1f ms a trip' % (t / L.eval('#TR')))
    expect("Hillsbrad, %s: Kragg at Grom'gol, by zeppelin (%s, %s), not Ogromm" % (what, b[0], b[2]), (b[0], 'eppelin to Grom' in b[2]), ("Kragg", True))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
