exec(open('/tmp/chev/build.py').read().split("ALL=list(B)")[0])
BASE=['mm_top','mm_bot','mm_left','mm_right','pf_top','pf_left','win_top','bar1','meter']
OPT={'A':('Today: ends + mark',['xp_l','xp_r','xp_up','xp_dn']),
     'B':('Mark only',['xp_up','xp_dn']),
     'C':('Ends only',['xp_l','xp_r']),
     'D':('One chevron above the mark',['xp_up']),
     'E':('None (gold tick line only)',[])}
S=2560/2419; box=(int(1235*S),int(1300*S),int(2105*S),int(1372*S))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
rows=[]
for k,(t,keep) in OPT.items():
    o=compose(BASE+keep); cv2.imwrite(f'/tmp/chev/xp_full_{k}.png',o)
    pil=Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB)).crop(box)
    z=pil.resize((pil.width*2,pil.height*2),Image.LANCZOS)
    row=Image.new('RGB',(z.width,40+pil.height+10+z.height),(14,20,34)); d=ImageDraw.Draw(row)
    d.text((10,6),f"{k}  {t}",fill=(255,176,0),font=font)
    row.paste(pil,(0,40)); row.paste(z,(0,40+pil.height+10)); rows.append(row)
g=Image.new('RGB',(rows[0].width,sum(r.height+12 for r in rows)),(8,12,22)); y=0
for r in rows: g.paste(r,(0,y)); y+=r.height+12
g.save('/tmp/chev/xp_options.png'); print(g.size)
