# The cast strip (user Dec 15 16:09 "boogie"; smoke since Dec 17 12:15): on your frame and your
# target's, above the capsule; colored by spell type; timed by readable times or
# the game's sealed timer; red and fading when interrupted; Blizzard's own cast
# bar hidden.
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
NOWT = 100; GetTime = function() return NOWT end
SECRET = {}
issecretvalue = function(v) return v == SECRET end
CASTS = {}      -- unit -> {name, startMS, endMS, channel}
UnitCastingInfo = function(u) local c = CASTS[u]; if c and not c.channel then return c.name, nil, nil, c.s, c.e end end
UnitChannelInfo = function(u) local c = CASTS[u]; if c and c.channel then return c.name, nil, nil, c.s, c.e end end
UnitCastingDuration = function(u) return CASTS[u] and { remain = 1.25, GetRemainingDuration = function(self) return self.remain end } end
UnitChannelDuration = UnitCastingDuration
Enum = Enum or {}; Enum.StatusBarTimerDirection = { ElapsedTime = 0, RemainingTime = 1 }; Enum.StatusBarInterpolation = { Immediate = 0 }
local M = getmetatable(New("Frame")).__index
CreateColor = function(r,g,b,a) return {r=r,g=g,b=b,a=a} end
PlayerCastingBarFrame = New("Frame", UIParent, "PlayerCastingBarFrame")
''')
L.execute('''
local mt = getmetatable(UIParent)
local M = {}
for k, v in pairs(mt) do M[k] = v end
local base = mt.__index
mt.__index = function(t, k)
  if k == "SetGradient" then return function(s, o, a, z) s.grad = {o, a, z} end end
  if k == "SetTimerDuration" then return function(s, d, i, dir) s.timer = {d, dir} end end
  if k == "ClearTimerDuration" then return function(s) s.timer = nil end end
  if k == "AddMaskTexture" then return function(s, m) s.masks = s.masks or {}; table.insert(s.masks, m) end end
  if k == "SetBlendMode" then return function(s, b) s.blend = b end end
  if k == "RegisterUnitEvent" then return function(s, e) s.events = s.events or {}; s.events[e] = true end end
  if k == "UnregisterAllEvents" then return function(s) s.unreg = true end end
  return base(t, k)
end
''')
src = open('/home/claude/brand/AetherFrames/AetherFrames.lua').read().replace("local ADDON = ...", "local ADDON = 'AetherFrames'")
L.execute(src)
L.execute('''
for _,o in ipairs(ALL) do if o.scripts.OnEvent and o ~= PlayerCastingBarFrame then
  if not EV then EV = o end
end end
-- the main event frame handles ADDON_LOADED; the cast frame is the one registering spellcast events
for _,o in ipairs(ALL) do if o.events and o.events.UNIT_SPELLCAST_START then CEV = o end end
''')
L.execute('for _,o in ipairs(ALL) do if o.scripts.OnEvent then o.scripts.OnEvent(o,"ADDON_LOADED","AetherFrames") end end')
L.execute('for _,o in ipairs(ALL) do if o.scripts.OnEvent then o.scripts.OnEvent(o,"PLAYER_LOGIN") end end')
L.execute('for _,o in ipairs(ALL) do if o.events and o.events.UNIT_SPELLCAST_START then CEV = o end end')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
S = 'AetherFrames_CastStrips'
check(L.eval(S + '.player') is not None and L.eval(S + '.target') is not None and L.eval(S + '.pet') is None,
      "strips on your frame and your target's (not your pet's)")
check(L.eval('CEV') is not None, "listens for casts")
P = S + '.player'
pts = L.eval(P + '.frame.pts[1]')
check(abs(-pts[5] - (L.eval('AetherFramesPlayer.capTop') - 3 - 13)) < 0.01, "rides 3 units above the capsule (top %.1f)" % -pts[5])
def mtex(path): return [str(L.eval(path + '.masks[%d].tex' % i)) for i in range(1, 5) if L.eval(path + '.masks[%d]' % i) is not None]
TRAIL = [P + '.tear.n', P + '.wisps[1].n', P + '.wisps[2].a', P + '.few.n']
check(all(any('cast_mask_funnel' in m for m in mtex(x)) for x in TRAIL),
      "the smoke's trail narrows toward the crest end (the ragged funnel mask on every trail layer)")
check(any('cast_mask_funnelm' in m for m in mtex(S + '.target.few.n')), "the target's funnel is mirrored")
check(any('cast_mask_wisps' in m for m in mtex(P + '.wisps[1].n')) and any('cast_mask_upto' in m for m in mtex(P + '.few.n')),
      "the many wisps only just behind the head; three strands the whole way back")
check(not any('cast_mask_solid' in m for x in TRAIL + [P + '.strandT'] for m in mtex(x)),
      "no hard-edged masks on the smoke (they showed as vertical lines, Dec 17 16:41)")
check(any('cast_mask_strand' in m for m in mtex(P + '.strandT')) and L.eval(P + '.strandT.blend') == "ADD",
      "the trail ends in a single strand at the crest end")
check(all('cast_mask_band' in mtex(P + '.cloudP[%d].n' % i)[0] for i in (1, 2)) and not L.eval(P + '.burstP[1].n.masks'),
      "the cloud is held to its middle band; the burst isn't")
check(L.eval(P + '.cloudP[1].a.blend') == "ADD" and L.eval(P + '.cloudP[1].n.blend') is None,
      "each smoke shape: the smoke itself, plus a soft added light")
check(L.eval(P + '.cloudP[1].n.tex').endswith('cast_cloud') and L.eval(P + '.burstP[1].n.tex').endswith('cast_puff'),
      "the cloud and the opening puff are flipbooks")
check(L.eval('PlayerCastingBarFrame.unreg') and not L.eval('PlayerCastingBarFrame.shown'), "Blizzard's own cast bar is hidden")
def fire(e, u='player'): L.execute('CEV.scripts.OnEvent(CEV, "%s", "%s")' % (e, u))
def tick(dt=0.05, n=1):
    for _ in range(n): L.execute('NOWT = NOWT + %f; %s.frame.scripts.OnUpdate(%s.frame, %f)' % (dt, P, P, dt))
def a(path): return L.eval(path + '.alpha')
# a readable Frostbolt (2.5 s: the cloud's timings x 2.5/3)
L.execute('CASTS.player = { name = "Frostbolt", s = 100000, e = 102500 }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.frame.shown') and L.eval(P + '.mode') == "times", "a cast with readable times shows, timed by them")
check(abs(L.eval(P + '.S') - 2.5 / 3) < 1e-9, "the cloud's timings scale with the cast (S %.2f)" % L.eval(P + '.S'))
check(L.eval(P + '.nameFS.text') == "Frostbolt", "its name by the crest")
vc = L.eval(P + '.cloudP[1].n.vc'); va = L.eval(P + '.cloudP[1].a.vc')
check(abs(vc[1] - 0.425) < 1e-6 and abs(vc[2] - 0.85) < 1e-6 and abs(va[1] - 0.66) < 1e-6 and va[2] == 1,
      "Frostbolt's smoke in the game's frost color (a deeper shade, a paler light)")
# the opening (user Dec 17 14:30): strands zip in from the far end first, the
# puff is born as they arrive (0.25 s on this cast), the dark mist rises
tick(0.05, 1)
check(a(P + '.zip.n') > 0.3 and a(P + '.burstP[1].n') == 0 and a(P + '.cloudP[1].n') == 0
      and a(P + '.few.n') == 0 and a(P + '.flashT') == 0,
      "a cast opens with strands zipping in; no puff, cloud or trail yet")
tip0 = L.eval(P + '.zipM.pts[1][4]')
check(tip0 > 100, "they come from the far end (tip at %.0f)" % tip0)
check(L.eval(P + '.zip.n.tex').endswith('cast_zip') and any('cast_mask_zip' in m for m in mtex(P + '.zip.n')),
      "a fixed fan of strands, shown from tip to tail by a moving mask")
m0 = a(P + '.mist[1]')
check(0 < m0 < 0.5 and L.eval(P + '.mist[1].vc')[4] == 0.75 and L.eval(P + '.mist[1].vc')[1] < 0.05,
      "the dark mist rises (%.2f) under it all: near-black, 75%%" % m0)
check(any('cast_mask_mistt' in m for m in mtex(P + '.mist[1]')) and any('cast_mask_mistb' in m for m in mtex(P + '.mist[2]')),
      "its halves have their own masks, cross-fading at the middle (no seam)")
tick(0.05, 3)
tip1 = L.eval(P + '.zipM.pts[1][4]')
check(tip1 < tip0 - 40 and a(P + '.burstP[1].n') == 0, "the strands speed in toward the puff's spot (%.0f -> %.0f)" % (tip0, tip1))
tick(0.05, 1)                                     # 0.25 s: they arrive
tick(0.05, 1)                                     # the puff's 0.05 s
w0 = L.eval(P + '.burstP[1].n.w')
check(a(P + '.burstP[1].n') > 0 and a(P + '.cloudP[1].n') == 0, "it opens with a burst, not the cloud yet")
check(a(P + '.debris[1]') > 0 and a(P + '.flashT') > 0, "bits of smoke flung out, and a soft flash")
fl0 = a(P + '.flashT')
check(fl0 <= 0.5, "the flash is soft (%.2f)" % fl0)
check(a(P + '.mist[1]') == 1 and a(P + '.mist[4]') == 1, "the mist is up")
tick(0.05, 3)
check(L.eval(P + '.burstP[1].n.w') > w0, "the burst grows (%.1f -> %.1f)" % (w0, L.eval(P + '.burstP[1].n.w')))
ws = []
for _ in range(6):
    tick(0.02, 1); ws.append(max(L.eval(P + '.burstP[1].n.w'), L.eval(P + '.cloudP[1].n.w') if a(P + '.cloudP[1].n') > 0 else 0))
check(all(ws[i + 1] >= ws[i] - 1e-6 for i in range(len(ws) - 1)), "and never shrinks back as it becomes the cloud (%s)" % ', '.join('%.0f' % x for x in ws))
tick(0.05, 2)                                     # 0.6 s in: past the burst (0.25 s)
check(a(P + '.zip.n') == 0, "the strands are gone as the puff comes")
check(a(P + '.burstP[1].n') == 0 and a(P + '.cloudP[1].n') + a(P + '.cloudP[2].n') > 0.2 and a(P + '.debris[1]') == 0,
      "then the cloud carries on")
a1, a2 = a(P + '.cloudP[1].n'), a(P + '.cloudP[2].n')
check(abs(1 - (1 - a1) * (1 - a2) - 0.24) < 1e-6 and abs(a(P + '.cloudP[1].a') + a(P + '.cloudP[2].a') - 0.55) < 1e-6,
      "its frames cross-fade at a steady strength (stacked: %.2f, %.2f -> 0.24: the aethereal Glow cloud)" % (a1, a2))
cov = []
for _ in range(4):                                # 0.04 s (given back below)
    tick(0.01, 1); b1, b2 = a(P + '.cloudP[1].n'), a(P + '.cloudP[2].n'); cov.append(1 - (1 - b1) * (1 - b2))
check(max(cov) - min(cov) < 1e-6, "no shimmer: the stacked cloud stays at the same strength through a fade")
tc1 = list(L.eval(P + '.cloudP[1].n.tc').values()); tick(0.03, 2); tc2 = list(L.eval(P + '.cloudP[1].n.tc').values())
check(tc1 != tc2, "it churns (a new flipbook frame)")
pt = L.eval(P + '.cloudP[1].n.pts[1]')
check(pt[1] == "CENTER" and pt[3] == "RIGHT" and pt[4] < 0, "it rides with the head, just behind it (%.1f)" % pt[4])
h0 = L.eval(P + '.bandM.h'); tick(0.05, 3); h1 = L.eval(P + '.bandM.h')   # (0.25 s less: the zip came first)
check(h1 < h0, "its middle carries on: the band narrows (%.0f -> %.0f)" % (h0, h1))
y1 = L.eval(P + '.drift[1].pts[1][5]'); y2 = L.eval(P + '.drift[2].pts[1][5]')
check(y1 > y2 + 4 and a(P + '.drift[1]') < 0.7, "its top and bottom drift apart and fade")
check(a(P + '.tear.n') > 0.15 and L.eval(P + '.tearM.pts[1][4]') < L.eval(P + '.cloudP[1].n.pts[1][4]') + L.eval(P + '.cloudP[1].n.w') / 2,
      "the cloud stretches out behind itself (its streaks start inside the cloud)")
tick(0.08, 1)                                     # 1 s in
check(abs(L.eval(P + '.bar.value') - 101000) < 1, "the strip fills with the cast (1 s in)")
check(L.eval(P + '.timeFS.text') == "1.5", "time left at the far end (%s)" % L.eval(P + '.timeFS.text'))
tc = L.eval(P + '.few.n.tc'); tick(0.05, 1); tc2 = L.eval(P + '.few.n.tc')
check(tc2[1] < tc[1], "the strands are blown along (u %.3f -> %.3f)" % (tc[1], tc2[1]))
# interrupted
fire('UNIT_SPELLCAST_INTERRUPTED'); fire('UNIT_SPELLCAST_STOP')
check(L.eval(P + '.nameFS.text') == "Interrupted" and L.eval(P + '.puffs[1].red.shown') and L.eval(P + '.rGlow.shown'), "interrupted: the red flame shows, says so")
tick(0.05, 1)
check(L.eval(P + '.rGlow.vc')[1] > 0.6 and L.eval(P + '.rGlow.vc')[2] < 0.3, "the red flame is red")
fr0 = L.eval(P + '.halfL.value')
check(0 < fr0 < 1 and L.eval(P + '.halfR.value') == fr0, "it spreads both ways from the middle (%.2f)" % fr0)
check(L.eval(P + '.cloudP[1].n.alpha') < 1, "the casting smoke fades out under it")
check(L.eval(P + '.puffs[1].red.vc')[4] == 0 and L.eval(P + '.puffs[4].red.vc')[4] > 0, "the middle puffs catch first; the ends wait for the front")
tick(0.05, 6)
check(L.eval(P + '.halfL.value') == 1 and L.eval(P + '.halfR.value') == 1, "the fronts reach the ends of the burned part")
check(L.eval(P + '.cloudP[1].n.alpha') == 0 and L.eval(P + '.few.n.alpha') == 0, "the casting smoke is gone")
h1 = L.eval(P + '.puffs[2].red.h'); tick(0.05, 1)
check(L.eval(P + '.puffs[2].red.h') > h1, "the red puffs swell (%.1f -> %.1f)" % (h1, L.eval(P + '.puffs[2].red.h')))
ys = [abs(L.eval(P + '.puffs[%d].red.pts[1][5]' % i)) + L.eval(P + '.puffs[%d].red.h' % i) / 2 for i in (1, 2, 7, 8)]
check(min(ys) > 13 / 2 + 6, "they roll out past the strip (%s)" % ', '.join('%.0f' % y for y in ys))
tick(0.05, 8)
check(L.eval(P + '.rTipL.alpha') == 0, "the bright tips have died down")
check(L.eval(P + '.puffs[3].red.vc')[4] < 0.8 and L.eval(P + '.puffs[3].red.vc')[1] < 0.85, "it glooms: darker and fading")
tick(0.05, 10)
check(not L.eval(P + '.frame.shown'), "then fades away")
fire('UNIT_SPELLCAST_START')
tick(0.05, 6)                                     # past its zip
check(not L.eval(P + '.puffs[1].red.shown') and L.eval(P + '.burstP[1].n.alpha') > 0 and L.eval(P + '.halfL.value') == 0, "the next cast bursts out as usual again")
# Drain Life (channel): green, drains back
L.execute('NOWT = 200; CASTS.player = { name = "Drain Life", s = 200000, e = 205000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START')
tick(0.05, 20)
check(abs(L.eval(P + '.bar.value') - 204000) < 1, "a channel burns back toward the crest")
L.execute('NOWT = 200.02; %s.k = 0' % P); tick(0.01, 1)
check(L.eval(P + '.sweepM.w') < 60 and a(P + '.burstP[1].n') == 0 and a(P + '.flashT') == 0 and a(P + '.debris[1]') > 0,
      "a channel (option B) fills the bar with smoke in a quick sweep: no puff, no flash, bits flung off its front (sweep %.0f)" % L.eval(P + '.sweepM.w'))
tc = L.eval(P + '.few.n.tc'); tick(0.05, 1); tc2 = L.eval(P + '.few.n.tc')
check(tc2[1] > tc[1], "its strands blow back toward the crest (u %.3f -> %.3f)" % (tc[1], tc2[1]))
tick(0.05, 30)
check(L.eval(P + '.sweepM.w') > 180 and a(P + '.edgeT') > 0.1 and a(P + '.cloudP[1].n') + a(P + '.cloudP[2].n') > 0.15,
      "then the bar is full and a glowing edge with the cloud eats it back")
check(a(P + '.leave[1].n') > 0.3 and a(P + '.tear.n') > 0.3, "a full band of smoke ahead of it; thinning wisps rise off behind it")
check(a(P + '.zip.n') == 0, "(no zipping strands on a channel)")
L.execute('NOWT = 201.0')                         # (back to where the channel was)
vc = L.eval(P + '.cloudP[1].a.vc'); check(abs(vc[1] - 0.524) < 1e-6 and vc[2] == 1, "Drain Life's smoke is green")
tick(0.05, 79)                                    # to the end of the channel
fire('UNIT_SPELLCAST_CHANNEL_STOP')
check(L.eval(P + '.ending') == "done", "a channel that runs out is done")
L.execute('%s.roll.scripts.OnUpdate(%s.roll, 0.1)' % (P, P))
check(L.eval(P + '.rollP[1].n.pts[1][4]') < 40, "its billows roll off by the crest, where its cloud ended (x %.0f)" % L.eval(P + '.rollP[1].n.pts[1][4]'))
tick(0.05, 12)
tick(0.05, 6)
check(not L.eval(P + '.frame.shown'), "a finished channel's smoke fades away")
# a long channel (Fishing, 30 s; user Dec 17 16:40 "the fly-in is supposed
# to be quick, the rest slow"): the sweep is as quick as on a short one, the
# bar's far end fades instead of stopping in a straight edge
L.execute('NOWT = 240; CASTS.player = { name = "Fishing", s = 240000, e = 270000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START'); tick(0.05, 4)
check(L.eval(P + '.sweepM.w') > 100, "a 30 s channel's sweep is over half way in 0.2 s (%.0f)" % L.eval(P + '.sweepM.w'))
tick(0.05, 4)
check(abs(L.eval(P + '.sweepM.w') - L.eval(P + '.w')) < 0.5 and L.eval(P + '.sweepM.tex').endswith('cast_mask_sweep'),
      "and full by 0.4 s, its soft far end fading the bar's last stretch")
lp = L.eval(P + '.leave[1].n.pts')
check(lp[2][1] == 'RIGHT' and lp[2][4] == 0 and any('cast_mask_sweep' in m for m in mtex(P + '.leave[1].n')),
      "the leavings stay within the bar, fading at its far end (16:48: a speckled block past it)")
fire('UNIT_SPELLCAST_CHANNEL_STOP'); tick(0.05, 40)
# a channel that stops with time left (a tame broken by damage): interrupted, and it stays where it stopped
L.execute('NOWT = 250; CASTS.player = { name = "Tame Beast", s = 250000, e = 270000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START'); tick(0.05, 20)
v = L.eval(P + '.bar.value')
fire('UNIT_SPELLCAST_CHANNEL_STOP')
check(L.eval(P + '.nameFS.text') == "Interrupted" and L.eval(P + '.puffs[1].red.shown'), "a channel stopped early reads Interrupted, in red")
tick(0.05, 2)
check(abs(L.eval(P + '.bar.value') - v) < 1, "and stays where it stopped (no jump)")
tick(0.05, 20)
# a cast that stops right at its end: done, not interrupted
L.execute('NOWT = 280; CASTS.player = { name = "Aimed Shot", s = 280000, e = 283000 }')
fire('UNIT_SPELLCAST_START'); tick(0.05, 59)
fire('UNIT_SPELLCAST_STOP')
check(L.eval(P + '.ending') == "done" and L.eval(P + '.nameFS.text') == "Aimed Shot", "a stop at the end is done, not interrupted")
check(L.eval(P + '.roll.shown'), "done: billows roll up and down off the cloud")
tick(0.05, 4)
check(L.eval(P + '.frame.shown') and 0 < 1 - (1 - a(P + '.cloudP[1].n')) * (1 - a(P + '.cloudP[2].n')) < 0.8, "the cloud opens up and fades")
def rtick(dt=0.05, n=1):
    for _ in range(n): L.execute('%s.roll.scripts.OnUpdate(%s.roll, %f)' % (P, P, dt))
rtick(0.05, 2)
y0 = L.eval(P + '.rollP[1].n.pts[1][5]'); s0 = L.eval(P + '.rollP[1].n.w')
vc = L.eval(P + '.rollP[1].n.vc')
check(abs(vc[1] - 0.75 * 1) < 1e-6 and abs(vc[2] - 0.75 * 0.69) < 1e-6, "in the spell's color (Aimed Shot: gold)")
# Create All: the next cast starts at once
L.execute('NOWT = NOWT + 0.05; CASTS.player = { name = "Aimed Shot", s = NOWT * 1000, e = NOWT * 1000 + 3000 }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.roll.shown') and L.eval(P + '.k') == 0, "a cast starting at once bursts out over the billows")
rtick(0.05, 6)
check(L.eval(P + '.rollP[1].n.pts[1][5]') > y0 + 3 and L.eval(P + '.rollP[1].n.w') > s0, "the billows roll off and swell")
check(L.eval(P + '.rollP[2].n.pts[1][5]') < 0, "up and down")
rtick(0.05, 10)
check(not L.eval(P + '.roll.shown'), "and they're gone in under a second")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# unknown spell: gold; a teleport: arcane
for name, exp, what in (("Smelt Copper", (1, 0.69, 0), "a spell not on the list burns gold"), ("Teleport: Darnassus", (1, 0.5, 1), "teleports burn arcane"),
                        ("Hearthstone", (1, 0.5, 1), "Hearthstone smokes arcane (user Dec 17 12:43)")):
    L.execute('NOWT = 300; CASTS.player = { name = "%s", s = 300000, e = 310000 }' % name)
    fire('UNIT_SPELLCAST_START')
    vc = L.eval(P + '.cloudP[1].n.vc')
    check(all(abs(vc[i + 1] - exp[i] * 0.85) < 1e-6 for i in range(3)), what)
    fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# a slow cast's cloud keeps pace with its bar (user Dec 17 11:44)
L.execute('NOWT = 320; CASTS.player = { name = "Hearthstone", s = 320000, e = 330000 }')
fire('UNIT_SPELLCAST_START'); tick(0.05, 12)          # 0.6 s of a 10 s cast
check(L.eval(P + '.burstP[1].n.alpha') + L.eval(P + '.burstP[2].n.alpha') > 0.15 and L.eval(P + '.cloudP[1].n.alpha') == 0,
      "10 s cast: still bursting out at 0.6 s (a 2.5 s cast is a cloud by then)")
tick(0.1, 10)                                       # 1.6 s
check(L.eval(P + '.burstP[1].n.alpha') == 0 and L.eval(P + '.cloudP[1].n.alpha') + L.eval(P + '.cloudP[2].n.alpha') > 0.2,
      "and a cloud after its slower burst (1 s)")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 20)
# quest taming spells burn nature green; the text sits above the flame
L.execute('NOWT = 350; CASTS.player = { name = "Tame Strigid Screecher", s = 350000, e = 370000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START')
vc = L.eval(P + '.cloudP[1].n.vc'); check(abs(vc[1] - 0.255) < 1e-6 and abs(vc[2] - 0.85) < 1e-6, "quest taming (Tame ...) smokes nature green")
np_ = L.eval(P + '.nameFS.pts[1]'); tp = L.eval(P + '.timeFS.pts[1]')
check(np_[1] == "BOTTOMLEFT" and np_[3] == "TOPLEFT" and tp[1] == "BOTTOMRIGHT" and tp[3] == "TOPRIGHT", "name and time sit just above the strip, not on it")
fire('UNIT_SPELLCAST_CHANNEL_STOP'); tick(0.05, 12)
# hidden times: the game's sealed timer drives it, the time shown without reading it
L.execute('CASTS.player = { name = SECRET, s = SECRET, e = SECRET }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.mode') == "timer" and L.eval(P + '.bar.timer') is not None, "hidden times: the game's own timer drives the strip")
tick()
check(L.eval(P + '.timeFS.text') == "1.2", "hidden time left still shown (%s)" % L.eval(P + '.timeFS.text'))
vc = L.eval(P + '.cloudP[1].n.vc'); check(abs(vc[2] - 0.69 * 0.85) < 1e-6, "a hidden name smokes gold")
check(L.eval(P + '.S') == 1, "hidden times: the cloud keeps a 3 s cast's pace")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# the target: mirrored
T = S + '.target'
check(L.eval(T + '.bar.reverse') == True, "the target's strip fills mirrored, from its crest")
L.execute('NOWT = 400; CASTS.target = { name = "Shadow Bolt", s = 400000, e = 403000 }')
fire('UNIT_SPELLCAST_START', 'target')
L.execute('%s.frame.scripts.OnUpdate(%s.frame, 0.05)' % (T, T))
for _ in range(12): L.execute('%s.frame.scripts.OnUpdate(%s.frame, 0.05)' % (T, T))
tc = L.eval(T + '.few.n.tc'); tcc = L.eval(T + '.cloudP[1].n.tc'); check(tc[1] > tc[2] and tcc[1] > tcc[2], "its art is flipped")
pt = L.eval(T + '.cloudP[1].n.pts[1]'); check(pt[3] == "LEFT" and pt[4] > 0, "its cloud rides its head the other way (%.1f)" % pt[4])
vc = L.eval(T + '.cloudP[1].n.vc'); check(abs(vc[1] - 0.425) < 1e-6 and abs(vc[3] - 0.85) < 1e-6, "Shadow Bolt in the game's shadow color")
# a new target that isn't casting: gone
L.execute('CASTS.target = nil')
L.execute('CEV.scripts.OnEvent(CEV, "PLAYER_TARGET_CHANGED")')
check(not L.eval(T + '.frame.shown'), "a new target that isn't casting: no strip")
# the mist (M1, user Dec 17 14:41): on the game's clock, the same pace under
# every cast, never restarted; on channels too; it goes with the smoke
L.execute('NOWT = 500; CASTS.player = { name = "Aimed Shot", s = 500000, e = 501500 }')
fire('UNIT_SPELLCAST_START'); tick(0.05, 8)
v1 = L.eval(P + '.mist[1].tc')[3]; tick(0.05, 2); v2 = L.eval(P + '.mist[1].tc')[3]
check(abs(((v1 - v2) % 1) - 7 * 0.1 / 64) < 1e-6, "its billows roll out from the middle at 7 units a second")
b2 = L.eval(P + '.mist[2].tc'); check(b2[3] < b2[4] and L.eval(P + '.mist[1].tc')[3] > L.eval(P + '.mist[1].tc')[4],
      "upward above the middle line, downward below it")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 2)
check(0 < a(P + '.mist[1]') < 1, "a finished cast's mist fades with its smoke")
L.execute('CASTS.player = { name = "Aimed Shot", s = 500600, e = 502100 }'); fire('UNIT_SPELLCAST_START'); tick(0.05, 1)
v3 = L.eval(P + '.mist[1].tc')[3]
check(abs(((v2 - v3) % 1) - 7 * 0.15 / 64) < 1e-6, "the next cast doesn't restart it: same clock, same place")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 30)
check(a(P + '.mist[1]') == 0 or not L.eval(P + '.frame.shown'), "and it's gone with the strip")
L.execute('NOWT = 520; CASTS.player = { name = "Drain Life", s = 520000, e = 525000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START'); tick(0.05, 8)
check(a(P + '.mist[1]') == 1, "channels have it too")
fire('UNIT_SPELLCAST_CHANNEL_STOP'); tick(0.05, 30)
check(L.eval(T + '.zip.n.tex').endswith('cast_zipm'), "the target's zipping strands are mirrored")
print("ALL OK" if ok else "FAILED")
