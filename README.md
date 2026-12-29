# 今天爬哪座 · 香港行山地图

打开就能挑一座山：地图、骰子、每座山 1–3 条路线、照片和故事。28 座山，从西九龙高铁站起算交通。

在线看：https://fischerzhou29-commits.github.io/hk-hike-map/

## 想改的话

页面是 `python3 build/build.py` 拼出来的（需要 Python 3、`pip install pillow opencc-python-reimplemented`），别直接改 `index.html`。

- 一句话介绍：`build/hooks.py`
- 故事标题和正文：`build/stories.py`，按山的 id 和调研原始故事下标编排；类型和出处仍取自调研文件。
- 路线留哪几条、改字段：`build/routes_ov.py`，原始调研在 `research/routes_A~D.json`
- 山的短名、难度、保留哪些故事：`build/build.py` 里的 `OV`；故事原文在 `research/batch_A~D.json`
- 照片的标题和说明：`build/photos.py`
- 样式和交互：`build/template.html`
- 日落点、日落时间和天气：`build/field.js`，由构建脚本内嵌到页面。

改完跑一次 build，提交 `index.html`、`hikes.json` 和 `img/`。

## 说明

- 实时距离需要 HTTPS 或 localhost 和定位授权。当前位置仅在浏览器内用于计算到山峰标记的直线距离，不是剩余路程。
- 打开详情时用山峰坐标查询 [Open-Meteo](https://open-meteo.com/) 区域天气，缓存 15 分钟。天气需要联网；日落时间和方位用太阳位置公式本地估算，按香港时间显示，不考虑地形遮挡。橙色虚线表示方向，不是路线。

- 用时、交通是估算，班次船期出发前再查。部分路线没查到路程和爬升，显示"—"。
- 照片来自维基共享资源，每张标了作者和授权。地图轮廓来自 OpenStreetMap。
- "爬过/想爬"只存在自己的浏览器里。
