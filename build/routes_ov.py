# 路线取舍：keep=保留调研文件里的哪几条（按顺序）；fix=改写某条的字段
# 原则：只留真正不一样的走法。同一条路反着走、或查不到用时的，不放。
ROUTE_OV = {
 'dragons-back': dict(keep=[0]),                       # “提早撤出”查不到用时和里程
 'the-twins-violet-hill': dict(keep=[0]),              # 第二条只是反着走
 'jardines-lookout-siu-ma-shan': dict(keep=[0, 1], fix={0: dict(name='经典线')}),
 'fei-ngo-shan': dict(keep=[0, 1, 2], fix={2: dict(name='自杀崖', hours=4)}),   # 4 小时是按游记分段时间估的
 'devils-peak': dict(keep=[0, 1], fix={0: dict(name='经典线')}),
 'tai-mo-shan': dict(keep=[0, 1], fix={1: dict(hours=3)}),                      # 上山 1–2 小时 + 下山，估 3 小时
 'tai-to-yan': dict(keep=[0, 1], fix={0: dict(name='经典线')}),
 'tiu-yue-yung-high-junk-peak': dict(keep=[0], fix={0: dict(name='经典线')}),
 'lantau-peak': dict(keep=[0, 1], fix={1: dict(name='昂坪看日出', hours=4)}),   # 4 小时是估的：上山约 2 小时 + 原路下山
 'kau-nga-ling': dict(keep=[0], fix={0: dict(name='西狗牙线')}),
}
