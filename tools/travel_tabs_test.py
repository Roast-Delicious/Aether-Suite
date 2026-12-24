# The route tabs with a risky way (Ledger 1.30.0, design A of mock/
# route_choice.py): every text fits its tab, with real Fira metrics, for two
# and three tabs, and the window as built, drawn: /tmp/tabs_*.png
src = open('travel_window_test.py').read(); exec(src[:src.index("def run(dest")])
L.execute('GetTime = function() return 0 end; UnitLevel = function() return 25 end')
ok = True
D = "danger={ risk={ n=2, names={'Badlands','Riverglades'}, text='mobs 36-45' } }"
CASES = [('three', "alt={ walk=1140, risk=800, hearth=650, %s }" % D, 'risk'), ('safe', "alt={ walk=1140, risk=800, hearth=650, %s }" % D, 'walk'), ('long', "alt={ walk=7200, risk=6000, hearth=6600, %s }" % D, 'walk'),
         ('two', "alt={ walk=1140, risk=800, %s }" % D, 'walk'), ('old', "alt={ walk=840, hearth=780, danger={} }", 'walk')]
STEPS = ["Loch Modan: head southeast to Badlands (48, 73), coming in at 48, 6 (mobs 36-45)", "Badlands: head south to Riverglades, coming in at 32, 30 (mobs 36-44)", "Riverglades: head southwest to Redridge Mountains (16, 69), coming in at 45, 8", "Walk to Marshal Marris in Redridge Mountains (30, 45)"]
L.execute('MAPS[1433] = "Redridge Mountains"')
sc = K * SS; ims = []
for name, alt, choice in CASES:
    L.execute('T = { dest = { name = "Marshal Marris", map = 1433 }, steps = {}, at = 1, choice = "%s", %s }' % (choice, alt))
    for s in STEPS: L.execute('table.insert(T.steps, { text = %r })' % s)
    L.execute('TEST_Render(T, "1,840 yards southeast")')
    w = L.eval('AetherLedgerTravel'); W, H = w.w, w.h
    im = Image.new('RGB', (int((W + 20) * sc), int((H + 20) * sc)), (40, 44, 36)); d = ImageDraw.Draw(im); o = 10 * sc
    d.rectangle([o, o, o + W * sc, o + H * sc], fill=(13, 15, 23), outline=(77, 166, 255), width=int(sc)); d.rectangle([o + 2 * sc, o + 2 * sc, o + (W - 2) * sc, o + 26 * sc], fill=(19, 40, 74))
    d.text((o + 10 * sc, o + 8 * sc), w.title.text, font=pil('AetherFontNormal'), fill=(255, 176, 0))
    seen = []; bottom = 0
    for key in ('tabWalk', 'tabRisk', 'tabHearth'):
        b = w[key]
        if not b.shown: continue
        x, y = b.pts[1][4], -b.pts[1][5]; on = key.lower()[3:] == choice; seen.append(b.name.text); bottom = max(bottom, y + b.h)
        d.rectangle([o + x * sc, o + y * sc, o + (x + b.w) * sc, o + (y + b.h) * sc], fill=(18, 43, 82) if on else (8, 23, 48), outline=(70, 150, 230) if on else (40, 80, 125), width=int(sc))
        if on: d.rectangle([o + (x + 6) * sc, o + (y + b.h - 3) * sc, o + (x + b.w - 6) * sc, o + (y + b.h - 1) * sc], fill=(255, 176, 0))
        for f in (b.name, b.time, b.note):
            tx = f.text or ''; px, py = f.pts[1][2], -f.pts[1][3]; lw = width('AetherFontHighlightSmall', tx)
            if px + lw > b.w - 4 or (tx and py + 13 > b.h): ok = False; print('FAIL', name, 'does not fit its tab:', tx, round(px + lw), 'in', round(b.w))
            d.text((o + (x + px) * sc, o + (y + py) * sc), tx, font=pil('AetherFontHighlightSmall'), fill=tuple(int(c * 255) for c in list(f.color.values())[:3]))
        if x + b.w > W - 6: ok = False; print('FAIL', name, 'tab past the edge')
    first = -w.rows[1].text.pts[1][5]
    if first < bottom + 4: ok = False; print('FAIL', name, 'steps under the tabs')
    for r in w.rows.values():
        if not r.text.shown: continue
        y = -r.text.pts[1][5]
        for i, line in enumerate(wrap(r.text.font, r.text.text, r.text.w)): d.text((o + 24 * sc, o + (y + i * 13.7) * sc), line, font=pil(r.text.font), fill=tuple(int(c * 255) for c in list(r.text.color.values())[:3]))
    d.text((o + 10 * sc, o - w.extra.pts[1][5] * sc), w.extra.text, font=pil('AetherFontHighlightSmall'), fill=(255, 255, 255))
    print('ok  ' if ok else 'FAIL', name, '%dx%d' % (W, H), seen); im.save('/tmp/tabs_%s.png' % name)
print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
