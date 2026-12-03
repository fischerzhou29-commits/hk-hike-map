import json,sys,urllib.request,urllib.parse,urllib.error,os,time,re
OUT=sys.argv[1]
Q={'dragons-back':["Dragon's Back Hong Kong trail","Shek O Peak view","Shek O village","Big Wave Bay Hong Kong Island"],
'peak-lugard-high-west':["Lugard Road view","High West Hong Kong","Lugard Road path","Victoria City boundary stone Hatton Road"],
'the-twins-violet-hill':["The Twins Hong Kong Wilson Trail","Violet Hill Hong Kong","Tsz Lo Lan Shan Path","Wilson Trail Stage 1 Stanley Gap"],
'jardines-lookout-siu-ma-shan':["Jardine's Lookout hill view","Siu Ma Shan","Wilson Trail Stage 2","Mount Butler Hong Kong"],
'hung-heung-lo-fung':["Red Incense Burner Summit","紅香爐峰","Braemar Hill view Victoria Harbour"],
'mount-davis':["Mount Davis Battery","Mount Davis Hong Kong view","摩星嶺 炮台","Victoria Road Detention Centre"],
'cape-daguilar':["Cape D'Aguilar","Cape D'Aguilar Lighthouse","Cape D'Aguilar whale skeleton","Cape D'Aguilar Marine Reserve cave"],
'lion-rock':["Lion Rock Hong Kong","Lion Rock summit view Kowloon","Lion Rock head trail","獅子山 山頂"],
'fei-ngo-shan':["Kowloon Peak","Suicide Cliff Kowloon Peak","飛鵝山 自殺崖","Fei Ngo Shan Road view"],
'devils-peak':["Devil's Peak Hong Kong","Devil's Peak Redoubt","Lei Yue Mun view Devil's Peak","Gough Battery Devil's Peak"],
'garden-hill':["Garden Hill Sham Shui Po","嘉頓山","Mei Ho House","Sham Shui Po view from hill"],
'kam-shan':["Kam Shan Country Park","Kam Shan monkeys","Kowloon Reservoir","Shek Lei Pui Reservoir"],
'tai-mo-shan':["Tai Mo Shan","Tai Mo Shan summit radar","Tai Mo Shan Road","Tai Mo Shan frost"],
'needle-grass-hill':["Needle Hill Hong Kong","Grassy Hill Hong Kong","Shing Mun Reservoir","針山 石級"],
'ma-on-shan-tiu-shau-ngam':["Ma On Shan peak","The Hunchbacks Hong Kong","Pyramid Hill Hong Kong","Ngong Ping Ma On Shan plateau","吊手岩"],
'pat-sin-leng':["Pat Sin Leng","八仙嶺 仙姑峰","Pat Sin Leng ridge trail","Plover Cove Pat Sin Leng"],
'tai-to-yan':["Tai To Yan","大刀屻","Tai To Yan ridge"],
'sharp-peak-tai-long-wan':["Sharp Peak Sai Kung","蚺蛇尖","Tai Long Wan Sai Kung","Ham Tin Wan"],
'high-island-east-dam-po-pin-chau':["Po Pin Chau","High Island Reservoir East Dam","High Island hexagonal columns","萬宜水庫 東壩"],
'tiu-yue-yung-high-junk-peak':["High Junk Peak","釣魚翁","Clear Water Bay Peninsula ridge","Po Toi O"],
'castle-peak-tsing-shan':["Castle Peak Hong Kong","Tsing Shan Monastery","青山 高山第一","Castle Peak summit Tuen Mun view"],
'lantau-peak':["Lantau Peak","Lantau Peak summit sunrise","Lantau Trail Section 3","Wisdom Path Lantau"],
'sunset-peak':["Sunset Peak Hong Kong","Lantau Mountain Camp","大東山 芒草","爛頭營"],
'kau-nga-ling':["Kau Nga Ling","狗牙嶺","Dog Teeth Range Lantau"],
'tai-o-fu-shan':["Tai O Fu Shan","大澳 虎山","Tai O stilt houses","General Rock Tai O"],
'lamma-family-trail':["Lamma Island Family Trail","Yung Shue Wan","Sok Kwu Wan","Lamma Winds turbine","Kamikaze Cave Lamma"],
'po-toi':["Po Toi island","Po Toi Mo's Old House","Po Toi lighthouse 126","Po Toi Buddha Hand Rock","Po Toi pier"],
'cheung-chau':["Cheung Chau","Cheung Po Tsai Cave","Cheung Chau Mini Great Wall","Cheung Chau harbour view"]}
UA={'User-Agent':'hike-map-builder/1.0 (personal offline page)'}
def get(url):
    for k in range(6):
        try:
            time.sleep(1.5)
            return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(25*(k+1))
    raise RuntimeError('429 x6')
def strip(x): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',x or '')).strip()
mp=os.path.join(OUT,'cand.json'); meta=json.load(open(mp)) if os.path.exists(mp) else {}
for hid,qs in Q.items():
    if hid in meta: continue
    seen=set(); lst=[]
    for q in qs:
        try:
            u="https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=6&gsrsearch="+urllib.parse.quote(q+" filetype:bitmap")+"&prop=imageinfo&iiprop=url|extmetadata|size&iiurlwidth=640"
            pages=json.loads(get(u)).get('query',{}).get('pages',{})
        except Exception as e:
            print('err',hid,q,repr(e)[:100],flush=True); continue
        for pg in sorted(pages.values(),key=lambda p:p.get('index',99)):
            t=pg['title']; ii=(pg.get('imageinfo') or [{}])[0]
            if t in seen or not t.lower().endswith(('.jpg','.jpeg')) or ii.get('width',0)<900: continue
            if len([c for c in lst if c['q']==q])>=4: break
            seen.add(t); em=ii.get('extmetadata',{})
            lst.append(dict(q=q,title=t,thumb=ii.get('thumburl'),page=ii.get('descriptionurl'),w=ii.get('width'),h=ii.get('height'),
                desc=strip(em.get('ImageDescription',{}).get('value'))[:200],artist=strip(em.get('Artist',{}).get('value'))[:60],
                license=em.get('LicenseShortName',{}).get('value',''),date=strip(em.get('DateTimeOriginal',{}).get('value'))[:20]))
    lst=lst[:14]
    for i,c in enumerate(lst):
        try:
            c['local']=f"{hid}__{i:02d}.jpg"; open(os.path.join(OUT,c['local']),'wb').write(get(c['thumb']))
        except Exception as e:
            c['local']=None; print('dl err',hid,i,repr(e)[:80],flush=True)
    meta[hid]=lst; json.dump(meta,open(mp,'w'),ensure_ascii=False,indent=1)
    print('ok',hid,len(lst),flush=True)
