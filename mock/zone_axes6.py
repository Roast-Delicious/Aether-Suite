# Zone level axes, take 6 (user Dec 23 03:49: "it's difficult to tell the axes
# apart when they're not red"). Runed iron (F) put the level color only in a
# thin glow and tiny runes on near-black blades; gold and green glows vanish
# on the gold and green map. Same axe, the color in the blades:
#   A  colored blades, dark rim        B  A, outleveled zones step back
#   C  the zone's levels in place of the axe
#   python3 mock/zone_axes6.py <shot.png> <out.png>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import zone_axes4 as Z
from zone_axes5 import texture, in_game
GRAY, GREEN, GOLD, RED = Z.GRAY, Z.GREEN, Z.GOLD, Z.RED
FONT = os.path.join(H, '..', 'AetherHub', 'Media', 'Fonts', 'FiraSans-Bold.ttf')
PAINT = {GRAY: (150, 152, 162), GREEN: (40, 215, 85), GOLD: (255, 176, 0), RED: (240, 42, 42)}

def painted(col, N=768):
    """The runed iron axe with its blades in the level color and a dark rim."""
    a = np.asarray(Z.draw(N, GRAY, "F")).astype(np.float32) / 255
    s, c = Z.ctx_for(N); Z.head_path(c, "F"); c.set_source_rgb(1, 1, 1); c.fill(); _, head = Z.arr(s)
    s, c = Z.ctx_for(N); c.rectangle(0.433, 0, 0.134, 1); c.set_source_rgb(1, 1, 1); c.fill(); _, mid = Z.arr(s)
    head = head * (1 - mid)
    solid = np.clip((a[..., 3] - .75) * 4, 0, 1)                        # drop the soft glow
    s, c = Z.ctx_for(N); Z.head_path(c, "F"); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_line_width(.02); c.stroke(); _, hs = Z.arr(s)
    s, c = Z.ctx_for(N); c.rectangle(.435, 0, .13, 1); c.set_source_rgb(1, 1, 1); c.fill(); _, col_m = Z.arr(s)
    body = np.maximum(hs, solid * col_m)
    yy = np.linspace(0, 1, N, dtype=np.float32)[:, None]
    P = np.array(PAINT[col], np.float32) / 255
    lum = a[..., :3].mean(2); g = cv2.GaussianBlur(lum, (0, 0), 2)
    shade = np.clip(1.16 - 0.75 * yy + (g - 0.25) * 0.35, .45, 1.25)      # lit from above, the hammered iron showing through
    paint = P[None, None] * np.minimum(shade, 1)[..., None] + np.clip(shade - 1, 0, 1)[..., None] * .8
    s, c = Z.ctx_for(N); Z.head_path(c, "F"); c.clip(); Z.edge_path(c, "F", 0); c.set_line_width(.075); c.set_source_rgba(1, 1, 1, .5); c.stroke(); _, bev = Z.arr(s)
    paint = paint * (1 - bev[..., None]) + bev[..., None]
    rgb = a[..., :3] * (1 - head[..., None]) + np.clip(paint, 0, 1) * head[..., None]
    k = int(N * .036) * 2 + 1
    rim = cv2.GaussianBlur(cv2.dilate(body, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), 2)
    out_a = np.maximum(rim, body)
    out = rgb * body[..., None] + np.array([.05, .045, .05]) * (1 - body[..., None])
    im = Image.fromarray((np.dstack([np.clip(out, 0, 1), out_a]) * 255 + .5).astype(np.uint8), 'RGBA')
    return Z.shrink(im, 128, 0.5)

PX = 37                                 # 24 UI units on the user's screen

def scene(path):
    """The shot, the same with its axes painted out, and where they go."""
    shot = Image.open(path).convert('RGB'); s = shot.size[0] / 2419
    K = 1620 / (540 * s); OX, OY = 200 * s, 260 * s
    # blade centres, read off a zoom of the shot; the zones' levels (you: 35)
    P = [((557, 18), GRAY, "20–31"), ((903, 533), GRAY, "20–30"), ((966, 838), GRAY, "10–20"), ((580, 892), GRAY, "4–12"), ((395, 1505), GRAY, "5–10"),
         ((856, 1541), GRAY, "15–25"), ((131, 1770), GRAY, "10–18"), ((553, 1812), GRAY, "19–30"), ((941, 138), GREEN, "30–40"),
         ((618, 1100), RED, "43–48"), ((670, 1308), RED, "50–59"), ((734, 1795), RED, "50–60"), ((884, 1968), RED, "46–55"),
         ((1059, 1111), GOLD, "36–45"), ((1136, 1322), GOLD, "36–44"), ((1067, 1772), GOLD, "36–43")]
    spots = [(OX + x / K, OY + y / K + .112 * PX, c, t) for (x, y), c, t in P]
    m = np.zeros((shot.size[1], shot.size[0]), np.uint8); old = np.asarray(in_game(texture(RED), PX))[..., 3]
    om = cv2.dilate((old > 12).astype(np.uint8) * 255, np.ones((5, 5), np.uint8), borderType=cv2.BORDER_CONSTANT)
    om = cv2.copyMakeBorder((old > 12).astype(np.uint8) * 255, 4, 4, 4, 4, cv2.BORDER_CONSTANT); om = cv2.dilate(om, np.ones((5, 5), np.uint8))
    for x, y, _, _ in spots:
        x0, y0 = int(round(x - PX / 2)) - 4, int(round(y - PX / 2)) - 4
        m[y0:y0 + om.shape[0], x0:x0 + om.shape[1]] |= om
    clean = Image.fromarray(cv2.inpaint(np.asarray(shot), m, 5, cv2.INPAINT_TELEA)).convert('RGBA')
    return shot, clean, spots, s

if __name__ == "__main__":
    shot, clean, spots, s = scene(sys.argv[1])
    tex = {c: painted(c) for c in PAINT}; now = {c: texture(c) for c in PAINT}
    def axes(dim):
        p = clean.copy()
        for x, y, c, _ in spots:
            px = PX if not (dim and c == GRAY) else 29
            ic = in_game(tex[c], px)
            if dim and c == GRAY: ic.putalpha(ic.getchannel('A').point(lambda v: int(v * .6)))
            p.alpha_composite(ic, (int(round(x - px / 2)), int(round(y - px / 2))))
        return p
    def plates():
        p = clean.copy(); d = ImageDraw.Draw(p); f = ImageFont.truetype(FONT, 17)
        for x, y, c, t in spots:
            y -= 4; w = d.textlength(t, font=f) / 2 + 6
            d.rounded_rectangle([x - w, y - 11, x + w, y + 11], 6, fill=(9, 12, 20, 235), outline=PAINT[c] + (255,), width=2)
            d.text((x, y), t, font=f, fill=PAINT[c] + (255,), anchor='mm')
        return p
    looks = [("Now", shot, now), ("A  Color in the blades", axes(False), tex), ("B  A, outgrown zones fade back", axes(True), tex), ("C  Level numbers instead", plates(), None)]
    box = [int(v * s) for v in (232, 262, 672, 918)]
    bw, bh = box[2] - box[0], box[3] - box[1]
    f = ImageFont.truetype(FONT, 30); G = 16
    W = Image.new('RGB', (2 * bw * 2 + 3 * G, 2 * (bh * 2 + 56) + G), (11, 14, 22)); d = ImageDraw.Draw(W)
    for i, (lab, im, _) in enumerate(looks):
        x, y = G + (i % 2) * (bw * 2 + G), (i // 2) * (bh * 2 + 56)
        d.text((x, y + 10), lab, font=f, fill=(255, 176, 0))
        W.paste(im.convert('RGB').crop(box).resize((bw * 2, bh * 2), Image.LANCZOS), (x, y + 52))
    W.save(sys.argv[2])
    A = Image.new('RGB', (4 * bw + 5 * G, bh + 56 + 250), (11, 14, 22)); d = ImageDraw.Draw(A); f = ImageFont.truetype(FONT, 24)
    for i, (lab, im, _) in enumerate(looks):
        x = G + i * (bw + G); d.text((x, 12), lab, font=f, fill=(255, 176, 0)); A.paste(im.convert('RGB').crop(box), (x, 50))
    for j, (t, lab) in enumerate(((now, "Now, close up"), (tex, "A and B, close up"))):
        x = G + j * 2 * (bw + G); d.text((x, bh + 62), lab, font=f, fill=(200, 205, 215))
        for n, c in enumerate((GRAY, GREEN, GOLD, RED)):
            bg = clean.crop((int(400 * s), int(660 * s), int(400 * s) + 40, int(660 * s) + 40)).resize((190, 190)); ic = t[c].resize((180, 180), Image.LANCZOS)
            bg.alpha_composite(ic, (5, 5)); A.paste(bg.convert('RGB'), (x + n * 206, bh + 98))
    A.save(sys.argv[2].replace('.png', '_actual_size.png'))
