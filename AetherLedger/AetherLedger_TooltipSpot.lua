-- ==========================================
-- AetherLedger: where the default tooltip goes
-- Tooltips the game puts in its default spot (bottom right, over the
-- meter) go into the open space just left of the meter, sitting on top of
-- the XP bar, and grow upward (user, Dec 1 04:00: beside the tracker they
-- covered the quest reward card). Without the meter or the XP bar they go
-- just left of the quest tracker, as before.
-- Tooltips that something places on purpose (by your mouse, beside a
-- button or a bag) are left alone: only the default spot is changed.
-- /ledger tooltip turns it on or off.
-- ==========================================

local GAP = 8        -- UI units between the tooltip and the tracker
local MIN_ROOM = 240 -- room needed on the tracker's left (a wide tooltip)

local function Enabled()
    return not (AetherLedgerDB and AetherLedgerDB.tooltipSpot == false)
end

-- The tracker's left and right edges in UIParent units, or nil.
local function TrackerEdges()
    local t = _G.ObjectiveTrackerFrame
    if not (t and t.GetLeft and UIParent) then return end
    local left, right = t:GetLeft(), t:GetRight()
    if not (left and right) then return end
    local k = t:GetEffectiveScale() / UIParent:GetEffectiveScale()
    return left * k, right * k
end

-- A frame's edges in UIParent units, if it's on screen.
local function Edges(f)
    if not (f and f.IsShown and f:IsShown() and f.GetLeft and UIParent) then return end
    local l, r, t, b = f:GetLeft(), f:GetRight(), f:GetTop(), f:GetBottom()
    if not (l and r and t and b) then return end
    local k = f:GetEffectiveScale() / UIParent:GetEffectiveScale()
    return l * k, r * k, t * k, b * k
end

-- The open space left of the meter, above the XP bar: the corner point.
local function MeterCorner()
    local ml, _, mt, mb = Edges(_G.AetherMeterFrame)
    if not ml then return end
    local bottom = mb
    local _, _, xt = Edges(_G.MainStatusTrackingBarContainer or _G.MainMenuExpBar)
    if xt and xt < mt then bottom = math.max(bottom, xt) end
    return ml - GAP, bottom + GAP
end

local function Place(tooltip)
    if not Enabled() or not tooltip or tooltip:IsForbidden() then return end
    local cx, cy = MeterCorner()
    if cx and cx > MIN_ROOM then
        tooltip:ClearAllPoints()
        tooltip:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMLEFT", cx, cy)
        return
    end
    local left, right = TrackerEdges()
    if not left then return end            -- no tracker: keep the game's spot
    tooltip:ClearAllPoints()
    if left >= MIN_ROOM then
        tooltip:SetPoint("RIGHT", UIParent, "LEFT", left - GAP, 0)
    else
        tooltip:SetPoint("LEFT", UIParent, "LEFT", right + GAP, 0)
    end
end

if GameTooltip_SetDefaultAnchor then
    hooksecurefunc("GameTooltip_SetDefaultAnchor", function(tooltip)
        pcall(Place, tooltip)
    end)
end

AetherLedger_TooltipSpot = {
    Place = Place,
    Toggle = function()
        AetherLedgerDB = AetherLedgerDB or {}
        AetherLedgerDB.tooltipSpot = not Enabled()
        return Enabled()
    end,
    Enabled = Enabled,
}
