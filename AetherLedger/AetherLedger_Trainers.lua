-- AetherLedger: new recipes and spells at your trainer.
--
-- (User, Dec 28 04:08-04:11: "Do we know when new recipes become available at
-- a trainer?"; picked C of mock/recipe_reminder.py.) Two quiet lines under
-- the quest tracker when your skill or level opens something new: how many,
-- and the trainer with the shortest trip. They stay until you've trained. Point: the list
-- with prices. Click: directions. Right-click: hidden until the next ones.
-- Class quests you haven't picked up get a line here too, above them.
--
-- Nothing ships with the addon: Forever added hundreds of recipes, so Ledger
-- reads each trainer's own list while its window is open, what you can't
-- learn yet included, and every character on the account shares it. It only
-- reads; the window's filters are never changed.
--
-- AetherLedgerDB.trainers:
--   cat[key][id]    key: a profession ("tailoring") or "class:WARLOCK:Scourge";
--                   id: name, or name|rank. l level, k skill, c cost in copper,
--                   r abilities it needs, by the trainers seen teaching it
--   npcs[name]      map, x, y, side ("A"/"H")
--   chars[who][key] bl, bk: your level and skill when Ledger first saw you with
--                   it (what was open by then isn't news); known, hid, blocked;
--                   visit: your level when a class trainer's window was last open

AetherLedger_Trainers = {}
local T = AetherLedger_Trainers
local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local PREFIX = "|cff4da6ffAetherLedger:|r "
local GOLD, BLUE = { 1, 0.69, 0 }, { 0.3, 0.65, 1 }
local GLYPH = { alchemy = "pr_alchemy", blacksmithing = "pr_blacksmith", enchanting = "pr_enchanting", engineering = "pr_engineering",
    leatherworking = "pr_leather", tailoring = "pr_tailoring", herbalism = "pr_herbalism", mining = "pr_mining", skinning = "pr_skinning",
    cooking = "pr_cooking", firstaid = "pr_firstaid", fishing = "pr_fishing" }
local MAX_ROWS, ROW_H, TIP_DELAY, TIP_MAX = 3, 36, 0.7, 12
local TYPE_CLASS, TYPE_TRADE = 0, 2      -- Enum.TrainerType.General, .Tradeskills

local function Secret(v) return issecretvalue ~= nil and issecretvalue(v) end
local function DB()
    AetherLedgerDB = AetherLedgerDB or {}
    local d = AetherLedgerDB.trainers
    if type(d) ~= "table" then d = {}; AetherLedgerDB.trainers = d end
    d.cat, d.npcs, d.chars = d.cat or {}, d.npcs or {}, d.chars or {}
    return d
end
local function Who() return (UnitName("player") or "?") .. "-" .. ((GetRealmName and GetRealmName()) or "?") end
local function ClassKey()
    local _, class = UnitClass("player")
    local _, race = UnitRace("player")
    return "class:" .. tostring(class) .. ":" .. tostring(race)      -- some spells are one race's only
end
local function Profs()
    local me = AetherHub_Profile and AetherHub_Profile.Get and AetherHub_Profile.Get()
    return me and me.professions or {}
end
local levelNow                            -- UnitLevel lags behind PLAYER_LEVEL_UP
local function Level() return math.max(levelNow or 0, UnitLevel("player") or 1) end
-- Your skill in it, nil when you don't have it. Class: 0.
local function Skill(key)
    if key == ClassKey() then return 0 end
    for _, p in ipairs(Profs()) do if p.key == key then return p.rank or 0 end end
end
local function Mine(key)
    local d = DB()
    local me = d.chars[Who()]
    if not me then me = {}; d.chars[Who()] = me end
    local m = me[key]
    if not m then
        m = { bl = Level(), bk = Skill(key) or 0, known = {}, hid = {}, blocked = {} }
        me[key] = m
    end
    return m
end
local function Wants(key)
    local P = AetherHub_Profile
    return not (P and P.Interest) or P.Interest(key:find("^class:") and "newSpells" or "newRecipes")
end

-- ---------- what's new
-- { { key, name, class, list = { entries, cheapest skill first } } }
local due, dirty = {}, true
local function Due()
    if not dirty then return due end
    dirty, due = false, {}
    local cat, level = DB().cat, Level()
    local keys = { ClassKey() }
    for _, p in ipairs(Profs()) do keys[#keys + 1] = p.key end
    for i, key in ipairs(keys) do
        local skill = Skill(key)
        if cat[key] and skill then
            local m, list = Mine(key), {}
            if Wants(key) then
                for id, e in pairs(cat[key]) do
                    if e.l <= level and e.k <= skill and (e.l > m.bl or e.k > m.bk)
                        and not (m.known[id] or m.hid[id] or m.blocked[id]) then
                        list[#list + 1] = { id = id, e = e }
                    end
                end
            end
            if #list > 0 then
                table.sort(list, function(a, b)
                    if a.e.k ~= b.e.k then return a.e.k < b.e.k end
                    if a.e.l ~= b.e.l then return a.e.l < b.e.l end
                    return a.id < b.id
                end)
                local name = (i == 1) and (UnitClass("player")) or nil
                for _, p in ipairs(Profs()) do if p.key == key then name = p.name end end
                due[#due + 1] = { key = key, name = name, class = i == 1, list = list }
            end
        end
    end
    return due
end

-- ---------- the nearest trainer who teaches one of them
local function World(map, x, y)
    if not (C_Map and C_Map.GetWorldPosFromMapPos and CreateVector2D) then return end
    local ok, land, pos = pcall(C_Map.GetWorldPosFromMapPos, map, CreateVector2D(x, y))
    if ok and land and pos then return land, pos.x, pos.y end
end
local function Here()
    local map = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local pos = map and C_Map.GetPlayerMapPosition and C_Map.GetPlayerMapPosition(map, "player")
    if not pos then return map end
    local x, y = pos:GetXY()
    if Secret(x) or not x then return map end
    return map, x, y
end
local known = {}                          -- key -> trainers on our maps, looked up once
local function OnMaps(item)
    local top = 0
    for _, q in ipairs(item.list) do top = math.max(top, q.e.k) end
    local band = item.class and 0 or (top > 225 and 3 or top > 150 and 2 or 1)
    local at = item.key .. band
    if known[at] then return known[at] end
    local list = {}
    local api = AetherPathfinder_API
    if api and api.Trainers then
        local words, titles
        if item.class then words = { (item.name or "?"):lower() .. " trainer" }
        else
            for _, p in ipairs(AetherHub_Profile and AetherHub_Profile.PROFESSIONS or {}) do
                if p.key == item.key then
                    words = p.words
                    -- lower trainers don't teach the high recipes
                    if p.kind == "craft" then titles = band == 3 and { "artisan", "master" } or band == 2 and { "expert", "artisan", "master" } or nil end
                end
            end
        end
        if words then
            local ok, got = pcall(api.Trainers, words, titles)
            if ok and got then list = got end
        end
    end
    known[at] = list
    return list
end
local function Candidates(item)
    local npcs, side = DB().npcs, (UnitFactionGroup("player") == "Horde") and "H" or "A"
    local list = {}
    for _, q in ipairs(item.list) do
        for who in pairs(q.e.by) do
            local n = npcs[who]
            if n and n.map and (n.side == side or n.side == nil) then list[#list + 1] = { name = who, map = n.map, x = n.x, y = n.y } end
        end
    end
    for _, n in ipairs(OnMaps(item)) do list[#list + 1] = n end
    return list
end
-- In a straight line: who to name until the trips are worked out, or when
-- they can't be.
local function Nearest(item, list)
    list = list or Candidates(item)
    local map, x, y = Here()
    local land, wx, wy
    if x then land, wx, wy = World(map, x, y) end
    local info = map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    local best, score
    for _, n in ipairs(list) do
        local s
        local nl, nx, ny = World(n.map, n.x, n.y)
        if land and nl then s = (nl == land) and math.sqrt((nx - wx) ^ 2 + (ny - wy) ^ 2) or 1e6
        else
            local ni = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(n.map)
            s = (n.map == map) and 1e5 or (info and ni and ni.parentMapID == info.parentMapID) and 5e5 or 1e6
        end
        if not score or s < score then best, score = n, s end
    end
    return best
end
local function MapName(map)
    local i = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    return i and i.name or "?"
end

-- ---------- reading a trainer's list
local open, scanSoon, filterSaid = false, false, false
local RANK_WORDS = { Apprentice = true, Journeyman = true, Expert = true, Artisan = true }
local function Title()
    local ok, d = pcall(function() return C_TooltipInfo and C_TooltipInfo.GetUnit and C_TooltipInfo.GetUnit("npc") end)
    local line = ok and d and d.lines and d.lines[2]
    local s = line and line.leftText
    if s == nil or Secret(s) then return "" end
    return tostring(s):lower()
end
local function ProfByName(name)
    if not name then return end
    name = name:lower()
    for _, p in ipairs(AetherHub_Profile and AetherHub_Profile.PROFESSIONS or {}) do if p.name:lower() == name then return p.key end end
end
-- Which list is this? nil: not one we keep (riding, weapons, pets, portals).
local function KeyOf(kind, n, npc)
    if kind == TYPE_TRADE then
        for i = 1, n do
            local key = ProfByName((GetTrainerServiceSkillReq(i)))
            if key then return key end
        end
        return nil
    elseif kind == TYPE_CLASS then
        local want = (UnitClass("player") or "?"):lower() .. " trainer"
        if Title():find(want, 1, true) then return ClassKey() end
        local api = AetherPathfinder_API
        local ok, list = pcall(function() return api and api.Trainers and api.Trainers({ want }) end)
        for _, t in ipairs(ok and list or {}) do if t.name == npc then return ClassKey() end end
    end
end

-- Bought: it was there to learn and now it's off the list. (With only
-- Available ticked, the list is empty once you've bought everything.)
local offered
local function Bought(npc, key, seen)
    local on = GetTrainerServiceTypeFilter
    if offered and offered.npc == npc and (not on or on("available")) then
        for id in pairs(offered.ids) do if not (seen and seen[id]) then Mine(offered.key).known[id] = true end end
    end
    offered = key and { npc = npc, key = key, ids = {} } or nil
end

local function Scan()
    if not (open and GetNumTrainerServices and GetTrainerServiceInfo) then return end
    local n = GetNumTrainerServices() or 0
    local npc = UnitName("npc")
    if not npc or Secret(npc) then return end
    local kind = C_Trainer and C_Trainer.GetTrainerType and C_Trainer.GetTrainerType()
    local key = KeyOf(kind, n, npc)
    if key and kind == TYPE_CLASS and Mine(key).visit ~= Level() then Mine(key).visit = Level(); T.Changed() end
    if n == 0 then
        if offered then Bought(npc); T.Changed() end
        return
    end
    if not key then return end
    local d, m = DB(), Mine(key)
    local cat = d.cat[key]
    if not cat then cat = {}; d.cat[key] = cat end
    local step = GetTrainerServiceStepIndex and GetTrainerServiceStepIndex()
    local skill, level = Skill(key), Level()
    local seen, whole, free = {}, true, {}
    for i = 1, n do
        local name, state, _, reqLevel, sub = GetTrainerServiceInfo(i)
        if name == nil or name == "" then whole = false            -- still loading; the game tells us when it's in
        elseif i ~= step and state ~= "header" and not (kind == TYPE_TRADE and RANK_WORDS[name:match("^%a+")]) then
            local id = (sub and sub ~= "") and (name .. "|" .. sub) or name
            local sname, srank = GetTrainerServiceSkillReq(i)
            if kind == TYPE_CLASS or sname == nil or ProfByName(sname) == key then
                seen[id] = true
                if state == "available" then free[id] = true end
                local e = cat[id]
                if not e then e = { by = {} }; cat[id] = e end
                e.l, e.k = reqLevel or 0, (kind == TYPE_TRADE and srank) or 0
                e.c = (GetTrainerServiceCost and GetTrainerServiceCost(i)) or e.c
                e.by[npc] = true
                local blocked
                for r = 1, (GetTrainerServiceNumAbilityReq and GetTrainerServiceNumAbilityReq(i)) or 0 do
                    local need, has = GetTrainerServiceAbilityReq(i, r)
                    if need and not has then blocked = blocked or {}; blocked[#blocked + 1] = need end
                end
                e.need = blocked
                m.known[id] = (state == "used") or nil
            end
        end
    end
    if whole then Bought(npc, key, seen); offered.ids = free end
    -- Needs something this trainer doesn't teach (a specialty you didn't take)?
    -- An earlier rank from the same list is fine: you'd learn both.
    local names = {}
    for id in pairs(cat) do names[id:match("^[^|]+")] = true end
    for id in pairs(seen) do
        local e, off = cat[id], nil
        for _, need in ipairs(e.need or {}) do if not names[need:match("^(.-)%s*%(") or need] then off = true end end
        e.need = nil
        m.blocked[id] = off
    end
    -- Already Known is usually filtered out: what this trainer teaches but
    -- doesn't list, you know. Only when the whole list is in, and it's yours.
    local on = GetTrainerServiceTypeFilter
    local both = not on or (on("available") and on("unavailable"))
    if whole and both and skill then
        m.read = true
        for id, e in pairs(cat) do if e.by[npc] and not seen[id] then m.known[id] = true end end
        for id in pairs(T.STARTER[key] or {}) do if not seen[id] and not cat[id] then m.known[id] = true end end
    elseif not both and not filterSaid then
        filterSaid = true
        print(PREFIX .. "to remind you about new recipes and spells, Ledger needs this trainer's whole list. Tick Available and Unavailable in its filter once.")
    end
    local map, x, y = Here()
    if x then d.npcs[npc] = { map = map, x = math.floor(x * 1e4) / 1e4, y = math.floor(y * 1e4) / 1e4,
        side = (UnitFactionGroup("player") == "Horde") and "H" or "A" } end
    T.Changed()
end
T.Scan = Scan
local function ScanSoon()
    if scanSoon or not open then return end
    scanSoon = true
    C_Timer.After(0.3, function() scanSoon = false; if open then Scan() end end)
end

-- ---------- the lines under the tracker
local box, tipWant, tipToken, testing = nil, nil, 0, nil
local function Money(c)
    if not c or c <= 0 then return "free" end
    local g, s, left = math.floor(c / 10000), math.floor(c / 100) % 100, c % 100
    local t = {}
    if g > 0 then t[#t + 1] = g .. "g" end
    if s > 0 then t[#t + 1] = s .. "s" end
    if left > 0 then t[#t + 1] = left .. "c" end
    return table.concat(t, " ")
end
local function Tip(row)
    local item = row.item
    if not item then return end
    GameTooltip:SetOwner(row, "ANCHOR_BOTTOMLEFT")
    if item.quest then
        local q = item.quest
        GameTooltip:AddLine("A class quest you haven't picked up yet", GOLD[1], GOLD[2], GOLD[3])
        GameTooltip:AddLine(("[%d] %s"):format(q.level, q.name), 1, 1, 1)
        GameTooltip:AddLine("Click: directions to " .. q.giver, BLUE[1], BLUE[2], BLUE[3])
        GameTooltip:AddLine("Right-click: no more reminders for this quest", 0.6, 0.62, 0.68)
        GameTooltip:Show()
        return
    end
    GameTooltip:AddLine("New at your trainer", GOLD[1], GOLD[2], GOLD[3])
    for i, q in ipairs(item.list) do
        if i > TIP_MAX then GameTooltip:AddLine("...and " .. (#item.list - TIP_MAX) .. " more", 0.6, 0.62, 0.68); break end
        local name, rank = q.id:match("^(.-)|(.+)$")
        GameTooltip:AddDoubleLine(name and (name .. " (" .. rank .. ")") or q.id, Money(q.e.c), 1, 1, 1, 0.8, 0.86, 0.94)
    end
    if row.at then GameTooltip:AddLine("Click: directions to " .. row.at.name, BLUE[1], BLUE[2], BLUE[3]) end
    GameTooltip:AddLine("Right-click: hide until the next ones", 0.6, 0.62, 0.68)
    GameTooltip:Show()
end
local function Font(fs, weight, size)
    if not pcall(fs.SetFont, fs, MEDIA .. "Fonts\\FiraSans-" .. weight .. ".ttf", size, "") then fs:SetFontObject("GameFontNormal") end
    fs:SetShadowColor(0, 0, 0, 0.9); fs:SetShadowOffset(1, -1)
    fs:SetJustifyH("LEFT")
end
local function Row(i)
    local r = box.rows[i]
    if r then return r end
    r = CreateFrame("Button", nil, box)
    r:SetSize(268, ROW_H - 2)
    r:SetPoint("TOPLEFT", box, "TOPLEFT", -28, -8 - (i - 1) * ROW_H)
    r:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    r.edge = r:CreateTexture(nil, "ARTWORK", nil, 0)           -- a square, so it never reads as a quest's ring
    r.edge:SetSize(20, 20); r.edge:SetPoint("TOPLEFT", 0, -1); r.edge:SetColorTexture(BLUE[1], BLUE[2], BLUE[3], 0.9)
    r.face = r:CreateTexture(nil, "ARTWORK", nil, 1)
    r.face:SetPoint("TOPLEFT", r.edge, "TOPLEFT", 1, -1); r.face:SetPoint("BOTTOMRIGHT", r.edge, "BOTTOMRIGHT", -1, 1)
    r.face:SetColorTexture(0.075, 0.157, 0.29, 0.96)
    r.icon = r:CreateTexture(nil, "ARTWORK", nil, 2)
    r.icon:SetPoint("TOPLEFT", r.edge, "TOPLEFT", 2.5, -2.5); r.icon:SetPoint("BOTTOMRIGHT", r.edge, "BOTTOMRIGHT", -2.5, 2.5)
    r.icon:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)
    r.head = r:CreateFontString(nil, "OVERLAY"); Font(r.head, "SemiBold", 12.5)
    r.head:SetPoint("TOPLEFT", r, "TOPLEFT", 28, 0); r.head:SetWidth(238); if r.head.SetWordWrap then r.head:SetWordWrap(false) end; r.head:SetTextColor(BLUE[1], BLUE[2], BLUE[3])
    r.sub = r:CreateFontString(nil, "OVERLAY"); Font(r.sub, "Regular", 12)
    r.sub:SetPoint("TOPLEFT", r, "TOPLEFT", 28, -16); r.sub:SetTextColor(0.78, 0.78, 0.78)
    r.sub:SetWidth(238); if r.sub.SetWordWrap then r.sub:SetWordWrap(false) end
    r:SetScript("OnClick", function(self, button)
        tipWant = nil; GameTooltip:Hide()
        local item = self.item
        if not item then return end
        if testing then testing = nil; T.Changed(); return end
        if item.quest then
            if button == "RightButton" then AetherLedger_API.StopQuest(item.quest.id) else AetherLedger_API.GoQuest(item.quest.id) end
            return
        end
        if button == "RightButton" then
            local m = Mine(item.key)
            for _, q in ipairs(item.list) do m.hid[q.id] = true end
            T.Changed()
        elseif self.at and AetherLedger_GoToSpot then
            AetherLedger_GoToSpot(self.at.name, self.at.map, self.at.x, self.at.y, item.name .. " trainer")
        end
    end)
    r:SetScript("OnEnter", function(self)
        self.head:SetTextColor(0.6, 0.82, 1)
        tipToken = tipToken + 1
        local token = tipToken
        tipWant = token
        C_Timer.After(TIP_DELAY, function() if tipWant == token and self:IsShown() then pcall(Tip, self) end end)
    end)
    r:SetScript("OnLeave", function(self)
        self.head:SetTextColor(BLUE[1], BLUE[2], BLUE[3])
        tipWant = nil; GameTooltip:Hide()
    end)
    box.rows[i] = r
    return r
end

-- Room for the directions window (user's clip, Dec 28 10:14: nine quests ran
-- right over it). When the tracker, these lines included, reaches it, the
-- window goes under the tracker if there's room above the meter and the
-- screen's bottom, and beside it, on the left, if not. It goes back to its own
-- place when the list is short again. All in screen units: each has its size.
local moved                               -- { its own point, the one we gave it }
local hooked = false
local lastModule, lastUnder
local function Same(win, p) local a, b, c, x, y = win:GetPoint(1); return a == p[1] and b == p[2] and c == p[3] and math.abs((x or 0) - p[4]) < 0.5 and math.abs((y or 0) - p[5]) < 0.5 end
local function Edges(f)
    if not (f and f.IsVisible and f:IsVisible()) then return end
    local l, r, t, b = f:GetLeft(), f:GetRight(), f:GetTop(), f:GetBottom()
    if not (l and r and t and b) then return end
    local k = (f.GetEffectiveScale and f:GetEffectiveScale()) or 1
    return l * k, r * k, t * k, b * k
end
local GAP, waiting = 6, false
local MakeRoom
function MakeRoom()
    local win = _G.AetherLedgerTravel
    if not win then return end
    if not hooked and win.HookScript then
        hooked = true
        local function Later() C_Timer.After(0, MakeRoom) end
        win:HookScript("OnShow", Later)
        win:HookScript("OnDragStop", Later)
    end
    if not win:IsShown() then return end
    if IsMouseButtonDown and IsMouseButtonDown() then      -- not from under your hand: once you let go
        if not waiting then waiting = true; C_Timer.After(0.5, function() waiting = false; MakeRoom() end) end
        return
    end
    if moved then
        if Same(win, moved.ours) then win:ClearAllPoints(); win:SetPoint(unpack(moved.own)) end
        moved = nil
    end
    local l, r, t, b = Edges(win)
    local hl, hr, ht = Edges(lastModule and lastModule.Header)
    local _, _, _, ub = Edges(lastUnder)
    if not (l and hl and ub) then return end
    local k = win:GetEffectiveScale() or 1
    hl = hl - 30 * k                      -- the quest icons stick out to the left
    if r <= hl or l >= hr or t <= ub or b >= ht then return end       -- not in the way
    local floor = 0
    local ml, mr, mt = Edges(_G.AetherMeterFrame)
    if ml and ml < r and mr > l and mt < t then floor = mt end
    local x, y = l, ub - GAP * k
    if y - (t - b) < floor then x, y = math.max(0, hl - GAP * k - (r - l)), t end
    local own = { win:GetPoint(1) }
    local ours = { "TOPLEFT", UIParent, "BOTTOMLEFT", x / k, y / k }
    win:ClearAllPoints(); win:SetPoint(unpack(ours))
    moved = { own = own, ours = ours }
end

-- Who the line names: the trainer with the shortest trip, not the closest on
-- the map (user, Jan 2: Hillsbrad, level 27, sent to Ogromm in the Swamp of
-- Sorrows, 29 min, when Kragg at Grom'gol is 10 by zeppelin: "shortest trip"). The trips come
-- from the directions' own planner, so the two agree, danger included: one
-- trip per map with a trainer on it, one a frame, never in a fight, and only
-- again once you've moved on. A trainer on the map you're on needs no trip.
local placed = {}                         -- key -> { at, t, n, trip, map, land, x, y }: looked at every 20 s or in a new zone
local TRIP_STALE_YARDS = 300
local Repaint
local function WorkOutTrips(item, p, list)
    local T = AetherLedger_Travel
    if not (T and T.Trip and T.Beats and p.land) or #list < 2 or InCombatLockdown and InCombatLockdown() then return end
    local byMap, order = {}, {}
    for _, n in ipairs(list) do
        local nl, nx, ny = World(n.map, n.x, n.y)
        local d = nl == p.land and math.sqrt((nx - p.x) ^ 2 + (ny - p.y) ^ 2) or 1e6
        local b = byMap[n.map]
        if not b then b = {}; byMap[n.map] = b; order[#order + 1] = b end
        if not b.d or d < b.d then b.n, b.d = n, d end
    end
    local ok, flights = pcall(T.Flights)
    flights = ok and flights or nil
    local i, best, bestT, bestRisk = 0, nil, nil, nil
    p.busy = true
    local function Step()
        if placed[item.key] ~= p then return end                       -- asked again since
        if InCombatLockdown and InCombatLockdown() then p.busy = nil; return end
        i = i + 1
        local b = order[i]
        if b then
            local good, sec, _, risk = pcall(T.Trip, nil, { map = b.n.map, x = b.n.x, y = b.n.y }, b.n.name, flights)
            if good and sec and T.Beats(sec, risk or 0, bestT, bestRisk, 1) then best, bestT, bestRisk = b.n, sec, risk or 0 end
            C_Timer.After(0, Step)
            return
        end
        p.busy = nil
        if not best then return end
        p.trip = true
        if best ~= p.at then p.at = best; Repaint() end
    end
    C_Timer.After(0, Step)
end
local function At(item)
    local p = placed[item.key]
    local now = GetTime()
    local same = p and p.n == #item.list
    if same and now - p.t < 20 then return p.at end
    local map, x, y = Here()
    local land, wx, wy
    if x then land, wx, wy = World(map, x, y) end
    if same and p.trip and (not land or p.map == map and p.land == land and (wx - p.x) ^ 2 + (wy - p.y) ^ 2 < TRIP_STALE_YARDS ^ 2) then
        p.t = now
        return p.at
    end
    local list = Candidates(item)
    local near = Nearest(item, list)
    local here = near and near.map == map
    -- on the move: the last answer stands until the new one is in
    local new = { at = not here and same and p.trip and p.at or near, t = now, n = #item.list, map = map, land = land, x = wx, y = wy }
    placed[item.key] = new
    if here then new.trip = true else WorkOutTrips(item, new, list) end
    return new.at
end
-- From the tracker's own update (AetherLedger_TrackerLook). Returns what the
-- next thing down hangs from.
-- A class quest you haven't picked up goes first (user, Dec 29 07:46).
local QUEST_ROWS = 2
local function Lines()
    local api = AetherLedger_API
    local quests = api and api.ClassQuests and api.ClassQuests() or {}
    if #quests == 0 then return Due() end
    local out = {}
    for i = 1, math.min(QUEST_ROWS, #quests) do
        out[i] = { key = "quest", quest = quests[i], name = (UnitClass("player")), class = true, list = {} }
    end
    for _, item in ipairs(Due()) do out[#out + 1] = item end
    return out
end
function T.PlaceFrom(module, anchor)
    local list = testing or Lines()
    if #list == 0 or not anchor or (not testing and IsInInstance and IsInInstance()) then
        if box then box:Hide() end
        lastModule, lastUnder = module, anchor
        MakeRoom()
        return anchor
    end
    if not box then
        box = CreateFrame("Frame", nil, module)
        box.rows = {}
        box.line = box:CreateTexture(nil, "OVERLAY")
        box.line:SetTexture(MEDIA .. "trk_line")
        box.line:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 0.85)
        box.line:SetHeight(4)
        box.line:SetPoint("TOPLEFT", box, "TOPLEFT", -6, 0); box.line:SetPoint("TOPRIGHT", box, "TOPRIGHT", 6, 0)
    end
    local n = math.min(MAX_ROWS, #list)
    box:SetSize(240, 8 + n * ROW_H)
    box:ClearAllPoints()
    box:SetPoint("TOPLEFT", anchor, "BOTTOMLEFT", anchor == module.Header and 6 or 0, -4)
    for i = 1, math.max(n, #box.rows) do
        local item = i <= n and list[i] or nil
        local r = item and Row(i) or box.rows[i]
        r.item = item
        if item then
            local count = #item.list
            local _, class = UnitClass("player")
            r.icon:SetTexture(MEDIA .. (item.class and "class_" .. tostring(class):lower() or GLYPH[item.key] or "gl_book"))
            r.head:SetText(item.quest and ("%s quest: %s"):format(item.name or "Class", item.quest.name)
                or ("%s: %d new %s"):format(item.name or "?", count, (item.class and "spell" or "recipe") .. (count == 1 and "" or "s")))
            r.at = item.quest and { name = item.quest.giver, map = item.quest.map } or testing and item.at or (not testing and At(item)) or nil
            r.sub:SetText(r.at and ("- at " .. r.at.name .. ", " .. MapName(r.at.map)) or "- at your trainer")
        end
        r:SetShown(item ~= nil)
    end
    box:Show()
    lastModule, lastUnder = module, box
    MakeRoom()
    return box
end

function Repaint() if AetherLedger_TrackerRepaint then pcall(AetherLedger_TrackerRepaint) end end
function T.Changed()
    dirty, T.stale = true, true
    Repaint()
end
-- Everything you hid with a right-click, back (Hub, /ledger trainers show).
function T.Unhide()
    local n = 0
    for _, m in pairs(DB().chars[Who()] or {}) do for id in pairs(m.hid) do n = n + 1; m.hid[id] = nil end end
    T.Changed()
    return n
end
function T.Test()
    testing = { { key = "tailoring", name = "Tailoring", at = { name = "Your Trainer", map = (Here()) or 1, x = 0.5, y = 0.5 },
        list = { { id = "Example Vest", e = { c = 250 } }, { id = "Example Gloves", e = { c = 300 } } } } }
    Repaint()
    C_Timer.After(30, function() if testing then testing = nil; T.Changed() end end)
end
function T.Report()
    local out, d = {}, DB()
    for _, item in ipairs(Due()) do
        local at, names = At(item), {}
        for _, q in ipairs(item.list) do names[#names + 1] = (q.id:gsub("|", " ")) end
        out[#out + 1] = ("%s: %s%s"):format(item.name or "?", table.concat(names, ", "), at and (" (" .. at.name .. ", " .. MapName(at.map) .. ")") or "")
    end
    if #out == 0 then out[1] = "nothing new at your trainers." end
    local got = {}
    for key, list in pairs(d.cat) do
        local n = 0
        for _ in pairs(list) do n = n + 1 end
        got[#got + 1] = (key:gsub("^class:(%a+):(%a+)$", "%1 (%2)")) .. " " .. n
    end
    table.sort(got)
    out[#out + 1] = "learned from trainers so far: " .. (#got > 0 and table.concat(got, ", ") or "none yet. Open a trainer's window once.")
    return out
end
T.Due = Due

-- ---------- which trainers have something for you now
-- For Pathfinder, which makes their icons glow (user, Dec 28 13:47-13:50:
-- "make NPCs of interest stand out", look 2 of mock/npc_interest.py):
-- recipes or spells you can learn, and a profession rank you can train.
-- News() is cheap to ask: it hands back the same table until something changed.
-- The glow is for anything you can learn now, not only what opened lately
-- (user, Dec 28 14:24: Toast, Cooking 106, had never learned Crab Cake (75)
-- or Dry Pork Ribs (80), and the cooking trainer didn't glow). The tracker's
-- lines still only speak up when something opens.
-- STARTER: what trainers teach before anyone on the account has opened their window.
-- Skill to learn it: warcraft.wiki.gg's Forever recipe pages, checked against
-- foreverspec.com and wow.gg (which mostly give the skill it turns yellow).
-- The trainer's own list wins once it's been read.
local STARTER = {
    firstaid = { ["Minor Healing Potion"] = 1, ["First Aid Kit"] = 20, ["Heavy Linen Bandage"] = 40, ["Lesser Healing Potion"] = 55, ["Anti-Venom"] = 80,
        ["Wool Bandage"] = 80, ["Simple Poultice"] = 90, ["Healing Potion"] = 110, ["Heavy Wool Bandage"] = 115, ["Woolen Tourniquet"] = 120, ["Silk Bandage"] = 150 },
    cooking = { ["Spiced Wolf Meat"] = 10, ["Boiled Clams"] = 50, ["Coyote Steak"] = 50, ["Crab Cake"] = 75, ["Dry Pork Ribs"] = 80,
        ["Goblin Deviled Clams"] = 125, ["Spider Sausage"] = 200 },
}
T.STARTER = STARTER
-- Recipes that come with the profession: when ItemID has one of these for
-- you, you've had that profession's window open and its list is yours.
local BASIC = {
    alchemy = { "Elixir of Minor Defense", "Minor Healing Potion" }, blacksmithing = { "Rough Sharpening Stone", "Rough Armor" },
    enchanting = { "Enchant Bracer - Minor Health", "Runed Copper Rod" }, engineering = { "Rough Blasting Powder", "Rough Dynamite" },
    leatherworking = { "Light Leather", "Handstitched Leather Boots", "Light Armor Kit" }, tailoring = { "Bolt of Linen Cloth", "Linen Cloak" },
    cooking = { "Charred Wolf Meat", "Roasted Boar Meat" }, firstaid = { "Linen Bandage" }, mining = { "Copper Bar", "Smelt Copper" },
}
-- Your recipes in it (AetherItemID keeps them when you open the profession's
-- window), or nil when we can't tell.
local function Recipes(key)
    local all = type(AetherItemIDDB) == "table" and type(AetherItemIDDB.known) == "table" and AetherItemIDDB.known[Who()]
    if type(all) ~= "table" then return end
    for _, name in ipairs(BASIC[key] or {}) do if all[name] then return all end end
end
local FIRST_VISIT = 4                     -- the level trainers start having more for you
-- Everything you could learn right now, in the shape of Due().
local function Open()
    local cat, level, out = DB().cat, Level(), {}
    local due = {}
    for _, item in ipairs(Due()) do due[item.key] = item end
    local function Add(key, name, class)
        local skill = Skill(key)
        if not skill or not Wants(key) then return end
        local m, mine = Mine(key), not class and Recipes(key) or nil
        if not (m.read or next(m.known) or mine) then           -- no idea what you know: what opened since is all we can say
            if due[key] then out[#out + 1] = due[key]
            -- a class trainer you've never been to (user, Dec 29: Mousse, a
            -- level 8 shaman; nobody had opened a shaman trainer's window)
            elseif class and not m.visit and level >= FIRST_VISIT then out[#out + 1] = { key = key, name = name, class = true, list = {}, first = true } end
            return
        end
        local list, top = {}, 0
        for _, e in pairs(cat[key] or {}) do top = math.max(top, e.l) end
        local function Try(id, e)
            if e.l <= level and e.k <= skill and not (m.known[id] or m.hid[id] or m.blocked[id]
                or mine and (mine[id] or key == "mining" and mine["Smelt " .. (id:match("^(.+) Bar$") or "")])) then list[#list + 1] = { id = id, e = e } end
        end
        for id, e in pairs(cat[key] or {}) do Try(id, e) end
        for id, k in pairs(STARTER[key] or {}) do
            if not (cat[key] and cat[key][id]) then Try(id, { l = 0, k = k, by = {}, starter = true }) end
        end
        -- the list stops where you did (Unavailable wasn't ticked: Mousse's, Dec
        -- 29, ended at 8): two levels on, there's likely more
        if class and #list == 0 and level >= math.max(top, m.visit == true and 0 or m.visit or 0) + 2 and level < 60 then
            out[#out + 1] = { key = key, name = name, class = true, list = {}, first = "again" }
        end
        if #list > 0 then
            table.sort(list, function(a, b) return a.id < b.id end)
            out[#out + 1] = { key = key, name = name, class = class, list = list }
        end
    end
    Add(ClassKey(), (UnitClass("player")), true)
    for _, p in ipairs(Profs()) do Add(p.key, p.name, false) end
    return out
end

local news, newsSig = {}, ""
function T.News()
    local P = AetherHub_Profile
    local list, sig = {}, {}
    for _, item in ipairs(Open()) do
        list[#list + 1] = { item = item }
        sig[#sig + 1] = item.key .. (item.first and " first" .. tostring(item.first) or "")
        for _, q in ipairs(item.list) do sig[#sig + 1] = q.id end
    end
    if P and P.NextRank and (not P.Interest or P.Interest("rankUps")) then
        for _, prof in ipairs(Profs()) do
            local r = P.NextRank(prof)
            -- fromBook: a book or a quest teaches that rank, not a trainer
            if r and not r.fromBook and Level() >= (r.level or 1) then
                list[#list + 1] = { rank = r, prof = prof }
                sig[#sig + 1] = "rank " .. prof.key .. r.name
            end
        end
    end
    local s = table.concat(sig, "\n")
    if s ~= newsSig or T.stale then news, newsSig, T.stale = list, s, nil end
    return news
end
local function HasAny(text, words)
    for _, w in ipairs(words or {}) do if text:find(w, 1, true) then return true end end
    return false
end
-- What this NPC (Pathfinder's entry) has for you: { lines }, or nil.
function T.ForNPC(npc)
    local cats, sub, out = npc.cats or {}, (npc.sub or ""):lower(), nil
    if not (cats.classtrainer or cats.prof) or (sub:find("suppl", 1, true) and not sub:find("trainer", 1, true)) then return end
    for _, n in ipairs(T.News()) do
        local text
        if n.rank then
            if cats.prof and HasAny(sub, n.rank.trainerWords) and (not n.rank.titleWords or HasAny(sub, n.rank.titleWords)) then
                text = ("You can train %s %s here"):format(n.rank.name, n.prof.name)
            end
        else
            local item, words = n.item, nil
            local count, seen = 0, DB().npcs[npc.name] ~= nil
            local fits
            if item.class then
                fits = cats.classtrainer and npc.forClass == select(2, UnitClass("player"))
            else
                for _, p in ipairs(AetherHub_Profile and AetherHub_Profile.PROFESSIONS or {}) do if p.key == item.key then words = p end end
                fits = cats.prof and words and HasAny(sub, words.words)
            end
            if fits then
                for _, q in ipairs(item.list) do
                    -- a trainer you've visited: their own list. Others by title:
                    -- the lower ones don't teach the high recipes.
                    local titles = words and words.kind == "craft" and (q.e.k > 225 and { "artisan", "master" } or q.e.k > 150 and { "expert", "artisan", "master" }) or nil
                    if q.e.by[npc.name] or q.e.starter or (not seen and (not titles or HasAny(sub, titles))) then count = count + 1 end
                end
            end
            if fits and item.first then text = item.first == "again" and "Probably new spells: you've leveled since your last visit" or "You haven't been to your trainer yet: see what's new"
            elseif count > 0 then text = ("%d %s%s to learn"):format(count, item.class and "spell" or (item.name .. " recipe"), count == 1 and "" or "s") end
        end
        if text then out = out or {}; out[#out + 1] = text end
    end
    return out
end

local f = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_LOGIN", "PLAYER_LEVEL_UP", "SKILL_LINES_CHANGED", "ZONE_CHANGED_NEW_AREA", "PLAYER_ENTERING_WORLD",
    "TRAINER_SHOW", "TRAINER_UPDATE", "TRAINER_SERVICE_INFO_NAME_UPDATE", "TRAINER_CLOSED" }) do pcall(f.RegisterEvent, f, e) end
f:SetScript("OnEvent", function(_, event, arg1)
    if event == "TRAINER_SHOW" then open = true; ScanSoon()
    elseif event == "TRAINER_CLOSED" then open, offered = false, nil
    elseif event == "TRAINER_UPDATE" or event == "TRAINER_SERVICE_INFO_NAME_UPDATE" then ScanSoon()
    elseif event == "PLAYER_LEVEL_UP" then levelNow = arg1; T.Changed()
    elseif event == "PLAYER_LOGIN" then
        -- after the game has your skills: remember where you start with each list
        C_Timer.After(6, function() Due(); T.Changed() end)
    elseif event == "SKILL_LINES_CHANGED" then
        -- fires for every point of every skill: only a repaint when it matters
        C_Timer.After(1, function()
            local was = 0
            for _, i in ipairs(due) do was = was + #i.list end
            dirty = true
            local now = 0
            for _, i in ipairs(Due()) do now = now + #i.list end
            if now ~= was then Repaint() end
        end)
    else
        for _, p in pairs(placed) do p.t = -math.huge end
        Repaint()
    end
end)
