-- AetherSkins: the mail envelope's fly-in and reminder glow (user, Nov 30
-- 08:19-08:59, mockups mock/mail_fly4.py and mock/mail_remind4.py).
--   * New mail, or a real login with unread mail (not a /reload): a gold
--     envelope pops up above the middle of the screen at 5x size with a gold
--     glow, holds, flies in an arc to its spot left of the zone pill while
--     turning blue and losing the glow, then lands with a pulse and a gold
--     glow flash that fades.
--   * Every 20 minutes while the mail is still unread: a see-through gold glow
--     starts at 75% of the minimap's width and shrinks onto the envelope over
--     1.5 seconds, coming up to full strength, then fades.
--   * In combat both wait until the fight ends. Each has a switch in the Hub
--     (Window Look): AetherSkinsDB.mailFly, AetherSkinsDB.mailRemind.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local GOLD = { 1, 0.69, 0 }
local REMIND_EVERY = 20 * 60
-- the envelope textures: 512x256, the envelope fills these coordinates
local L, R, T, B = 72 / 512, 440 / 512, 4 / 256, 252 / 256
local REST_W, REST_H = 30, 20          -- the envelope beside the pill, UI units
local GLOW_W, GLOW_H = 56, 46          -- its glow at rest (mail_glow.tga's canvas)
local POPX = 5

local function DB() return AetherSkinsDB or {} end
local function FlyOn() return DB().mailFly ~= false end
local function RemindOn() return DB().mailRemind ~= false end
local function InCombat()
    return (InCombatLockdown and InCombatLockdown()) or (UnitAffectingCombat and UnitAffectingCombat("player"))
end
local function HaveMail() return HasNewMail and HasNewMail() and true or false end

-- Our envelope beside the pill (made by AetherSkins.lua), and the pill.
local function Envelope()
    local ind = MinimapCluster and MinimapCluster.IndicatorFrame
    local mail = (ind and ind.MailFrame) or _G.MiniMapMailFrame
    return mail and mail.aetherEnvelope, mail
end

-- ---------- the glow beside the pill (landing flash and the reminder) ----------
local fx
local function FX()
    if fx then return fx end
    local pill = _G.AetherSkinsZonePill
    if not pill then return nil end
    fx = CreateFrame("Frame", "AetherSkinsMailFX", pill:GetParent() or UIParent)
    fx:SetSize(REST_W, REST_H)
    fx:SetPoint("RIGHT", pill, "LEFT", -4, 0)        -- the same spot as the envelope
    fx:EnableMouse(false)
    local _, mail = Envelope()
    fx:SetFrameLevel(math.max(0, ((mail and mail:GetFrameLevel()) or 2) - 1))   -- under the envelope
    fx.glow = fx:CreateTexture(nil, "BACKGROUND")
    fx.glow:SetTexture(MEDIA .. "mail_glow")
    fx.glow:SetVertexColor(GOLD[1], GOLD[2], GOLD[3])
    fx.glow:SetPoint("CENTER")
    fx.glow:SetSize(GLOW_W, GLOW_H)
    fx.glow:SetAlpha(0)
    -- the envelope itself, for the landing when there's no mail (a test)
    fx.env = fx:CreateTexture(nil, "ARTWORK")
    fx.env:SetTexture(MEDIA .. "mail_flat"); fx.env:SetTexCoord(L, R, T, B)
    fx.env:SetAllPoints()
    fx.env:SetAlpha(0)
    fx:Hide()
    return fx
end

-- ---------- the flying envelope ----------
local fly
local function Flyer()
    if fly then return fly end
    fly = CreateFrame("Frame", "AetherSkinsMailFly", UIParent)
    fly:SetFrameStrata("DIALOG")
    fly:EnableMouse(false)
    fly:SetSize(REST_W, REST_H)
    fly.glow = fly:CreateTexture(nil, "BACKGROUND")
    fly.glow:SetTexture(MEDIA .. "mail_glow")
    fly.glow:SetVertexColor(GOLD[1], GOLD[2], GOLD[3])
    fly.glow:SetPoint("CENTER")
    fly.blue = fly:CreateTexture(nil, "ARTWORK", nil, 1)
    fly.blue:SetTexture(MEDIA .. "mail_flat"); fly.blue:SetTexCoord(L, R, T, B); fly.blue:SetAllPoints()
    fly.gold = fly:CreateTexture(nil, "ARTWORK", nil, 2)   -- on top; it fades out to show the blue
    fly.gold:SetTexture(MEDIA .. "mail_flat_gold"); fly.gold:SetTexCoord(L, R, T, B); fly.gold:SetAllPoints()
    fly:Hide()
    return fly
end

local function EaseOutBack(t) local k = 1.7; t = t - 1; return 1 + t * t * ((k + 1) * t + k) end
local function EaseInOut(t) return t * t * (3 - 2 * t) end
local function EaseOut(t) return 1 - (1 - t) ^ 3 end

-- Where the envelope sits, in UIParent's units: center and size.
-- (Measured off the zone pill, which is always shown: the envelope sits
-- 4 units left of it, centered on it.)
local function Target()
    local pill = _G.AetherSkinsZonePill
    if not (pill and pill.GetLeft) then return nil end
    local left, bottom, top = pill:GetLeft(), pill:GetBottom(), pill:GetTop()
    if not (left and bottom and top) then return nil end
    local k = (pill:GetEffectiveScale() or 1) / (UIParent:GetEffectiveScale() or 1)
    return (left - 4 - REST_W / 2) * k, (bottom + top) / 2 * k, REST_W * k, REST_H * k
end

local POP, HOLD, FLY, LAND, FLASH = 0.25, 0.55, 0.7, 0.22, 0.7
local playing
local function Finish()
    playing = nil
    if fly then fly:SetScript("OnUpdate", nil); fly:Hide() end
    local env = Envelope()
    if env then env:SetAlpha(1) end
    if fx then fx.glow:SetAlpha(0); fx.env:SetAlpha(0); fx:Hide() end
end

-- The fly-in. Returns false when it can't play right now.
function AetherSkins_MailFly()
    if playing then return false end
    local tx, ty, tw, th = Target()
    if not tx then return false end
    local f = Flyer()
    local W, H = UIParent:GetWidth(), UIParent:GetHeight()
    local sx, sy = W / 2, H * 0.62                        -- a little above the middle
    local cx, cy = (sx + tx) / 2 + W * 0.052, math.max(sy, ty) + H * 0.11   -- the arc's pull
    local env = Envelope()
    if env then env:SetAlpha(0) end                       -- ours lands in its place
    playing = "fly"
    local t0 = GetTime()
    f:SetAlpha(1)
    f:Show()
    f:SetScript("OnUpdate", function(self)
        local t = GetTime() - t0
        local x, y, scale, alpha, mix, gl = sx, sy, POPX, 1, 0, 1
        if t < POP then
            local u = t / POP
            scale = POPX * math.max(0.05, EaseOutBack(u)); alpha = math.min(1, u * 2); gl = alpha
        elseif t < POP + HOLD then
            -- held in the middle
        elseif t < POP + HOLD + FLY then
            local raw = (t - POP - HOLD) / FLY
            local u = EaseInOut(raw)
            x = (1 - u) ^ 2 * sx + 2 * (1 - u) * u * cx + u * u * tx
            y = (1 - u) ^ 2 * sy + 2 * (1 - u) * u * cy + u * u * ty
            scale = POPX + (1 - POPX) * u
            mix = math.min(1, math.max(0, (u - 0.15) / 0.7))     -- gold to blue
            gl = 1 - raw                                         -- the glow fades on the way
        elseif t < POP + HOLD + FLY + LAND then
            local u = (t - POP - HOLD - FLY) / LAND
            x, y, mix = tx, ty, 1
            scale = 1 + 0.25 * math.sin(u * math.pi)              -- the landing pulse
            gl = 1                                               -- the landing flash
        elseif t < POP + HOLD + FLY + LAND + FLASH then
            x, y, scale, mix = tx, ty, 1, 1
            gl = (1 - (t - POP - HOLD - FLY - LAND) / FLASH) ^ 1.5
        else
            Finish()
            return
        end
        local w, h = tw * scale, th * scale
        self:ClearAllPoints()
        self:SetPoint("CENTER", UIParent, "BOTTOMLEFT", x, y)
        self:SetSize(w, h)
        self.gold:SetAlpha(1 - mix)
        self.blue:SetAlpha(1)
        self:SetAlpha(alpha)
        -- the glow: softer while big, stronger once small (as in the mockup)
        self.glow:SetSize(w * GLOW_W / REST_W, h * GLOW_H / REST_H)
        local strength = (scale > 1.5) and 0.375 or 0.67
        self.glow:SetAlpha(math.max(0, math.min(1, gl * strength)))
    end)
    return true
end

-- The reminder glow. Returns false when it can't play right now.
function AetherSkins_MailRemind(test)
    if playing then return false end
    local effects = FX()
    if not effects then return false end
    local mm = Minimap and Minimap:GetWidth() or 200
    local k = ((Minimap and Minimap:GetEffectiveScale()) or 1) / (effects:GetEffectiveScale() or 1)
    local startW = math.max(GLOW_W, mm * k * 0.75)              -- 75% of the minimap's width
    local RISE, SHRINK, FADE = 0.15, 1.35, 0.6
    local START = 1 / 2.4                                        -- see-through while big
    playing = "remind"
    effects.env:SetAlpha((test and not HaveMail()) and 1 or 0)  -- a test with no mail still shows where
    effects:Show()
    local t0 = GetTime()
    effects:SetScript("OnUpdate", function(self)
        local t = GetTime() - t0
        local w, a
        if t < RISE then
            w, a = startW, START * (t / RISE)
        elseif t < RISE + SHRINK then
            local u = EaseOut((t - RISE) / SHRINK)
            w, a = startW + (GLOW_W - startW) * u, START + (1 - START) * u
        elseif t < RISE + SHRINK + FADE then
            w, a = GLOW_W, (1 - (t - RISE - SHRINK) / FADE) ^ 1.5
        else
            self:SetScript("OnUpdate", nil)
            Finish()
            return
        end
        self.glow:SetSize(w, w * GLOW_H / GLOW_W)
        self.glow:SetAlpha(a)
    end)
    return true
end

-- ---------- when to play ----------
local hadMail = false
local nextRemind
local waiting                     -- "fly" or "remind", held until combat ends
local loginGrace = true           -- until the login (or /reload) check has run

local function Want(kind)
    if kind == "fly" and not FlyOn() then return end
    if kind == "remind" and not RemindOn() then return end
    if InCombat() then waiting = (waiting == "fly") and "fly" or kind; return end
    local ok = (kind == "fly") and AetherSkins_MailFly() or AetherSkins_MailRemind()
    if ok then nextRemind = GetTime() + REMIND_EVERY end
end

local function MailChanged()
    local now = HaveMail()
    if now and not hadMail then
        nextRemind = GetTime() + REMIND_EVERY
        if not loginGrace then Want("fly") end           -- new mail just came in
    elseif not now then
        nextRemind, waiting = nil, nil                    -- read: no more reminders
    end
    hadMail = now
end

local ev = CreateFrame("Frame")
ev:RegisterEvent("PLAYER_ENTERING_WORLD")
ev:RegisterEvent("UPDATE_PENDING_MAIL")
ev:RegisterEvent("PLAYER_REGEN_ENABLED")
ev:SetScript("OnEvent", function(_, event, isLogin, isReload)
    if not (DB().minimap ~= false) then return end
    if event == "PLAYER_ENTERING_WORLD" then
        if isLogin then
            -- a real login: give the world a few seconds, then fly in if mail waits
            loginGrace = true
            C_Timer.After(5, function()
                loginGrace = nil
                hadMail = HaveMail()
                if hadMail then nextRemind = GetTime() + REMIND_EVERY; Want("fly") end
            end)
        else
            loginGrace = nil
            hadMail = HaveMail()                          -- a /reload: no fly-in, reminders go on
            if hadMail then nextRemind = GetTime() + REMIND_EVERY end
        end
    elseif event == "UPDATE_PENDING_MAIL" then
        MailChanged()
    elseif event == "PLAYER_REGEN_ENABLED" then
        if waiting and HaveMail() then local k = waiting; waiting = nil; Want(k) end
    end
end)

-- every few seconds: is a reminder due?
if C_Timer and C_Timer.NewTicker then
    C_Timer.NewTicker(5, function()
        if HaveMail() ~= hadMail then MailChanged() end
        if nextRemind and HaveMail() and GetTime() >= nextRemind and not playing then Want("remind") end
    end)
end
