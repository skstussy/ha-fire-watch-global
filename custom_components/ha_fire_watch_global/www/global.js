import {borders} from './borders.js';
import {atlas,legendUrl} from './atlas.js';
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
 const path=series.map((v,i)=>`${i*275/Math.max(1,series.length-1)},${48-v*42/max}`).join(' ');
 return `<svg class="forecast" viewBox="0 0 275 54" preserveAspectRatio="none" role="img" aria-label="PM2.5 forecast in micrograms per cubic metre: ${series.join(', ')}">
 <defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#16bda6" stop-opacity=".4"/><stop offset="1" stop-color="#16bda6" stop-opacity=".03"/></linearGradient></defs>
 <path d="M0 54 L${path} L275 54Z" fill="url(#fill)"/><polyline points="${path}" fill="none" stroke="#16bda6" stroke-width="2.7" stroke-linejoin="round"/></svg>`;
}
const pages=['overview','map','air','timeline','system'];
const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15','M2 8h11a3 3 0 1 0-3-3 M2 12h17a3 3 0 1 1-3 3 M2 16h6a3 3 0 1 1-3 3','M3 12a9 9 0 1 0 3-6L3 9 M3 4v5h5 M12 7v5l4 2','M4 7h16 M4 12h16 M4 17h16 M7 5v4 M15 10v4 M10 15v4'];
function navigation(card){
 const es=card.h.language?.startsWith('es');
 const labels=es?['Resumen','Mapa','Atmósfera','Historial','Sistema']:['Overview','Live map','Atmosphere','Timeline','System'];
 return `<nav>${pages.map((key,i)=>`<button data-do="view-${key}" aria-pressed="${card.view===key}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[i]}"/></svg>${labels[i]}</button>`).join('')}</nav>`;
}
const contacts={
 ZA:['112','South Africa · mobile phones','https://www.saps.gov.za/alert/safety_tips_tourist.php'],
 US:['911','United States','https://www.911.gov/calling-911/frequently-asked-questions/'],
 GB:['999 / 112','United Kingdom','https://www.gov.uk/guidance/999-and-112-the-uks-national-emergency-numbers'],
 AU:['000','Australia','https://www.triplezero.gov.au/'],
 NZ:['111','New Zealand','https://www.police.govt.nz/call-111']
};
for(const code of 'AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split(' ')){
 contacts[code]=['112',code+' · European Union','https://digital-strategy.ec.europa.eu/en/policies/112'];
}
function systemView(card,good){
 const d=card.d, country=contacts[d.country];
 const all=[...Object.entries(d.health),...Object.entries(d.world||{}).map(([k,v])=>[k+' · World',v.meta])];
 return `<section class="dual system"><article><span class="eyebrow">Source health · since startup</span>
 ${all.map(([k,a])=>`<div class="provider"><div class="row"><b>${esc(k)}</b><span>${esc(a.error||(good(k,a)?'Current':'Stale'))}</span></div>
 <small>${a.requests??'—'} requests · ${a.hits??'—'} shared hits · ${a.ms??'—'} ms<br>File / fetch ${card.date(a.stamp)} · Check ${card.date(a.due)}${a.retry?' · Backoff until '+card.date(a.retry):''}</small></div>`).join('')}
 <small>Requests per shared URL. Remaining provider quotas are unavailable.</small></article>
 <article><span class="eyebrow">Emergency directory · ${esc(d.country||'XX')}</span>
 ${country?`<h2>${country[0]}</h2><b>${country[1]}</b><p>For emergencies in the listed country. Check your physical location before calling, especially when watching a remote place.</p><a class="link" href="${country[2]}" target="_blank" rel="noopener noreferrer">Official guidance ↗</a>`:'<p>No verified entry. Check the configured country code and consult local authorities.</p>'}
 <div class="hint">Country selection is manual for remote places. Verify the code in integration settings. Directory reviewed 20 Dec 2026.</div>
 ${row('Phone service',esc(d.delivery))}${row('Local history',d.points.length+' / 1,500') }${row('Forecast archive',(d.archive||[]).length+' h') }${row('Local clock',esc(d.zone))}</article></section>`;
}
function airView(card,air,weather,online,wind){
 const d=card.d,s=card.h.states[d.indoor],a=s?.attributes,age=card.now-Date.parse(s?.last_reported||s?.last_updated)/1000;
 const inside=online&&age>=-60&&age<=1800&&a?.device_class==='pm25'&&['µg/m³','μg/m³','ug/m³'].includes(a.unit_of_measurement)&&s.state.trim()!==''&&Number.isFinite(+s.state)&&+s.state>=0?+s.state:null;
 const series=Array.from({length:24},(_,i)=>{
  const t=(Math.floor(card.now/3600)+i)*3600;
  return (d.outlook||[]).find(r=>r.t===t)||{t,aligned:null,pm:null}
 });
 const index=Math.min(card.hour,23),selected=series[index];
 const v=air?selected.pm:null;
 const valid=weather&&selected.aligned!=null;
 const peak=Math.max(1,...series.map(r=>r.pm||0));
 const next=weather&&series.find(r=>r.aligned);
 return `<article class="horizon"><div class="row"><span class="eyebrow">24 h · possible smoke exposure</span><b>${esc(d.zone)}</b></div>
 <h2>${!weather?'Wind model unavailable':next?'Wind alignment · '+card.date(next.t):series.some(r=>r.aligned==null)?'Incomplete outlook':'No alignment in this forecast'}</h2>
 <small>Each hour assumes recent heat persists. Amber shows wind alignment, teal shows no alignment, grey means missing. Bar height shows modelled PM2.5.</small>
 <div class="hourly">${series.map((r,i)=>`<button data-do="hour-${i}" aria-pressed="${i===index}" aria-label="${card.date(r.t)}" style="--signal:${!weather||r.aligned==null?'#8c99a7':r.aligned?'#ff9d47':'#27b9ad'}"><i style="height:${air&&r.pm!=null?8+80*r.pm/peak:2}%"></i><span>+${i}h</span></button>`).join('')}</div>
 <div class="row"><b>${card.date(selected.t)}</b><span>${valid?(selected.aligned?'Possible alignment':'No alignment'):'Unknown wind screen'} · ${v!=null?card.fmt(v):'—'} µg/m³</span></div></article>
 <section class="dual"><article><span class="eyebrow">Indoor vs outdoor · current PM2.5</span>
 ${row('Indoor sensor',inside==null?'Unavailable':card.fmt(inside)+' µg/m³')}${row('CAMS outdoors',air?card.fmt(air.pm2_5)+' µg/m³':'Unavailable')}
 ${row('Indoor minus model',inside!=null&&air?card.fmt(inside-air.pm2_5)+' µg/m³':'—')}
 <small>Local readings and a regional forecast have different footprints. Particles alone cannot identify their source.</small></article>
 <article><span class="eyebrow">Evidence · now</span>${row('Recent heat within 100 km',card.points.filter(p=>card.now-p.t<=21600&&p.km<=100).length+' observed')}
 ${row('Surface wind',weather?wind(weather.wind_speed_10m)+' from '+compass(weather.wind_direction_10m):'Unavailable')}
 ${row('PM threshold',esc(d.threshold||35)+' µg/m³')}<small>Wind from within ${esc(d.angle??30)}° of a recent detection at ${wind(d.wind_min??5)} or more qualifies. Indoor and household reports stay separate.</small></article></section>`;
}
function inspector(card,p,t){
 if(!p)return '';
 const data=card.d.points.filter(x=>(x.group||x.id)===(p.group||p.id)&&x.t<=t);
 const feeds=[...new Set(data.map(x=>x.source))];
 const n=data.filter(x=>t-x.t<21600).length,prev=data.filter(x=>t-x.t>=21600&&t-x.t<43200).length;
 const trend=n>prev?'More':n<prev?'Fewer':'Equal';
 const first=data.at(-1);
 const again=data.length>1&&data[0].t-first.t>=3600;
 return `<details class="strip" id="inspector"><summary>Observation group · ${esc((p.group||p.id).slice(0,8))} · ${data.length} signal${data.length===1?'':'s'} · ${feeds.length} feed${feeds.length===1?'':'s'}</summary>
 <div class="dual"><article>${row('First retained',card.date(first.t))}${row('Latest retained',card.date(data[0].t))}${row('Feeds',feeds.map(esc).join(' · '))}
 ${row('Last 6 h vs prior 6 h',trend+' · '+n+' / '+prev)}<p>${again?'Repeated observations. ':''}A group links signals near one another. Counts depend on passes and missing coverage. Changes do not establish fire growth, spread or extinction.</p></article>
 <article class="list">${data.map(x=>row(card.date(x.t)+' · '+esc(x.source),esc(x.conf)+' · '+card.fmt(x.frp)+' MW')).join('')}</article></div></details>`;
}
function mapView(card){
 const b=button,scope=card.scope,d=card.d;
 return `<section class="atlas"><div class="row"><div class="tabs">${['local','region','country','world'].map((s,i)=>b('scope-'+s,['Local','Region','Country','World'][i],s,scope===s)).join('')}</div>
 <div class="tabs">${b('heat','Heat','Toggle heat layer',card.heat)}${scope==='local'?b('confidence','Confidence','Colour by confidence',card.confidence)+b('corridor','Wind sector','Show estimated downwind sector',card.corridor):''}
 ${scope==='world'&&!card.h.demo?b('fwi','Fire danger','Load worldwide forecast from GWIS',card.fwi):''}</div></div>
 ${scope!=='local'?`<canvas class="earth"></canvas><div class="atlasStatus"></div><small>Natural Earth · NASA FIRMS. Heat dots are coarse cell totals, not incident locations. ${scope==='country'&&!borders[d.country]?'Country outline unavailable. Showing the surrounding area.':''}</small>`:'<small>Shaded sectors show possible downwind directions from recent heat using a single surface wind. They do not predict plume extent or fire spread.</small>'}
 ${scope==='world'&&card.fwi&&!card.h.demo?`<section class="fwi"><div><b class="fwiState"></b><div class="tabs">${[1,2,3].map(i=>b('day-'+i,'+'+i+' d','Forecast day '+i,i===card.days)).join('')}</div>
 <small>© EU · <a href="https://gwis.jrc.ec.europa.eu/applications/data-and-services" target="_blank" rel="noopener">GWIS</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · map with added observations. Blank areas may lack data. No local warning implied.</small></div><img src="${legendUrl}" alt="GWIS legend unavailable" referrerpolicy="no-referrer"></section>`:''}</section>`;
}

class GlobalCard extends HTMLElement {
 static getConfigElement(){return document.createElement('fire-watch-global-editor')}
 static getStubConfig(){return {type:'custom:fire-watch-global'}}
 constructor(){
  super();this.attachShadow({mode:'open'});this.settings={};this.rings=true;this.wind=true;this.reset();
  this.resize=new ResizeObserver(()=>{if(this.clientWidth!==this.oldWidth){this.oldWidth=this.clientWidth;this.draw()}});
 }
 reset(){this.view=pages.includes(this.settings.view)?this.settings.view:'overview';this.scope='local';this.speed=1;this.hour=0;this.days=1;this.fwi=false;this.heat=true;this.confidence=true;this.corridor=true;this.dragging=false;this.zoom=0;this.dx=this.dy=0;this.chosen=null;this.cursor=null;this.tiles=false;this.tileError=false;this.stop()}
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
 seek(t){this.cursor=t>=this.now?null:t;this.chosen=null;if(!this.cursor)this.stop();this.draw()}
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
  const good=(k,a=d.health[k])=>{return online&&a?.at>0&&now-a.at>=0&&now-a.at<=Math.min(10800,a.interval+1800)&&now-a.stamp<=10800};
  const complete=['NOAA-20','NOAA-21','MODIS'].every(k=>good(k)&&!d.health[k].error);
  const hour=k=>good(k)&&!d.health[k].error?d[k].find(a=>a.t<=now&&now<a.t+3600):null;
  const weather=hour('Weather'),air=hour('Air');
  const points=d.points.filter(p=>p.t<=t&&p.t>t-86400&&(!live||(good(p.source)&&!d.health[p.source].error)));
  const near=points.reduce((a,p)=>!a||a.km>p.km?p:a,null);
  const current=points.find(p=>p.id===this.chosen)||near;
  const active=points.indexOf(current);
  this.points=points;this.index=active;
  const aligned=live&&weather&&weather.wind_speed_10m>=(d.wind_min??5)&&points.some(p=>now-p.t<=21600&&p.km<=100&&Math.abs((p.deg-weather.wind_direction_10m+540)%360-180)<=(d.angle??30));
  const available=complete&&!d.limited;
  const status=!online?'Disconnected':!d.updated?'Starting':!available?'Limited coverage':'Feeds current';
  const errors=Object.keys(d.health).filter(k=>!good(k)||d.health[k].error);
  const wind=v=>this.fmt(this.us?v*.621371:v)+(this.us?' mph':' km/h');
  const pm=air?d.Air.filter(a=>a.t>=air.t).slice(0,24).map(a=>a.pm2_5):[];
  const step=3600;
  const historical=(d.archive||[]).find(a=>a.t<=t&&t<a.t+3600);
  const windFrame=live?weather:historical;
  const wide=this.view==='map'&&this.scope!=='local';
  const visible=!wide&&!['system','air'].includes(this.view);
  const quality=new Map((d.history_health||[]).map(q=>[q.hour,q.feeds===3&&!q.limited]));
  const covered=i=>quality.get(Math.floor(now/3600)-167+i);
  const bars=Array(168).fill(0);
  for(const p of d.points){const i=167-Math.floor((now-p.t)/step);if(i>=0&&i<168)bars[i]++}
  const b=button;
  const polar=Math.abs(d.location.latitude)+d.radius/110>84;
  root.innerHTML=`<style>${css}</style><ha-card class="view-${this.view} ${wide?'scope-wide':''} ${this.settings.wall?'wall':''}">
   <header><div class="brand">${icon} Fire Watch Global</div>${h.demo?'<span class="tag">Simulation</span>':''}
   <div class="spacer"></div><span class="pill"><i class="dot" style="--dot:${available?'#17bc99':'#f7a437'}"></i>${status}</span>
   <select aria-label="Place">${options(all,this.idPlace)}</select>${this.requestFullscreen?b('full','⛶','Toggle fullscreen'):''}</header>${navigation(this)}
   ${!available||errors.length||d.storage_error||d.delivery==='Service error'||this.tileError?`<div class="strip warn" role="status">${!online?'Connection lost. Last known reports only. ':!d.updated?'Waiting for first reports. ':''}${errors.length?'Delayed or unavailable · '+errors.map(esc).join(', ')+'. Check source times. ':''}${d.limited?'History capped at 1,500 observations. ':''}${d.storage_error?'Storage error. Phone alerts suspended. ':''}${d.delivery==='Service error'?'Phone delivery error. ':''}${this.tileError?'Street tiles unavailable. Local plot restored.':''}</div>`:''}
   ${this.house(d,now,online)}
   <div class="stats">
   ${stat(live?'Heat · 24 h':'Replay · 24 h',points.length||(!live||available?0:'—'),live&&!available&&points.length?'+':'',this.distance(d.radius)+' radius')}
   ${stat('Nearest heat',near?this.distance(near.km).split(' ')[0]:'—',near?(this.us?'mi':'km')+' '+compass(near.deg):'',near?this.date(near.t):'No usable reading')}
   ${stat('Wind · now',weather?wind(weather.wind_speed_10m).split(' ')[0]:'—',weather?(this.us?'mph':'km/h'):'',weather?'From '+compass(weather.wind_direction_10m)+' · '+weather.wind_direction_10m+'°':'Model unavailable')}
   ${stat('PM2.5 · now',air?this.fmt(air.pm2_5):'—',air?'µg/m³':'',air?'Outdoor estimate':d.models?'Model unavailable':'Forecasts off')}
   </div>
   ${this.view==='map'?mapView(this):this.view==='air'?airView(this,air,weather,online,wind):this.view==='system'?systemView(this,good):''}
   ${this.view==='timeline'?`<div class="hint">${live?'Select a replay hour to see archived model conditions.':historical?'Archived model · '+wind(historical.wind_speed_10m)+' from '+compass(historical.wind_direction_10m)+' · PM2.5 '+(historical.pm??'—')+' µg/m³':'No archived model for this hour.'} Striped bars mark missing or limited feed records. A quiet hour does not establish safety.</div>`:''}
   <div class="body"><section class="scene">
   <div class="map"><div class="surface"><div class="tiles"></div><canvas></canvas></div>
   <div class="layers">${b('rings','Radius','Distance rings',this.rings)}${windFrame?b('wind','Wind','Wind toward',this.wind):''}${!polar&&!h.demo?b('tiles','Streets','Load OpenStreetMap tiles for this area',this.tiles):''}</div>
   <div class="north">N<span>▲</span></div>
   <div class="controls">${b('in','+','Zoom in')}${b('out','−','Zoom out')}${b('home','⌖','Fit watch radius')}</div>
   <div class="scale">${this.tiles?'Street map':polar?'Polar plot':this.coast?'Natural Earth · 1:10m':'Local plot'}</div>
   <div class="mapnote">${this.tiles?attr:live?'24 h · '+this.date(t,false):'Replay · '+this.date(t)}</div>
   </div>
   <div class="legend"><span><i class="key" style="--k:#2ddabb"></i>Station</span><span class="spacer"></span>Confidence ${['Low','Nominal','High'].map((k,i)=>`<span><i class="key" style="--k:${['#ffda72','#ffa34d','#ff6946'][i]}"></i>${k}</span>`).join('')}</div>
   <div class="playback"><div class="row"><b>${live?'7 days':this.date(t)}</b>
   <div class="actions">${b('speed',this.speed+'×','Change playback speed')}${b('play',this.player?'Ⅱ Pause':'▶ Play','Toggle playback')}${b('live','Live','Return to live',live)}</div></div>
   <div class="track"><div class="bars">${bars.map((n,i)=>`<i data-gap="${!covered(i)}" title="${covered(i)?'Feeds available':'Missing or limited feed record'}" style="${covered(i)?'':"background:repeating-linear-gradient(45deg,#a8bad1 0 2px,#5d718a 2px 4px);min-height:9px;"}height:${100*n/Math.max(1,...bars)}%;opacity:${i>167-(now-t)/step?.24:1}"></i>`).join('')}</div>
   <input aria-label="Replay hour" data-do="time" type="range" min="0" max="168" value="${168-Math.round((now-t)/step)}"></div>
   <div class="hours"><span>−7 d</span><span>−5 d</span><span>−2 d</span><span>Now</span></div></div>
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
   ${inspector(this,current,t)}
   <details class="strip" id="evidence"><summary>Observations (${points.length}) · ${esc(d.zone)}</summary><div class="list">${points.map((p,i)=>`<button data-item="${i}"><i class="key" style="--k:${tone(p)}"></i>${this.date(p.t)} <span class="spacer"></span>${esc(p.source)} · ${esc(p.conf)} <b>${this.distance(p.km)} ${compass(p.deg)}</b></button>`).join('')}</div></details>
   <details class="strip" id="health"><summary>Source health · ${esc(d.region.replaceAll('_',' '))} · Phones ${esc(d.delivery)}</summary>
   ${Object.entries(d.health).map(([k,a])=>row(esc(k)+' · '+esc(a.error||(good(k)?'Current':'Stale')),`${d[k]?'Fetched':'File'} ${this.date(a.stamp)} · Next check ${this.date(a.due)}`)).join('')}
   <small>${esc(d.zone)} · Last cycle ${this.date(d.updated)}. Cached reports can remain visible during backoff.</small></details>
   <footer><a href="https://firms.modaps.eosdis.nasa.gov/" target="_blank" rel="noopener">NASA FIRMS ↗</a>${d.models?' · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · CAMS':''}<span class="spacer"></span>Observation gaps never establish extinction. Follow local authorities.</footer>
  </ha-card>`;
  if(visible)plot(this,points,windFrame,this.confidence?tone:()=>'#ffa34d');
  if(wide)atlas(this,borders);
  oldDetails.forEach(id=>{const item=root.getElementById(id);if(item)item.open=true});
  root.querySelector('.list').scrollTop=scroll;
  if(focus)root.querySelector('[data-do="'+focus+'"]')?.focus({preventScroll:true});
  root.querySelector('select').onchange=e=>{this.reset();this.idPlace=e.target.value;this.draw()};
  root.querySelector('input').onpointerdown=()=>{this.dragging=true;this.stop()};
  root.querySelector('input').onpointerup=root.querySelector('input').onpointercancel=()=>{this.dragging=false};
  root.querySelector('input').onchange=e=>{this.dragging=false;this.stop();this.seek(now-(168-Number(e.target.value))*3600)};
  root.querySelectorAll('button[data-do],button[data-item]').forEach(el=>el.onclick=()=>this.action(el.dataset.do,el.dataset.item));
 }
 action(id,i){
  if(id==='full'){(document.fullscreenElement?document.exitFullscreen():this.requestFullscreen()).then(()=>this.draw()).catch(()=>{});return}
  if(id.startsWith('view-')){
   this.stop();this.view=id.slice(5);this.heat=true;this.confidence=true;
   if(!['timeline','overview'].includes(this.view))this.cursor=null;
   if(this.view!=='map')this.scope='local';
   this.draw();return
  }
  if(id.startsWith('scope-')){this.stop();this.cursor=null;this.scope=id.slice(6);this.draw();return}
  if(id.startsWith('hour-')){this.hour=Number(id.slice(5));this.draw();return}
  if(id.startsWith('day-')){this.days=Number(id.slice(4));this.draw();return}
  if(id==='speed'){this.speed=this.speed===4?1:this.speed*2;if(this.player){this.stop();this.action('play')}else this.draw();return}
  if(id==='play'){
   if(this.player)this.stop();
   else {this.cursor??=this.now-168*3600;this.chosen=null;this.player=setInterval(()=>this.seek(this.cursor+3600>=this.now-60?this.now:this.cursor+3600),800/this.speed)}
  }else if(id==='live'){this.seek(this.now);return}
  else if(id==='in'||id==='out'){const dz=id==='in'?1:-1;const z=Math.min(10,Math.max(-2,this.zoom+dz));this.dx*=2**(z-this.zoom);this.dy*=2**(z-this.zoom);this.zoom=z}
  else if(id==='home'){this.zoom=this.dx=this.dy=0;this.chosen=null}
  else if(['rings','tiles','wind','heat','confidence','corridor','fwi'].includes(id)){this[id]=!this[id];this.tileError=false}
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
  this.innerHTML=`<p><label>Place <select name="entity"><option value="">First available</option>${options(places(this.h),this.c.entity)}</select></label></p><p><label>Display units <select name="units"><option value="">Home Assistant</option><option value="metric">Metric</option><option value="us">US customary</option></select></label></p><p><label>Opening view <select name="view">${pages.map(v=>`<option value="${v}">${v}</option>`).join('')}</select></label></p><label><input type="checkbox" name="wall"/> Wall display</label>`;
  this.querySelector('[name="units"]').value=this.c.units||'';
  this.querySelector('[name="view"]').value=this.c.view||'overview';
  this.querySelector('[name="wall"]').checked=!!this.c.wall;
  this.querySelectorAll('select,input').forEach(el=>el.onchange=()=>{
   const config={...this.c};if(el.type==='checkbox')config.wall=el.checked;else if(el.value)config[el.name]=el.value;else delete config[el.name];
   this.c=config;this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  });
 }
}
if(!customElements.get('fire-watch-global')){
 customElements.define('fire-watch-global-editor',Editor);
 customElements.define('fire-watch-global',GlobalCard);
 (window.customCards??=[]).push({type:'fire-watch-global',name:'Fire Watch Global',description:'Satellite heat, smoke screening and 72-hour replay',preview:true});
}
