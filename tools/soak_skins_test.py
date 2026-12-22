# Session soak for AetherSkins windows (user Dec 21 12:43: "I need you to come
# up with a test for the suite. I have random screens reverting to blizz
# default, which then revert to aether upon reload").
#
# The other window tests check one opening. This one plays a long session:
# hundreds of opens and closes of several windows, in and out of combat, tab
# switches, and the things Blizzard's own code does to a window behind our
# back (re-applying its border layout, resetting its art's alpha, showing
# its art again). Show() and HookScript work here (the base mock's don't),
# so every reopen runs the real OnShow path. After EVERY open:
#   - Blizzard's chrome (NineSlice, Bg, TopTileStreaks) is invisible,
#   - our Aether look is there (the B3 trim regions exist),
#   - no error was raised, and nothing went into the swallowed-error log.
# Seeded, so a failure replays the same way; the log names the step.
import sys, random
src = open('skins_windows_test.py').read()
head, rest = src.split("# the shared B3 window look lives in AetherHub")
exec(head)
L.execute(r'''
-- real show/hide and hooks for the soak: Show() runs OnShow and its hooks
-- (patched before AetherSkins loads, so its hooks are real ones)
local idx = getmetatable(UIParent).__index
local _, M = debug.getupvalue(idx, 1)
if type(M) ~= 'table' then _, M = debug.getupvalue(idx, 2) end
M.HookScript = function(s, k, f)
  s.hooks = s.hooks or {}; s.hooks[k] = s.hooks[k] or {}; table.insert(s.hooks[k], f)
end
local function run(s, k)
  if s.scripts and s.scripts[k] then s.scripts[k](s) end
  for _, f in ipairs((s.hooks or {})[k] or {}) do f(s) end
end
M.Show = function(s) if not s.shown then s.shown = true; run(s, "OnShow") end end
M.Hide = function(s) if s.shown then s.shown = false; run(s, "OnHide") end end
M.SetShown = function(s, v) if v then s:Show() else s:Hide() end end
ERRS = {}
geterrorhandler = function() return function(e) ERRS[#ERRS + 1] = tostring(e) end end
''')
exec("# the shared B3 window look lives in AetherHub" + rest.split("ok = True")[0])

ok = True
E = L.eval
def fail(step, msg):
    global ok
    ok = False
    print("FAIL step %d: %s" % (step, msg))

WINS = ["CHAR", "FRIENDS"]
CHROME = ["NineSlice", "Bg", "TopTileStreaks"]

# what Blizzard's own code does to a window while it's open or closed
def blizzard_relayout(w):
    # NineSliceUtil.ApplyLayout / a portrait or tab change: the art comes back
    L.execute('%s.NineSlice:SetAlpha(1); %s.NineSlice:Show()' % (w, w))
def blizzard_bg(w):
    L.execute('%s.Bg:SetAlpha(1); %s.TopTileStreaks:SetAlpha(1)' % (w, w))

def check_open(step, w):
    for k in CHROME:
        a = E('%s.%s.alpha' % (w, k))
        if a not in (0, None):
            fail(step, "%s.%s visible again (alpha %r): Blizzard's look is back" % (w, k, a))
            return
    if not E('%s.aetherTrim ~= nil or %s.regs and (#%s.regs + ((AetherSkins_Windows.lines and AetherSkins_Windows.lines[%s]) and #AetherSkins_Windows.lines[%s].regs or 0)) > 30' % (w, w, w, w, w)):
        fail(step, "%s lost its Aether look" % w)
    n = E('#ERRS')
    if n:
        fail(step, "errors: %s" % E('ERRS[#ERRS]'))
        L.execute('ERRS = {}')
    sw = E('AetherSwallowed and #AetherSwallowed or 0')
    if sw:
        fail(step, "swallowed errors: %s" % E('AetherSwallowed[#AetherSwallowed]'))
        L.execute('AetherSwallowed = {}')

rng = random.Random(1221)
combat = False
for step in range(1, 601):
    w = rng.choice(WINS)
    act = rng.random()
    if act < 0.30:                          # open it (and check)
        L.execute('%s:Hide()' % w)
        L.execute('%s:Show()' % w)
        if not combat:
            check_open(step, w)
    elif act < 0.45:                        # combat starts / ends
        combat = not combat
        L.execute('COMBAT = %s' % ('true' if combat else 'false'))
        if not combat:
            fire("PLAYER_REGEN_ENABLED")
            for x in WINS:
                if E('%s.shown' % x):
                    check_open(step, x)
    elif act < 0.60:                        # Blizzard re-applies the border layout
        blizzard_relayout(w)
    elif act < 0.70:                        # ...or resets the background art
        blizzard_bg(w)
    elif act < 0.80:                        # a tab switch while open
        L.execute('if %s.shown then PanelTemplates_SelectTab(TAB2); PanelTemplates_DeselectTab(TAB1) end' % w)
    else:                                   # close it
        L.execute('%s:Hide()' % w)
    if not ok:
        break
# end of session: out of combat, every window opened once more must look right
L.execute('COMBAT = false'); fire("PLAYER_REGEN_ENABLED")
for w in WINS:
    L.execute('%s:Hide(); %s:Show()' % (w, w))
    check_open(999, w)
# a failure on the window path is no longer silent: it reaches the Aether error report
L.execute('RECORDED = {}; AetherHub_RecordError = function(kind, text) RECORDED[#RECORDED + 1] = kind .. "|" .. text end; AetherSwallowed = {}')
L.execute('AetherSkins_Windows.Caught("style button", function() error("boom at 0x1f2e") end)')
rec = E('RECORDED[1]')
if not (rec and rec.startswith("Caught error|AetherSkins style button:") and "boom" in rec and "0x1f2e" not in rec):
    ok = False; print("FAIL a swallowed failure goes to the error report: %r" % rec)
else:
    print("ok   a swallowed failure goes to the error report (%s)" % rec)
print("soak: %d steps" % step)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
