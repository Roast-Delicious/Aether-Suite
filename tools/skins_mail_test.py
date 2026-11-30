# AetherSkins 1.7.0: the mail envelope's fly-in and 20-minute reminder glow
# (user, Nov 30 08:19-08:59). AetherSkins_Mail.lua on its own, with a small
# mock of frames, timers and the clock.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
NOW = 0; function GetTime() return NOW end
TIMERS = {}; TICKERS = {}
C_Timer = { After = function(t, f) TIMERS[#TIMERS+1] = { at = NOW + t, f = f } end,
            NewTicker = function(t, f) TICKERS[#TICKERS+1] = { every = t, next = NOW + t, f = f } end }
local function Obj()
  local o = { shown = true, alpha = 1, w = 0, h = 0, scripts = {} }
  return setmetatable(o, { __index = function(t, k)
    if k == "Show" then return function(s) s.shown = true end end
    if k == "Hide" then return function(s) s.shown = false end end
    if k == "IsShown" then return function(s) return s.shown end end
    if k == "SetAlpha" then return function(s, a) s.alpha = a end end
    if k == "GetAlpha" then return function(s) return s.alpha end end
    if k == "SetSize" then return function(s, w, h) s.w, s.h = w, h end end
    if k == "SetPoint" then return function(s, ...) s.point = { ... } end end
    if k == "SetScript" then return function(s, n, f) s.scripts[n] = f end end
    if k == "CreateTexture" then return function() return Obj() end end
    if k == "GetFrameLevel" then return function() return 5 end end
    if k == "GetEffectiveScale" then return function() return 1 end end
    if k == "RegisterEvent" then return function(s, e) s.ev = s.ev or {}; s.ev[e] = true end end
    if type(k) == "string" and k:match("^%u") then return function() end end
  end })
end
MakeObj = Obj
FRAMES = {}
function CreateFrame(kind, name, parent) local o = Obj(); o.name = name; FRAMES[#FRAMES+1] = o; if name then _G[name] = o end; return o end
UIParent = Obj(); UIParent.GetWidth = function() return 1920 end; UIParent.GetHeight = function() return 1080 end
Minimap = Obj(); Minimap.GetWidth = function() return 200 end
AetherSkinsZonePill = Obj()
AetherSkinsZonePill.GetLeft = function() return 1700 end
AetherSkinsZonePill.GetBottom = function() return 800 end
AetherSkinsZonePill.GetTop = function() return 820 end
AetherSkinsZonePill.GetParent = function() return UIParent end
MinimapCluster = { IndicatorFrame = { MailFrame = Obj() } }
ENV = Obj(); MinimapCluster.IndicatorFrame.MailFrame.aetherEnvelope = ENV
MAIL = false; function HasNewMail() return MAIL end
COMBAT = false; function InCombatLockdown() return COMBAT end; function UnitAffectingCombat() return COMBAT end
AetherSkinsDB = { minimap = true }
function ADVANCE(sec)    -- move the clock in small steps, running timers, tickers and OnUpdates
  local stop = NOW + sec
  while NOW < stop - 1e-9 do
    NOW = math.min(stop, NOW + 1/30)
    local due = {}
    for i = #TIMERS, 1, -1 do if TIMERS[i].at <= NOW then due[#due+1] = TIMERS[i]; table.remove(TIMERS, i) end end
    for _, t in ipairs(due) do t.f() end
    for _, t in ipairs(TICKERS) do if t.next <= NOW then t.next = t.next + t.every; t.f() end end
    for _, f in ipairs(FRAMES) do if f.shown and f.scripts.OnUpdate then f.scripts.OnUpdate(f, 1/30) end end
  end
end
''')
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins_Mail.lua').read())
L.execute('for _, f in ipairs(FRAMES) do if f.ev and f.ev.UPDATE_PENDING_MAIL then EV = f end end; function FIRE(e, a, b) EV.scripts.OnEvent(EV, e, a, b) end')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
E = L.eval
flying = lambda: bool(E('AetherSkinsMailFly ~= nil and AetherSkinsMailFly.shown'))
glowing = lambda: bool(E('AetherSkinsMailFX ~= nil and AetherSkinsMailFX.shown'))

# 1. real login with mail waiting: UPDATE_PENDING_MAIL during loading doesn't fly; 5 s later it does
L.execute('MAIL = true; FIRE("UPDATE_PENDING_MAIL"); FIRE("PLAYER_ENTERING_WORLD", true, false)')
expect("login: nothing during loading", flying(), False)
L.execute('ADVANCE(5.1)')
expect("login with unread mail: the fly-in plays a few seconds in", flying(), True)
expect("our envelope hidden while the other one flies to it", E('ENV.alpha'), 0)
L.execute('ADVANCE(0.6)')
expect("pop-up: 5x the envelope (150x100), above the middle", (round(E('AetherSkinsMailFly.w')), round(E('AetherSkinsMailFly.h')), E('AetherSkinsMailFly.point[4]'), round(E('AetherSkinsMailFly.point[5]'))), (150, 100, 960, round(1080 * 0.62)))
expect("pop-up: gold, glowing", (E('AetherSkinsMailFly.gold.alpha'), E('AetherSkinsMailFly.glow.alpha') > 0), (1, True))
L.execute('ADVANCE(0.95)')    # end of the flight
expect("landed beside the pill: 30x20-ish (pulse), at the envelope's spot", (E('AetherSkinsMailFly.point[4]'), E('AetherSkinsMailFly.point[5]')), (1700 - 4 - 15, 810))
expect("landed blue (gold faded out)", E('AetherSkinsMailFly.gold.alpha'), 0)
expect("landing flash: the glow is back", E('AetherSkinsMailFly.glow.alpha') > 0.5, True)
L.execute('ADVANCE(1.2)')
expect("then it's done: flyer gone, our envelope back", (flying(), E('ENV.alpha')), (False, 1))

# 2. the reminder: 20 minutes later, while the mail is still unread
L.execute('ADVANCE(19 * 60)')
expect("no reminder before 20 minutes", glowing(), False)
L.execute('ADVANCE(50)')
for _ in range(30 * 20):
    if glowing(): break
    L.execute('ADVANCE(1/30)')
expect("20 minutes on: the reminder glow plays", (glowing(), 1195 <= E('NOW') <= 1215), (True, True))
w0 = E('AetherSkinsMailFX.glow.w')
expect("it starts at 75% of the minimap's width (150)", round(w0), 150)
expect("see-through while big", E('AetherSkinsMailFX.glow.alpha') < 0.45, True)
L.execute('ADVANCE(1.47)')
expect("shrinks to the glow's normal size, full strength", (round(E('AetherSkinsMailFX.glow.w')), E('AetherSkinsMailFX.glow.alpha') > 0.95), (56, True))
L.execute('ADVANCE(1)')
expect("then fades and hides", glowing(), False)

# 3. read the mail: no more reminders
L.execute('MAIL = false; FIRE("UPDATE_PENDING_MAIL"); ADVANCE(21 * 60)')
expect("mail read: no reminder", glowing(), False)

# 4. new mail later, in combat: waits for the fight to end
L.execute('COMBAT = true; MAIL = true; FIRE("UPDATE_PENDING_MAIL"); ADVANCE(1)')
expect("new mail in combat: waits", flying(), False)
L.execute('COMBAT = false; FIRE("PLAYER_REGEN_ENABLED")')
expect("combat over: it flies in", flying(), True)
L.execute('ADVANCE(4)')

# 5. a /reload with mail: no fly-in, the reminder still comes
L.execute('MAIL = true; FIRE("PLAYER_ENTERING_WORLD", false, true); ADVANCE(6)')
expect("/reload: no fly-in", flying(), False)

# 6. switches off
L.execute('MAIL = false; FIRE("UPDATE_PENDING_MAIL"); AetherSkinsDB.mailFly = false; AetherSkinsDB.mailRemind = false')
L.execute('MAIL = true; FIRE("UPDATE_PENDING_MAIL"); ADVANCE(2)')
expect("fly-in switched off: nothing", flying(), False)
L.execute('ADVANCE(21 * 60)')
expect("reminder switched off: nothing", glowing(), False)

# 7. the test buttons
L.execute('PLAYED = AetherSkins_MailRemind(true)')
expect("Play Mail Reminder works on demand", (E('PLAYED'), glowing()), (True, True))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
