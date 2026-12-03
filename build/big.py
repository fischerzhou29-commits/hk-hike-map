# 给选中的图再下一份 1280 宽的，点开看大图用。限速，慢慢下，可续传。
import json,os,time,urllib.request,urllib.error,io
from PIL import Image
from photos import PHOTOS
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C=json.load(open(os.path.join(ROOT,'img_cand','cand.json')));OUT=os.path.join(ROOT,'img','big');os.makedirs(OUT,exist_ok=True)
UA={'User-Agent':'hike-map-builder/1.0 (personal offline page)'}
def get(url):
    for k in range(6):
        try:
            time.sleep(2);return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(25*(k+1));continue
            raise
    raise RuntimeError('429')
n=0
for hid,lst in PHOTOS.items():
    for k,(ci,_,_) in enumerate(lst):
        dst=os.path.join(OUT,f"{hid}-{k+1}.jpg")
        if os.path.exists(dst): continue
        u=C[hid][ci]['thumb'].replace('/640px-','/1280px-')
        try:
            im=Image.open(io.BytesIO(get(u))).convert('RGB');im.thumbnail((1400,1400));im.save(dst,quality=80,optimize=True,progressive=True);n+=1
        except Exception as e: print('skip',hid,k,repr(e)[:80],flush=True)
print('done',n,flush=True)
