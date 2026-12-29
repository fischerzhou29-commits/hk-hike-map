#!/usr/bin/env python3
"""把 research/batch_*.json + overrides 拼成单文件 ../index.html。
用法：python3 build.py
"""
import json, os, re
import opencc
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
t2s = opencc.OpenCC('t2s')

# 每座山：short=卡片和地图上的短名；keep=保留哪几条故事（按研究文件里的顺序）；其余字段覆盖研究文件
OV = {
 # ---- 港岛
 'dragons-back': dict(short='龙脊', keep=[0, 1, 2], difficulty=1,
    difficulty_why='港岛入门经典，起伏不大；前半段没遮阴，最后下大浪湾有约一千级石阶。',
    transit='走到九龙站坐东涌线到香港站，转港岛线到筲箕湾，再坐 9 号巴士到「土地湾」。'),
 'peak-lugard-high-west': dict(short='太平山·西高山', keep=[0, 1],
    transit='走到九龙站坐东涌线到香港站，在中环交易广场坐 15 号巴士到山顶（或坐山顶缆车）。'),
 'the-twins-violet-hill': dict(short='孖岗山', keep=[0, 1], views=['水塘', '山脊', '海'],
    transit='坐港铁到中环，在交易广场坐 6 或 260 号巴士到「赤柱峡道」。'),
 'jardines-lookout-siu-ma-shan': dict(short='渣甸山·小马山', keep=[0],
    transit='坐港铁到湾仔，转 6 号巴士到「黄泥涌水塘公园」，沿卫奕信径上山。'),
 'hung-heung-lo-fung': dict(short='红香炉峰', keep=[0],
    transit='走到九龙站坐东涌线到香港站，转港岛线到天后，换小巴到宝马山（圣贞德中学旁）。'),
 'mount-davis': dict(short='摩星岭', keep=[1, 2],
    transit='走到九龙站坐东涌线到香港站，转港岛线到坚尼地城，步行 15–20 分钟到摩星岭径。'),
 'cape-daguilar': dict(short='鹤咀', keep=[0],
    transit='走到九龙站坐东涌线到香港站，转港岛线到筲箕湾，坐 9 号巴士到「鹤咀」（留意是否经鹤咀的班次）。'),
 # ---- 九龙近郊
 'lion-rock': dict(short='狮子山', keep=[0, 1, 2],
    difficulty_why='从乐富上山近 500 米持续爬升，上狮子头一段很窄，部分山脊要手脚并用。',
    transit='走到柯士甸站坐屯马线到九龙塘，转观塘线到乐富，再坐 53M 小巴到天马苑（走过去也行）。'),
 'fei-ngo-shan': dict(short='飞鹅山·自杀崖', keep=[0, 1, 2],
    difficulty_why='自杀崖一带要走窄崖壁、攀石块，新手勿试；只想看风景可以走东侧的飞鹅山道。',
    transit='走到柯士甸站坐屯马线到钻石山，转 91/91M/92 巴士到清水湾道近安达臣道，沿飞鹅山道走约 20 分钟到登山口。',
    heads_up='自杀崖是意外黑点，拍照别站崖边；风大、湿滑或者恐高就别上。'),
 'devils-peak': dict(short='魔鬼山', keep=[0, 1],
    difficulty_why='路程短，但有石级持续上坡；登顶的捷径湿滑，雨后避开。',
    transit='走到柯士甸站坐屯马线到钻石山，转观塘线到油塘 A2 出口。',
    heads_up='登顶捷径湿滑，雨天别走；下山路经坟场，下午早点下来。'),
 'garden-hill': dict(short='嘉顿山', keep=[0, 1],
    transit='走到柯士甸站坐屯马线到九龙塘，转观塘线到石硤尾 A 出口，走到美荷楼后面上山。',
    heads_up='山上没路灯，看夜景要带电筒，别落单太晚。'),
 'kam-shan': dict(short='金山（马骝山）', keep=[0, 1],
    transit='坐港铁到太子，转九巴 81 号到「石梨贝水塘」。',
    heads_up='猴子多且不怕人，会抢塑料袋：别拎袋子、别在它们面前吃东西、别对视、别喂。'),
 'tai-mo-shan': dict(short='大帽山', keep=[0, 1, 2],
    difficulty_why='香港最高峰，从荃锦坳上去约 500 米爬升，主要走马路；难在长和天气多变，不在陡。',
    transit='走到柯士甸站坐屯马线到荃湾西，转九巴 51 号到「郊野公园」站。回程在碗窑坐 23K 小巴到大埔墟站。',
    heads_up='山上天气变得快，三四月雾最浓、冬天会结冰，带风衣；山顶是天文台禁区，最高只能到约 920 米。'),
 'needle-grass-hill': dict(short='针山·草山', keep=[0, 1],
    difficulty_why='针山一段约两千级石级、山顶没遮挡，草山上坡陡、下坡石级滑；路很清楚，不容易迷路。',
    transit='走到柯士甸站坐屯马线到荃湾西，到荃湾兆和街坐 82 号小巴到菠萝坝，再走约 15 分钟。回程在碗窑坐 23K 小巴到大埔墟站。',
    heads_up='针山顶几乎没遮挡，夏天容易中暑；铅矿坳有猴子，别摊开吃东西。'),
 # ---- 西贡新界
 'ma-on-shan-tiu-shau-ngam': dict(short='马鞍山·吊手岩', keep=[0, 1],
    transit='走到柯士甸站坐屯马线到马鞍山站，转村巴 NR84 上山到烧烤场。回程在锦英苑坐巴士。'),
 'pat-sin-leng': dict(short='八仙岭', keep=[0],
    difficulty_why='八座山头连着走，上上落落，大半没有树荫，全程约 12 公里。',
    transit='走到柯士甸站坐屯马线到大围，转东铁线到大埔墟，再坐 20C 小巴或 75K 巴士到大美督。回程在鹤薮坐 52B 小巴到粉岭站。'),
 'tai-to-yan': dict(short='大刀屻', keep=[0, 1],
    transit='走到柯士甸站坐屯马线到锦上路，转 64K 巴士到「嘉道理农场」。终点在粉锦公路坐 77K。'),
 'sharp-peak-tai-long-wan': dict(short='蚺蛇尖·大浪湾', keep=[0, 1],
    difficulty_why='上山是陡峭碎石坡，没有树荫，下山要手扶石头慢慢落，不是新手路线。',
    transit='走到柯士甸站坐屯马线到钻石山，坐 92 号巴士到西贡，再转 94 号巴士到北潭坳（周日假日可从钻石山坐 96R 直达）。'),
 'high-island-east-dam-po-pin-chau': dict(short='万宜东坝·破边洲', keep=[0, 1, 2],
    transit='走到柯士甸站坐屯马线到钻石山，坐 92 号巴士到西贡，再打车约 20 分钟到东坝（假日北潭涌有 9A 小巴）。'),
 'tiu-yue-yung-high-junk-peak': dict(short='钓鱼翁', keep=[0, 1, 2], name_en='High Junk Peak',
    difficulty_why='全程约 6 公里，先上田下山，下降一段再上钓鱼翁，一路起伏。',
    transit='坐港铁到宝琳站，在小巴总站坐 16 号小巴到大坳门路。回程在五块田坐 91 号巴士。'),
 'castle-peak-tsing-shan': dict(short='青山', keep=[0, 1, 2],
    transit='走到柯士甸站坐屯马线到屯门，转轻铁 610/615 到青云站，沿青山寺径上山。'),
 # ---- 大屿山离岛
 'lantau-peak': dict(short='凤凰山', keep=[0, 1, 2],
    difficulty_why='从约 340 米的伯公坳一路爬到 934 米，石阶又高又窄，几乎全程没遮挡。',
    transit='走到九龙站坐东涌线到东涌，转屿巴 3M、11 或 23 到伯公坳（上车跟司机说一声）。',
    heads_up='几乎全程没树荫也没补给，山顶风大且冷；别独行、别夜行。'),
 'sunset-peak': dict(short='大东山', keep=[0, 2, 3],
    transit='走到九龙站坐东涌线到东涌，转屿巴 3M 约 20 分钟到伯公坳。回程在对面坐 11、3M 或 23。'),
 'kau-nga-ling': dict(short='狗牙岭', keep=[0, 1],
    transit='走到九龙站坐东涌线到东涌，转屿巴 11 或 23 到石壁，走到石壁警岗起步。'),
 'tai-o-fu-shan': dict(short='大澳虎山', keep=[0, 1],
    transit='走到九龙站坐东涌线到东涌，转屿巴 11 到大澳，沿石仔埗街走到少林武术文化中心后面上山。',
    heads_up='路上没补给；想看日落先算好回大澳巴士站的时间，别摸黑下山。'),
 'lamma-family-trail': dict(short='南丫岛', keep=[0, 1, 2], peak_m=None,
    transit='走到九龙站坐东涌线到香港站，步行到中环 4 号码头坐船到榕树湾，约 25–30 分钟。回程从索罟湾上船。'),
 'po-toi': dict(short='蒲台岛', keep=[0, 1, 2],
    transit='先到香港仔码头坐街渡，约 1 小时，只在周二、四、六、日和假期开；赤柱卜公码头周末也有船。',
    heads_up='船很少，先查好船期和末班船；岛上几乎没树荫，带够水。'),
 'cheung-chau': dict(short='长洲', keep=[0, 2],
    transit='走到九龙站坐东涌线到香港站，步行到中环 5 号码头坐船到长洲，快船约 35 分钟、普通船约 1 小时。'),
}

# 故事正文里研究时留下的"我没核实"式旁白，页面上不需要
TEXT_FIX = [
 ('这只是这位作者的看法。', ''),
 ('这条出处只在搜索摘要里看到，没打开核实。', ''),
 ('两边的说法对不上，我这里只能都放着。', '两种说法都有人讲。'),
 ('两边的说法对不上，我这里只能都放著。', '两种说法都有人讲。'),
 ('，我查的几份资料都没解释，所以如果路上有人讲得头头是道，先当他随口一说。', '，查了几份资料都没解释。路上要是有人讲得头头是道，先当他随口一说。'),
 ('至于为什么叫虎山，维基和 hk01 都没解释过，我也没找到可靠说法，就不编了。', '至于为什么叫虎山，查了一圈也没找到可靠说法。'),
 ('这是行山文章里流传的说法，我没找到任何官方记录。', '这是行山客之间流传的说法，没有官方记录。'),
 ('哪个是真的，我没有查到定论。', '哪个是真的没有定论。'),
 ('这些都是传闻，文章也没给出处。', '这些都只是传闻。'),
 ('这是民间传闻，文章也没有官方文件佐证。', '这是民间传闻。'),
 ('维基只记了戏里这一次，没有提他另外出过翻唱，所以别当成正式录音去找。', '只在戏里唱过这一次，不是正式录音。'),
 ('2026年4月还有内地游客专门到码头外朝圣。', ''),
]

def simp(x):
    if isinstance(x, str):
        s = re.sub('著(?![名作称述])', '着', t2s.convert(x))
        return s.replace('‘', '「').replace('’', '」')
    if isinstance(x, list):
        return [simp(i) for i in x]
    if isinstance(x, dict):
        return {k: (v if k in ('sources', 'id') else simp(v)) for k, v in x.items()}
    return x

from photos import PHOTOS  # 每座山选哪几张候选图、标题和说明
from hooks import HOOKS
from stories import STORIES
try:
    from routes_ov import ROUTE_OV  # 路线的取舍和改写
except ImportError:
    ROUTE_OV = {}

RKEYS = ('name', 'tag', 'one_line', 'route', 'distance_km', 'hours', 'ascent_m', 'difficulty', 'difficulty_why', 'transit', 'transit_min', 'back', 'heads_up')

def load_routes():
    R = {}
    for b in 'ABCD':
        p = os.path.join(ROOT, 'research', f'routes_{b}.json')
        if os.path.exists(p):
            R.update(simp(json.load(open(p, encoding='utf-8'))))
    return R

def main():
    hikes = []
    global CAND
    CAND = json.load(open(os.path.join(ROOT, 'img_cand', 'cand.json'), encoding='utf-8'))
    RT = load_routes()
    for b in 'ABCD':
        for h in json.load(open(os.path.join(ROOT, 'research', f'batch_{b}.json'), encoding='utf-8')):
            h = simp(h)
            ov = dict(OV[h['id']])
            keep = ov.pop('keep')
            stories = []
            for i in keep:
                s = h['stories'][i]
                text = s['text']
                for a, c in TEXT_FIX:
                    text = text.replace(a, c)
                title, text = STORIES.get(h['id'], {}).get(i, (s['title'], text.strip()))
                stories.append(dict(type=s['type'], title=title, text=text,
                                    sources=[u for u in s.get('sources', []) if u.startswith('http')][:2],
                                    confidence=s.get('confidence', '')))
            out = dict(id=h['id'], name_zh=ov.pop('short'), name_full=h['name_zh'], name_en=h.get('name_en'),
                       region=h['region'], lat=h['lat'], lng=h['lng'], peak_m=h.get('peak_m'),
                       difficulty=h['difficulty'], difficulty_why=h.get('difficulty_why'),
                       distance_km=h.get('distance_km'), hours=h['hours'], ascent_m=h.get('ascent_m'),
                       route=h.get('route'), transit=h.get('transit'), transit_min=h.get('transit_min'),
                       views=h.get('views') or [], heads_up=h.get('heads_up'), stories=stories)
            out.update(ov)
            for k in ('peak_m', 'distance_km', 'ascent_m', 'transit_min'):
                if not isinstance(out[k], (int, float)):
                    out[k] = None
            photos = []
            for k, (ci, title, cap) in enumerate(PHOTOS.get(h['id'], [])):
                c = CAND[h['id']][ci]
                raw = os.path.join(ROOT, 'img_cand', c['local'])
                os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
                fn = f"{h['id']}-{k+1}.jpg"
                if os.path.exists(raw):  # 没有候选原图（比如从 GitHub 拉下来的）就沿用 img/ 里现成的
                    im = Image.open(raw).convert('RGB'); im.thumbnail((760, 760)); im.save(os.path.join(ROOT, 'img', fn), quality=70, optimize=True, progressive=True)
                photos.append(dict(src='img/' + fn, t=title, cap=cap, page=c.get('page'),
                                   credit=' · '.join(x for x in [(c.get('artist') or '')[:28], c.get('license') or '', '维基共享资源'] if x)))
            out['photos'] = photos
            if photos:
                im = Image.open(os.path.join(ROOT, 'img', photos[0]['src'][4:])).convert('RGB')
                w, hh = im.size; m = min(w, hh)
                im = im.crop(((w - m) // 2, (hh - m) // 2, (w - m) // 2 + m, (hh - m) // 2 + m)).resize((168, 168))
                im.save(os.path.join(ROOT, 'img', 't-' + h['id'] + '.jpg'), quality=72, optimize=True)
                out['thumb'] = 'img/t-' + h['id'] + '.jpg'
            for p in photos:
                big = p['src'].replace('img/', 'img/big/')
                if os.path.exists(os.path.join(ROOT, big)):
                    p['big'] = big
            out['hook'] = HOOKS[h['id']]
            # 路线：有调研就用调研的（经 ROUTE_OV 取舍改写），没有就用原来那一条
            base = dict(name='经典线', tag='经典', one_line=None, route=out['route'], distance_km=out['distance_km'], hours=out['hours'],
                        ascent_m=out['ascent_m'], difficulty=out['difficulty'], difficulty_why=out['difficulty_why'],
                        transit=out['transit'], transit_min=out['transit_min'], back=None, heads_up=out['heads_up'])
            rov = ROUTE_OV.get(h['id'], {})
            routes = []
            src = RT.get(h['id']) or []
            for i in rov.get('keep', range(len(src))):
                r = {k: src[i].get(k) for k in RKEYS}
                r.update(rov.get('fix', {}).get(i, {}))
                for k in ('transit', 'back', 'route', 'heads_up'):
                    if isinstance(r[k], str):
                        r[k] = r[k].replace('新巴9号', '9 号巴士').replace('9号新巴', '9 号巴士')
                if not isinstance(r['hours'], (int, float)) or r['difficulty'] not in (1, 2, 3):
                    continue
                for k in ('distance_km', 'ascent_m', 'transit_min'):
                    if not isinstance(r[k], (int, float)):
                        r[k] = None
                routes.append(r)
            out['routes'] = routes[:3] or [base]
            for k in ('difficulty', 'difficulty_why', 'distance_km', 'hours', 'ascent_m', 'route', 'transit', 'transit_min', 'heads_up'):
                out.pop(k, None)
            hikes.append(out)
    assert len(hikes) == 28, len(hikes)
    geo = open(os.path.join(HERE, 'geo.js'), encoding='utf-8').read()
    data = 'const HIKES=' + json.dumps(hikes, ensure_ascii=False).replace('</', '<\\/') + ';'
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    field = open(os.path.join(HERE, 'field.js'), encoding='utf-8').read()
    html = tpl.replace('/*FIELD*/', field).replace('/*GEO*/', geo).replace('/*DATA*/', data)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
    json.dump(hikes, open(os.path.join(ROOT, 'hikes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(len(h['stories']) for h in hikes)
    print(f'{len(hikes)} 座, {n} 条故事, index.html {len(html)//1024} KB')
    for h in hikes:
        print(f"  {h['region']} {h['name_zh']} 图{len(h['photos'])} 故事{len(h['stories'])} 路线: " + ' / '.join(f"{r['name']}(d{r['difficulty']},{r['hours']}h,{r['distance_km']}km)" for r in h['routes']))

if __name__ == '__main__':
    main()
