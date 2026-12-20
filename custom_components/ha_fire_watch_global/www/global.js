import {plot,rad} from './map.js';
import {css,icon} from './assets.js';
// ENTRY
let shore;
const esc=s=>String(s??'').replace(/[<>&"']/g,a=>'&#'+a.charCodeAt(0)+';');
const compass=a=>['N','NE','E','SE','S','SW','W','NW'][Math.round(a/45)%8];
const tone=p=>p.conf==='high'||p.conf==='h'||parseInt(p.conf)>=80?'#ff6946':p.conf==='low'||p.conf==='l'||parseInt(p.conf)<30?'#ffda72':'#ffa34d';
const row=(a,b)=>`<div class="line"><span>${a}</span><b>${b}</b></div>`;
const stat=(label,value,unit,note)=>`<div class="stat"><span class="eyebrow">${label}</span><div class="num">${value} <span class="unit">${unit}</span></div><small>${note}</small></div>`;
const places=h=>Object.values(h?.states||{}).filter(x=>x.attributes?.fwg?.location && Array.isArray(x.attributes.fwg.points));
const options=(arr,id)=>arr.map(x=>`<option value="${esc(x.entity_id)}" ${x.entity_id===id?'selected':''}>${esc(x.attributes.fwg.name)}</option>`).join('');
const button=(id,label,title,on)=>`<button type="button" data-do="${id}" title="${title}" aria-label="${title}" ${on===undefined?'':'aria-pressed="'+on+'"'}>${label}</button>`;
const attr='© <a target="_blank" rel="noopener" href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>';
function spark(series){
 if(!series.length)return '';
 const max=Math.max(1,...series);
 const path=series.map((v,i)=>`${i*25},${48-v*42/max}`).join(' ');
 return `<svg class="forecast" viewBox="0 0 275 54" preserveAspectRatio="none" role="img" aria-label="PM2.5 forecast in micrograms per cubic metre: ${series.join(', ')}">
 <defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#16bda6" stop-opacity=".4"/><stop offset="1" stop-color="#16bda6" stop-opacity=".03"/></linearGradient></defs>
 <path d="M0 54 L${path} L275 54Z" fill="url(#fill)"/><polyline points="${path}" fill="none" stroke="#16bda6" stroke-width="2.7" stroke-linejoin="round"/></svg>`;
}
class GlobalCard extends HTMLElement {
 static getConfigElement(){return document.createElement('fire-watch-global-editor')}
 static getStubConfig(){return {type:'custom:fire-watch-global'}}
 constructor(){
  super();this.attachShadow({mode:'open'});this.settings={};this.rings=true;this.wind=true;this.reset();
  this.resize=new ResizeObserver(()=>{if(this.clientWidth!==this.oldWidth){this.oldWidth=this.clientWidth;this.draw()}});
 }
 reset(){this.dragging=false;this.zoom=0;this.dx=this.dy=0;this.chosen=null;this.cursor=null;this.tiles=false;this.tileError=false;this.stop()}
 connectedCallback(){
  this.resize.observe(this);this.timer=setInterval(()=>this.draw(),30000);
  shore??=fetch(new URL('coast.json',import.meta.url)).then(r=>r.json()).catch(()=>null);
  shore.then(x=>{this.coast=x;this.draw()});this.draw();
 }
 disconnectedCallback(){clearInterval(this.timer);this.resize.disconnect();this.stop()}
 setConfig(config){this.settings=config;this.idPlace=config.entity;this.reset();this.draw()}
 set hass(h){
  const old=this.h;this.h=h;
  const entry=h.states[this.idPlace];
  if(old && old.connected===h.connected && entry && entry===old.states[this.idPlace] && h.language===old.language && [this.d?.indoor,...(this.d?.alarms||[])].every(k=>old.states[k]===h.states[k])&&places(h).length===this.all?.length)return;
  this.draw();
 }
 getCardSize(){return 14}
 getGridOptions(){return {columns:36,min_columns:6,rows:'auto'}}
 distance(k){return this.fmt(k*(this.us?.621371:1))+' '+(this.us?'mi':'km')}
 fmt(v){return Number(v).toLocaleString(this.h.language,{maximumFractionDigits:1})}
 date(t,day=true){
  if(!t)return '—';
  try{return new Date(t*1000).toLocaleString(this.h.language,{timeZone:this.d.zone,...(day?{month:'short',day:'numeric'}:{}),hour:'2-digit',minute:'2-digit'})}catch{return '—'}
 }
 stop(){clearInterval(this.player);this.player=null}
 seek(t){this.cursor=t>=this.now?null:t;this.chosen=null;this.zoom=this.dx=this.dy=0;if(!this.cursor)this.stop();this.draw()}
 house(d,now,online){
  let html='';
  for(const id of [...d.alarms,d.indoor].filter(Boolean)){
   const state=this.h.states[id],a=state?.attributes||{},name=esc(a.friendly_name||id);
   const pm=id===d.indoor;
   const alarm=!pm&&state?.state==='on';
   const age=now-Date.parse(state?.last_reported||state?.last_updated)/1000;
   const valid=online&&state&&age>=-60&&age<=(pm?1800:86400)&&(pm?a.device_class==='pm25'&&['µg/m³','μg/m³','ug/m³'].includes(a.unit_of_measurement)&&state.state.trim()!==''&&Number.isFinite(+state.state)&&+state.state>=0:['smoke','gas','carbon_monoxide'].includes(a.device_class)&&state.state==='off');
   html+=`<span class="${alarm?'alert':valid?'hint':'warn'}">${name} · <b>${alarm?'ALARM'+(!online||age>86400?' (last report)':''):!valid?'Check source':pm?this.fmt(state.state)+' µg/m³':'Off'}</b></span>`;
  }
  return html?`<div class="strip device"><b>Household · current</b>${html}</div>`:'';
 }
 draw(){
  if(!this.h||!this.isConnected)return;
  const root=this.shadowRoot, h=this.h,all=this.all=places(h);
  const entity=this.idPlace?h.states[this.idPlace]:all[0];
  const d=this.d=entity?.attributes?.fwg;
  const oldDetails=[...root.querySelectorAll('details[open]')].map(x=>x.id);
  const scroll=root.querySelector('.list')?.scrollTop||0;
  const focus=root.activeElement?.dataset.do;
  if(root.activeElement?.type==='range' && this.dragging)return;
  if(!d){root.innerHTML=`<style>${css}</style><ha-card><header>Fire Watch Global · Waiting for the selected monitoring place</header></ha-card>`;return}
  this.idPlace=entity.entity_id;
  this.us=this.settings.units==='us'||(!this.settings.units&&(h.config?.unit_system?.length==='mi'||h.config?.unit_system?.temperature==='°F'));
  const now=this.now=Math.floor(Date.now()/1000),live=!this.cursor,t=this.cursor||now,online=h.connected!==false&&entity.state!=='unavailable';
  const good=k=>{const a=d.health[k];return online&&a?.at>0&&now-a.at>=0&&now-a.at<=Math.min(10800,a.interval+1800)&&now-a.stamp<=10800};
  const complete=['NOAA-20','NOAA-21','MODIS'].every(k=>good(k)&&!d.health[k].error);
  const hour=k=>good(k)?d[k].find(a=>a.t<=now&&now<a.t+3600):null;
  const weather=hour('Weather'),air=hour('Air');
  const points=d.points.filter(p=>p.t<=t&&p.t>t-86400&&(!live||good(p.source)));
  const near=points.reduce((a,p)=>!a||a.km>p.km?p:a,null);
  const current=points.find(p=>p.id===this.chosen)||near;
  const active=points.indexOf(current);
  this.points=points;this.index=active;
  const aligned=live&&weather&&weather.wind_speed_10m>=5&&points.some(p=>now-p.t<=21600&&p.km<=100&&Math.abs((p.deg-weather.wind_direction_10m+540)%360-180)<=30);
  const available=complete&&!d.limited;
  const status=!online?'Disconnected':!d.updated?'Starting':!available?'Limited coverage':'Feeds current';
  const errors=Object.keys(d.health).filter(k=>!good(k)||d.health[k].error);
  const wind=v=>this.fmt(this.us?v*.621371:v)+(this.us?' mph':' km/h');
  const pm=air?d.Air.filter(a=>a.t>=air.t).map(a=>a.pm2_5):[];
  const step=3600;
  const bars=Array.from({length:72},(_,i)=>d.points.filter(p=>Math.floor((now-p.t)/step)===71-i).length);
  const b=button;
  const polar=Math.abs(d.location.latitude)+d.radius/110>84;
  root.innerHTML=`<style>${css}</style><ha-card>
   <header><div class="brand">${icon} Fire Watch Global</div>${h.demo?'<span class="tag">Simulation</span>':''}
   <div class="spacer"></div><span class="pill"><i class="dot" style="--dot:${available?'#17bc99':'#f7a437'}"></i>${status}</span>
   <select aria-label="Place">${options(all,this.idPlace)}</select>${this.requestFullscreen?b('full','⛶','Toggle fullscreen'):''}</header>
   ${!available||errors.length||d.storage_error||d.delivery==='Service error'||this.tileError?`<div class="strip warn" role="status">${!online?'Connection lost. Last known reports only. ':!d.updated?'Waiting for first reports. ':''}${errors.length?'Delayed or unavailable · '+errors.map(esc).join(', ')+'. Check source times. ':''}${d.limited?'History capped at 1,500 observations. ':''}${d.storage_error?'Storage error. Phone alerts suspended. ':''}${d.delivery==='Service error'?'Phone delivery error. ':''}${this.tileError?'Street tiles unavailable. Local plot restored.':''}</div>`:''}
   ${this.house(d,now,online)}
   <div class="stats">
   ${stat(live?'Heat · 24 h':'Replay · 24 h',points.length||(!live||available?0:'—'),live&&!available&&points.length?'+':'',this.distance(d.radius)+' radius')}
   ${stat('Nearest heat',near?this.distance(near.km).split(' ')[0]:'—',near?(this.us?'mi':'km')+' '+compass(near.deg):'',near?this.date(near.t):'No usable reading')}
   ${stat('Wind · now',weather?wind(weather.wind_speed_10m).split(' ')[0]:'—',weather?(this.us?'mph':'km/h'):'',weather?'From '+compass(weather.wind_direction_10m)+' · '+weather.wind_direction_10m+'°':'Model unavailable')}
   ${stat('PM2.5 · now',air?this.fmt(air.pm2_5):'—',air?'µg/m³':'',air?'Outdoor estimate':d.models?'Model unavailable':'Forecasts off')}
   </div>
   <div class="body"><section class="scene">
   <div class="map"><div class="surface"><div class="tiles"></div><canvas></canvas></div>
   <div class="layers">${b('rings','Radius','Distance rings',this.rings)}${live&&weather?b('wind','Wind','Wind toward',this.wind):''}${!polar&&!h.demo?b('tiles','Streets','Load OpenStreetMap tiles for this area',this.tiles):''}</div>
   <div class="north">N<span>▲</span></div>
   <div class="controls">${b('in','+','Zoom in')}${b('out','−','Zoom out')}${b('home','⌖','Fit watch radius')}</div>
   <div class="scale">${this.tiles?'Street map':polar?'Polar plot':this.coast?'Natural Earth · 1:10m':'Local plot'}</div>
   <div class="mapnote">${this.tiles?attr:live?'24 h · '+this.date(t,false):'Replay · '+this.date(t)}</div>
   </div>
   <div class="legend"><span><i class="key" style="--k:#2ddabb"></i>Station</span><span class="spacer"></span>Confidence ${['Low','Nominal','High'].map((k,i)=>`<span><i class="key" style="--k:${['#ffda72','#ffa34d','#ff6946'][i]}"></i>${k}</span>`).join('')}</div>
   <div class="playback"><div class="row"><b>${live?'Activity · 72 h':this.date(t)}</b>
   <div class="actions">${b('play',this.player?'Ⅱ Pause':'▶ Play','Toggle playback')}${b('live','Live','Return to live',live)}</div></div>
   <div class="track"><div class="bars">${bars.map((n,i)=>`<i style="height:${100*n/Math.max(1,...bars)}%;opacity:${i>71-(now-t)/step?.24:1}"></i>`).join('')}</div>
   <input aria-label="Replay hour" data-do="time" type="range" min="0" max="72" value="${72-Math.round((now-t)/step)}"></div>
   <div class="hours"><span>−72 h</span><span>−48 h</span><span>−24 h</span><span>Now</span></div></div>
   </section>
   <aside><div class="panel"><div class="top"><span class="eyebrow">${live?'Satellite heat':'Replay evidence'}</span><div class="tabs">${b('prev','‹','Previous detection')}${b('next','›','Next detection')}</div></div>
   ${current?`<h2><i class="key" style="--k:${tone(current)}"></i> ${this.distance(current.km)} ${compass(current.deg)}</h2>
   <small>${this.date(current.t)} · ${esc(current.source)} ${current.source==='MODIS'?esc(current.sat):'VIIRS'}</small>
   <div class="hint">Heat signal · Fire unconfirmed</div>
   ${row('Confidence',esc(current.conf))}${row('Radiative power',this.fmt(current.frp)+' MW')}
   <a class="link" href="https://www.google.com/maps/@?api=1&map_action=map&center=${Number(current.lat)}%2C${Number(current.lon)}&zoom=16&basemap=satellite" rel="noopener noreferrer" target="_blank">Satellite close-up ↗</a>`:`<h2>${available&&live?'No recent heat':'No observations'}</h2><p>Missing detections cannot establish safety or extinction.</p>`}
   </div><div class="panel"><div class="top"><span class="eyebrow">Atmosphere · now</span></div>
   <div class="hint ${aligned?'warn':''}">${!live?'Wind screening paused in replay.':!weather?'Wind screen unavailable.':aligned?'Wind aligns with recent heat. Possible smoke, unverified.':!available?'Incomplete wind screen.':'No wind alignment found. Smoke remains possible.'}</div>
   ${weather?row('Temperature · RH',this.fmt(this.us?weather.temperature_2m*1.8+32:weather.temperature_2m)+(this.us?' °F':' °C')+' · '+weather.relative_humidity_2m+'%')+row('Gust · rain',wind(weather.wind_gusts_10m)+' · '+(this.us?(weather.precipitation/25.4).toFixed(2)+' in':this.fmt(weather.precipitation)+' mm')):''}
   ${air?`<div class="labels"><b>PM2.5 · ${pm.length} h</b><span>Peak ${this.fmt(Math.max(...pm))} µg/m³</span></div>${spark(pm)}<div class="labels"><span>${this.date(air.t,false)}</span><span>${this.date(air.t+(pm.length-1)*3600,false)}</span></div>`:'<small>Enable forecasts in integration settings for atmospheric context.</small>'}
   </div></aside></div>
   <details class="strip" id="evidence"><summary>Observations (${points.length}) · ${esc(d.zone)}</summary><div class="list">${points.map((p,i)=>`<button data-item="${i}"><i class="key" style="--k:${tone(p)}"></i>${this.date(p.t)} <span class="spacer"></span>${esc(p.source)} · ${esc(p.conf)} <b>${this.distance(p.km)} ${compass(p.deg)}</b></button>`).join('')}</div></details>
   <details class="strip" id="health"><summary>Source health · ${esc(d.region.replaceAll('_',' '))} · Phones ${esc(d.delivery)}</summary>
   ${Object.entries(d.health).map(([k,a])=>row(esc(k)+' · '+esc(a.error||(good(k)?'Current':'Stale')),`${d[k]?'Fetched':'File'} ${this.date(a.stamp)} · Next check ${this.date(a.due)}`)).join('')}
   <small>${esc(d.zone)} · Last cycle ${this.date(d.updated)}. Cached reports can remain visible during backoff.</small></details>
   <footer><a href="https://firms.modaps.eosdis.nasa.gov/" target="_blank" rel="noopener">NASA FIRMS ↗</a>${d.models?' · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · CAMS':''}<span class="spacer"></span>Observation gaps never establish extinction. Follow local authorities.</footer>
  </ha-card>`;
  plot(this,points,live?weather:null,tone);
  oldDetails.forEach(id=>root.getElementById(id).open=true);
  root.querySelector('.list').scrollTop=scroll;
  if(focus)root.querySelector('[data-do="'+focus+'"]')?.focus({preventScroll:true});
  root.querySelector('select').onchange=e=>{this.reset();this.idPlace=e.target.value;this.draw()};
  root.querySelector('input').onpointerdown=()=>{this.dragging=true;this.stop()};
  root.querySelector('input').onpointerup=root.querySelector('input').onpointercancel=()=>{this.dragging=false};
  root.querySelector('input').onchange=e=>{this.dragging=false;this.stop();this.seek(now-(72-Number(e.target.value))*3600)};
  root.querySelectorAll('button[data-do],button[data-item]').forEach(el=>el.onclick=()=>this.action(el.dataset.do,el.dataset.item));
 }
 action(id,i){
  if(id==='full'){(document.fullscreenElement?document.exitFullscreen():this.requestFullscreen()).then(()=>this.draw()).catch(()=>{});return}
  if(id==='play'){
   if(this.player)this.stop();
   else {this.cursor??=this.now-72*3600;this.zoom=this.dx=this.dy=0;this.chosen=null;this.player=setInterval(()=>this.seek(this.cursor+3600>=this.now-60?this.now:this.cursor+3600),500)}
  }else if(id==='live'){this.seek(this.now);return}
  else if(id==='in'||id==='out'){const dz=id==='in'?1:-1;const z=Math.min(10,Math.max(-2,this.zoom+dz));this.dx*=2**(z-this.zoom);this.dy*=2**(z-this.zoom);this.zoom=z}
  else if(id==='home'){this.zoom=this.dx=this.dy=0;this.chosen=null}
  else if(['rings','tiles','wind'].includes(id)){this[id]=!this[id];this.tileError=false}
  else if(this.points.length){
   const n=this.points.length,p=this.points[i===undefined?(this.index+(id==='next'?1:-1)+n)%n:Number(i)];
   this.chosen=p.id;this.center=p;this.zoom=Math.max(1,this.zoom);
  }
  this.draw();
 }
}
class Editor extends HTMLElement{
 setConfig(c){this.c=c;this.render()}
 set hass(h){this.h=h;this.render()}
 render(){
  if(!this.c||!this.h)return;
  this.innerHTML=`<p><label>Place <select name="entity"><option value="">First available</option>${options(places(this.h),this.c.entity)}</select></label></p><p><label>Display units <select name="units"><option value="">Home Assistant</option><option value="metric">Metric</option><option value="us">US customary</option></select></label></p>`;
  this.querySelector('[name="units"]').value=this.c.units||'';
  this.querySelectorAll('select').forEach(el=>el.onchange=()=>{
   const config={...this.c};if(el.value)config[el.name]=el.value;else delete config[el.name];
   this.c=config;this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  });
 }
}
if(!customElements.get('fire-watch-global')){
 customElements.define('fire-watch-global-editor',Editor);
 customElements.define('fire-watch-global',GlobalCard);
 (window.customCards??=[]).push({type:'fire-watch-global',name:'Fire Watch Global',description:'Satellite heat, smoke screening and 72-hour replay',preview:true});
}
