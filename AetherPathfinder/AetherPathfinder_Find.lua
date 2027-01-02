-- AetherPathfinder: Find an NPC (user Dec 16 03:54, B of mock/npc_directions.py).
-- Search every NPC Pathfinder knows (built in and learned, your faction, and
-- mailboxes) by name or job, or pick a type; nearest first, with the trip
-- AetherLedger would plan. Directions hands the NPC to AetherLedger; without
-- AetherLedger the button adds an AetherCoords waypoint.
-- Open: /pfm find [words], "Find an NPC..." in the NPCs menu on the world map,
-- the Hub (Map & Waypoints), or the Aether minimap button's shortcuts.

local ROWS = 8            -- results shown
-- A trip from AetherLedger is a whole route plan (flights, zone exits, every
-- boat): the shown rows get theirs one a frame after the list is up, and
-- keep them until you move (user Dec 16 06:22: "significant lag when
-- searching"; 12 plans at once on every pause in typing).
local TRIP_STALE_YARDS = 30
local WIN_W = 470
local ROW_H = 52

-- The type shortcuts: a label and the NPC types it finds.
local CHIPS = {
    { "Your trainers", { mytrainer = true, classpet = true, prof = true } },
    { "Stable master", { stable = true } },
    { "Flight master", { flight = true } },
    { "Innkeeper", { inn = true } },
    { "Mailbox", { mail = true } },
    { "Repair", { repair = true } },
    { "Bank", { bank = true } },
    { "Auction house", { auction = true } },
    { "Ammo", { ammo = true } },
    { "General goods", { general = true } },
}

local win
local chip            -- the picked shortcut (a CHIPS entry) or nil
local query = ""
local worldCache = setmetatable({}, { __mode = "k" })    -- npc -> { [mapID] = { inst, x, y } or false }

local function API() return AetherPathfinder_API end

-- ---------- matching ----------
local function Lower(s) return (s or ""):lower() end

-- query against an NPC: its name, its title, and the names and words of its types
-- ("arrows" finds a bowyer: one of the ammo words, "arrow", is in it)
local function Matches(npc, keys, q)
    if q == "" then return true end
    if Lower(npc.name):find(q, 1, true) or Lower(npc.sub):find(q, 1, true) then return true end
    for key in pairs(keys) do
        local words, label = API().CategoryWords(key)
        if label and Lower(label):find(q, 1, true) then return true end
        for _, w in ipairs(words or {}) do
            if w:find(q, 1, true) or q:find(w, 1, true) then return true end
        end
    end
    return false
end

local function OfChip(keys)
    if not chip then return true end
    for key in pairs(chip[2]) do if keys[key] then return true end end
    return false
end

-- ---------- distance and trip ----------
local function WorldOf(npc, mapID)
    local per = worldCache[npc]
    if not per then per = {}; worldCache[npc] = per end
    local hit = per[mapID]
    if hit ~= nil then return hit or nil end
    hit = false
    if C_Map.GetWorldPosFromMapPos and CreateVector2D then
        local ok, inst, pos = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(npc.x, npc.y))
        if ok and inst and pos and pos.x and not (issecretvalue and issecretvalue(pos.x)) then
            hit = { inst = inst, x = pos.x, y = pos.y }
        end
    end
    per[mapID] = hit
    return hit or nil
end

local function PlayerWorld()
    local mapID = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local pos = mapID and C_Map.GetPlayerMapPosition and C_Map.GetPlayerMapPosition(mapID, "player")
    if not pos or (issecretvalue and issecretvalue(pos.x)) then return nil end
    local x, y = pos:GetXY()
    if not x or (x == 0 and y == 0) then return nil end
    local ok, inst, w = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x, y))
    if ok and inst and w then return { inst = inst, x = w.x, y = w.y } end
end

local function MapName(mapID)
    local info = mapID and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
    return info and info.name or "?"
end

-- "Dolanaar, Teldrassil" (the place, when AetherLedger can name it, and the zone)
local function Where(npc, mapID)
    local zone = MapName(mapID)
    local T = AetherLedger_Travel
    local place = T and T.PlaceName and T.PlaceName(mapID, npc.x, npc.y, zone)
    if place and place ~= zone then return place .. ", " .. zone end
    return zone
end

local function Minutes(sec) return math.max(1, math.floor(sec / 60 + 0.5)) end

-- the trip, in a few words: "Walk ~1 min", "Fly to Astranaar ~8 min"
local HERE_YARDS = 40   -- AetherLedger's "You're there!" distance
local function TripText(r)
    -- right beside you (user Dec 22 09:03: "Walk ~1 min" for a vendor 15 yards away)
    if r.dist and r.dist <= HERE_YARDS then
        return string.format("Right here, ~%d yards", math.floor(r.dist + 0.5)), true
    end
    if r.trip then return r.words .. "  ~" .. Minutes(r.trip) .. " min", r.words == "Walk" end
    if not r.tried and AetherLedger_Travel and AetherLedger_Travel.Trip then
        return r.dist and string.format("~%d yards away...", math.floor(r.dist + 0.5)) or "Working out the trip...", true
    end
    if r.dist then return string.format("~%d yards away", math.floor(r.dist + 0.5)), true end
    return "Another continent", false
end

-- ---------- the search ----------
local results, total = {}, 0
local tripCache = setmetatable({}, { __mode = "k" })     -- npc -> { sec, words, x, y, inst }
local pending = {}                                        -- shown results still waiting for a trip
local flights                                             -- known flights, fetched once a search
local here                                                -- where you were for this search

local function CachedTrip(r)
    local c = tripCache[r.npc]
    if c and here and c.inst == here.inst and math.abs(c.x - here.x) + math.abs(c.y - here.y) < TRIP_STALE_YARDS then
        r.trip, r.words, r.tried = c.sec, c.words, true
        return true
    end
end

-- One result's trip, from AetherLedger (nil when it can't plan one).
local function WorkOutTrip(r)
    r.tried = true
    local T = AetherLedger_Travel
    if not (T and T.Trip) then return end
    local ok, sec, words = pcall(T.Trip, nil, { map = r.map, x = r.npc.x, y = r.npc.y }, r.npc.name, flights)
    if ok and sec then
        r.trip, r.words = sec, words
        if here then tripCache[r.npc] = { sec = sec, words = words, x = here.x, y = here.y, inst = here.inst } end
    end
end

-- nearest first: by the trip where there is one, else straight-line yards
local function ByTrip(a, b)
    if (a.trip ~= nil) ~= (b.trip ~= nil) then return a.trip ~= nil end
    if a.trip and a.trip ~= b.trip then return a.trip < b.trip end
    if (a.dist ~= nil) ~= (b.dist ~= nil) then return a.dist ~= nil end
    if a.dist and a.dist ~= b.dist then return a.dist < b.dist end
    return Lower(a.npc.name) < Lower(b.npc.name)
end

local function Search()
    for i = #results, 1, -1 do results[i] = nil end
    total = 0
    local api = API()
    if not api or not api.ForEachFindable then return end
    local q = Lower(query):gsub("^%s+", ""):gsub("%s+$", "")
    if q == "" and not chip then return end
    here = PlayerWorld()
    local T = AetherLedger_Travel
    flights = nil
    if T and T.Flights then
        local ok, fl = pcall(T.Flights)
        if ok then flights = fl end
    end
    local best = {}                       -- one entry per NPC: its nearest copy
    api.ForEachFindable(function(npc, mapID)
        local keys = api.KeysOf(npc)
        if not (OfChip(keys) and Matches(npc, keys, q)) then return end
        local w = WorldOf(npc, mapID)
        local dist
        if here and w and w.inst == here.inst then
            local dx, dy = w.x - here.x, w.y - here.y
            dist = math.sqrt(dx * dx + dy * dy)
        end
        local id = npc.id or npc
        local old = best[id]
        if not old or (dist and (not old.dist or dist < old.dist)) then
            best[id] = { npc = npc, map = mapID, dist = dist }
        end
    end)
    local list = {}
    for _, r in pairs(best) do list[#list + 1] = r end
    total = #list
    table.sort(list, function(a, b)
        if (a.dist ~= nil) ~= (b.dist ~= nil) then return a.dist ~= nil end
        if a.dist and a.dist ~= b.dist then return a.dist < b.dist end
        return Lower(a.npc.name) < Lower(b.npc.name)
    end)
    -- the nearest few show at once; their trips come one a frame (TripTick)
    for i = #pending, 1, -1 do pending[i] = nil end
    for i = 1, math.min(ROWS, #list) do
        local r = list[i]
        results[i] = r
        if not CachedTrip(r) then pending[#pending + 1] = r end
    end
    table.sort(results, ByTrip)
end

-- ---------- the window ----------
local function Font(fs, obj, fallback)
    if _G[obj] then fs:SetFontObject(obj) else fs:SetFontObject(fallback) end
end

local function ShowOnMap(r)
    if OpenWorldMap then pcall(OpenWorldMap, r.map)
    elseif WorldMapFrame then
        if ShowUIPanel then ShowUIPanel(WorldMapFrame) else WorldMapFrame:Show() end
        if WorldMapFrame.SetMapID then WorldMapFrame:SetMapID(r.map) end
    end
end

local function Fill()
    if not win then return end
    local api = API()
    for i, row in ipairs(win.rows) do
        local r = results[i]
        row:SetShown(r ~= nil)
        if r then
            row.r = r
            local hasType = api.MainCategory(r.npc) ~= nil      -- a find-only vendor has no map type: no icon
            if row.icon.SetShown then row.icon:SetShown(hasType) end
            if hasType then api.PaintIcon(row.icon, r.npc) end
            row.name:SetText(r.npc.name or "?")
            local job = (r.npc.sub and r.npc.sub ~= "") and r.npc.sub or nil
            if not job then
                local cat = api.MainCategory(r.npc)
                job = cat and cat.label or nil
            end
            row.where:SetText((job and (job .. "  |cff6b7280·|r  ") or "") .. Where(r.npc, r.map))
            local text, near = TripText(r)
            row.trip:SetText(text)
            if near then row.trip:SetTextColor(0.47, 0.86, 0.47) else row.trip:SetTextColor(1, 0.84, 0.47) end
            row.go:SetText(api.CanDirect() and "Directions" or "Waypoint")
        end
    end
    -- as tall as what it found (user Dec 16 09:23: five found, half of it empty)
    local shown = math.min(ROWS, #results)
    win:SetHeight(-(win.rowsTop - shown * (ROW_H + 4)) + 8 + (shown == 0 and 4 or 0))
    local q = Lower(query):gsub("%s", "")
    if q == "" and not chip then
        win.count:SetText("Type a name or a job, or pick one above.")
    elseif total == 0 then
        win.count:SetText("No one found. Try fewer letters, or another type.")
    elseif total > ROWS then
        win.count:SetText(string.format("The nearest %d of %d. Type more to narrow it down.", ROWS, total))
    else
        win.count:SetText(total == 1 and "1 found" or (total .. " found"))
    end
    for _, b in ipairs(win.chips) do
        local on = (b.chip == chip)
        if AetherHub_ChoiceGlow then AetherHub_ChoiceGlow(b, on, true)
        elseif on then b:LockHighlight() else b:UnlockHighlight() end
    end
end

local function Refresh()
    if not win then return end
    Search()
    Fill()
end

-- One waiting trip a frame; when the last comes in, nearest-by-trip order.
local function TripTick()
    local r = table.remove(pending, 1)
    if not r then return end
    WorkOutTrip(r)
    if #pending == 0 then table.sort(results, ByTrip) end
    Fill()
end

-- Where it opens (until you drag it): its top level with the world map's
-- top when the map is open (user Dec 16 09:28), else where the full-height
-- window used to sit. By its top, so it grows and shrinks downward.
local function Find_Place(w)
    local cx = (UIParent:GetWidth() or 0) / 2
    local top
    local map = WorldMapFrame
    local sc = map and map:IsShown() and (map.ScrollContainer or map)
    if sc and sc.GetTop then
        local ok, t = pcall(sc.GetTop, sc)
        local es = sc.GetEffectiveScale and sc:GetEffectiveScale()
        local us = UIParent.GetEffectiveScale and UIParent:GetEffectiveScale()
        if ok and t and es and us and us > 0 then top = t * es / us end
    end
    w:ClearAllPoints()
    if top then
        w:SetPoint("TOP", UIParent, "BOTTOMLEFT", cx, top)
    else
        w:SetPoint("TOP", UIParent, "CENTER", 0, 60 + (w.fullH or 0) / 2)
    end
end

local function Build()
    local api = API()
    win = CreateFrame("Frame", "AetherPathfinderFind", UIParent, "BackdropTemplate")
    win:SetSize(WIN_W, 200)
    win:SetPoint("CENTER", UIParent, "CENTER", 0, 60)
    win:SetFrameStrata("DIALOG")
    win:SetToplevel(true)
    win:SetMovable(true)
    win:SetClampedToScreen(true)
    win:EnableMouse(true)
    win:RegisterForDrag("LeftButton")
    win:SetScript("OnDragStart", win.StartMoving)
    win:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        -- kept by its top, so it grows and shrinks downward
        local l, t = self:GetLeft(), self:GetTop()
        if l and t then
            self:ClearAllPoints()
            self:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", l, t)
        end
        self.moved = true
    end)
    if win.SetBackdrop then
        win:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        win:SetBackdropColor(0.05, 0.06, 0.09, 0.95)
        win:SetBackdropBorderColor(0.3, 0.65, 1, 0.8)
    end
    if AetherHub_Decorate then AetherHub_Decorate(win, 26) end
    if AetherHub_CloseButton then AetherHub_CloseButton(win) else
        local x = CreateFrame("Button", nil, win, "UIPanelCloseButton")
        x:SetPoint("TOPRIGHT", win, "TOPRIGHT", -2, -2)
    end
    tinsert(UISpecialFrames, "AetherPathfinderFind")      -- Esc closes it

    local title = win:CreateFontString(nil, "OVERLAY")
    Font(title, "AetherFontNormal", "GameFontNormal")
    title:SetPoint("TOPLEFT", 12, -8)
    title:SetText("Find an NPC")
    local sub = win:CreateFontString(nil, "OVERLAY")
    Font(sub, "AetherFontHighlightSmall", "GameFontHighlightSmall")
    sub:SetPoint("LEFT", title, "RIGHT", 10, -1)
    sub:SetTextColor(0.6, 0.62, 0.68)
    sub:SetText("nearest first, from where you stand")

    -- the search box
    local box = CreateFrame("EditBox", "AetherPathfinderFindBox", win, "BackdropTemplate")
    box:SetPoint("TOPLEFT", win, "TOPLEFT", 12, -36)
    box:SetPoint("RIGHT", win, "RIGHT", -12, 0)
    box:SetHeight(26)
    box:SetAutoFocus(false)
    box:SetTextInsets(8, 8, 0, 0)
    Font(box, "AetherFontHighlight", "ChatFontNormal")
    if box.SetBackdrop then
        box:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        box:SetBackdropColor(0.02, 0.03, 0.06, 1)
        box:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    local hint = box:CreateFontString(nil, "OVERLAY")
    Font(hint, "AetherFontHighlightSmall", "GameFontHighlightSmall")
    hint:SetPoint("LEFT", box, "LEFT", 9, 0)
    hint:SetTextColor(0.45, 0.47, 0.52)
    hint:SetText("Name or job: \"stable\", \"Jen'shan\", \"arrows\"")
    box:SetScript("OnTextChanged", function(self)
        query = self:GetText() or ""
        hint:SetShown(query == "")
        win.dirty = 0.25                      -- search when you pause typing
    end)
    box:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
    box:SetScript("OnEnterPressed", function(self) self:ClearFocus() end)
    win.box = box

    -- the type shortcuts, wrapping in rows
    win.chips = {}
    local x, y = 12, -70
    for _, c in ipairs(CHIPS) do
        local b = api.Button(win, nil, true)
        b:SetText(c[1])
        local w = (b:GetFontString() and b:GetFontString():GetStringWidth() or 60) + 20
        b:SetSize(math.max(54, w), 22)
        if x + w > WIN_W - 12 then x, y = 12, y - 28 end
        b:SetPoint("TOPLEFT", win, "TOPLEFT", x, y)
        x = x + b:GetWidth() + 6
        b.chip = c
        b:SetScript("OnClick", function(self)
            if chip == self.chip then chip = nil else chip = self.chip end     -- again: clears it
            Refresh()
        end)
        win.chips[#win.chips + 1] = b
    end
    y = y - 32

    win.count = win:CreateFontString(nil, "OVERLAY")
    Font(win.count, "AetherFontHighlightSmall", "GameFontHighlightSmall")
    win.count:SetPoint("TOPLEFT", win, "TOPLEFT", 14, y)
    win.count:SetTextColor(0.6, 0.62, 0.68)
    y = y - 18

    -- the results
    win.rowsTop = y
    win.rows = {}
    for i = 1, ROWS do
        local row = CreateFrame("Frame", nil, win, "BackdropTemplate")
        row:SetPoint("TOPLEFT", win, "TOPLEFT", 10, y - (i - 1) * (ROW_H + 4))
        row:SetPoint("RIGHT", win, "RIGHT", -10, 0)
        row:SetHeight(ROW_H)
        if row.SetBackdrop then
            row:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
            row:SetBackdropColor(0.07, 0.11, 0.19, 0.9)
            row:SetBackdropBorderColor(0.16, 0.27, 0.45, 1)
        end
        row.icon = api.MakeIcon(row, nil)
        row.icon:SetSize(24, 24)
        row.icon:SetPoint("LEFT", row, "LEFT", 10, 0)
        row.name = row:CreateFontString(nil, "OVERLAY")
        Font(row.name, "AetherFontHighlight", "GameFontHighlight")
        row.name:SetPoint("TOPLEFT", row, "TOPLEFT", 44, -5)
        row.name:SetPoint("RIGHT", row, "RIGHT", -120, 0)
        row.name:SetJustifyH("LEFT"); row.name:SetWordWrap(false)
        row.where = row:CreateFontString(nil, "OVERLAY")
        Font(row.where, "AetherFontHighlightSmall", "GameFontHighlightSmall")
        row.where:SetPoint("TOPLEFT", row.name, "BOTTOMLEFT", 0, -2)
        row.where:SetPoint("RIGHT", row, "RIGHT", -120, 0)
        row.where:SetJustifyH("LEFT"); row.where:SetWordWrap(false)
        row.where:SetTextColor(0.62, 0.64, 0.7)
        row.trip = row:CreateFontString(nil, "OVERLAY")
        Font(row.trip, "AetherFontHighlightSmall", "GameFontHighlightSmall")
        row.trip:SetPoint("TOPLEFT", row.where, "BOTTOMLEFT", 0, -2)
        row.trip:SetPoint("RIGHT", row, "RIGHT", -120, 0)
        row.trip:SetJustifyH("LEFT"); row.trip:SetWordWrap(false)
        row.go = api.Button(row, nil, true)
        row.go:SetSize(100, 22)
        row.go:SetPoint("TOPRIGHT", row, "TOPRIGHT", -8, -6)
        row.go:SetText("Directions")
        row.go:SetScript("OnClick", function()
            if row.r and api.GoTo(row.r.npc, row.r.map) then win:Hide() end
        end)
        row.map = CreateFrame("Button", nil, row)
        row.map:SetSize(100, 16)
        row.map:SetPoint("TOP", row.go, "BOTTOM", 0, -3)
        local mt = row.map:CreateFontString(nil, "OVERLAY")
        Font(mt, "AetherFontHighlightSmall", "GameFontHighlightSmall")
        mt:SetPoint("CENTER")
        mt:SetTextColor(0.47, 0.75, 1)
        mt:SetText("Show on map")
        row.map:SetScript("OnClick", function() if row.r then ShowOnMap(row.r) end end)
        row.map:SetScript("OnEnter", function() mt:SetTextColor(0.7, 0.88, 1) end)
        row.map:SetScript("OnLeave", function() mt:SetTextColor(0.47, 0.75, 1) end)
        row:Hide()
        win.rows[i] = row
    end
    win:SetHeight(-(y - ROWS * (ROW_H + 4)) + 8)
    win.fullH = win:GetHeight()

    win:SetScript("OnUpdate", function(self, dt)
        if self.dirty then
            self.dirty = self.dirty - dt
            if self.dirty <= 0 then self.dirty = nil; Refresh() end
        elseif #pending > 0 then
            TripTick()
        end
    end)
    win:SetScript("OnShow", function(self)
        if not self.moved then Find_Place(self) end
        Refresh()
    end)
    win:Hide()
end

-- Opens the window (words: a search to start with); toggles when called with none.
function AetherPathfinder_Find(words)
    if not API() then return end
    if not win then Build() end
    if words and words ~= "" then
        win.box:SetText(words)
        query = words
        chip = nil
        if win:IsShown() then Refresh() else win:Show() end
        return
    end
    if win:IsShown() then win:Hide() else win:Show(); win:Raise() end
end

AetherPathfinder_FindTest = {      -- for tests
    Search = function() Search(); return results, total end,
    Trips = function() while #pending > 0 do TripTick() end return results end,
    Pending = function() return #pending end,
    SetQuery = function(q) query = q or "" end,
    SetChip = function(label)
        chip = nil
        for _, c in ipairs(CHIPS) do if c[1] == label then chip = c end end
    end,
    Window = function() return win end,
    Refresh = function() Refresh() end,
}

-- ---------- from the quest log's search ----------
-- (user Dec 16 09:23: typed "fishing trainer" into the map's Search Quest Log
-- box and got "No results found"; that box only knows quests.) When it finds
-- nothing, a button under its "No results found": Find an NPC with the same
-- words. The game's frames are looked up, not assumed; none, no button.
do
    local qbtn, noText, hooked
    local function Words(box)
        local t = box and box.GetText and box:GetText() or ""
        t = t:gsub("^%s+", ""):gsub("%s+$", "")
        return t
    end
    local function SearchBox()
        local q = _G.QuestScrollFrame
        return (q and q.SearchBox) or (_G.QuestMapFrame and _G.QuestMapFrame.SearchBox) or nil
    end
    -- the "No results found" line: by name, else by its words
    local function IsNoResults(fs)
        local t = fs and fs.GetText and fs:GetText()
        return type(t) == "string" and not (issecretvalue and issecretvalue(t)) and t:lower():find("no results") ~= nil
    end
    local function Scan(frame, depth)
        if not frame or depth > 3 then return nil end
        if frame.GetRegions then
            for _, r in ipairs({ frame:GetRegions() }) do
                if r.GetObjectType and r:GetObjectType() == "FontString" and IsNoResults(r) then return r end
            end
        end
        if frame.GetChildren then
            for _, c in ipairs({ frame:GetChildren() }) do
                local f = Scan(c, depth + 1)
                if f then return f end
            end
        end
    end
    local function NoResults()
        local q = _G.QuestScrollFrame
        if not q then return nil end
        if noText and IsNoResults(noText) then return noText end
        noText = q.NoSearchResultsText or (q.EmptyText and IsNoResults(q.EmptyText) and q.EmptyText) or Scan(q, 0)
        return noText
    end
    local function Button(parent)
        local b = CreateFrame("Button", "AetherPathfinderQuestSearchFind", parent, "BackdropTemplate")
        b:SetSize(330, 46)
        if b.SetBackdrop then
            b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
            b:SetBackdropColor(0.055, 0.1, 0.19, 0.95)
            b:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
        end
        b.mag = b:CreateTexture(nil, "ARTWORK")
        b.mag:SetSize(14, 14)
        b.mag:SetPoint("TOPLEFT", b, "TOPLEFT", 10, -8)
        b.mag:SetTexture("Interface\\Common\\UI-Searchbox-Icon")
        b.mag:SetVertexColor(1, 0.77, 0.16)
        b.text = b:CreateFontString(nil, "OVERLAY")
        Font(b.text, "AetherFontNormal", "GameFontNormal")
        b.text:SetPoint("TOPLEFT", b, "TOPLEFT", 30, -7)
        b.text:SetPoint("RIGHT", b, "RIGHT", -8, 0)
        b.text:SetJustifyH("LEFT")
        b.text:SetWordWrap(false)
        b.text:SetTextColor(1, 0.77, 0.16)
        b.sub = b:CreateFontString(nil, "OVERLAY")
        Font(b.sub, "AetherFontHighlightSmall", "GameFontHighlightSmall")
        b.sub:SetPoint("TOPLEFT", b.text, "BOTTOMLEFT", 0, -3)
        b.sub:SetTextColor(0.63, 0.65, 0.7)
        b.sub:SetText("trainers, vendors, flight masters...")
        b:SetScript("OnClick", function(self) AetherPathfinder_Find(self.words) end)
        b:SetScript("OnEnter", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.55, 0.8, 1, 1) end end)
        b:SetScript("OnLeave", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.3, 0.65, 1, 0.9) end end)
        b:Hide()
        return b
    end
    local function Check()
        local box = SearchBox()
        local words = Words(box)
        local fs = (#words >= 2) and NoResults() or nil
        if not (fs and fs:IsVisible() and API()) then
            if qbtn then qbtn:Hide() end
            return
        end
        if not qbtn then qbtn = Button(_G.QuestScrollFrame) end
        qbtn.words = words
        qbtn.text:SetText("Find an NPC: \226\128\156" .. words .. "\226\128\157")
        qbtn:ClearAllPoints()
        qbtn:SetPoint("TOP", fs, "BOTTOM", 0, -14)
        qbtn:SetFrameLevel((_G.QuestScrollFrame:GetFrameLevel() or 1) + 20)
        qbtn:Show()
    end
    local function Soon()
        -- after the quest list has redrawn for the new words
        if C_Timer and C_Timer.After then C_Timer.After(0.05, Check) else Check() end
    end
    local function Hook()
        if hooked then return true end
        local box = SearchBox()
        if not (box and box.HookScript and _G.QuestScrollFrame) then return false end
        box:HookScript("OnTextChanged", Soon)
        if _G.QuestScrollFrame.HookScript then _G.QuestScrollFrame:HookScript("OnShow", Soon) end
        hooked = true
        return true
    end
    local ev = CreateFrame("Frame")
    ev:RegisterEvent("PLAYER_LOGIN")
    ev:RegisterEvent("ADDON_LOADED")
    ev:SetScript("OnEvent", function(self)
        if Hook() then self:UnregisterAllEvents() end
    end)
    AetherPathfinder_FindTest.QuestSearch = { Check = Check, Button = function() return qbtn end, Hook = Hook }
end

-- ---------- what a herb or an ore vein needs ----------
-- "Herbalism 100 (you: 155)" in the tooltip of a herb or vein, on the minimap
-- and in the world (user, Jan 2 05:32, A of mock/node_tooltip.py), for the
-- gathering professions you have. The color is how likely it is to give you
-- a skill point, as the game colors recipes: red, you can't gather it yet;
-- orange, yellow (Aether gold), green, gray.
-- Here and not in a file of its own, so a /reload is enough to get it.
do
    -- Skill needed: warcraft.wiki.gg's Forever technique pages (Jan 2), checked
    -- against lfcarry.com. Herbs turn yellow 25 above it, green at 65, gray
    -- at 100; veins at 25, 50 and 100. Forever's Death Lotus, Frilled Lichen,
    -- Rosecap and Stranglevine aren't on those lists yet: left out, not guessed.
    local HERBS = { ["Peacebloom"] = 1, ["Silverleaf"] = 1, ["Earthroot"] = 15, ["Mageroyal"] = 50, ["Briarthorn"] = 70, ["Stranglekelp"] = 85,
        ["Bruiseweed"] = 100, ["Wild Steelbloom"] = 115, ["Grave Moss"] = 120, ["Kingsblood"] = 125, ["Liferoot"] = 150, ["Fadeleaf"] = 160,
        ["Goldthorn"] = 170, ["Khadgar's Whisker"] = 185, ["Wintersbite"] = 195, ["Firebloom"] = 205, ["Purple Lotus"] = 210, ["Arthas' Tears"] = 220,
        ["Sungrass"] = 230, ["Blindweed"] = 235, ["Ghost Mushroom"] = 245, ["Gromsblood"] = 250, ["Golden Sansam"] = 260, ["Dreamfoil"] = 270,
        ["Mountain Silversage"] = 280, ["Plaguebloom"] = 285, ["Icecap"] = 290, ["Black Lotus"] = 300, ["Marefoil"] = 300, ["Demonsage"] = 300 }
    local VEINS = { ["Copper Vein"] = 1, ["Tin Vein"] = 65, ["Silver Vein"] = 75, ["Iron Deposit"] = 125, ["Gold Vein"] = 155, ["Mithril Deposit"] = 175,
        ["Truesilver Deposit"] = 230, ["Dark Iron Deposit"] = 230, ["Small Thorium Vein"] = 245, ["Thorium Vein"] = 245, ["Rich Thorium Vein"] = 275,
        ["Heavy Thorium Vein"] = 300 }
    local RED, ORANGE, GOLD, GREEN, GRAY = { 1, 0.33, 0.33 }, { 1, 0.5, 0.25 }, { 1, 0.69, 0 }, { 0.25, 0.75, 0.25 }, { 0.6, 0.62, 0.68 }

    local function Plain(v)
        if type(v) ~= "string" or (issecretvalue and issecretvalue(v)) then return nil end
        return (v:gsub("|T.-|t", ""):gsub("|A.-|a", ""):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""))
    end
    -- your skill without and with what your gear adds, or nil: not yours
    local function Skill(name, key)
        local rank, bonus
        if GetNumSkillLines and GetSkillLineInfo then
            pcall(function()
                for i = 1, GetNumSkillLines() or 0 do
                    local n, header, _, r, temp, mod = GetSkillLineInfo(i)
                    if not header and n == name then rank, bonus = r, (tonumber(temp) or 0) + (tonumber(mod) or 0) end
                end
            end)
        end
        if not rank then
            local me = AetherHub_Profile and AetherHub_Profile.Get and AetherHub_Profile.Get()
            for _, p in ipairs(me and me.professions or {}) do if p.key == key then rank = p.rank end end
        end
        if type(rank) ~= "number" or rank < 1 then return nil end
        return rank, rank + (bonus or 0)
    end
    -- "Bruiseweed" -> "Herbalism 100 (you: 155)", color; nil for anything else
    local function NodeLine(name)
        local need, prof, key, green = HERBS[name], "Herbalism", "herbalism", 65
        if not need then need, prof, key, green = VEINS[name] or VEINS[name:match("^Ooze Covered (.+)$") or ""], "Mining", "mining", 50 end
        if not need then return nil end
        local rank, all = Skill(prof, key)
        if not rank then return nil end
        local over = rank - need
        local c = all < need and RED or over < 25 and ORANGE or over < green and GOLD or over < 100 and GREEN or GRAY
        return ("%s %d (you: %d)"):format(prof, need, all), c
    end

    local function On() return type(AetherPathfinderDB) ~= "table" or AetherPathfinderDB.nodeSkill ~= false end
    local function Annotate(tip)
        if not On() or not tip or (tip.IsForbidden and tip:IsForbidden()) or not tip.NumLines then return false end
        local names, seen, base = {}, {}, tip.GetName and tip:GetName()
        if not base then return false end
        for i = 1, tip:NumLines() or 0 do
            local fs = _G[base .. "TextLeft" .. i]
            local text = Plain(fs and fs:GetText())
            if text then
                if text:find("%(you: %d+%)$") then return false end        -- ours is there already
                -- the minimap can put several in one: one a line
                for line in text:gmatch("[^\r\n]+") do
                    local n = line:match("^%s*(.-)%s*$")
                    if (HERBS[n] or VEINS[n] or n:find("^Ooze Covered ")) and not seen[n] then seen[n] = true; names[#names + 1] = n end
                end
            end
        end
        local added = false
        for _, n in ipairs(names) do
            local text, c = NodeLine(n)
            if text then tip:AddLine(#names > 1 and (n .. ": " .. text) or text, c[1], c[2], c[3]); added = true end
        end
        return added
    end
    -- Only tooltips of the minimap or the world: never an item's (a herb in
    -- your bags has the same name).
    local function Ours(tip)
        local owner = tip.GetOwner and tip:GetOwner()
        if owner and owner == Minimap then return true end
        return AetherPathfinder_OverTheWorld and AetherPathfinder_OverTheWorld(tip) or false
    end
    local function Check(tip)
        if tip.GetItem and tip:GetItem() or tip.GetUnit and tip:GetUnit() then return end
        if Ours(tip) and Annotate(tip) then tip:Show() end                 -- Show: it grows to fit
    end
    local types = Enum and Enum.TooltipDataType
    if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and types then
        for _, k in ipairs({ "MinimapMouseover", "Object" }) do
            if types[k] then TooltipDataProcessor.AddTooltipPostCall(types[k], function(tip) if tip == GameTooltip then pcall(Annotate, tip) end end) end
        end
    end
    -- The game rewrites the minimap's tooltip as the mouse moves from one dot
    -- to the next without hiding it, so it's looked at again while it's up.
    if GameTooltip and GameTooltip.HookScript then
        GameTooltip:HookScript("OnShow", function(tip) pcall(Check, tip) end)
        local t = 0
        GameTooltip:HookScript("OnUpdate", function(tip, dt)
            t = t + (dt or 0)
            if t < 0.1 then return end
            t = 0
            pcall(Check, tip)
        end)
    end
    AetherPathfinder_FindTest.Node = { Line = NodeLine, Annotate = Annotate, Check = Check }
end
