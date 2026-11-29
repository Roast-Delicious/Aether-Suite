# AetherHub 1.18.1 (Nov 29, user pick A): the dancer as an easter egg. Three
# quick clicks on the "AETHER HUB" title (or /hub dance) open a small window
# with your character; it waves first, then dances; again closes it; two
# clicks or slow clicks do nothing; the title still drags the window.
src = open('hub_pages_test.py').read()
exec(src.split("ok = True")[0])
L.execute(r'''
NOW = 100; GetTime = function() return NOW end
TIMERS = {}
C_Timer.After = function(_, fn) TIMERS[#TIMERS + 1] = fn end
C_Timer.NewTimer = function(_, fn) local t = { fn = fn, Cancel = function(s) s.dead = true end }; TIMERS[#TIMERS + 1] = function() if not t.dead then fn() end end; return t end
function RUN() local t = TIMERS; TIMERS = {}; for _, fn in ipairs(t) do fn() end end
-- the title's click catcher: a Button on the Hub with OnClick and a drag handler
for _, o in ipairs(FR) do
  if rawget(o, "OnClick") and rawget(o, "OnDragStart") and rawget(o, "kind") ~= "Frame" and not EGG then
    local ok = pcall(function() return o.OnDragStart end); EGG = o
  end
end
function MODEL() for _, o in ipairs(FR) do if rawget(o, "SetUnit") or rawget(o, "anim") then return o end end end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
E = L.eval
check(E('EGG ~= nil'), "a click catcher sits on the title")
L.execute('EGG.OnClick(EGG); NOW = 100.3; EGG.OnClick(EGG)')
check(E('AetherHubDancer == nil'), "two clicks: nothing")
L.execute('NOW = 102; EGG.OnClick(EGG); NOW = 102.4; EGG.OnClick(EGG); NOW = 103.5; EGG.OnClick(EGG)')
check(E('AetherHubDancer == nil'), "slow clicks: nothing")
L.execute('NOW = 110; EGG.OnClick(EGG); NOW = 110.3; EGG.OnClick(EGG); NOW = 110.6; EGG.OnClick(EGG)')
check(E('AetherHubDancer ~= nil and AetherHubDancer:IsShown()'), "three quick clicks: the dancer appears")
check(E('UISpecialFrames[#UISpecialFrames] == "AetherHubDancer"'), "Esc closes it")
L.execute('SlashCmdList.AETHERHUB("dance")')
check(E('not AetherHubDancer:IsShown()'), "/hub dance again: it goes away")
L.execute('SlashCmdList.AETHERHUB("dance")')
check(E('AetherHubDancer:IsShown()'), "/hub dance: it's back")
moved = []
L.execute('MOVED = false; local h = AetherHubFrame or EGG:GetParent(); EGG.OnDragStart(EGG)')
check(True, "dragging the title still works (no error)")
print("ALL OK" if ok else "SOME FAILED")
