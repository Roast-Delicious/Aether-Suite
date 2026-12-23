-- ==========================================
-- AetherLedger: dungeon maps (Ledger 1.27.0, user Dec 14: "is there a
-- possibility to add dungeon maps, with notable/boss locations shown?";
-- design D picked 06:57, path to a picked boss 06:57, learning 07:17,
-- scope and "Ledger is fine" 07:19). Mockups: mock/dungeon_*.py.
--  * Inside a dungeon, the world map (M) shows the dungeon instead: the
--    real floor (ForeverDB's walking map of the instance), numbered boss
--    markers, the entrance, and quest spots. The quest side lists the
--    bosses and your quests there. World Map puts the normal map back.
--  * Click a boss: gold arrows walk the real way there, from your last
--    kill (or the entrance, or a spot you click: "I'm here"). The game
--    hides your position inside dungeons, so the path can't follow you.
--  * Under the quest tracker, a boss checklist: killed ones checked, the
--    next one in bold. Every dungeon has one; drawn maps so far: Wailing
--    Caverns (AetherLedger_DungeonData.lua, more as the user runs them).
--  * Learning (every character, kept in AetherLedgerDB.dungeonData): the
--    area each boss dies in, which areas lead to which, your kill order
--    (it sets the "next" boss), and bosses our list doesn't have.
--  * "You (about)" (1.27.1, user Dec 14 07:50 "the arrows should disappear as
--    I walk", 07:58 "can we make it learn?"): the game hides your position and
--    facing inside dungeons, not your speed. The dot walks the arrows at your
--    speed (not in fights); the arrows behind it go. It snaps back at each
--    kill, an "I'm here" click, and where an area begins once learned. With no
--    boss picked, the arrows go to the next boss.
-- Kills: ENCOUNTER_END / BOSS_KILL (what ForeverDB's recorder uses in
-- Forever), and after a fight a dead boss in your target (a backup).
-- AetherLedgerDB.dungeonMap / .bossList / .dungeonLearn (nil = on),
-- .dungeonData[instance id], .dungeonRun[character].
-- ==========================================

local GOLD  = { 1, 0.69, 0 }
local BLUE  = { 0.3, 0.65, 1 }
local TXT   = { 0.9, 0.93, 0.96 }
local GRAY  = { 0.6, 0.64, 0.71 }
local DEAD  = { 0.43, 0.46, 0.51 }
local GREEN = { 0.24, 0.78, 0.35 }
local PANEL = { 0.047, 0.078, 0.141 }
local NAVY  = { 0.075, 0.157, 0.29 }
local MEDIA = "Interface\\AddOns\\AetherLedger\\Media\\"

local D = {}
AetherLedger_Dungeon = D

-- ------------------------------------------
-- Settings and saved data
-- ------------------------------------------
local function DB()
    AetherLedgerDB = AetherLedgerDB or {}
    return AetherLedgerDB
end
function D.MapOn() return DB().dungeonMap ~= false end
function D.ListOn() return DB().bossList ~= false end
function D.LearnOn() return DB().dungeonLearn ~= false end
local function CharKey()
    local name = UnitName and UnitName("player") or "?"
    local realm = GetRealmName and GetRealmName() or "?"
    return tostring(name) .. "-" .. tostring(realm)
end
local function IsSecret(v) return issecretvalue and issecretvalue(v) end
local function Now() return (time and time()) or 0 end

-- What we've learned about a dungeon (shared by every character)
local function Learned(inst)
    local db = DB()
    db.dungeonData = db.dungeonData or {}
    local L = db.dungeonData[inst]
    if not L then L = { kills = {}, moves = {}, extra = {} }; db.dungeonData[inst] = L end
    L.kills = L.kills or {}; L.moves = L.moves or {}; L.extra = L.extra or {}
    return L
end
-- This character's run: the bosses killed since you came in
local RUN_GAP = 30 * 60      -- away longer than this: a new run
-- A reset starts a new run too (user Dec 23 07:59: the last run's bosses
-- stayed checked). Three signs, any of them:
--   the game says "<dungeon> has been reset." (whoever sees that message);
--   a mob's GUID names another copy of the dungeon (its zone UID, the 5th
--   part) than this run's mobs did (when the game lets us read it);
--   a boss killed before you came in is alive.
-- r.uid: this run's copy; r.at: when each boss died; r.entered: when you came
-- in; r.name: the dungeon's name in the game's language.
local visit                  -- the run you're inside now: it can't time out
local function EndRun(r)     -- the run that ended teaches its kill order
    if r and r.inst and r.order and #r.order >= 2 and D.LearnOn() then Learned(r.inst).order = r.order end
end
local function Run(inst)
    local db = DB()
    db.dungeonRun = db.dungeonRun or {}
    local k = CharKey()
    local r = db.dungeonRun[k]
    if inst and r and r == visit and r.inst == inst then r.last = Now(); return r end
    if inst and (not r or r.inst ~= inst or Now() - (r.last or 0) > RUN_GAP) then
        EndRun(r)
        r = { inst = inst, last = Now(), killed = {}, order = {} }
        db.dungeonRun[k] = r
    end
    return r
end
-- You're in a fresh copy: what died since you came in stays, the rest goes.
local function FreshCopy(inst, uid)
    local old = Run(inst)
    local at, r = old.at or {}, { inst = inst, last = Now(), killed = {}, order = {}, at = {}, uid = uid, entered = old.entered, name = old.name }
    for _, n in ipairs(old.order or {}) do
        if old.entered and (at[n] or 0) >= old.entered then r.killed[n] = true; r.order[#r.order + 1] = n; r.at[n] = at[n] end
    end
    if #r.order == 0 then EndRun(old) end
    DB().dungeonRun[CharKey()] = r
    visit = r
    D.target, D.cleared = nil, nil
    if D.Retrack then pcall(D.Retrack) end
    if D.Refresh then pcall(D.Refresh) end
end
-- A mob you see: is it in the copy this run is about?
local function CheckCopy(unit)
    local inst = D.Current()
    if not inst then return end
    local r = Run(inst)
    local ok, guid = pcall(UnitGUID, unit)
    if ok and type(guid) == "string" and not IsSecret(guid) then
        local kind, map, uid = guid:match("^(%a+)%-%d+%-%d+%-(%d+)%-(%d+)%-")
        if (kind == "Creature" or kind == "Vehicle") and tonumber(map) == inst then
            if r.uid and r.uid ~= uid then FreshCopy(inst, uid); return end
            r.uid = uid
        end
    end
    local okN, name = pcall(UnitName, unit)
    if not okN or type(name) ~= "string" or IsSecret(name) or not r.killed[name] then return end
    if not r.entered or ((r.at or {})[name] or 0) >= r.entered then return end     -- died on this visit (some bosses are raised again)
    local okD, dead = pcall(UnitIsDead, unit)
    if okD and not IsSecret(dead) and dead == false then FreshCopy(inst, r.uid) end
end
D.CheckCopy = CheckCopy
-- "Wailing Caverns has been reset."
local function ResetMessage(msg)
    if type(msg) ~= "string" or IsSecret(msg) or type(INSTANCE_RESET_SUCCESS) ~= "string" then return end
    local runs = DB().dungeonRun
    local r = runs and runs[CharKey()]
    if not r or D.Current() then return end
    local data = AetherLedger_DungeonBosses and AetherLedger_DungeonBosses[r.inst]
    for _, name in ipairs({ r.name or false, data and data.name or false }) do
        if name and msg == string.format(INSTANCE_RESET_SUCCESS, name) then
            EndRun(r)
            runs[CharKey()] = nil
            return
        end
    end
end

-- ------------------------------------------
-- Which dungeon, which bosses
-- ------------------------------------------
-- instance map id and name while you're in a dungeon or raid
function D.Current()
    if not GetInstanceInfo then return nil end
    local ok, name, kind, _, _, _, _, _, id = pcall(GetInstanceInfo)
    if not ok or (kind ~= "party" and kind ~= "raid") then return nil end
    id = tonumber(id)
    if not id then return nil end
    local data = AetherLedger_DungeonBosses and AetherLedger_DungeonBosses[id]
    return id, (data and data.name) or name
end
-- { { name, level, wing, extra }, ... }: our list (the map's route order),
-- then bosses you killed there that it doesn't have
function D.Bosses(inst)
    local out, seen = {}, {}
    local data = AetherLedger_DungeonBosses and AetherLedger_DungeonBosses[inst]
    if data then
        for _, b in ipairs(data) do
            out[#out + 1] = { name = b[1], level = b[2], wing = b[3] }; seen[b[1]] = true
        end
    end
    local db = DB().dungeonData
    local L = db and db[inst]
    if L and L.extra then
        local names = {}
        for n in pairs(L.extra) do if not seen[n] then names[#names + 1] = n end end
        table.sort(names)
        for _, n in ipairs(names) do out[#out + 1] = { name = n, extra = true } end
    end
    return out
end
-- The boss to do next: your usual order (the last run's), else the list's
function D.Next(inst, killed)
    local bosses = D.Bosses(inst)
    local db = DB().dungeonData
    local order = db and db[inst] and db[inst].order
    if order then
        local known = {}
        for _, b in ipairs(bosses) do known[b.name] = true end
        for _, n in ipairs(order) do
            if known[n] and not killed[n] then return n end
        end
    end
    for _, b in ipairs(bosses) do
        if not killed[b.name] then return b.name end
    end
end
-- Where it usually dies (learned): the area named most often
function D.Area(inst, name)
    local db = DB().dungeonData
    local k = db and db[inst] and db[inst].kills and db[inst].kills[name]
    if not (k and k.areas) then return nil end
    local best, n = nil, 0
    for a, c in pairs(k.areas) do if c > n then best, n = a, c end end
    return best, n
end
-- Your quests for this dungeon: quest log entries under its header, or ours
function D.Quests(name)
    local out = {}
    if not (C_QuestLog and C_QuestLog.GetNumQuestLogEntries and C_QuestLog.GetInfo) then return out end
    local T = AetherLedger_Tracker
    local function Same(h)
        if not h then return false end
        if h == name then return true end
        local a = T and T.DungeonLevels and T.DungeonLevels(h)
        local b = T and T.DungeonLevels and T.DungeonLevels(name)
        return a ~= nil and a == b
    end
    local header
    for i = 1, C_QuestLog.GetNumQuestLogEntries() do
        local info = C_QuestLog.GetInfo(i)
        if info then
            if info.isHeader then header = info.title
            elseif info.questID then
                local qd = AetherLedger_QuestDungeon and AetherLedger_QuestDungeon[info.questID]
                if Same(header) or Same(qd) then
                    local done = C_QuestLog.IsComplete and C_QuestLog.IsComplete(info.questID)
                    out[#out + 1] = { id = info.questID, title = info.title, level = info.level, done = done }
                end
            end
        end
    end
    return out
end

-- ------------------------------------------
-- Learning: kills and moves
-- ------------------------------------------
local LearnPace          -- below ("you (about)")
local lastArea
local Refresh            -- below
local function Kill(name)
    local inst = D.Current()
    if not (inst and type(name) == "string" and name ~= "") then return end
    local r = Run(inst)
    r.last = Now()
    if r.killed[name] and r.entered and ((r.at or {})[name] or 0) < r.entered then
        FreshCopy(inst, r.uid)           -- dead again: it was the last run's kill
        r = Run(inst)
    end
    if r.killed[name] then return end
    r.killed[name] = true
    r.at = r.at or {}; r.at[name] = Now()
    r.order[#r.order + 1] = name
    if D.LearnOn() then
        local L = Learned(inst)
        local k = L.kills[name] or { n = 0, areas = {} }
        L.kills[name] = k
        k.n = (k.n or 0) + 1
        k.areas = k.areas or {}
        local area = GetSubZoneText and GetSubZoneText() or ""
        if area ~= "" and not IsSecret(area) then k.areas[area] = (k.areas[area] or 0) + 1 end
        local known = false
        for _, b in ipairs(D.Bosses(inst)) do if b.name == name then known = true end end
        if not known then L.extra[name] = true end
    end
    if LearnPace then pcall(LearnPace, inst, name) end
    if D.target == name then D.target = nil end
    D.cleared = nil
    D.from = nil           -- a kill is where you are now: the arrows start there
    if D.Retrack then D.Retrack() end
    if Refresh then Refresh() end
end
D.Kill = Kill
local function Moved()
    local inst = D.Current()
    if not inst then lastArea = nil; return end
    local area = GetSubZoneText and GetSubZoneText() or ""
    if IsSecret(area) or area == "" then return end      -- unnamed spots: tunnels between areas
    if lastArea ~= area then
        if lastArea and D.LearnOn() then
            local L = Learned(inst)
            local key = lastArea .. ">" .. area
            L.moves[key] = (L.moves[key] or 0) + 1
        end
        if D.AreaChanged then pcall(D.AreaChanged, inst, lastArea, area) end
        D.area = area
    end
    lastArea = area
end
D.Moved = Moved
-- a boss dead in your target after a fight (backup for the encounter events)
local function TargetCheck()
    local inst = D.Current()
    if not inst then return end
    local ok, name = pcall(UnitName, "target")
    if not ok or not name or IsSecret(name) then return end
    local ok2, dead = pcall(UnitIsDead, "target")
    if not ok2 or not dead or IsSecret(dead) then return end
    for _, b in ipairs(D.Bosses(inst)) do
        if b.name == name then Kill(name); return end
    end
end

-- ------------------------------------------
-- Paths: the dungeon's path network (real walking paths between its spots)
-- ------------------------------------------
local graphs = {}
local function Graph(inst)
    local g = graphs[inst]
    if g ~= nil then return g or nil end
    local m = AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst]
    if not (m and m.nodes and m.edges) then graphs[inst] = false; return nil end
    g = { x = {}, y = {}, z = {}, adj = {} }
    local n = math.floor(#m.nodes / 3)
    for i = 1, n do
        g.x[i], g.y[i], g.z[i] = m.nodes[3 * i - 2], m.nodes[3 * i - 1], m.nodes[3 * i]
        g.adj[i] = {}
    end
    for k = 1, #m.edges - 1, 2 do
        local a, b = m.edges[k], m.edges[k + 1]
        local d = math.sqrt((g.x[a] - g.x[b]) ^ 2 + (g.y[a] - g.y[b]) ^ 2 + (g.z[a] - g.z[b]) ^ 2)
        g.adj[a][#g.adj[a] + 1] = { b, d }
        g.adj[b][#g.adj[b] + 1] = { a, d }
    end
    g.n = n
    graphs[inst] = g
    return g
end
local function Nearest(g, x, y, z)
    local best, bd
    for i = 1, g.n do
        local d = (g.x[i] - x) ^ 2 + (g.y[i] - y) ^ 2 + (z and ((g.z[i] - z) * 2) ^ 2 or 0)
        if not bd or d < bd then best, bd = i, d end
    end
    return best
end
-- from: list of { x, y, z }; to: list of { x, y, z } -> { {x, y}, ... } the way, or nil
function D.Route(inst, from, to)
    local g = Graph(inst)
    if not (g and from and to and #from > 0 and #to > 0) then return nil end
    local dist, prev, done = {}, {}, {}
    local startAt = {}
    for _, p in ipairs(from) do
        local s = Nearest(g, p[1], p[2], p[3])
        if s then dist[s] = 0; startAt[s] = p end
    end
    local goal = {}
    for _, p in ipairs(to) do
        local t = Nearest(g, p[1], p[2], p[3])
        if t then goal[t] = p end
    end
    while true do
        local u, ud
        for i, d in pairs(dist) do
            if not done[i] and (not ud or d < ud) then u, ud = i, d end
        end
        if not u then return nil end
        if goal[u] then
            local way = {}
            local k = u
            while k do table.insert(way, 1, k); k = prev[k] end
            local out = {}
            local s = startAt[way[1]]
            if s then out[#out + 1] = { s[1], s[2] } end
            for _, i in ipairs(way) do out[#out + 1] = { g.x[i], g.y[i] } end
            local e = goal[u]
            out[#out + 1] = { e[1], e[2] }
            return out, ud
        end
        done[u] = true
        for _, e in ipairs(g.adj[u]) do
            local v, w = e[1], e[2]
            if not done[v] and (not dist[v] or ud + w < dist[v]) then dist[v] = ud + w; prev[v] = u end
        end
    end
end
-- where the path starts: "last" (the last kill), "start" (the entrance) or "here" (a map click)
function D.FromSpots(inst)
    local m = AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst]
    if not m then return nil end
    local mode = D.from or "last"
    if mode == "here" and D.here and D.here.inst == inst then
        return { { D.here.x, D.here.y } }, "the spot you picked"
    end
    if mode ~= "start" then
        local r = Run(inst)
        local last = r and r.order[#r.order]
        if last and m.spots[last] then return m.spots[last], last .. " (last kill)" end
    end
    return { m.start }, "the entrance"
end

-- ------------------------------------------
-- "You (about)": where you are along the arrows
-- Learned (dungeonData[inst]): borders["A>B"] = { x, y, n } (where the dot
-- was when the game said you came into B), spots[area] = { x, y, n } (the
-- area's name on the map), pace = { v, n } (how much more you walk than the
-- arrows' length, from kills of the boss they led to; 1 = exactly).
-- ------------------------------------------
local track            -- { inst, target, pts = { { x, y, along }, ... }, len, dist, walked }
function D.Track() return track end
local function Maps(inst) return AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst] end
-- the boss the arrows go to: the one you picked, else the next one (until Clear)
function D.TargetOf(inst)
    if D.target then return D.target end
    if D.cleared then return nil end
    return D.Next(inst, Run(inst).killed)
end
-- start the arrows again: from where you are, as far as we know, to the target
function D.Retrack()
    track = nil
    local inst = D.Current()
    local m = inst and Maps(inst)
    if not m then return end
    local target = D.TargetOf(inst)
    local to = target and m.spots[target]
    if not to then return end
    local route = D.Route(inst, (D.FromSpots(inst)), to)
    if not route or #route < 2 then return end
    local pts, len = {}, 0
    for i, p in ipairs(route) do
        if i > 1 then
            local q = pts[#pts]
            len = len + math.sqrt((p[1] - q[1]) ^ 2 + (p[2] - q[2]) ^ 2)
        end
        pts[#pts + 1] = { p[1], p[2], len }
    end
    track = { inst = inst, target = target, pts = pts, len = len, dist = 0, walked = 0 }
end
-- the spot d yards along the arrows, and the stretch it's on
function D.PointAt(d)
    local pts = track and track.pts
    if not pts then return nil end
    for i = 2, #pts do
        local a, b = pts[i - 1], pts[i]
        if d <= b[3] or i == #pts then
            local L = b[3] - a[3]
            local f = L > 0 and math.max(0, math.min(1, (d - a[3]) / L)) or 1
            return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a, b
        end
    end
    return pts[1][1], pts[1][2], pts[1], pts[1]
end
-- the nearest spot on the arrows to (x, y): yards along, yards off
local function Project(x, y)
    local pts = track and track.pts
    if not pts then return nil end
    local best, off
    for i = 2, #pts do
        local a, b = pts[i - 1], pts[i]
        local vx, vy = b[1] - a[1], b[2] - a[2]
        local L2 = vx * vx + vy * vy
        local f = L2 > 0 and math.max(0, math.min(1, ((x - a[1]) * vx + (y - a[2]) * vy) / L2)) or 0
        local px, py = a[1] + vx * f, a[2] + vy * f
        local d = math.sqrt((x - px) ^ 2 + (y - py) ^ 2)
        if not off or d < off then off, best = d, a[3] + (b[3] - a[3]) * f end
    end
    return best, off
end
local function Avg(t, key, x, y, cap)
    local e = t[key]
    if not e then t[key] = { x, y, 1 }; return end
    local n = math.min(e[3], cap or 20)
    e[1] = (e[1] * n + x) / (n + 1); e[2] = (e[2] * n + y) / (n + 1); e[3] = e[3] + 1
end
local function Pace(inst)
    local db = DB().dungeonData
    local p = db and db[inst] and db[inst].pace
    return (p and p.v) or 1
end
-- walk the dot: your speed, out of fights (pulls aren't walking the arrows)
function D.Step(dt)
    if not track then return end
    if (InCombatLockdown and InCombatLockdown()) or (UnitAffectingCombat and UnitAffectingCombat("player")) then return end
    if not GetUnitSpeed then return end
    local ok, speed = pcall(GetUnitSpeed, "player")
    if not ok or type(speed) ~= "number" or IsSecret(speed) or speed <= 0 then return end
    local yd = speed * dt
    track.walked = track.walked + yd
    track.dist = math.min(track.len, track.dist + yd / Pace(track.inst))
end
-- the game said you came into an area: snap the dot to where that area begins
-- (once learned), else learn where it begins from the dot
function D.AreaChanged(inst, from, to)
    if not (track and track.inst == inst and to and to ~= "") then return end
    local key = (from or "") .. ">" .. to
    local db = DB().dungeonData
    local b = db and db[inst] and db[inst].borders and db[inst].borders[key]
    if b and b[3] >= 2 then
        local d, off = Project(b[1], b[2])
        if d and off < 40 then track.dist = d; return end
    end
    if D.LearnOn() and track.dist > 0 then
        local L = Learned(inst)
        L.borders = L.borders or {}
        local x, y = D.PointAt(track.dist)
        Avg(L.borders, key, x, y)
    end
end
-- now and then: where the dot is while you're in a named area (its label on the map)
function D.Sample(area)
    if not (track and D.LearnOn() and area and area ~= "" and track.dist > 0) then return end
    local L = Learned(track.inst)
    L.spots = L.spots or {}
    local x, y = D.PointAt(track.dist)
    Avg(L.spots, area, x, y, 30)
end
-- a kill of the boss the arrows led to teaches your pace
LearnPace = function(inst, name)
    if not (track and track.inst == inst and track.target == name and D.LearnOn()) then return end
    if track.len < 30 or track.walked <= 0 then return end
    local ratio = track.walked / track.len
    if ratio < 0.7 or ratio > 4 then return end
    local L = Learned(inst)
    local p = L.pace or { v = 1, n = 1 }      -- starts from "you walk the arrows" (one run can't swing it)
    local n = math.min(p.n or 0, 10)
    p.v = (p.v * n + ratio) / (n + 1); p.n = (p.n or 0) + 1
    L.pace = p
end

-- ------------------------------------------
-- Shared bits: fonts, markers
-- ------------------------------------------
local function Font(fs, weight, size)
    local dir = AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-"
    if not pcall(fs.SetFont, fs, dir .. weight .. ".ttf", size, "") then fs:SetFontObject("GameFontNormal") end
end
local function FS(parent, weight, size, color, layer)
    local fs = parent:CreateFontString(nil, layer or "OVERLAY", "GameFontNormal")
    Font(fs, weight, size)
    fs:SetJustifyH("LEFT")
    if color then fs:SetTextColor(color[1], color[2], color[3]) end
    return fs
end
local function Fill(parent, c, a, layer)
    local t = parent:CreateTexture(nil, layer or "BACKGROUND")
    t:SetColorTexture(c[1], c[2], c[3], a or 1)
    return t
end
-- a boss marker: a numbered diamond. state: "live", "next", "dead"; picked = the path's target
local function Marker(parent, size)
    local m = CreateFrame("Button", nil, parent)
    m:SetSize(size + 12, size + 12)
    m.frame = m:CreateTexture(nil, "ARTWORK", nil, 1)
    m.frame:SetTexture(MEDIA .. "dg_ring")
    m.frame:SetPoint("CENTER"); m.frame:SetSize(size + 12, size + 12)
    m.edge = m:CreateTexture(nil, "ARTWORK", nil, 2)
    m.edge:SetTexture(MEDIA .. "dg_diamond")
    m.edge:SetPoint("CENTER"); m.edge:SetSize(size, size)
    m.fill = m:CreateTexture(nil, "ARTWORK", nil, 3)
    m.fill:SetTexture(MEDIA .. "dg_diamond")
    m.fill:SetPoint("CENTER"); m.fill:SetSize(size - 4, size - 4)
    m.check = m:CreateTexture(nil, "ARTWORK", nil, 4)
    m.check:SetTexture(MEDIA .. "dg_check")
    m.check:SetPoint("CENTER"); m.check:SetSize(size - 2, size - 2)
    m.num = FS(m, "Bold", math.max(9, math.floor(size * 0.55)), { 0.03, 0.06, 0.12 })
    m.num:SetJustifyH("CENTER")
    m.num:SetPoint("CENTER", 0, 0)
    function m:SetState(n, state, picked)
        self.num:SetText(n and tostring(n) or "")
        if state == "dead" then
            self.edge:SetVertexColor(0.43, 0.46, 0.51); self.fill:SetVertexColor(0.16, 0.18, 0.22)
            self.check:SetVertexColor(0.6, 0.62, 0.67); self.check:Show(); self.num:Hide()
        else
            self.edge:SetVertexColor(0.86, 0.92, 1); self.fill:SetVertexColor(BLUE[1], BLUE[2], BLUE[3])
            self.check:Hide(); self.num:Show()
        end
        if picked then
            self.frame:SetVertexColor(GOLD[1], GOLD[2], GOLD[3]); self.frame:Show()
        elseif state == "next" then
            self.frame:SetVertexColor(BLUE[1], BLUE[2], BLUE[3]); self.frame:Show()
        else
            self.frame:Hide()
        end
    end
    return m
end
D.Marker = Marker

-- the boss tooltip (map and checklist)
local function BossTip(owner, inst, b, n, killed, hasMap)
    GameTooltip:SetOwner(owner, "ANCHOR_RIGHT")
    GameTooltip:AddLine((n and (n .. ". ") or "") .. b.name, 1, 1, 1)
    if b.level then GameTooltip:AddLine("Level " .. b.level .. (b.wing and ("  ·  " .. b.wing) or ""), GRAY[1], GRAY[2], GRAY[3]) end
    if killed then GameTooltip:AddLine("Killed this run (gray, checked).", GRAY[1], GRAY[2], GRAY[3], true) end
    local area, times = D.Area(inst, b.name)
    if area then
        GameTooltip:AddLine("Dies in " .. area .. (times > 1 and (" (seen " .. times .. " times)") or "")
            .. ", learned from your runs.", BLUE[1], BLUE[2], BLUE[3], true)
    end
    if b.extra then GameTooltip:AddLine("Not in our list: added after you killed it here.", GRAY[1], GRAY[2], GRAY[3], true) end
    local m = AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst]
    if m and m.spots[b.name] and #m.spots[b.name] > 1 then
        GameTooltip:AddLine("Appears at one of these " .. #m.spots[b.name] .. " spots.", GRAY[1], GRAY[2], GRAY[3], true)
    end
    if b.name == "Mutanus the Devourer" then
        GameTooltip:AddLine("Comes at the end of the Disciple of Naralex's escort (the gold ! by the entrance), after the four Fanglords.", GRAY[1], GRAY[2], GRAY[3], true)
    end
    if hasMap and not killed then
        GameTooltip:AddLine("Click: arrows show the way there.", GOLD[1], GOLD[2], GOLD[3])
    end
    GameTooltip:Show()
end

-- ------------------------------------------
-- The boss checklist under the quest tracker
-- ------------------------------------------
local list
local MAX_ROWS = 10
local LIST_W = 236       -- the counter's width: wider ran under the icons right of the tracker (user Dec 14 07:44)
local function BuildList(parent)
    list = CreateFrame("Frame", "AetherLedgerBossList", parent)
    list:SetSize(300, 40)
    list.title = FS(list, "SemiBold", 14, GOLD)
    list.title:SetPoint("TOPLEFT", 0, 0)
    list.count = FS(list, "Regular", 12, GRAY)
    list.count:SetPoint("LEFT", list.title, "RIGHT", 10, 0)
    list.line = Fill(list, GOLD, 0.65, "ARTWORK")
    list.line:SetHeight(2)
    list.line:SetPoint("TOPLEFT", list, "TOPLEFT", -6, -20)
    list.line:SetPoint("TOPRIGHT", list, "TOPRIGHT", 6, -20)
    list.rows = {}
    list.more = FS(list, "Regular", 11, GRAY)
    return list
end
local function ListRow(i)
    local r = list.rows[i]
    if r then return r end
    r = CreateFrame("Button", nil, list)
    r:SetSize(300, 20)
    r.mark = Marker(r, 14)
    r.mark:SetPoint("LEFT", r, "LEFT", -6, 0)
    r.mark:EnableMouse(false)
    r.name = FS(r, "Regular", 13, TXT)
    r.name:SetPoint("LEFT", r, "LEFT", 22, 0)
    r.name:SetShadowColor(0, 0, 0, 0.9); r.name:SetShadowOffset(1, -1)
    r.level = FS(r, "Regular", 12, GRAY)
    r.level:SetJustifyH("RIGHT")
    r.level:SetPoint("RIGHT", r, "RIGHT", 0, 0)
    r:SetScript("OnEnter", function(self) BossTip(self, self.inst, self.boss, self.n, self.killed, self.hasMap) end)
    r:SetScript("OnLeave", function() GameTooltip:Hide() end)
    r:SetScript("OnClick", function(self)
        if self.killed or not self.hasMap then return end
        D.Target(self.boss.name)
        D.OpenMap()
    end)
    list.rows[i] = r
    return r
end
-- anchor: the counter under the tracker, else the lowest quest, else the header
function D.Place(module, anchor)
    local inst, name = D.Current()
    -- no quests on the tracker hides its quest section: hang under the tracker's own header then
    if not (module and module.IsShown and module:IsShown()) then
        local otf = _G.ObjectiveTrackerFrame
        if otf and otf.IsShown and otf:IsShown() then module, anchor = otf, otf.Header end
    end
    if not (inst and D.ListOn() and module and module.IsShown and module:IsShown()) then
        if list then list:Hide() end
        return
    end
    local bosses = D.Bosses(inst)
    if #bosses == 0 then if list then list:Hide() end; return end
    if not list then BuildList(module) end
    if list:GetParent() ~= module then list:SetParent(module) end
    local r = Run(inst)
    local killed = r.killed
    local nextName = D.Next(inst, killed)
    local nKilled = 0
    for _, b in ipairs(bosses) do if killed[b.name] then nKilled = nKilled + 1 end end
    list.title:SetText(name)
    list.count:SetText(nKilled .. " of " .. #bosses .. " bosses")
    -- long lists: the killed ones go first, then the rest up to MAX_ROWS
    local show = {}
    local hideKilled = #bosses > MAX_ROWS
    for i, b in ipairs(bosses) do
        if not (hideKilled and killed[b.name]) then show[#show + 1] = { i, b } end
    end
    local hasMap = AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst] and true or false
    local y = -28
    for k = 1, math.max(#show, #list.rows) do
        local row = ListRow(k)
        local e = k <= MAX_ROWS and show[k]
        if e then
            local i, b = e[1], e[2]
            local dead = killed[b.name] and true or false
            local state = dead and "dead" or (b.name == nextName and "next" or "live")
            row.inst, row.boss, row.n, row.killed, row.hasMap = inst, b, i, dead, hasMap
            row.mark:SetState(i, state, D.target == b.name)
            row.name:SetText(b.name)
            Font(row.name, state == "next" and "SemiBold" or "Regular", 13)
            local c = dead and DEAD or TXT
            row.name:SetTextColor(c[1], c[2], c[3])
            row.level:SetText(b.level and tostring(b.level) or "")
            row:ClearAllPoints()
            row:SetPoint("TOPLEFT", list, "TOPLEFT", 4, y)
            row:SetPoint("RIGHT", list, "RIGHT", 0, 0)
            row:Show()
            y = y - 21
        else
            row:Hide()
        end
    end
    local left = #show - MAX_ROWS
    if left > 0 or hideKilled then
        local parts = {}
        if left > 0 then parts[#parts + 1] = "+" .. left .. " more" end
        if hideKilled and nKilled > 0 then parts[#parts + 1] = nKilled .. " killed, hidden" end
        list.more:SetText(table.concat(parts, "  ·  "))
        list.more:ClearAllPoints()
        list.more:SetPoint("TOPLEFT", list, "TOPLEFT", 4, y - 2)
        list.more:Show()
        y = y - 18
    else
        list.more:Hide()
    end
    list:SetSize(LIST_W, -y + 4)
    list:ClearAllPoints()
    if anchor then
        list:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", (anchor == module.Header) and 6 or 0, -14)
    else
        list:SetPoint("TOPLEFT", module, "BOTTOMLEFT", 6, -14)
    end
    list:Show()
end
-- (redraws where the tracker last put us)
local lastModule, lastAnchor
local function PlaceAgain()
    local m = lastModule or _G.QuestObjectiveTracker
    if m then pcall(D.Place, m, lastAnchor) end
end
function D.PlaceFrom(module, anchor)
    lastModule, lastAnchor = module, anchor
    return D.Place(module, anchor)
end

-- ------------------------------------------
-- The dungeon map (on the world map's canvas) and its quest-side panel
-- ------------------------------------------
local view, side, back
local pins, chevs, extras = {}, {}, {}
local HEAD, FOOT, PAD = 34, 26, 10
-- the quest side's insets: AetherSkins' border sits over the quest log's edges (user Dec 14 07:44:
-- the name was cut at the top, the levels at the right)
local SIDE_L, SIDE_T, SIDE_R = 16, 34, 34
local function MapData(inst) return AetherLedger_DungeonMaps and AetherLedger_DungeonMaps[inst] end
-- world spot -> spot on the view (from its top-left), with the art's scale
local function ToView(m, x, y)
    local s, ox, oy = view.scale, view.ox, view.oy
    return ox + (m.Y1 - y) * m.ppy * s, oy + (m.X1 - x) * m.ppy * s
end
local function FromView(m, px, py)
    local s, ox, oy = view.scale, view.ox, view.oy
    return m.X1 - (py - oy) / (m.ppy * s), m.Y1 - (px - ox) / (m.ppy * s)
end
local function HeadButton(parent, text, color)
    local b = CreateFrame("Button", nil, parent)
    b:SetHeight(22)
    b.text = FS(b, "SemiBold", 13, color or TXT)
    b.text:SetPoint("LEFT", 0, 0)
    b.text:SetText(text)
    b:SetWidth(b.text:GetStringWidth() + 4)
    b:SetScript("OnLeave", function(self) GameTooltip:Hide() end)
    return b
end
local function BuildView()
    local wm = WorldMapFrame
    local sc = wm and wm.ScrollContainer
    if not sc then return false end
    view = CreateFrame("Frame", "AetherLedgerDungeonMap", sc)
    view:SetAllPoints(sc)
    view:SetFrameLevel(sc:GetFrameLevel() + 40)
    view:EnableMouse(true)
    view.bg = Fill(view, PANEL, 1, "BACKGROUND")
    view.bg:SetAllPoints()
    view.art = view:CreateTexture(nil, "BORDER")
    view.head = Fill(view, { 0.04, 0.07, 0.125 }, 1, "ARTWORK")
    view.head:SetPoint("TOPLEFT"); view.head:SetPoint("TOPRIGHT"); view.head:SetHeight(HEAD)
    view.from = HeadButton(view, "From", TXT)
    view.from:SetPoint("TOPLEFT", view, "TOPLEFT", 76, -6)     -- right of Pathfinder's NPCs button (user Dec 14 07:44)
    view.from:SetScript("OnClick", function()
        local order = { last = "start", start = D.here and "here" or "last", here = "last" }
        D.from = order[D.from or "last"] or "last"
        D.Retrack()
        D.Draw()
    end)
    view.from:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOMRIGHT")
        GameTooltip:AddLine("Where the arrows start", 1, 1, 1)
        GameTooltip:AddLine("Click to switch: your last kill, the entrance, or a spot you clicked on the map (\"I'm here\"). The game hides your position inside dungeons, so the arrows can't follow you.", GRAY[1], GRAY[2], GRAY[3], true)
        GameTooltip:Show()
    end)
    view.to = FS(view, "SemiBold", 13, GOLD)
    view.to:SetPoint("TOP", view, "TOP", 40, -11)
    view.clear = HeadButton(view, "Clear  x", GRAY)
    view.clear:SetScript("OnClick", function() D.target = nil; D.cleared = true; D.Retrack(); D.Draw(); PlaceAgain() end)
    view.clear:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:AddLine("Removes the arrows.", 1, 1, 1)
        GameTooltip:AddLine("They come back when you pick a boss or kill one.", GRAY[1], GRAY[2], GRAY[3], true)
        GameTooltip:Show()
    end)
    view.world = HeadButton(view, "World Map", BLUE)
    view.world:SetPoint("TOPRIGHT", view, "TOPRIGHT", -12, -6)
    view.world:SetScript("OnClick", function() D.hidden = D.inst; D.Show(false) end)
    view.world:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT")
        GameTooltip:AddLine("Shows the normal map.", 1, 1, 1)
        GameTooltip:AddLine("Dungeon Map (top right of the map) brings this back.", GRAY[1], GRAY[2], GRAY[3], true)
        GameTooltip:Show()
    end)
    view.clear:SetPoint("RIGHT", view.world, "LEFT", -18, 0)
    view.foot = FS(view, "Regular", 12, GRAY)
    view.foot:SetPoint("BOTTOMLEFT", view, "BOTTOMLEFT", 12, 8)
    view.hint = FS(view, "Regular", 12, GRAY)
    view.hint:SetJustifyH("RIGHT")
    view.hint:SetPoint("BOTTOMRIGHT", view, "BOTTOMRIGHT", -12, 8)
    view.hint:SetText("Click a boss to get there  ·  click the map to say \"I'm here\"")
    view.empty = FS(view, "Regular", 14, GRAY)
    view.empty:SetJustifyH("CENTER")
    view.empty:SetPoint("CENTER")
    view.you = view:CreateTexture(nil, "OVERLAY", nil, 4)
    view.you:SetTexture(MEDIA .. "dg_dot")
    view.you:SetVertexColor(GREEN[1], GREEN[2], GREEN[3])
    view.you:SetSize(12, 12)
    view.youRing = view:CreateTexture(nil, "OVERLAY", nil, 3)
    view.youRing:SetTexture(MEDIA .. "dg_dot")
    view.youRing:SetVertexColor(GREEN[1], GREEN[2], GREEN[3], 0.3)
    view.youRing:SetSize(24, 24)
    view.youText = FS(view, "SemiBold", 11, { 0.55, 0.9, 0.63 })
    view.youText:SetJustifyH("CENTER")
    view.youText:SetText("you (about)")
    view.labels = {}
    view.here = view:CreateTexture(nil, "OVERLAY", nil, 2)
    view.here:SetTexture(MEDIA .. "dg_ring")
    view.here:SetVertexColor(GREEN[1], GREEN[2], GREEN[3])
    view.here:SetSize(16, 16)
    view:SetScript("OnMouseUp", function(self, button)
        if button ~= "LeftButton" then return end
        local m = MapData(D.inst)
        if not (m and self.scale) then return end
        local cx, cy = GetCursorPosition()
        local s = self:GetEffectiveScale()
        local px, py = cx / s - self:GetLeft(), self:GetTop() - cy / s
        if py < HEAD or py > self:GetHeight() - FOOT then return end
        local x, y = FromView(m, px, py)
        D.here = { inst = D.inst, x = x, y = y }
        D.from = "here"
        D.Retrack()
        D.Draw()
    end)
    view:SetScript("OnSizeChanged", function() if view:IsShown() then D.Draw() end end)
    -- moving arrows (only while the map shows a path)
    view.phase = 0
    view:SetScript("OnUpdate", function(self, dt)
        self.phase = (self.phase + dt * 26) % 28
        D.PlaceChevrons()
    end)
    view:Hide()
    -- "Dungeon Map": brings it back after World Map
    back = CreateFrame("Button", nil, sc)
    back:SetFrameLevel(sc:GetFrameLevel() + 41)
    back:SetSize(120, 24)
    back:SetPoint("TOPRIGHT", sc, "TOPRIGHT", -10, -44)
    back.bg = Fill(back, NAVY, 0.95, "BACKGROUND"); back.bg:SetAllPoints()
    back.text = FS(back, "SemiBold", 12, BLUE)
    back.text:SetJustifyH("CENTER"); back.text:SetPoint("CENTER")
    back.text:SetText("Dungeon Map")
    back:SetScript("OnClick", function() D.hidden = nil; D.Show(true) end)
    back:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT")
        GameTooltip:AddLine("Shows this dungeon's map again.", 1, 1, 1)
        GameTooltip:Show()
    end)
    back:SetScript("OnLeave", function() GameTooltip:Hide() end)
    back:Hide()
    return true
end
local function BuildSide()
    local qm = _G.QuestMapFrame
    if not qm then return end
    side = CreateFrame("Frame", "AetherLedgerDungeonSide", qm)
    side:SetAllPoints(qm)
    side:SetFrameLevel((qm.GetFrameLevel and qm:GetFrameLevel() or 1) + 40)
    side:EnableMouse(true)
    side.bg = Fill(side, PANEL, 1, "BACKGROUND"); side.bg:SetAllPoints()
    side.name = FS(side, "SemiBold", 17, GOLD)
    side.name:SetPoint("TOPLEFT", SIDE_L, -SIDE_T)
    side.levels = FS(side, "Regular", 12, GRAY)
    side.levels:SetPoint("LEFT", side.name, "RIGHT", 10, 0)
    side.solo = CreateFrame("Frame", nil, side, "BackdropTemplate")
    side.solo:SetSize(36, 17)
    if side.solo.SetBackdrop then
        side.solo:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        side.solo:SetBackdropColor(0.047, 0.11, 0.2, 0.92)
        side.solo:SetBackdropBorderColor(BLUE[1], BLUE[2], BLUE[3], 1)
    end
    side.solo.text = FS(side.solo, "SemiBold", 11, BLUE)
    side.solo.text:SetPoint("CENTER", 0, 0)
    side.solo.text:SetText("solo")
    side.solo:SetPoint("LEFT", side.levels, "RIGHT", 8, 0)
    side.bossHead = FS(side, "SemiBold", 15, GOLD)
    side.bossHead:SetPoint("TOPLEFT", SIDE_L, -SIDE_T - 34)
    side.bossHead:SetText("Bosses")
    side.rows = {}
    side.div = Fill(side, { 0.24, 0.27, 0.35 }, 1, "ARTWORK"); side.div:SetHeight(1)
    side.qHead = FS(side, "SemiBold", 15, GOLD)
    side.qHead:SetText("Your quests here")
    side.qText = FS(side, "Regular", 12, TXT)
    side.qText:SetSpacing(3)
    side.qText:SetPoint("RIGHT", side, "RIGHT", -SIDE_R, 0)
    side:Hide()
end
local function SideRow(i)
    local r = side.rows[i]
    if r then return r end
    r = CreateFrame("Button", nil, side)
    r:SetHeight(22)
    r:SetPoint("LEFT", side, "LEFT", SIDE_L, 0)
    r:SetPoint("RIGHT", side, "RIGHT", -SIDE_R, 0)
    r.mark = Marker(r, 16)
    r.mark:SetPoint("LEFT", r, "LEFT", -6, 0)
    r.mark:EnableMouse(false)
    r.name = FS(r, "Regular", 13, TXT)
    r.name:SetPoint("LEFT", r, "LEFT", 22, 0)
    r.level = FS(r, "Regular", 12, GRAY)
    r.level:SetJustifyH("RIGHT")
    r.level:SetPoint("RIGHT", r, "RIGHT", 0, 0)
    r:SetScript("OnEnter", function(self) BossTip(self, self.inst, self.boss, self.n, self.killed, true) end)
    r:SetScript("OnLeave", function() GameTooltip:Hide() end)
    r:SetScript("OnClick", function(self) if not self.killed then D.Target(self.boss.name) end end)
    side.rows[i] = r
    return r
end
local function Pin(i)
    local p = pins[i]
    if p then return p end
    p = Marker(view, 20)
    p:SetFrameLevel(view:GetFrameLevel() + 3)
    p:SetScript("OnEnter", function(self) BossTip(self, self.inst, self.boss, self.n, self.killed, true) end)
    p:SetScript("OnLeave", function() GameTooltip:Hide() end)
    p:SetScript("OnClick", function(self) if not self.killed then D.Target(self.boss.name) end end)
    pins[i] = p
    return p
end
local function Extra(i)
    local e = extras[i]
    if e then return e end
    e = CreateFrame("Button", nil, view)
    e:SetSize(22, 22)
    e:SetFrameLevel(view:GetFrameLevel() + 3)
    e.ring = e:CreateTexture(nil, "ARTWORK", nil, 1)
    e.ring:SetTexture(MEDIA .. "dg_diamond"); e.ring:SetAllPoints()
    e.label = FS(e, "Bold", 13, GOLD)
    e.label:SetJustifyH("CENTER"); e.label:SetPoint("CENTER", 0, 0)
    e.sub = FS(e, "SemiBold", 11, GREEN)
    e.sub:SetJustifyH("CENTER"); e.sub:SetPoint("TOP", e, "BOTTOM", 0, -2)
    e:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine(self.title, 1, 1, 1)
        if self.tip then GameTooltip:AddLine(self.tip, GRAY[1], GRAY[2], GRAY[3], true) end
        GameTooltip:Show()
    end)
    e:SetScript("OnLeave", function() GameTooltip:Hide() end)
    extras[i] = e
    return e
end
local function Chev(k)
    local c = chevs[k]
    if not c then
        c = view:CreateTexture(nil, "OVERLAY", nil, 1)
        c:SetTexture(MEDIA .. "dg_chev")
        c:SetVertexColor(GOLD[1], GOLD[2], GOLD[3])
        c:SetSize(15, 15)
        chevs[k] = c
    end
    return c
end
-- the dot and the arrows still ahead of it (every frame while the map shows)
function D.PlaceChevrons()
    local m = MapData(D.inst)
    local k = 0
    if track and m and view.scale and track.inst == D.inst then
        local ypu = 1 / (m.ppy * view.scale)          -- yards per map unit
        local x, y = D.PointAt(track.dist)
        local vx, vy = ToView(m, x, y)
        view.you:ClearAllPoints(); view.you:SetPoint("CENTER", view, "TOPLEFT", vx, -vy); view.you:Show()
        view.youRing:ClearAllPoints(); view.youRing:SetPoint("CENTER", view, "TOPLEFT", vx, -vy); view.youRing:Show()
        view.youText:ClearAllPoints(); view.youText:SetPoint("BOTTOM", view, "TOPLEFT", vx, -vy + 10); view.youText:Show()
        local t = track.dist + (18 + (view.phase or 0)) * ypu
        while t < track.len - 12 * ypu do
            local px, py, a, b = D.PointAt(t)
            local ax, ay = ToView(m, a[1], a[2])
            local bx, by = ToView(m, b[1], b[2])
            px, py = ToView(m, px, py)
            k = k + 1
            local c = Chev(k)
            c:ClearAllPoints()
            c:SetPoint("CENTER", view, "TOPLEFT", px, -py)
            -- the art points right; screen y grows down, SetRotation turns counter-clockwise
            c:SetRotation(-math.atan2(by - ay, bx - ax))
            c:SetAlpha(math.min(1, (t - track.dist) / (40 * ypu)))
            c:Show()
            t = t + 28 * ypu
        end
    else
        view.you:Hide(); view.youRing:Hide(); view.youText:Hide()
    end
    for i = k + 1, #chevs do chevs[i]:Hide() end
end
-- learned area names on the map
local function DrawLabels(m, inst)
    local db = DB().dungeonData
    local spots = db and db[inst] and db[inst].spots
    local k = 0
    if spots then
        for area, e in pairs(spots) do
            if e[3] >= 3 then
                k = k + 1
                local f = view.labels[k]
                if not f then f = FS(view, "SemiBold", 12, { 0.59, 0.64, 0.72 }, "ARTWORK"); f:SetJustifyH("CENTER"); view.labels[k] = f end
                local x, y = ToView(m, e[1], e[2])
                f:ClearAllPoints(); f:SetPoint("CENTER", view, "TOPLEFT", x, -y)
                f:SetText(area); f:Show()
            end
        end
    end
    for i = k + 1, #view.labels do view.labels[i]:Hide() end
end
function D.Draw()
    if not (view and view:IsShown()) then return end
    local inst = D.inst
    local m = MapData(inst)
    local r = Run(inst)
    local killed = r.killed
    local nextName = D.Next(inst, killed)
    if side and side:IsShown() then D.DrawSide() end      -- the side doesn't wait for the map's size
    local W, H = view:GetWidth(), view:GetHeight()
    if not (m and W and W > 10 and H > 10) then return end
    -- the art, fitted between the header and the footer
    local aw, ah = W - 2 * PAD, H - HEAD - FOOT - 2 * PAD
    local s = math.min(aw / m.w, ah / m.h)
    view.scale = s
    view.ox = (W - m.w * s) / 2
    view.oy = HEAD + PAD + (ah - m.h * s) / 2
    view.art:SetTexture(m.tex)
    view.art:SetTexCoord(0, m.w / m.texW, 0, m.h / m.texH)
    view.art:ClearAllPoints()
    view.art:SetPoint("TOPLEFT", view, "TOPLEFT", view.ox, -view.oy)
    view.art:SetSize(m.w * s, m.h * s)
    view.art:Show()
    view.empty:Hide()
    -- bosses (one pin per spot: Lady Anacondra has four)
    local k = 0
    for i, b in ipairs(D.Bosses(inst)) do
        local spots = m.spots[b.name]
        if spots then
            local dead = killed[b.name] and true or false
            local state = dead and "dead" or (b.name == nextName and "next" or "live")
            for _, sp in ipairs(spots) do
                k = k + 1
                local p = Pin(k)
                p.inst, p.boss, p.n, p.killed = inst, b, i, dead
                p:SetState(i, state, D.target == b.name)
                local x, y = ToView(m, sp[1], sp[2])
                p:ClearAllPoints()
                p:SetPoint("CENTER", view, "TOPLEFT", x, -y)
                p:Show()
            end
        end
    end
    for i = k + 1, #pins do pins[i]:Hide() end
    -- the entrance and the escort's start
    local e1 = Extra(1)
    local x, y = ToView(m, m.start[1], m.start[2])
    e1:ClearAllPoints(); e1:SetPoint("CENTER", view, "TOPLEFT", x, -y)
    e1.ring:SetTexture(MEDIA .. "dg_ring"); e1.ring:SetVertexColor(GREEN[1], GREEN[2], GREEN[3])
    e1.label:SetText(""); e1.sub:SetText("Entrance")
    e1.title, e1.tip = "Entrance", "Where you come in."
    e1:Show()
    local n = 1
    for name, sp in pairs(m.extra or {}) do
        n = n + 1
        local e = Extra(n)
        x, y = ToView(m, sp[1], sp[2])
        e:ClearAllPoints(); e:SetPoint("CENTER", view, "TOPLEFT", x, -y)
        e.ring:SetTexture(MEDIA .. "dg_diamond"); e.ring:SetVertexColor(NAVY[1], NAVY[2], NAVY[3])
        e.label:SetText("!"); e.sub:SetText("")
        e.title = name
        e.tip = name == "Disciple of Naralex"
            and "After the four Fanglords (Anacondra, Cobrahn, Pythas and Serpentis), talk to him to start the escort to Naralex. Mutanus the Devourer comes at the end."
            or nil
        e:Show()
    end
    for i = n + 1, #extras do extras[i]:Hide() end
    -- "I'm here"
    if D.from == "here" and D.here and D.here.inst == inst then
        x, y = ToView(m, D.here.x, D.here.y)
        view.here:ClearAllPoints(); view.here:SetPoint("CENTER", view, "TOPLEFT", x, -y); view.here:Show()
    else
        view.here:Hide()
    end
    DrawLabels(m, inst)
    -- header and footer
    if not track or track.inst ~= inst or track.target ~= D.TargetOf(inst) then D.Retrack() end
    D.PlaceChevrons()
    local _, ft = D.FromSpots(inst)
    view.from.text:SetText("From  " .. (ft or "the entrance") .. "  |cff9aa3b5v|r")
    view.from:SetWidth(view.from.text:GetStringWidth() + 4)
    local target = D.TargetOf(inst)
    if target then
        view.to:SetText("To  " .. target .. (D.target and "" or "  |cff9aa3b5(next)|r")
            .. (track and "" or "  |cff9aa3b5(no way found)|r"))
        view.clear:Show()
    else
        view.to:SetText(nextName and ("|cff9aa3b5Next:|r  " .. nextName) or "|cff9aa3b5All bosses done|r")
        view.clear:Hide()
    end
    local last = r.order[#r.order]
    local area = D.area and ("|cff4da6ffYou're in: " .. D.area .. "|r  ·  ") or ""
    view.foot:SetText(area .. (last and ("Last kill: " .. last) or "No kills yet this run"))
end
function D.DrawSide()
    if not (side and side:IsShown()) then return end
    local inst = D.inst
    local T = AetherLedger_Tracker
    local name = AetherLedger_DungeonBosses and AetherLedger_DungeonBosses[inst] and AetherLedger_DungeonBosses[inst].name or (select(2, D.Current()))
    side.name:SetText(name or "")
    local _, low, top
    if T and T.DungeonLevels then _, low, top = T.DungeonLevels(name) end
    side.levels:SetText(low and ("Levels " .. low .. "-" .. top) or "")
    local solo = top and T.SoloOn and T.SoloOn() and T.SoloMargin and UnitLevel and UnitLevel("player") >= top + T.SoloMargin()
    side.solo:SetShown(solo and true or false)
    local r = Run(inst)
    local nextName = D.Next(inst, r.killed)
    local y = -SIDE_T - 62
    local bosses = D.Bosses(inst)
    for i = 1, math.max(#bosses, #side.rows) do
        local row = SideRow(i)
        local b = bosses[i]
        if b then
            local dead = r.killed[b.name] and true or false
            local state = dead and "dead" or (b.name == nextName and "next" or "live")
            row.inst, row.boss, row.n, row.killed = inst, b, i, dead
            row.mark:SetState(i, state, D.target == b.name)
            row.name:SetText(b.name)
            Font(row.name, state == "next" and "SemiBold" or "Regular", 13)
            local c = dead and DEAD or TXT
            row.name:SetTextColor(c[1], c[2], c[3])
            row.level:SetText(b.level and tostring(b.level) or "")
            row:SetPoint("TOP", side, "TOP", 0, y)
            row:Show()
            y = y - 23
        else
            row:Hide()
        end
    end
    side.div:ClearAllPoints()
    side.div:SetPoint("TOPLEFT", side, "TOPLEFT", SIDE_L, y - 8)
    side.div:SetPoint("TOPRIGHT", side, "TOPRIGHT", -SIDE_R, y - 8)
    side.qHead:ClearAllPoints()
    side.qHead:SetPoint("TOPLEFT", side, "TOPLEFT", SIDE_L, y - 22)
    local qs = D.Quests(name)
    local lines = {}
    for _, q in ipairs(qs) do
        local title = tostring(q.title):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
        lines[#lines + 1] = (q.level and ("[" .. q.level .. "] ") or "") .. title .. (q.done and "  |cff40bf40(ready to turn in)|r" or "")
    end
    side.qText:SetText(#lines > 0 and table.concat(lines, "\n") or "|cff9aa3b5None in your quest log.|r")
    side.qText:ClearAllPoints()
    side.qText:SetPoint("TOPLEFT", side, "TOPLEFT", SIDE_L, y - 46)
    side.qText:SetPoint("RIGHT", side, "RIGHT", -SIDE_R, 0)
end
-- show (or hide) the dungeon map on the open world map
function D.Show(on)
    if not view and not BuildView() then return end
    if not side then BuildSide() end
    local inst = D.Current()
    local can = on and inst and MapData(inst) and D.MapOn()
    if can then
        D.inst = inst
        view:Show()
        if side then side:Show() end
        if back then back:Hide() end
        D.Draw()
    else
        view:Hide()
        if side then side:Hide() end
        if back then back:SetShown(inst and MapData(inst) and D.MapOn() and true or false) end
    end
end
function D.OpenMap()
    local inst = D.Current()
    if not (inst and MapData(inst)) then return end
    D.hidden = nil
    if WorldMapFrame and not WorldMapFrame:IsShown() then
        if ToggleWorldMap then pcall(ToggleWorldMap) else pcall(WorldMapFrame.Show, WorldMapFrame) end
    end
    D.Show(true)
end
function D.Target(name)
    D.target = (D.target ~= name) and name or nil
    D.cleared = nil
    D.Retrack()
    if view and view:IsShown() then D.Draw() end
    PlaceAgain()
end

-- everything that shows the bosses, drawn again
Refresh = function()
    PlaceAgain()
    if view and view:IsShown() then D.Draw() end
end
D.Refresh = Refresh

-- forget what the dungeons taught us (Hub, /ledger dungeon forget)
function D.Forget()
    local db = DB()
    db.dungeonData = {}
    Refresh()
end

-- ------------------------------------------
-- Wiring
-- ------------------------------------------
local events = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "ENCOUNTER_END", "BOSS_KILL", "PLAYER_REGEN_ENABLED",
                     "ZONE_CHANGED", "ZONE_CHANGED_INDOORS", "ZONE_CHANGED_NEW_AREA", "QUEST_LOG_UPDATE",
                     "PLAYER_TARGET_CHANGED", "UPDATE_MOUSEOVER_UNIT", "NAME_PLATE_UNIT_ADDED", "CHAT_MSG_SYSTEM" }) do
    pcall(events.RegisterEvent, events, e)
end
events:SetScript("OnEvent", function(_, event, a1, a2, _, _, a5)
    if event == "ENCOUNTER_END" then
        if IsSecret(a2) or IsSecret(a5) then return end   -- name hidden: the target check after the fight finds it
        if a5 == 1 or a5 == true then pcall(Kill, a2) end
    elseif event == "BOSS_KILL" then
        if IsSecret(a2) then return end
        pcall(Kill, a2)
    elseif event == "PLAYER_REGEN_ENABLED" then
        pcall(TargetCheck)
    elseif event == "PLAYER_TARGET_CHANGED" then
        pcall(CheckCopy, "target")
    elseif event == "UPDATE_MOUSEOVER_UNIT" then
        pcall(CheckCopy, "mouseover")
    elseif event == "NAME_PLATE_UNIT_ADDED" then
        if type(a1) == "string" and not IsSecret(a1) then pcall(CheckCopy, a1) end
    elseif event == "CHAT_MSG_SYSTEM" then
        pcall(ResetMessage, a1)
    elseif event == "PLAYER_ENTERING_WORLD" then
        local inst = D.Current()
        lastArea = nil
        visit = nil
        if inst then
            local r = Run(inst)
            r.last = Now()
            if not a2 or not r.entered then r.entered = Now() end      -- (a2: only a /reload)
            local okI, name = pcall(GetInstanceInfo)
            if okI and type(name) == "string" and not IsSecret(name) then r.name = name end
            visit = r
            if D.hidden and D.hidden ~= inst then D.hidden = nil end
            if D.here and D.here.inst ~= inst then D.here = nil; if D.from == "here" then D.from = nil end end
        end
        D.target, D.cleared, D.area = nil, nil, nil
        pcall(Moved)
        pcall(D.Retrack)
        C_Timer.After(1, Refresh)
    elseif event == "QUEST_LOG_UPDATE" then
        if side and side:IsShown() then pcall(D.DrawSide) end
    else
        pcall(Moved)
    end
end)
-- the dot's clock: walks it every 0.1 s, notes the area's spot every 3 s
local ticker = CreateFrame("Frame")
local acc, sample = 0, 0
ticker:SetScript("OnUpdate", function(_, dt)
    if not track then return end
    acc = acc + dt
    if acc < 0.1 then return end
    pcall(D.Step, acc)
    sample = sample + acc
    acc = 0
    if sample >= 3 then
        sample = 0
        local area = GetSubZoneText and GetSubZoneText() or ""
        if not IsSecret(area) then pcall(D.Sample, area) end
    end
end)
-- the map loads on demand: hooked now, at login, and when Blizzard's map addon loads
local mapHooked
local function HookMap()
    if mapHooked or not (WorldMapFrame and WorldMapFrame.HookScript) then return end
    mapHooked = true
    WorldMapFrame:HookScript("OnShow", function()
        local inst = D.Current()
        pcall(D.Show, inst and D.hidden ~= inst)
    end)
end
HookMap()
local loader = CreateFrame("Frame")
pcall(loader.RegisterEvent, loader, "PLAYER_LOGIN")
pcall(loader.RegisterEvent, loader, "ADDON_LOADED")
loader:SetScript("OnEvent", function(_, event, name)
    if event == "PLAYER_LOGIN" or name == "Blizzard_WorldMap" then HookMap() end
end)
