-- AetherPathfinder: keeping NPC icons off quest markers and your arrow.
--
-- (User, Dec 9 08:33-08:55.) On the minimap and the world map, an NPC icon
-- that sits on a quest marker ("!" or "?") or on your arrow MOVES ASIDE,
-- straight away from what it covers and just far enough, and a thin lead
-- line runs back to a dot where the NPC really stands. Icons that stack on
-- each other become ONE pile (the top NPC's icon with a count); the pile
-- moves aside the same way, with one line. Fades alone didn't work: stacked
-- icons at 40% still hid the "?" (two cover 64%, three 78%).
--
-- This file is only the arithmetic, so it can be tested on its own. Units
-- are the caller's (minimap: UI units from the minimap's center; world map:
-- icon units from the map's top-left). Nothing here touches the screen.

AetherPathfinder_Arrange = {}
local A = AetherPathfinder_Arrange

local sqrt, atan2, cos, sin, pi = math.sqrt, math.atan2 or math.atan, math.cos, math.sin, math.pi
local abs = math.abs

-- Icons whose centers are closer than this (a share of an icon) count as
-- a stack. 1.0 = any overlap at all (user, Dec 9 09:07: no half-covered
-- icons left over).
A.STACK_SHARE = 0.75   -- Dec 9 18:44: only icons that mostly hide each other
A.KIN_REACH = 2        -- Dec 10 07:25: same-kind marks (auctioneers) pile within two icon widths
-- Search: directions tried, nearest to "straight away" first, in steps.
local TURNS = { 0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180 }
local MAX_STEPS = 24            -- up to six icons away

local groups, pool, used = {}, {}, 0

local function NewGroup()
    used = used + 1
    local g = pool[used]
    if not g then g = { members = {} }; pool[used] = g end
    for k = #g.members, 1, -1 do g.members[k] = nil end
    g.sx, g.sy, g.tx, g.ty, g.x, g.y, g.moved, g.key, g.solo, g.kin = 0, 0, 0, 0, 0, 0, false, nil, nil, nil
    g.fx, g.fy = nil, nil
    return g
end

local function Dist2(ax, ay, bx, by)
    local dx, dy = ax - bx, ay - by
    return dx * dx + dy * dy
end

-- Is (x, y) clear of every obstacle (with room to spare) and every group
-- placed so far (with a small gap)?
local function Clear(x, y, obstacles, placed, nPlaced, apart, gap, inside)
    if inside and not inside(x, y) then return false end
    for i = 1, #obstacles do
        local o = obstacles[i]
        local r = o.r + gap
        if Dist2(x, y, o.x, o.y) < r * r then return false end
    end
    for i = 1, nPlaced do
        local p = placed[i]
        if Dist2(x, y, p.x, p.y) < apart * apart then return false end
    end
    return true
end

-- items:     { { x = , y = , key = }, ... } where the icons really are
-- obstacles: { { x = , y = , r = }, ... } r = how near an icon's center may come
-- opt.size:  an icon's size; opt.inside(x, y): where an icon may go (or nil)
-- opt.gap: extra room a MOVED icon keeps from what it moved off (default 0;
--   the line then has room to show)
-- opt.spacing: the gap a moved icon keeps from other icons (default 0)
-- opt.minMove: the least a moved icon moves (default a quarter icon)
-- opt.wasMoved[key]: true if that pile/icon was moved last time (a little
--   extra room so it doesn't flicker back and forth at the edge)
-- Returns the groups: { members = { item index, ... }, tx, ty = where they
-- really are, x, y = where to draw, moved = drawn away from tx, ty }, count.
function A.Arrange(items, obstacles, opt)
    used = 0
    local size = opt.size
    local stack = size * A.STACK_SHARE
    local kinReach = size * A.KIN_REACH
    local n = 0
    -- 1) piles: an icon joins the first pile whose center is within reach
    for i = 1, #items do
        local it = items[i]
        local joined
        -- kin (Dec 10): what you need (your trainers, flight master, bank...)
        -- piles only with its own kind, e.g. three auctioneers; the rest
        -- (kin nil) pile together
        -- Same-kind piles reach further (Dec 10 07:25: Ironforge's three
        -- auctioneers only touched, so they never piled): within KIN_REACH
        -- icon widths of the pile's first member.
        for k = 1, (it.solo and 0 or n) do
            local g = groups[k]
            if g.kin == it.kin then
                local reach = it.kin and kinReach or stack
                local fx, fy = g.fx or g.tx, g.fy or g.ty
                if Dist2(it.x, it.y, it.kin and fx or g.tx, it.kin and fy or g.ty) < reach * reach then joined = g; break end
            end
        end
        if not joined or (joined.solo and not it.solo) then
            n = n + 1
            joined = NewGroup()
            joined.solo = it.solo
            joined.kin = it.kin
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

    -- 2) the ones in the way of nothing stay put
    local placed, nPlaced = A.placed or {}, 0
    A.placed = placed
    local wasMoved = opt.wasMoved
    local blocked = A.blocked or {}
    A.blocked = blocked
    local nb = 0
    for k = 1, n do
        local g = groups[k]
        local extra = (wasMoved and g.key ~= nil and wasMoved[g.key]) and 2 or 0
        local hit = false
        for i = 1, #obstacles do
            local o = obstacles[i]
            local r = o.r + extra
            if Dist2(g.tx, g.ty, o.x, o.y) < r * r then hit = true; break end
        end
        g.x, g.y = g.tx, g.ty
        g.ax, g.ay = nil, nil
        if not hit and (g.solo or g.kin) then
            -- a near pile opened up (Dec 9 18:44): an icon that mostly hides
            -- one already placed steps aside from it, with its own line
            for j = 1, nPlaced do
                local p = placed[j]
                if Dist2(g.tx, g.ty, p.tx, p.ty) < stack * stack then hit = true; g.ax, g.ay = p.tx, p.ty; break end
            end
        end
        if hit then
            nb = nb + 1; blocked[nb] = g
        else
            nPlaced = nPlaced + 1; placed[nPlaced] = g
        end
    end
    for k = nb + 1, #blocked do blocked[k] = nil end

    -- 3) the rest move straight away from what they cover, just far enough,
    -- without landing on another icon or marker or leaving the map
    for b = 1, nb do
        local g = blocked[b]
        local ax, ay = 0, 0
        for i = 1, #obstacles do
            local o = obstacles[i]
            local d2 = Dist2(g.tx, g.ty, o.x, o.y)
            if d2 < (o.r + 2) * (o.r + 2) then
                local d = sqrt(d2)
                if d < 0.01 then
                    ax, ay = ax - 0.7071, ay + 0.7071       -- dead center: up and to the left
                else
                    ax, ay = ax + (g.tx - o.x) / d, ay + (g.ty - o.y) / d
                end
            end
        end
        if g.ax and abs(ax) < 0.01 and abs(ay) < 0.01 then
            local d = math.sqrt(Dist2(g.tx, g.ty, g.ax, g.ay))
            if d > 0.01 then ax, ay = (g.tx - g.ax) / d, (g.ty - g.ay) / d end
        end
        if abs(ax) < 0.01 and abs(ay) < 0.01 then ax, ay = -0.7071, 0.7071 end
        local base = atan2(ay, ax)
        local step = size * 0.25
        local gap, apart = opt.gap or 0, size + (opt.spacing or 0)
        -- at least far enough that the dot where the NPC stands shows past
        -- the icon's edge (else the line would hide under the icon)
        local first = opt.minMove or step
        local done = false
        for s = 1, MAX_STEPS do
            local d = first + (s - 1) * step
            for t = 1, #TURNS do
                local a = base + TURNS[t] * pi / 180
                local x, y = g.tx + cos(a) * d, g.ty + sin(a) * d
                if Clear(x, y, obstacles, placed, nPlaced, apart, gap, opt.inside) then
                    g.x, g.y, done = x, y, true
                    break
                end
            end
            if done then break end
        end
        g.moved = done
        nPlaced = nPlaced + 1; placed[nPlaced] = g
    end
    for k = nPlaced + 1, #placed do placed[k] = nil end
    return groups, n
end
