import json,sys,urllib.request,urllib.parse,urllib.error,os,time
OUT=sys.argv[1]
T={'dragons-back':[("en","Dragon's Back"),("zh","龍脊")],
'peak-lugard-high-west':[("en","Lugard Road"),("en","High West")],
'the-twins-violet-hill':[("en","The Twins (Hong Kong)"),("en","Violet Hill (Hong Kong)"),("zh","孖崗山")],
'jardines-lookout-siu-ma-shan':[("en","Jardine's Lookout"),("zh","渣甸山")],
'hung-heung-lo-fung':[("zh","紅香爐峰"),("en","Braemar Hill")],
'mount-davis':[("en","Mount Davis, Hong Kong"),("zh","摩星嶺")],
'cape-daguilar':[("en","Cape D'Aguilar"),("zh","鶴咀")],
'lion-rock':[("en","Lion Rock")],
'fei-ngo-shan':[("en","Kowloon Peak"),("zh","飛鵝山")],
'devils-peak':[("en","Devil's Peak, Hong Kong"),("zh","魔鬼山")],
'garden-hill':[("zh","嘉頓山"),("en","Garden Hill, Hong Kong")],
'kam-shan':[("en","Kam Shan Country Park"),("zh","金山郊野公園")],
'tai-mo-shan':[("en","Tai Mo Shan")],
'needle-grass-hill':[("en","Needle Hill"),("zh","針山")],
'ma-on-shan-tiu-shau-ngam':[("en","Ma On Shan (peak)"),("zh","馬鞍山 (香港山峰)")],
'pat-sin-leng':[("en","Pat Sin Leng")],
'tai-to-yan':[("en","Tai To Yan"),("zh","大刀屻")],
'sharp-peak-tai-long-wan':[("en","Sharp Peak"),("zh","蚺蛇尖")],
'high-island-east-dam-po-pin-chau':[("zh","破邊洲"),("en","High Island Reservoir")],
'tiu-yue-yung-high-junk-peak':[("en","High Junk Peak"),("zh","釣魚翁")],
'castle-peak-tsing-shan':[("en","Castle Peak (Hong Kong)"),("zh","青山 (香港)")],
'lantau-peak':[("en","Lantau Peak")],
'sunset-peak':[("en","Sunset Peak (Hong Kong)"),("zh","大東山")],
'kau-nga-ling':[("en","Kau Nga Ling"),("zh","狗牙嶺")],
'tai-o-fu-shan':[("en","Tai O"),("zh","大澳")],
'lamma-family-trail':[("en","Lamma Island")],
'po-toi':[("en","Po Toi"),("zh","蒲台島")],
'cheung-chau':[("en","Cheung Chau")]}
UA={'User-Agent':'hike-map-builder/1.0 (personal offline page)'}
def get(url):
    for k in range(6):
        try:
            time.sleep(2.5)
            return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(20*(k+1))
    raise RuntimeError('429 x6')
meta=json.load(open(os.path.join(OUT,'meta.json'))) if os.path.exists(os.path.join(OUT,'meta.json')) else {}
for hid,cands in T.items():
    if hid in meta and os.path.exists(os.path.join(OUT,hid+'.jpg')): continue
    for lang,title in cands:
        try:
            u=f"https://{lang}.wikipedia.org/w/api.php?action=query&format=json&redirects=1&prop=pageimages&piprop=thumbnail|name&pithumbsize=1280&titles="+urllib.parse.quote(title)
            pg=list(json.loads(get(u))['query']['pages'].values())[0]
            if 'thumbnail' not in pg: continue
            fn=pg['pageimage']
            if not fn.lower().endswith(('.jpg','.jpeg')): continue
            iu="https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata|url&titles=File:"+urllib.parse.quote(fn)
            ii=list(json.loads(get(iu))['query']['pages'].values())[0].get('imageinfo',[{}])[0]
            em=ii.get('extmetadata',{})
            open(os.path.join(OUT,hid+'.jpg'),'wb').write(get(pg['thumbnail']['source']))
            meta[hid]=dict(file=fn,src=f"{lang}:{title}",artist=em.get('Artist',{}).get('value',''),license=em.get('LicenseShortName',{}).get('value',''),page=ii.get('descriptionurl',''))
            json.dump(meta,open(os.path.join(OUT,'meta.json'),'w'),ensure_ascii=False,indent=1)
            print('ok',hid,fn,meta[hid]['license'],flush=True); break
        except Exception as e:
            print('err',hid,title,repr(e)[:120])
        time.sleep(0.3)
    else: print('MISSING',hid)
json.dump(meta,open(os.path.join(OUT,'meta.json'),'w'),ensure_ascii=False,indent=1)
