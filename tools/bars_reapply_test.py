# AetherBars (Dec 15): a new Edit Mode layout in use (Copy Settings switches
# it, or you pick one) makes Blizzard place the bars again, so Align's
# places, sizes and panels go back on top. Not while Edit Mode is open, and
# in combat it waits. Runs the real chunk with stubbed helpers.
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/brand/AetherBars/AetherBars.lua').read()
a = src.index('-- A different Edit Mode layout came into use')
b = src.index('f:SetScript("OnEvent", function(_, event, arg1)')
chunk = src[a:b]
ev = src[src.index('    elseif event == "EDIT_MODE_LAYOUTS_UPDATED" then'):]
ev = ev[:ev.index('    elseif event == "PLAYER_REGEN_ENABLED" then')]
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
check('pcall(f.RegisterEvent, f, "EDIT_MODE_LAYOUTS_UPDATED")' in src, "Bars listens for EDIT_MODE_LAYOUTS_UPDATED")
check('QueueReapply()' in ev, "the event queues a reapply")
L.execute(r'''
CALLS={}; local function rec(n) return function() CALLS[#CALLS+1]=n end end
db={}; alignSuspended=false; COMBAT=false; alignPending=false; sizePending=false
InCombatLockdown=function() return COMBAT end
ApplyAll=rec("all"); ApplyAlign=rec("align"); MatchSizes=rec("sizes"); MatchUtilitySizes=rec("util"); LayoutTrims=rec("trims")
TIMERS={}; C_Timer={After=function(_, f) TIMERS[#TIMERS+1]=f end}
function RUN() local t=TIMERS; TIMERS={}; for _,f in ipairs(t) do f() end end
''')
L.execute(chunk.replace('local reapplyQueued', 'reapplyQueued = nil').replace('local function QueueReapply', 'function QueueReapply'))
E = L.eval
L.execute('QueueReapply(); QueueReapply(); QueueReapply()')
check(E('#TIMERS') == 1, "several updates at once: one reapply")
L.execute('RUN()')
check(E('table.concat(CALLS,",")') == "all,align,sizes,util,trims", "reapply: places, align, sizes, panels: " + E('table.concat(CALLS,",")'))
L.execute('CALLS={}; alignSuspended=true; AetherBars_Reapply()')
check(E('#CALLS') == 0, "Edit Mode open: left alone (its OnHide does it)")
L.execute('CALLS={}; alignSuspended=false; COMBAT=true; AetherBars_Reapply()')
check(E('#CALLS') == 0 and E('alignPending') and E('sizePending'), "combat: waits for it to end")
L.execute('CALLS={}; COMBAT=false; db=nil; AetherBars_Reapply()')
check(E('#CALLS') == 0, "before the settings load: nothing")
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
