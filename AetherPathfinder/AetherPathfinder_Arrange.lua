-- AetherPathfinder: where NPC icons go when a map is crowded.
--
-- (User, Dec 27 02:38-02:51; replaces Dec 9's "move aside".) Your main NPCs
-- (items with a kin: your trainers, flight master, general goods...) stay on
-- their real spots. An icon that really covers a quest marker ("!" or "?")
-- is nudged just clear of it, measured against the marker's own shape. A
-- lead line is only for an icon that ends up completely off its spot (g.off).
-- The rest stack where they mostly hide each other, near you or not, and
-- make room for the main ones.
--
-- This file is only the arithmetic, so it can be tested on its own. Units
-- are the caller's (minimap: UI units from the minimap's center; world map:
-- icon units from the map's top-left). Nothing here touches the screen.

AetherPathfinder_Arrange = {}
local A = AetherPathfinder_Arrange

local sqrt, atan2, cos, sin, pi = math.sqrt, math.atan2 or math.atan, math.cos, math.sin, math.pi
local abs = math.abs

-- Shares of an icon's width:
A.STACK_SHARE = 0.75   -- centers closer than this = they mostly hide each other
A.KIN_REACH = 2        -- same-kind marks (auctioneers) pile within two icon widths
A.SHOW_SHARE = 0.5     -- an icon keeps at least this far from a main one, so half of it shows
A.TOUCH = 1.5          -- units an icon may overlap a quest marker's edge before it moves
-- Search: directions tried, nearest to "straight away" first, in small steps.
local TURNS = { 0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180 }
for i = 1, #TURNS do TURNS[i] = TURNS[i] * pi / 180 end
local STEP, MAX_STEPS = 1.2, 24
local nearObs, nearPlaced = {}, {}   -- reused, so a layout makes no garbage

local groups, pool, used = {}, {}, 0

local function NewGroup()
    used = used + 1
    local g = pool[used]
    if not g then g = { members = {} }; pool[used] = g end
    for k = #g.members, 1, -1 do g.members[k] = nil end
    g.sx, g.sy, g.tx, g.ty, g.x, g.y, g.moved, g.off, g.key, g.near, g.kin = 0, 0, 0, 0, 0, 0, false, false, nil, nil, nil
    g.fx, g.fy = nil, nil
    return g
end

local function Dist2(ax, ay, bx, by)
    local dx, dy = ax - bx, ay - by
    return dx * dx + dy * dy
end

-- How far (x, y) is from a quest marker's edge (squared; 0 = on it).
local function EdgeDist2(o, x, y)
    local dx, dy = x - o.x, y - o.y
    if dx < 0 then dx = -dx end
    if dy < 0 then dy = -dy end
    dx, dy = dx - o.hw, dy - o.hh
    if dx < 0 then dx = 0 end
    if dy < 0 then dy = 0 end
    return dx * dx + dy * dy
end

-- Does icon g at (x, y) come closer to marker o than 'slack' inside its edge?
-- A stack counts whole (Dec 27 03:15, Ratchet: its rings covered a "!"): the
-- icon, its last ring up and to the left, and its count down and to the right.
local function Covers(o, g, x, y, half, slack, opt)
    if EdgeDist2(o, x, y) < (half - slack) ^ 2 then return true end
    if g.kin ~= nil or #g.members < 2 or not opt.ring then return false end
    local r, c, up = opt.ring, opt.count, opt.up
    return EdgeDist2(o, x - r, y + r * up) < (half - slack) ^ 2
        or EdgeDist2(o, x + c, y - c * up) < (opt.countHalf - slack) ^ 2
end

-- items:     { { x = , y = , key = , kin = , near = }, ... } where the icons
--   really are. kin: a main NPC's type; it piles only with its own kind.
--   near: close to you, so a kind only piles where its icons hide each other.
-- obstacles: { { x = , y = , hw = , hh = }, ... } quest markers: the center,
--   half the width, and half the height
-- opt.size:  an icon's size; opt.inside(x, y): where an icon may go (or nil)
-- opt.ring, opt.count, opt.countHalf: how far a stack's rings and count sit from
--   its icon, and half the count's size; opt.up: 1 if y grows upward, else -1
-- opt.wasMoved[key]: true if that pile/icon was moved last time (it stays
--   moved until it's fully clear, so it doesn't flicker at the edge)
-- Returns the groups: { members = { item index, ... }, tx, ty = where they
-- really are, x, y = where to draw, moved = nudged, off = drawn clear of its
-- own spot (needs a lead line) }, count.
function A.Arrange(items, obstacles, opt)
    used = 0
    local size, inside, wasMoved = opt.size, opt.inside, opt.wasMoved
    local half = size / 2
    local stack, kinReach, show = size * A.STACK_SHARE, size * A.KIN_REACH, size * A.SHOW_SHARE
    local n = 0
    -- 1) piles: an icon joins the first pile of its own kind within reach
    for i = 1, #items do
        local it = items[i]
        local joined
        for k = 1, n do
            local g = groups[k]
            if g.kin == it.kin then
                -- a kind reaches further (Dec 10 07:25: Ironforge's three
                -- auctioneers only touched), measured from its first member
                local far = it.kin and not (it.near or g.near)
                local reach = far and kinReach or stack
                if Dist2(it.x, it.y, far and g.fx or g.tx, far and g.fy or g.ty) < reach * reach then joined = g; break end
            end
        end
        if not joined then
            n = n + 1
            joined = NewGroup()
            joined.near, joined.kin = it.near, it.kin
            joined.fx, joined.fy = it.x, it.y
            groups[n] = joined
        end
        local m = joined.members
        m[#m + 1] = i
        joined.sx, joined.sy = joined.sx + it.x, joined.sy + it.y
        joined.tx, joined.ty = joined.sx / #m, joined.sy / #m
        if it.key ~= nil and (joined.key == nil or tostring(it.key) < tostring(joined.key)) then
            joined.key = it.key
        end
    end
    for k = n + 1, #groups do groups[k] = nil end

    -- 2) the main ones first, then the rest around them. In each round the
    -- ones in the way of nothing stay put, and the others are nudged.
    local placed, nPlaced = A.placed or {}, 0
    local blocked = A.blocked or {}
    A.placed, A.blocked = placed, blocked
    local show2 = show * show
    for round = 1, 2 do
        local nb = 0
        for k = 1, n do
            local g = groups[k]
            if (g.kin ~= nil) == (round == 1) then
                g.x, g.y = g.tx, g.ty
                local slack = (wasMoved and g.key ~= nil and wasMoved[g.key]) and 0 or A.TOUCH
                local ax, ay, hit = 0, 0, false     -- which way is "away"
                for i = 1, #obstacles do
                    local o = obstacles[i]
                    if Covers(o, g, g.tx, g.ty, half, slack, opt) then
                        hit = true
                        local d = sqrt(Dist2(g.tx, g.ty, o.x, o.y))
                        if d > 0.01 then ax, ay = ax + (g.tx - o.x) / d, ay + (g.ty - o.y) / d end
                    end
                end
                for i = 1, nPlaced do
                    local p = placed[i]
                    local d2 = Dist2(g.tx, g.ty, p.x, p.y)
                    if d2 < show2 then
                        hit = true
                        local d = sqrt(d2)
                        if d > 0.01 then ax, ay = ax + (g.tx - p.x) / d, ay + (g.ty - p.y) / d end
                    end
                end
                if hit then
                    if abs(ax) < 0.01 and abs(ay) < 0.01 then ax, ay = 1, 0 end   -- dead center: to the side
                    g.away = atan2(ay, ax)
                    nb = nb + 1; blocked[nb] = g
                else
                    nPlaced = nPlaced + 1; placed[nPlaced] = g
                end
            end
        end
        for b = 1, nb do
            local g = blocked[b]
            -- only what it could reach matters (Dec 27: keeps crowded cities fast)
            local far = STEP * MAX_STEPS + size + (opt.ring or 0)
            local no, np = 0, 0
            for i = 1, #obstacles do
                local o = obstacles[i]
                if abs(o.x - g.tx) < far + o.hw and abs(o.y - g.ty) < far + o.hh then no = no + 1; nearObs[no] = o end
            end
            for i = 1, nPlaced do
                local p = placed[i]
                if abs(p.x - g.tx) < far and abs(p.y - g.ty) < far then np = np + 1; nearPlaced[np] = p end
            end
            for s = 1, MAX_STEPS do
                local d = s * STEP
                for t = 1, #TURNS do
                    local a = g.away + TURNS[t]
                    local x, y = g.tx + cos(a) * d, g.ty + sin(a) * d
                    local free = not inside or inside(x, y)
                    for i = 1, free and no or 0 do
                        if Covers(nearObs[i], g, x, y, half, 0, opt) then free = false; break end
                    end
                    for i = 1, free and np or 0 do
                        local p = nearPlaced[i]
                        if Dist2(x, y, p.x, p.y) < show2 then free = false; break end
                    end
                    if free then
                        g.x, g.y, g.moved, g.off = x, y, true, d > half + STEP
                        break
                    end
                end
                if g.moved then break end
            end
            nPlaced = nPlaced + 1; placed[nPlaced] = g
        end
    end
    for k = #nearObs, 1, -1 do nearObs[k] = nil end
    for k = #nearPlaced, 1, -1 do nearPlaced[k] = nil end
    for k = nPlaced + 1, #placed do placed[k] = nil end
    for k = #blocked, 1, -1 do blocked[k] = nil end
    return groups, n
end
