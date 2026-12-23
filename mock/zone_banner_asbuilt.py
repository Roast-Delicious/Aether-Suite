# As-built check (Dec 23): runs AetherCoords' own map code over the zones of
# the user's 03:49 shot and draws the shipped textures where it puts them.
#   cd tools; python3 ../mock/zone_banner_asbuilt.py <shot.png> <out.png>
import sys, os
SHOT, OUT = sys.argv[1:3]
exec(open('coords_zone_levels_test.py').read().split("ok = True")[0])
sys.path.insert(0, '../mock')
import quest_shield8 as S
from zone_axes6 import scene, FONT
from PIL import Image, ImageDraw, ImageFont
shot, clean, spots, s = scene(SHOT); ground, Q, k, w, h = S.ground(clean, s); U = S.U
ids = [1424, 1437, 1432, 1426, 1429, 1433, 1436, 1431, 1417, 1427, 1428, 1430, 1419, 1418, 2548, 1435]      # the shot's zones, in zone_axes6's order
sh = [(x + S.CX * k, y + S.CY * k, n) for x, y, n in Q]; shid = [1424, 1417, 1437, 1426, 1455, 1418, 1453, 1431, 1435]
W, H = 1000, L.eval('WorldMapFrame.ScrollContainer.Child:GetHeight()')
L.execute('local M = getmetatable(CreateFrame("Frame")); M.SetTextColor = function(s, r, g, b) s.col = { r, g, b } end; LEVEL = 35; AetherCoords_SpotFix[50] = {}; ZL = {}')
def spot(i, x, y): L.execute('info[%d] = { name = "Z%d", parentMapID = 50, mapType = 3 }; AetherCoords_SpotFix[50][%d] = { %r, %r }' % (i, i, i, x / U / W, y / U / H))
for i, (x, y, _, _) in zip(ids, spots): spot(i, x, y)
for i, (x, y, n) in zip(shid, sh):
    spot(i, x, y); L.execute('local function q(n) local o = {} for i = 1, n do o[i] = { level = 30, title = "q" } end return o end; ZL[#ZL + 1] = { map = %d, name = "Z", ready = q(%d), open = q(%d), avail = q(%d) }' % (i, *n))
L.execute('AetherLedger_API = { JournalZones = function() return ZL end }; WorldMapFrame:Show(); SlashCmdList.AETHERCOORDS("badges on")')
tiles = []; box = [int(v * s) for v in (232, 262, 672, 918)]
for fac in ("Alliance", "Horde"):
    L.execute('FACTION = "%s"; SHOWNMAP = 100; Tick(); SHOWNMAP = 50; Tick()' % fac); p = ground.copy()
    med = lambda t: Image.open('../AetherHub/Media/' + t.split('\\')[-1] + '.tga').convert('RGBA')
    items = sorted(L.eval('Badges()').values(), key=lambda b: b.point[5])
    print(fac, len([b for b in items if b.mark.text]), 'marked', len([b for b in items if not b.mark.text]), 'blank')
    for b in items:
        z = .62; kk = k * z; x, y = b.point[4] * z * U, -b.point[5] * z * U
        im = S.fit(med(b.art.texture).crop((0, 0, 148, 168)), round(148 * kk), round(168 * kk)); tx, ty = x - 117 * kk / 2, y - 64 * kk
        im2 = Image.new('RGBA', p.size, (0, 0, 0, 0)); im2.paste(im, (round(tx - 15.7 * kk), round(ty - 9.25 * kk))); p.alpha_composite(im2)
        if b.mark.text:                                  # the mark, where and as big as the addon puts it
            q = b.mark.point; f2 = ImageFont.truetype(FONT, round(.72 * 30 * z * U)); d2 = ImageDraw.Draw(p); asc, desc = f2.getmetrics(); c = b.mark.col
            d2.text((tx + q[4] * z * U - d2.textlength(b.mark.text, font=f2) / 2, ty - q[5] * z * U - (asc + desc) / 2), b.mark.text, font=f2, fill=tuple(round(c[n] * 255) for n in (1, 2, 3)), stroke_width=1, stroke_fill=(0, 0, 0))
    tiles.append((fac, p.convert('RGB').crop(box)))
bw, bh = tiles[0][1].size; G = 16; f = ImageFont.truetype(FONT, 34); B = Image.new('RGB', (4 * bw + 3 * G, 2 * bh + 70), (11, 14, 22)); d = ImageDraw.Draw(B)
for i, (n, im) in enumerate(tiles): x = G + i * (2 * bw + G); d.text((x, 8), n, font=f, fill=(255, 176, 0)); B.paste(im.resize((2 * bw, 2 * bh), Image.LANCZOS), (x, 56))
B.save(OUT)
