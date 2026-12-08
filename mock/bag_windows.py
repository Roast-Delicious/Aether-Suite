# Bag windows (user, Dec 8 14:52): "bag window sizes are a bit all over the
# place" and "can the bag formatting match the pack?". Today each window is
# 4 across but widens to fit its name (the Feed Pouch is the widest), with a
# gold title and the game's empty-slot art. Options drawn at your screenshot's
# size (mock/ref_bagwins.png, 1:1) with your real icons cut from it.
from PIL import Image, ImageDraw, ImageFont
import numpy as np
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'; FR = R + 'AetherHub/Media/Fonts/FiraSans-Regular.ttf'
F = lambda s, b=True: ImageFont.truetype(FB if b else FR, s)
SHOT = Image.open(R + 'mock/ref_bagwins.png').convert('RGB')
import cv2
def _clean():
    a = np.asarray(SHOT).copy(); m = np.zeros(a.shape[:2], np.uint8)
    for x0, y0, x1, y1 in [(498, 145, 840, 350), (148, 368, 422, 688), (503, 528, 770, 752), (810, 400, 1076, 664), (815, 682, 1080, 886)]:
        m[y0:y1, x0:x1] = 255
    small = cv2.resize(a, None, fx=0.25, fy=0.25); ms = cv2.resize(m, None, fx=0.25, fy=0.25)
    fill = cv2.inpaint(small, ms, 9, cv2.INPAINT_TELEA)
    fill = cv2.GaussianBlur(cv2.resize(fill, (a.shape[1], a.shape[0])), (31, 31), 0)
    a[m > 0] = fill[m > 0]
    return Image.fromarray(a)
CLEAN = _clean()
BLUE = (77, 166, 255); GOLD = (255, 176, 0); NAVY = (13, 17, 28); EDGE = (77, 166, 255)
P, S = 58, 56                                     # cell pitch and size on your screen
def cells(x0, y0, n, cols=4):
    return [SHOT.crop((x0 + P * (i % cols), y0 + P * (i // cols), x0 + P * (i % cols) + S, y0 + P * (i // cols) + S)) for i in range(n)]
FEED = cells(512, 218, 8); TOOL = cells(826, 472, 12); _w = cells(832, 753, 8); WOOL5 = [_w[0], _w[1], _w[2], _w[4], _w[5]]; OLD_EMPTY = cells(163, 440, 1)[0]
CHEV = SHOT.crop((928, 403, 958, 428))
BAGS = [("Old Blanchy's Feed Pouch", 8, FEED), ("Small Soul Pouch", 14, []), ("Woolen Bag", 8, []),
        ("Old Toolbox", 12, TOOL), ("Woolen Bag", 8, WOOL5)]
def fill_color(u, n):
    if n and u >= n: return (255, 85, 85)
    if n and u / n >= 0.75: return (255, 176, 0)
    return (90, 220, 120)

def empty_pack():                                 # the pack's free slot: dim navy, dim frame
    im = Image.new('RGB', (S, S), (16, 20, 32)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, S - 1, S - 1], outline=(51, 64, 84)); d.rectangle([1, 1, S - 2, S - 2], outline=(36, 46, 62))
    return im

def window(name, n, items, cols, style, width=None, short=False):
    rows = -(-n // cols)
    w = width or (11 + cols * P - 2 + 13)
    title_h = 42 if style != 'pack' else 44
    h = title_h + rows * P - 2 + 12
    im = Image.new('RGBA', (w, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = 14
    d.rectangle([0, top, w - 1, top + h - 1], fill=NAVY + (242,), outline=EDGE)
    im.alpha_composite(CHEV.convert('RGBA'), (w // 2 - 15, 0))
    used = len(items); cnt = '%d/%d' % (used, n)
    title = name
    if style == 'pack':
        title = name.upper()
        d.rectangle([1, top + 1, w - 2, top + 36], fill=(18, 28, 50))
        d.line([1, top + 37, w - 2, top + 37], fill=(77, 166, 255, 90))
        f = F(15); pf = F(14)
        pw = int(pf.getlength(cnt)) + 18
        px1 = w - 38; px0 = px1 - pw
        d.rounded_rectangle([px0, top + 8, px1, top + 28], radius=10, fill=(14, 20, 34), outline=GOLD)
        d.text(((px0 + px1) // 2, top + 18), cnt, font=pf, fill=fill_color(used, n), anchor='mm')
        room = px0 - 8 - 11
        if f.getlength(title) > room:
            while f.getlength(title + '…') > room: title = title[:-1]
            title = title.rstrip() + '…'
        d.text((11, top + 18), title, font=f, fill=BLUE, anchor='lm')
    else:
        f = F(17); cf = F(14, False)
        cw = int(cf.getlength(cnt))
        d.text((w - 38, top + 18), cnt, font=cf, fill=fill_color(used, n), anchor='rm')
        room = w - 38 - cw - 8 - 11
        if f.getlength(title) > room:
            while f.getlength(title + '…') > room: title = title[:-1]
            title = title.rstrip() + '…'
        d.text((11, top + 18), title, font=f, fill=GOLD, anchor='lm')
    d.rounded_rectangle([w - 30, top + 8, w - 10, top + 28], radius=3, fill=(18, 26, 44), outline=EDGE)
    d.text((w - 20, top + 17), 'x', font=F(14), fill=(230, 235, 245), anchor='mm')
    for i in range(n):
        x = 11 + P * (i % cols); y = top + title_h + P * (i // cols)
        c = items[i] if i < len(items) else (empty_pack() if style in ('pack', 'navy') else OLD_EMPTY)
        im.paste(c, (x, y))
    return im

def scene(opt):
    bg = CLEAN.crop((0, 120, 1130, 1258)).convert('RGBA')
    if opt == 'today':
        return SHOT.crop((0, 120, 1130, 1258)).convert('RGBA')
    if opt == 'D':
        return one_window(bg)
    cols, style = {'A': (5, 'pack'), 'B': (4, 'pack'), 'C': (5, 'navy')}[opt]
    wins = [window(nm, n, it, cols, style) for nm, n, it in BAGS]
    ww = max(x.width for x in wins); wins = [window(nm, n, it, cols, style, ww) for nm, n, it in BAGS]
    # stack up from the lower right in neat columns (as the windows already do), 14 apart
    x_right, y_bottom, top_limit = bg.width - 20, bg.height - 20, 40
    x, y, colw = x_right, y_bottom, 0
    for wnd in wins:
        if y - wnd.height < top_limit: x -= ww + 14; y = y_bottom
        bg.alpha_composite(wnd, (x - wnd.width, y - wnd.height)); y -= wnd.height + 10
    return bg

def one_window(bg):
    # D: one "Your bags" window: each bag a pack-style section (gold name, count, thin line)
    cols = 5; w = 11 + cols * P - 2 + 13
    secs = []
    for nm, n, it in BAGS:
        secs.append((nm, n, it, -(-n // cols)))
    h = 44 + sum(28 + r * P for *_, r in secs) + 6
    im = Image.new('RGBA', (w, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im); top = 14
    d.rectangle([0, top, w - 1, top + h - 1], fill=NAVY + (242,), outline=EDGE)
    im.alpha_composite(CHEV.convert('RGBA'), (w // 2 - 15, 0))
    d.rectangle([1, top + 1, w - 2, top + 36], fill=(18, 28, 50)); d.line([1, top + 37, w - 2, top + 37], fill=(77, 166, 255, 90))
    d.text((11, top + 18), 'YOUR BAGS', font=F(15), fill=BLUE, anchor='lm')
    d.rounded_rectangle([w - 30, top + 8, w - 10, top + 28], radius=3, fill=(18, 26, 44), outline=EDGE)
    d.text((w - 20, top + 17), 'x', font=F(14), fill=(230, 235, 245), anchor='mm')
    y = top + 44
    for nm, n, it, r in secs:
        f = F(16); t = nm
        d.text((11, y + 10), t, font=f, fill=GOLD, anchor='lm')
        tw = f.getlength(t); cnt = '%d/%d' % (len(it), n)
        d.text((11 + tw + 8, y + 10), cnt, font=F(14, False), fill=fill_color(len(it), n), anchor='lm')
        x0 = int(11 + tw + 8 + F(14, False).getlength(cnt) + 8)
        d.line([x0, y + 10, w - 13, y + 10], fill=(77, 166, 255, 90))
        y += 28
        for i in range(n):
            im.paste(it[i] if i < len(it) else empty_pack(), (11 + P * (i % cols), y + P * (i // cols)))
        y += r * P
    bg.alpha_composite(im, (bg.width - 20 - im.width, max(10, bg.height - 20 - im.height)))
    return bg

OPTS = [('today', 'Today'), ('A', 'A  Pack title strip, 5 across, all the same width, navy empty slots (my pick)'),
        ('B', "B  Like A, 4 across: long names get shortened (OLD BLANCHY'S FEED P…)"),
        ('C', 'C  Smallest change: today\'s gold title, 5 across, same width, navy empty slots'),
        ('D', 'D  One "Your bags" window: each bag a pack-style section, 5 across')]
if __name__ == '__main__':
    for k, lab in OPTS:
        im = scene(k).convert('RGB'); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, im.width, 34], fill=(24, 26, 32)); d.text((12, 17), lab, font=F(18), fill=GOLD if 'pick' in lab else (225, 228, 236), anchor='lm')
        im.save(R + 'mock/out_bagwin_%s.png' % k)
    # sheet at half size for comparing
    ims = [Image.open(R + 'mock/out_bagwin_%s.png' % k) for k, _ in OPTS]
    w, h = ims[0].size; s = 0.5
    sheet = Image.new('RGB', (int(w * s) * 3, int(h * s) * 2), (24, 26, 32))
    for i, x in enumerate(ims): sheet.paste(x.resize((int(w * s), int(h * s))), ((i % 3) * int(w * s), (i // 3) * int(h * s)))
    sheet.save(R + 'mock/out_bagwin_sheet.png')
