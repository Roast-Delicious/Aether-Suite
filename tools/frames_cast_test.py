# The flame cast strip (user Dec 15 16:09 "boogie"): on your frame and your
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
def masks(k): return [L.eval(P + '.%s.masks[%d].tex' % (k, i)) for i in range(1, 4) if L.eval(P + '.%s.masks[%d]' % (k, i)) is not None]
check(all(any('cast_mask_start' in str(m) for m in masks(k)) for k in ('smoke1', 'smoke2', 'glow', 'body', 'trail', 'flares'))
      and not L.eval(P + '.hot.masks'), "the crest end fades in and narrows (tail mask on the flame layers; the head spark unmasked)")
check(any('cast_mask_startm' in str(m) for m in [L.eval(S + '.target.body.masks[%d].tex' % i) for i in (1, 2)]), "the target's tail mask is mirrored")
h0 = L.eval(P + '.smoke1.h')
check(L.eval(P + '.smoke1.tex').endswith('cast_puffs1') and L.eval(P + '.smoke2.tex').endswith('cast_puffs2'), "two layers of billowing smoke behind the flame")
def mk(k): return [str(L.eval(P + '.%s.masks[%d].tex' % (k, i))) for i in (1, 2)]
check(all('cast_mask_solid' in mk(k)[0] for k in ('smoke1', 'smoke2')) and all('cast_mask_fade' in mk(k)[0] for k in ('smoke1a', 'smoke2a'))
      and L.eval(P + '.smoke1a.tex') == L.eval(P + '.smoke1.tex'), "each smoke layer runs on past the head in a fading twin (no seam at the head)")
check(L.eval('PlayerCastingBarFrame.unreg') and not L.eval('PlayerCastingBarFrame.shown'), "Blizzard's own cast bar is hidden")
def fire(e, u='player'): L.execute('CEV.scripts.OnEvent(CEV, "%s", "%s")' % (e, u))
def tick(dt=0.05, n=1):
    for _ in range(n): L.execute('NOWT = NOWT + %f; %s.frame.scripts.OnUpdate(%s.frame, %f)' % (dt, P, P, dt))
# a readable Frostbolt
L.execute('CASTS.player = { name = "Frostbolt", s = 100000, e = 102500 }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.frame.shown') and L.eval(P + '.mode') == "times", "a cast with readable times shows, timed by them")
check(L.eval(P + '.nameFS.text') == "Frostbolt", "its name by the crest")
vc = L.eval(P + '.glow.vc')
check(abs(vc[1] - 0.5) < 1e-6 and vc[2] == 1 and vc[3] == 1, "Frostbolt burns in the game's frost color")
tick(0.05, 20)
check(abs(L.eval(P + '.bar.value') - 101000) < 1, "the strip fills with the cast (1 s in)")
check(L.eval(P + '.timeFS.text') == "1.5", "time left at the far end (%s)" % L.eval(P + '.timeFS.text'))
tc1, tc2 = list(L.eval(P + '.smoke1.tc').values()), list(L.eval(P + '.smoke1a.tc').values())
check(abs(tc2[0] - tc1[0]) < 1e-9 and abs(tc2[1] - tc1[1] - 34 / 64) < 1e-9 and L.eval(P + '.smoke1a.h') == L.eval(P + '.smoke1.h'), "the twins scroll and billow with their layers, 34 units longer")
check(L.eval(P + '.smoke1a.pts[2][4]') == 34 and L.eval(P + '.smoke1.pts[2][4]') == 0, "the smoke ahead runs past the far end (no flat cut there)")
check(abs(L.eval(P + '.smoke1.h') - L.eval(P + '.smoke2.h')) > 0.01 and 34 * 0.88 <= L.eval(P + '.smoke1.h') <= 34 * 1.12,
      "the smoke billows: the layers swell out of step (%.1f, %.1f)" % (L.eval(P + '.smoke1.h'), L.eval(P + '.smoke2.h')))
tc = L.eval(P + '.body.tc')
check(tc[1] < tc[2], "the flame's art scrolls (u %.2f..%.2f)" % (tc[1], tc[2]))
# interrupted
fire('UNIT_SPELLCAST_INTERRUPTED'); fire('UNIT_SPELLCAST_STOP')
check(L.eval(P + '.nameFS.text') == "Interrupted" and L.eval(P + '.puffs[1].red.shown') and L.eval(P + '.rGlow.shown'), "interrupted: the red flame shows, says so")
tick(0.05, 1)
check(L.eval(P + '.rGlow.vc')[1] > 0.6 and L.eval(P + '.rGlow.vc')[2] < 0.3, "the red flame is red")
fr0 = L.eval(P + '.halfL.value')
check(0 < fr0 < 1 and L.eval(P + '.halfR.value') == fr0, "it spreads both ways from the middle (%.2f)" % fr0)
check(L.eval(P + '.body.alpha') < 1, "the casting flame fades out under it")
check(L.eval(P + '.puffs[1].red.vc')[4] == 0 and L.eval(P + '.puffs[4].red.vc')[4] > 0, "the middle puffs catch first; the ends wait for the front")
tick(0.05, 6)
check(L.eval(P + '.halfL.value') == 1 and L.eval(P + '.halfR.value') == 1, "the fronts reach the ends of the burned part")
check(L.eval(P + '.body.alpha') == 0 and L.eval(P + '.smoke1.alpha') == 0, "the casting flame and smoke are gone")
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
check(not L.eval(P + '.puffs[1].red.shown') and L.eval(P + '.body.alpha') == 1 and L.eval(P + '.halfL.value') == 0, "the next cast burns as usual again")
# Drain Life (channel): green, drains back
L.execute('NOWT = 200; CASTS.player = { name = "Drain Life", s = 200000, e = 205000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START')
tick(0.05, 20)
check(abs(L.eval(P + '.bar.value') - 204000) < 1, "a channel burns back toward the crest")
vc = L.eval(P + '.glow.vc'); check(abs(vc[1] - 0.3) < 1e-6 and vc[2] == 1, "Drain Life burns green")
tick(0.05, 79)                                    # to the end of the channel
fire('UNIT_SPELLCAST_CHANNEL_STOP')
check(L.eval(P + '.ending') == "done", "a channel that runs out is done")
tick(0.05, 12)
check(not L.eval(P + '.frame.shown'), "a finished channel flares and fades")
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
check(L.eval(P + '.roll.shown') and L.eval(P + '.smoke1.alpha') == 0 and L.eval(P + '.smoke2a.alpha') == 0, "done: the band of smoke gives way to puffs rolling off")
def rtick(dt=0.05, n=1):
    for _ in range(n): L.execute('%s.roll.scripts.OnUpdate(%s.roll, %f)' % (P, P, dt))
rtick(0.05, 1)
y0 = L.eval(P + '.rollP[6].pts[1][5]'); s0 = L.eval(P + '.rollP[6].w')
# Create All: the next cast starts at once
L.execute('NOWT = NOWT + 0.05; CASTS.player = { name = "Aimed Shot", s = NOWT * 1000, e = NOWT * 1000 + 3000 }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.roll.shown') and L.eval(P + '.smoke1.alpha') == 1, "a cast starting at once burns over the rolling smoke")
rtick(0.05, 8)
check(L.eval(P + '.rollP[6].pts[1][5]') > y0 + 4 and L.eval(P + '.rollP[6].w') > s0, "the puffs rise and swell")
check(L.eval(P + '.rollP[1].w') < L.eval(P + '.rollP[12].w'), "small at the crest end")
check(L.eval(P + '.rollFlash.alpha') == 0, "the finish flash is brief")
rtick(0.05, 10)
check(not L.eval(P + '.roll.shown'), "and they're gone in under a second")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# unknown spell: gold; a teleport: arcane
for name, exp, what in (("Hearthstone", (1, 0.69, 0), "a spell not on the list burns gold"), ("Teleport: Darnassus", (1, 0.5, 1), "teleports burn arcane")):
    L.execute('NOWT = 300; CASTS.player = { name = "%s", s = 300000, e = 310000 }' % name)
    fire('UNIT_SPELLCAST_START')
    vc = L.eval(P + '.glow.vc')
    check(all(abs(vc[i + 1] - exp[i]) < 1e-6 for i in range(3)), what)
    fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# quest taming spells burn nature green; the text sits above the flame
L.execute('NOWT = 350; CASTS.player = { name = "Tame Strigid Screecher", s = 350000, e = 370000, channel = true }')
fire('UNIT_SPELLCAST_CHANNEL_START')
vc = L.eval(P + '.glow.vc'); check(abs(vc[1] - 0.3) < 1e-6 and vc[2] == 1, "quest taming (Tame ...) burns nature green")
np_ = L.eval(P + '.nameFS.pts[1]'); tp = L.eval(P + '.timeFS.pts[1]')
check(np_[1] == "BOTTOMLEFT" and np_[3] == "TOPLEFT" and tp[1] == "BOTTOMRIGHT" and tp[3] == "TOPRIGHT", "name and time sit just above the flame, not on it")
fire('UNIT_SPELLCAST_CHANNEL_STOP'); tick(0.05, 12)
# hidden times: the game's sealed timer drives it, the time shown without reading it
L.execute('CASTS.player = { name = SECRET, s = SECRET, e = SECRET }')
fire('UNIT_SPELLCAST_START')
check(L.eval(P + '.mode') == "timer" and L.eval(P + '.bar.timer') is not None, "hidden times: the game's own timer drives the strip")
tick()
check(L.eval(P + '.timeFS.text') == "1.2", "hidden time left still shown (%s)" % L.eval(P + '.timeFS.text'))
vc = L.eval(P + '.glow.vc'); check(abs(vc[2] - 0.69) < 1e-6, "a hidden name burns gold")
fire('UNIT_SPELLCAST_STOP'); tick(0.05, 12)
# the target: mirrored
T = S + '.target'
check(L.eval(T + '.bar.reverse') == True, "the target's strip fills mirrored, from its crest")
L.execute('NOWT = 400; CASTS.target = { name = "Shadow Bolt", s = 400000, e = 403000 }')
fire('UNIT_SPELLCAST_START', 'target')
L.execute('%s.frame.scripts.OnUpdate(%s.frame, 0.05)' % (T, T))
tc = L.eval(T + '.body.tc'); check(tc[1] > tc[2], "its art is flipped")
vc = L.eval(T + '.glow.vc'); check(vc[1] == 0.5 and vc[3] == 1, "Shadow Bolt in the game's shadow color")
# a new target that isn't casting: gone
L.execute('CASTS.target = nil')
L.execute('CEV.scripts.OnEvent(CEV, "PLAYER_TARGET_CHANGED")')
check(not L.eval(T + '.frame.shown'), "a new target that isn't casting: no strip")
print("ALL OK" if ok else "FAILED")
