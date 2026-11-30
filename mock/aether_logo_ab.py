# Logo: the chevron A from A with the blue orbit from B (user, Nov 30 15:04).
exec(open('aether_logo_place.py').read().split("# H1: big crest")[0])
def logo_ab(N=512, tilt=-22, orbit_front=True):
    L = Image.new('RGBA', (N * 2, N * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c, r = N, N * 0.96
    base_disc(d, c, r)
    def orbit(front_only=False):
        o = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(o)
        od.ellipse((c - r * 0.82, c - r * 0.30, c + r * 0.82, c + r * 0.30), outline=BLUE + (255,), width=int(r * 0.06))
        if front_only:             # the near (lower) half of the orbit, before tilting it
            a = np.asarray(o).copy(); a[:int(c), :, 3] = 0; o = Image.fromarray(a)
        return o.rotate(tilt, resample=Image.BICUBIC, center=(c, c))
    L = Image.alpha_composite(L, orbit()); d = ImageDraw.Draw(L)            # behind the A
    w = r * 0.16
    stroke(d, [(c - r * 0.48, c + r * 0.50), (c, c - r * 0.52), (c + r * 0.48, c + r * 0.50)], GOLD, w)
    stroke(d, [(c - r * 0.22, c + r * 0.30), (c, c + r * 0.06), (c + r * 0.22, c + r * 0.30)], GOLD, w * 0.85)
    if orbit_front:
        L = Image.alpha_composite(L, orbit(True))                           # the front of the orbit passes over the A
    return L.convert('RGBa').resize((N, N), Image.LANCZOS).convert('RGBA')
logo = lambda kind, N=512: logo_ab(N)
lab = ImageFont.truetype(FONT, 24); small = ImageFont.truetype(FONT, 17)
h1 = hub.copy(); title(h1, LEFT + 92); h1 = crest(h1, LEFT + 30, TOP + 26, 84)
m = mm_clean.copy(); flat_ring(m)
for dirn, cx, cy in CHEVS: chevron(m, "double", dirn, cx, cy, 22)
ORB = (112, 307)
ic = logo_ab(512).resize((36, 36), Image.LANCZOS); m.paste(ic, (ORB[0] - 18, ORB[1] - 18), ic)
big = logo_ab(512).resize((300, 300), Image.LANCZOS)
behind = logo_ab(512, orbit_front=False).resize((300, 300), Image.LANCZOS)
crop = (600, 150, 1250, 470); cw, ch = crop[2] - crop[0], crop[3] - crop[1]
W = 20 + 320 + 320 + 20
sheet = Image.new('RGB', (max(W, cw + m.width + 60), 400 + ch + 60), (24, 26, 32)); sd = ImageDraw.Draw(sheet)
sd.text((20, 10), "A + B: the chevron A with the blue orbit", font=lab, fill=(230, 232, 238))
sd.text((20, 46), "orbit passes in front of the A", font=small, fill=(200, 204, 212)); sheet.paste(big, (20, 72), big)
sd.text((340, 46), "orbit only behind the A", font=small, fill=(200, 204, 212)); sheet.paste(behind, (340, 72), behind)
sd.text((20, 386), "Actual size: the Hub (big corner crest, H1) and your minimap", font=small, fill=(200, 204, 212))
sheet.paste(h1.crop(crop), (20, 410)); sheet.paste(m, (cw + 40, 410 - 20))
sheet = sheet.crop((0, 0, cw + 40 + m.width + 20, 410 + max(ch, m.height - 20) - 10))
sheet.save('out_logo_ab.png'); print("ok")
