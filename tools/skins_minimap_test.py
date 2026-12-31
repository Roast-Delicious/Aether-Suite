# Loads AetherSkins.lua against a mock minimap (frame names from Blizzard's
# Minimap / MinimapCluster, wow-ui-source) and checks what it changes.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local M = {}
local function new(kind, name)
  local o = { kind = kind, name = name, shown = true, alpha = 1, color = {1,1,1}, kids = {}, regs = {},
              scripts = {}, points = {}, w = 0, h = 0, scale = 1, level = 1, mouse = true }
  if name then _G[name] = o end
  return setmetatable(o, { __index = function(t, k)
    local v = M[k]; if v then return v end
    if type(k) == "string" and k:match("^%u") then return function() end end
  end })
end
NEW = new
function M.CreateTexture(s, n, layer, tmpl, sub) local t = new("Texture"); t.parent = s; t.layer = layer; t.sub = sub; s.regs[#s.regs+1] = t; return t end
-- Dec 18: mask textures (the heat and the rays are seen through them in game)
function M.CreateMaskTexture(s) local t = new("MaskTexture"); t.parent = s; return t end
function M.AddMaskTexture(s, m) s.masks = s.masks or {}; s.masks[#s.masks+1] = m end
function M.CreateFontString(s) local t = new("FontString"); t.parent = s; s.regs[#s.regs+1] = t; return t end
function M.GetObjectType(s) return s.kind end
function M.GetRegions(s) return unpack(s.regs) end
function M.GetChildren(s) return unpack(s.kids) end
function M.GetParent(s) return s.parent end
function M.GetName(s) return s.name end
function M.GetDebugName(s) return s.name end
function M.SetTexture(s, x) s.texture = x end
function M.SetColorTexture(s) s.texture = "COLOR" end
function M.SetVertexColor(s, r, g, b, a) s.vc = {r, g, b, a}; s.grad = nil end
function M.SetGradient(s, o, a, b) s.grad = { o, a, b }; s.vc = { a.r, a.g, a.b, a.a } end
function M.SetTextColor(s, r, g, b) s.color = {r, g, b} end
function M.GetTextColor(s) return s.color[1], s.color[2], s.color[3] end
function M.SetAlpha(s, a) s.alpha = a end
function M.SetBlendMode(s, m) s.blend = m end
function M.GetAlpha(s) return s.alpha end
function M.SetRotation(s, r) s.rot = r end
function M.SetTexCoord(s, ...) s.tc = {...} end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.IsShown(s) return s.shown end
function M.SetShown(s, v) s.shown = v and true or false end
function M.EnableMouse(s, v) s.mouse = v end
function M.IsProtected(s) return s.protected or false end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.SetWidth(s, w) s.w = w end
function M.SetHeight(s, h) s.h = h end
function M.GetWidth(s) return s.w end
function M.GetHeight(s) return s.h end
function M.GetSize(s) return s.w, s.h end
function M.GetCenter(s) return s.cx, s.cy end
function M.GetEffectiveScale(s) return s.scale end
function M.GetFrameLevel(s) return s.level end
function M.SetFrameLevel(s, v) s.level = v end
function M.SetPoint(s, ...) s.points[#s.points+1] = {...} end
function M.ClearAllPoints(s) s.points = {} end
function M.SetScript(s, k, f) s.scripts[k] = f end
function M.HookScript(s, k, f) s.scripts[k] = f end
function M.GetHighlightTexture(s) return s.hl end
function M.GetFont(s) return "Fonts\\FRIZQT__.TTF", 12, "" end
function M.SetFont(s, f) s.font = f end
function M.GetStringWidth(s) return s.sw end
function M.SetText(s, t) s.text = t end
function M.GetText(s) return s.text end
function M.SetDrawLayer(s, l, sub) s.dl = { l, sub or 0 } end
function M.SetFrameStrata(s, v) s.strata = v end
function M.SetAllPoints(s, r) s.points = { { "ALL", r } } end
CreateColor = function(r, g, b, a) return { r = r, g = g, b = b, a = a } end
CreateFrame = function(kind, name, parent)
  local f = new("Frame", name); f.parent = parent
  if parent then parent.kids[#parent.kids+1] = f; f.level = (parent.level or 1) + 1 end
  FRAMES = FRAMES or {}; FRAMES[#FRAMES+1] = f
  return f
end
hooksecurefunc = function(obj, name, fn)
  if type(obj) == "string" then local o = _G[obj]; _G[obj] = function(...) local r = {o(...)}; fn(...); return unpack(r) end; return end
  local orig = obj[name]
  obj[name] = function(...) local r = { orig(...) }; fn(...); return unpack(r) end
end
OUT = ""
print = function(...) OUT = OUT .. table.concat({...}, " ") .. "\n" end
strlower, strtrim = string.lower, function(s) return (s:gsub("^%s+", ""):gsub("%s+$", "")) end
TIMERS = {}; AFTER = {}
C_Timer = { NewTicker = function(t, f) TIMERS[#TIMERS+1] = f end, After = function(t, f) AFTER[#AFTER+1] = f end }
GAME = { 12, 0 }
GetGameTime = function() return GAME[1], GAME[2] end
NOW = 100; GetTime = function() return NOW end
WX = nil; C_Weather = { GetCurrentWeather = function() return WX or { type = 0, intensity = 0 } end }
DAY = true
C_DateAndTime = { IsDayTime = function() return DAY end }
GetCVarBool = function() return true end
CALENDAR = 0; ToggleCalendar = function() CALENDAR = CALENDAR + 1 end
SlashCmdList = {}
GameTooltip = setmetatable({ lines = {} }, { __index = function() return function() end end })

-- The minimap: 140 wide, center (1000, 700), Blizzard's ring art on it
UIParent = new("Frame", "UIParent")
Minimap = new("Frame", "Minimap"); Minimap.w, Minimap.h, Minimap.cx, Minimap.cy, Minimap.level = 140, 140, 1000, 700, 2
local border = Minimap:CreateTexture(); border.name = "MinimapCompassTexture"; MinimapCompassTexture = border
MinimapBackdrop = new("Frame", "MinimapBackdrop"); local mb = MinimapBackdrop:CreateTexture(); mb.name = "MinimapBorder"
MinimapCluster = new("Frame", "MinimapCluster")
MinimapCluster.BorderTop = MinimapCluster:CreateTexture(); MinimapCluster.BorderTop.name = "BorderTop"
MinimapCluster.BorderTop.parent = MinimapCluster; MinimapCluster.BorderTop.w, MinimapCluster.BorderTop.h = 175, 16
MinimapZoneText = NEW("FontString", "MinimapZoneText"); MinimapZoneText.color = {1, 0.82, 0}
TimeManagerClockButton = new("Frame", "TimeManagerClockButton"); TimeManagerClockButton:CreateTexture()
TimeManagerClockButton.cx, TimeManagerClockButton.cy, TimeManagerClockButton.w, TimeManagerClockButton.h, TimeManagerClockButton.level = 1065, 812, 40, 16, 6
TimeManagerClockButton.hl = TimeManagerClockButton:CreateTexture()
-- Forever's day/night icon: top-right on the ring (0.72R, 0.73R), 28 wide
local function Kid(parent, name, x, y, w, prot)
  local f = new("Button", name); f.parent = parent; parent.kids[#parent.kids+1] = f
  f.cx, f.cy, f.w, f.h, f.protected = 1000 + x, 700 + y, w, w, prot; return f
end
-- Forever's sun/moon: about 1 o'clock (57 deg), 1.08 map radii out, one level down
HOLDER = Kid(MinimapCluster, "ForeverHolder", 0, 0, 200)
DAYNIGHT = Kid(HOLDER, "ForeverDayNightButton", 41, 63, 30)
-- the zone bar's calendar and the small button under it: further out, left alone
CALBTN = Kid(MinimapCluster, "GameTimeFrame", 58, 101, 24)
-- the top bar: tracking (left), zone name, clock, calendar (right), all on one row
ZONEBTN = Kid(MinimapCluster, "MinimapZoneTextButton", -20, 112, 120); ZONEBTN.h = 16; ZONEBTN.level = 5
MinimapCluster.ZoneTextButton = ZONEBTN
TRACK = Kid(MinimapCluster, "MiniMapTracking", -92, 112, 17); TRACK.level = 5
MinimapCluster.Tracking = TRACK
TRACK.Background = TRACK:CreateTexture()
TRACK.Button = Kid(TRACK, "MiniMapTrackingButton", -92, 112, 13); TRACK.Button.level = 6
TRACKART = TRACK.Button:CreateTexture()
MinimapCluster.IndicatorFrame = Kid(MinimapCluster, "IndicatorFrame", -92, 96, 20)
MinimapCluster.IndicatorFrame.MailFrame = Kid(MinimapCluster.IndicatorFrame, "MailFrame", -92, 96, 20)
MAILICON = MinimapCluster.IndicatorFrame.MailFrame:CreateTexture()
-- the "1" under the calendar: Blizzard's addon compartment
ONEBTN = Kid(MinimapCluster, "AddonCompartmentFrame", 58, 84, 18)
-- Forever's own coordinates under the minimap (/fstack, Nov 24)
MinimapCluster.MinimapContainer = Kid(MinimapCluster, "MinimapContainer", 0, 0, 215)
PCOORDS = Kid(MinimapCluster.MinimapContainer, "PlayerCoords", 0, -80, 60); PCOORDS.h = 14
MinimapCluster.MinimapContainer.PlayerCoords = PCOORDS
PCOORDS.CoordText = PCOORDS:CreateFontString(); PCOORDS.CoordText.text = "32.9, 20.2"; PCOORDS.CoordText.name = "CoordText"
MinimapZoneText.sw = 96
TimeManagerClockTicker = NEW("FontString", "TimeManagerClockTicker"); TimeManagerClockTicker.sw = 34
-- AetherCoords' readout under the map (its API, as AetherCoords provides it)
COORDPILL = NEW("Frame", "AetherCoordsMini"); COORDPILL.shown = true
AetherCoords_MiniUnderMap = function() return COORDPILL.shown and COORDPILL or nil end
HUBBTN = Kid(Minimap, "AetherHubMinimapButton", -55, -48, 31)
PROT = Kid(MinimapCluster, "SomeProtectedButton", 48, 50, 26, true)
ZOOM = Kid(Minimap, "MinimapZoomIn", 76, -12, 24)
''')
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins.lua').read())
def fire(ev):
    L.execute('for _, f in ipairs(FRAMES) do if f.scripts.OnEvent then f.scripts.OnEvent(f, "%s") end end' % ev)
fire("PLAYER_LOGIN")
ok = True
def expect(label, got, want):
    global ok
    good = got == want
    ok &= good
    print(("ok  " if good else "FAIL"), label, got)
def near(a, b, e=0.02): return abs(a - b) <= e
expect("no errors at login", L.eval('OUT'), "")
expect("Blizzard ring hidden", (L.eval('MinimapCompassTexture.alpha'), L.eval('MinimapBackdrop.regs[1].alpha')), (0, 0))
expect("ring made, 2K wide", near(L.eval('AetherSkinsMinimapRing.w'), 2 * 1.2821 * 70, 0.1), True)
# Dec 18: with the glow on the ring is light (mm_ring_light, added), sunlight yellow by day
expect("ring (day): a ring of light, sunlight yellow, .7", (L.eval('AetherSkinsMinimapRing.lit.texture'), [round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())]), ("Interface\\AddOns\\AetherHub\\Media\\mm_ring_light", [1, 0.88, 0.48, 0.7]))
expect("no chevrons (Dec 1 18:29)", L.eval('#AetherSkinsMinimapRing.chevrons'), 0)
R = L.eval('Minimap:GetWidth()') / 2
# Dec 20 12:50 (user: "Let's get rid of the shield and swords"): no emblem at 12
expect("no swords, shield or smoke", (L.eval('AetherSkinsMinimapRing.swords'), L.eval('AetherSkinsMinimapRing.shield'), L.eval('AetherSkinsMinimapRing.smoke')), (None, None, None))
expect("sun button on the ring at the top-right", [round(v, 1) for v in L.eval('{AetherSkinsDayNight.points[1][4], AetherSkinsDayNight.points[1][5]}').values()], [50.3, 51.4])
expect("sun icon, Aether gold", (L.eval('AetherSkinsDayNight.icon.texture'), tuple(round(v, 2) for v in list(L.eval('AetherSkinsDayNight.icon.vc').values())[:3])),
       ("Interface\\AddOns\\AetherHub\\Media\\ico_sun", (1, 0.69, 0)))
expect("Forever's day/night icon hidden", (L.eval('DAYNIGHT.alpha'), L.eval('DAYNIGHT.mouse')), (0, False))
expect("AetherHub's button left alone", L.eval('HUBBTN.alpha'), 1)
expect("protected frame left alone", L.eval('PROT.alpha'), 1)
expect("zoom button left alone", L.eval('ZOOM.alpha'), 1)
expect("calendar button hidden (our sun opens it)", (L.eval('CALBTN.alpha'), L.eval('CALBTN.mouse')), (0, False))
expect("addon compartment ('1') hidden", L.eval('ONEBTN.alpha'), 0)
expect("zone bar art hidden", L.eval('MinimapCluster.BorderTop.alpha'), 0)
# layout 3: the zone + clock pill under the coordinates pill
expect("zone pill made", L.eval('AetherSkinsZonePill ~= nil'), True)
expect("zone pill sits 5 under the coordinates pill", [L.eval('AetherSkinsZonePill.points[1][%d]' % i) for i in (1, 3, 5)], ["TOP", "BOTTOM", -5])
expect("... anchored to the coordinates pill", L.eval('AetherSkinsZonePill.points[1][2] == COORDPILL'), True)
expect("zone name inside the pill, on the left", (L.eval('ZONEBTN.points[1][1]'), L.eval('ZONEBTN.points[1][2] == AetherSkinsZonePill'), L.eval('ZONEBTN.points[1][3]')), ("LEFT", True, "LEFT"))
expect("clock inside the pill, on the right", (L.eval('TimeManagerClockButton.points[1][1]'), L.eval('TimeManagerClockButton.points[1][2] == AetherSkinsZonePill')), ("RIGHT", True))
expect("pill fits the zone name and clock (10 + 96 + 10 + 12 + 34)", (L.eval('AetherSkinsZonePill.w'), L.eval('AetherSkinsZonePill.h')), (162, 20))
expect("pill under the zone name and clock", L.eval('AetherSkinsZonePill.level < ZONEBTN.level and AetherSkinsZonePill.level < TimeManagerClockButton.level'), True)
expect("mail indicator moves beside the pill", (L.eval('MinimapCluster.IndicatorFrame.points[1][1]'), L.eval('MinimapCluster.IndicatorFrame.points[1][2] == AetherSkinsZonePill')), ("RIGHT", True))
ENV = 'MinimapCluster.IndicatorFrame.MailFrame.aetherEnvelope'
expect("mail: our flat envelope on Blizzard's mail frame (Nov 30, A1)", L.eval(ENV + ' ~= nil'), True)
expect("mail: Blizzard's envelope hidden", L.eval('(MAILICON.alpha or 1) == 0'), True)
expect("mail: envelope 30x20, just left of the pill", (L.eval(ENV + '.w'), L.eval(ENV + '.h'), L.eval(ENV + '.points[1][1]'), L.eval(ENV + '.points[1][2] == AetherSkinsZonePill'), L.eval(ENV + '.points[1][3]')), (30, 20, "RIGHT", True, "LEFT"))
L.execute('COORDPILL.shown = false; AetherSkins_PlaceZonePill()')
expect("coordinates off: pill takes its spot just under the ring", (L.eval('AetherSkinsZonePill.points[1][2] == Minimap'), round(L.eval('AetherSkinsZonePill.points[1][5]'), 2)), (True, round(-(70 * 0.066 + 2), 2)))
L.execute('COORDPILL.shown = true; AetherSkins_PlaceZonePill()')
L.execute('ZONEBTN:SetPoint("LEFT", MinimapCluster.BorderTop, "LEFT", 4, 0); for _, f in ipairs(AFTER) do f() end')
expect("Blizzard re-anchors the zone name: back in the pill", L.eval('ZONEBTN.points[1][2] == AetherSkinsZonePill'), True)
# the tracking magnifier on the ring, across from the sun
expect("tracking moved to the ring's top-left", [round(v, 1) for v in (L.eval('TRACK.points[1][4]'), L.eval('TRACK.points[1][5]'))], [-50.3, 51.4])
expect("tracking is sun-button sized", (round(L.eval('TRACK.w'), 1), L.eval('TRACK.Button.points[1][1]')), (20.3, "ALL"))
expect("Blizzard's tracking art hidden, its button still clickable", (L.eval('TRACK.Background.alpha'), L.eval('TRACKART.alpha'), L.eval('TRACK.Button.mouse')), (0, 0, True))
expect("our gold-rimmed disc + flat magnifier in Aether gold (look A)", (L.eval('AetherSkinsTracking.icon.texture')[-9:], tuple(round(v, 2) for v in list(L.eval('AetherSkinsTracking.icon.vc').values())[:3])), ("ico_track", (1, 0.69, 0)))
expect("our art doesn't catch the mouse", L.eval('AetherSkinsTracking.mouse'), False)
expect("Forever's minimap coordinates hidden", (L.eval('PCOORDS.shown'), L.eval('PCOORDS.alpha')), (False, 0))
L.execute('PCOORDS:Show()')
expect("... and stay hidden if the game shows them", L.eval('PCOORDS.shown'), False)
expect("yellow zone text -> Aether gold", tuple(round(v, 2) for v in L.eval('{MinimapZoneText:GetTextColor()}').values()), (1, 0.69, 0))
L.execute('MinimapZoneText:SetTextColor(0.1, 1, 0.1)')
expect("green (friendly) zone text kept", tuple(round(v, 2) for v in L.eval('{MinimapZoneText:GetTextColor()}').values()), (0.1, 1, 0.1))
L.execute('MinimapZoneText:SetTextColor(1, 0.82, 0)')
expect("yellow again -> gold", tuple(round(v, 2) for v in L.eval('{MinimapZoneText:GetTextColor()}').values()), (1, 0.69, 0))
expect("clock art hidden, its highlight kept", (L.eval('TimeManagerClockButton.regs[1].alpha'), L.eval('TimeManagerClockButton.hl.alpha')), (0, 1))
expect("Hub told the ring is up", L.eval('AetherSkins_RingActive'), True)
# night falls: fade out, swap, fade in
L.execute('DAY = false; TIMERS[1]()')
upd = 'local f; for _, x in ipairs(FRAMES) do if x.scripts.OnUpdate and x ~= AetherSkinsMinimapGlow and x ~= AetherSkinsClouds and x ~= AetherSkinsTwilight and x ~= AetherSkinsWeather then f = x end end; return f'
L.execute('FADER = (function() ' + upd + ' end)()')
L.execute('FADER.scripts.OnUpdate(FADER, 0.4)')
expect("fading out: still day (sunlight) ring, half lit", (round(L.eval('AetherSkinsMinimapRing.lit.vc[2]'), 2), round(L.eval('AetherSkinsMinimapRing.lit.alpha'), 2)), (0.88, 0.35))
L.execute('FADER.scripts.OnUpdate(FADER, 0.6)')
expect("swapped to night: silver ring, moon", ([round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())[:3]], L.eval('AetherSkinsDayNight.icon.texture')[-8:]), ([0.81, 0.86, 0.94], "ico_moon"))
L.execute('FADER.scripts.OnUpdate(FADER, 1.0)')
expect("night fully lit, fade done", (L.eval('AetherSkinsMinimapRing.lit.alpha'), L.eval('FADER.scripts.OnUpdate')), (0.05, None))
expect("moon tinted pale", tuple(round(v, 2) for v in list(L.eval('AetherSkinsDayNight.icon.vc').values())[:3]), (0.88, 0.91, 0.96))
# Dec 2: dawn and dusk, half an hour either side of 5:30 and 21:00
TW = 'AetherSkinsTwilight.scripts.OnUpdate(AetherSkinsTwilight, 2)'
GL = 'AetherSkinsMinimapGlow'
L.execute('GAME = {20, 45}; ' + TW)       # dusk, halfway through: amber -> violet
k = L.eval('(AetherSkins_Twilight())'); f = L.eval('select(2, AetherSkins_Twilight())')
expect("20:45 is dusk, a quarter through", (k, round(f, 2)), ("dusk", 0.25))
expect("dusk: day and night looks both showing, weighted", (L.eval(GL + '.day.shown'), L.eval(GL + '.corona.shown'), round(L.eval(GL + '.sunW'), 2)), (True, True, 0.75))
# Dec 19 (user picked T3): two tones, a vertical gradient: the bottom (horizon) behind on the
# path sunlight-amber-red-purple-silver (f*1.3-.3), the top ahead (f*1.3); at f .25 the
# bottom is still nearly sunlight, the top past amber toward red
gr = L.eval('AetherSkinsMinimapRing.lit.grad')
expect("dusk: ring is a vertical gradient", gr is not None and gr[1] == "VERTICAL", True)
expect("dusk: bottom nearly sunlight, top amber going red", ([round(gr[2][k], 2) for k in ('r', 'g', 'b')], [round(gr[3][k], 2) for k in ('r', 'g', 'b')]),
       ([1, 0.87, 0.47], [1, 0.46, 0.14]))
# Dec 20 19:53: a gradient overrode the glow's SetAlpha in game (a thick fiery ring at dusk):
# the glow and heat take one mixed color, never a gradient; only the ring's light has one
expect("dusk: no gradient on the glow or the heat (it overrode their alpha in game)", (L.eval(GL + '.day.grad'), [L.eval(GL + '.heatZ[%d].t.grad' % i) for i in range(1, 7)]), (None, [None] * 6))
vc = [round(v, 2) for v in list(L.eval(GL + '.day.vc').values())[:3]]
expect("dusk: the glow's color is the two tones mixed (sunlight and amber-red)", all(near(vc[i], [1.0, 0.665, 0.305][i], 0.02) for i in range(3)), True)
L.execute('GAME = {21, 20}; ' + TW)
gr = L.eval('AetherSkinsMinimapRing.lit.grad')
expect("21:20: the top has reached night silver, the bottom is purple", ([round(gr[2][k], 2) for k in ('r', 'g', 'b')], [round(gr[3][k], 2) for k in ('r', 'g', 'b')]),
       ([0.71, 0.56, 0.93], [0.81, 0.86, 0.94]))
L.execute('GAME = {20, 45}; ' + TW)
expect("dusk: sun and moon both on the button", (round(L.eval('AetherSkinsDayNight.icon.alpha'), 2), round(L.eval('AetherSkinsDayNight.alt.alpha'), 2), L.eval('AetherSkinsDayNight.alt.shown')), (0.75, 0.25, True))
L.execute('GAME = {5, 0}; ' + TW)
expect("5:00: dawn starts at silver, all night", (L.eval('(AetherSkins_Twilight())'), round(L.eval(GL + '.sunW'), 2), [round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())[:3]]), ("dawn", 0, [0.81, 0.86, 0.94]))
L.execute('GAME = {6, 0}; DAY = true; ' + TW)
expect("6:00: plain day again (no blend, alt icon hidden, sunlight ring)", (L.eval('(AetherSkins_Twilight())'), L.eval(GL + '.sunW'), L.eval('AetherSkinsDayNight.alt.shown'), [round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())[:3]]), (None, None, False, [1, 0.88, 0.48]))
L.execute('GAME = {12, 0}; DAY = false; TIMERS[1](); FADER.scripts.OnUpdate(FADER, 3)')
# Dec 2 08:38: weather. Rain 0.92 at night: the silver leans steel blue, drops, a cloud badge
def mixc(a, b, m): return [round(a[i] + (b[i] - a[i]) * m, 2) for i in range(3)]
SILV, RAIN, SNOW = (206 / 255, 220 / 255, 240 / 255), (120 / 255, 172 / 255, 232 / 255), (225 / 255, 238 / 255, 1)
L.execute('WX = { type = 1, intensity = 0.92 }; ' + TW + '; AetherSkinsWeather.scripts.OnUpdate(AetherSkinsWeather, 0.02)')
m = min(1, 0.35 + 0.65 * 0.92)
# Dec 19 (user picked R3 Downpour + drips): the ring fades to a faint steel line, the sun's and
# moon's light mostly goes, a dark wet shadow and mist take its place
vc = list(L.eval('AetherSkinsMinimapRing.lit.vc').values())
expect("rain: the ring a faint steel line", ([round(v, 2) for v in vc[:3]], round(vc[3], 3)), ([0.61, 0.72, 0.84], round(0.05 + (0.10 - 0.05) * m, 3)))
expect("rain: glow dimmed to %.2f, wet shadow and mist shown" % (1 - 0.92 * m), (round(L.eval(GL + '.wxDim'), 3), L.eval(GL + '.wet.shown'), L.eval(GL + '.mist[1].shown')), (round(1 - 0.92 * m, 3), True, True))
expect("rain: particles shown, cloud badge", (L.eval('AetherSkinsWeather.shown'), L.eval('AetherSkinsDayNight.wx.shown'), L.eval('AetherSkinsDayNight.wx.texture')[-11:]), (True, True, "ico_wx_rain"))
def shown_by(tex):
    return L.eval('(function() local n = 0; for _, r in ipairs({ AetherSkinsWeather:GetRegions() }) do if r.shown and r.texture and r.texture:sub(-%d) == "%s" then n = n + 1 end end; return n end)()' % (len(tex), tex))
nr = lambda k: int(k * (0.25 + 0.75 * 0.92) + 0.5)
expect("rain 0.92: drops on the face, beads, ring beads (%d+%d+%d)" % (nr(40), nr(18), nr(14)), shown_by("fx_drop_dark"), nr(40) + nr(18) + nr(14))
expect("rain 0.92: %d drips under the ring" % nr(26), shown_by("fx_dot"), nr(26))
expect("rain: no clouds over the face any more; the wet face, the ring's sheen",
       (shown_by("mm_cloud_dark"), shown_by("mm_cloud_lit"), shown_by("mm_face"), shown_by("mm_ring_sheen")), (0, 0, 1, 1))
# Dec 20 (C7): the clouds are their own layer over the ring, behind the map
CL = 'AetherSkinsClouds'
def cl_shown(tex):
    return L.eval('(function() local n = 0; for _, r in ipairs({ %s:GetRegions() }) do if r.shown and r.texture and r.texture:sub(-%d) == "%s" then n = n + 1 end end; return n end)()' % (CL, len(tex), tex))
# Dec 30 (B3): rain's clouds are separate pieces that form, drift, and come apart
def storm_state():
    return [dict(x=r[1], y=r[2], w=r[3], a=r[4], lit=r[5], n=r[6], tex=r[7]) for r in (list(q.values()) for q in L.eval(r"""(function() local o = {}
      for _, s in ipairs(AetherSkinsClouds.clouds or {}) do local a, l, k = 0, 0, 0
        for i, t in pairs(s.coats) do if t.shown then k = k + 1; if t.k == 0 then a = a + t.alpha elseif t.k < 3 then l = l + t.alpha end end end
        if k > 0 then local p = s.box.points[#s.box.points]; o[#o + 1] = { 0, p[4], p[5], s.box.w, a, l, s.n, k } end
        s.box.points = { s.box.points[#s.box.points] } end return o end)()""").values())]
L.execute('AetherSkinsClouds.stormSeed = 400')
expect("rain begins: the clouds come in from nothing (0 s, none shown)", len(storm_state()), 0)
L.execute(CL + '.scripts.OnUpdate(' + CL + ', 10)')
st0 = storm_state()
expect("rain: a few separate clouds, no fair-weather ones, no old storm sheet", (3 <= len(st0) <= 12, cl_shown("mm_cloud_puff"), cl_shown("mm_cloud_big"), cl_shown("mm_cloud_storm")), (True, 0, 0, 0))
expect("clouds: over the ring (+4), under the buttons", L.eval(CL + '.level') - L.eval('Minimap.level'), 4)
expect("clouds: every coat masked (outside the map / a quarter of it)", L.eval('(function() for _, r in ipairs({ %s:GetRegions() }) do if r.shown and not (r.masks and #r.masks == 1) then return false end end; return true end)()' % CL), True)
R_ = L.eval('Minimap.w') / 2
st1 = {c['n']: c['x'] for c in st0}
L.execute(CL + '.scripts.OnUpdate(' + CL + ', 2.0)')
mv = [round((c['x'] - st1[c['n']]) / R_, 4) for c in storm_state() if c['n'] in st1]
expect("rain: clouds drift right to left, a map width in 80 s", (len(mv) > 2, set(mv)), (True, {-0.05}))
# ten minutes, 5 frames a second: nobody pops in or out, none above/below the map, never too many pieces
prev, jump, most, high, seen = {}, 0, 0, 0, set()
for i in range(3000):
    L.execute(CL + '.scripts.OnUpdate(' + CL + ', 0.2)')
    cur = {c['n']: c for c in storm_state()}
    for n in set(prev) | set(cur):
        a, b = prev.get(n), cur.get(n); q = b or a
        behind = (abs(q['x']) + .38 * q['w']) ** 2 + (abs(q['y']) + .155 * q['w']) ** 2 < 1.03 * R_ ** 2
        if i and not behind: jump = max(jump, abs((b['a'] if b else 0) - (a['a'] if a else 0)))
    most = max(most, sum(c['tex'] for c in cur.values())); high = max([high] + [abs(c['y']) / R_ for c in cur.values()])
    seen |= set(cur); prev = cur
expect("rain, 10 min: every cloud fades in and out (largest step in 0.2 s: %.3f)" % jump, jump < 0.10, True)    # the quickest fade there is moves .09
expect("rain, 10 min: %d clouds came by, lanes within .7 of the map's middle (%.2f), at most %d pieces drawn" % (len(seen), high, most), (len(seen) > 50, high < 0.7, most <= 60), (True, True, True))
vcs = [list(v.values())[:3] for v in L.eval('(function() local o = {}; for _, s in ipairs(AetherSkinsClouds.clouds) do for i, t in pairs(s.coats) do if t.k == 0 then o[#o + 1] = t.vc end end end return o end)()').values()]
expect("storm bodies: near black, each its own shade", (max(max(v) for v in vcs) <= 0.121, len({round(v[0], 3) for v in vcs}) > 5), (True, True))
# Dec 30 16:28 (C): lightning. An hour of rain, 10 frames a second, then every frame of a strike
L.execute("""LOG, WAS = {}, nil
function SKY() local n = 0; for _, t in ipairs(AetherSkinsClouds.sky or {}) do if t.shown then n = n + 1 end end
  for _, s in ipairs(AetherSkinsClouds.clouds or {}) do for _, t in pairs(s.coats) do if t.k > 2 and t.shown then n = n + 1 end end end return n end
function RUN(sec, dt) local c = AetherSkinsClouds
  for i = 1, math.floor(sec / dt + .5) do c.scripts.OnUpdate(c, dt)
    if c.strike and c.strike ~= WAS then LOG[#LOG + 1] = { c.struck, math.sqrt(c.fx ^ 2 + c.fy ^ 2), c.strike.w0 + c.strike.w1, c.bolt and 1 or 0, c.fx } end
    if WAS and not c.strike and SKY() > 0 then LEFT = true end
    WAS = c.strike end end
RUN(3600, 0.1)""")
log = [list(v.values()) for v in L.eval('LOG').values()]; gaps = [b[0] - a[0] for a, b in zip(log, log[1:])]
expect("lightning, an hour: %d strikes, %.1f to %.1f s apart (mostly 10-25; longer when no cloud is in place)" % (len(log), min(gaps), max(gaps)), (min(gaps) >= 9.9, sum(g <= 25.2 for g in gaps) > .9 * len(gaps), max(gaps) < 60), (True, True, True))
expect("lightning: in a well-formed cloud, clear of the map, on either side", (all(1.05 < v[1] < 1.6 and v[2] > .5 for v in log), .2 < sum(v[4] < 0 for v in log) / len(log) < .8), (True, True))
L.execute('LOG = {}; local g = UIParent.GetWidth; UIParent.GetWidth = function() return Minimap.cx + 1.27 * Minimap.w / 2 end; RUN(3600, 0.1); UIParent.GetWidth = g')
log2 = [list(v.values()) for v in L.eval('LOG').values()]; g2 = [b[0] - a[0] for a, b in zip(log2, log2[1:])]
expect("lightning, a map in the screen's right corner (as his): always on the screen, %d in an hour, up to %.1f s apart, %d%% to the left" % (len(log2), max(g2), 100 * sum(v[4] < 0 for v in log2) / len(log2)), (max(v[4] for v in log2) < 1.151, len(log2) > 150, max(g2) < 60), (True, True, True))
expect("storm clouds: each one's light right above its own dark body", L.eval("""(function() for _, s in ipairs(AetherSkinsClouds.clouds) do local z = -8 + 2 * (s.n % 8)
  for _, t in pairs(s.coats) do if t.k < 3 and not (t.dl[1] == "ARTWORK" and t.dl[2] == z + (t.k > 0 and 1 or 0)) then return false end end end return true end)()"""), True)
expect("lightning: often a bolt, not always (%d of %d)" % (sum(v[3] for v in log), len(log)), .45 < sum(v[3] for v in log) / len(log) < .85, True)
expect("lightning: nothing of it left between strikes", L.eval('LEFT == nil'), True)
L.execute("""TOP, NEAR, FARSIDE, MASKED = 0, 0, 0, true; local c = AetherSkinsClouds; for i = 1, 40 do
  while not c.strike do RUN(0.1, 0.1) end
  while c.strike do RUN(1 / 60, 1 / 60); if c.strike then
    for i, t in ipairs(c.sky) do if t.shown then if i < 5 then TOP = math.max(TOP, t.alpha) end; if not (t.masks and #t.masks == 1) then MASKED = false end end end
    for _, s in ipairs(c.clouds) do for _, t in pairs(s.coats) do if t.k > 2 and t.shown then
      if not (t.masks and #t.masks == 1) then MASKED = false end
      local k = t.k - 2; if s.mirror and k % 2 == 1 then k = 4 - k end           -- where it is from the flash: 1 right, 2 above, 3 left, 4 below
      local d = ({ s.x - c.fx, c.fy - s.y1, c.fx - s.x, s.y1 - c.fy })[k]
      if d > 0 then NEAR = NEAR + 1 else FARSIDE = FARSIDE + 1 end end end end end end end""")
expect("lightning: bright, smooth at 60 frames a second, all masked", (L.eval('TOP') > .6, L.eval('MASKED')), (True, True))
expect("lightning: the clouds round it are lit on the side toward it (%d coats seen)" % L.eval('NEAR'), (L.eval('NEAR') > 500, L.eval('FARSIDE')), (True, 0))
L.execute('while not AetherSkinsClouds.strike do RUN(0.1, 0.1) end; RUN(0.05, 0.05); SlashCmdList.AETHERSKINS("lightning off"); N0 = SKY(); LOG = {}; RUN(300, 0.1)')
expect("/skins lightning off: out at once, five minutes without one, kept in the settings", (L.eval('N0'), L.eval('#LOG'), L.eval('AetherSkinsDB.minimapLightning')), (0, 0, False))
L.execute('SlashCmdList.AETHERSKINS("lightning on"); RUN(60, 0.1)'); expect("/skins lightning on: back", (L.eval('#LOG > 0'), L.eval('AetherSkinsDB.minimapLightning')), (True, None))
L.execute('while not AetherSkinsClouds.strike do RUN(0.1, 0.1) end; RUN(0.05, 0.05); AetherSkins_Clouds("snow")'); expect("rain ends during a strike: all of it goes", (L.eval('SKY()'), L.eval('AetherSkinsClouds.strike')), (0, None))
L.execute('AetherSkins_Clouds("rain"); LOG = {}; local a = AetherSkinsClouds.t; RUN(30, 1 / 30); FIRST = LOG[1] and LOG[1][1] - a'); expect("/skins rain's 30 s show at least one", L.eval('FIRST ~= nil'), True)
expect("rain: drops on the face are masked to the map's circle", L.eval('(function() for _, r in ipairs({ AetherSkinsWeather:GetRegions() }) do if r.texture and r.texture:sub(-12) == "fx_drop_dark" and r.masks then return #r.masks end end end)()'), 1)
L.execute('WX = { type = 2, intensity = 0.5 }; ' + TW + '; AetherSkinsWeather.scripts.OnUpdate(AetherSkinsWeather, 0.02)')
cnt = L.eval('(function() local n = 0; for _, r in ipairs({ AetherSkinsWeather:GetRegions() }) do if r.shown then n = n + 1 end end; return n end)()')
expect("snow 0.5: frosty ring, flake badge, 29 flakes, rain gone", ([round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())[:3]], L.eval('AetherSkinsDayNight.wx.texture')[-11:], cnt),
       (mixc(SILV, SNOW, 0.35 + 0.65 * 0.5), "ico_wx_snow", 29))
L.execute('OUT = ""; SlashCmdList.AETHERSKINS("weather off")')
expect("weather off: nothing shows though it snows", (L.eval('AetherSkinsWeather.shown'), L.eval('AetherSkinsDayNight.wx.shown'), [round(v, 2) for v in list(L.eval('AetherSkinsMinimapRing.lit.vc').values())[:3]]), (False, False, mixc(SILV, SILV, 0)))
L.execute('SlashCmdList.AETHERSKINS("weather on"); WX = nil; ' + TW)
expect("clear: no particles, no badge", (L.eval('AetherSkinsWeather.shown'), L.eval('AetherSkinsDayNight.wx.shown')), (False, False))
L.execute('SlashCmdList.AETHERSKINS("sand")')
expect("/skins sand previews a sandstorm (amber, dust badge)", (L.eval('AetherSkinsWeather.shown'), L.eval('AetherSkinsDayNight.wx.texture')[-11:]), (True, "ico_wx_sand"))
L.execute('NOW = NOW + 31; ' + TW)
expect("... for 30 seconds", L.eval('AetherSkinsWeather.shown'), False)
# without Forever's IsDayTime: the realm clock (5:30-21:00 is day)
L.execute('C_DateAndTime = nil')
for (h, m), want in (((5, 29), False), ((5, 30), True), ((20, 59), True), ((21, 0), False)):
    L.execute('GAME = {%d, %d}' % (h, m))
    expect("clock %02d:%02d is %s" % (h, m, "day" if want else "night"), L.eval('(AetherSkins_API.IsDay())'), want)
# the button opens the calendar
L.execute('AetherSkinsDayNight.scripts.OnClick()')
expect("click: calendar", L.eval('CALENDAR'), 1)
# commands
# a forbidden Blizzard frame on screen (like CommunitiesAddDialog): touching it errors
L.execute('''FORB = NEW("Frame", "CommunitiesAddDialog"); FORB.parent = UIParent; UIParent.kids[#UIParent.kids+1] = FORB
FORB.IsForbidden = function() return true end
FORB.GetRegions = function() error("Attempt to access forbidden object from code tainted by an AddOn") end
FORB.GetChildren = FORB.GetRegions''')
L.execute('OUT = ""; SlashCmdList.AETHERSKINS("debug")')
out = L.eval('OUT')
expect("debug names the replaced icon", "ForeverDayNightButton" in out, True)
expect("debug lists what's near the top-right", "GameTimeFrame (60 deg" in out, True)
expect("debug names the coordinates it hid", "PlayerCoords" in out, True)
expect("debug skips forbidden frames and finishes", "other minimap frames:" in out, True)
expect("debug names the tracking button", "tracking (magnifier on the ring): MiniMapTracking" in out, True)
L.execute('OUT = ""; SlashCmdList.AETHERSKINS("day")')
expect("/skins day previews day", L.eval('OUT').strip().endswith("day (set by /skins)"), True)
L.execute('SlashCmdList.AETHERSKINS("minimap off")')
expect("/skins minimap off saved", L.eval('AetherSkinsDB.minimap'), False)
# Dec 1 07:08: the glow around the map (gold heat by day, white cold by night)
G = 'AetherSkinsMinimapGlow'
expect("glow made, around the map", L.eval(G) is not None and L.eval(G + '.shown') is not False, True)
# Dec 19 22:18 (user picked E1, from a lunar-eclipse photo): at night the map is the moon: a dark
# starry sky painted behind it, a white corona painted over that, a little added shine, a white rim
M = ['sky', 'stars[1]', 'stars[2]', 'corona', 'core', 'shine', 'rim']
expect("night now: the moon's layers shown, no sunlight", (all(L.eval(G + '.%s.shown' % k) for k in M), L.eval(G + '.day.shown')), (True, False))
expect("night: the sky and corona are painted (BLEND), the shine added", (L.eval(G + '.sky.blend'), L.eval(G + '.corona.blend'), L.eval(G + '.rim.blend'), L.eval(G + '.shine.blend')), ("BLEND", "BLEND", "BLEND", "ADD"))
expect("night: a near-black sky, a white core, a gray-white tail", ([round(v, 3) for v in list(L.eval(G + '.sky.vc').values())[:3]], list(L.eval(G + '.core.vc').values())[:3], [round(v, 2) for v in list(L.eval(G + '.corona.vc').values())[:3]]),
       ([0.015, 0.018, 0.03], [1, 1, 1], [0.8, 0.83, 0.88]))
L.execute(G + '.scripts.OnUpdate(' + G + ', 3.0)')
W0 = L.eval(G + '.w')
expect("night: the sky turns (its ragged edge moves), sized 1.5 of 2.2; the corona 1.75; the rim the ring's 1.2821",
       (L.eval(G + '.sky.rot') not in (None, 0), round(L.eval(G + '.sky.w') / W0, 3), round(L.eval(G + '.corona.w') / W0, 3), round(L.eval(G + '.rim.w') / W0, 3)),
       (True, round(1.5 / 2.2, 3), round(1.75 / 2.2, 3), round(1.2821 / 2.2, 3)))
expect("night: strengths as in the mock (Dec 30 C: sky .82, shine .04, rim .16)", (round(L.eval(G + '.sky.alpha'), 2), round(L.eval(G + '.shine.alpha'), 2), round(L.eval(G + '.rim.alpha'), 2)), (0.82, 0.04, 0.16))
s1, s2 = L.eval(G + '.stars[1].alpha'), L.eval(G + '.stars[2].alpha')
expect("night: the two star sheets twinkle apart", round(s1, 3) != round(s2, 3), True)
L.execute('AetherSkins_GlowState(true)')
expect("day: no moon", L.eval(G + '.sky.shown') or L.eval(G + '.corona.shown'), False)
L.execute('AetherSkins_GlowState(false)')
# Dec 21 (user 08:49: "let's get rid of the plasma arcs"): no arcs, no
# eruptions; the sun keeps its glow and heat
expect("no arcs or eruptions made; 6 heat layers", (L.eval(G + '.arcs'), L.eval(G + '.erupt'), L.eval('#' + G + '.heatZ')), (None, None, 6))
L.execute('AetherSkins_GlowState(false)')
expect("night: heat hidden", L.eval(G + '.heatZ[1].t.shown'), False)
L.execute(G + '.scripts.OnUpdate(' + G + ', 1.5)')
L.execute('AetherSkins_GlowState(true); ' + G + '.scripts.OnUpdate(' + G + ', 0.7)')
expect("day: heat shown, the sun's glow lit", (L.eval(G + '.heatZ[1].t.shown'), L.eval(G + '.day.alpha') > 0), (True, True))
for k in range(40): L.execute(G + '.scripts.OnUpdate(' + G + ', 0.5)')
expect("20 s of day run cleanly with no arcs", True, True)
def win(i): tc = list(L.eval(G + '.heatZ[%d].t.tc' % i).values()); return tc[1] - tc[0]
w1 = win(1); L.execute(G + '.scripts.OnUpdate(' + G + ', 0.3)'); w2 = win(1)
expect("heat swells outward: the first layer's window shrank (%.3f -> %.3f)" % (w1, w2), w2 < w1 or w1 > 2.5, True)
expect("heat: the window stays square, around one point", (lambda tc: round(tc[1] - tc[0], 6) == round(tc[3] - tc[2], 6))(list(L.eval(G + '.heatZ[2].t.tc').values())), True)
L.execute('AetherSkins_MinimapGlow(false)')
expect("/skins glow off: hidden, saved", (L.eval(G + '.shown'), L.eval('AetherSkinsDB.minimapGlow')), (False, False))
expect("glow off: the solid ring again (ring_white, plain ring under it)", (L.eval('AetherSkinsMinimapRing.lit.texture').split('\\')[-1], L.eval('AetherSkinsMinimapRing.plain.alpha')), ("ring_white", 1))
L.execute('AetherSkins_MinimapGlow(true)')
expect("back on (nil = on)", (L.eval(G + '.shown'), L.eval('AetherSkinsDB.minimapGlow')), (True, None))
expect("glow on: the ring is light, no solid ring under it", (L.eval('AetherSkinsMinimapRing.lit.texture').split('\\')[-1], L.eval('AetherSkinsMinimapRing.plain.alpha')), ("mm_ring_light", 0))

# Dec 3 (user video 02:32: the halo blinked out for a frame every 2 s): the glow,
# the weather and the ring each have their own level, none tied with the minimap
lv = L.eval('Minimap.level')
expect("glow above the map, ring above the glow", (L.eval(G + '.level') - lv, L.eval('AetherSkinsMinimapRing.level') - lv), (1, 3))
# its art spans 1.75 map radii, so its tails fade out before the edge
expect("glow art spans 2.2 radii (Dec 18: room for the corona)", round(L.eval(G + '.w') / L.eval('Minimap.w'), 2), 2.2)
# the once-a-second check leaves the ring and glow alone unless something changed
L.execute('AetherSkins_TwilightDirty(); AetherSkins_UpdateTwilight(); AetherSkinsMinimapRing.lit.vc = nil; ' + G + '.day.vc = nil; AetherSkins_UpdateTwilight()')
expect("nothing changed: nothing re-applied", (L.eval('AetherSkinsMinimapRing.lit.vc'), L.eval(G + '.day.vc')), (None, None))
L.execute('AetherSkins_TwilightDirty(); AetherSkins_UpdateTwilight()')
expect("marked dirty: applied again", L.eval('AetherSkinsMinimapRing.lit.vc') is not None and L.eval(G + '.day.vc') is not None, True)
# Dec 20 (mock/minimap_sky_clouds.py): fair-weather clouds, day and night: small puffs and big ones
L.execute('AetherSkins_Clouds(nil); AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, 0.1)')
expect("clear: puffs and big clouds, whole and frayed (a shadow coat + 4 lit coats each), no storm", (len(storm_state()),) + (cl_shown("mm_cloud_puff"), cl_shown("mm_cloud_puff_l2"), cl_shown("mm_cloud_big"), cl_shown("mm_cloud_big_l4"), cl_shown("mm_cloud_big_e"), cl_shown("mm_cloud_puff_e_l3"), cl_shown("mm_cloud_storm")), (0, 1, 1, 1, 1, 1, 1, 0))
pa = L.eval('AetherSkins_CloudPalette()')
expect("day colors when it's day", [round(pa[2][i], 2) for i in (1, 2, 3)] in ([1.0, 0.98, 0.94], [0.34, 0.39, 0.5]), True)
sa, sb = 'AetherSkinsClouds.slots.a', 'AetherSkinsClouds.slots.b'
u1a, u1b = L.eval(sa + '.shade.tc[1]'), L.eval(sb + '.shade.tc[1]')
L.execute('AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, 60)')
# the map's width (2 of the layer's 3.2 radii) in 60 s, in art periods: puffs .6 x 2/3.2, big .36 x 2/3.2, x 60/80 in 60 s (80 s a map width)
expect("both drift across the map in 80 s, together on screen", (round((L.eval(sa + '.shade.tc[1]') - u1a) % 1, 3), round((L.eval(sb + '.shade.tc[1]') - u1b) % 1, 3)), (round(0.6 * 2 / 3.2 * 60 / 80, 3), round(0.36 * 2 / 3.2 * 60 / 80, 3)))
v1 = L.eval(sb + '.shade.tc[3]')
L.execute('AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, 60)')
expect("the big clouds wander up/down slowly (new heights as they come out)", abs(L.eval(sb + '.shade.tc[3]') - v1) > 0.01, True)
L.execute('AetherSkins_Clouds("sand")')
expect("sandstorm: no clouds", L.eval('(function() local n = 0; for _, r in ipairs({ AetherSkinsClouds:GetRegions() }) do if r.shown then n = n + 1 end end; return n end)()'), 0)
L.execute('AetherSkins_MinimapGlow(false); AetherSkins_Clouds(nil)')
expect("glow off: clouds hidden", L.eval('AetherSkinsClouds.shown'), False)
L.execute('AetherSkins_MinimapGlow(true); AetherSkins_Clouds(nil)')
# Dec 21 10:13 (user: "TexCoord out of range", 8819 errors in rain): GetTime() is
# the PC's uptime; after ~2 days the rain mist's now/12 left SetTexCoord's range.
# Every clock-driven scroll is wrapped into 0..1 now (the textures tile).
L.execute('WX = { type = 1, intensity = 0.92 }; ' + TW + '; NOW = 183672.0; AetherSkinsWeather.scripts.OnUpdate(AetherSkinsWeather, 0.02)')
mt = [v for k in (1, 2) for v in L.eval(GL + '.mist[%d].tc' % k).values()]
expect("rain at 2 days' uptime: the mist's tex coords stay small (%s)" % [round(v, 2) for v in mt], all(-1 <= v <= 5 for v in mt), True)
expect("the mist is slow and faint (Dec 30)", L.eval(GL + '.mist[1].alpha') < 0.14, True)
T0 = L.eval(CL + '.t'); L.execute('AetherSkins_Clouds(nil)')
L.execute(CL + '.t = 5e6; ' + CL + '.scripts.OnUpdate(' + CL + ', 0.1)')
ct = list(L.eval('AetherSkinsClouds.slots.a.shade.tc').values())
expect("clouds after a very long session: tex coords stay small", all(-1 <= v <= 5 for v in ct), True)
L.execute('NOW = 100; ' + CL + '.t = %r' % T0)
# Dec 30 20:14: rain at dusk (also night, day): the ring stays a faint steel line. In game a
# color's alpha and SetAlpha replace each other, so count whichever came last.
L.execute("""local lit = AetherSkinsMinimapRing.lit; local sa, vc = lit.SetAlpha, lit.SetVertexColor
lit.SetAlpha = function(s, a) sa(s, a); s.eff = a end; lit.SetVertexColor = function(s, r, g, b, a) vc(s, r, g, b, a); s.eff = a or 1 end
GetGameTime = function() return GAME[1], GAME[2] end; C_DateAndTime = nil; AetherSkinsDB.minimapWeather, AetherSkinsDB.minimapGlow = nil, nil
SlashCmdList.AETHERSKINS("auto")
function NIGHTRAIN(k, day) WX = k and { type = 1, intensity = k } or nil; GAME = { day and 23 or 12, 0 }; AetherSkins_CheckDayNow(true); AetherSkins_UpdateTwilight(); GAME = { day and 12 or 23, 0 }; AetherSkins_CheckDayNow(true); AetherSkins_UpdateTwilight(); return lit.eff end""")
expect("night falls in heavy rain: the ring is a faint steel line", round(L.eval('NIGHTRAIN(1, false)'), 3), 0.1)
expect("...by day too", round(L.eval('NIGHTRAIN(1, true)'), 3), 0.1)
L.execute('WX = { type = 1, intensity = 1 }; GAME = { 21, 13 }; AetherSkins_CheckDayNow(true); AetherSkins_UpdateTwilight()')
expect("...and at dusk (21:13 realm time)", round(L.eval('AetherSkinsMinimapRing.lit.eff'), 3), 0.1)
expect("...in light rain, in between", .05 < L.eval('NIGHTRAIN(0.2, false)') < .1, True)
expect("a clear night: a quiet silver line (Dec 30 21:02, C); a clear day as before", (round(L.eval('NIGHTRAIN(nil, false)'), 3), round(L.eval('NIGHTRAIN(nil, true)'), 3)), (0.05, 0.7))
GG = 'AetherSkinsMinimapRing.glow'; moon = lambda: [round(L.eval(GG + '.%s.alpha' % k), 3) for k in ('corona', 'core', 'shine', 'rim')]
L.eval('NIGHTRAIN(nil, false)'); L.execute(GG + ':Paint(0)'); clear = moon(); expect("a clear night's glow: corona, core, shine, rim", clear, [.26, .16, .04, .16])
L.eval('NIGHTRAIN(1, false)'); L.execute(GG + ':Paint(0)'); expect("heavy rain at night: the glow exactly as in 1.33.1", moon(), [.08, .08, .014, .044])
L.eval('NIGHTRAIN(0.1, false)'); L.execute(GG + ':Paint(0)'); expect("light rain is never brighter than a clear night", all(a <= b for a, b in zip(moon(), clear)), True)
L.execute('WX = nil; T = {}; for m = 1225, 1295 do GAME = { math.floor(m / 60), m % 60 }; AetherSkins_CheckDayNow(true); AetherSkins_UpdateTwilight(); T[#T + 1] = AetherSkinsMinimapRing.lit.eff end')
t = list(L.eval('T').values()); expect("a clear dusk: the ring goes from the day's strength to the night's without a jump", (round(t[0], 3), round(t[-1], 3), max(abs(a - b) for a, b in zip(t, t[1:])) < .03), (0.7, 0.05, True))
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
