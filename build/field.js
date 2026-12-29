/* 观景点取自路线与 views，不把山峰坐标当成精确的观景台坐标。 */
const spots={
  'peak-lugard-high-west':['西高山观景台','从卢吉道凉亭上西高山，回程走夏力道往山顶广场。'],
  'hung-heung-lo-fung':['红香炉峰顶 · 维港方向','从圣贞德中学旁进山。山顶狭小，人多时不要挤到岩边。'],
  'mount-davis':['钟声泳棚岸边','选「泳棚日落线」，天黑前下山到域多利道。留在安全岸边，浪大勿近水。'],
  'garden-hill':['嘉顿山顶 · 深水埗方向','从美荷楼旁上山，俯看旧区灯火。原路返回，山径没有路灯。'],
  'tai-mo-shan':['大帽山道 · 闸口附近','沿大帽山道找开放路段，勿进入山顶禁区。遇浓雾不要等日落。'],
  'sunset-peak':['大东山 · 烂头营一带','从伯公坳沿凤凰径二段上山。下撤路长，没有夜行准备请提早折返，不要等到日落。'],
  'tai-o-fu-shan':['大澳虎山观景台','从少林武术文化中心后上山。先查回程巴士，预留天亮时下山的时间。']
};
const city={id:'hk',lat:22.32,lng:114.17};
const dayMs=86400000;
function hkDay(){return new Date(Date.now()+8*3600000).toISOString().slice(0,10);}
function clock(minutes){return String(Math.floor(minutes/60)).padStart(2,'0')+':'+String(minutes%60).padStart(2,'0');}
// NOAA fractional-year approximation, local horizon -0.833°, HK UTC+8.
function sunset(h,date){
  const year=Number(date.slice(0,4)),start=Date.UTC(year,0,1);
  const g=2*Math.PI*(Date.parse(date)-start)/(Date.UTC(year+1,0,1)-start);
  const {cos,sin,acos,PI}=Math,rad=PI/180,lat=h.lat*rad,alt=-.833*rad;
  const eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g));
  const dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g);
  const hour=acos((sin(alt)-sin(lat)*sin(dec))/(cos(lat)*cos(dec)))/rad;
  const bearing=Math.round(360-acos((sin(dec)-sin(lat)*sin(alt))/(cos(lat)*cos(alt)))/rad);
  const minute=Math.round(720+4*(120-h.lng+hour)-eq);
  return {date,minute,bearing,time:clock(minute),direction:['西南','西南偏西','正西','西北偏西','西北'][Math.round((bearing-225)/22.5)]};
}
function nextSun(h){
  const now=Date.now()+8*3600000,today=hkDay();
  const s=sunset(h,today);
  if(now%dayMs<s.minute*60000)return {...s,label:'今天'};
  return {...sunset(h,new Date(now+dayMs).toISOString().slice(0,10)),label:'明天'};
}
function sky(code){
  if(code===0)return '晴';if(code<=2)return '少云';if(code===3)return '阴';
  if(code>=95)return '雷暴';if(code<=48)return '雾';if(code<=57)return '毛毛雨';
  if(code<=67)return '雨';if(code<=77||code>=85)return '雪';return '阵雨';
}
const forecasts=new Map();
function loadWeather(h,force){
  const cached=forecasts.get(h.id);
  if(cached&&!force&&cached.day===hkDay()&&Date.now()<cached.until)return cached.request;
  const query=new URLSearchParams({latitude:h.lat,longitude:h.lng,timezone:'Asia/Hong_Kong',forecast_days:2,
    current:'temperature_2m,weather_code,wind_speed_10m',hourly:'cloud_cover,precipitation_probability'});
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),9000);
  const entry={day:hkDay(),until:Date.now()+900000};
  entry.request=fetch('https://api.open-meteo.com/v1/forecast?'+query,{signal:controller.signal,referrerPolicy:'no-referrer'})
    .then(res=>{if(!res.ok)throw Error(res.status);return res.json();})
    .then(data=>{
      const c=data.current;
      if(!c||![c.temperature_2m,c.weather_code,c.wind_speed_10m].every(Number.isFinite)||!c.time.startsWith(entry.day))throw Error('Missing or stale weather');
      return data;
    }).catch(()=>{entry.until=Date.now()+60000;return null;}).finally(()=>clearTimeout(timer));
  forecasts.set(h.id,entry);return entry.request;
}
function fieldPanel(h){
  const spot=spots[h.id];
  const search=spot&&encodeURIComponent('香港 '+spot[0].split(' · ')[0].replace('泳棚岸边','泳棚'));
  return `<section class="field" id="field"><div class="sunbox">
    <small>☀ &nbsp; SUNSET / 香港时间</small><div id="sunTime"></div>
    ${spot?`<strong>${spot[0]}</strong><a href="https://www.google.com/maps/search/?api=1&query=${search}" target="_blank" rel="noopener">地图搜索 ↗</a><p>${spot[1]}</p>`:'<p>这里暂无推荐观景点。<button class="findSun">查看日落点 →</button></p>'}
    <small>按山峰坐标估算，山体和建筑可能提前遮住太阳。带头灯，预留返程时间。</small></div>
    <div class="weather"><button id="retryWeather">刷新</button><b>附近天气</b><div id="conditions" role="status"></div>
    <small>区域预报，不代表山顶实况 · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · <a href="https://www.hko.gov.hk/tc/wxinfo/warning/warn.htm" target="_blank" rel="noopener">天文台警告 ↗</a></small></div></section>`;
}
function paintField(force=false){
  const h=BYID[state.sel]||city,s=nextSun(h),tag=document.getElementById('nextSun');
  tag.textContent=s.label+'日落 '+s.time;
  ray.dataset.bearing=s.bearing;alignSun(unit());
  if(h===city)return;
  const output=document.getElementById('conditions');
  document.getElementById('sunTime').innerHTML=`<b>${s.time}</b> ${s.label} ${s.date.slice(5).replace('-','/')} · ${s.direction} ${s.bearing}°<small>地图上的橙色虚线表示日落方向，不是山径。</small>`;
  if(force||!output.textContent)output.textContent='获取天气中…';
  loadWeather(h,force).then(data=>{
    if(!output.isConnected)return;
    if(!data){output.textContent='天气暂不可用，请联网重试。';return;}
    const c=data.current,t=clock(Math.round(s.minute/60)*60),hourly=data.hourly;
    const i=hourly?.time?.indexOf(s.date+'T'+t)??-1;
    const pct=n=>Number.isFinite(n)?n+'%':'—';
    output.textContent=`${c.time.slice(11,16)} · ${sky(c.weather_code)} ${Math.round(c.temperature_2m)}°C · 风速 ${Math.round(c.wind_speed_10m)} km/h`;
    const line=document.createElement('div');
    line.textContent=`${s.label} ${t} · `+(i<0?'暂无日落时段预报':`云量 ${pct(hourly.cloud_cover?.[i])} · 降雨概率 ${pct(hourly.precipitation_probability?.[i])}`);
    output.appendChild(line);
  });
}
let lastMinute;
function tickField(){
  const minute=Math.floor(Date.now()/60000);
  if(!document.hidden&&lastMinute!==minute){lastMinute=minute;paintField();}
}
setInterval(tickField,30000);
document.addEventListener('visibilitychange',tickField);
