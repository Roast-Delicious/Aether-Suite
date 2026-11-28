exec(open('/tmp/chev/build.py').read().split("ALL=list(B)")[0])
KEEP_ALWAYS=['mm_top','mm_bot','mm_left','mm_right','pf_top','pf_left']
REST=['xp_l','xp_r','xp_up','xp_dn','bar1','meter']   # not decided yet: unchanged here
OPT={'1':('Today: top, bottom, side',['win_top','win_bot','win_left'],False),
     '2':('Top only',['win_top'],False),
     '3':('Top and bottom',['win_top','win_bot'],False),
     '4':('None',[],False),
     '5':('None + gold notch on top',[],True)}
S=2560/2419; box=(0,int(120*S),int(1065*S),int(930*S))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
tiles=[]
for k,(t,keep,n) in OPT.items():
    o=compose(keep+KEEP_ALWAYS+REST,n); cv2.imwrite(f'/tmp/chev/win_full_{k}.png',o)
    pil=Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB)).crop(box)
    pil=pil.resize((pil.width*55//100,pil.height*55//100),Image.LANCZOS)
    tile=Image.new('RGB',(pil.width,pil.height+48),(14,20,34)); d=ImageDraw.Draw(tile)
    d.text((10,8),f"{k}  {t}",fill=(255,176,0),font=font); tile.paste(pil,(0,48)); tiles.append(tile)
cols=3; w=tiles[0].width; h=tiles[0].height
g=Image.new('RGB',(cols*w+(cols-1)*14,2*h+14),(8,12,22))
for i,t in enumerate(tiles): g.paste(t,((i%cols)*(w+14),(i//cols)*(h+14)))
g.save('/tmp/chev/window_options.png'); print(g.size)
