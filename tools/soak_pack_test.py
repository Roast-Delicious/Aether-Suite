# Session soak for AetherPack (user Dec 21 12:43: "pack only opened the top
# panel without any bags opening"). Plays a long session: the bag key, bag
# slots, fights starting and ending, bags changing, the pack opened and
# closed hundreds of times. After every open it checks the pack really shows
# your items, not just its frame: out of combat always; in combat whenever
# the pack was laid out before (item buttons can't be made in a fight, so
# AetherPack lays itself out at login, before any fight can start).
# Seeded, so a failure replays the same way; the log names the step.
import sys, random
src = open('pack_swap_lock_test.py').read()
pre, post = src.split("L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())")
exec(pre)
L.execute(r'''
for i = 0, 3 do CreateFrame("Button", "CharacterBag" .. i .. "Slot") end
ERRS = {}
geterrorhandler = function() return function(e) ERRS[#ERRS + 1] = tostring(e) end end
''')
L.execute(open('/home/claude/aether-suite/AetherPack/AetherPack.lua').read())
L.execute('for _,f in ipairs(FR) do if rawget(f,"OnEvent") then EV=f end end; EV.OnEvent(EV,"ADDON_LOADED","AetherPack"); EV.OnEvent(EV,"PLAYER_LOGIN"); OUT={}')
L.execute(r'''
function EVT(e, a) EV.OnEvent(EV, e, a) end
-- how many of the backpack's items have a placed button in the pack (empty
-- slots fold into one "empty" entry by default, so only items count)
function ITEMS_SHOWN()
  local n, want = 0, 0
  for _, it in ipairs(ITEMS[0]) do
    want = want + 1
    local b = _G["AetherPackItem1_" .. it[1]]
    if b and b.pos then n = n + 1 end
  end
  return n, want
end
''')
ok = True
E = L.eval
def fail(step, msg):
    global ok
    ok = False
    print("FAIL step %s: %s" % (step, msg))
def check_items(step, why):
    n, want = E('ITEMS_SHOWN()')
    if not E('AetherPackFrame.shown'):
        fail(step, "%s: the pack didn't open" % why)
    elif n < want:
        fail(step, "%s: the pack opened showing %d of %d backpack items (only its frame)" % (why, n, want))
    if E('#ERRS'):
        fail(step, "errors: %s" % E('ERRS[#ERRS]')); L.execute('ERRS = {}')

# 1. the case the user hit: just logged in, a fight starts, press B
L.execute('Fire(); EVT("PLAYER_REGEN_DISABLED"); COMBAT = true; ToggleAllBags(); Fire()')
check_items("login+fight", "first open of the session, in combat")
L.execute('COMBAT = false; EVT("PLAYER_REGEN_ENABLED"); Fire()')
check_items("login+fight end", "after that fight")
L.execute('ToggleAllBags(); Fire()')   # close

# 2. the long session
rng = random.Random(1221)
combat = False
for step in range(1, 801):
    r = rng.random()
    if r < 0.30:                            # the bag key
        was = E('AetherPackFrame.shown')
        L.execute('ToggleAllBags(); Fire()')
        if not was:
            check_items(step, "bag key%s" % (" in combat" if combat else ""))
    elif r < 0.45:                          # a fight starts or ends
        combat = not combat
        if combat:
            L.execute('EVT("PLAYER_REGEN_DISABLED")')   # comes just before the lockdown
        L.execute('COMBAT = %s' % ('true' if combat else 'false'))
        if not combat:
            L.execute('EVT("PLAYER_REGEN_ENABLED"); Fire()')
            if E('AetherPackFrame.shown'):
                check_items(step, "after a fight, pack open")
    elif r < 0.60:                          # loot / bags change
        L.execute('NOW = NOW + 5; EVT("BAG_UPDATE_DELAYED"); Fire()')
    elif r < 0.70 and not combat:           # a bag slot on the bag bar
        i = rng.randint(0, 1)
        L.execute('local b = _G["CharacterBag%d" .. "Slot"]; if b.PreClick then b.PreClick(b, "LeftButton") end; if b.PostClick then b.PostClick(b, "LeftButton") end; Fire()' % i)
    elif r < 0.80:                          # a vendor or the bank opens the pack
        L.execute('EVT("MERCHANT_SHOW"); Fire()')
        if not combat:
            check_items(step, "vendor")
        L.execute('EVT("MERCHANT_CLOSED"); Fire()')
    else:                                   # time passes
        L.execute('NOW = NOW + 60; Fire()')
    if not ok:
        break
print("soak: %s steps" % step)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
