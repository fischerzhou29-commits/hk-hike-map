import json,sys,os
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open(os.path.join(ROOT,'img_cand','cand.json')))
out=sys.argv[1]
try: F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
except: F=ImageFont.load_default()
for hid in sys.argv[2:]:
    lst=C[hid]; cols=4; W,H=420,280; rows=(len(lst)+cols-1)//cols
    sh=Image.new('RGB',(cols*W,rows*H),'white'); d=ImageDraw.Draw(sh)
    for i,c in enumerate(lst):
        if not c.get('local'): continue
        im=Image.open(os.path.join(ROOT,'img_cand',c['local'])).convert('RGB'); im.thumbnail((W-6,H-6))
        x,y=(i%cols)*W,(i//cols)*H; sh.paste(im,(x+3,y+3)); d.rectangle([x+3,y+3,x+58,y+44],fill='black'); d.text((x+8,y+5),str(i),fill='yellow',font=F)
    sh.save(os.path.join(out,hid+'.jpg'),quality=80)
    print('##',hid)
    for i,c in enumerate(lst): print(f" {i} [{c['q']}] {c['title'][5:70]} | {c['desc'][:110]} | {c['date'][:10]} {c['license']}")
