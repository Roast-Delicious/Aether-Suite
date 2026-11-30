# The Aether logo A in place (user, Nov 30 15:02): on the minimap button and
# as AetherHub's corner crest, "like the auction house" (Skins' window crests:
# a round badge on the window's top-left corner). Hub from the user's 11:56
# video (about 1.35 px per UI unit), minimap from the 07:57 video.
exec(open('aether_logo.py').read().split('\nOPTS = [("A", "Chevron A")')[0])
HUB = '/home/claude/vid/flat/hub_src.png'
hub = Image.open(HUB).convert('RGB')
hub = inpaint(hub, [(1138, 190, 1168, 214)])          # the 3D chevron on the window top...
chevron(hub, 'double', 'up', 1152, 201, 22)           # ...becomes the flat one (A)
BAR = (20, 39, 72)
FB = ImageFont.truetype(FONT, 22); FV = ImageFont.truetype(FONT, 19)
LEFT, TOP, BAR_T, BAR_B = 656, 210, 214, 249
def title(im, x):
    d = ImageDraw.Draw(im)
    d.rectangle((LEFT + 3, BAR_T + 1, 1080, BAR_B - 1), fill=BAR)
    d.text((x, 231), "AETHER HUB", font=FB, fill=(77, 166, 255), anchor="lm")
    w = d.textlength("AETHER HUB ", font=FB)
    d.text((x + w, 232), "v1.22.1", font=FV, fill=(200, 204, 212), anchor="lm")
def crest(im, cx, cy, D):
    big = logo("A", 512)
    # a soft shadow under the crest, like the window crests
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - D / 2 + 2, cy - D / 2 + 4, cx + D / 2 + 2, cy + D / 2 + 4), fill=(0, 0, 0, 120))
    base = im.convert('RGBA'); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ic = big.resize((int(D), int(D)), Image.LANCZOS); base.alpha_composite(ic, (int(cx - D / 2), int(cy - D / 2)))
    return base.convert('RGB')
# H1: big crest on the corner (like the spellbook's and auction house's), title moved right
h1 = hub.copy(); title(h1, LEFT + 92); h1 = crest(h1, LEFT + 30, TOP + 26, 84)
# H2: small icon in the title bar, in front of the name
h2 = hub.copy(); title(h2, LEFT + 52); h2 = crest(h2, LEFT + 30, (BAR_T + BAR_B) / 2, 30)
# minimap: flat ring, flat chevrons A, logo on the button
m = mm_clean.copy(); flat_ring(m)
for dirn, cx, cy in CHEVS: chevron(m, "double", dirn, cx, cy, 22)
ORB = (112, 307)
ImageDraw.Draw(m).ellipse((ORB[0] - 20, ORB[1] - 20, ORB[0] + 20, ORB[1] + 20), fill=None)
ic = logo("A", 512).resize((36, 36), Image.LANCZOS); m.paste(ic, (ORB[0] - 18, ORB[1] - 18), ic)
crop = (600, 150, 1250, 470)
lab = ImageFont.truetype(FONT, 24); small = ImageFont.truetype(FONT, 17)
cw, ch = crop[2] - crop[0], crop[3] - crop[1]
sheet = Image.new('RGB', (cw * 2 + 60 + m.width + 20, max(ch * 2, m.height) + 120), (24, 26, 32)); sd = ImageDraw.Draw(sheet)
sd.text((20, 10), "Actual size (the Hub as in your video, and your minimap)", font=small, fill=(200, 204, 212))
for i, (name, im) in enumerate([("H1  Big crest on the corner (like the auction house)", h1), ("H2  Small icon in the title bar", h2)]):
    y = 40 + i * (ch + 50)
    sd.text((20, y), name, font=lab, fill=(230, 232, 238))
    sheet.paste(im.crop(crop), (20, y + 34))
sd.text((cw + 60, 40), "Minimap", font=lab, fill=(230, 232, 238))
sheet.paste(m, (cw + 60, 74))
sheet = sheet.crop((0, 0, cw + 60 + m.width + 20, 40 + 2 * (ch + 50) - 6))
sheet.save('out_logo_place.png')
# a 2x of both crest corners
z = Image.new('RGB', (2 * 360 + 60, 2 * 140 + 80), (24, 26, 32)); zd = ImageDraw.Draw(z)
for i, (name, im) in enumerate([("H1 (2x)", h1), ("H2 (2x)", h2)]):
    zd.text((20 + i * 380, 10), name, font=lab, fill=(230, 232, 238))
    z.paste(im.crop((630, 180, 990, 320)).resize((720 // 2 * 2 // 2 * 1, 280 // 2 * 2 // 2 * 1)).resize((340, 132)), (20 + i * 380, 44)) if False else z.paste(im.crop((630, 180, 810, 320)).resize((360, 280), Image.LANCZOS), (20 + i * 380, 44))
z.save('out_logo_place_zoom.png')
print("ok")
