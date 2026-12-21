import {borders} from './borders.js';
import {atlas,legendUrl} from './atlas.js';
import {plot,rad} from './map.js';
import {css,icon} from './assets.js';
import {style20,decorate20} from './scene.js';
import {household20,assign20} from './household.js';
import {weather20} from './weather-review.js';
import {catalogue20,shared20,explain20,directory20} from './investigate.js';
import {sequence20,readings20,ruler20} from './chronology.js';
// ENTRY

// The published card and offline preview use the same evidence modules.
function marker20(value){
 // Small deterministic review identifiers. No coordinates or labels in shared storage.
 let a=2166136261,b=5381;
 for(let i=0;i<value.length;i++){a=Math.imul(a^value.charCodeAt(i),16777619);b=Math.imul(b,33)^value.charCodeAt(i)}
 return (a>>>0).toString(36)+'-'+(b>>>0).toString(36)
}
function synced20(c){return c.settings.shareReview===true&&c.h.callWS&&!c.h.demo&&!c.wall9}
async function sync20(c,keys=[]){
 if(!synced20(c)||!c.online)return;
 const place=c.place19,revision=c.d.revision;
 if(!keys.length&&c.readTick20===revision&&c.now-(c.lastSync20||0)<300)return;
 c.readTick20=revision;c.lastSync20=c.now;
 try{
  const data=await c.h.callWS({type:'ha_fire_watch_global/review',entity_id:c.idPlace,read:keys.map(marker20)});
  if(place!==c.place19)return;
  c.read20=new Set([...(c.read20||[]),...data]);
  if(data.length||keys.length)c.draw()
 }catch{if(place===c.place19){c.problem='Shared review unavailable. Local review remains on this device.';c.draw()}}
}
function render20(c){
 if(c.wall9||c.theatre10)return '';
 const d=c.source18||c.d;
 const selected=c.points?.find(x=>x.id===c.chosen);
 const note=selected?esc(selected.source)+' · '+c.distance(selected.km)+' '+compass(selected.deg):c.event20?esc(c.event20.label):'Investigate local evidence';
 const dock=`<div class="dock20"><strong>${note}</strong><button id="open20">${c.open20?'Hide events':'Explore events ↗'}</button></div>`;
 const panel=c.open20?explain20(c,d,esc,compass,memory11,editions181,k=>current8(d.health[k],c.online,c.now)):'';
 let extra='';
 if(c.view==='timeline')extra=ruler20(c,d,sequence20(d),esc);
 if(c.view==='sites')extra=shared20(c,esc,compass);
 if(c.view==='system')extra=directory20(d,esc);
 if(c.view==='air')extra=weather20(c,d,esc);
 if(c.view==='house')extra=household20(c,d,esc,readings20,memory11);
 return dock+panel+extra
}
function bind20(c,root){
 const by=id=>root.getElementById(id),click=(id,f)=>{if(by(id))by(id).onclick=f};
 const each=(selector,f)=>root.querySelectorAll(selector).forEach(x=>x.onclick=()=>f(x));
 const d=c.source18||c.d;
 const pick=token=>{
  const item=catalogue20(c.source18||c.d).find(x=>x.token===token);
  if(!item)return;
  c.event20=item;c.chosen=item.point||null;
  if(c.kind20&&c.kind20!==item.kind)c.kind20='';
  if(item.point){const p=c.d.points.find(x=>x.id===item.point);if(p){c.center=p;c.dx=c.dy=0}}c.open20=true;c.sim20=null;c.stop();c.draw();
  const panel=c.shadowRoot.querySelector('.selected20');panel?.scrollIntoView({block:'nearest'})
 };
 const seek=(t,received=false)=>{
  if(!Number.isFinite(t))return;
  c.stop();c.open20=false;c.view='timeline';c.loop20=false;
  if(received)c.known12=true;
  c.seek(Math.max(c.now-c.hours*3600,Math.min(c.now,t)));
  if(c.event20?.point){c.chosen=c.event20.point;c.draw()}
 };
 click('open20',()=>{
  if(c.open20){c.open20=false;c.draw();return}
  c.kind20='';c.offset20=0;
  if(c.chosen&&d.points.some(p=>p.id===c.chosen)){pick('heat:'+c.chosen);return}
  const headline=c.shadowRoot.querySelector('.brief18 [data-route18]')?.dataset.route18;
  const lead=headline==='incidents'?d.reports.find(x=>!x.out&&!x.missing&&current8(d.health[x.agency],c.online,c.now)):null;
  const id=headline==='air'?d.brief18?.earliest?.point:headline==='map'?c.points?.[c.index]?.id:null;
  if(lead){pick('report:'+lead.agency+':'+lead.id);return}
  if(id){pick('heat:'+id);return}
  c.open20=true;c.draw();c.shadowRoot.getElementById('desk20')?.scrollIntoView({block:'start'})
 });
 click('close20',()=>{c.open20=false;c.draw()});
 each('[data-pick20]',b=>pick(b.dataset.pick20));
 each('[data-shared20]',b=>{c.action('site-'+b.dataset.shared20);pick(b.dataset.token20)});
 each('[data-kind20]',b=>{c.kind20=b.dataset.kind20;c.offset20=0;c.draw()});
 click('more20',()=>{c.offset20=(c.offset20||0)+25;c.draw()});
 click('back20',()=>{c.offset20=Math.max(0,c.offset20-25);c.draw()});
 click('room20',()=>{c.open20=false;c.action('view-house')});
 click('isolate20',()=>{const ids=new Set(memory11(c,'split20')||[]),id=c.event20.point;if(ids.has(id))ids.delete(id);else ids.add(id);memory11(c,'split20',[...ids].slice(-200));c.draw()});
 click('locate20',()=>{
  const point=d.points.find(p=>p.id===c.event20?.point);
  if(!point)return;
  c.stop();c.open20=false;c.view='map';c.scope='local';c.heat=true;c.fold=false;
  if(!c.points.some(p=>p.id===point.id))c.cursor=c.known12?point.received||point.t:point.t;
  const frame=c.cursor?snapshot18(d,c.cursor,c.known12):d;
  c.chosen=point.id;c.center=frame.points.find(p=>p.id===point.id)||point;
  c.dx=c.dy=0;c.zoom=Math.max(1,c.zoom);c.draw();
  c.shadowRoot.querySelector('.map')?.scrollIntoView({block:'center'})
 });
 each('[data-time20]',b=>seek(+b.dataset.time20));
 each('[data-receipt20]',b=>seek(+b.dataset.receipt20,true));
 click('utc20',()=>{c.utc20=!c.utc20;c.draw()});
 if(by('seek20'))by('seek20').onchange=e=>seek(+e.target.value);
 click('start20',()=>{c.from20=c.cursor||c.now;c.loop20=false;c.draw()});
 click('end20',()=>{const t=c.cursor||c.now;if(!(t>c.from20))return;c.stop();c.until20=t;c.loop20=true;c.seek(c.from20);c.action('play')});
 click('stop20',()=>{c.stop();c.loop20=false;c.from20=null;c.draw()});
 each('[data-save20]',b=>{
  const i=b.dataset.save20,id=d.alarms[i],input=root.querySelector('[data-note20="'+i+'"]');
  if(id&&input){memory11(c,'maintenance20.'+id,input.value.trim());b.textContent='Saved locally'}
 });
 click('simulate20',async()=>{
  const place=c.place19,token=c.event20.token;
  try{
   const rows=c.h.demo?[]:await c.h.callWS({type:'ha_fire_watch_global/simulate',entity_id:c.idPlace});
   if(place===c.place19&&c.event20?.token===token){c.sim20=rows;c.draw()}
  }catch{c.problem='Current rules unavailable';c.draw()}
 });
 click('apply20',async()=>{
  const placement=c.location19.toLowerCase(),channel=c.sensor19;
  if(c.h.demo||!c.editable||candidate191(c.h.states[channel],c.now)==null)return;
  by('apply20').disabled=true;
  try{
   await c.h.callWS({type:'ha_fire_watch_global/review',entity_id:c.idPlace,channel,placement});
   c.confirm19=null;c.draw()
  }catch{c.problem='Mapping unavailable. Check existing assignments in Configure.';c.draw()}
 });
 if(c.view==='overview'&&by('inbox19')){const box=by('inbox19');box.addEventListener('toggle',()=>{if(box.open&&box.isConnected)sync20(c)});if(box.open)sync20(c)}
}

function editor20(e){
 e.insertAdjacentHTML('afterbegin',`<fieldset><legend>Display preview</legend>
 <label>Layout <select id="preset20"><option>Desktop</option><option>Phone</option><option>Wall</option></select></label>
 <button type="button" id="use20">Apply preset</button><div id="sample20"></div>
 <label><input type="checkbox" id="sync20" ${e.c.shareReview?'checked':''}> Sync reviewed items for each HA user across browsers</label>
 <p>Off by default. Only review markers are saved. Wall displays cannot mark items automatically.</p></fieldset>`);
 const el=id=>e.querySelector('#'+id+'20');
 const publish=extra=>{e.c={...e.c,...extra};e.dispatchEvent(new CustomEvent('config-changed',{detail:{config:e.c},bubbles:true,composed:true}))};
 const preview=()=>{
  const mode=el('preset').value,phone=mode==='Phone',wall=mode==='Wall';
  const places20=places(e.h),d=(places20.find(x=>x.entity_id===e.c.entity)||places20[0])?.attributes.fwg;
  el('sample').innerHTML=`<div style="max-width:${phone?215:540}px;padding:14px;border:1px solid var(--divider-color);border-radius:var(--ha-card-border-radius,14px);color:var(--primary-text-color);background:var(--card-background-color);margin:12px auto"><strong>${esc(d?.name||'Home')} · ${mode}</strong>
  <p>${esc(d?.country||'Preview')} · ${d?.radius||'—'} km · ${d?.alarms?.length||0} detectors</p>
  <div style="display:grid;grid-template-columns:${phone||wall?'1fr':'2fr 1fr'};gap:8px">
  <svg viewBox="-100 -64 200 128" style="width:100%;background:var(--secondary-background-color)" role="img" aria-label="Radius preview"><circle r="52" fill="none" stroke="currentColor" stroke-dasharray="3 3"/><circle r="4" fill="var(--primary-color)"/>${(d?.points||[]).slice(0,60).filter(x=>Number.isFinite(x.km)&&Number.isFinite(x.deg)).map(x=>`<circle cx="${52*x.km/d.radius*Math.sin(x.deg*rad)}" cy="${-52*x.km/d.radius*Math.cos(x.deg*rad)}" r="2" fill="var(--warning-color)"/>`).join('')}</svg>
  <span style="font-size:${wall?21:14}px">${d?.points?.length??'—'} retained heat records</span></div></div>`
 };
 el('preset').value=e.c.wall||e.c.layout==='wall'?'Wall':e.c.phoneMap?'Phone':'Desktop';
 el('preset').onchange=preview;preview();
 el('use').onclick=()=>{const v=el('preset').value;publish({layout:v==='Wall'?'wall':'standard',wall:v==='Wall',mapFirst:true,phoneMap:v==='Phone',dense:v==='Phone'})};
 el('sync').onchange=()=>publish({shareReview:el('sync').checked})
}

function household19(c){
 const d=c.d;
 const logs=d.deviceLog19||{};
 const list=['alarms','batteries'].flatMap(k=>(d[k]||[]).map((id,i)=>{
   const rows=logs[k+i]||[],latest=rows.at(-1),name=c.h.states[id]?.attributes?.friendly_name||id;
   const first=rows.find(a=>Number.isFinite(a[1])),last=rows.filter(a=>Number.isFinite(a[1])).at(-1);
   const delta=first&&last&&last!==first?' · '+(last[1]-first[1]).toFixed(1)+' percentage points':'';
   const failures=['offline','delayed','starting','awaiting report'];
   const prior=rows.findLastIndex(a=>!failures.includes(a[1]));
   const events=rows.map(([t,v,a],idx)=>{
    const recovered=idx&&!failures.includes(v)&&failures.includes(rows[idx-1][1]);
    let j=idx-1;while(j>0&&failures.includes(rows[j-1][1]))j--;
    const duration=recovered?' · '+Math.ceil((t-rows[j][0])/60)+' min unavailable':'';
    return row(c.date(t),esc(v??'No report')+duration+(a&&v!=null?' · report '+c.date(a):''))
   });
   const wait=k==='alarms'&&rows.length&&prior<rows.length-1?' · '+Math.ceil((c.now-rows[prior+1][0])/60)+' min awaiting data':'';
   return `<details><summary>${esc(name)} · ${esc(latest?.[1]??(latest?'No current reading':'Awaiting history'))}${k==='batteries'&&Number.isFinite(latest?.[1])?'%':last?' · last '+last[1]+'% · '+c.date(last[2]||last[0]):''}${delta}${wait}</summary>${events.reverse().join('')}</details>`
 }));
 return section18('Readiness changes',list.join('')+'<small>Up to 48 changes and checkpoints per device over seven days. Gaps are approximate. Reporting does not test a detector.</small>')+chart19(c,true)
}
function candidate191(s,now){
 const raw=s?.state?.trim(),t=Date.parse(s?.last_reported||s?.last_updated)/1000;
 if(s?.attributes?.device_class!=='pm25'||s.attributes.restored||!['µg/m³','μg/m³','ug/m³'].includes(s.attributes.unit_of_measurement))return null;
 return /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(raw)&&+raw>=0&&+raw<=1e6&&Math.floor(t)<=now&&now-Math.floor(t)<=1800?t:null
}
function monitor19(c){
 if(!c.editable)return '';
 const states=Object.entries(c.h.states).filter(([id,s])=>id.startsWith('sensor.')&&s.attributes?.device_class==='pm25');
 const id=states.some(([id])=>id===c.sensor19)?c.sensor19:'',s=c.h.states[id],unit=s?.attributes.unit_of_measurement;
 const ready=id&&candidate191(s,c.now)!=null;
 const intervals=c.samples19||[];
 const cadence=intervals.length>1?Math.round((intervals.at(-1)-intervals[0])/(intervals.length-1))+' s mean · '+intervals.length+' reports':'Waiting for two distinct reports';
 return section18('Check a PM2.5 monitor',`<label>HA entity <select id="sensor19"><option value="">Select a reported channel</option>
 ${states.map(([k,s])=>`<option value="${esc(k)}" ${id===k?'selected':''}>${esc(s.attributes.friendly_name||k)} · ${esc(s.attributes.unit_of_measurement||'unit missing')}</option>`).join('')}</select></label>
 ${id?row(ready?'Compatible':'Check value, age and unit',esc(s.state)+' '+esc(unit))+row('This session',cadence):'<p>No automatic mapping. Pair your monitor in HA and check the channels it actually exposes.</p>'}
 <label>Physical placement <select id="placement19">${['Choose placement','Indoor','Outdoor'].map(x=>`<option ${c.location19===x?'selected':''}>${x}</option>`).join('')}</select></label>
 <button id="confirm19" ${ready&&['Indoor','Outdoor'].includes(c.location19)?'':'disabled'}>Confirm preview</button>
 ${ready&&c.confirm19===id+'|'+c.location19?`<p>Map ${esc(id)} to ${esc(c.location19)} PM2.5 in Configure → Air and weather sensors. Compare it with the device display.</p>`:''}
 <small>Read-only preview. No entities, detector settings or alert rules change here. Other channels appear in Discover.</small>`)
}
function trace19(c){
 const rows=(c.d.decisions||[]).slice(-40).reverse();
 return section18('Why a notification was handled this way',`<small>Recorded decisions only · preview sends nothing. Service acceptance cannot verify delivery.</small>
 ${rows.map(r=>{
 const a=r.context19;
 return `<details><summary>${c.date(r.t)} · ${esc(r.event)} · ${esc(r.result)}</summary>
 <button data-pick20="${esc(JSON.stringify(['decision',r.event,r.t,r.device,r.result]))}">Investigate decision</button>
 ${a?row('Watch / heat alert radii',a.slice(0,2).map(x=>x==null?'Unknown':c.distance(x)).join(' / '))+row('Quiet hours',a[2]===null?'Unknown':a[2]?'Inside':'Outside')+row('Targets',a[3]+' configured · '+(r.device?'device '+r.device:'policy stage'))+row('Evidence gaps',esc(a[4]?.join(', ')||'None recorded'))+row('Duplicate check',/duplicate|cooldown/i.test(r.result)?'Suppressed':/service/i.test(r.result)?'Passed':'No duplicate outcome'):'Earlier record · details unavailable'}</details>`
 }).join('')||'No retained decisions'}`)
}
function directory19(c){
 const d=c.d;
 return section18('Official coverage by place',c.all.map(e=>{
  const x=e.attributes.fwg;
  return row(esc(x.name)+' · '+esc(x.country),x.agency_sources?.length?x.agency_sources.map(k=>esc(k)+' · '+(current8(x.health[k],c.online&&e.state!=='unavailable',c.now)?'current':'check feed')).join(', '):['US','CA','AU'].includes(x.country)?'Not configured · check regional support':'No live incident adapter')
 }).join('')+`<small>US, Canada and selected Australian jurisdictions have regional adapters. Agency records depend on local reporting.</small>
 ${d.country==='ZA'?'<p>South Africa · satellite heat and optional forecasts. Cape Town reference only · <a class="link" href="https://www.capetown.gov.za/departments/fire-and-rescue-service-department/" target="_blank" rel="noopener noreferrer">City Fire and Rescue ↗</a></p>':''}`)
}
function bind19(c,root){
 const el=id=>root.getElementById(id),bind=(id,fn)=>{if(el(id))el(id).onclick=fn};
 if(el('filter20'))el('filter20').onchange=e=>{c.filter20=e.target.value;c.draw()};
 const batch=c.batch191;
 const review=all=>{if(!batch||batch.place!==key11(c,'read191')||c.layerStatus||!c.online)return;
 const read=new Set(memory11(c,'read191')||[]);
 for(const key of batch.keys.slice(0,all?undefined:12))read.add(key);
 memory11(c,'read191',[...read].slice(-12800));sync20(c,batch.keys.slice(0,all?undefined:12));c.draw()};
 bind('mark19',()=>review(false));bind('all191',()=>review(true));
 bind('nearest19',()=>jump19(c,c.points.slice().sort((a,b)=>a.km-b.km)[0]));
 bind('diff19',()=>{c.diff19=!c.diff19;c.draw()});
 bind('next19',()=>{
  const next=timeline11(c,true).filter(x=>x[0]>(c.cursor||c.now)).at(-1);
  if(next){c.stop();c.seek(next[0])}else el('next19').textContent='No later retained change'
 });
 for(const b of root.querySelectorAll('[data-seek19]'))b.onclick=()=>{
  c.stop();c.seek(+b.dataset.seek19);
  if(b.dataset.id19){
    const p=snapshot18(c.source18||c.d,+b.dataset.seek19,c.known12).points.find(a=>a.id===b.dataset.id19);
    if(p){c.event20=catalogue20(c.source18||c.d).find(x=>x.point===p.id);c.chosen=p.id;c.center=p;c.zoom=2;c.follow19=p.group||p.id;c.draw()}
  }
 };
 if(el('groups19'))el('groups19').onchange=e=>{c.follow19=e.target.value;c.draw()};
 if(el('sensor19'))el('sensor19').onchange=e=>{c.sensor19=e.target.value;c.confirm19=null;c.samples19=[];c.draw()};
 if(el('placement19'))el('placement19').onchange=e=>{c.location19=e.target.value;c.confirm19=null;c.draw()};
 bind('confirm19',()=>{c.confirm19=c.sensor19+'|'+c.location19;c.draw()});
}function layout19(c,root,wide){
 const card=root.querySelector('ha-card'),scene=card.querySelector('.body'),bar=card.querySelector('.band18');
 if(!scene||!bar||wide||c.wall9||c.theatre10)return;
 if(c.view==='overview'&&!card.querySelector('.widgets14')&&c.settings.mapFirst!==false){
   const a=card.querySelector('.signal19')||bar;
   a.after(scene);
 }
 if(c.view==='map'){
   const atlas=card.querySelector('.atlas');
   if(atlas)bar.after(atlas);
   (atlas||bar).after(scene);
   const aside=scene.querySelector('aside');
   if(aside){
    const sheet=document.createElement('details');
    sheet.className='sheet19';sheet.id='layers19';sheet.innerHTML='<summary>Inspect map layers</summary>';
    for(const k of ['rings','wind','confidence','corridor','heat']){
     const source=card.querySelector('[data-do="'+k+'"]');
     if(!source)continue;
     const btn=document.createElement('button');btn.textContent=source.title||source.textContent;btn.setAttribute('aria-pressed',source.getAttribute('aria-pressed')||'false');
     btn.onclick=()=>source.click();sheet.append(btn)
    }
    aside.prepend(sheet)
   }
 }
}
const css19=`
.theme12 .signal19{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));background:var(--sub);border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,16px);margin:0 16px 12px;overflow:hidden;color:var(--ink)}
.signal19>div{padding:14px 16px;border-inline-start:1px solid var(--hair);min-width:0;overflow-wrap:anywhere}
.signal19>div:first-child{border:none}.signal19 strong{display:block;font-size:clamp(15px,1.65cqw,24px);font-weight:680;margin:5px 0;letter-spacing:-.025em}
.signal19 small,.twins19 small{font-size:11px;font-weight:700;letter-spacing:.09em;text-transform:uppercase}
.signal19 span,.signal19 small,.availability19 small,.band19 small,.twins19 small{color:var(--muted)}
.signal19 span{font-size:12px;line-height:1.5}
.theme12 .brief18{padding:clamp(16px,2cqw,26px);border-inline-start:4px solid var(--accent);background:linear-gradient(96deg,var(--sub) 10%,transparent 86%),repeating-radial-gradient(ellipse 125px 105px at 85% 120%,transparent 0 18px,color-mix(in srgb,var(--accent) 13%,transparent) 19px 20px),linear-gradient(110deg,var(--sub),color-mix(in srgb,var(--accent) 12%,var(--paper)))}
.theme12 .brief18:before{display:none}
.theme12 .brief18 h2{font-weight:740;letter-spacing:-.038em;line-height:1.12}
.theme12 .brief18 button{color:var(--ink);min-height:44px}
.theme12 .review18 summary,.sheet19 summary{cursor:pointer;min-height:36px;align-content:center}
.theme12 .review18 select{max-width:100%;margin:5px;min-height:36px}.theme12 .review18 label{display:block;overflow-wrap:anywhere}
.theme12 .review18 button,.theme12 .review18 summary,.sheet19 button{white-space:normal;overflow-wrap:anywhere;max-width:100%}
.twins19{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}
.twins19 article{min-width:0;border:1px solid var(--hair);border-radius:14px;padding:10px;background:var(--paper)}
.twins19 svg{display:block;width:min(100%,270px);margin:auto}
.log19{display:flex;gap:6px;max-height:215px;overflow:auto;flex-direction:column}
.band19,.availability19{display:grid;grid-template-columns:108px minmax(0,1fr);align-items:center;gap:8px;margin:8px 0}
.availability19{grid-template-columns:90px minmax(0,1fr) auto}
.band19>div,.availability19>div{position:relative;background:var(--paper);display:flex;align-items:end;border-radius:5px;overflow:hidden;height:17px;border:1px solid var(--hair)}
.band19>div>i{background:var(--accent);position:absolute;height:100%;min-width:2px}
.band19>div.bars19{height:46px;gap:1px}
.band19>div.bars19 i,.availability19>div>i{position:static;flex:1;min-width:0;height:100%}
.band19>div.bars19 i.gap19,.availability19>div{background:repeating-linear-gradient(135deg,transparent 0 2px,var(--hair) 3px 4px)}
.availability19>div>.yes{background:var(--accent)}
.theme12 .sheet19{border:1px solid var(--hair);background:var(--sub);color:var(--ink);padding:6px 12px;border-radius:12px;max-height:180px;overflow:auto}
.sheet19 button{margin:4px}.theme12 .playback .row:first-child{min-height:44px}
.theme12 .playback .actions{flex-shrink:0}.theme12 .playback .actions button[data-do=play]{min-width:80px}
.theme12 .playback .row:first-child>b{min-width:0;overflow-wrap:anywhere}
.theme12 :is(.review18,.sheet19,.brief18,.playback) :focus-visible{outline:2px solid currentColor;outline-offset:-3px}
@container(min-width:900px){
.theme12.view-map:not(.theatre10):not(.folded):not(.comparing):not(.scope-wide) .body{display:grid;grid-template-columns:minmax(0,1fr) minmax(270px,29%);align-items:start}
.theme12.view-map:not(.theatre10):not(.folded):not(.comparing) .body aside{display:flex;flex-direction:column;max-height:640px;overflow:auto}
.theme12.view-map:not(.theatre10) .scene>.map{flex:none;min-height:340px;height:clamp(340px,46vh,620px)}
.theme12.view-overview:not(.theatre10):not(.wall9):not(.tall11):not(.short11) .scene>.map{min-height:300px;height:clamp(300px,38vh,460px);flex:none}
}
@container(max-width:899px){
.theme12 .signal19{grid-template-columns:1fr 1fr;margin:0 9px 10px}
.signal19>div{padding:10px;border-bottom:1px solid var(--hair)}
.theme12 .sheet19{grid-column:1/-1;max-height:40vh}
}
@container(max-width:560px){
.theme12 .playback>.row:first-child{display:grid;grid-template-columns:minmax(0,1fr);gap:4px}
.theme12 .playback>.row:first-child>b{min-height:30px;font-size:12px}
.theme12 .playback .actions{display:flex;flex-wrap:wrap}
.theme12 .playback .actions button,.sheet19 button{min-height:44px}
.signal19 small,.twins19 small{font-size:10px}.signal19 span{font-size:11px}
.availability19,.band19{grid-template-columns:68px minmax(0,1fr);gap:5px}
.availability19 button{grid-column:2}.twins19 article{padding:6px}
.theme12 .review18 select{margin:4px 0}
}
`;

// The summary shares the active HA theme and uses only the selected property's evidence.
function signal19(c){
 const d=c.d,keys=['NOAA-20','NOAA-21','MODIS'],good=k=>current8(d.health[k],c.online,c.now);
 const latest=d.points.filter(x=>x.t<=c.now).reduce((s,x)=>Math.max(s,x.t),0);
 const pt=c.points?.slice().sort((a,b)=>a.km-b.km)[0],w=live17(c)&&good('Weather')&&keys.every(good)?d.brief18?.earliest:null;
 const reports=d.reports.filter(x=>!x.out&&!x.missing&&(!x.expires||x.expires>c.now)&&good(x.agency));
 const agencies=d.agency_sources||[],okFeeds=agencies.filter(good),limited=okFeeds.length<agencies.length;
 const authority=!agencies.length?(['US','AU','CA'].includes(d.country)?'Unconfigured':'No live adapter'):!okFeeds.length?'Feed unavailable':reports.length+' current'+(limited?' · partial':'');
 const stamp=t=>t?c.date(t):'No retained record';
 const wind=good('Weather')?d.Weather.find(a=>a.t<=c.now&&c.now<a.t+3600):null;
 const next=wind&&d.Weather.find(a=>a.t>c.now&&a.wind_direction_10m!=null&&a.wind_speed_10m!=null&&(Math.abs((a.wind_direction_10m-wind.wind_direction_10m+540)%360-180)>=30||Math.abs(a.wind_speed_10m-wind.wind_speed_10m)>=5));
 const tile=(title,v,n)=>`<div><small>${title}</small><strong>${v}</strong><span>${n}</span></div>`;
 const ids=d.alarms,ready=ids.filter(id=>{const s=c.h.states[id];return s?.state==='off'&&!s.attributes?.restored&&!alarm181(c,id)}).length;
 const active=ids.filter(id=>c.h.states[id]?.state==='on'&&!c.h.states[id]?.attributes?.restored);
 const threshold=d.alert_radius??d.review19?.threshold??d.policy?.limit;
 const focus=d.brief18?.earliest;
 return `<section class="signal19">
 ${tile('Satellite feeds',keys.filter(good).length+' / 3 current','Last local heat · '+(latest?c.date(latest):'none retained'))}
 ${tile('Official reports',authority,agencies.length?okFeeds.length+'/'+agencies.length+' feeds · '+esc(agencies.join(' · ')):'No incident authority')}
 ${tile('Household',active.length?active.length+' alarm indications':ids.length?ready+' / '+ids.length+' current':'Unassigned',active.length?'Check last reports':ids.length?'Configured detectors':'See Household')}
 ${tile('Wind outlook',w?c.date(w.start,false):next?c.date(next.t,false):wind?'No major shift':'Unavailable',w?'Conditional window · unverified':next?compass(next.wind_direction_10m)+' · '+c.fmt(next.wind_speed_10m)+' km/h':'Model · 30° or 5 km/h change')}
 </section>
 <details class="review18" id="why19"><summary>Why this finding? · Sources and thresholds</summary>
 ${active.map(id=>row(esc(c.h.states[id].attributes.friendly_name||id),stamp(Date.parse(c.h.states[id].last_reported||c.h.states[id].last_updated)/1000))).join('')}
 ${d.reports.filter(r=>r.missing||!good(r.agency)).slice(0,5).map(r=>row('Last known · '+esc(r.agency+' · '+r.status),stamp(r.date||r.seen))).join('')}
 ${reports.slice(0,5).map(r=>row(esc(r.agency+' · '+r.status),stamp(r.date||r.seen)+' · '+c.distance(r.km)+' '+compass(r.deg))).join('')}
 ${keys.map(k=>row(k+' · '+(good(k)?'current':'check feed'),'Last successful download · '+stamp(d.health[k]?.at))).join('')}
 ${row('Monitoring radius',c.distance(d.radius)+' · alert radius '+(threshold!=null?c.distance(threshold):'see settings'))}
 ${pt?row('Nearest retained heat · 24 h',esc(pt.source)+' · '+stamp(pt.t)+' · '+c.distance(pt.km)+' '+compass(pt.deg))+'<button id="nearest19">Locate nearest heat</button>':''}
 ${w&&focus?row('Wind source',esc(focus.source)+' · '+c.distance(focus.km)+' '+compass(focus.deg))+'<button data-path18="1">Locate wind source</button>':''}
 <small>Home uses eligible heat from six hours. A feed download cannot prove a satellite observed the property. Wind describes a conditional path, without confirming smoke or spread.</small></details>`
}
function changes191(d,t){
 const rows=[...(d.brief18?.changes||[]),...(d.brief18?.agencies||[]).map(a=>[a[0],a[1],a[6]?'Update missing':a[4],a[2],a[9]]),...d.points.flatMap(p=>editions181(p).map(x=>[x.received,x.corrected?'Corrected heat':x.t<t||x.received-x.t>3600?'Late heat':'Heat',x.source,x.id,x.t,x.conf,x.km,x.frp]))];
 return rows.filter(a=>Number.isFinite(a[0])).sort((a,b)=>b[0]-a[0])
}
function inbox19(c){
 const d=c.d,t=+memory11(c,'reviewed19')||0,read=new Set(memory11(c,'read191')||[]);
 const entries=changes191(d,t).filter(a=>!c.filter20||String(a[1]).includes(c.filter20)||a[2]===c.filter20).filter(a=>a[0]>t&&a[0]<=c.now&&!read.has(JSON.stringify(a))&&!(synced20(c)&&c.read20?.has(marker20(JSON.stringify(a)))));
 const blocked=c.wall9||!c.online||c.layerStatus||!entries.length||d.retained_count>d.points.length;
 c.batch191=blocked?null:{keys:entries.map(a=>JSON.stringify(a)),place:key11(c,'read191')};
 return `<details class="review18" id="inbox19"><summary>${entries.length} unreviewed changes · ${synced20(c)?'HA user':'this browser'}</summary>
 <select id="filter20" aria-label="Filter changes">${['','Heat','Late heat','Corrected heat','Update missing','Interrupted','Recovered'].map(x=>`<option value="${x}" ${x===c.filter20?'selected':''}>${x||'All changes'}</option>`).join('')}</select>
 ${entries.slice(0,12).map(([ts,k,v])=>row(c.date(ts)+' · '+esc(k),esc(v))).join('')}
 <small>${c.layerStatus?'Waiting for full history. ':''}Review applies to the displayed items for this user and place.</small>
 <button id="mark19" ${blocked?'disabled':''}>Mark reviewed</button>
 ${entries.length>12?`<button id="all191" ${blocked?'disabled':''}>Review all ${entries.length} loaded changes</button>`:''}</details>`
}
function jump19(c,p){
 if(!p)return;
 c.scope='local';c.heat=true;c.action('view-map');c.chosen=p.id;c.center=p;c.zoom=2;c.draw();
 requestAnimationFrame(()=>c.shadowRoot.querySelector('.map')?.scrollIntoView({block:'center'}))
}
function trail19(c){
 const d=c.source18||c.d,t=c.cursor||c.now,groups=new Map();
 for(const p of d.points){
   const k=p.group||p.id;
   if(!groups.has(k))groups.set(k,[]);
   groups.get(k).push(p)
 }
 const point=d.points.find(p=>p.id===c.chosen)||c.points?.[0];
 const selected=groups.has(c.follow19)?c.follow19:point?.group||point?.id;
 const rows=(groups.get(selected)||[]).flatMap(p=>c.known12?editions181(p):[p]).map(p=>[c.known12?p.received:p.t,p]).filter(([a])=>Number.isFinite(a)&&a>=c.now-c.hours*3600&&a<=c.now).sort((a,b)=>a[0]-b[0]);
 return `<details class="review18" id="follow19"><summary>Follow a heat group · ${rows.length} records</summary>
 <select id="groups19" aria-label="Choose heat group">${Array.from(groups,([k,list])=>`<option value="${esc(k)}" ${k===selected?'selected':''}>${esc(k)} · ${list.length}</option>`).join('')}</select>
 <small>Acquisitions grouped by proximity. A sequence does not establish fire movement. Future steps show timestamps for navigation.</small>
 <div class="log19">${rows.map(([at,p],i)=>`<button data-step19="${i}" data-seek19="${at}" data-id19="${esc(p.id)}">${c.date(at)} · ${at>t?'Next record':esc(p.source)+' · '+c.distance(p.km)+(p.corrected&&(p.corrected<=t)?' · corrected':'')}</button>`).join('')||'No observations on this clock'}</div></details>`
}function clocks19(c){
 const t=c.cursor||c.now,d=c.source18||c.d;
 const refs=[false,true].map(b=>snapshot18(d,t,b));
 const rows=refs.map(a=>a.points.filter(p=>p.t>t-86400));
 const ids=rows.map(list=>new Map(list.map(p=>[p.id,p])));
 const differs=p=>!ids[0].has(p.id)||!ids[1].has(p.id)||ids[0].get(p.id).received!==ids[1].get(p.id).received;
 const delayed=[...new Map([...ids[1],...ids[0]]).values()].filter(differs);
 const maps=rows.map((items,j)=>`<article><small>${j?'Received by HA':'Observed by satellite'} · ${items.length}</small>
 <svg viewBox="-112 -112 224 224" role="img" aria-label="North up · ${j?'received':'observed'} heat">
 <circle r="100" fill="var(--sub)" stroke="var(--hair)"/><circle r="50" fill="none" stroke="var(--hair)"/><path d="M-100 0H100 M0 -100V100" stroke="var(--hair)"/>
 <text x="0" y="-88" font-size="10" text-anchor="middle" fill="currentColor">N</text>
 ${items.filter(p=>!c.diff19||differs(p)).map(p=>`<circle cx="${Math.sin(p.deg*rad)*100*p.km/d.radius}" cy="${-Math.cos(p.deg*rad)*100*p.km/d.radius}" r="${differs(p)?4:2.8}" stroke="var(--ink)" fill="${differs(p)?'#ff9047':'var(--accent)'}"/>`).join('')}<circle r="3" fill="var(--ink)"/></svg></article>`).join('');
 const start=Math.floor(c.now/3600)-c.hours+1,hours=d.hours19||{};
 const strips=['Heat feeds','Wind','Agency','Detectors'].map((title,i)=>{
  const marks=Array.from({length:c.hours},(_,n)=>hours[start+n]&(1<<i));
  const at=marks.indexOf(1<<i);
  return `<div class="availability19"><small>${title}</small><div aria-hidden="true">${marks.map((ok,n)=>`<i class="${ok?'yes':''}" title="${c.date((start+n)*3600)}"></i>`).join('')}</div>
  <button ${at<0?'disabled':'data-seek19="'+Math.min(c.now,(start+at+1)*3600-1)+'"'}>${at<0?'No records':'First · '+marks.filter(Boolean).length+' h'}</button></div>`
 }).join('');
 return section18('Two clocks · '+c.date(t),`<div class="twins19">${maps}</div>
 <button id="diff19" aria-pressed="${!!c.diff19}">Differences only · ${delayed.length}</button>
 <small>24 h · same watch radius. Orange circles show late or revised records. Older editions may be missing.</small>
 <div class="log19">${delayed.slice(0,12).map(p=>row(c.date(p.t)+' · '+esc(p.source),!ids[0].has(p.id)?'Earlier edition only':ids[1].has(p.id)?'Earlier edition':p.received?'Received later':'Receipt unknown')).join('')}</div>
 ${strips}<small>Recorded checks · ${c.hours} h through now. Shading indicates usable inputs at recorded checks only. Hatching includes time before installation, disabled services and interrupted reporting.</small>
 <button id="next19">Next recorded change</button>`)+trail19(c)
}
function chart19(c,indoor=false){
 const d=c.d,h=d.brief18||{},now=c.now;
 const last=h.review?.cases?.at(-1),start=indoor?now-86400:Math.max(now-86400,Math.min(now-6*3600,last?.start||now)),end=indoor?now:now+12*3600;
 const sets=[...(indoor?[['Indoor',d.measurements?.indoor||[]]]:[]),['Outdoor sensor',d.measurements?.outdoor||[]],['PM2.5 model',(current8(d.health.Air,c.online,now)?d.Air||[]:[]).map(v=>[v.t,v.pm2_5])]];
 if(indoor)for(const [i,s] of (d.traces||[]).entries())sets.push(['Room '+(i+1),s]);
 const count=48,unit=(end-start)/count;
 const data=sets.map(([name,samples])=>{
  const bins=Array(count).fill(null);
  for(const [t,v] of samples)if(t>=start&&t<=end&&Number.isFinite(v))bins[Math.min(count-1,Math.floor((t-start)/unit))]=v;
  return [name,bins]
 });
 const max=Math.max(1,...data.flatMap(a=>a[1]));
 const band=(title,a,b)=>{
  if(!(b>=start&&a<=end))return '';
  const x=Math.max(0,(a-start)/(end-start)*100),y=Math.min(100,(b-start)/(end-start)*100);
  return `<div class="band19"><small>${title}</small><div><i style="left:${x}%;width:${y-x}%"></i></div></div>`
 };
 const shifts=d.review19?.shift;
 const latest=last?.revisions?.at(-1);
 const bars=data.map(([name,values])=>`<div class="band19"><small>${name}</small><div class="bars19">${values.map((v,i)=>`<i class="${v==null?'gap19':''}" style="height:${v==null?100:Math.max(6,100*v/max)}%" title="${c.date(start+unit*i)} · ${v??'gap'}"></i>`).join('')}</div></div>`).join('');
 const timing=data.map(([name,vs])=>{const i=vs.findIndex((x,i)=>i>0&&x!=null&&vs[i-1]!=null&&x-vs[i-1]>=5);return [name,i]});
 const ref=timing.find(a=>a[0]==='Outdoor sensor')[1];
 const timings=indoor?timing.filter(([name])=>name!=='PM2.5 model').map(([name,i])=>row(name,i<0?'No comparable rise':c.date(start+unit*i)+(ref>=0?' · '+Math.round((i-ref)*unit/60)+' min vs outdoor':''))).join(''):'';
 const changed=shifts?row('Last window change · '+c.date(shifts.at),esc(shifts.reasons.join(' · ')))+row('Earlier → revised',(shifts.prior.map(t=>c.date(t,false)).join('–')||'no window')+' → '+(shifts.next.map(t=>c.date(t,false)).join('–')||'no window')):'';
 return section18(indoor?'Room timing · 24 h':'Wind and particles',`<div class="bar12"><small>${c.date(start)}</small><small>${c.date(end)}</small></div>
 ${!indoor&&last?band('Original',last.start,last.end):''}${!indoor&&latest?band('Revised',latest[1],latest[2]):''}
 ${!indoor&&h.earliest&&live17(c)?band('Conditional',h.earliest.start,h.earliest.end):''}${bars}
 <small>PM2.5 · 0–${c.fmt(max)} µg/m³ · last sample per bin. Hatching means no sample. ${indoor?'First adjacent 30-minute increase of 5 µg/m³ or more. Missing bins break comparisons.':'Windows are surface wind scenarios.'} Timing alone cannot identify the source.</small>${indoor?timings:changed}`)
}
function forecast19(c){
 const d=c.d,review=d.brief18?.review,score=d.pulse?.score;
 const rows=(d.pulse?.windows||[]).map(w=>{
  const tests=d.review19?.support?.[w.point];
  return tests?`<details><summary>${esc(w.source)} · ${c.distance(w.km)} · ${tests[0][0]} supported hourly bins</summary>
  ${tests.map(([n,why],i)=>row(['Original','−10°','+10°','−10% speed','+10% speed'][i],n+' h bins · '+esc(why))).join('')}</details>`:''
 }).join('');
 const pairs20=d.comparison20?.pairs||[],n=pairs20.length;
 const eligible=score?.n||0;
 return chart19(c)+section18('Wind sensitivity · '+esc(d.name),`${live17(c)?rows||'No supported comparison':'Waiting for a current update'}<p>First interruption from now · each bin represents part or all of one hour. Scenarios do not measure probability.</p>
 ${row('Qualifying windows',eligible+' · '+(score?.excluded||0)+' excluded for fewer than two samples')}
 ${row('Equal-duration pairs',String(n))}${row('Paired difference in rise frequency',n>=5?(100*pairs20.reduce((s,r)=>s+Number(r[4])-Number(r[6]),0)/n).toFixed(1)+' percentage points':'Need five complete pairs')}
 <small>Excludes gaps, misaligned baselines and partial coverage. Intervals have equal duration and UTC start time. A rise cannot verify smoke.</small>`)
}
// Property briefing · all values come from this HA session.
function status18(c){
 const d=c.d,pol=d.brief18?.policy,off=d.delivery==='Off'||pol?.mode==='monitor'||pol?.targets===0;
 const alarms=d.alarms.filter(id=>{const s=c.h.states[id];return s?.state==='on'&&!s.attributes?.restored});
 const alarm=alarms.length?`<strong role="alert">▲ ${alarms.every(id=>alarm181(c,id))?'Last known alarm':'Detector alarm'} · ${alarms.map(x=>esc(c.h.states[x].attributes?.friendly_name||x)+(alarm181(c,x)?' · last report '+c.date(Date.parse(c.h.states[x].last_reported||c.h.states[x].last_updated)/1000):'')).join(' · ')}</strong>`:'';
 return `<div class="band18 ${alarm?'urgent18':''}">${alarm}<span>${off?'Monitor only · phone alerts off':'Phone policy · '+esc(d.delivery)}${c.view==='alerts'?' · Dry run only':''}</span><span>${esc(d.country)} · ${c.distance(d.radius)} · ${c.cursor?(c.online?'REPLAY · household stays live':'REPLAY · Disconnected · last reports'):c.online?'Live view':'Disconnected'}</span></div>`
}
function history18(c){
 const d=c.d,h=d.brief18||{},id=key11(c,'visit18');
 c.arrivals18??=new Map();
 if(!c.arrivals18.has(id))c.arrivals18.set(id,Number(memory11(c,'visit18'))||0);
 const t=c.arrivals18.get(id);
 if(c.online&&d.updated&&id+c.now!==c.visitTick18){memory11(c,'visit18',c.now);c.visitTick18=id+c.now}
 const events=[...(h.changes||[]),...(h.agencies||[]).map(([at,k,,date,status,out,missing])=>[at,missing?'Missing update':out?'Published resolution':'Agency revision',k+' · '+status])];
 for(const p of d.points)if(p.received)events.push([p.received,p.corrected?'Correction':p.t<t?'Late observation':'New observation',p.source+' · observed '+c.date(p.t)]);
 const changes=events.filter(a=>a[0]>t&&a[0]<=c.now).sort((a,b)=>b[0]-a[0]);
 const ok=!!d.pulse&&live17(c),pulse=d.pulse;
 const heat=ok&&pulse?.nearest!=null,wind=ok&&h.earliest&&!pulse.gaps.includes('Wind')&&!pulse.gaps.includes('Satellite coverage');
 const agency=ok&&d.reports.find(r=>!r.missing&&!r.out&&(!r.expires||r.expires>c.now)&&current8(d.health[r.agency],c.online,c.now));
 const alarm=[...d.alarms].sort((a,b)=>Number(!!alarm181(c,a))-Number(!!alarm181(c,b))).find(x=>c.h.states[x]?.state==='on'&&!c.h.states[x]?.attributes?.restored);
 const [headline,detail,view]=alarm?(alarm181(c,alarm)?['Last known alarm','Check detector and connection · last report','house']:['Detector alarm','Check the live household readings','house']):!ok?['Waiting for current data','Review sources and last reports','system']:agency?['Agency update',agency.agency+' · '+agency.status+' · location and status from the reporting authority','incidents']:wind?['Wind aligns with heat','Conditional only · smoke has not been verified','air']:heat?['Satellite heat · '+c.distance(pulse.nearest),'A heat signal cannot confirm fire','map']:pulse.gaps.includes('Satellite coverage')||!['MODIS','NOAA-20','NOAA-21'].every(k=>current8(d.health[k],c.online,c.now)&&!d.health[k]?.error)?['Satellite coverage incomplete','Check feed status · heat may be missing','system']:['No recent heat match · 6 h','Satellite passes can miss fires','system'];
 const stamp=alarm?Date.parse(c.h.states[alarm].last_reported||c.h.states[alarm].last_updated)/1000:agency?agency.date||agency.seen:ok?pulse.at:d.updated;
 return `<section class="brief18"><div><small>${esc(d.name)} / ${stamp?c.date(stamp):'Starting'}</small>
 <h2>${esc(headline)}</h2><div>${esc(detail)}${pulse?.gaps.length?' · Gaps in '+esc(pulse.gaps.join(', ')):''}</div></div>
 <button data-route18="${view}">Review evidence ↗</button></section>${signal19(c)}
 <details class="review18" id="visit18"><summary>${t?changes.length+' retained changes since '+c.date(t):'First visit · retained activity'}</summary>${changes.slice(0,12).map(([at,k,v])=>row(c.date(at)+' · '+esc(k),esc(v))).join('')||'No recorded changes'}<small>Last twelve shown. Counts depend on retained history and available receipt times.</small></details>`
}
function section18(title,body){
 return `<section class="review18"><h2>${title}</h2>${body}</section>`
}
function wind18(c){
 const h=c.d.brief18||{},nearest=h.nearest||c.d.lens?.arrival,early=h.earliest||c.d.pulse?.windows[0],s=c.d.pulse?.score;
 const models=[nearest,early],span=Math.max(3600,...models.map(a=>a?a.end-c.now:0));
 const live=live17(c)&&c.d.lens?.full&&current8(c.d.health.Weather,c.online,c.now)&&!c.d.health.Weather?.error;
 const body=models.map((a,i)=>{
  if(!live||!a||a.end<c.now)return row(i?'Earliest':'Nearest',!live?'Coverage gap or forecasts off':'No supported path');
  const left=Math.max(0,(a.start-c.now)*100/span),right=Math.min(100,(a.end-c.now)*100/span);
  const tests=h.sensitivity?.[i];
  return `<article><div class="bar12"><b>${i?'Earliest · outdoor check':'Nearest · arrival trigger'}</b><button data-path18="${i}">${esc(a.source)} · ${c.distance(a.km)} ${compass(a.deg)} ↗</button></div>
  Group ${esc(a.origin||'unknown')} · ${Math.max(0,Math.floor((c.now-a.at)/60))} min ago · ${c.date(a.start)} – ${c.date(a.end)}
  <div class="axis18"><i style="left:${left}%;width:${Math.max(0,right-left)}%"></i></div>
  <small>${tests?tests.map((at,j)=>['−10°','+10°','−10% speed','+10% speed'][j]+' '+(at?c.date(at,false):'path lost')).join(' · '):'Sensitivity unavailable'}</small></article>`
 }).join('');
 const cases=h.review?.cases||[],ctrl=h.review?.controls;
 return section18('Wind comparison',`<div class="bar12"><small>Now</small><small>${c.date(c.now+span)}</small></div>${body}
 <small>Shared time scale · conditional wind only. A path can fail on a turn, low speed or missing forecast. No smoke source established.</small>
 <details id="audit18"><summary>Original forecasts and revisions</summary>${cases.map(a=>`<article><b>${esc(a.origin)} · issued ${c.date(a.issued)}</b>
 ${row('Original',c.date(a.start)+' – '+c.date(a.end))}${a.revisions.map(([t,x,y,pt])=>row(c.date(t)+' · '+esc(pt),c.date(x)+' – '+c.date(y))).join('')}
 ${row('Observed',esc(a.result||'Pending'))}</article>`).join('')||'Awaiting outdoor observations'}
 <p>${s?.higher||0} rises · ${(s?.n||0)-(s?.higher||0)} without a rise · ${s?.excluded||0} excluded. ${ctrl?.[1]?ctrl[0]+' / '+ctrl[1]+' non-aligned hours had a rise':'No comparable non-aligned hours'}. Same UTC hour and starting outdoor PM2.5 within 5 µg/m³. Window durations can differ.</p></details>`)
}
function coverage18(c){
 const d=c.d,agents=d.agency_sources||[];
 return section18('Coverage · '+esc(d.country||'Unknown'),`<b>NASA · ${esc(d.region.replaceAll('_',' '))}</b><p>${agents.length?'Configured incident feeds · '+agents.map(esc).join(', '):'No configured regional incident authority'}</p>
 <small>Regional agency adapters · US, Canada including BC, and parts of Australia (SA, NSW, QLD). Availability depends on property, settings and provider status.</small>
 ${Object.entries(d.health).map(([k,v])=>row(esc(k),!c.online?'Offline':v.error?'Failed':current8(v,true,c.now)?'Current':'Delayed')).join('')}`)
}
function home18(c){
 const d=c.d,h=d.brief18||{},rows=d.focus?.equipment||[];
 const detectors=d.alarms.map((id,i)=>{
   const a=h.detectors?.[i],s=c.h.states[id];
   return row(esc(s?.attributes?.friendly_name||id),esc(a?.kind||s?.attributes?.device_class||'alarm')+' · '+(!c.online?'offline':esc(a?.status||rows[i]?.status||'starting'))+' · '+(a?.at?c.date(a.at):'No report'))
 }).join('');
 const channels=(h.channels||[]).map(([k,key,u,q,n,gap,dt])=>row(esc(k+' · '+key),esc([u||'unit unknown',q,n+' distinct reports',gap+' / 168 h without samples',dt?Math.round(dt)+' s median interval':'cadence pending'].join(' · ')))).join('');
 return section18('Alarm readiness',detectors+rows.filter(a=>a.kind==='battery').map(a=>row(esc(a.name),a.value==null?'Unavailable':a.value+'%')).join('')+row('Maintenance',esc(h.maintenance||'No date recorded'))+'<small>Detector states stay separate from air measurements. A recovered device needs a fresh report.</small>')+
 section18('Air monitor · commissioning',channels||'No channels assigned. Map only supported HA readings with compatible units.')+
 section18('Room and purifier comparisons',`${(h.pairs||[]).map(([i,j,a,b,n,m,k,v,range])=>row('Rooms '+(i+1)+' vs '+(j+1),`${a??'—'} / ${b??'—'} µg/m³ (${n} / ${m} samples) · ${k} paired recoveries · ${v==null?'insufficient':v+' min median difference ('+range.join(' to ')+')'}`)).join('')}
 <small>Seven-day medians use 12 or more samples, without occupancy assumptions. Rises within 15 min are paired. Three complete pairs required. Gaps over 30 min break recovery.</small>
 ${(h.matched||[]).map(([f,r,v,b,o,n,gaps,speed,rate])=>row('Fan '+(f+1)+' · '+v+'% · room '+(r+1),`${n} runs · start ${b}–&lt;${b+10}, outdoor ${o}–&lt;${o+10} µg/m³ · ${gaps} energy gaps · ${speed??'—'} %/h · ${rate??'—'} %/Wh`)).join('')||'<p>No comparable runs yet.</p>'}
 <small>Median reduction rates require three matched runs per measure. Ventilation, placement and other conditions can change results.</small>`)
}

function grid18(c){
 const d=c.d,day=Math.floor((c.cursor||c.now)/86400),bins=new Map();
 // A fire pixel is positive sampling evidence. No pixel never proves observation.
 for(const p of d.points){
   const age=day-Math.floor(p.t/86400);
   if(age<0||age>6||p.t>(c.cursor||c.now))continue;
   const x=Math.floor(5.5+5.5*p.km*Math.sin(p.deg*Math.PI/180)/d.radius),y=Math.floor(5.5-5.5*p.km*Math.cos(p.deg*Math.PI/180)/d.radius);
   if(p.km>d.radius||p.km<0)continue;
   const index=Math.min(10,Math.max(0,x))+11*Math.min(10,Math.max(0,y)),slot=p.source+':'+Math.floor((p.t%86400)/1800);
   if(!bins.has(index))bins.set(index,new Map());
   const bin=bins.get(index);if(!bin.has(slot))bin.set(slot,new Map());
   const times=bin.get(slot);times.set(age,(times.get(age)||0)+1)
 }
 const cells=Array.from({length:121},(_,i)=>{
  let n=0,m=0,s=0,total=0;
  for(const stamps of bins.get(i)?.values()||[]){
   total+=[...stamps.values()].reduce((x,y)=>x+y,0);
   if(!stamps.has(0)||stamps.size<2)continue;
   for(const [age,count] of stamps)if(age){s++;n+=stamps.get(0);m+=count}
  }
  return {n,m,s,total}
 });
 const explain=i=>{const a=cells[i];return 'Cell '+(i+1)+' · '+a.total+' samples · '+(a.s?a.s+' matched pairs · '+a.n+' vs '+a.m+' detections across pairs':'coverage unknown')};
 return `<details class="review18" id="grid18"><summary>Matched acquisition cells · last seven UTC days</summary><div class="pairs18">
 <div class="cells18">${cells.map((a,i)=>`<button class="${!a.s?'gap18':a.n>a.m?'rise18':'matched18'}" data-cell18="${i}" aria-label="${explain(i)}">${i===60?'⌂':a.s?a.n-a.m:'·'}</button>`).join('')}</div>
 <div><b id="explain18">${explain(c.cell18??60)}</b><p>North up · centre is the selected property. Each cell spans ${c.distance(d.radius*2/11)}. Compare the selected day with earlier days only where both have a detection from the same satellite in the same 30-minute UTC slot.</p><small>Hatching means no comparable sample. Detections cannot measure overpass coverage or absence of fire. Repeated pairs can include the same sample.</small></div></div></details>`
}
function agency18(c){
 const changes=(c.d.agencyLog181||c.d.brief18?.agencies||[]).filter(a=>a[0]<=(c.cursor||c.now));
 return section18('Agency record · revision history',changes.slice().reverse().map(([at,k,id,date,status,out,missing,published,matches,level])=>`<article><b>${esc(k)} · ${esc(id)}</b>
 ${row('HA received',c.date(at))}${row('Source update',date?c.date(date):'Unknown')}
 ${row(missing?'Missing · no new resolution':out?'Resolution published by '+esc(k):'Reported status',esc(status||'Unknown'))}
 ${row('Published level',esc(level||'Unknown'))}${row('Nearby satellite groups',matches.map(esc).join(', ')||'No retained association')}</article>`).join('')||'No retained agency revisions. Missing reports cannot establish resolution.')
}
function portfolio18(c){
 const groups=new Map();
 for(const entity of c.all){
  const d=entity.attributes.fwg,p=d.brief18?.policy;
  for(const r of d.reports){
    const key=r.agency+' · '+r.id;
    if(!groups.has(key))groups.set(key,[]);
    const watch=d.watch?.[r.id];
    groups.get(key).push(row(esc(d.name)+' · '+c.distance(r.km),[r.missing?'Missing':esc(r.status),p?'Quiet '+p.quiet.join('–'):'Policy unknown',esc(d.delivery),watch?.ack?'Acknowledged':'No acknowledgement shown'].join(' · ')))
  }
 }
 return section18('Agency records across properties',Array.from(groups,([key,list])=>`<article><b>${esc(key)}</b>${list.join('')}</article>`).join('')||'No agency records to combine. Each property keeps its own policy.')
}
function report18(c,health=false){
 const d=c.d,feeds=Object.values(d.health),sum=k=>feeds.reduce((a,v)=>a+(+v[k]||0),0),t=c.cursor||c.now;
 if(health)return {version:'2.0.0',feeds:feeds.length,requests:sum('requests'),retries:sum('retries'),failed:feeds.filter(x=>x.error).length,storageBytes:d.growth18?.[0]??null,growthBytes:d.growth18?.[1]??null,gaps:d.pulse?.gaps||[],saveFailures:d.save_failures||0};
 const f=frame17(c,t);
 return {asOf:new Date(t*1000).toISOString(),basis:c.known12?'received':'observed',heat:f.observations,wind:f.windFrom,indoor:f.indoor,outdoor:f.outdoor,decisions:f.decisions.length,events:timeline11(c).filter(a=>a[0]<=t).slice(0,100).map(a=>[a[0],a[2]]),bookmarks:marks17(c).filter(a=>a[0]<=t).map(a=>a[0])}
}
function preview18(c,health=false){
 const data=report18(c,health);
 return `<details class="review18" id="redacted18"><summary>${health?'Local diagnostics · '+data.requests+' requests · '+data.retries+' retries':'Redacted replay report'} · preview</summary>
 <pre>${esc(JSON.stringify(data,null,2))}</pre><button id="export18">Save redacted JSON</button>
 <small>No names, coordinates, notes or entity IDs. ${health?'Counts cover active shared request caches. Size is estimated from hourly storage snapshots.':'Times and measured values are included.'}</small></details>`
}
function sessions18(c){
 if(!c.editable)return [];
 const rows=memory11(c,'sessions');
 if(!Array.isArray(rows))return [];
 const keep=rows.filter(m=>m?.expires>c.now&&m.t>=c.now-c.hours*3600&&m.t<=c.now);
 if(keep.length!==rows.length)memory11(c,'sessions',keep);
 return keep
}
function saved18(c){
 if(!c.editable||!c.h.user?.id&&!c.h.demo)return [];
 const items=memory11(c,'pinned18');
 if(!Array.isArray(items))return [];
 const valid=items.filter(a=>Array.isArray(a)&&Number.isFinite(a[0])&&a[1]>c.now&&a[0]>=c.now-c.hours*3600&&a[0]<=c.now).slice(0,12);
 if(valid.length!==items.length)memory11(c,'pinned18',valid);
 return valid
}
function extras18(c){
 const h=c.d.brief18||{},p=h.policy;
 switch(c.view){
 case 'overview':return c.cursor?'':history18(c)+inbox19(c);
 case 'map':return c.scope==='local'?(c.grid18?grid18(c):'<details class="review18" id="grid18"><summary>Matched acquisition cells · last seven UTC days</summary></details>')+(c.followOpen19?trail19(c):'<details class="review18" id="follow19"><summary>Follow a heat group</summary></details>'):'';
 case 'timeline':return `<section class="review18"><div class="bar12"><b>${c.known12?'As received by HA':'By observation time'} · ${c.date(c.cursor||c.now)}</b><button id="basis18">Switch time basis</button></div>
 <small>All times stop at the cursor. Gaps include records without receipt timestamps in known-time mode. Household alarms always stay live.</small>
 ${c.editable?`<div class="bar12"><button id="pin18">Keep this time locally · 7 days</button>${saved18(c).map(([at])=>`<button data-at18="${at}">${c.date(at)}</button>`).join('')}<button id="forget18">Forget saved times</button></div><small>Admin · scoped to this user and place. Session notes stay in memory.</small>`:''}</section>`+clocks19(c)+preview18(c);
 case 'air':return wind18(c)+forecast19(c);
 case 'house':return monitor19(c)+assign20(c,esc)+household19(c)+home18(c);
 case 'incidents':return agency18(c)+directory19(c);
 case 'sites':return portfolio18(c);
 case 'alerts':return trace19(c)+section18('Dry run · no delivery',p?row('Configured targets',p.targets)+row('Quiet hours · local',p.quiet[0]===p.quiet[1]?'Disabled':p.quiet.join('–'))+row('Inner-zone exceptions',p.exceptions)+row('Mode',esc(p.mode))+`<p>${c.d.delivery==='Off'?'Expected phone volume · 0':c.result9?c.result9.filter(r=>r.reason==='Would advise').length+' eligible events in retained history':'Choose Estimate volume to replay retained decisions.'}</p>`:'Use the local rehearsal below.');
 case 'system':return (c.d.repaired_history?.length?section18('History recovery','Invalid sections isolated · '+esc(c.d.repaired_history.join(', '))):'')+coverage18(c)+directory19(c)+preview18(c,true)
 }
 return ''
}
function bind18(c,root){
 const click=(id,fn)=>{const b=root.getElementById(id);if(b)b.onclick=fn};
 for(const b of root.querySelectorAll('[data-route18]'))b.onclick=()=>c.action('view-'+b.dataset.route18);
 for(const b of root.querySelectorAll('[data-path18]'))b.onclick=()=>{
   const h=c.d.brief18,w=+b.dataset.path18?h?.earliest||c.d.pulse.windows[0]:h?.nearest||c.d.lens.arrival;
   const p=c.d.points.find(p=>p.id===w.point)||c.d.points.find(p=>p.group===w.origin);
   if(!p){c.problem='Source is outside retained map history';return c.draw()}
   c.scope='local';c.heat=true;c.action('view-map');c.chosen=p.id;c.center=p;c.zoom=2;c.draw();
   requestAnimationFrame(()=>root.querySelector('.map')?.scrollIntoView({block:'center'}))
 };
 // Mouse and keyboard activation populate the panel in the same event.
 for(const [id,flag] of [['grid18','grid18'],['follow19','followOpen19']]){
   const panel=root.getElementById(id);
   if(!panel||c.view!=='map'||c[flag])continue;
   panel.querySelector('summary').onclick=e=>{
     e.preventDefault();
     panel.open=true;c[flag]=true;c.draw();
     root.getElementById(id)?.querySelector('summary')?.focus({preventScroll:true})
   };
 }
 for(const b of root.querySelectorAll('[data-cell18]'))b.onclick=()=>{c.cell18=+b.dataset.cell18;root.getElementById('explain18').textContent=b.getAttribute('aria-label')};
 click('basis18',()=>{c.stop();c.known12=!c.known12;c.draw()});
 click('pin18',()=>{if(!c.editable)return;const t=c.cursor||c.now;memory11(c,'pinned18',[[t,c.now+604800],...saved18(c).filter(a=>a[0]!==t)].slice(0,12));c.draw()});
 click('forget18',()=>{memory11(c,'pinned18',[]);c.draw()});
 for(const b of root.querySelectorAll('[data-at18]'))b.onclick=()=>{if(saved18(c).some(a=>a[0]===+b.dataset.at18)){c.stop();c.seek(+b.dataset.at18)}};
 click('export18',()=>export15('global-review.json',report18(c,c.view==='system')));
}

function alarm181(c,id){
 const s=c.h.states[id],at=Date.parse(s?.last_reported||s?.last_updated)/1000;
 const status=c.d.brief18?.detectors?.[c.d.alarms.indexOf(id)]?.status;
 return !c.online||!(at>=c.now-86400&&at<=c.now+60)||status&&!['current','restored'].includes(status);
}
function editions181(p){
 return [...(p.editions||[]),p.before,p].filter(Boolean);
}
function agency181(d,a,t,known){
 const history=(a.history||[]).filter(r=>r[0]<=t);
 const rows=(d.agencyLog181||d.brief18?.agencies||[]).filter(r=>r[1]===a.agency&&r[2]===a.id);
 const at=r=>known||r[6]?r[0]:r[3]||r[0];
 const row=rows.filter(r=>at(r)<=t).at(-1);
 if(row){
  const [seen,,,date,status,out,missing,published,matches,level]=row;
  const old=row!==rows.at(-1)||a.seen>t;
  return {...a,...(old?{rings:[],edge:null,prior:null,boundary:null}:{}),seen,date,status,out,missing,published,matches,level:level??history.at(-1)?.[2]??'',history}
 }
 if(rows.length&&known&&rows[0][0]>t&&!history.length)return null;
 if(history.length&&a.seen>t){
  const [seen,status,level]=history.at(-1);
  const same=history.length===a.history.length&&(!a.date||a.date<=t)&&!a.missing;
  return {...a,history,seen,status,level,out:same&&a.out,missing:false,date:same?a.date:null,prior:null,rings:[],boundary:null,published:null,edge:null,matches:[]}
 }
 return (known?a.seen:a.date||a.seen)<=t?{...a,history}:null;
}
function snapshot18(d,t,known){
 const points=d.points.map(p=>known&&p.received>t?editions181(p).filter(x=>x.received<=t).at(-1):p).filter(p=>p&&p.t<=t&&(!known||p.received<=t));
 const archive=(d.archive||[]).filter(x=>x.t<=t&&(!known||x.received<=t));
 const measurements=Object.fromEntries(Object.entries(d.measurements||{}).map(([k,v])=>[k,v.filter(([a])=>a<=t&&(!known||d.receipts18?.[k]?.[a]<=t))]));
 return {...d,points,archive,measurements,decisions:(d.decisions||[]).filter(x=>x.t<=t),reports:d.reports.map(a=>agency181(d,a,t,known)).filter(Boolean)};
}
const css18=`.band18,.brief18,.review18{margin:0 16px 12px;min-width:0;max-width:100%;overflow-wrap:anywhere;color:var(--ink)}
.band18,.brief18{display:flex;align-items:center;gap:12px;justify-content:space-between;flex-wrap:wrap}
.band18{padding:8px 12px;font-size:12px;font-weight:600;background:var(--sub);border-radius:10px;border-inline-start:3px solid var(--accent)}
.band18.urgent18{border:2px solid var(--error-color,#c92b37);background:color-mix(in srgb,var(--error-color,#c92b37) 14%,transparent);font-size:16px}
.urgent18 strong{flex-basis:100%}
.brief18,.review18{border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,16px);padding:clamp(12px,2cqw,26px)}
.brief18{position:relative;isolation:isolate;overflow:hidden;background:linear-gradient(108deg,color-mix(in srgb,var(--accent) 13%,transparent),var(--sub))}
.brief18:before{content:"";position:absolute;inset:0;z-index:-1;background:repeating-radial-gradient(ellipse 130px 95px at 86% 170%,transparent 0 24px,color-mix(in srgb,var(--accent) 20%,transparent) 25px 26px);mask-image:linear-gradient(90deg,transparent 40%,black)}
.brief18 small{font-size:11px;text-transform:uppercase;letter-spacing:.12em;font-weight:750}
.brief18 h2{font-size:clamp(21px,3.1cqw,39px);line-height:1.14;letter-spacing:-.035em;margin:8px 0}
.brief18 button{border-color:var(--accent);font-weight:bold;padding:12px 18px;background:var(--ha-card-background,var(--card-background-color,#fff))}
.review18 h2{font-size:19px;margin:0 0 12px}
.review18 summary{font-weight:650;cursor:pointer}
.review18 pre{white-space:pre-wrap;overflow:auto;max-height:20em}
.review18 article{padding:14px;margin:10px 0;border:1px solid var(--hair);border-radius:12px;background:var(--sub)}
.review18 .row,.review18 .bar12{flex-wrap:wrap}
.axis18{height:11px;background:var(--sub);border-radius:6px;position:relative;margin:10px 0}
.axis18 i{background:var(--accent);position:absolute;height:100%;border-radius:inherit}
.review18 article+article .axis18 i{background:var(--warning-color,#d37a23)}
.pairs18{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:16px;padding:12px 0}
.cells18{display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:2px}
.cells18 button{min-width:0;min-height:0;padding:0;aspect-ratio:1;border-radius:4px;font-size:11px}
.gap18{background:repeating-linear-gradient(135deg,var(--sub) 0 3px,var(--hair) 3px 5px)}
.rise18{background:color-mix(in srgb,var(--warning-color,#d37a23) 27%,transparent)}
.matched18{background:color-mix(in srgb,var(--accent) 19%,transparent)}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
@container(max-width:680px){.brief18,.review18,.band18{margin:0 8px 10px}.pairs18{grid-template-columns:minmax(0,1fr)}.brief18 button{width:100%}.review18 button{white-space:normal;overflow-wrap:anywhere}.review18 .row>*{max-width:100%;white-space:normal}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}`;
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
 <defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="var(--accent)" stop-opacity=".4"/><stop offset="1" stop-color="var(--accent)" stop-opacity=".03"/></linearGradient></defs>
 <path d="M0 54 L${path} L275 54Z" fill="url(#fill)"/><polyline points="${path}" fill="none" stroke="var(--aqua)" stroke-width="2.7" stroke-linejoin="round"/></svg>`;
}
const pages=['overview','map','incidents','air','house','timeline','sites','alerts','system'];
const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15','M2 8h11a3 3 0 1 0-3-3 M2 12h17a3 3 0 1 1-3 3 M2 16h6a3 3 0 1 1-3 3','M3 12a9 9 0 1 0 3-6L3 9 M3 4v5h5 M12 7v5l4 2','M4 7h16 M4 12h16 M4 17h16 M7 5v4 M15 10v4 M10 15v4'];
const agencyLinks={CA:'https://cwfis.cfs.nrcan.gc.ca/en/',SA:'https://www.cfs.sa.gov.au/incidents',QLD:'https://www.data.qld.gov.au/dataset/queensland-fire-and-rescue-current-bushfire-incidents',NSW:'https://www.rfs.nsw.gov.au/fire-information/fires-near-me',BC:'https://wildfiresituation.nrs.gov.bc.ca/map',US:'https://www.nifc.gov/fire-information/maps'};
// Keep visit times local to this browser and user. Do not persist location data.
// Place-level command view. All labels derived from provider data are escaped.
function commandView(c,weather,aligned){
 const d=c.d,alert=d.alarms?.some(k=>c.h.states[k]?.state==='on'&&!c.h.states[k]?.attributes?.restored);
 const reports=(d.reports||[]).filter(r=>!r.missing&&!r.out&&(!r.expires||r.expires>c.now)&&c.usable(r.agency));
 const edge=r=>r.edge!=null&&(!r.boundary||c.usable(r.boundary))?r.edge:null;
 const distance=r=>Math.min(r.km,edge(r)??Infinity);
 const first=reports.sort((a,b)=>distance(a)-distance(b))[0];
 const warning=(c.usable('WA')&&d.wa?.some(x=>!x.expires||x.expires>c.now))||(c.usable('NWS')&&d.warnings?.some(x=>x.expires>c.now));
 const high=observed(c,'outdoor')!=null&&observed(c,'outdoor')>=(d.threshold??35);
 if(!c.online||c.settings.adaptive===false||!(alert||first||warning||aligned&&high))return '';
 const target=alert?'house':warning?'incidents':first?'incidents':'air';
 const label=alert?'Household detector':warning?'Regional warning':first?'Agency report · '+esc(first.agency):'Wind and particles';
 const heading=alert?'Alarm state reported':warning?'Review the latest bulletin':first?esc(first.name):'Signals coincide';
 const sub=alert?'Check the detector report':warning?'See the issuing authority':first?esc(first.status)+' · '+(first.agency==='CA'&&first.date?new Date(first.date*1000).toISOString().slice(0,10):c.date(first.date||first.seen)):'Particle source remains unknown';
 const km=first?distance(first):null;
 const bearing=first?.deg??weather?.wind_direction_10m??0;
 const bands=d.zones||[];
 const band=first?bands.find(z=>km<=z.limit):null;
 c.priority=first?.id;
 return `<section class="ops7 ${alert?'alarm7':''}">
 <div class="opLead"><div class="eyebrow"><i></i>${label}</div><h2>${heading}</h2><span>${sub}</span></div>
 <div class="opScope" aria-hidden="true"><svg viewBox="0 0 120 120">
 ${[16,32,47,55].map(n=>`<circle cx="60" cy="60" r="${n}" fill="none" stroke="currentColor" opacity=".36"/>`).join('')}
 <path d="M60 3v114 M3 60h114" stroke="currentColor" opacity=".5" stroke-dasharray="2 3"/>
 <g transform="rotate(${Number(bearing)} 60 60)"><path d="M60 60 L37 11 Q60 1 83 11Z" fill="currentColor" opacity=".17"/><path d="M60 60V10" stroke="currentColor"/><circle cx="60" cy="22" r="6" fill="var(--warning-color,#ec8433)" stroke="var(--ink)" stroke-width="1.5"/></g>
 <circle cx="60" cy="60" r="4" fill="currentColor"/></svg></div>
 <div class="opMetric"><div class="eyebrow">${first?(edge(first)!=null&&edge(first)<=first.km?'Mapped edge':'Report point'):'Current evidence'}</div>
 <strong>${first?c.distance(km):high?'PM2.5 elevated':'Review'}</strong><small>${band?esc(band.name)+' zone · ':''}${first?'Point '+compass(first.deg):'No agency distance'}</small></div>
 <div class="opActions">${button('jump-'+target,'Review ↗','Review priority evidence')}${first?button('priority-map','Locate','Focus nearest report'):''}</div></section>`
}
function zoneDeck(c){
 const d=c.d;
 const zones=d.zones||[];
 const partial=d.reports_limited||d.boundary_gap||d.agency_sources?.some(k=>!c.usable(k));
 return `<section class="matrix zoneDeck"><div class="row"><b class="eyebrow">Monitoring zones</b>
 <small>Agency reports by nearest available point or edge · ${partial?'⚠ Partial coverage · counts incomplete':'within radius'}</small></div>
 <div class="zones7">${zones.map((z,i)=>button('zone-'+i,`<span>${esc(z.name)}</span><strong>${i?c.distance(zones[i-1].limit)+' – ':''}${c.distance(z.limit)}</strong><small>${Object.keys(agencyLinks).some(k=>c.usable(k))?(partial&&!d.zone_counts?.[i]?'—':d.zone_counts?.[i]??'—'):'—'} reports · ${z.notify?'advisory selected':'display only'}</small>`, 'Toggle '+esc(z.name)+' zone',c.zonesOn[i])).join('')}</div>
 <div class="marks">${button('places7','Other places','Toggle saved places',c.otherPlaces)}${d.inpe?button('goes7','INPE · previous day','Toggle historical GOES-19',c.goes):''}</div>
 ${d.inpe?`<p>INPE · GOES-19 · previous UTC day · ${c.usable('INPE')?d.inpe.count+' thermal observations, up to 80 on map':'unavailable'}. Violet squares are historical, excluded from FIRMS counts and alerts.</p>`:''}</section>`
}
function evidenceRail(c,r){
 const d=c.d,series=seriesFor(c,r.id),groups=new Set(r.matches||[]);
 const entries=[...(r.history||[]).map(([t,s,l])=>[t,'Agency',s+' · '+l]),
 ...series.filter((s,i)=>!i||s.published!==series[i-1].published||s.edge!==series[i-1].edge).map(s=>[s.t,'Outline',s.edge!=null?c.distance(s.edge)+' · '+(s.published?'issued '+c.date(s.published):'publication unknown'):'No distance']),
 ...d.points.filter(p=>groups.has(p.group)).slice(0,12).map(p=>[p.t,'Heat',p.source+' · '+c.distance(p.km)]),
 ...(d.measurements?.outdoor||[]).filter(([t,v],i,a)=>v>=(d.threshold??35)&&(!i||a[i-1][1]<(d.threshold??35))).slice(-6).map(([t,v])=>[t,'Place PM2.5',particle(c,v)])].sort((a,b)=>b[0]-a[0]);
 return `<details id="rail7" class="rail7"><summary>Evidence timeline · ${entries.length} records</summary><small>Local receipt for reports and outlines. Place observations have no verified link to this incident.</small>
 <div>${entries.slice(0,60).map(([t,k,v])=>`<div><time>${c.date(t)}</time><b>${esc(k)}</b><span>${esc(v)}</span></div>`).join('')}</div></details>`
}
function activityDeck(c){
 const d=c.d,a=d.analysis;
 if(!a)return '';
 const power=v=>v==null?'—':c.fmt(v)+' MW';
 const max=Math.max(1,...a.rows.flatMap(r=>[r.previous.count,r.recent.count]));
 return `<section class="matrix"><div class="row"><b class="eyebrow">Satellite activity · consecutive six-hour windows</b>
 <small>Through ${c.date(a.end)} · ${a.covered?'feeds recorded':'limited coverage'}</small></div>
 <div class="zones7">${a.rows.map(r=>{
 const x=r.previous,y=r.recent;
 const compare=a.covered&&x.passes&&y.passes&&c.usable(r.name);
 return `<div><b>${esc(r.name)}</b><strong>${x.count} → ${y.count}</strong>
 <div class="meter7"><i style="width:${x.count/max*100}%"></i><i style="width:${y.count/max*100}%"></i></div>
 <small>${compare?x.count===y.count?'Equal counts':x.count<y.count?'More detections':'Fewer detections':'Insufficient comparison'} · ${x.passes} / ${y.passes} times</small><span>Peak FRP · ${power(x.peak)} → ${power(y.peak)}</span></div>`
 }).join('')}</div>
 <small>FRP is measured radiative power. Observation times and cloud cover can change counts. Neither trend establishes fire growth or extinction.</small></section>`
}
function airReport(c,air,weather){
 const d=c.d,performance=d.coincidence,station=d.public_station;
 const available=station&&c.usable('OpenAQ')&&c.usable('Station')&&c.now>=station.t&&c.now-station.t<=7200;
 const groups=weather?c.points.filter(p=>d.candidates?.includes(p.id)&&c.now-p.t<=21600):[];
 const trend=k=>{const a=d.trends?.[k];return c.online&&a?.delta!=null&&d.room?.some(r=>r.key===k&&r.value!=null&&Date.now()/1000-r.t<=1800)?(a.delta>0?'+':'')+particle(c,a.delta)+' · '+a.n+' samples':'Insufficient pairs'};
 return `<section class="matrix"><div class="row"><b class="eyebrow">Particle investigation</b><span>${observed(c,'outdoor')==null?'Outdoor reading missing':observed(c,'outdoor')>=d.threshold?'Outdoor elevation':'Outdoor reading below threshold'}</span></div>
 <div class="readouts"><div><b>Recent upwind groups</b>
 ${groups.slice(0,4).map(p=>row(esc(p.source)+' · '+c.date(p.t,false),c.distance(p.km)+' '+compass(p.deg))).join('')||'<small>No usable match</small>'}
 <small>Direction only. Household, dust and other particle sources remain possible.</small></div>
 <div>${row('Indoor · hourly change',trend('indoor'))}${row('Outdoor · hourly change',trend('outdoor'))}
 ${row('Modelled dust',particle(c,air?.dust))}${row('Aerosol optical depth',air?.aerosol_optical_depth!=null?Number(air.aerosol_optical_depth).toFixed(3):'—')}</div></div>
 ${performance?row('Earlier wind windows · outdoor rises ≥10 µg/m³',performance.rises+' / '+performance.paired+' paired · '+performance.eligible+' eligible'):''}
 <small>First saved alignment at least one hour ahead. Compares adjacent hourly means with two or more samples each. Coincidence does not identify smoke.</small>
 ${d.health.OpenAQ?(available?`<p>OpenAQ · ${esc(station.name)} · ${c.distance(station.km)} · ${particle(c,station.value)} · ${c.date(station.t)}</p><small>${esc(station.owner)} · ${esc(station.provider)} · ${esc(station.license)} · <a href="https://explore.openaq.org/locations/${Number(station.id)}" target="_blank" rel="noopener">Station ↗</a></small>`:'<p>OpenAQ station unavailable or stale</p>'):''}
 </section>`
}
function credits7(c){
 const d=c.d;
 if(!['CA','SA','INPE'].some(k=>d.health[k]))return '';
 return `<div class="strip credit7">${d.health.CA?'<small>Canadian Forest Service · Canadian Wildland Fire Information System (CWFIS), Natural Resources Canada, Canadian Forest Service, Northern Forestry Centre, Edmonton, Alberta. <a href="https://cwfis.cfs.nrcan.gc.ca/">CWFIS</a> · Open Government Licence – Canada. Status dates have day precision.</small>':''}
 ${d.health.SA?`<small>The Government of South Australia, SA Emergency Services Fire Incident Information, sourced on ${c.date(d.health.SA.at)}, <a href="https://data.eso.sa.gov.au/feeds/prod/cap-au.xml">CFS CAP-AU</a> · CC BY 4.0 · filtered vegetation reports.</small>`:''}
 ${d.health.INPE?'<small><a href="https://data.inpe.br/queimadas/dados-abertos/">INPE · Programa Queimadas</a> · GOES-19, previous UTC day only.</small>':''}</div>`
}
function tagCell(c,key){
 const label=c.d.labels?.[key]||'';
 if(!c.editable)return esc(label);
 return `<select aria-label="Classify ${esc(key)}" data-cell="${esc(key)}">${['','Industrial','Agricultural','Controlled burn','Unknown','Recurring','Review','Other'].map(s=>`<option ${s===label?'selected':''} value="${s}">${s||'No label'}</option>`).join('')}</select>`
}

function digest(c){
 const d=c.d,key='fwg-visit-'+(c.h.user?.id||'demo')+'-'+c.idPlace;
 if(c.visit?.key!==key){
  let since=0;
  try{since=Number(localStorage.getItem(key))}catch{}
  c.visit={key,since:since<=c.now?since:0};
 }
 const since=c.visit.since;
 if(c.online&&d.updated&&(!c.visit.saved||c.now-c.visit.saved>60)){
  try{localStorage.setItem(key,String(c.now));c.visit.saved=c.now}catch{}
 }
 const fresh=d.points.filter(p=>p.received>since).length;
 const log=(d.journal||[]).filter(x=>x.t>since&&x.status==='Provider update');
 const count=k=>log.filter(x=>x.kind===k).length;
 const gaps=(d.history_health||[]).filter(x=>x.hour*3600+3600>since&&(x.feeds<3||x.limited)).length;
 const truncated=since&&((d.journal?.length>=40&&d.journal.at(-1).t>since)||since<c.now-(d.retention||7)*86400||d.limited);
 return `<section class="dispatch"><div><span class="eyebrow">${since?'Since your last visit':'Monitoring summary'}</span>
 <strong>${since?c.date(since):esc(d.name)}</strong><small>${!c.online?'Disconnected · retained only':truncated?'Partial history':since?'Retained records · agency cycles':'First visit · local history'}</small></div>
 ${[[since?fresh:c.points.length,since?'New heat':'Heat · 24 h','timeline'],[count('official')+count('revised'),'Agency updates','incidents'],[count('resolved'),'Resolutions','incidents'],[gaps,'Limited hours','system']].map(([n,k,v])=>`<button data-do="summary-${v}-${k.split(' ')[0]}" class="digest"><strong>${n}</strong>${k}</button>`).join('')}</section>`
}
function allWatches(c){
 return `<section class="matrix"><div class="eyebrow">Watched incidents · all places</div>${c.all.map((e,i)=>{
 const d=e.attributes.fwg;
 return Object.entries(d.watch||{}).map(([id,a])=>`<div class="row docket"><div><b>${esc(a.name)}</b><small> · ${esc(d.name)} · ${a.ack?'Acknowledged':'Watching'} · last known ${esc(a.token[0])}</small></div>${button('follow-'+i+'-'+Object.keys(d.watch).indexOf(id),'Review','Review watched incident')}</div>`).join('')
 }).join('')||'<p>No watched reports. Choose Watch on an active incident.</p>'}</section>`
}
function sampleAt(c,key,t){
 return (c.d.measurements?.[key]||[]).filter(([s])=>s<=t&&t-s<=1800&&(!c.known12||c.d.receipts18?.[key]?.[s]<=t)).at(-1)
}
function particle(c,v){return Number.isFinite(v)?c.fmt(v)+' µg/m³':'—'}
function airDesk(c,weather,air,aligned){
 const d=c.d,l=d.duration,s=d.station,v=d.verification,b=v?.latest;
 const station=c.online&&s&&c.now>=s.at&&c.now-s.at<=900?s:null;
 const local=station&&station.speed>=(d.wind_min??5)&&c.points.some(p=>p.km<=100&&c.now-p.t<=21600&&Math.abs((p.deg-station.from+540)%360-180)<=(d.angle??30));
 const measured=observed(c,'outdoor');
 const plus=[aligned,local,air?.pm2_5>=d.threshold,measured!=null&&measured>=d.threshold].filter(Boolean).length;
 return `<section class="matrix"><div class="row"><span class="eyebrow">Possible transport · next six model hours</span><b>${plus} supporting signals</b></div>
 <div class="slots">${Array.from({length:6},(_,i)=>{
 const t=(Math.floor(c.now/3600)+i)*3600,r=weather&&d.arrivals?.find(x=>x.t===t),w=weather&&d.Weather.some(x=>x.t===t);
 return `<div class="${r?'hit':''}"><b>${c.date(t,false)}</b><small>${!w?'Wind gap':r?r.count+' aligned':c.complete?'—':'Partial'}</small></div>`
 }).join('')}</div>
 <small>Hypothetical release now from recent heat within 100 km. Each highlighted hour assumes continuous aligned surface winds. No plume, arrival or fire is confirmed.</small>
 <div class="readouts"><div>${row('Local station · from',station?compass(station.from)+' · '+c.fmt(station.speed*(c.us?.621371:1))+(c.us?' mph':' km/h'):d.station_enabled?'Check sensors':'Off')}
 ${row('Model / local alignment',[weather?aligned:null,station?local:null].map(x=>x==null?'—':x?'Yes':c.complete&&!d.limited?'No':'Partial').join(' / '))}
 ${row('Outdoor model / measured',particle(c,air?.pm2_5)+' / '+particle(c,measured))}
 <small>Signals count wind alignments with heat and outdoor values ≥ ${d.threshold??35} µg/m³. Particle source unknown.</small></div>
 <div>${row('Indoor ≥ '+(l?.threshold??35)+' µg/m³',l?.covered?Math.round(l.above/60)+' min':'—')}
 ${row('Paired intervals · 24 h',l?c.fmt(l.covered/3600)+' h':'—')}
 <small>Both samples must exceed or meet the threshold, with at most 30 minutes between them.</small>
 ${row('Forecast error · mean absolute',particle(c,v?.mae))}
 <small>${b? v.n+' pairs · forecast saved '+c.date(b.saved)+' for '+c.date(b.t)+' · '+particle(c,b.pm)+' vs '+particle(c,b.value)+' measured '+c.date(b.sample):'Waiting for a saved forecast and a later outdoor measurement.'}</small></div></div></section>`
}
function seriesFor(c,id){
 return (c.d.frames||[]).flatMap(f=>f.shapes.filter(r=>r.id===id).map(r=>({...r,t:f.t,limited:f.limited})))
}
function caseDesk(c){
 const d=c.d,r=c.caseId?d.reports?.find(x=>x.id===c.caseId):d.reports?.[0];
 if(!r)return '';
 const series=seriesFor(c,r.id),last=series.at(-1);
 const groups=new Set(r.matches||[]),heat=c.points.filter(p=>groups.has(p.group));
 const current=c.usable(r.agency)&&!r.missing&&(!r.expires||r.expires>c.now);
 const changed=c.openedLink&&r.ref!==c.openedLink;const i=Object.keys(d.watch||{}).indexOf(r.id);
 const edges=series.filter(v=>Number.isFinite(v.edge));
 const nums=edges.map(v=>v.edge);
 return `<section class="matrix case"><div class="row"><span class="eyebrow">Incident workspace · ${esc(r.agency)}</span>
 <select aria-label="Focus incident" class="focusCase">${d.reports.map((x,j)=>`<option value="${j}" ${x.id===r.id?'selected':''}>${esc(x.name)}</option>`).join('')}</select></div>
 <h2>${esc(r.name)}</h2>${changed?'<p class="warn">The linked revision has changed. Review current details in the watchlist.</p>':''}<div class="row"><b>${current?'':'Last known · '}${esc(r.status)} · ${esc(r.level)}</b><small>Agency record · ${c.date(r.date)}</small></div>
 <div class="readouts"><div>${row('Nearby grouped observations',heat.length||'—')}${row('Latest nearby heat',c.date(heat[0]?.t))}
 ${row('Modelled PM2.5 at place',particle(c,c.usable('Air')?d.outlook?.find(x=>x.t<=c.now&&x.t+3600>c.now)?.pm:null))}
 <small>Nearby heat and particles cannot be attributed to this incident.</small></div>
 <div>${row('Last archived edge',last?.edge!=null?c.distance(last.edge):'—')}
 ${row('Boundary publication',c.date(last?.published))}
 ${nums.length>1?spark(nums):''}<small>${edges.length} archived distances · changes can reflect mapping revisions or coverage gaps.</small></div></div>
 ${lifetime10(c,r)}${investigate9(c,r)}${evidenceRail(c,r)}<div class="row">${button('case-map','Locate','View this report on map')}${button('case-replay','Replay history','Replay incident observations')}
 ${!changed&&i>=0&&current&&c.editable&&!d.watch[r.id].ack?button('confirmcase','Acknowledge update','Acknowledge displayed incident update'):''}</div></section>`
}
function routesPreview(c){
 if(!c.sim)return '';
 const alarm=c.sim==='alarm',category=alarm?'alarm':c.sim==='agency'?'official':c.sim==='intelligence'?'intelligence':'advisory';
 return `<div class="routeCards">${(c.d.simulation||[]).map(p=>{
 const data=alarm?p.alarm:p.normal,sound=data.push?.sound;
 return row('Phone '+p.number+(p.history_number?' · Device '+p.history_number:'')+(p.links&&category==='official'?' · review links':''),p.excluded.includes(category)?'Excluded':esc((sound?.name?sound.name+' · critical '+Math.round(sound.volume*100)+'%':sound||'System default')+(data.channel?' · '+data.channel:'')))
 }).join('')||'<small>No phones configured · delivery disabled</small>'}</div>`
}
function diagnostics(c){
 const d=c.d;
 return `<section class="matrix"><div class="row"><span class="eyebrow">Recovery & storage</span>${button('redact','Export diagnostics','Download redacted diagnostics JSON')}</div>
 ${row('Last successful save',c.date(d.saved_at))}${row('Save failures',d.save_failures||0)}${row('Recovered last cycle',esc(d.restored_feeds?.join(', ')||'—'))}
 ${Object.entries(d.failures||{}).map(([name,r])=>row(esc(name)+' · '+r.count+' failed cycles',esc(r.reason)+' · '+c.date(r.t))).join('')}
 <small>Export includes version, aggregate counts, storage status and source availability. No coordinates, names, detector IDs or raw readings.</small></section>`
}
function exportHealth(c){
 const d=c.d,report={version:'2.0.0',saveFailures:d.save_failures||0,storageError:!!d.storage_error,heat:d.retained_count??d.points.length,boundaryFrames:d.frame_count??d.frames?.length??0,providers:Object.values(d.health).length,available:Object.keys(d.health).filter(k=>c.usable(k)).length,connected:c.online,failedCycles:Object.values(d.failures||{}).reduce((n,x)=>n+x.count,0)};
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));link.download='fire-watch-global-diagnostics.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
function playbackDesk(c,t,wind){
 const d=c.d,frames=d.frames||[],r=d.reports?.find(x=>x.id===c.caseId)||d.reports?.[0];
 const range=frames.filter(f=>!f.unsupported&&f.shapes.length);
 const series=r?seriesFor(c,r.id):[];
 const nearest=series.filter(x=>Number.isFinite(x.edge)).sort((a,b)=>a.edge-b.edge)[0];
 const from=c.now-c.hours*3600;
 const peak=(d.measurements?.indoor||[]).slice().sort((a,b)=>b[1]-a[1])[0];
 const first=d.points.filter(p=>!r||r.matches?.includes(p.group)).at(-1);
 const links=[['First heat',first?.t],['Closest edge',nearest?.t],['Indoor peak',peak?.[0]],...(r?.history||[]).slice(-4).map(([stamp,status])=>[status,stamp])].filter(([,s])=>s>=from&&s<=c.now);
 const pick=(side,at)=>`<label>${side}<select aria-label="Snapshot ${side}" data-side="${side}">${range.map(f=>`<option value="${f.t}" ${f.t===at?'selected':''}>${c.date(f.t)}${f.limited?' · partial':''}</option>`).join('')}</select></label>`;
 const a=range.find(f=>f.t===c.before)||range[0],b=range.find(f=>f.t===c.after)||range.at(-1);
 const outline=f=>f?.shapes.find(x=>x.id===r?.id);
 c.pair=c.split&&range.length>1?[a,b]:null;
 const measured=k=>{const x=sampleAt(c,k,t);return x?particle(c,x[1])+' · '+c.date(x[0],false):'Gap'};
 const q=d.history_health?.find(x=>x.hour===Math.floor(t/3600));
 const describe=f=>{const s=outline(f);return !s?'No matching outline':(s.edge==null?'—':c.distance(s.edge))+' · published '+c.date(s.published)};
 return `<section class="matrix reel"><div class="row"><span class="eyebrow">Replay · ${esc(r?.name||d.name)}</span><b>${c.date(t)}</b></div>
 <div class="readouts"><div>${row('Satellite feeds',q?q.feeds+'/3'+(q.limited?' · limited':''):'Gap')}${row('Archived wind from',wind?compass(wind.wind_direction_10m):'Gap')}</div>
 <div>${row('Indoor',measured('indoor'))}${row('Outdoor',measured('outdoor'))}</div></div>
 <div class="marks">${links.map(([name,stamp],i)=>button('mark-'+i+'-'+stamp,esc(name),esc(name)+' '+c.date(stamp))).join('')}${range.length>1?button('split','Compare boundaries','Compare archived boundaries',!!c.pair):'<small>Two archived outlines required for comparison.</small>'}</div>
 ${c.pair?`<div class="readouts"><div>${pick('A',a.t)}<small>${describe(a)}</small></div><div>${pick('B',b.t)}<small>${describe(b)}</small></div></div>
 <small>Boundary snapshots only · A left, B right. Map differences do not establish fire spread. Exit comparison for heat and wind.</small>
 `:''}</section>`
}
function setupDesk(c,root){
 root.querySelectorAll('[data-cell]').forEach(el=>el.onchange=async()=>{
  const uid=el.dataset.cell,label=el.value;
  if(c.h.demo){c.d.labels??={};if(label)c.d.labels[uid]=label;else delete c.d.labels[uid]}
  else try{await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:c.idPlace,action:'label',uid,label});c.problem=''}catch{c.problem='Unable to save review label.'}
  c.draw()
 });
 const pick=root.querySelector('.focusCase');
 if(pick)pick.onchange=()=>{c.caseId=c.d.reports[+pick.value].id;c.draw()};
 root.querySelectorAll('[data-side]').forEach(s=>s.onchange=()=>{c[s.dataset.side==='A'?'before':'after']=+s.value;c.draw()});
 const wipe=root.querySelector('.wipe');
 if(wipe)wipe.oninput=()=>{c.wipe=+wipe.value;c.drawSplit?.(c.wipe)};
}
function openLink(c,all){
 if(c.openedLink||c.h.demo)return;
 const q=new URLSearchParams(location.search),ref=q.get('fwg');
 if(!ref||!/^[a-f0-9]{24}$/.test(ref))return;
 const e=all.find(x=>x.attributes.fwg.reports?.some(r=>r.ref===ref));
 if(!e){c.problem='Notification revision unavailable. Review the latest agency records.';return}
 c.openedLink=ref;c.idPlace=e.entity_id;c.problem='';
 const r=e.attributes.fwg.reports.find(x=>x.ref===ref);
 c.caseId=r.id;c.view='incidents';
 if(q.get('view')==='map'){c.view='map';c.scope='local';c.showReports=true;c.highlight=r.id;c.center={lat:r.point[1],lon:r.point[0]};c.zoom=2}
 if(q.get('view')==='review')c.problem='Review the displayed revision before acknowledging. No changes made.';
}

function incidentPanel(c){
 const d=c.d;
 const link=k=>`<a target="_blank" rel="noopener noreferrer" href="${agencyLinks[k]}">${k==='QLD'?'Queensland Fire Department':k==='US'?'NIFC':k==='NSW'?'NSW RFS':k==='CA'?'CWFIS':k==='SA'?'SA CFS':'BC Wildfire'} ↗</a>`;
 const reports=d.reports||[];
 const active=Object.keys(agencyLinks).filter(k=>d.health[k]);
 return `<section class="horizon"><div class="row"><b class="eyebrow">Agency reports · ${esc(d.country||'XX')}</b><span>${active.map(link).join(' · ')}</span></div>
 <h2>${!d.authorities?'Agency monitoring off':!active.length?'No supported agency for this place':reports.length?reports.length+' retained report'+(reports.length===1?'':'s'):'No local reports returned'}</h2>
 <div class="marks">${button('lab-export','Export JSON ↓','Download redacted evidence report')}</div>
 <small>Records depend on agency coverage and agency reporting and available boundaries. Heat within 5 km is shown separately. A missing report cannot establish resolution.</small>
 ${d.unlinked_count?`<p class="hint warn">${d.unlinked_count} published boundaries without matching incident points. Amber outlines on the live map when current. Status unknown.</p>`:''}
 ${d.reports_limited?'<p class="hint warn">Partial result · reports or boundaries may be missing.</p>':''}</section>
 <section class="cards">${reports.map((r,i)=>{
 const current=!r.missing&&(!r.expires||r.expires>c.now)&&c.usable(r.agency)&&c.now-r.seen<=10800;
 return `<article class="incident"><div class="row"><span class="eyebrow">${link(r.agency)}</span><span class="pill">${current?(r.out?'Reported out':'Published'):'Last known'}</span></div>
 <h2>${esc(r.name)}</h2><small>${c.distance(r.km)} ${compass(r.deg)} · ${esc(r.id)}</small>
 <div class="hint ${current&&!r.out?'warn':''}">${r.prior?esc(r.prior)+' → ':''}<b>${esc(r.status)}</b> ${esc(r.level)}</div>
 ${row('Last listed',c.date(r.seen))}${row(r.agency==='BC'?r.out?'Out date':'Ignition date':'Source updated',['BC','CA'].includes(r.agency)&&r.date?new Date(r.date*1000).toISOString().slice(0,10):c.date(r.date))}
 ${current&&!r.out&&r.edge!=null&&(!r.boundary||c.usable(r.boundary))?row('Nearest published edge · approx.',c.distance(r.edge)):''}
 ${r.history?.length?`<details id="change-${i}"><summary>Report history · ${r.history.length}</summary>${r.history.map(([t,s,l])=>row(c.date(t),esc(s)+' · '+esc(l))).join('')}<small>Times reflect local receipt of agency changes.</small></details>`:''}
 ${row('Recent heat groups',current&&!r.out&&c.complete?(r.matches||[]).filter(k=>r.match_until?.[k]>c.now).length:'—')}
 ${current&&!r.out?corroboration(c,r):''}
 ${c.editable&&!r.out&&current&&!d.watch?.[r.id]?button('watch-'+i,'☆ Watch','Watch agency incident'):d.watch?.[r.id]?'<span class="tag">Watching</span>':''}
 <button data-pick20="${esc('report:'+r.agency+':'+r.id)}">Investigate report</button>
 ${current&&!r.out?button('report-'+i,'Locate on map ↗','Locate agency point'):'<small>Check agency guidance for current information.</small>'}</article>`
 }).join('')}</section>
 <div class="strip"><small>Queensland Fire Department · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. NSW RFS Current Incidents information by NSW Rural Fire Service · <a href="https://creativecommons.org/licenses/by/3.0/au/">CC BY 3.0 AU</a>. Contains information licensed under the <a href="https://www2.gov.bc.ca/gov/content?id=A519A56BC2BF44E4A008B33FCF527F61">Open Government Licence – British Columbia</a>. US data from NIFC WFIGS. Filtered and simplified for display.</small></div>`;
}
function homePanel(c,air,online){
 const d=c.d,names={aqi:'Manufacturer AQI',outdoor:'Outdoor PM2.5',indoor:'PM2.5',dust:'PM10',co:'CO',co2:'CO₂',voc:'TVOC',formaldehyde:'HCHO',temp:'Temperature',rh:'Humidity'};
 const series=(d.indoor_log||[]).filter(([t])=>c.now-t<=86400);
 const nums=series.slice(0,-1).map(r=>r[1]).sort((a,b)=>a-b);
 const baseline=nums.length>=4?(nums[Math.floor(nums.length/2)]+nums[Math.ceil(nums.length/2)-1])/2:null;
 const room=(d.room||[]).map(r=>({...r,value:online&&c.h.states[r.entity]&&c.now-r.t>=0&&c.now-r.t<=1800&&!['unknown','unavailable'].includes(c.h.states[r.entity].state)?r.value:null}));
 const current=room.find(r=>r.key==='indoor')?.value;
 return `<section class="dual"><article><b class="eyebrow">Room history · up to 24 hours</b>
 <h2>${current!=null?c.fmt(current)+' µg/m³':'No fresh PM2.5'}</h2>
 ${series.length>=2?spark(series.map(r=>r[1])):'<p>Choose an indoor PM2.5 entity to build a local history.</p>'}
 ${current!=null&&d.trend?row('Recent change',d.trend.rapid?'Rapid increase':d.trend.rapid===false?'No rapid increase':'Collecting')+row('Three samples',d.trend.sustained?'Sustained elevation':d.trend.sustained===false?'Below threshold in at least one':'Collecting')+row('Difference from earlier median',d.trend.delta==null?'Collecting':c.fmt(d.trend.delta)+' µg/m³'):''}
 ${row('Prior sample median',baseline==null?'Collecting':c.fmt(baseline)+' µg/m³')}
 ${row('Change from median',baseline!=null&&current!=null?c.fmt(current-baseline)+' µg/m³':'—')}
 ${row('CAMS outdoors',air?c.fmt(air.pm2_5)+' µg/m³':'—')}
 <small>Available 15-minute samples only. Regional particles can have many sources.</small></article>
 <article><span class="eyebrow">Mapped home sensors</span>
 ${room.map(r=>row(names[r.key],r.value==null?'Check source':c.fmt(r.value)+' '+esc(r.unit))).join('')||'<p>Add compatible Home Assistant entities under integration options.</p>'}
 <div class="hint">These readings cannot confirm a fire or replace certified alarms. CO and CO₂ are distinct measurements.</div></article></section>
`;
}
function notifications(c){
 const d=c.d,p=d.profile;
 return `${p?`<section class="horizon"><div class="row"><span class="eyebrow">Delivery preferences</span><b>${p.phones} selected</b></div>
 ${row('Notification profile',esc(d.focus?.policy||'home'))}
 ${row('Local quiet hours',p.quiet[0]===p.quiet[1]?'Disabled':p.quiet.map(v=>String(v).padStart(2,'0')+':00').join(' – '))}
 ${row('Escalation',p.escalate?'Enabled':'Off')}${row('Agency updates',p.agency?'Enabled':'Off')}
 <small>Change recipients, events and sound requests in integration options.</small></section>`:''}
 <section class="dual"><article><span class="eyebrow">Notification centre</span>
 ${row('Phone service',esc(d.delivery))}${row('Physical alarm alerts',d.alarm_notify?'Enabled':'Off')}
 <p>Silent preview · no phone, sound, HA event or state change</p>
 <div class="row">${['heat','alarm','smoke','agency','intelligence'].map(k=>button('sim-'+k,k==='heat'?'Heat':k==='alarm'?'Alarm':k==='agency'?'Agency':k==='intelligence'?'Evidence':'Wind','Preview '+k,c.sim===k)).join('')}</div>
 ${c.sim?`<div class="preview" role="status"><b>SIMULATION · ${esc(d.name)}</b><p>${{intelligence:'Wind and measured particles coincide. Source unknown.',agency:'Agency report updated. Review the official source.',heat:'1 new satellite heat detection, nearest 3.2 km. Fire unconfirmed.',alarm:'Household alarm · Example smoke detector',smoke:'Wind aligns with recent heat. Smoke exposure is possible, unverified.'}[c.sim]}</p><small>No notification sent</small>${routesPreview(c)}</div>`:''}
 ${c.h.demo?'':'<a class="link" download="FireWatch.wav" href="/ha_fire_watch_global_v2.0.0/FireWatch.wav">Download FireWatch.wav ↓</a>'}
 </article><article><span class="eyebrow">Delivery decisions · last 40 events</span><div class="journal">${(d.journal||[]).map(r=>row(c.date(r.t)+' · '+esc(r.kind),esc(r.status))).join('')||'No recorded activity yet.'}</div></article></section>`;
}
function windPanel(c,weather,wind){
 const d=c.d,route=d.route;
 const slots=weather&&c.complete?(d.windows||[]).filter(x=>x.end>c.now):[];
 return `<section class="dual"><article><span class="eyebrow">Conditional wind windows</span>
 ${weather&&d.turn&&d.turn.t>c.now?`<div class="hint warn">Wind shift · ${c.date(d.turn.t)} · ${d.turn.angle}° · ${d.turn.aligned===true?'possible alignment':d.turn.aligned===false?'no alignment indicated':'unknown alignment'}</div>`:''}
 ${slots.map(x=>row(c.date(x.start)+' – '+c.date(x.end),(x.end-x.start)/3600+' h')).join('')||'No complete alignment window available.'}
 <p><small>Model hours, assuming the same sources persist. These are not smoke arrival or clearance times.</small></p></article>
 <article><span class="eyebrow">Wind along the route · now</span>
 ${route&&weather&&c.usable(route.key||'Route')&&c.complete&&route.readings[0][0]+3600>c.now?`<h2>${route.agree} of 3 aligned</h2>${route.readings.map((r,i)=>row(['Nearest recent heat','Midpoint','Monitored place'][i],wind(r[1])+' · '+compass(r[2]))).join('')}<small>${route.km!=null?'Source '+c.distance(route.km)+' '+compass(route.deg)+' · ':''}Surface wind only. No plume height or travel time model.</small>`:d.multipoint?'No usable three-point comparison':'Opt in to route winds in integration settings.'}
 ${weather&&c.complete?(d.routes||[]).slice(1).filter(r=>c.usable(r.key)&&r.readings[0][0]+3600>c.now).map(r=>row(c.distance(r.km)+' '+compass(r.deg),r.agree+' of 3 aligned')).join(''):''}</article></section>`;
}
function historyPanel(c){
 const d=c.d,days=d.summary?.days||[],utc=Math.floor(c.now/86400);
 const list=Array.from({length:30},(_,i)=>days.find(x=>x.day===utc-29+i));
 const max=Math.max(1,...list.map(x=>x?.count||0));
 const today=c.points.length;
 const rep=Object.entries(d.summary?.repeat||{}).sort((a,b)=>b[1]-a[1]);
 const extraLabels=Object.keys(d.labels||{}).filter(k=>!rep.slice(0,6).some(([key])=>key===k));
 return `<section class="dual"><article><div class="row"><b>Observation history</b><small>30 UTC days</small></div>
 <div class="hist">${list.map(a=>`<i title="${a?new Date(a.day*86400000).toISOString().slice(0,10)+' · '+a.count:'Missing'}" style="height:${a?Math.max(4,a.count*100/max):7}%;background:${!a?'var(--hair)':a.partial?'#ed9852':'#24b49e'}"></i>`).join('')}</div>
 <small>Grey missing · amber partial · teal recorded</small>
 ${row(c.cursor?'Replay · 24 h':'Rolling 24 h',today+' retained')}
 ${[7,30].map(n=>{const a=list.slice(-n).filter(Boolean);return row(n+' UTC days · '+a.length+' recorded',a.length?a.reduce((v,x)=>v+x.count,0)+' signals':'—')}).join('')}
 <small>Daily retained count peaks. Different observation coverage can change totals.</small></article>
 <article><span class="eyebrow">Repeated heat · review</span>${rep.slice(0,6).map(([xy,n])=>row(esc(xy)+'° · '+n+' days',tagCell(c,xy))).join('')||'No grid cells observed on at least three days.'}
 ${extraLabels.length?`<details><summary>Other saved labels (${extraLabels.length})</summary>${extraLabels.sort().map(xy=>row(esc(xy)+'°',tagCell(c,xy))).join('')}</details>`:''}
 <p><small>Rounded 0.01° cells. Repetition does not determine the cause. ${d.muted?.length?d.muted.length+' cells excluded from heat and wind alerts.':'No cells muted.'}</small></p>
 <b>Coverage · latest local heat</b>${['NOAA-20','NOAA-21','MODIS'].map(k=>row(k,c.date(d.points.find(p=>p.source===k)?.t))).join('')}
 <small>Detection timestamps cannot establish overpass coverage. <a target="_blank" rel="noopener" href="https://firms.modaps.eosdis.nasa.gov/map/">FIRMS satellite map ↗</a></small></article></section>`;
}
function briefing(c,live,aligned,weather){
 const d=c.d;
 const active=(d.reports||[]).filter(r=>!r.out&&!r.missing&&(!r.expires||r.expires>c.now)&&c.usable(r.agency));
 const a=active[0],alarm=d.alarms?.map(id=>c.h.states[id]).find(x=>x?.state==='on');
 const headline=alarm?esc(alarm.attributes.friendly_name||alarm.entity_id)+' · ALARM':!live?'Exploring stored observations':a?esc(a.name)+' · '+c.distance(a.km):aligned?'Wind aligns with recent heat':!c.complete?'Partial satellite coverage':c.points.length?'Satellite heat in range':'No recent heat in range';
 const label=alarm?'Household · reported state':live&&a?'Agency report · '+esc(a.agency):live?'Local briefing':'Historical replay';
 const context=alarm?'Check the detector and its latest report':live&&a?esc(a.status)+' · Check the agency for updates':!live?'Household reports remain current':!weather?'Wind screen unavailable':aligned?'Possible smoke · exposure unverified':'Follow official local guidance';
 return `<section class="brief ${alarm?'priority':''}"><div><span class="eyebrow">${label}</span><h2>${headline}</h2><span>${context}</span></div>
 <div class="dial"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="41" stroke="#76d4cb" stroke-opacity=".6" stroke-width="5" stroke-dasharray="1 3.29" fill="none"/><circle cx="50" cy="50" r="32" stroke="#89fadd40" fill="none"/><text x="50" y="12">N</text>${weather?`<path d="M50 18 60 61 50 54 40 61Z" fill="#ffc180" transform="rotate(${Number(weather.wind_direction_10m)+180} 50 50)"/>`:''}<circle cx="50" cy="50" r="4" fill="#68efd8"/></svg><small>${weather?'Wind toward '+compass((weather.wind_direction_10m+180)%360):'Wind unknown'}</small></div></section>`
}
function mapTools(c){
 return `<div class="tools"><input type="search" aria-label="Search this map" placeholder="Find a report, feed or group" maxlength="80"/>
 ${button('find','Find','Locate matching record')}${button('measure','Measure','Measure distance between two points',c.measure)}${button('preset','Preset '+c.preset,'Next map preset')}${button('save','Save view','Save position on this browser')}${button('recall','Restore','Restore saved view')}
 ${c.d.reports?.some(r=>r.rings?.length&&!r.out&&!r.missing)?button('boundary','Highlight edge','Highlight first published perimeter',!!c.highlight):''}
 ${button('reports','Agency','Agency markers and simplified boundaries',c.showReports)}${button('plumes','Smoke','NOAA overhead smoke',c.showSmoke)}</div>
 <small>${esc(c.message)} ◆ Agency point · coral outline published perimeter · violet NOAA smoke overhead · amber estimated wind sector. ${c.d.hms?c.usable('NOAA')&&c.plumes.length?'NOAA HMS · latest analysis '+c.date(Math.max(...c.plumes.map(r=>r.t))):'NOAA smoke unavailable.':'NOAA layer off in settings.'}</small>`
}

paths.splice(2,0,'M12 3 2 21h20z M12 10v4 M12 17v1');
paths.splice(4,0,'M3 11 12 3 21 11v10H3z M9 20v-7h6v7');
paths.splice(6,0,'M12 22S4 14 4 9a8 8 0 1 1 16 0c0 5-8 13-8 13Z M15 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0','M5 17h14l-2-4V8a5 5 0 0 0-10 0v5Z M10 20h4');
function navigation(card){
 const es=card.h.language?.startsWith('es');
 const labels=card.h.language?.startsWith('pt')?['Resumo','Mapa','Incidentes','Atmosfera','Casa','Histórico','Locais','Avisos','Sistema']:es?['Resumen','Mapa','Incidentes','Atmósfera','Hogar','Historial','Lugares','Avisos','Sistema']:['Overview','Live map','Incidents','Atmosphere','Home safety','Timeline','Locations','Notifications','System'];
 return sections17(card,labels)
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
 ${row('Phone service',esc(d.delivery))}${row('Local history',(d.retained_count??d.points.length)+' / 1,500') }${row('Forecast archive',(d.archive_count??(d.archive||[]).length)+' h') }${row('Local clock',esc(d.zone))}</article></section>`;
}
function airView(card,air,weather,online,wind){
 const d=card.d,s=card.h.states[d.indoor],a=s?.attributes,age=card.now-Date.parse(s?.last_reported||s?.last_updated)/1000;
 const inside=online&&age>=-60&&age<=1800&&a?.device_class==='pm25'&&['µg/m³','μg/m³','ug/m³'].includes(a.unit_of_measurement)&&s.state.trim()!==''&&Number.isFinite(+s.state)&&+s.state>=0?+s.state:null;
 const series=Array.from({length:48},(_,i)=>{
  const t=(Math.floor(card.now/3600)+i)*3600;
  return (d.outlook||[]).find(r=>r.t===t)||{t,aligned:null,pm:null}
 });
 const index=Math.min(card.hour,47),selected=series[index];
 const v=air?selected.pm:null;
 const hourWind=weather&&d.Weather.find(w=>w.t===selected.t);
 const valid=weather&&selected.aligned!=null;
 const peak=Math.max(1,...series.map(r=>r.pm||0));
 const next=weather&&series.find(r=>r.aligned);
 return `<article class="horizon"><div class="row"><span class="eyebrow">48 h · possible smoke exposure</span><b>${esc(d.zone)}</b></div>
 <h2>${!weather?'Wind model unavailable':next?'Wind alignment · '+card.date(next.t):series.some(r=>r.aligned==null)?'Incomplete outlook':'No alignment in this forecast'}</h2>
 <small>Each hour assumes recent heat persists. Amber shows wind alignment, teal shows no alignment, grey means missing. Bar height shows modelled PM2.5.</small>
 <div class="hourly">${series.map((r,i)=>`<button data-do="hour-${i}" aria-pressed="${i===index}" aria-label="${card.date(r.t)}" style="--signal:${!weather||r.aligned==null?'#8c99a7':r.aligned?'#ff9d47':'#27b9ad'}"><i style="height:${air&&r.pm!=null?8+80*r.pm/peak:2}%"></i><span>+${i}h</span></button>`).join('')}</div>
 <div class="row"><b>${card.date(selected.t)}</b><span>${valid?(selected.aligned?'Possible alignment':'No alignment'):'Unknown wind screen'} · ${v!=null?card.fmt(v):'—'} µg/m³</span></div>
 ${hourWind?`<div class="vector"><svg width="25" height="25" viewBox="0 0 24 24" style="transform:rotate(${hourWind.wind_direction_10m+180}deg)" aria-hidden="true"><path fill="currentColor" d="M12 2 21 22 12 17 3 22Z"/></svg>${wind(hourWind.wind_speed_10m)} toward ${compass(hourWind.wind_direction_10m+180)} · gust ${wind(hourWind.wind_gusts_10m)}</div>`:'<small>No wind vector for this hour</small>'}</article>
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
 const data=card.d.points.filter(x=>(card.cursor||card.usable(x.source))&&(x.group||x.id)===(p.group||p.id)&&x.t<=t);
 const feeds=[...new Set(data.map(x=>x.source))];
 const n=data.filter(x=>t-x.t<21600).length,prev=data.filter(x=>t-x.t>=21600&&t-x.t<43200).length;
 const trend=n>prev?'More':n<prev?'Fewer':'Equal';
 const first=data.at(-1);
 const again=data.length>1&&data[0].t-first.t>=3600;
 return `<details class="strip" id="inspector"><summary>Observation group · ${esc((p.group||p.id).slice(0,8))} · ${data.length} signal${data.length===1?'':'s'} · ${feeds.length} feed${feeds.length===1?'':'s'}</summary>
 <div class="dual"><article>${row('First retained',card.date(first.t))}${row('Latest retained',card.date(data[0].t))}${row('Feeds',feeds.map(esc).join(' · '))}
 ${activity(card,data,t)}${row('Last 6 h vs prior 6 h',trend+' · '+n+' / '+prev)}<p>${again?'Repeated observations. ':''}A group links signals near one another. Counts depend on passes and missing coverage. Changes do not establish fire growth, spread or extinction.</p></article>
 <article class="list">${data.map(x=>row(card.date(x.t)+' · '+esc(x.source),esc(x.conf)+' · '+card.fmt(x.frp)+' MW')).join('')}</article></div></details>`;
}
function mapView(card){
 const b=button,scope=card.scope,d=card.d;
 return `<section class="atlas"><div class="row"><div class="tabs">${['local','region','country','world'].map((s,i)=>b('scope-'+s,['Local','Region','Country','World'][i],s,scope===s)).join('')}</div>
 <div class="tabs">${b('heat','Heat','Toggle heat layer',card.heat)}${scope==='local'?b('confidence','Confidence','Colour by confidence',card.confidence)+b('corridor','Wind sector','Show estimated downwind sector',card.corridor):''}
 ${scope==='world'&&!card.h.demo?b('fwi','Fire danger','Load worldwide forecast from GWIS',card.fwi):''}</div></div>
 ${scope!=='local'?`<canvas class="earth"></canvas><div class="atlasStatus"></div><small>Natural Earth · NASA FIRMS. Heat dots are coarse cell totals, not incident locations. ${scope==='country'&&!borders[d.country]?'Country outline unavailable. Showing the surrounding area.':''}</small>`:'<small>Shaded sectors show possible downwind directions from recent heat using surface wind, gusts and hourly changes. They do not predict plume extent or fire spread.</small>'}
 ${scope==='world'&&card.fwi&&!card.h.demo?`<section class="fwi"><div><b class="fwiState"></b><div class="tabs">${[1,2,3].map(i=>b('day-'+i,'+'+i+' d','Forecast day '+i,i===card.days)).join('')}</div>
 <small>© EU · <a href="https://gwis.jrc.ec.europa.eu/applications/data-and-services" target="_blank" rel="noopener">GWIS</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a> · map with added observations. Blank areas may lack data. No local warning implied.</small></div><img src="${legendUrl}" alt="GWIS legend unavailable" referrerpolicy="no-referrer"></section>`:''}</section>`;
}

function layerData(c,entity){
 const d=entity?.attributes?.fwg;
 c.layerStatus='';
 if(!d||!d.revision||!c.h.callWS)return d;
 const key=entity.entity_id+'|'+d.revision+'|'+c.h.user?.id+'|'+!!c.h.user?.is_admin;
 if(c.pool?.key!==key)c.pool={key};
 const pool=c.pool;
 const requested=c.view==='map'?(c.scope==='local'?((c.density16||c.grid18||c.followOpen19||c.cursor)?['local','history']:['local']):['atlas']):['overview','timeline','house','incidents','alerts','system','air','sites'].includes(c.view)?['history']:[];
 const result={...d};
 for(const layer of requested){
  if(pool[layer]?.data){
   const {rings,...parts}=pool[layer].data;
   Object.assign(result,parts);
   if(rings)result.reports=d.reports.map(r=>({...r,rings:rings[r.id]||[]}));
   continue;
  }
  c.layerStatus=pool[layer]?.failed?'Layer unavailable · retrying on refresh':'Loading '+layer+' data…';
  if(c.h.connected===false){c.layerStatus="Disconnected · layer unavailable";continue}
  if(pool[layer]?.loading||pool[layer]?.retry>Date.now()||c.h.connected===false)continue;
  pool[layer]={loading:true};
  c.h.callWS({type:'ha_fire_watch_global/layers',entity_id:entity.entity_id,layer}).then(response=>{
   if(response.revision!==d.revision)throw Error();
   pool[layer]=response;
  }).catch(()=>pool[layer]={failed:true,retry:Date.now()+28000}).finally(()=>{if(c.pool===pool)c.draw()});
 }
 return result
}
// Day selection uses observation time in UTC. Hour labels use the property zone.
const day8=86400;
function historyDesk(c){
 const d=c.d,cal=d.calendar||{days:d.summary?.days||[],span:30},today=Math.floor(c.now/day8);
 const selection=c.cursor?Math.floor(c.cursor/day8):c.day8??today;
 const byDay=new Map(cal.days.map(r=>[r.day,r]));
 const selected=byDay.get(selection),span=cal.span||30;
 const offset=Math.min(Math.max(0,c.month8||0),Math.ceil(span/28)-1);
 const end=today-offset*28;
 const start=Math.max(today-span+1,end-27);
 const stamp=n=>new Date(n*day8*1000).toLocaleDateString(c.h.language,{month:'short',day:'numeric',timeZone:'UTC'});
 const cells=Array.from({length:end-start+1},(_,i)=>start+i);
 const shown=cells.map(n=>byDay.get(n)).filter(Boolean);
 const peak=Math.max(1,...shown.map(r=>r.count));
 const week=cal.week!=null&&cal.median!=null;
 const repeat=Object.entries(d.summary?.repeat||{}).sort((a,b)=>b[1]-a[1]).slice(0,80);
 c.saved8=saved18(c).map(([at])=>at)
 return `<section class="lab8">
 <div class="mast8"><div><span class="eyebrow">Property archive</span><h2>${stamp(start)} – ${stamp(end)} · UTC</h2><small>${shown.length} / ${cells.length} days recorded · ${span} day retention</small></div>
 <div class="marks">${offset<Math.ceil(span/28)-1?button('lab-prev','←','Earlier days'):''}${button('lab-today','Today','Latest days')}${offset?button('lab-next','→','Later days'):''}</div></div>
 <div class="grid8"><div><div class="calendar8">${cells.map(n=>{
 const r=byDay.get(n),text=stamp(n)+' UTC · '+(r?r.count+' heat observations · '+(r.partial?'partial':'recorded'):'missing');
 return `<button data-do="lab-day-${n}" class="${!r?'gap8':r.partial?'part8':''}" title="${esc(text)}" aria-label="${esc(text)}" aria-pressed="${n===selection}" style="--weight:${Math.round(4+39*Math.sqrt((r?.count||0)/peak))}%"><small>${stamp(n)}</small><b>${r?c.fmt(r.count):'—'}${r?.partial?'*':''}</b></button>`}).join('')}</div>
 <small>Heat detections · * incomplete · — missing · shading relative to visible peak</small></div>
 <article class="compare8"><b class="eyebrow">Seasonal comparison</b>
 <strong>${week?c.fmt(cal.week):'—'}</strong>
 <b>${week?'Last 7 days':'Waiting for complete weeks'}</b>
 ${row('Prior weekly median',cal.median==null?'—':c.fmt(cal.median))}
 ${row('Comparable weeks',(cal.weeks||0)+' / 12')}
 ${week?`<div class="bar8"><i style="width:${100*cal.week/Math.max(1,cal.week,cal.median)}%"></i><i style="width:${100*cal.median/Math.max(1,cal.week,cal.median)}%"></i></div>`:''}
 <small>Requires a full week and four complete comparison weeks. Feed checks cannot prove overpass coverage.</small></article></div>
 <div class="mast8"><b>${stamp(selection)} UTC · ${selected?selected.count+' detections · '+(selected.hours??'—')+' / 24 hourly checks':'No daily record'}</b>
 <div class="marks">${c.cursor&&c.editable?button('lab-save',c.saved8.includes(c.cursor)?'Remove bookmark':'Bookmark','Toggle local replay bookmark'):''}${button('lab-export','Export JSON ↓','Download redacted evidence report')}</div></div>
 <div class="marks">${c.saved8.map(t=>button('lab-hour-'+t,c.date(t),'Jump to bookmark')).join('')}</div>
 ${tracks8(c,selection)}
 <details id="repeat8"><summary>Recurring heat map · 30 days · ${repeat.length} cells shown</summary>
 ${repeat.length?hotspots8(c,repeat):'<p>No grid cells observed on at least three days.</p>'}</details></section>`
}
function hotspots8(c,list){
 const {latitude,longitude}=c.d.location;
 const xy=list.map(([key,n])=>{const [a,b]=key.split(',').map(Number);
 return {key,n,x:50+49*((b-longitude+540)%360-180)*Math.cos(latitude*Math.PI/180)*111/c.d.radius,y:50-49*(a-latitude)*111/c.d.radius}});
 return `<div class="grid8"><div class="radar8" role="img" aria-label="Recurring heat relative to monitoring centre, north up">${xy.map(p=>`<i style="left:${p.x}%;top:${p.y}%;width:${5+Math.sqrt(p.n)*3}px" title="${esc(p.key)} · ${p.n}"></i>`).join('')}<b>＋</b></div><div class="scroll8"><small>North up · centre + · larger circles indicate more days. Approximate 0.01° cells.</small>${list.map(([k,n])=>row(esc(k)+'°',n+' days · '+esc(c.d.labels?.[k]||'Unclassified'))).join('')}</div></div>`
}
function tracks8(c,n){
 const d=c.d;
 if((n+1)*day8<=c.now-c.hours*3600||n*day8>c.now)return '<p>Daily summary only · outside detailed replay</p>';
 const series=Array.from({length:24},(_,i)=>{
 const t=n*day8+i*3600,until=Math.min(c.now,t+3599),inside=s=>s>=t&&s<=until;
 const heat=d.points.filter(p=>inside(p.t)).length;
 const speed=d.archive?.find(r=>inside(r.t))?.wind_speed_10m;
 const agency=(d.reports||[]).reduce((a,r)=>a+(r.history||[]).filter(h=>inside(h[0])).length,0);
 const avg=k=>{const v=(d.measurements?.[k]||[]).filter(([s])=>inside(s));return v.length?v.reduce((a,[,x])=>a+x,0)/v.length:null};
 const health=d.history_health?.find(x=>x.hour===t/3600);
 return {t,until,ok:until>=c.now-c.hours*3600&&t<=c.now,v:[heat||((health?.feeds===3&&!health.limited)?0:null),agency||null,speed==null?null:speed*(c.us?.621371:1),avg('outdoor'),avg('indoor')]};
 });
 const labels=['Heat','Agency',c.us?'Wind mph':'Wind km/h','Outdoor','Indoor'];
 return `<div class="rail8"><div>${labels.map(k=>`<small>${k}</small>`).join('')}</div>${series.map((r,i)=>{
 const title=c.date(r.t)+' · '+labels.map((k,j)=>k+' '+(r.v[j]==null?'—':c.fmt(r.v[j]))).join(' · ');
 return `<button data-do="lab-hour-${r.until}" aria-label="${esc(title)}" title="${esc(title)}" ${r.ok?'':'disabled'} aria-pressed="${Math.floor((c.cursor||c.now)/3600)===r.t/3600}">${r.v.map((a,j)=>`<i class="lane${j}" style="--height:${a==null?0:Math.max(5,100*a/Math.max(1,...series.map(q=>q.v[j]||0)))}%"></i>`).join('')}<small>${i%3===0?i:''}</small></button>`}).join('')}</div>
 <small>Select a UTC hour to sync the map · agency changes · PM2.5 hourly means in µg/m³ · blank means no sample or event. Each row scales separately.</small>`
}
function current8(meta,online,now){
 if(!online||!meta?.at||meta.error||now<meta.at)return false;
 if(meta.context_until)return now<meta.context_until;
 return now-meta.at<=Math.min(10800,meta.interval+1800)&&now-meta.stamp<=10800
}
function report8(c){
 const d=c.d,day=c.cursor?Math.floor(c.cursor/day8):c.day8??Math.floor(c.now/day8);
 const selectedSummary=c.cursor?undefined:d.calendar?.days?.find(r=>r.day===day);
 const daily=c.view==='timeline'&&!c.cursor&&day!==Math.floor(c.now/day8);
 const sources=Object.entries(d.health).map(([provider,m])=>({provider,stamp:m.stamp,current:c.usable(provider)}));
 const common={created:new Date().toISOString(),notice:'Satellite heat is unconfirmed. Missing reports do not imply resolution.'};
 if(daily)return {...common,mode:'summary only',day,selectedSummary,partial:!selectedSummary||!!selectedSummary.partial,satellite:[],agency:[],coverage:[]};
 const coverage=(d.history_health||[]).filter(r=>r.hour<=Math.floor((c.cursor||c.now)/3600)&&r.hour>Math.floor((c.cursor||c.now)/3600)-24);
 return {...common,mode:c.cursor?'rolling replay':'rolling live',viewedAt:c.cursor||c.now,selectedSummary,agencyAsOf:'Retained records at the selected cutoff',satellite:c.points.map(({source,t,frp,conf})=>({source,t,frp,conf})),agency:d.reports.filter(r=>!c.caseId||r.id===c.caseId).map(({agency,date,seen,missing,history,status,out})=>({agency,date,seen,missing,history,status,out})),coverage,partial:!!(!c.complete||sources.some(s=>!s.current)||d.limited||d.reports_limited||d.boundary_gap||coverage.length<24||coverage.some(r=>r.limited||r.feeds!==3)||selectedSummary?.partial),sources:c.cursor?[]:sources};
}
function labAction(c,id){
 const parts=id.split('-'),op=parts[1],n=+parts[2];
 if(op==='hour'){c.stop();c.month8=Math.floor((Math.floor(c.now/day8)-Math.floor(n/day8))/28);c.day8=Math.floor(n/day8);return c.seek(n)}
 if(op==='save'){
  const t=c.cursor,arr=c.saved8.includes(t)?c.saved8.filter(s=>s!==t):[t,...c.saved8].slice(0,8);
  if(c.editable){const prev=new Map(saved18(c));memory11(c,'pinned18',arr.map(x=>[x,prev.get(x)||c.now+604800]))}
 }
 if(op==='export'){
  const a=document.createElement('a');a.download='fire-watch-evidence.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(report8(c),null,2)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);return
 }
 if(op==='prev')c.month8=(c.month8||0)+1;
 if(op==='next')c.month8=Math.max(0,c.month8-1);
 if(op==='today'){c.month8=0;c.day8=null;c.stop();return c.seek(c.now)}
 if(op==='day'){c.stop();c.day8=n;c.cursor=null;const end=(n+1)*day8-1;if(end>=c.now-c.hours*3600)return c.seek(Math.min(c.now,end))}
 if(op==='smoke')c.smoke8=c.smoke8===n?null:n;
 if(op==='test'){const root=c.shadowRoot;if([...root.querySelectorAll("[data-rule]")].some(el=>!el.value||!el.reportValidity()))return;c.sim8=Object.fromEntries([...root.querySelectorAll('[data-rule]')].map(el=>[el.dataset.rule,+el.value]));}
 c.draw()
}
// Fixed GeoMet BBOX, with local Natural Earth outlines. The station stays in the browser.
function overview8(c){
 const paths=['CA','US','MX','CU','GL'].flatMap(code=>borders[code]||[]).map(r=>{
  const xy=[];
  for(let i=0;i<r.length;i+=2)xy.push((r[i]+160)*800/110+','+(75-r[i+1])*400/55);
  return '<polygon points="'+xy.join(' ')+'"/>';
 }).join('');
 const {latitude:y,longitude:x}=c.d.location;
 const point=x>=-160&&x<=-50&&y>=20&&y<=75?`<circle cx="${(x+160)*800/110}" cy="${(75-y)*400/55}" r="6" fill="#1e2736" stroke="white" stroke-width="2"/>`:'';
 return `<svg viewBox="0 0 800 400" fill="none" stroke="#26394e" stroke-width="0.9" aria-label="Natural Earth outlines with monitoring centre where in range">${paths}${point}</svg>`
}
function air8(c){
 const d=c.d,stats=d.comparison||{},latest=stats.pairs?.at(-1);
 const counts=a=>a?.paired?a.rises+' / '+a.paired:'—';
 const us=['US','CA','MX'].includes(d.country);
 const layer='RAQDPS.Sfc_PM2.5-WildfireSmokePlume',style='PM2.5_0to100ugm3_Dis';
 const when=new Date((Math.floor(c.now/3600)+(c.smoke8||0))*3600000).toISOString().replace('.000','');
 const url='https://geo.weather.gc.ca/geomet?SERVICE=WMS&';
 return `<section class="lab8"><div class="mast8"><b class="eyebrow">Measured PM2.5 · ${d.retention||7} days</b><small>${latest?'Latest lag · '+Math.round(latest.lag/60)+' min · '+c.date(latest.t):'No paired rises'}</small></div>
 <div class="grid8">${['outdoor','indoor'].map(k=>{const a=stats[k];return `<article><b>${k==='indoor'?'Indoor':'Outdoor'}</b>${row('Peak',a?.peak==null?'—':c.fmt(a.peak)+' µg/m³')}${row('Above '+(a?.limit??'—')+' µg/m³',a?.covered?c.fmt(a.seconds/60)+' min':'—')}${row('Observed',a?.covered?c.fmt(a.covered/3600)+' h':'—')}</article>`}).join('')}</div>
 <small>Intervals up to 30 minutes between samples. Paired rises within two hours do not identify the source.</small>
 ${row('Outdoor rises · aligned hours',counts(d.coincidence))}${row('Outdoor rises · other screened hours',counts(d.control))}
 <small>Rise ≥10 µg/m³ from the previous hour. At least two samples per hour. First forecast frozen ≥1 h ahead.</small>
 ${d.fwi?`<h3>Local Fire Weather Index</h3>${c.online&&d.fwi.updated&&c.now-d.fwi.updated<86400?esc(d.fwi.source)+' · '+c.date(d.fwi.updated)+d.fwi.rows.filter(([t])=>t>=c.now).map(([t,v])=>row(c.date(t),c.fmt(v)+' FWI')).join(''):'Forecast unavailable'}<small>Forecast only · check the source for regional interpretation.</small>`:''}
 ${us?`<h3>North America · surface smoke</h3><a href="https://www.weather.gc.ca/firework/" target="_blank" rel="noopener noreferrer">ECCC forecast ↗</a>
 ${!c.h.demo?`<div class="marks">${[0,6,12,24,48].map(n=>button('lab-smoke-'+n,n?'+'+n+' h':'Now','Request Canadian regional forecast, '+n+' hours ahead',c.smoke8===n)).join('')}</div>
 <small>On demand · regional request to GeoMet · no property coordinates</small>
 ${c.smoke8!=null?`<div class="canada8"><b>${when} · modelled surface plume particles</b>
 <div><div class="plume8">${overview8(c)}<img referrerpolicy="no-referrer" alt="Forecast unavailable" src="${url}VERSION=1.1.1&REQUEST=GetMap&LAYERS=${layer}&STYLES=${style}&FORMAT=image/png&TRANSPARENT=TRUE&SRS=EPSG:4326&BBOX=-160,20,-50,75&WIDTH=800&HEIGHT=400&TIME=${when}"></div><img referrerpolicy="no-referrer" alt="Legend unavailable" src="${url}VERSION=1.1.1&REQUEST=GetLegendGraphic&LAYER=${layer}&STYLE=${style}&FORMAT=image/png"></div>
 <small>RAQDPS · Environment and Climate Change Canada · Natural Earth outlines added · forecast only. Blank areas cannot establish clean air.</small></div>`:''}`:''}`:''}
 ${d.health.Discovery?`<h3>OpenAQ · nearby stations</h3><small>Location activity may differ from PM2.5 availability. Enter an ID in integration options to select.</small>${c.usable('Discovery')?d.stations.map(r=>row(esc(r.name)+' · #'+Number(r.id),c.distance(r.km)+' · '+c.date(r.t)+' · '+esc(r.provider)+' · '+esc(r.license))).join('')||'No eligible stations returned':'Search unavailable'}`:''}
 </section>`
}
function replay8(c){
 const d=c.d,policy=d.policy||{},s=c.sim8||{radius:Math.min(d.radius,policy.limit??20),pm:d.threshold??35,cooldown:policy.cooldown??60,start:policy.quiet?.[0]??0,end:policy.quiet?.[1]??0};
 const input=(k,label,min,max)=>`<label>${label}<input type="number" min="${min}" max="${max}" data-rule="${k}" value="${esc(c.ruleDraft?.[k]??s[k])}"></label>`;
 const samples=(d.measurements?.outdoor||[]).map(([t,v])=>({t,kind:'Outdoor',value:v,hit:v>=s.pm}));
 const rows=[...samples,...d.points.map(p=>({t:p.t,kind:'Heat',value:p.km,hit:p.km<=s.radius}))].sort((a,b)=>a.t-b.t);
 const last={};let total=0;
 const clock=new Intl.DateTimeFormat('en-GB',{hour:'2-digit',hourCycle:'h23',timeZone:d.zone});
 for(const r of rows){
  const hour=+clock.format(new Date(r.t*1000)),quiet=(hour-s.start+24)%24<(s.end-s.start+24)%24;
  r.reason=!r.hit?'Outside threshold':quiet?'Quiet hours':r.t-(last[r.kind]??0)<s.cooldown*60?'Cooldown':'Would advise';
  if(r.reason==='Would advise'){last[r.kind]=r.t;total++}
 }
 return `<section class="lab8"><div class="mast8"><b class="eyebrow">Alert replay</b><b>Local simulation only</b></div>
 <p>Test two sample rules against retained heat and outdoor readings. No notifications, automations or settings changes.</p>
 <div class="rules8">${input('radius','Heat radius · km',1,d.radius)}${input('pm','Outdoor · µg/m³',1,500)}${input('cooldown','Cooldown · min',5,1440)}${input('start','Quiet from',0,23)}${input('end','Quiet until',0,23)}${button('lab-test','Run replay','Run local simulation')}</div>
 ${c.sim8?`<h3>${total} / ${rows.length} · Would advise</h3><small>Independent rules by observation time. Excludes actual delivery, provider delays and live multi-sample checks.</small><div class="scroll8">${rows.reverse().slice(0,100).map(r=>row(c.date(r.t)+' · '+r.kind+' '+c.fmt(r.value)+(r.kind==='Heat'?' km':' µg/m³'),r.reason)).join('')||'No retained evidence'}</div>`:''}
 <h3>Decision history</h3><div class="scroll8">${[...(d.decisions||[]),...(d.journal||[]).map(r=>({...r,event:r.kind,result:r.status}))].sort((a,b)=>b.t-a.t).map(r=>row(c.date(r.t)+' · '+esc(r.event)+(r.device?(r.stable?' · Device '+r.device:' · Legacy position '+r.device):''),esc(r.result))).join('')||'No recorded decisions'}</div>
 <small>Service acceptance cannot verify delivery to a phone.</small></section>`
}


// Property briefing. Times and evidence always belong to the selected place.
function check10(c){
 const d=c.d,f=d.focus,issues=[];
 if(!current10(c))issues.push('Check the Home Assistant connection and refresh time.');
 if(d.storage_error)issues.push('Check storage before relying on phone delivery.');
 if(d.limited)issues.push('History limited. Review the monitoring radius.');
 if(d.models&&(!c.usable('Weather')||!c.usable('Air')))issues.push('Forecast missing. Check provider status and refresh time.');
 if((d.room_quality||[]).some(r=>r.status!=='current'))issues.push('Review PM2.5 units and sample times in Home safety.');
 if((d.room_quality||[]).length&&d.retention<4)issues.push('Allow four or more history days for hourly comparisons.');
 if(f?.equipment?.some(r=>['missing','stale','low'].includes(r.status)))issues.push('Check equipment reports or battery levels.');
 if(f?.due)issues.push('Review equipment and set the next date in options.');
 if(f?.degraded?.length)issues.push('Three failed refreshes · '+esc(f.degraded.join(', ')));
 if(d.boundary_gap)issues.push('Check the last published boundary.');
 return `<section class="why10"><div class="mast8"><b class="eyebrow">Configuration checks</b><span>${issues.length} · ${esc(d.zone)}</span></div>
 ${issues.map(msg=>`<p class="hint warn">${msg}</p>`).join('')||'<small>No local configuration issues detected.</small>'}
 ${row('Notification profile',esc(f?.policy||'home'))}
 <small>${words9(c,'Local checks only. Verify the selected country, time zone and provider coverage.','Comprobaciones locales. Verifica país, zona horaria y cobertura.','Verificações locais. Confira país, fuso horário e cobertura.')}</small></section>`
}
function changes10(c){
 const d=c.d,f=d.focus;
 if(!current10(c))return '';
 const r=d.room_quality||[],indoor=r.filter(x=>x.status==='current'&&x.key!=='outdoor'&&x.baseline!=null),rising=indoor.filter(x=>x.value>x.baseline+5);
 const text=indoor.length?words9(c,'Above typical indoor PM2.5','PM2,5 interior sobre lo habitual','PM2,5 interno acima do habitual')+' · '+rising.length+'/'+indoor.length:'';
 const last=d.milestones?.find(m=>m.t<=c.now&&c.now-m.t<86400);
 return `<div class="change10">${text?`<span>${text}</span>`:''}${last?`<span>${eventName9(c,last.kind)} · ${c.date(last.t)}</span>`:''}<small>${words9(c,'Satellite heat is unconfirmed. Gaps cannot establish safety.','Calor sin confirmar. La falta de datos no garantiza seguridad.','Calor não confirmado. Dados ausentes não garantem segurança.')}</small></div>`
}

const terms10={
 provider_degraded:["Provider degraded","Fuente degradada","Fonte degradada"],
 last_alarm:['Unverified last-known alarm','Última alarma sin verificar','Último alarme não confirmado'],alarm:['Physical alarm','Alarma física','Alarme físico'],priority:['Priority','Prioridad','Prioridade'],watch:['Watch','Vigilancia','Atenção'],incomplete:['Incomplete','Incompleto','Incompleto'],monitoring:['Monitoring','Observando','Monitorando'],
 inner:['Inner zone report','Informe en zona interior','Relatório na zona interna'],warning:['Regional warning','Aviso regional','Alerta regional'],paired:['Outdoor then indoor rise','Subida exterior e interior','Elevação externa e interna'],sustained:['Sustained PM2.5','PM2,5 persistente','PM2,5 persistente'],agency:['Agency report','Informe oficial','Relatório oficial'],heat:['Satellite heat','Calor satelital','Calor de satélite'],particles:['Elevated PM2.5','PM2,5 elevado','PM2,5 elevado'],signals:['Smoke indicators','Indicios de humo','Indícios de fumaça'],
 attention_change:['Attention changed','Cambio de atención','Atenção alterada'],possible_infiltration:['Possible infiltration','Posible infiltración','Possível infiltração'],room_elevated:['Room above threshold','Habitación sobre el umbral','Cômodo acima do limite'],sustained_room:['Sustained particles','Partículas persistentes','Partículas persistentes'],persistent_gap:['Satellite gap · 1 h','Cobertura incompleta · 1 h','Cobertura incompleta · 1 h'],maintenance_due:['Equipment review due','Revisión pendiente','Revisão pendente'],indicator_agreement:['Indicators coincide','Indicios coinciden','Indícios coincidem'],warning_expired:['Warning time elapsed','Aviso vencido','Alerta vencido']
};
function term10(c,k){return terms10[k]?words9(c,...terms10[k]):esc(k)}
const current10=c=>c.online&&c.d.focus&&c.now>=c.d.focus.at&&c.now-c.d.focus.at<180;
function focus10(c){
 const d=c.d,f=d.focus,valid=current10(c),alert=c.online&&d.alarms?.some(id=>c.h.states[id]?.state==='on'&&!c.h.states[id].attributes?.restored);
 const level=alert&&d.alarms.some(id=>{const s=c.h.states[id],age=c.now-Date.parse(s?.last_reported||s?.last_updated)/1000;return s?.state==='on'&&!s.attributes?.restored&&age>=0&&age<=86400})?'alarm':valid?f.attention:'incomplete';
 const reasons=valid?f.reasons.map(k=>term10(c,k)).join(' · '):'';
 const hours=d.windows?.find(x=>x.end>c.now);
 const gap=valid&&f.gaps.length?' · '+esc(f.gaps.join(', ')):'';
 const read=d.room_quality?.filter(r=>r.status==='current'&&r.at<=c.now&&c.now-r.at<=1800)||[];
 const texts=[valid&&hours&&c.usable('Weather')?words9(c,'Possible alignment','Posible alineación','Possível alinhamento')+' '+c.date(hours.start,false)+' – '+c.date(hours.end,false):'',valid&&read.length?words9(c,'PM2.5 sensors','Sensores PM2,5','Sensores PM2,5')+' · '+read.length+'/'+d.room_quality.length:''].filter(Boolean);
 return `<div class="focus10 level-${level}"><div class="line10"><div class="pill10"><i></i>${term10(c,level)}</div><strong>${esc(d.name)}</strong><span>${reasons||words9(c,'Check coverage','Ver cobertura','Ver cobertura')}${gap}</span></div>
 <div class="line10"><span>${texts.join(' · ')}</span>${button('ten-why',words9(c,'Why this level','Ver motivos','Ver motivos')+(c.why10?' −':' +'),'Evidence',!!c.why10)}</div></div>
 ${c.why10?evidence10(c):''}`
}
function evidence10(c){
 const d=c.d,f=d.focus,valid=current10(c);
 const summaries=[['Satellite heat',['NOAA-20','NOAA-21','MODIS']],['Agency reports',d.agency_sources||[]],['Boundary',Object.keys(d.health).filter(k=>/boundary/i.test(k))],['Wind alignment',['Weather']],['PM2.5 forecast',['Air']]];
 return `<section class="why10"><div class="rooms9">${summaries.map(([label,names])=>`<article><b>${label}</b>${names.length?names.map(k=>row(esc(k),valid&&c.usable(k)?c.date(d.health[k].stamp):'—')).join(''):'<small>—</small>'}</article>`).join('')}
 <article><b>PM2.5</b>${(d.room_quality||[]).map(r=>row(esc(r.name),valid?esc(r.status):'—')).join('')||'—'}</article></div>
 <small>${words9(c,'Active detector → alarm. Inner report, active warning, sustained or paired particles → priority. Other indicators → watch. Missing coverage stays visible. Muted cells remain on the dashboard.','Detector activo → alarma. Informe interior, aviso o partículas persistentes o coincidentes → prioridad. Otros indicios → vigilancia. Las celdas silenciadas siguen visibles.','Detector ativo → alarme. Relatório interno, aviso ou partículas persistentes ou coincidentes → prioridade. Outros indícios → atenção. Células silenciadas permanecem visíveis.')}</small></section>`
}
function chart10(rows,limit,at,hours=24){
 if(!rows?.length)return '';
 const max=Math.max(limit||1,...rows.map(x=>x[1])),end=at||rows.at(-1)[0],px=t=>240-(end-t)/(15*hours),py=v=>48-44*v/max;
 let path='';
 rows.forEach(([t,v],i)=>{path+=(i&&t-rows[i-1][0]<=1800?'L':'M')+px(t)+' '+py(v)+' '});
 return `<svg class="spark10" viewBox="0 0 240 52" role="img" aria-label="PM2.5 · ${hours} h"><path d="M0 ${py(limit)}H240" stroke="var(--amber)" stroke-dasharray="4 3"/><path d="${path}" fill="none" stroke="var(--accent)" stroke-width="2"/>${rows.map(([t,v])=>`<circle cx="${px(t)}" cy="${py(v)}" r="1.35" fill="${v>=limit?'var(--amber)':'var(--accent)'}"/>`).join('')}</svg>`
}
function room10(c,r){
 if(!r.spark)return '';
 return chart10(r.spark,r.limit)+row('Peak · µg/m³',r.peak==null?'—':c.fmt(r.peak))+row('Above threshold',Math.round(r.elevated/60)+' min')+row('Observed',Math.round(r.coverage/60)+' min')+`<small>${c.d.retention||7} d · ${r.limit} µg/m³</small>`+
 (r.history.length?`<details><summary>Recent episodes</summary>${r.history.map(v=>row(c.date(v.start),Math.round((v.end-v.start)/60)+' min')).join('')}</details>`:'')
}
function household10(c){
 const d=c.d,f=d.focus;if(!f)return '';
 const active=current10(c),names=(f.possible||[]).map(v=>esc(d.room_quality[v.index]?.name)+' · +'+Math.round(v.lag/60)+' min');
 return `<section class="why10"><div class="mast8"><b class="eyebrow">Equipment readiness</b><span>${f.maintenance?esc(f.maintenance)+' · '+(f.due?'Review due':'Scheduled'):'No review scheduled'}</span></div>
 <div class="rooms9">${f.equipment.map(r=>`<article><div class="mast8"><b>${esc(r.name)}</b><strong>${r.status==='last_alarm'?term10(c,'last_alarm'):active?esc(r.status):'—'}</strong></div><small>${esc(r.kind)} · ${r.value!=null?r.value+'% · ':''}${c.date(r.at)}</small></article>`).join('')||'<small>Add compatible Home Assistant entities under integration options.</small>'}</div>
 <b>${term10(c,'possible_infiltration')}</b><p>${active&&names.length?names.join(' / '):'—'}</p>
 <small>${words9(c,'Sustained outdoor PM2.5 followed by indoor PM2.5 within two hours. Wind, overhead smoke and forecasts are separate clues. Cooking, dust and other sources remain possible.','PM2,5 exterior persistente seguido del interior en dos horas. Viento, humo y previsiones son indicios separados. Puede haber otras fuentes.','PM2,5 externo persistente seguido do interno em duas horas. Vento, fumaça e previsões são indícios separados. Outras fontes são possíveis.')}</small></section>`
}
function lifetime10(c,r){
 const life=c.d.lifecycles?.[r.id];if(!life)return '';
 const pts=c.d.points.filter(p=>r.matches?.includes(p.group)).sort((a,b)=>a.t-b.t);
 return `<details id="life10" class="invest9"><summary>Agency history · ${c.date(life.first)} → ${c.date(life.last)}</summary>
 ${row('Closest mapped edge',life.closest==null?'—':c.distance(life.closest)+' · '+c.date(life.closest_at))}
 ${life.changes.map(([t,k,v])=>row(c.date(t)+' · '+esc(k),k==='boundary'?c.distance(v):esc(v))).join('')}
 ${row('Nearby heat',pts.length?c.date(pts[0].t)+' → '+c.date(pts.at(-1).t):'—')}
 ${row('Instruments',esc([...new Set(pts.map(x=>x.source))].join(' + '))||'—')}
 <small>Nearby heat and particles cannot be attributed to this incident.</small></details>`
}
function outlook10(c){
 const d=c.d;if(!d.models||!d.outlook?.length)return '';
 const fresh=current10(c),wind=fresh&&c.usable('Weather'),air=fresh&&c.usable('Air');
 const rows=d.outlook.slice(0,48),max=Math.max(d.threshold||35,...rows.map(r=>r.pm||0));
 return `<section class="forecast10"><div class="mast8"><b class="eyebrow">48 h · ${words9(c,'Wind and particles','Viento y partículas','Vento e partículas')}</b><small>${esc(d.zone)} · PM2.5 µg/m³</small></div>
 <div class="ribbon10">${rows.map((r,i)=>{const w=wind&&d.Weather.find(v=>v.t===r.t),pm=air?r.pm:null;
 const note=c.date(r.t)+' · '+(w?compass(w.wind_direction_10m):'—')+' · '+(pm??'—');
 return `<button data-do="ten-hour-${i}" title="${esc(note)}" aria-label="${esc(note)}" class="${!wind||r.aligned==null?'gap':r.aligned?'align':'other'}" style="--pc:${pm!=null?Math.max(3,pm*100/max):0}%"><span>${i%4===0&&w?compass(w.wind_direction_10m):''}</span><i></i></button>`}).join('')}</div><div class="hours"><span>0 h</span><span>+12 h</span><span>+24 h</span><span>+36 h</span><span>+48 h</span></div>
 <small>Each hour assumes recent heat persists. Amber shows wind alignment, teal shows no alignment, grey means missing. Bar height shows modelled PM2.5.</small></section>`
}
function navigate10(c,direction){
 const t=c.cursor||c.now,cut=c.now-c.hours*3600;
 const stamps=[...c.source18.points.flatMap(p=>c.known12?editions181(p).map(x=>x.received):[p.t]),...c.source18.reports.flatMap(r=>(r.history||[]).map(row=>row[0])),...(c.source18.milestones||[]).map(m=>m.t)].filter(x=>x>=cut&&x<=c.now&&direction*(x-t)>0);
 c.stop();c.seek(stamps.length?(direction>0?Math.min(...stamps):Math.max(...stamps)):direction>0?c.now:cut)
}
function replay10(c,t){
 const d=c.d;
 const source=(d.points||[]).filter(p=>(c.known12?p.received:p.t)===t).map(p=>esc(p.source)).join(' · ');
 const changes=d.reports.flatMap(r=>(r.history||[]).filter(v=>v[0]===t).map(v=>esc(r.name)+' · '+esc(v[1])));
 const a=d.archive?.find(v=>v.t<=t&&v.t+3600>t);
 const samples=(d.measurements?.indoor||[]).filter(r=>r[0]<=t&&t-r[0]<86400);
 return `<div class="film10"><div class="mast8"><b>${c.date(t)} · ${esc(d.zone)}</b><small>${source} ${changes.join(' · ')} ${(d.milestones||[]).filter(m=>m.t===t).map(m=>eventName9(c,m.kind)).join(' · ')}</small></div>
 <div class="grid8"><div>${row('Wind from',a?compass(a.wind_direction_10m):'—')}${row('Indoor',particle(c,sampleAt(c,'indoor',t)?.[1]))}${row('Outdoor',particle(c,sampleAt(c,'outdoor',t)?.[1]))}</div>
 <div>${samples.length?chart10(samples,d.threshold||35):'—'}<small>Indoor · PM2.5 · 24 h</small></div></div></div>`
}
function tools10(c){
 return `<details id="opacity10" class="strip"><summary>Layer opacity</summary><div class="rooms9">${['Heat','Agency','Smoke','Wind'].map((name,i)=>`<label>${name} <input type="range" min="15" max="100" data-alpha="${i}" value="${c.alpha10[i]}" aria-label="${name} opacity"></label>`).join('')}</div>${button('ten-store','Remember layers','Remember layers')} ${button('ten-reset','Reset layers','Reset layers')} <small>${esc(c.notice10||'')}</small></details>`
}
function prefs10(c,op){
 const keys=['heat','showReports','showSmoke','rings','wind','corridor','confidence'];
 const name='fwg-layer-1-'+(c.h.user?.id||'demo')+'-'+c.idPlace;
 try{
 if(op==='reset'){localStorage.removeItem(name);c.alpha10=[100,100,100,100];for(const k of keys)c[k]=c.settings[k]??true;c.notice10='Defaults restored';return}
 if(op==='store'){localStorage.setItem(name,JSON.stringify({alpha:c.alpha10,...Object.fromEntries(keys.map(k=>[k,c[k]]))}));c.notice10='Saved on this browser';return}
 const data=JSON.parse(localStorage.getItem(name)||'{}');
 if(data.alpha?.length===4&&data.alpha.every(n=>Number.isFinite(n)&&n>=15&&n<=100))c.alpha10=data.alpha;
 for(const k of keys)if(typeof data[k]==='boolean')c[k]=data[k]
 }catch{c.notice10='Browser storage unavailable'}
}

// Evidence panels share the card's data and theme. No map tiles or API requests.
function words9(c,en,es,pt){
 const lang=c.h.language||'en';
 return lang.startsWith('es')?es:lang.startsWith('pt')?pt:en
}
function brief9(c,wall=false){
 const d=c.d,b=d.brief,ok=b&&c.online&&c.now>=b.at&&c.now-b.at<180,nearest=c.points.reduce((a,p)=>!a||p.km<a.km?p:a,null);
 const groupCount=new Set(c.points.map(p=>p.group||p.id)).size;
 const multi=ok&&c.complete&&!d.limited?b.multiple:'—';
 const active=d.reports.filter(r=>!r.out&&!r.missing&&c.usable(r.agency)&&(!r.expires||r.expires>c.now));
 const win=d.windows?.find(x=>x.end>c.now);
 const sentence=!c.online?'Disconnected · last known data':nearest?
 words9(c,`${groupCount} heat groups in 24 h. Nearest observation ${c.distance(nearest.km)} ${compass(nearest.deg)}.`,`${groupCount} grupos de calor en 24 h. Observación más cercana a ${c.distance(nearest.km)} ${compass(nearest.deg)}.`,`${groupCount} grupos de calor em 24 h. Observação mais próxima a ${c.distance(nearest.km)} ${compass(nearest.deg)}.`):c.complete&&!d.limited?'No recent heat in range':'Partial satellite coverage';
 const delta=ok&&b.comparable&&c.complete?b.recent-b.previous:null;
 const clock=new Date(c.now*1000).toLocaleTimeString(c.h.language,{hour:'2-digit',minute:'2-digit',timeZone:d.zone});
 if(!c.visit||!c.visit.key.endsWith("-"+c.idPlace))digest(c);
 const marks=(d.milestones||[]).filter(x=>c.visit?.since&&x.t>c.visit.since);
 const context=win&&ok&&c.usable('Weather')?c.date(win.start,false)+' – '+c.date(win.end,false):'—';
 const agency=(d.agency_sources||[]).some(k=>c.usable(k))||active.length;
 return `<section class="brief9 ${wall?'screen9':''}">
 <div class="mast8"><b class="eyebrow">${wall?esc(d.name):words9(c,'Property briefing','Resumen local','Resumo local')}</b><span>${clock} · ${esc(d.zone)}</span></div>
 <h2>${sentence}</h2>
 <div class="tiles9">
 ${[[multi,'Multi-satellite groups','timeline'],[delta==null?'—':(delta>0?'+':'')+delta,'Heat change · 6 h','timeline'],[agency?active.length+(d.reports_limited||d.boundary_gap||d.agency_sources?.some(k=>!c.usable(k))?'+':''):'—','Agency reports','incidents'],[ok&&Object.values(b.facts).some(v=>v!=null)?b.count+' / '+Object.values(b.facts).filter(v=>v!=null).length:'—','Smoke indicators','air']].map(([v,k,id])=>button('view9-'+id,'<strong>'+v+'</strong><span>'+k+'</span>',k)).join('')}
 </div>
 <div class="mast8"><div><small>Possible wind alignment</small><b class="stamp9">${context}</b></div><div><small>Last refresh</small><b class="stamp9">${c.date(d.updated)}</b></div>${button('nine-wall',wall?'Exit wall display':'Wall display','Wall display',wall)}</div>
 <small>${words9(c,'Heat is unconfirmed. Indicators are independent observations and estimates. Missing data cannot establish safety.','Calor sin confirmar. Los indicadores son observaciones y estimaciones independientes. La falta de datos no garantiza seguridad.','Calor não confirmado. Os indicadores são observações e estimativas independentes. Dados ausentes não garantem segurança.')}</small>
 ${changes10(c)}${marks.length?`<div class="marks">${marks.slice(0,4).map(m=>`<span>${c.date(m.t)} · ${eventName9(c,m.kind)}</span>`).join('')}</div>`:''}
 </section>`
}
function eventName9(c,key){
 if(terms10[key])return term10(c,key);
 const names={multi_satellite:['Multi-satellite group','Grupo multisatélite','Grupo multissatélite'],heat_increase:['More heat detections','Más detecciones de calor','Mais detecções de calor'],air_return:['Near baseline','Cerca del nivel habitual','Perto do nível habitual'],smoke_stronger:['More smoke indicators','Más indicios de humo','Mais indícios de fumaça'],smoke_weaker:['Fewer smoke indicators','Menos indicios de humo','Menos indícios de fumaça'],warning_cancelled:['Warning cancelled','Aviso cancelado','Alerta cancelado'],essential_loss:['Satellite coverage lost','Pérdida de cobertura','Perda de cobertura']};
 return names[key]?words9(c,...names[key]):esc(key)
}
function signals9(c){
 const d=c.d,b=d.brief;
 if(!b)return '';
 const usable=c.online&&c.now>=b.at&&c.now-b.at<180;
 return `<section class="lab8"><div class="mast8"><b class="eyebrow">Smoke indicators</b><small>${c.date(b.at)}</small></div>
 <div class="tiles9">${Object.keys(b.facts).map(k=>{
 const value=usable?b.facts[k]:null;
 return `<div><strong>${value==null?'—':value?'●':'○'}</strong><b>${({wind:'Wind alignment',outdoor:'Outdoor sensor',model:'PM2.5 forecast',plume:'Overhead plume'})[k]}</b><small>${value==null?'Unavailable':value?'Present':'Not indicated'}</small></div>`}).join('')}</div>
 <p>${words9(c,'The sensor and model are compared with your PM2.5 threshold. Wind alignment requires recent satellite heat. An overhead plume may remain aloft. The count is not a probability.','El sensor y el modelo se comparan con tu umbral de PM2,5. La alineación exige calor reciente. El humo puede quedar en altura. El recuento no es una probabilidad.','Sensor e modelo são comparados ao limite de PM2,5. O alinhamento exige calor recente. A fumaça pode ficar em altitude. A contagem não é uma probabilidade.')}</p></section>`
}
function roomDesk9(c){
 const rooms=c.d.room_quality||[];
 if(!rooms.length)return '';
 return `<section class="lab8"><div class="mast8"><b class="eyebrow">Room comparison</b><small>PM2.5 · µg/m³</small></div><div class="rooms9">${rooms.map(r=>{
 const status=!c.online?'Disconnected':!current10(c)?'stale':r.at&&c.now-r.at>1800?'stale':r.status;
 const valid=status==='current'&&current10(c);
 return `<article><div class="mast8"><b>${esc(r.name)}</b><small>${esc(status)}</small></div><strong>${valid?c.fmt(r.value):'—'}</strong>
 ${room10(c,r)}${row('Typical this hour',r.baseline!=null?c.fmt(r.baseline):'—')}
 ${row('Prior days',r.days)}
 ${row('Last return',valid&&r.returned?c.date(r.returned.t)+' · '+Math.round(r.returned.duration/60)+' min':'—')}
 ${valid&&r.since?row('Above baseline since',c.date(r.since)):''}
 <small>${c.date(r.at)}</small></article>`}).join('')}</div>
 <small>${words9(c,'Local-hour median from at least three prior days. A constant signal needs review. Return timing requires three samples near baseline and cannot establish safety.','Mediana de la hora local de al menos tres días anteriores. Revisa las lecturas constantes. El retorno requiere tres muestras cercanas al nivel habitual y no garantiza seguridad.','Mediana da hora local de pelo menos três dias anteriores. Verifique leituras constantes. O retorno exige três amostras perto do nível habitual e não garante segurança.')}</small></section>`
}
function evolution9(c){
 const b=c.d.brief;
 if(!b||!b.groups.length)return '';
 return `<section class="activity9"><div class="mast8"><b class="eyebrow">Observed activity</b><small>4 × 3 h · ${c.date(b.at)}</small></div>
 <div class="scroll9">${b.groups.slice(0,12).map(r=>{
 const peak=Math.max(1,...r.bins);
 const p=c.d.points.find(x=>(x.group||x.id)===r.id);
 const ok=c.online&&c.complete&&b.comparable&&c.now>=b.at&&c.now-b.at<180;
 return `<div class="evo9"><div><b>${p?c.distance(p.km)+' '+compass(p.deg):'—'}</b><small>${c.date(r.last)} · ${esc(p?.conf??'—')}</small></div>
 <div class="bars9">${r.bins.map(v=>`<span style="--v:${v*100/peak}%">${v}</span>`).join('')}</div>
 <div><b>${ok?esc(r.trend):'limited'}</b><small>${esc(r.feeds.join(' + ')||'—')}</small></div></div>`}).join('')}</div>
 <small>${words9(c,'Group counts in completed windows. Instruments listed for the last six hours. Counts vary with overpasses and do not measure spread, growth or extinction.','Recuentos en intervalos completos. Instrumentos de las últimas seis horas. Los recuentos varían con los pasos y no miden propagación, crecimiento ni extinción.','Contagens em janelas completas. Instrumentos das últimas seis horas. Os valores variam com as passagens e não medem propagação, crescimento ou extinção.')}</small></section>`
}
function investigate9(c,r){
 const d=c.d,t=c.invest9||c.now,frames=seriesFor(c,r.id).filter(x=>x.t<=t),f=frames.at(-1);
 const hit=(r.history||[]).filter(h=>h[0]<=t).at(-1);
 const points=d.points.filter(p=>r.matches?.includes(p.group)&&p.t<=t&&t-p.t<21600);
 const weather=d.archive?.find(x=>x.t<=t&&t<x.t+3600);
 const log=(d.decisions||[]).filter(x=>x.t<=t&&x.event.endsWith(':'+r.id)).slice(-3);
 const hours=24*(d.retention||7);
 return `<article class="invest9"><div class="mast8"><b>Evidence at selected hour</b><span>${c.date(t)}</span></div>
 <div class="marks">${[48,24,12,6,1,0].filter(h=>h<=hours).map(h=>button('nine-time-'+h,h?'−'+h+' h':'Now',h?'−'+h+' h':'Now',h===c.shift9)).join('')}${button('nine-sync','Open replay','Open replay')}</div>
 <div class="grid8"><div>${row('Last agency state',esc(hit?.[1]||'—'))}${row('Last archived edge',f?.edge!=null?c.distance(f.edge)+' · '+c.date(f.t):'—')}${row('Nearby heat · 6 h',points.length||'—')}</div>
 <div>${row('Wind from',weather?compass(weather.wind_direction_10m):'—')}${row('Outdoor',particle(c,sampleAt(c,'outdoor',t)?.[1]))}${row('Indoor',particle(c,sampleAt(c,'indoor',t)?.[1]))}</div></div>
 ${log.map(v=>row(c.date(v.t)+' · '+esc(v.event),esc(v.result))).join('')||'<small>No retained routing record</small>'}
 </article>`
}
function health9(c){
 const d=c.d;
 return `<section class="lab8"><div class="mast8"><b class="eyebrow">Phone service health</b><small>${d.simulation?.length||0} · Companion</small></div>
 <div class="rooms9">${(d.simulation||[]).map(p=>{
 const r=d.device_health?.[p.history_number]||{};
 const cooling=(d.cooling||[]).find(x=>x.device===p.history_number);
 return `<article><b>Device ${p.history_number||p.number}</b>${row('Service accepted',r.accepted||0)}${row('Service error',r.failed||0)}${row('Excluded',r.excluded||0)}${row('Duplicates',r.duplicates||0)}${row('Active cooldowns',cooling?.count||0)}
 <small>${esc(r.last||'—')} · ${c.date(r.at)}</small></article>`}).join('')||'<p>Phone delivery off</p>'}</div>
 <div class="mast8"><b>Routing replay</b><select id="trial17" aria-label="Preview policy"><option value="">Current rules</option><option value="day">Trial · inner zone</option><option value="night">Trial · inner zone with quiet exception</option></select>${c.editable?button('nine-replay','Estimate volume','Estimate volume'):''}</div>
 <small>Trials use all configured recipients, or simulated device 0 when none. No policy changes. </small><small>${words9(c,'Current recipients, zone preferences, watch rules and quiet hours applied to captured zone, heat and wind events. Historical snoozes apply. Simulated acceptance starts a cooldown. No delivery or automation.','Destinatarios, zonas, seguimiento y silencio actuales para zonas, calor y viento registrados. Se respetan pausas históricas. La aceptación simulada inicia un intervalo. Sin avisos ni automatizaciones.','Destinatários, zonas, regras e silêncio atuais para zonas, calor e vento registrados. Pausas históricas são respeitadas. A aceitação simulada inicia um intervalo. Sem envio nem automações.')}</small>
 ${c.result9?`<p id="estimate17">${c.result9.filter(r=>r.reason==="Would advise").length} eligible device events / ${c.result9.length} retained decisions · ${c.trial17==='night'?'inner zone with quiet exception':c.trial17?'inner zone trial':'current rules'} · reminder cap ${c.d.pulse?.repeat||"unchanged"}. Grouping and delivery may reduce this.</p><div class="scroll9">${c.result9.map(r=>row(c.date(r.t)+' · '+esc(r.key)+' · #'+r.device,esc(r.reason))).join('')||'No retained routing record'}</div>`:''}</section>`
}
const provider9={
 US:['US NIFC','Agency · US','https://www.nifc.gov/'],CA:['Canadian Wildland Fire Information System','Federal + BC','https://cwfis.cfs.nrcan.gc.ca/'],AU:['Australia','NSW · QLD · SA · WA','https://www.rfs.nsw.gov.au/'],NZ:['Fire and Emergency NZ','Public reports','https://www.fireandemergency.nz/incidents-and-news/incident-reports/'],PT:['IPMA','Regional fire risk','https://api.ipma.pt/'],BR:['INPE GOES-19','Previous UTC day','https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/'],ZA:['AFIS','Account required','https://www.afis.co.za/afisapi/']
};
const resources9=[
 ['Alberta','Wildfire maps and data','https://www.alberta.ca/wildfire-maps-and-data'],
 ['ACT','Public reports','https://esa.act.gov.au/be-emergency-ready/warnings-alerts'],
 ['EFFIS','Regional fire risk','https://forest-fire.emergency.copernicus.eu/downloads-instructions'],
 ['Victoria','Access by request','https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed'],
 ['Tasmania','Public reports','https://alert.tas.gov.au/'],
 ['Northern Territory','Public reports','https://pfes.nt.gov.au/fire-and-rescue-service/fire-incident-map'],
 ['MeteoGate','Account required','https://api.meteoalarm.org/']
];
function catalogue9(c){
 const d=c.d,layer=c.cover9||'heat',chosen=c.country9||d.country;
 const eligible=k=>layer==='heat'||layer==='reports'&&['US','CA','AU'].includes(k)||layer==='smoke'&&['US','CA','MX'].includes(k)||layer==='weather';
 const item=provider9[chosen],actual=chosen===d.country?Object.entries(d.health).filter(([,h])=>current8(h,c.online,c.now)).map(([k])=>k):[];
 const path=r=>'M'+r.map((v,i)=>(i%2?90-v:v+180).toFixed(2)).join(' ')+'Z';
 const links=([name,detail,url])=>row(`<a target="_blank" rel="noopener noreferrer" href="${url}">${esc(name)} ↗</a>`,esc(detail));
 const names=Object.keys(borders).filter(k=>/^[A-Z]{2}$/.test(k));
 const regions=new Intl.DisplayNames([c.h.language||'en'],{type:'region'});
 return `<section class="lab8 atlas9"><div class="mast8"><b class="eyebrow">Coverage atlas</b><div class="marks">${['heat','reports','weather','smoke'].map((k,i)=>button('nine-layer-'+k,['Satellite heat','Agency reports','Weather','Smoke forecast'][i],['Satellite heat','Agency reports','Weather','Smoke forecast'][i],k===layer)).join('')}</div></div>
 <div class="grid8"><svg viewBox="0 0 360 180" role="img" aria-label="Coverage atlas">${names.map(k=>`<path data-land="${k}" class="${k===chosen?'picked9':eligible(k)?'yes9':''}" d="${borders[k].map(path).join('')}"><title>${esc(regions.of(k))}</title></path>`).join('')}</svg>
 <article><select aria-label="Country coverage" class="country9">${names.sort((a,b)=>regions.of(a).localeCompare(regions.of(b))).map(k=>`<option value="${k}" ${k===chosen?'selected':''}>${esc(regions.of(k))}</option>`).join('')}</select>
 <h3>${esc(chosen)} · ${eligible(chosen)?'Potential coverage':'No integrated layer'}</h3>
 ${row('Air quality','Optional Open-Meteo · local HA sensors')}
 ${row('Warning inputs','Local CAP via Home Assistant')}
 ${chosen===d.country?row('This place · current sources',esc(actual.join(' · ')||'None verified')):'<small>Directory only. No feed request.</small>'}
 <small>${({heat:'NASA FIRMS · VIIRS / MODIS',reports:'Regional agency coverage varies within countries.',weather:'Open-Meteo · optional model',smoke:'ECCC · fixed regional map'})[layer]}</small>
 ${item?links(item):''}<small>${words9(c,'Catalogue only. Check live sources for your place. Country shading cannot guarantee coverage.','Solo catálogo. Comprueba las fuentes locales. El sombreado no garantiza cobertura.','Apenas catálogo. Confira as fontes locais. O destaque não garante cobertura.')}</small></article></div>
 <details id="directory9"><summary>Regional references</summary>${[...resources9,...Object.values(provider9)].map(links).join('')}</details>
 <h3>Provider performance</h3><div class="scroll9">${Object.entries(d.health).map(([k,m])=>{
 const stats=d.health_log?.[k],lic=['NOAA-20','NOAA-21','MODIS'].includes(k)?'NASA FIRMS':/Weather|Air|Route/.test(k)?'Open-Meteo · non-commercial':/Discovery|Station|OpenAQ/.test(k)?'OpenAQ · station licence':'Agency terms';
 return `<div class="evo9"><div><b>${esc(k)} · ${c.usable(k)?'Current':'Unavailable'}</b><small>${lic}</small></div><div>${stats?c.fmt(100*stats.usable/stats.checks)+'% · '+stats.checks:'—'}<small>Usable checks</small></div><div>${m.ms==null?'—':c.fmt(m.ms)+' ms'}<small>${Math.round(m.interval/60)} min · ${m.requests??'—'} requests</small></div></div>`}).join('')}</div></section>`
}
async function action9(c,id){
 if(id==='nine-wall'){c.wall9=!c.wall9;c.view='overview';c.cursor=null;c.stop()}
 if(id.startsWith('view9-')){c.wall9=false;return c.action('view-'+id.slice(6))}
 if(id.startsWith('nine-layer-'))c.cover9=id.slice(11);
 if(id.startsWith('nine-time-')){c.shift9=+id.slice(10);c.invest9=c.now-c.shift9*3600}
 if(id==='nine-sync'){c.view='timeline';c.stop();return c.seek(c.invest9||c.now)}
 if(id==='nine-replay'){
  const place=c.idPlace,trial=c.shadowRoot.querySelector('#trial17')?.value;
  try{
   const result=c.h.demo?[{key:'Demo 17',t:c.now-2700,device:1,reason:'Quiet hours'}]:await c.h.callWS({type:'ha_fire_watch_global/simulate',entity_id:place,...(trial?{trial17:trial}:{})});
   if(c.idPlace!==place)return;
   c.trial17=trial;c.result9=result.reverse()
  }catch{c.problem='Simulation unavailable'}
 }
 c.draw()
}

function sites(c){
 const stats=c.all.map((e,i)=>{
  const d=e.attributes.fwg;
  const ready=c.h.connected!==false&&e.state!=='unavailable';
  const good=k=>current8(d.health[k],ready,c.now);
  const feeds=['NOAA-20','NOAA-21','MODIS'].filter(good).length;
  const heat=d.points.filter(p=>p.t<=c.now&&p.t>c.now-86400&&good(p.source));
  const near=Math.min(...heat.map(p=>p.km));
  const reports=(d.reports||[]).filter(r=>!r.missing&&!r.out&&good(r.agency)&&(!r.expires||r.expires>c.now)).length;
  const local=new Intl.DateTimeFormat(c.h.language,{timeZone:d.zone,hour:'2-digit',minute:'2-digit'}).format(new Date(c.now*1000));
  const alarm=d.alarms?.some(id=>c.h.states[id]?.state==='on'),partial=d.agency_sources?.some(k=>!good(k))||d.reports_limited||d.boundary_gap;
  const urgent=(ready&&d.regional_warning?.expires>c.now)||d.warnings?.some(r=>good("NWS")&&r.expires>c.now)||d.wa?.some(r=>good("WA")&&(!r.expires||r.expires>c.now));
  const rank=alarm?6:urgent?5:reports?4:!ready?3:heat.length?2:partial||feeds<3?1:0;
  const reason=['No priority signal','Coverage gap','Satellite heat','Offline','Agency report','Official warning','Detector report'][rank];
  return {rank,near,feeds,card:`<article class="place"><div class="row"><b class="eyebrow">${esc(d.country)} · ${local}</b><span>${feeds}/3 feeds</span></div>
  <h2>${esc(d.name)}</h2><b>${reason}</b> · <small>${esc(d.zone)} · ${c.distance(d.radius)} radius</small>
  ${row('Satellite heat',feeds?heat.length+(feeds<3||d.limited?' +':''):'Unknown')}
  ${row('Nearest',Number.isFinite(near)?c.distance(near):'—')}
  ${row('Agency reports',Object.keys(agencyLinks).some(good)?(partial?reports+' · incomplete':reports):'—')}
  ${row('Feed issues',ready?esc(Object.keys(d.health).filter(k=>!good(k)).join(', ')||'None reported'):'Offline')}
  ${button('site-'+i,'Open place ↗','Open monitoring place')}</article>`}
 });
 return `<section class="horizon"><span class="eyebrow">Network overview</span><h2>${stats.length} monitored · ${stats.filter(s=>s.feeds===3).length} with all satellite feeds current</h2><small>Clocks use each place’s time zone. Counts may overlap.</small></section><section class="cards">${stats.sort((a,b)=>b.rank-a.rank||a.near-b.near).map(s=>s.card).join('')}</section>`
}
function safety(c){
 const d=c.d;
 return `<section class="dual"><article><span class="eyebrow">Detector reports</span>
 ${(d.alarms||[]).map(id=>{
 const s=c.h.states[id],age=c.now-Date.parse(s?.last_reported||s?.last_updated)/1000;
 return row(esc(s?.attributes.friendly_name||id),s?.state==='on'?'ALARM · '+c.date(c.now-age):c.h.connected!==false&&s?.state==='off'&&age<=86400&&age>=-60?'Off · '+c.date(c.now-age):'Check source')
 }).join('')||'<p>No physical alarms mapped</p>'}
 </article><article><span class="eyebrow">Battery reports</span>
 ${(d.batteries||[]).map(id=>{
 const s=c.h.states[id],age=c.now-Date.parse(s?.last_reported||s?.last_updated)/1000;
 return row(esc(s?.attributes.friendly_name||id),c.h.connected!==false&&s?.attributes.unit_of_measurement==='%'&&s.state.trim()!==''&&+s.state>=0&&+s.state<=100&&age>=-60&&age<=86400?c.fmt(+s.state)+'% · '+c.date(c.now-age):'Check source')
 }).join('')||'<p>Map battery entities in integration options.</p>'}</article></section>`
}
function trends(c){
 const archive=new Map((c.d.archive||[]).map(s=>[s.t,s.pm]));
 const samples=new Map();
 for(const [t,v] of c.d.indoor_log||[])samples.set(Math.floor(t/3600)*3600,v);
 const rows=Array.from({length:48},(_,i)=>{const t=(Math.floor(c.now/3600)-23+i)*3600;return [t,samples.get(t),archive.get(t)]});
 const peak=Math.max(1,...rows.flatMap(r=>r.slice(1)).filter(Number.isFinite));
 return `<section class="horizon"><span class="eyebrow">PM2.5 · 24 hours · µg/m³</span><div class="trend">${rows.map(([t,a,b])=>`<span title="${c.date(t)} · ${a??'—'} / ${b??'—'}">${[a,b].map(v=>`<i style="height:${v==null?0:Math.max(3,100*v/peak)}%"></i>`).join('')}</span>`).join('')}</div><small>Left bar · last indoor sample per hour　 /　 Right bar · archived outdoor model. Blank means missing.</small></section>`
}
const phrases8=[
['Property archive','Archivo del lugar','Histórico do local'],
['Seasonal comparison','Comparación estacional','Comparação sazonal'],
['Waiting for complete weeks','Esperando semanas completas','Aguardando semanas completas'],
['Prior weekly median','Mediana semanal anterior','Mediana semanal anterior'],
['Comparable weeks','Semanas comparables','Semanas comparáveis'],
['Last 7 days','Últimos 7 días','Últimos 7 dias'],
['Today','Hoy','Hoje'],['Bookmark','Guardar','Salvar'],['Remove bookmark','Eliminar marcador','Remover favorito'],
['Export JSON ↓','Exportar JSON ↓','Exportar JSON ↓'],
['Alert replay','Simulación de avisos','Simulação de avisos'],
['Run replay','Simular','Simular'],['Local simulation only','Solo simulación local','Apenas simulação local'],
['Decision history','Historial de decisiones','Histórico de decisões'],
['Heat radius · km','Radio de calor · km','Raio de calor · km'],
['Outdoor · µg/m³','Exterior · µg/m³','Externo · µg/m³'],
['Cooldown · min','Intervalo · min','Intervalo · min'],
['Quiet from','Silencio desde','Silêncio a partir de'],['Quiet until','Silencio hasta','Silêncio até'],
['Test two sample rules against retained heat and outdoor readings. No notifications, automations or settings changes.','Prueba dos reglas con datos históricos de calor y aire exterior. No se envían avisos ni se cambian automatizaciones o ajustes.','Teste duas regras com dados históricos de calor e ar externo. Sem avisos, automações ou mudanças de configuração.'],
['Heat','Calor','Calor'],['Agency','Organismo','Órgão'],['Indoor','Interior','Interno'],['Outdoor','Exterior','Externo'],
['Observation history','Historial de observaciones','Histórico de observações'],
['Heat detections · * incomplete · — missing · shading relative to visible peak','Detecciones de calor · * incompleto · — sin datos · color según máximo visible','Detecções de calor · * incompleto · — sem dados · cor relativa ao pico visível'],
['Quiet hours','Horas de silencio','Horário de silêncio'],['Cooldown','Intervalo','Intervalo'],['Service accepted','Servicio aceptado','Serviço aceito'],['Service error','Error de servicio','Erro no serviço'],
['Nearest heat','Calor más cercano','Calor mais próximo'],['Wind · now','Viento · ahora','Vento · agora'],['PM2.5 · now','PM2,5 · ahora','PM2,5 · agora'],
['Heat · 24 h','Calor · 24 h','Calor · 24 h'],['Replay · 24 h','Reproducción · 24 h','Reprodução · 24 h'],
['Agency reports','Informes oficiales','Relatórios oficiais'],['Satellite heat','Calor satelital','Calor de satélite'],
['Monitoring zones','Zonas de vigilancia','Zonas de monitoramento'],['Inner','Interior','Interna'],['Middle','Intermedia','Intermediária'],['Outer','Exterior','Externa'],
['Connected','Conectado','Conectado'],['Disconnected','Desconectado','Desconectado'],['Feeds current','Fuentes actualizadas','Fontes atualizadas'],['Limited coverage','Cobertura limitada','Cobertura limitada'],
['Offline','Sin conexión','Sem conexão'],['Network overview','Resumen de lugares','Resumo dos locais'],['Feed issues','Problemas de datos','Problemas com fontes'],['Open place ↗','Abrir lugar ↗','Abrir local ↗'],
['Outdoor estimate','Estimación exterior','Estimativa externa'],['Forecasts off','Previsiones desactivadas','Previsões desativadas'],['Model unavailable','Modelo no disponible','Modelo indisponível'],
['Detector reports','Informes de detectores','Relatórios de detectores'],['Battery reports','Estado de baterías','Estado das baterias'],
['Place','Lugar','Local'],['Opening view','Vista inicial','Visualização inicial'],['Display units','Unidades','Unidades'],['Wall display','Pantalla mural','Painel de parede'],['Appearance','Apariencia','Aparência'],['Light','Claro','Claro'],['Dark','Oscuro','Escuro'],['High contrast','Alto contraste','Alto contraste'],['Follow Home Assistant','Usar tema de Home Assistant','Usar tema do Home Assistant'],['Default layers','Capas predeterminadas','Camadas padrão'],['Heat markers','Marcadores de calor','Marcadores de calor'],['Wind direction','Dirección del viento','Direção do vento'],['Reduce motion','Reducir movimiento','Reduzir movimento'],['First available','Primero disponible','Primeiro disponível'],
['Wind','Viento','Vento'],['Radius','Radio','Raio'],['Play','Reproducir','Reproduzir'],['Pause','Pausa','Pausa'],['Live','En directo','Ao vivo'],['Confidence','Confianza','Confiança'],['Local Fire Weather Index','Índice meteorológico local de incendios','Índice meteorológico local de incêndios'],
['No paired rises','Sin aumentos coincidentes','Sem aumentos pareados'],['Peak','Pico','Pico'],['Observed','Observado','Observado'],['Outside threshold','Fuera del umbral','Fora do limite'],['Would advise','Enviaría aviso','Enviaria aviso']
];
phrases8.push(...[
["Multi-satellite groups", "Grupos multisatélite", "Grupos multissatélite"],
["Heat change · 6 h", "Variación de calor · 6 h", "Variação de calor · 6 h"],
["Agency reports", "Informes oficiales", "Relatórios oficiais"],
["Smoke indicators", "Indicios de humo", "Indícios de fumaça"],
["Possible wind alignment", "Posible alineación del viento", "Possível alinhamento do vento"],
["Last refresh", "Última actualización", "Última atualização"],
["Wall display", "Panel mural", "Painel de parede"],
["Exit wall display", "Salir del panel mural", "Sair do painel de parede"],
["Wind alignment", "Alineación del viento", "Alinhamento do vento"],
["Outdoor sensor", "Sensor exterior", "Sensor externo"],
["PM2.5 forecast", "Previsión de PM2,5", "Previsão de PM2,5"],
["Overhead plume", "Columna en altura", "Pluma em altitude"],
["Unavailable", "No disponible", "Indisponível"],
["Present", "Presente", "Presente"],
["Not indicated", "Sin indicios", "Sem indícios"],
["Room comparison", "Comparar habitaciones", "Comparar cômodos"],
["Typical this hour", "Habitual a esta hora", "Típico neste horário"],
["Prior days", "Días anteriores", "Dias anteriores"],
["Last return", "Último retorno", "Último retorno"],
["Above baseline since", "Sobre el nivel habitual desde", "Acima do típico desde"],
["Observed activity", "Actividad observada", "Atividade observada"],
["limited", "datos limitados", "dados limitados"],
["more", "más", "mais"],
["fewer", "menos", "menos"],
["level", "estable", "estável"],
["current", "reciente", "recente"],
["constant", "constante", "constante"],
["stale", "desactualizado", "desatualizado"],
["missing", "sin datos", "sem dados"],
["range", "fuera de rango", "fora do intervalo"],
["invalid", "inválido", "inválido"],
["units", "revisar unidades", "verifique as unidades"],
["Evidence at selected hour", "Datos a la hora seleccionada", "Dados no horário selecionado"],
["Open replay", "Abrir reproducción", "Abrir reprodução"],
["Last agency state", "Último estado oficial", "Último estado oficial"],
["Last archived edge", "Último límite guardado", "Último limite salvo"],
["Nearby heat · 6 h", "Calor cercano · 6 h", "Calor próximo · 6 h"],
["Wind from", "Viento desde", "Vento de"],
["No retained routing record", "Sin registro de envío", "Sem registro de envio"],
["Phone service health", "Estado del servicio móvil", "Estado do serviço móvel"],
["Service accepted", "Servicio aceptado", "Serviço aceito"],
["Service error", "Error del servicio", "Erro do serviço"],
["Excluded", "Excluido", "Excluído"],
["Duplicates", "Duplicados", "Duplicados"],
["Active cooldowns", "Pausas activas", "Pausas ativas"],
["Phone delivery off", "Envíos desactivados", "Envios desativados"],
["Routing replay", "Simular envíos", "Simular envios"],
["Check current routing", "Comprobar reglas actuales", "Verificar regras atuais"],
["Coverage atlas", "Atlas de cobertura", "Atlas de cobertura"],
["Country coverage", "Cobertura por país", "Cobertura por país"],
["Potential coverage", "Posible cobertura", "Cobertura possível"],
["No integrated layer", "Sin capa integrada", "Sem camada integrada"],
["Regional references", "Referencias regionales", "Referências regionais"],
["Provider performance", "Rendimiento de las fuentes", "Desempenho das fontes"],
["Regional agency coverage varies within countries.", "La cobertura regional varía dentro de cada país.", "A cobertura regional varia dentro de cada país."],
["Public reports", "Informes públicos", "Relatórios públicos"],
["Account required", "Cuenta necesaria", "Requer conta"],
["Access by request", "Acceso bajo solicitud", "Acesso sob solicitação"],
["Regional fire risk", "Riesgo regional de incendio", "Risco regional de incêndio"],
["Previous UTC day", "Día UTC anterior", "Dia UTC anterior"],
["Partial satellite coverage", "Cobertura satelital parcial", "Cobertura parcial de satélites"],
["Disconnected · last known data", "Sin conexión · últimos datos", "Sem conexão · últimos dados"],
["No recent heat in range", "Sin calor reciente en el radio", "Sem calor recente no raio"],
["Would advise", "Se enviaría aviso", "Enviaria aviso"],
["Quiet hours", "Horas de silencio", "Horário de silêncio"],
["Zone disabled", "Zona desactivada", "Zona desativada"],
["Inward only", "Solo acercamiento", "Apenas aproximação"],
["Outside radius", "Fuera del radio", "Fora do raio"],
["Add compatible Home Assistant entities under integration options.", "Añade entidades compatibles de Home Assistant en las opciones.", "Adicione entidades compatíveis do Home Assistant nas opções."],
["Available 15-minute samples only. Regional particles can have many sources.", "Solo muestras disponibles de 15 minutos. Las partículas pueden tener varios orígenes.", "Apenas amostras disponíveis de 15 minutos. As partículas podem ter várias origens."],
["Both samples must exceed or meet the threshold, with at most 30 minutes between them.", "Las dos muestras deben alcanzar el umbral en un intervalo máximo de 30 minutos.", "Ambas as amostras devem atingir o limite em até 30 minutos."],
["Boundary snapshots only · A left, B right. Map differences do not establish fire spread. Exit comparison for heat and wind.", "Solo límites · A izquierda, B derecha. Las diferencias no demuestran propagación. Sal de la comparación para ver calor y viento.", "Apenas limites · A à esquerda, B à direita. As diferenças não demonstram propagação. Saia da comparação para ver calor e vento."],
["Change recipients, events and sound requests in integration options.", "Cambia destinatarios, eventos y sonidos en las opciones de integración.", "Altere destinatários, eventos e sons nas opções da integração."],
["Check agency guidance for current information.", "Consulta la información oficial actualizada.", "Consulte as orientações oficiais atuais."],
["Choose an indoor PM2.5 entity to build a local history.", "Elige una entidad interior de PM2,5 para crear el historial local.", "Escolha uma entidade interna de PM2,5 para criar o histórico local."],
["Clocks use each place’s time zone. Counts may overlap.", "Cada reloj usa la hora local. Los recuentos pueden solaparse.", "Cada relógio usa o horário local. Pode haver contagens repetidas."],
["Compare indicators separately. Neither alignment nor overhead smoke establishes ground-level exposure.", "Compara cada indicador por separado. Ni el viento alineado ni el humo en altura confirman exposición en superficie.", "Compare cada indicador separadamente. Nem o vento alinhado nem a fumaça em altitude confirmam exposição no solo."],
["Daily retained count peaks. Different observation coverage can change totals.", "Máximos diarios guardados. La cobertura puede alterar los totales.", "Máximos diários salvos. A cobertura pode alterar os totais."],
["Detection timestamps cannot establish overpass coverage.", "Las horas de detección no demuestran la cobertura de los satélites.", "Os horários das detecções não comprovam a cobertura dos satélites."],
["Direction only. Household, dust and other particle sources remain possible.", "Solo dirección. Las partículas pueden proceder del hogar, del polvo u otras fuentes.", "Apenas direção. As partículas podem vir da casa, da poeira ou de outras fontes."],
["Each hour assumes recent heat persists. Amber shows wind alignment, teal shows no alignment, grey means missing. Bar height shows modelled PM2.5.", "Se supone que persiste el calor reciente. Ámbar indica alineación, turquesa sin alineación y gris sin datos. La altura indica PM2,5 modelada.", "Pressupõe calor recente persistente. Âmbar indica alinhamento, verde-azulado sem alinhamento e cinza sem dados. A altura indica PM2,5 modelado."],
["Enable forecasts in integration settings for atmospheric context.", "Activa los pronósticos en los ajustes para obtener contexto atmosférico.", "Ative previsões nas configurações para obter contexto atmosférico."],
["Export includes version, aggregate counts, storage status and source availability. No coordinates, names, detector IDs or raw readings.", "Incluye versión, totales, almacenamiento y disponibilidad. Excluye coordenadas, nombres, identificadores y lecturas originales.", "Inclui versão, totais, armazenamento e disponibilidade. Exclui coordenadas, nomes, identificadores e leituras originais."],
["FRP is measured radiative power. Observation times and cloud cover can change counts. Neither trend establishes fire growth or extinction.", "FRP es potencia radiativa medida. Horarios y nubes afectan los recuentos. Las tendencias no confirman crecimiento ni extinción.", "FRP é potência radiativa medida. Horários e nuvens afetam a contagem. As tendências não confirmam crescimento nem extinção."],
["Fire Watch Global · Waiting for the selected monitoring place", "Fire Watch Global · Esperando el lugar seleccionado", "Fire Watch Global · Aguardando o local selecionado"],
["First saved alignment at least one hour ahead. Compares adjacent hourly means with two or more samples each. Coincidence does not identify smoke.", "Primera alineación guardada con una hora de antelación. Compara medias horarias consecutivas con dos o más muestras. La coincidencia no identifica humo.", "Primeiro alinhamento salvo com uma hora de antecedência. Compara médias horárias consecutivas com duas ou mais amostras. A coincidência não identifica fumaça."],
["For emergencies in the listed country. Check your physical location before calling, especially when watching a remote place.", "Para emergencias en el país indicado. Comprueba tu ubicación física antes de llamar, sobre todo al vigilar un lugar remoto.", "Para emergências no país indicado. Confira sua localização física antes de ligar, especialmente ao monitorar um local remoto."],
["Forecast only · check the source for regional interpretation.", "Solo pronóstico · consulta la fuente para interpretarlo en tu región.", "Apenas previsão · consulte a fonte para interpretação regional."],
["Groups with a detection within 5 km. Association does not confirm an origin or extent.", "Grupos con una detección a menos de 5 km. La asociación no confirma origen ni extensión.", "Grupos com uma detecção a até 5 km. A associação não confirma origem nem extensão."],
["Hypothetical release now from recent heat within 100 km. Each highlighted hour assumes continuous aligned surface winds. No plume, arrival or fire is confirmed.", "Emisión hipotética desde calor reciente a menos de 100 km. Cada hora marcada supone viento superficial alineado continuo. No confirma humo, llegada ni incendio.", "Emissão hipotética a partir de calor recente em até 100 km. Cada hora marcada supõe vento superficial alinhado contínuo. Não confirma fumaça, chegada nem incêndio."],
["Independent rules by observation time. Excludes actual delivery, provider delays and live multi-sample checks.", "Reglas independientes por hora de observación. Excluye envío, retrasos de fuentes y comprobaciones en vivo de varias muestras.", "Regras independentes por horário de observação. Exclui envio, atrasos das fontes e verificações ao vivo de várias amostras."],
["Intervals up to 30 minutes between samples. Paired rises within two hours do not identify the source.", "Máximo 30 minutos entre muestras. Dos subidas en dos horas no identifican la fuente.", "Até 30 minutos entre amostras. Duas elevações em duas horas não identificam a fonte."],
["Left bar · last indoor sample per hour　 /　 Right bar · archived outdoor model. Blank means missing.", "Izquierda · última muestra interior por hora / Derecha · modelo exterior guardado. Vacío indica falta de datos.", "Esquerda · última amostra interna por hora / Direita · modelo externo salvo. Vazio indica falta de dados."],
["Local readings and a regional forecast have different footprints. Particles alone cannot identify their source.", "Las lecturas locales y el pronóstico regional cubren áreas diferentes. Las partículas por sí solas no identifican su origen.", "Leituras locais e previsão regional abrangem áreas diferentes. Partículas por si só não identificam a origem."],
["Local receipt for reports and outlines. Place observations have no verified link to this incident.", "Recepción local de informes y límites. No hay vínculo verificado entre observaciones e incidente.", "Recepção local de relatórios e limites. Não há vínculo confirmado entre observações e incidente."],
["Location activity may differ from PM2.5 availability. Enter an ID in integration options to select.", "Una estación activa puede carecer de PM2,5. Introduce un identificador en las opciones.", "Uma estação ativa pode não ter PM2,5. Informe um identificador nas opções."],
["Missing detections cannot establish safety or extinction.", "La falta de detecciones no garantiza seguridad ni extinción.", "A ausência de detecções não garante segurança nem extinção."],
["Model hours, assuming the same sources persist. These are not smoke arrival or clearance times.", "Horas modeladas suponiendo fuentes persistentes. No indican llegada ni dispersión del humo.", "Horários modelados supondo fontes persistentes. Não indicam chegada nem dispersão da fumaça."],
["Nearby heat and particles cannot be attributed to this incident.", "El calor y las partículas cercanos no pueden atribuirse a este incidente.", "Não é possível atribuir calor e partículas próximos a este incidente."],
["No grid cells observed on at least three days.", "Ninguna celda observada en tres días distintos.", "Nenhuma célula observada em três dias distintos."],
["No verified entry. Check the configured country code and consult local authorities.", "Sin entrada verificada. Comprueba el código del país y consulta a las autoridades locales.", "Sem registro verificado. Confira o código do país e consulte as autoridades locais."],
["No watched reports. Choose Watch on an active incident.", "Sin informes seguidos. Elige Seguir en un incidente activo.", "Sem relatórios acompanhados. Escolha Acompanhar em um incidente ativo."],
["North up · centre + · larger circles indicate more days. Approximate 0.01° cells.", "Norte arriba · centro + · círculos mayores indican más días. Celdas de 0,01° aprox.", "Norte acima · centro + · círculos maiores indicam mais dias. Células de 0,01° aprox."],
["Observation count, distinct timestamps and peak radiative power. Changes can reflect coverage.", "Recuento, horas distintas y potencia radiativa máxima. Los cambios pueden reflejar la cobertura.", "Contagem, horários distintos e potência radiativa máxima. Mudanças podem refletir a cobertura."],
["Observation gaps never establish extinction. Follow local authorities.", "La falta de observaciones no confirma extinción. Sigue las indicaciones oficiales.", "Lacunas de observação não confirmam extinção. Siga as autoridades locais."],
["On demand · regional request to GeoMet · no property coordinates", "A petición · consulta regional a GeoMet sin coordenadas del lugar", "Sob demanda · consulta regional ao GeoMet sem coordenadas do local"],
["Only limits zone messages, never bypasses phone settings. Agency updates are separate.", "Solo limita mensajes de zona y respeta los ajustes del teléfono. Los avisos oficiales son independientes.", "Limita apenas mensagens de zona e respeita os ajustes do celular. Avisos oficiais são independentes."],
["Partial result · reports or boundaries may be missing.", "Resultado parcial · pueden faltar informes o límites.", "Resultado parcial · podem faltar relatórios ou limites."],
["Requests per shared URL. Remaining provider quotas are unavailable.", "Solicitudes por URL compartida. Se desconoce la cuota restante.", "Solicitações por URL compartilhada. A cota restante é desconhecida."],
["Requires a full week and four complete comparison weeks. Feed checks cannot prove overpass coverage.", "Requiere una semana y cuatro de comparación completas. Comprobar las fuentes no demuestra cobertura satelital.", "Requer uma semana e quatro de comparação completas. Verificar fontes não comprova cobertura de satélite."],
["Rise ≥10 µg/m³ from the previous hour. At least two samples per hour. First forecast frozen ≥1 h ahead.", "Aumento ≥10 µg/m³ en una hora. Mínimo dos muestras por hora. Primera previsión guardada con ≥1 h de antelación.", "Aumento ≥10 µg/m³ em uma hora. Mínimo de duas amostras por hora. Primeira previsão salva com ≥1 h de antecedência."],
["Satellite activity · consecutive six-hour windows", "Actividad satelital · períodos consecutivos de seis horas", "Atividade de satélite · períodos consecutivos de seis horas"],
["Select a UTC hour to sync the map · agency changes · PM2.5 hourly means in µg/m³ · blank means no sample or event. Each row scales separately.", "Elige una hora UTC para sincronizar el mapa · cambios oficiales · medias horarias de PM2,5 en µg/m³ · vacío sin muestra ni evento. Cada fila tiene su escala.", "Selecione uma hora UTC para sincronizar o mapa · mudanças oficiais · médias horárias de PM2,5 em µg/m³ · vazio sem amostra ou evento. Cada linha tem sua escala."],
["Service acceptance cannot verify delivery to a phone.", "La aceptación del servicio no confirma la entrega al teléfono.", "A aceitação do serviço não confirma a entrega ao celular."],
["Shaded sectors show possible downwind directions from recent heat using surface wind, gusts and hourly changes. They do not predict plume extent or fire spread.", "Los sectores muestran direcciones posibles a sotavento del calor reciente según un viento superficial. No predicen la extensión del humo ni del fuego.", "Os setores mostram direções possíveis a favor do vento a partir de calor recente. Não preveem extensão da fumaça nem propagação do fogo."],
["Silent preview · no phone, sound, HA event or state change", "Vista silenciosa · sin envío, sonido, evento ni cambio de estado", "Prévia silenciosa · sem envio, som, evento ou mudança de estado"],
["The linked revision has changed. Review current details in the watchlist.", "La versión enlazada cambió. Revisa los detalles en la lista de seguimiento.", "A versão vinculada mudou. Confira os detalhes na lista de acompanhamento."],
["These readings cannot confirm a fire or replace certified alarms. CO and CO₂ are distinct measurements.", "Estas lecturas no confirman incendios ni sustituyen alarmas certificadas. CO y CO₂ son mediciones distintas.", "As leituras não confirmam incêndios nem substituem alarmes certificados. CO e CO₂ são medidas distintas."],
["Times reflect local receipt of agency changes.", "Horas de recepción local de cambios oficiales.", "Horários de recebimento local das mudanças oficiais."],
["Two archived outlines required for comparison.", "Se necesitan dos límites guardados para comparar.", "São necessários dois limites salvos para comparar."],
["Watch an agency report to follow its status and perimeter distance.", "Sigue un informe para ver su estado y distancia al perímetro.", "Acompanhe um relatório para ver estado e distância do perímetro."]
]);
phrases8.push(...[
["Equipment readiness", "Estado del equipo", "Estado do equipamento"],
["Review due", "Revisión pendiente", "Revisão pendente"],
["Scheduled", "Programada", "Agendada"],
["No review scheduled", "Sin revisión programada", "Sem revisão agendada"],
["Evidence", "Datos", "Evidências"],
["Peak · µg/m³", "Máximo · µg/m³", "Máximo · µg/m³"],
["Above threshold", "Sobre el umbral", "Acima do limite"],
["Observed", "Observado", "Observado"],
["Recent episodes", "Episodios recientes", "Episódios recentes"],
["Closest mapped edge", "Límite más próximo", "Limite mais próximo"],
["Nearby heat", "Calor cercano", "Calor próximo"],
["Instruments", "Instrumentos", "Instrumentos"],
["Layer opacity", "Opacidad de capas", "Opacidade das camadas"],
["Remember layers", "Guardar capas", "Salvar camadas"],
["Reset layers", "Restablecer capas", "Redefinir camadas"],
["Defaults restored", "Valores restablecidos", "Padrões restaurados"],
["Saved on this browser", "Guardado en este navegador", "Salvo neste navegador"],
["Browser storage unavailable", "Almacenamiento no disponible", "Armazenamento indisponível"],
["‹ Previous event", "‹ Evento anterior", "‹ Evento anterior"],
["Previous event", "Evento anterior", "Evento anterior"],
["Next event ›", "Evento siguiente ›", "Próximo evento ›"],
["Next event", "Evento siguiente", "Próximo evento"],
["Focus replay", "Ampliar reproducción", "Ampliar reprodução"],
["Exit focus", "Salir", "Sair"],
["Layers", "Capas", "Camadas"],
["Map layers", "Capas del mapa", "Camadas do mapa"],
["Notification profile", "Perfil de notificación", "Perfil de notificações"],
["Configuration checks", "Revisión de configuración", "Verificações de configuração"],
["Check the Home Assistant connection and refresh time.", "Revisa la conexión y la hora de actualización.", "Verifique a conexão e a hora da atualização."],
["Check storage before relying on phone delivery.", "Comprueba el almacenamiento antes de usar avisos móviles.", "Verifique o armazenamento antes de usar avisos móveis."],
["History limited. Review the monitoring radius.", "Historial limitado. Revisa el radio.", "Histórico limitado. Verifique o raio."],
["Forecast missing. Check provider status and refresh time.", "Sin previsión. Comprueba la fuente y la hora de actualización.", "Sem previsão. Confira a fonte e a hora da atualização."],
["Review PM2.5 units and sample times in Home safety.", "Revisa las unidades y horas de PM2,5 en Hogar.", "Verifique unidades e horários de PM2,5 em Casa."],
["Allow four or more history days for hourly comparisons.", "Guarda al menos cuatro días para comparar por hora.", "Mantenha quatro ou mais dias para comparações por hora."],
["Check equipment reports or battery levels.", "Comprueba informes y baterías.", "Verifique relatórios e baterias."],
["Review equipment and set the next date in options.", "Revisa los equipos y fija la próxima fecha en opciones.", "Confira os equipamentos e marque a próxima data nas opções."],
["Check the last published boundary.", "Comprueba el último límite publicado.", "Confira o último limite publicado."],
["No local configuration issues detected.", "Sin problemas de configuración local detectados.", "Nenhum problema de configuração local detectado."],
["Household · last report", "Hogar · último informe", "Casa · último relatório"],
["reporting", "con datos", "com dados"],
["low", "bajo", "baixo"],
["Layout", "Diseño", "Layout"],
["Integration", "Integración", "Integração"],
["Compact", "Compacto", "Compacto"],
["Standard", "Estándar", "Padrão"],
["Wind", "Viento", "Vento"],
["Smoke", "Humo", "Fumaça"],
["Agency", "Agencia", "Agência"],
["Heat", "Calor", "Calor"],
["Boundary", "Límite", "Limite"]
]);
function translate8(root,lang){
 const i=lang?.startsWith('es')?1:lang?.startsWith('pt')?2:0;if(!i)return;
 const dict=new Map(phrases8.map(p=>[p[0],p[i]]));
 for(const el of root.querySelectorAll('[aria-label],[title]'))for(const attr of ['aria-label','title']){
  const key=el.getAttribute(attr);
  if(dict.has(key))el.setAttribute(attr,dict.get(key))
 }
 const iter=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
 let node;while((node=iter.nextNode())){
  if(node.parentElement?.closest('style,script,option[value^="sensor."],h2.place,.line10 strong,.opLead h2,.rooms9 .mast8 b'))continue;
  const key=node.data.trim();
  if(dict.has(key))node.data=node.data.replace(key,dict.get(key))
 }
}
function agencyAlerts(c){
 const m=c.d.regional_warning;
 const europe=m?`<div class="strip warn"><b>MeteoAlarm · regional fire weather</b> ${!c.online?'Disconnected':m.expires?(m.start<=c.now&&c.now<m.expires?esc(m.headline)+' · '+c.date(m.expires):'Expired'):esc(m.status)} <a href="https://www.meteoalarm.org/" target="_blank" rel="noopener noreferrer">MeteoAlarm ↗</a></div>`:'';

 const list=c.usable('NWS')?(c.d.warnings||[]).filter(w=>w.expires>c.now):[];
 return europe+list.map(w=>`<div class="strip warn"><b>US NWS · ${esc(w.event)}</b>　${esc(w.headline)} · Expires ${c.date(w.expires)} <a href="https://www.weather.gov/" target="_blank" rel="noopener">NWS ↗</a></div>`).join('')
}
function palette(c){
 const s=getComputedStyle(c.shadowRoot.querySelector('.map'));
 return ['--sea','--ocean','--shore','--mesh','--land','--wind','--heat12'].map(k=>s.getPropertyValue(k).trim()).map((v,i)=>{
  const probe=document.createElement('span');probe.style.color=v;c.shadowRoot.querySelector('.map').append(probe);
  const rgb=getComputedStyle(probe).color;probe.remove();return rgb
 })
}

function observed(c,key){
 const r=c.d.room?.find(r=>r.key===key),s=c.h.states[r?.entity];
 if(!r||!s||!c.online||c.now-r.t>1800||c.now<r.t||!Number.isFinite(r.value)||['unknown','unavailable'].includes(s.state))return null;
 return r.value
}
function smokePanel(c,weather,air,aligned){
 const d=c.d,indoor=observed(c,'indoor'),outside=observed(c,'outdoor');
 const reading=v=>v==null?'—':c.fmt(v)+' µg/m³';
 const groups=new Set(c.points.filter(p=>c.now-p.t<=21600).map(p=>p.group||p.id));
 const signal=weather&&aligned;
 const overhead=c.usable('NOAA')&&c.plumes.length&&d.overhead_until>c.now;
 const facts=[['Recent heat',groups.size?groups.size+' groups':c.complete&&!d.limited?'None returned':'Incomplete'],['Wind',!weather?'Unknown':signal?'Aligned':c.complete&&!d.limited?'Not aligned':'Partial'],['Overhead smoke',overhead?'HMS outline':c.usable('NOAA')&&c.plumes.length?'No match':'Unknown'],['Measured outside',reading(outside)],['Measured inside',reading(indoor)],['CAMS model',reading(air?.pm2_5)]];
 const rising=indoor!=null&&d.trend?.sustained;
 return `<section class="matrix"><div class="row"><span class="eyebrow">Smoke evidence · live</span><b>${!c.online?'Disconnected':rising?'Sustained indoor elevation':signal&&overhead?'Wind and overhead smoke coincide':signal?'Wind aligns with heat':overhead?'Smoke reported aloft':'Review available observations'}</b></div>
 <div class="signals">${facts.map(([k,v],i)=>`<div><small>${k}</small><strong>${v}</strong></div>`).join('')}</div>
 <small>Compare indicators separately. Neither alignment nor overhead smoke establishes ground-level exposure.</small></section>`
}
function activity(c,rows,t){
 return `<div class="periods">${[1,6,12,24].map(n=>{
 const list=rows.filter(p=>p.t<=t&&p.t>t-n*3600),power=list.map(p=>p.frp).filter(Number.isFinite);
 return `<div><small>${n} h</small><b>${list.length} heat</b><small>${new Set(list.map(p=>p.t)).size} times</small><small>${power.length?c.fmt(Math.max(...power))+' MW':'—'}</small></div>`
 }).join('')}</div><small>Observation count, distinct timestamps and peak radiative power. Changes can reflect coverage.</small>`
}
function corroboration(c,r){
 const matches=new Set((r.matches||[]).filter(k=>r.match_until?.[k]>c.now));
 const rows=c.points.filter(p=>matches.has(p.group));
 if(!rows.length)return '';
 return `<details class="group" id="near-${esc(r.id)}"><summary>Nearby observations · ${rows.length}</summary>
 <p>${[...new Set(rows.map(p=>esc(p.source)))].join(' · ')} · latest ${c.date(rows[0].t)}</p>
 ${activity(c,rows,c.now)}
 <small>Groups with a detection within 5 km. Association does not confirm an origin or extent.</small></details>`
}
function route8(c,a,i){
 if(!c.editable||!c.d.simulation?.length)return '';
 const rule=a.route||{numbers:c.d.simulation.map(r=>r.number),outermost:2,delay:0};
 return `<details class="route8" id="routes8-${i}"><summary>Zone routing · ${a.route?'Custom':'Place defaults'}</summary>
 <small>Only limits zone messages, never bypasses phone settings. Agency updates are separate.</small>
 <div class="marks">${c.d.simulation.map(r=>`<label><input type="checkbox" value="${r.number}" ${rule.numbers.includes(r.number)?'checked':''}> Phone #${r.number}${r.history_number?' · Device '+r.history_number:''}</label>`).join('')}</div>
 <label>Proximity priority <select>${['Inner only','Inner and middle','All zones'].map((k,j)=>`<option value="${j}" ${j===rule.outermost?'selected':''}>${k}</option>`).join('')}</select></label>
 <label>Cooldown in minutes (0 inherits) <input type="number" min="0" max="1440" value="${rule.delay}"></label>
 ${button('route8-'+i,'Save routing','Apply incident routing')}${button('unroute8-'+i,'Reset','Restore place routing')}</details>`
}
async function saveRoute8(c,id){
 if(!c.editable)return;
 const i=+id.split('-')[1],uid=Object.keys(c.d.watch)[i],box=c.shadowRoot.getElementById('routes8-'+i);
 const action=id.startsWith('un')?'unroute':'route';
 const fields={numbers:[...box.querySelectorAll('input:checked')].map(el=>+el.value),outermost:+box.querySelector('select').value,delay:+box.querySelector('[type=number]').value};
 if(action==='route'&&fields.delay!==0&&(!Number.isInteger(fields.delay)||fields.delay<5||fields.delay>1440)){c.problem='Choose 0 or 5–1440 minutes.';c.draw();return}
 try{
 if(c.h.demo)c.d.watch[uid].route=action==='route'?fields:null;
 else await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:c.idPlace,uid,action,...fields});
 c.problem='';c.message='Routing saved'
 }catch{c.problem='Unable to save routing.'}
 c.draw()
}
function watchBar(c){
 const list=Object.entries(c.d.watch||{}),paused=c.d.paused>c.now;
 return `<section class="matrix"><div class="row"><span class="eyebrow">Watchlist · ${list.length} / 25</span>
 ${c.editable?button(paused?'resume':'pause',paused?'Resume advisories':'Snooze 1 h',paused?'Resume advisories':'Snooze built-in advisory notifications for this place'):''}</div>
 ${paused?`<p class="hint warn">Advisories paused until ${c.date(c.d.paused)}. Physical alarms and automations remain separate.</p>`:''}
 ${list.map(([id,a],i)=>`<div class="row watchline"><b>${esc(a.name)}</b><small>${c.d.reports?.some(r=>r.id===id&&!r.missing&&c.usable(r.agency)&&(!r.expires||r.expires>c.now))?esc(a.token[0]):'Last known'} · ${a.ack?'Acknowledged':'Watching'}</small>
 ${c.editable?(!a.ack&&c.d.reports?.some(r=>r.id===id&&!r.missing&&c.usable(r.agency)&&(!r.expires||r.expires>c.now))?button('ack-'+i,'Acknowledge','Stop reminders until the next update'):'')+button('remove-'+i,'Remove','Remove from watchlist'):''}</div>${route8(c,a,i)}`).join('')||'<p>Watch an agency report to follow its status and perimeter distance.</p>'}
 <small>${c.editable?'':'Administrator access required to edit. '}${c.d.remind?'Place default · '+c.d.remind+' h':'Place reminders off by default'} · Phone updates require agency alerts. Acknowledgement stops reminders for this version only.</small></section>`
}
async function changeWatch(c,op,i){
 const d=c.d,list=d.watch||{},uid=op==='watch'?d.reports[i]?.id:Object.keys(list)[i]||'';
 if(!c.editable)return;
 if(c.h.demo){
  d.watch=list;
  if(op==='watch'){const r=d.reports[i];list[uid]={name:r.name,token:[r.status],ack:false}}
  if(op==='remove')delete list[uid];
  if(op==='ack')list[uid].ack=true;
  if(op==='pause'||op==='resume')d.paused=op==='pause'?c.now+3600:0;
 }else{
  try{await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:c.idPlace,uid,action:op,...(op==="ack"?{expected:d.reports.filter(r=>r.id===uid).flatMap(r=>[r.status,r.level,r.out,r.edge??null,r.date??null,r.published??null])}:{})});c.problem=''}
  catch{c.problem='Change could not be saved. Check access, connection and storage.'}
 }
 c.draw()
}
function sources(c){
 const d=c.d,code=d.country;
 const links=code==='CA'?[['Alberta','https://www.alberta.ca/wildfire-status'],['Manitoba','https://www.gov.mb.ca/conservation_fire/Fire-Maps/fireview/fireview.html'],['Ontario','https://www.ontario.ca/page/forest-fires'],['CWFIS','https://cwfis.cfs.nrcan.gc.ca/en/']]:code==='AU'?[['Emergency WA','https://www.emergency.wa.gov.au/'],['NSW RFS',agencyLinks.NSW],['Queensland',agencyLinks.QLD],['Victoria','https://www.emergency.vic.gov.au/'],['TasALERT','https://alert.tas.gov.au/'],['NT Fire','https://pfes.nt.gov.au/fire-and-rescue-service/fire-incident-map'],['South Australia',agencyLinks.SA]]:code==='US'?[['NWS','https://www.weather.gov/'],['NIFC',agencyLinks.US]]:[['MeteoAlarm · Europe','https://www.meteoalarm.org/'],['EFFIS · Europe','https://forest-fire.emergency.copernicus.eu/'],['GWIS · World','https://gwis.jrc.ec.europa.eu/apps/gwis_current_situation/']];
 const services=['NOAA-20','NOAA-21','MODIS','Weather','Air','Route','NOAA','EONET','NWS','WA','NSW','QLD','US','BC','SA','CA','INPE','OpenAQ'];
 return `<section class="matrix"><div class="row"><b>Coverage explorer</b><small>${esc(d.name)} · ${esc(code)}</small></div>
 <div class="coverage">${services.map(k=>`<div class="${c.usable(k)?'available':''}"><b>${esc(k)}</b><small>${!d.health[k]?'Off or outside area':c.usable(k)?'Current':'Check feed'}</small></div>`).join('')}</div>
 <small>Official reference links · open manually</small><div class="tools">${links.map(([n,u])=>`<a class="link" target="_blank" rel="noopener noreferrer" href="${u}">${n} ↗</a>`).join('')}</div>
 ${row('Last local save',d.saved_at?c.date(d.saved_at):'Awaiting save')}
 ${row('Write failures · retained',d.save_failures||0)}
 ${row('Restored observations',d.restored_count||0)}
 ${row('Archived boundary checks',d.frame_count??d.frames?.length??0)}
 ${row('Connection',c.online?'Connected':'Disconnected · last known data')}
 </section>`
}
function cataloguePanel(c){
 const d=c.d;
 if(!d.health.EONET)return '';
 return `<section class="matrix"><div class="row"><b>NASA EONET · supplementary events</b><small>30 days · catalogue dates</small></div>
 ${c.usable('EONET')?(d.catalogue||[]).map(e=>row(`<a target="_blank" rel="noopener noreferrer" href="https://eonet.gsfc.nasa.gov/api/v3/events/${encodeURIComponent(e.id)}">${esc(e.name)} ↗</a>`,c.distance(e.km)+' · '+c.date(e.t)+' · '+e.sources.map(esc).join(', '))).join('')||'<p>No matching records returned</p>':'Feed unavailable'}
 <small>${d.catalogue_partial?'Partial results. ':''}Curated context only. Check original sources for incident status.</small></section>`
}
function waPanel(c){
 if(!c.usable('WA'))return '';
 const warnings=(c.d.wa||[]).filter(w=>!w.expires||w.expires>c.now);
 if(!warnings.length)return '';
 return `<section class="matrix warning"><span class="eyebrow">Emergency WA · published warning links</span>${warnings.map(w=>`<p><a href="${esc(w.link)}" target="_blank" rel="noopener noreferrer">${esc(w.headline)}</a> · ${c.date(w.t)}</p>`).join('')}<small>© State of Western Australia acting through the Department of Fire and Emergency Services. For current information go to www.emergency.wa.gov.au. <a href="https://creativecommons.org/licenses/by-nd/4.0/">CC BY-ND 4.0</a></small></section>`
}
function incidentMode(c){
 const d=c.d;
 const active=d.alarms?.some(k=>c.h.states[k]?.state==='on'&&!c.h.states[k]?.attributes?.restored);
 const warning=(c.usable('WA')&&d.wa?.some(w=>!w.expires||w.expires>c.now))||(c.usable('NWS')&&d.warnings?.some(w=>w.expires>c.now));
 const report=d.reports?.find(r=>!r.missing&&!r.out&&c.usable(r.agency)&&(!r.expires||r.expires>c.now));
 if(!active&&!warning&&!report)return '';
 return `<div class="modebar ${active?'danger':''}"><span class="beacon"></span><b>${active?'Physical detector report':warning?'Regional warning':'Incident mode'}</b><span>${active?'Review household alarms':warning?'Read the official bulletin':esc(report.name)+' · '+c.distance(report.km)}</span>${button(active?'jump-house':'jump-incidents','Review ↗','Review priority evidence')}</div>`
}


// The browser stores only display choices and time cursors, scoped to this place and HA user.
const b11=(key,text,on)=>button("eleven-"+key,text,text,on);
const key11=(c,k)=>['fwg11',c.h.user?.id||'preview',k,k==='stars'?'all':c.idPlace].join('.');
function memory11(c,k,value){
 try{if(value!==undefined)localStorage.setItem(key11(c,k),JSON.stringify(value));return JSON.parse(localStorage.getItem(key11(c,k))||'null')}catch{if(value!==undefined)c.problem='Local storage unavailable';return null}
}
function screen11(c){
 const ok=current10(c),x=c.d.exposure,rooms=c.d.room_quality||[],inside=rooms.filter(r=>r.key!=='outdoor'&&r.status==='current'&&c.now>=r.at&&c.now-r.at<=1800),max=inside.sort((a,b)=>b.value-a.value)[0];
 const f=ok?x?.facts:{},facts=Object.entries({heat:'Heat',wind:'Wind',plume:'Plume',model:'Model',outdoor:'Outdoor',paired:'Paired'});
 const dots=facts.map(([k,title])=>`<span class="${f?.[k]==null?'unknown':f[k]?'lit':''}"><i aria-hidden="true"></i>${title} <small>${f?.[k]==null?'?':f[k]?'✓':'–'}</small></span>`).join('');
 const detail=ok&&max?esc(max.name)+' · '+particle(c,max.value):'No current indoor reading';
 return `<section class="screen11"><div><span class="eyebrow">Smoke potential · unverified</span><strong>${esc(ok&&x?x.level:'Limited data')}</strong></div><button data-do="eleven-explain" aria-expanded="${!!c.explain11}" class="trace11">${dots}<span>${c.explain11?'Less −':'Why +'}</span></button><div><small>Highest indoor PM2.5</small><b>${detail}</b></div>${b11('last','▶ Replay last incident')}</section>${c.explain11?`<div class="strip">Check marks indicate supporting observations, a dash means the condition was absent and ? means unavailable. Heat within 100 km and six hours is compared with surface wind. Alignment or an overhead plume plus elevated model or outdoor PM2.5 gives multiple clues. Indoor timing adds context. Sources and ground-level smoke remain uncertain. ${button('jump-air','Atmosphere','Review atmospheric evidence')}</div>`:''}`
}
function timeline11(c,navigate=false){
 const d=navigate?(c.source18||c.d):c.d,changes=chapters14(d);
 for(const [at,agency,,date,status,out,missing] of d.brief18?.agencies||[]){
  const stamp=c.known12||missing?at:date||at;
  changes.push([stamp,agency+' · '+(missing?'unresolved update gap':out?'published resolution':status),'agency'])
 }
 for(const [id,r] of Object.entries(d.lifecycles||{}))for(const [t,key,v] of r.changes)changes.push([t,id+' · '+key+' · '+v,'agency']);
 for(const m of d.milestones||[])changes.push([m.t,m.kind.replaceAll('_',' '),'monitor']);
 for(const a of Object.values(d.book?.events||{}))changes.push([a.start,a.name+' · PM2.5 rise','particle']);
 for(const j of d.journal||[])if(j.kind==='Detector'||j.kind==='Advisory')changes.push([j.t,j.kind+' · '+j.status,'phone']);
 const seen=new Set();
 const when=p=>c.known12?p.received:p.t;
 for(const p of d.points.flatMap(p=>c.known12?editions181(p):[p]).filter(p=>Number.isFinite(when(p))).sort((a,b)=>when(a)-when(b))){
  const k=navigate&&c.known12?p.id+"|"+p.received:p.group||p.id;if(seen.has(k))continue;seen.add(k);changes.push([c.known12?p.received:p.t,p.source+' · heat group · '+c.distance(p.km),'heat'])
 }
 return changes.filter(a=>(navigate||!c.cursor||a[0]<=c.cursor)&&a[0]<c.now&&a[0]>=c.now-c.hours*3600).sort((a,b)=>b[0]-a[0])
}
function replay11(c,t){
 const d=c.d,changes=timeline11(c).filter(a=>a[0]<=t),marks=sessions18(c),hours=Number(c.settings.graph)||24;
 let n=0;
 const graphs=(d.room_quality||[]).map(r=>{
  const trace=r.key==='room'?d.traces?.[n++]:d.measurements?.[r.key],samples=(trace||r.spark||[]).filter(a=>a[0]<=t&&t-a[0]<=3600*hours);
  const latest=samples.at(-1);
  return `<article><b>${esc(r.name)}</b>${row('At cursor',particle(c,latest&&t-latest[0]<=1800?latest[1]:null))}${chart10(samples,r.limit,t,hours)||'No samples'}</article>`
 }).join('');
 const compare=v=>{const d=snapshot18(c.source18||c.d,v,c.known12);const w=d.archive?.find(a=>a.t<=v&&v-a.t<3600);return `<article><b>${c.date(v)}</b>${row('Heat · preceding hour',d.points.filter(p=>p.t<=v&&v-p.t<3600&&(!c.known12||p.received<=v)).length+' observed')}${row('Model wind',w?compass(w.wind_direction_10m):'—')}${row('Outdoor PM2.5',particle(c,sampleAt(c,'outdoor',v)?.[1]))}</article>`};
 return `<div class="deck11"><div class="bar11">${b11('back','−1 h')}${b11('forward','+1 h')}${b11('pause','Pause at events',!!c.pause11)}${b11('bookmark','Save session')}${b11('compare',c.compare11?'Clear A':'Set A')}</div>
 ${at14(c,t,changes)}${tools12(c,t)}${c.compare11?comparison12(c,t):''}${c.compare11?'<div class="cells11">'+compare(c.compare11)+compare(t)+'</div>':''}
 ${Array.isArray(marks)?marks.filter(a=>a.t<c.now&&a.t>=c.now-c.hours*3600).map(a=>b11('resume-'+Number(a.t),'↺ '+c.date(a.t))).join(''):''}
 <details id="chapters11" ${c.cursor?'open':''}><summary>Chapters · ${changes.length} · PM2.5 traces · ${hours} h</summary>
 <div class="cells11">${graphs}</div><div class="scroll11">${changes.map(([stamp,title,kind])=>`<button data-do="eleven-seek-${stamp}" class="${kind}" aria-pressed="${stamp===t}"><b>${c.date(stamp)}</b> ${esc(title)}</button>`).join('')||'No retained chapters'}</div></details></div>`
}
function step11(c){
 if(document.hidden)return;if(c.loop20){const dt=Math.max(1,Math.min((c.interval17||60)*60,Math.ceil((c.until20-c.from20)/24)));c.seek(c.cursor+dt>=c.until20?c.from20:c.cursor+dt);return}const next=Math.min(c.cursor+(c.interval17||60)*60,c.range12?c.end12:c.now);
 const chapter=c.pause11&&timeline11(c,true).reverse().find(a=>a[0]>c.cursor&&a[0]<=next&&a[2]!=='heat');
 if(chapter){c.stop();c.seek(chapter[0])}else if(c.range12&&next>=c.end12){c.stop();c.seek(next)}else c.seek(next>=c.now-60?c.now:next)
}
function lab11(c){
 const d=c.d,book=d.book||{},events=Object.entries(book.events||{});
 const labels=['Unknown','Cooking','Dust','Fireplace','Other'];
 return `<section class="deck11"><div class="bar11"><h2>Particle journal</h2><input aria-label="Search particle episodes" id="search11" placeholder="Room, date, note…" value="${esc(c.search11||'')}">${b11('find','Search')}</div>
 <small>First and last elevated samples · µg/m³. Gaps interrupt a run. Source labels are private hypotheses shared with HA administrators.</small>
 <div class="scroll11">${events.filter(([,v])=>[v.name,c.date(v.start),v.label,v.note].join(' ').toLowerCase().includes((c.search11||'').toLowerCase())).map(([k,v])=>`<article class="entry11"><b>${esc(v.name)} · ${c.date(v.start)} → ${c.date(v.end)}</b> · ${Math.round((v.end-v.start)/60)} min · peak ${c.fmt(v.peak)} · ${v.gap?'gap':v.below?'below limit '+c.date(v.below):'last observed high'}
 <p>Wind from ${v.wind==null?'—':compass(v.wind)} · heat at check ${v.heat==null?'unknown':v.heat?'observed':'none seen'} ${v.paired?' · outdoor rise first':''} ${b11('seek-'+v.start,'Replay')}</p>
 ${c.editable?`<div class="bar11"><select aria-label="Possible source">${labels.map(x=>`<option ${x===v.label?'selected':''}>${x}</option>`).join('')}</select><input aria-label="Admin note" placeholder="Admin note" maxlength="240" value="${esc(v.note)}">${b11('note-'+esc(k),'Save note')}</div>`:''}</article>`).join('')||'<p>No matching episodes.</p>'}</div></section>`
}
function devices11(c){
 if(!c.editable)return '';
 const kinds={aqi:['AQI','',null,undefined],pm25:['µg/m³','ug/m³','μg/m³'],pm10:['µg/m³','ug/m³','μg/m³'],carbon_monoxide:['ppm'],carbon_dioxide:['ppm'],temperature:['°C','°F'],humidity:['%'],volatile_organic_compounds:['µg/m³','μg/m³','mg/m³'],HCHO:['µg/m³','μg/m³','mg/m³','ppm','ppb']};
 const entries=Object.entries(c.h.states).filter(([id])=>id.startsWith('sensor.'));
 return `<details class="deck11" id="devices11"><summary>Air monitor compatibility · Tuya and other HA devices</summary><p>Suggestions from visible HA sensors. Verify each mapping in Configure → Air. A monitor reading cannot act as a physical alarm.</p>
 ${Object.entries(kinds).map(([kind,units])=>{
 const found=entries.filter(([id,s])=>kind==='HCHO'?/hcho|formaldehyde/i.test(id+' '+s.attributes?.friendly_name):s.attributes?.device_class===kind);
 return `<details><summary>${esc(kind.replaceAll('_',' '))} · ${found.length} candidates · ${units[0]}</summary>${found.map(([id,s])=>{
 const age=c.now-Date.parse(s.last_reported||s.last_updated)/1000,u=s.attributes.unit_of_measurement;
 const status=!units.includes(u)?'Check unit':!c.online||s.attributes.restored||!Number.isFinite(parseFloat(s.state))?'Unavailable':!(age>=0&&age<=1800)?'Check report time':'Candidate';
 return row(esc(id),esc(u||(kind==='aqi'?'Index':'Missing unit'))+' · '+status)
 }).join('')}</details>`
 }).join('')}</details>`
}

function grade11(c){
 const scores=Object.entries(c.d.book?.scores||{}),h=Math.floor(c.now/3600)*3600;
 const stat=rows=>{const n=rows.length;if(!n)return 'No matched hours';const avg=abs=>c.fmt(rows.reduce((a,v)=>a+(abs?Math.abs(v[1][0]):v[1][0]),0)/n);return n+' h · error '+avg(true)+' · bias '+avg(false)};
 return `<section class="deck11"><h2>Forecast verification</h2><small>First saved forecast at least one hour ahead vs hourly mean outdoor readings. Mean absolute error and signed bias (forecast minus observation) in µg/m³. Gaps include hours before monitoring started.</small>
 <div class="cells11">${[7,30,90].map(n=>{
 const rows=scores.filter(([t])=>t>=h-86400*n&&t<h);
 return `<article><b>${n} days · ${n===90&&!c.d.extended?'Enable year history':(24*n-rows.length)+' unmatched hours'}</b><p>${n===90&&!c.d.extended?'—':stat(rows)}</p></article>`
 }).join('')}</div><details><summary>By forecast wind direction · retained matches</summary>${['N','NE','E','SE','S','SW','W','NW'].map(k=>row(k,stat(scores.filter(([,v])=>v[1]!=null&&compass(v[1])===k)))).join('')}</details></section>`
}
function days11(c){
 const d=c.d,days=d.calendar?.days||[],groups=new Map();
 for(const day of days){
  const key=new Date(day.day*864e5).toISOString().slice(0,7);
  if(!groups.has(key))groups.set(key,[]);groups.get(key).push(day)
 }
 return `<details id="calendar11" class="deck11"><summary>Fire conditions calendar · UTC</summary><p>Daily maxima from available checks. FWI is a forecast. Missing checks are unknown. Heat totals compare complete months only.</p>
 ${[...groups].reverse().map(([k,rows])=>{
 const n=new Date(Date.UTC(+k.slice(0,4),+k.slice(5),0)).getUTCDate(),full=rows.length===n&&rows.every(r=>!r.partial);
 return `<details><summary>${k} · ${full?rows.reduce((a,r)=>a+r.count,0)+' heat detections':'Partial month'}</summary>${rows.map(r=>{
 const v=d.book?.days?.[r.day]||{};
 return row(new Date(r.day*864e5).toISOString().slice(5,10)+' · '+r.count+' heat'+(r.partial?' · partial':''),['FWI '+(v.fwi??'—'),'wind '+(v.wind??'—')+' km/h','model PM2.5 '+(v.pm??'—'),'agency '+(v.agency??'—'),v.warning&&'warning',v.paired&&'paired PM',v.alarm&&'alarm',v.gap&&'gap'].filter(Boolean).join(' · '))
 }).join('')}</details>`
 }).join('')||'Collecting daily records'}</details>`
}
function groups11(c){
 const groups=new Map(),d=c.d;
 for(const p of c.points){const k=p.group||p.id;if(!groups.has(k))groups.set(k,[]);groups.get(k).push(p)}
 const list=[...groups].sort((a,b)=>b[1].length-a[1].length),r=d.reports.find(r=>r.id===c.caseId)||d.reports[0];
 const w=c.usable('Weather')&&d.Weather.find(v=>v.t<=c.now&&v.t+3600>c.now);
 return `<section class="deck11"><div class="bar11"><h2>Investigate heat · 24 h</h2>${b11('last','▶ Replay last incident')}${button('jump-house','Household','Review household')}${c.editable?b11('snooze','Snooze advisories 30 min'):''}</div>
 ${r?`<p>${esc(r.name)} · ${(r.matches||[]).length} nearby groups · ${d.watch?.[r.id]?.ack?'Acknowledged':d.watch?.[r.id]?'Watching':'Unwatched'} ${c.editable&&!d.watch?.[r.id]&&!r.missing&&!r.out&&c.usable(r.agency)&&(!c.openedLink||c.openedLink===r.ref)?b11('watch-'+d.reports.indexOf(r),'Watch report'):''}</p>`:''}
 <small>Acquisition times are distinct timestamps, not verified satellite passes. Proximity cannot confirm a common source.</small>
 <div class="scroll11">${list.slice(0,c.groupLimit11||30).map(([k,rows])=>{
 const sources=new Set(rows.map(p=>p.source)),times=new Set(rows.map(p=>p.t)),reports=d.reports.filter(a=>a.matches?.includes(k)),nearest=rows.reduce((a,b)=>a.km<=b.km?a:b);
 const align=w&&rows.some(p=>c.now-p.t<=21600&&p.km<=100&&w.wind_speed_10m>=(d.wind_min??5)&&Math.abs((p.deg-w.wind_direction_10m+540)%360-180)<=(d.angle??30));
 return `<details><summary>${c.distance(nearest.km)} ${compass(nearest.deg)} · ${sources.size>1?'Multiple sources':times.size>1?'Repeat source':rows.length>1?'Single timestamp':'Single observation'} · ${times.size} times · ${reports.length} reports</summary>
 <p>Surface wind ${!w?'unavailable':align?'aligned':'no match'} · ${[...sources].map(esc).join(' / ')} · ${reports.map(a=>esc(a.name)+(a.missing||!c.usable(a.agency)?' (last known)':'')).join(', ')}</p>
 ${rows.map(p=>row(c.date(p.t)+' · '+esc(p.source)+' '+esc(p.sat),esc(p.conf)+' · outside '+particle(c,sampleAt(c,'outdoor',p.t)?.[1])+' '+b11('seek-'+p.t,'Replay'))).join('')}</details>`
 }).join('')||'<p>No usable groups in the current window.</p>'}</div>${list.length>(c.groupLimit11||30)?b11('more','Show more groups'):''}
 <details><summary>Recent notification decisions for this place</summary>${(d.journal||[]).map(j=>row(c.date(j.t),esc(j.kind)+' · '+esc(j.status))).join('')}</details></section>`
}
function map11(c,w){
 const area=c.line.length===2&&c.radius11>=.1&&c.radius11<=10;
 return `<div class="deck11"><div class="bar11">${[0,1,3,6,12,24,36,47,-1].map(n=>b11('wind-'+n,n===-1?'Local station':n?'+'+n+' h':'Model now',c.wind11===n)).join('')}${b11('opacity','Sector '+c.opacity11+'%')}</div>
 <label>Wind corridor hour <select id="wind13" aria-label="Wind corridor hour"><option value="-1" ${c.wind11===-1?'selected':''}>Station</option>${(c.d.outlook||[]).map((h,i)=>`<option value="${i}" ${i===c.wind11?'selected':''}>${c.date(h.t)} · ${h.wind==null?'Missing wind':compass(h.wind)}</option>`).join('')}</select></label>
 <small>${w?c.date(w.t)+' · from '+compass(w.wind_direction_10m)+' · '+c.fmt(w.wind_speed_10m)+' km/h':'Wind unavailable'} · surface wind over current heat · illustrative sectors, no spread prediction.</small>
 <details id="areas11" ${c.measure?'open':''}><summary>Temporary heat filters · ${Object.keys(c.d.masks||{}).length}</summary>
 <p>Use Measure to select the centre inside the watch radius and a second point 0.1–10 km away. Filtered observations remain visible. Satellite advisories and derived heat triggers can be missed here. Agency and detector alerts remain separate.</p>
 ${c.editable?`<div class="bar11">${b11('measure',c.measure?'Stop drawing':'Draw circle')}${area?`<input maxlength="48" id="label11" placeholder="Area label" aria-label="Area label"><select id="delay11" aria-label="Duration">${[1,6,24,168].map(n=>`<option value="${n}">${n} h</option>`).join('')}</select>${b11('mask','Filter '+c.distance(c.radius11))}`:''}</div>`:''}
 ${Object.entries(c.d.masks||{}).map(([id,m])=>row(esc(m.label||'Temporary filter')+' · '+c.distance(m.km),c.date(m.until)+(c.editable?b11('clear-'+esc(id),'Remove filter'):''))).join('')}</details></div>`
}
function sites11(c){
 const fav=memory11(c,'stars')||[],levels=['alarm','priority','watch','incomplete','monitoring'];
 const rows=c.all.map((e,i)=>{
 const d=e.attributes.fwg,live=c.h.connected!==false&&e.state!=='unavailable'&&c.now>=d.focus?.at&&c.now-d.focus.at<180;
 const level=live?d.focus.attention:'incomplete',pm=Math.max(-1,...(d.room_quality||[]).filter(r=>live&&r.key!=='outdoor'&&r.status==='current').map(r=>r.value));
 return {d,i,level,pm,near:live?Math.min(...d.points.filter(p=>c.now>=p.t&&c.now-p.t<=86400&&current8(d.health[p.source],true,c.now)).map(p=>p.km)):Infinity,star:Array.isArray(fav)&&fav.includes(e.entity_id)}});
 rows.sort((a,b)=>Number(b.star)-Number(a.star)||(c.byNear12?a.near-b.near:c.byPm11?b.pm-a.pm:levels.indexOf(a.level)-levels.indexOf(b.level)));
 return `<div class="deck11"><div class="bar11"><h2>Compare locations</h2>${b11('sort',c.byPm11?'Sort by attention':'Sort by indoor PM')}${b11('regional','Shared map')}</div><div class="cells11">${rows.map(({d,i,level,pm,star,near})=>`<article>${b11('star-'+i,star?'★':'☆',star)} <b>${esc(d.name)}</b> · ${new Date().toLocaleTimeString(c.h.language,{timeZone:d.zone,hour:'2-digit',minute:'2-digit'})}${row(esc(level),esc(d.focus?.policy))}${row('Nearest heat',Number.isFinite(near)?c.distance(near):'—')}${row('Indoor peak now',pm<0?'—':particle(c,pm))}${b11('go-'+i,'Open place')}</article>`).join('')}</div></div>`
}
function health11(c){
 const d=c.d;
 if(!c.check11)return `<section class="deck11">${b11('check','Run local health check')} <small>Uses cached observations only</small></section>`;
 const bytes=new TextEncoder().encode(JSON.stringify(d)).length;
 const issues=[...Object.keys(d.health).filter(k=>!c.usable(k)).map(k=>k+' · check feed and retry time'),...(d.room_quality||[]).filter(r=>r.status!=='current').map(r=>r.name+' · '+r.status+' · verify PM2.5 class, unit and timestamp'),...(d.simulation||[]).filter(r=>r.excluded.length===5).map(r=>'Target '+r.number+' · all categories excluded'),...(!c.online?['Reconnect to HA']:[]),...(d.storage_error?['Verify available storage']:[])];
 return `<section class="deck11"><h2>Local health check · ${issues.length} items</h2>${issues.map(x=>`<p>${esc(x)}</p>`).join('')}<small>Loaded snapshot ≈ ${Math.ceil(bytes/1024)} KiB in JSON. Actual on-disk size differs. Recent status changes and fetches, oldest first.</small>
 ${Object.entries(d.health).map(([k,m])=>{const log=d.book?.health?.[k]||[],streak=[...log].reverse().findIndex(x=>x[5]!==log.at(-1)[5]);return row(esc(k)+' · '+(m.ms??'—')+' ms · '+(m.hits??0)+' cache hits',log.map(x=>x[5]?'✓':'×').join(' ')+' · streak '+(streak<0?log.length:streak)+' · latency '+(log.map(x=>x[4]).filter(Number.isFinite).slice(-6).join(' / ')||'—')+' ms')}).join('')}</section>`
}

async function action11(c,id){
 const k=id.slice(7),[op,arg]=k.split('-'),root=c.shadowRoot,d=c.d;
 if(op==='explain')c.explain11=!c.explain11;
 if(op==='sort'){c.byNear12=false;c.byPm11=!c.byPm11}
 if(op==='star'){
 const key=c.all[+arg].entity_id,stars=new Set(memory11(c,'stars')||[]);if(stars.has(key))stars.delete(key);else stars.add(key);memory11(c,'stars',[...stars])
 }
 if(op==='go')return c.action('site-'+arg);
 if(op==='regional'){c.otherPlaces=true;c.zoom=-2;c.scope='local';return c.action('view-map')}
 if(op==='check')c.check11=true;
 if(op==='wind'){c.wind11=Number(k.slice(5));c.wind=true}
 if(op==='opacity')c.opacity11=c.opacity11===25?100:c.opacity11-25;
 if(op==='areas'){c.action('view-map');const a=root.querySelector('#areas11');if(a){a.open=true;a.scrollIntoView({block:'center'})}return}
 if(op==='measure')return c.action('measure');
 if(op==='more')c.groupLimit11=(c.groupLimit11||30)+50;
 if(op==='pause')c.pause11=!c.pause11;
 if(op==='back'||op==='forward'){c.stop();return c.seek(Math.max(c.now-c.hours*3600,(c.cursor||c.now)+(op==='back'?-3600:3600)))}
 if(op==='compare')c.compare11=c.compare11?null:c.cursor||c.now;
 if(op==='bookmark'&&c.editable){
 const t=c.cursor||c.now,marks=sessions18(c);
 memory11(c,'sessions',[{t,expires:c.now+604800,zoom:c.zoom,speed:c.speed,pause:c.pause11,known:c.known12},...(Array.isArray(marks)?marks:[]).filter(m=>m.t!==t)].slice(0,6))
 }
 if(['last','seek','resume'].includes(op)){
 const chapters=timeline11(c,true),last=chapters.find(a=>a[2]==='agency')||chapters.find(a=>a[2]==='heat');
 const t=op==='last'?last?.[0]:Number(arg);
 if(!t||t<c.now-c.hours*3600){c.problem='No retained incident at this time.';return c.draw()}
 if(op==='resume'){const a=sessions18(c).find(x=>x.t===t);if(a){c.zoom=+a.zoom||0;c.speed=[1,2,4,8,16].includes(a.speed)?a.speed:1;c.pause11=!!a.pause;c.known12=!!a.known}}
 c.stop();c.view='timeline';c.scope='local';c.split=false;c.theatre10=true;c.seek(Math.min(c.now-1,t));root.querySelector('.scene')?.scrollIntoView({block:'start'});return
 }
 if(op==='find')c.search11=root.querySelector('#search11').value;
 if(op==='watch')return changeWatch(c,'watch',+arg);
 if(['mask','clear','note','snooze'].includes(op)&&c.editable){
 let msg={type:'ha_fire_watch_global/watch',entity_id:c.idPlace,uid:'',action:'snooze30'};
 if(op==='note'){
 const el=root.querySelector('[data-do="'+id+'"]').closest('article');
 Object.assign(msg,{uid:k.slice(5),action:'annotate',label:el.querySelector('select').value,note:el.querySelector('input').value})
 }
 if(op==='mask')Object.assign(msg,{action:'mask',label:root.querySelector('#label11').value,area:[...c.line[0],c.radius11],delay:+root.querySelector('#delay11').value});
 if(op==='clear')Object.assign(msg,{uid:arg,action:'unmask'});
 try{
 if(!c.h.demo)await c.h.callWS(msg);
 else if(op==='snooze')d.paused=c.now+1800;
 else if(op==='note')Object.assign(d.book.events[msg.uid],{label:msg.label,note:msg.note});
 else if(op==='mask')(d.masks??={})[Date.now()]={lat:msg.area[0],lon:msg.area[1],km:c.radius11,until:c.now+msg.delay*3600,label:msg.label};
 else delete d.masks[arg];
 if(c.d!==d&&!c.h.demo&&c.idPlace!==msg.entity_id)return;
 if(op==='note')c.saved11=id;if(op==='mask'){c.line=[];c.measure=false}c.problem='';c.pool=null
 }catch{c.problem='Change not saved. Check the area, permission and storage.'}
 }
 c.draw()
}
function rotate11(c){
 if(!c.wall9||!Number(c.settings.rotate)||c.cursor||c.view!=='overview'||!c.offsetWidth||document.hidden||c.all?.length<2||!c.online||c.shadowRoot.activeElement||c.all.some(e=>['alarm','priority'].includes(e.attributes.fwg.focus?.attention)))return;
 if(Date.now()-c.last11>=1000*c.settings.rotate){
 const i=c.all.findIndex(e=>e.entity_id===c.idPlace);c.action('site-'+((i+1)%c.all.length));c.wall9=true;c.draw()
 }
}
function wind11(c,weather){
 if(c.view!=='map'||!c.wind11)return weather;
 const s=c.d.station;
 if(c.wind11===-1)return s&&c.online&&c.now>=s.at&&c.now-s.at<=900?{t:s.at,wind_speed_10m:s.speed,wind_direction_10m:s.from}:null;
 return weather&&c.d.Weather.find(v=>v.t===weather.t+3600*c.wind11)
}

function change14(x){return x.kinds.join(' · ')+' / '+x.id.slice(0,5)}
// Local field workspace. All values are supplied by the selected HA entity.

// Observation comparisons are local. Model times never change an incident's status.
function sections17(c,labels){
 const order=(c.settings.order||['overview','map','air','house','timeline','incidents','sites','alerts','system']).filter(k=>pages.includes(k)&&!c.settings.hidden?.includes(k)),prime=order.filter(k=>['overview','map','air','house','timeline'].includes(k)),secondary=order.filter(k=>!prime.includes(k));
 const tab=k=>`<button data-do="view-${k}" aria-pressed="${c.view===k}" title="${labels[pages.indexOf(k)]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[pages.indexOf(k)]}"/></svg><span>${!/^es|^pt/.test(c.h.language)&&k==='timeline'?'Investigation':!/^es|^pt/.test(c.h.language)&&k==='house'?'Household':labels[pages.indexOf(k)]}</span></button>`;
 return `<nav class="nav17" aria-label="Fire Watch Global"><div class="prime17">${prime.map(tab).join('')}</div><div class="more17">${secondary.map(tab).join('')}</div></nav>`
}
function dock17(c){
 if(c.wall9||c.theatre10)return '';
 const k=['overview','map','air','house','timeline'].filter(a=>!c.settings.hidden?.includes(a)),labels=c.h.language?.startsWith('pt')?['Início','Mapa','Ar','Casa','Histórico']:c.h.language?.startsWith('es')?['Inicio','Mapa','Aire','Hogar','Historial']:['Overview','Map','Air','House','Replay'];
 return `<div class="dock17" role="group" aria-label="Quick navigation">${k.map(v=>`<button data-dock17="${v}" aria-pressed="${c.view===v}">${labels[['overview','map','air','house','timeline'].indexOf(v)]}</button>`).join('')}</div>`
}
function live17(c){
 const p=c.d.pulse;return current10(c)&&p&&c.now>=p.at&&c.now-p.at<180
}
function overview17(c){
 const d=c.d,p=d.pulse;if(!p)return '';
 if(!live17(c))return '<div class="strip warn" role="status">Property review paused · waiting for a current snapshot</div>';
 const wind=current8(d.health.Weather,c.online,c.now)&&!d.health.Weather?.error&&d.lens.full;
 const cells=[['Heat · 6 hours',p.nearest==null?'No recent match':c.distance(p.nearest),'Nearest eligible observation','map'],['Wind paths',wind?p.total:'Gap','Conditional · smoke unverified','air'],['Agency records',p.reports,'Current reports in view','incidents'],['Household',p.issues.length+' checks',d.focus.equipment.length+' equipment inputs','house']];
 return `<div class="metrics17">${cells.map(([k,v,n,t])=>`<button data-go17="${t}"><small>${k} ↗</small><strong>${v}</strong><small>${n}</small></button>`).join('')}</div>
 <details class="basis17"><summary>${p.gaps.length?'Partial evidence · '+esc(p.gaps.join(' / ')):'Property review'} · ${p.factors.map(esc).join(' · ')||'No matching indicators'} </summary>
 <p>${c.date(p.at)} · Indicators are independent observations. Counts are neither a probability nor an all-clear. Missing inputs limit comparisons.</p>
 ${p.log.slice().reverse().map(([t,a,b])=>row(c.date(t),esc(a.join(' · ')||'No indicators')+(b.length?' · gaps in '+esc(b.join(', ')):''))).join('')}</details>`
}
const panel17=(k,title,body)=>`<section class="deck11 field15 panel17"><small class="eyebrow">${k}</small><h2>${title}</h2>${body}</section>`;
function air17(c){
 const d=c.d,p=d.pulse,s=p.score;
 const ok=live17(c)&&current8(d.health.Weather,c.online,c.now)&&!d.health.Weather?.error&&d.lens.full;
 const span=Math.max(3600,...p.windows.map(a=>a.end-p.at));
 const path=ok?p.windows.map((a,i)=>`<article><div class="bar12"><b>${i+1} · ${esc(a.origin)} · ${esc(a.source)} · ${c.distance(a.km)} ${compass(a.deg)}</b><span>${c.date(a.start)} – ${c.date(a.end)}</span></div>
 <div class="range17"><i style="left:${100*(a.start-p.at)/span}%;width:${100*(a.end-a.start)/span}%"></i></div>
 <small>Observed ${c.date(a.at)} · ${a.steps.map(([t,b,v])=>c.date(t,false)+' '+compass(b)+' '+c.fmt(v)+' km/h').join(' → ')}</small></article>`).join(''):'';
 return panel17('Atmosphere / 01','Wind paths',`<div class="grid17"><div>${path||(ok?'No matching source in the recent observations.':'Current wind or satellite coverage unavailable.')}
 <p>Earliest conditional windows first · up to eight heat groups. Surface winds at this property, assuming release now and ±25% speed variation. No plume or arrival verified.</p></div>
 <article><h3>Outdoor cross-check</h3><small>Earliest scenario at issue time · ${esc(s.source?.origin||"source unavailable")}</small><strong>${s.higher} / ${s.n}</strong> windows with a PM2.5 rise · ${s.excluded} excluded
 <p>${s.n<5?'Too few comparisons. ':''}Requires two readings inside a stored window. Coincidence cannot establish a source.</p>
 ${s.next?row('Pending window',c.date(s.next[0])+' – '+c.date(s.next[1])):''}
 ${s.last.map(([t,e,b,n,h])=>row(c.date(t),n+' readings · '+(n<2?'insufficient':h?'rise':'no qualifying rise'))).join('')}</article></div>`)
}
function planner17(c){
 const p=c.d.pulse;if(!p)return '';
 return panel17('Coverage / 01','Observation planner',`${live17(c)?p.passes.filter(([t])=>t>c.now).map(([t,k])=>row(esc(k),c.date(t))).join('')||'No current local schedule. Select a pass sensor in Sources.':'Schedule unavailable offline.'}
 <p>Operator timetable · local time. Swath edges, cloud, overpass geometry and publication delay can leave gaps. A scheduled pass cannot guarantee an observation.</p>
 <a href="https://firms.modaps.eosdis.nasa.gov/map/" rel="noopener noreferrer" target="_blank">Check NASA FIRMS tracks ↗</a>`)
}
function rooms17(c){
 const d=c.d,p=d.pulse,devices=d.evolution.channels,stage=c.stage17||0;
 const step=['Assignment','Channel checks','Seven days','Report'];
 const wizard=p.monitors.map(m=>{
 const x=devices.find(a=>a.slot===m.slot);if(!x)return '';
 const age=Math.min(7,Math.floor((p.at-m.start)/86400));
 return `<article><h3>${esc(x.name)} · ${esc(x.area||'No area assigned')}</h3>
 ${[`Profile ${x.slot} · ${x.values.length} mapped inputs. Open integration options → Air to discover a device, review its entities and assign a comparison area.`,
 x.values.map((v,i)=>row(esc(v.name),esc(v.channel)+' · '+esc(v.unit||'unit unavailable')+' · '+(v.cadence?v.cadence+' s':'cadence pending')+' · '+esc(m.flags.filter(a=>a[0]===i).map(a=>a[1]).join(', ')||v.quality))).join(''),
 `<progress max="168" value="${m.hours}"></progress>${age} / 7 days elapsed · ${m.hours} / 168 reporting hours. A reporting hour needs all configured channels.`,
 `${m.ok} reporting · ${m.flags.length} checks · ${age<7?'Learning':m.hours<144||m.flags.length?'Review coverage':'Observation period complete'}. ${m.flags.map(([i,s])=>esc(x.values[i]?.name)+' · '+esc(s)).join(' / ')}`][stage]}
 </article>`
 }).join('');
 const ranks=(d.evolution.response||[]).filter(a=>a[3]>=3&&a[4]!=null).sort((a,b)=>a[4]-b[4]);
 const slow=(d.evolution.response||[]).filter(a=>a[1]>=3&&a[2]!=null).sort((a,b)=>b[2]-a[2]);
 return panel17('Household / 01','Readiness & monitoring',`<div class="grid17"><article><h3>${live17(c)?p.issues.length+' checks flagged':'Last snapshot · '+c.date(p.at)}</h3>
 ${d.focus.equipment.map(a=>row(esc(a.name||a.key||'Equipment'),esc(a.status)+(a.value!=null?' · '+c.fmt(a.value)+'%':'')+(a.at?' · '+c.date(a.at):''))).join('')||'No alarm or battery inputs configured.'}
 <p>${esc(p.issues.join(' · '))}</p>${row('Maintenance',esc(d.focus.maintenance||'No date configured'))}</article>
 <article><h3>Room response</h3>${[['Earliest paired rise',ranks[0],4],['Slowest return',slow[0],2]].map(([label,a,i])=>row(label,a?esc(d.room_quality[a[0]]?.name)+' · '+Math.round(a[i]/60)+' min · n='+a[i-1]:'Need 3 observations')).join('')}
 <small>Median intervals · higher than usual in ${p.above.length} rooms. Patterns do not identify a cause.</small></article></div>
 <h3>Monitor commissioning</h3><div class="options16">${step.map((name,i)=>`<button data-step17="${i}" aria-pressed="${i===stage}">${i+1} · ${name}</button>`).join('')}</div>
 <div class="grid17">${wizard||'No profiles. Choose an HA device or individual channels in Air options to begin.'}</div>
 <details open><summary>Particle investigations</summary>${p.monitors.filter(m=>m.change).map(m=>row('Profile '+m.slot+' · '+c.date(m.change[0]),m.change[1].map(([k,n,u])=>esc(k)+' '+(n>0?'+':'')+n+' '+esc(u||'')).join(' · '))).join('')||'No paired changes recorded.'}<small>Changes alongside a PM2.5 jump · independent samples up to 15 minutes apart.</small></details>
 <details><summary>Purifier performance by speed</summary>${p.lab.map(([fan,r,pct,n,v,e])=>row('Fan '+(fan+1)+' · '+esc(d.room_quality[r]?.name)+' · '+(pct?pct+'%':'speed unknown'),n+' runs · '+v+' pp/h · '+(e==null?'energy gap':e+' pp/Wh'))).join('')||'Waiting for completed sessions.'}<small>Median percentage points of particle reduction per hour and per Wh. Compare similar conditions. Service history below.</small></details>`)
}
function investigation17(c){
 const d=c.d,p=d.pulse;
 const groups=new Map();
 for(const a of d.points){
  if(a.t>c.now||c.now-a.t>86400)continue;
  const id=a.group||a.id;if(!groups.has(id))groups.set(id,[]);groups.get(id).push(a)
 }
 const rows=[...groups.values()].sort((a,b)=>b.length-a.length).slice(0,6).map(g=>{
 const power=g.map(x=>x.frp).filter(Number.isFinite),freq=new Set(g.map(a=>Math.floor(a.t/1800)));
 const bins=Array.from({length:12},(_,i)=>g.filter(a=>Math.floor((c.now-a.t)/7200)===11-i).length);
 return `<article><b>${esc(g[0].group||g[0].source)} · ${g.length} observations</b>
 <div class="bins17">${bins.map(n=>`<i style="height:${4+96*n/Math.max(...bins)}%" title="${n}"></i>`).join('')}</div>
 ${freq.size} half-hour blocks · ${power.length?'peak FRP '+c.fmt(Math.max(...power))+' MW':'FRP gap'} · ${c.distance(Math.min(...g.map(a=>a.km)))}</article>`
 }).join('');
 return panel17('Investigation / 01','Development over 24 hours',`<div class="grid17">${rows||'No retained groups'}</div>
 <p>Two-hour bins · observation concentration by group. Gaps can reflect sampling. Power and frequency cannot establish spread or resolution.</p>
 ${timeline11(c).filter(a=>a[2]==='agency'&&a[0]>=c.now-86400&&a[0]<=c.now).slice(0,5).map(([t,v])=>row(c.date(t),esc(v))).join('')}
 <details><summary>Recurring heat sites · ${p.sites.length}</summary>
 <p>At least three retained dates in a 0.05° cell. Labels are shared local hypotheses. They never suppress alerts.</p>
 ${p.sites.map(([k,n,v,label],i)=>`<div class="options16"><b>${esc(k)} · ${n} days · ${v} observations</b>
 <select aria-label="Interpretation ${i+1}" id="site17-${i}" ${c.editable?'':'disabled'}>${['Unreviewed','Industrial','Agricultural','Other'].map(a=>`<option ${a===label?'selected':''}>${a}</option>`).join('')}</select>${c.editable?`<button data-site17="${i}">Save label</button>`:''}</div>`).join('')}</details>`)
}
function frame17(c,t){
 c={...c,d:snapshot18(c.source18||c.d,t,c.known12)};
 const pts=c.d.points.filter(a=>a.t<=t&&t-(c.known12?a.received:a.t)<3600&&(!c.known12||a.received<=t));
 const met=c.d.archive?.find(r=>r.t<=t&&t-r.t<3600&&(!c.known12||r.received<=t));
 const decisions=(c.d.decisions||[]).filter(r=>r.t<=t&&t-r.t<3600).map(r=>[r.t,r.device,r.result]);
 return {t,observations:pts.length,windFrom:met?.wind_direction_10m??null,indoor:sampleAt(c,'indoor',t)?.[1]??null,outdoor:sampleAt(c,'outdoor',t)?.[1]??null,decisions}
}
function marks17(c){return (c.marks17?.get(key11(c,"notes18"))||[]).filter(a=>a[0]<=c.now&&a[0]>=c.now-c.hours*3600)}
function studio17(c,t){
 const compare=c.compare11&&c.compare11<t?c.compare11:t-3600;
 return panel17('Playback studio / 03','Compare snapshots',`<div class="options16">
 <label>Step <select id="interval17">${[5,15,30,60,120].map(v=>`<option value="${v}" ${v===(c.interval17||60)?'selected':''}>${v} min</option>`).join('')}</select></label>
 <button id="pin17">${c.compare11?"Reference · "+c.date(c.compare11):"Use as reference"}</button><input maxlength="96" id="note17" aria-label="Session annotation" placeholder="Session annotation"><button id="save17">Bookmark</button></div>
 <div class="grid17">${[compare,t].map(a=>{const f=frame17(c,a);return `<article><b>${c.date(a)}</b>
 ${row('Heat · past hour',f.observations+' retained')}${row('Wind from',f.windFrom==null?'Gap':compass(f.windFrom))}
 ${row('Indoor / outdoor',particle(c,f.indoor)+' / '+particle(c,f.outdoor))}${row('Delivery decisions',f.decisions.length?f.decisions.map(x=>esc(x[2])).join(', '):'None retained')}</article>`}).join('')}</div>
 <div class="options16">${marks17(c).map(([at,n])=>`<button data-jump16="${at}">${c.date(at)} · ${esc(n)}</button>`).join('')}${marks17(c).length?'<button id="clear17">Clear bookmarks</button>':''}</div>
 <small>Session only · the export includes bookmarks through this time. Missing samples show —. Use the timeline controls for speed and fullscreen.</small>`)
}
function bind17(c,root,submit){
 if(root.querySelector('#trial17'))root.querySelector('#trial17').value=c.trial17||'';
 const id=k=>root.querySelector('#'+k+'17'),on=(k,fn,type='onclick')=>{if(id(k))id(k)[type]=fn};
 const each=(k,fn)=>root.querySelectorAll('[data-'+k+'17]').forEach(b=>b.onclick=()=>fn(b.dataset[k+'17']));
 each('go',k=>c.action('view-'+k));
 each('dock',k=>{c.action('view-'+k);root.querySelector('header')?.scrollIntoView({block:'start'});root.querySelector('[data-do="view-'+k+'"]')?.focus({preventScroll:true})});
 each('step',v=>{c.stage17=+v;c.draw();root.querySelector('[data-step17="'+v+'"]')?.focus()});
 each('site',i=>submit('site17',c.d.pulse.sites[i][0],{label:root.querySelector('#site17-'+i).value}));
 on('interval',e=>{c.interval17=+e.target.value},'onchange');
 on('pin',()=>{c.compare11=c.cursor||c.now;c.draw()});
 on('save',()=>{c.marks17??=new Map();c.marks17.set(key11(c,"notes18"),[[c.cursor||c.now,id('note').value.trim().slice(0,96)||'Snapshot'],...marks17(c)].slice(0,24));c.draw()});
 on('clear',()=>{c.marks17?.delete(key11(c,"notes18"));c.draw()});
 on('compare',e=>{c.compare17=+e.target.value;if(c.compare17)c.density16=1;c.draw()},'onchange');
}
function comparison17(c){
 if(!c.d.pulse)return '';
 const today=c.d.pulse.date,rows=Object.values(c.d.archive16?.density||{}),n=c.compare17||0;
 const earlier=rows.filter(r=>r[0]===today-n);
 const sum=items=>items.reduce((x,a)=>x+a[4],0);
 return `<label>Compare today with <select id="compare17">${[[0,'Off'],[1,'Yesterday'],[7,'One week ago'],[30,'30 days ago'],[90,'90 days ago']].map(([v,a])=>`<option value="${v}" ${n===v?'selected':''}>${a}</option>`).join('')}</select></label>
 ${n?`<small id="legend17">Filled dots today · ${sum(rows.filter(r=>r[0]===today))} retained. Rings · ${earlier.length?sum(earlier)+' retained':'no matching history'}. Days may be incomplete.</small>`:''}`
}
function field16(c){
 const d=c.d,l=d.lens;if(!l||c.cursor||c.view!=='overview'||c.wall9)return '';
 const live=current10(c),window16=live&&current8(d.health.Weather,c.online,c.now)&&l.arrival,f=d.focus,alarm=live&&f.equipment?.some(x=>x.status==='alarm'),r=d.reports.find(a=>!a.out&&!a.missing&&current8(d.health[a.agency],c.online,c.now)&&(!a.expires||a.expires>c.now));
 const pick=!live?'system':alarm?'house':!l.full?'system':r&&f.agency_count?'incidents':window16?'map':'air';
 const page=alarm?'house':c.mode16||((c.settings.adaptive16||c.auto16)?pick:'air');
 const head={house:'Household',incidents:'Incident',map:'Watch',air:'Everyday',system:'Coverage'}[page];
 const mark=!live?'Last known data':alarm?'Detector alarm':!l.full?'Limited observations':page==='house'?alarm?'Detector alarm':'Equipment review':page==='incidents'?r?.name||'Agency review':window16?'Possible transport':'Wind and satellite review';
 const note=!live?'Check the connection and report times.':alarm?'Check the reporting detector and follow local emergency guidance.':!l.full?'Check missing or delayed sources.':page==='house'?l.rooms.length+' monitored indoor areas · '+(d.evolution.checks||d.evolution.bad).length+' input checks':page==='incidents'?f.agency_count+' agency records · Check the original source.':window16?'Nearest aligned group · release assumed now':'No supported arrival window. Check wind and heat coverage.';
 const x=window16,y=live&&d.Weather.find(a=>a.t<=c.now&&c.now<a.t+3600&&current8(d.health.Weather,c.online,c.now)&&!d.health.Weather.error);
 const axis=x?x.deg:y?.wind_direction_10m;
 const winds=Array.from({length:48},(_,i)=>y?d.outlook?.[i]:null);
 const peak=Math.max(1,...winds.map(row=>row?.speed||0));
 return `<section class="command16" data-view16="${page}">
 <div class="mast16"><div><b class="eyebrow">${esc(d.name)} · ${head}</b><h2>${esc(mark)}</h2>
 <div>${esc(note)}</div>
 ${x&&!alarm&&!['house','incidents'].includes(page)?`<strong><span>${c.date(x.start)}</span> <span>– ${c.date(x.end)}</span></strong><small>Surface wind scenario · smoke unverified · ${esc(x.source)} · ${c.distance(x.km)} ${compass(x.deg)}</small>`:''}
 <div class="options16"><button id="open16">${page==='map'?'Explore wind':page==='house'?'Review sensors':page==='system'?'Review data':page==='incidents'?'Review incident':'Explore air'}</button>
 <select id="mode16" aria-label="Command centre display">${[['auto','Adaptive'],['air','Everyday'],['map','Watch'],['incidents','Incident'],['house','Household'],['wall','Wall display']].map(([v,k])=>`<option value="${v}" ${(c.mode16||((c.settings.adaptive16||c.auto16)?'auto':'air'))===v?'selected':''}>${k}</option>`).join('')}</select></div></div>
 <div class="instrument16"><svg viewBox="0 0 204 204" role="img" aria-label="Source bearing ${Number.isFinite(axis)?Math.round(axis)+' degrees':'unavailable'}">
 ${[40,68,86].map((r,i)=>`<circle cx="102" cy="102" r="${r}" fill="none" stroke="currentColor" stroke-opacity="${i===2?.6:.22}" stroke-width="${i===2?6:1}" stroke-dasharray="${i===2?'1 4.4':'3 5'}"/>`).join('')}
 ${['N','E','S','W'].map((k,i)=>`<text x="${[102,197,102,7][i]}" y="${[10,106,201,106][i]}" fill="currentColor" text-anchor="middle" font-size="11">${k}</text>`).join('')}
 ${Number.isFinite(axis)?`<g transform="rotate(${axis} 102 102)"><path d="M102 102L62 33A80 80 0 0 1 142 33Z" fill="var(--heat12)" opacity=".19"/><path d="M102 102V22" stroke="var(--heat12)" stroke-width="2" stroke-dasharray="5 5"/><circle cx="102" cy="23" r="6" fill="var(--heat12)"/></g>`:''}
 <circle cx="102" cy="102" r="32" fill="var(--paper)" stroke="var(--aqua)"/><text x="102" y="108" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor">${Number.isFinite(axis)?compass(axis):'—'}</text></svg>
 <small>${x?'Heat bearing':'Wind from'}</small></div>
 <div class="scope16"><div class="bar12"><b>48 h · surface wind</b><small>${y?c.fmt(y.wind_speed_10m)+' km/h now':'Unavailable'}</small></div>
 <div class="bars16">${winds.map((r,i)=>`<button data-wind16="${i}" aria-label="Model hour ${i+1}" title="${r?c.date(r.t):'Gap'}" ${!y||r?.speed==null?'disabled':''} style="--fill16:${Math.round((r?.speed||0)*88/peak)+5}%;--ink16:${r?.aligned?'var(--heat12)':'var(--aqua)'}"></button>`).join('')}</div>
 <div class="bar12"><small>Now</small><small>+24 h</small><small>+48 h</small></div>
 <small>Height shows speed · highlighted hours indicate alignment. Select an hour to inspect the map.</small></div>
 </div>${overview17(c)}</section>`
}

function transport16(c){
 const d=c.d,l=d.lens;if(!l||c.cursor)return '';
 const ready=current10(c)&&current8(d.health.Weather,c.online,c.now),w=ready&&l.arrival, n=Math.max(0,c.wind11||0);
 return `<section class="deck11 field15 transport16"><div class="bar12"><h2>Wind transport · 48 h</h2><button id="windplay16" ${!ready||!d.Weather.length?'disabled':''}>${c.clock16?'Pause wind':'Animate wind'}</button><button id="windstop16">Now</button><b>+${n} h</b></div>
 <div class="flow16">${Array.from({length:48},(_,i)=>{const q=ready?d.outlook?.[i]:null;return `<button data-wind16="${i}" aria-label="Forecast step ${i+1}" aria-pressed="${i===n}" ${!current10(c)||q?.speed==null?'disabled':''}><span style="transform:rotate(${(q?.wind||0)+180}deg)">${q?.wind==null?'·':'↑'}</span>${i}</button>`}).join('')}</div>
 <p>${w?`<b>Nearest aligned group · possible arrival · ${c.date(w.start)} – ${c.date(w.end)}</b> · ${w.steps.length} wind intervals · heat observed ${c.date(w.at)}. `:'No supported estimate. '}Assumes continuous release now and aligned surface wind at this place. The ±25% speed range is a sensitivity check. No measured plume, probability or fire spread.</p>
 <div class="options16">${comparison17(c)}<label>Historical density <select id="density16" aria-label="Historical density">${['Off','All retained days','Dec–Feb','Mar–May','Jun–Aug','Sep–Nov'].map((k,i)=>`<option value="${i}" ${c.density16===i?'selected':''}>${k}</option>`).join('')}</select></label><small>${c.density16?Object.keys(d.archive16?.density||{}).length+' retained cell-days · brighter means more detections · 0.05° cells · incomplete history possible':'Local aggregates only'}</small></div></section>`
}

function compare16(c){
 const d=c.d,l=d.lens;if(!l)return '';
 const a=l.trend,ok=current10(c);
 return `<section class="deck11 field15"><div class="bar12"><h2>Observation coverage</h2><b class="flag15">${ok&&l.full?esc(a.label):'Limited coverage'}</b></div>
 <div class="cells11">${l.feeds.map(([k,on,t,last,n,delay])=>`<article><b>${esc(k)}</b><strong>${ok&&on?'Reporting':'Check source'}</strong>${row('Feed checked',t?c.date(t):'—')}${row('Latest heat',last?c.date(last):'—')}${row('30 min blocks',n)}${row('Median delay',delay==null?'—':Math.round(delay/60)+' min')}</article>`).join('')}</div>
 <p>${a.retained===false?'Insufficient history for both UTC days. Counts may be partial. ':''}Two previous UTC days · ${a.counts.join(' → ')} detections · ${a.hours.join(' / ')} complete hours · ${a.blocks.join(' / ')} acquisition blocks. Only comparable days get directional trends. Heat timestamps indicate observed activity. Actual passes and cloud-free opportunities are unknown.</p>
 ${(l.bulletins||[]).map(([source,status,event,end])=>row(esc(source),!ok?'Unavailable':end&&end<=c.now?'Outside validity':esc(status+' '+event))).join('')}</section>`
}


function replay16(c,t){
 const d=c.d,end=c.now,start=end-c.hours*3600,frames=timeline11(c).filter(r=>r[0]<=t);
 const tracks=[['Heat','heat'],['Agency','agency'],['Particles','particle'],['Devices','equipment'],['Delivery','phone'],['Automation','automation']];
 const x=a=>Math.min(100,Math.max(0,(a-start)*100/(end-start)));
 const archive=(d.archive||[]).filter(r=>r.t>=start&&r.t<=t);
 const wf=archive.find(r=>r.t<=t&&r.t+3600>t);
 return `<section class="sync16"><div class="bar12"><b>Synchronised evidence</b><small>${c.date(t)} · ${wf?.wind_direction_10m!=null?compass(wf.wind_direction_10m):'Wind gap'} · Indoor ${particle(c,sampleAt(c,'indoor',t)?.[1])}</small></div>
 ${tracks.map(([name,type])=>{const a=frames.filter(r=>r[2]===type);return `<div class="lane16"><small>${name}</small><div style="--cursor:${x(t)}%">${a.slice(0,90).map(([stamp,text])=>`<i title="${esc(text)}" style="left:${x(stamp)}%"></i>`).join('')}</div><button data-jump16="${a[0]?.[0]||0}" ${a.length?'':'disabled'}>${a.length?c.date(a[0][0],false):'—'}</button></div>`}).join('')}
 <div class="bar12"><small>Wind from · archived intervals</small>${archive.sort((a,b)=>b.t-a.t).slice(0,10).reverse().map(r=>`<span title="${c.date(r.t)}" style="transform:rotate(${(r.wind_direction_10m||0)+180}deg)">${r.wind_direction_10m==null?'·':'↑'}</span>`).join('')}</div>
 <small>${esc(frames[0]?.[1]||'No retained event by this time')} · select a time to jump</small></section>`
}

function equipment16(c){
 const d=c.d,l=d.lens;if(!l)return '';
 return `<section class="deck11 field15"><div class="bar12"><h2>Air response</h2><small>${current10(c)?'Local reference':'Last known history'}</small></div>
 <div class="cells11">${l.rooms.map(r=>`<article><b>${esc(d.room_quality[r.index]?.name)}</b><strong>${r.lag==null?'Awaiting paired rises':Math.round(r.lag/60)+' min median lag'}</strong><small>${r.times} outside-first episodes</small>${r.stats.map(([n,x],i)=>row(['Local hour','Same weekday','Same season'][i]+' · '+n,particle(c,x))).join('')}</article>`).join('')||'Map indoor PM2.5 in integration options.'}</div>
 <small>Median at this hour · minimum five prior days. Timing alone cannot determine origin.</small>
 ${(d.review?.devices||[]).map((fan,i)=>`<article class="maintenance16"><div class="bar12"><b>${esc(fan.name||'Purifier '+(i+1))}</b>${c.editable?`<button data-service16="${i}">Record filter service</button>`:''}</div>
 ${l.devices.filter(a=>a.fan===i).map(a=>row(esc(d.room_quality[a.room]?.name)+' · '+c.date(a.end),c.fmt(a.speed)+' pp/h · Δ '+c.fmt(a.delta)+' pp · '+(a.wh==null?'Energy gap':a.wh+' Wh'))).join('')||'Awaiting comparable runs'}
 <small>Manual service history · ${(l.service[i]||[]).slice(-5).map(([t])=>c.date(t)).join(' · ')||'No entries'} · Review dates remain manual.</small></article>`).join('')}
 <details id="discover16"><summary>Suggested monitor mappings</summary>${suggest16(c)}</details></section>`
}
function suggest16(c){
 if(!c.editable)return 'Administrator access required.';
 const groups=new Map(),units={pm25:['µg/m³','μg/m³','ug/m³'],pm10:['µg/m³','μg/m³','ug/m³'],carbon_monoxide:['ppm'],carbon_dioxide:['ppm'],humidity:['%'],temperature:['°C','°F'],volatile_organic_compounds:['µg/m³','μg/m³','mg/m³'],aqi:['','AQI'],battery:['%'],formaldehyde:['µg/m³','μg/m³','mg/m³','ppb','ppm']};
 for(const [id,ent] of Object.entries(c.h.entities||{})){
  const s=c.h.states[id],attr=s?.attributes,k=attr?.device_class||(/hcho|formaldehyde/i.test(id)?'formaldehyde':null),dev=ent.device_id;
  if(!s||!dev||!id.startsWith('sensor.')||!Object.hasOwn(units,k))continue;
  if(!groups.has(dev))groups.set(dev,[]);
  groups.get(dev).push([k,attr.friendly_name||id,units[k].includes(attr.unit_of_measurement||'')&&Number.isFinite(Number(s.state))&&!attr.restored&&Math.abs(c.now-Date.parse(s.last_reported||s.last_updated)/1000)<=(k==='battery'?86400:1800)]);
 }
 return 'In Air options, select a device for an empty profile. Check the suggested units first.'+[...groups].filter(([,rows])=>rows.some(([k])=>!['battery','temperature','humidity'].includes(k))).map(([id,rows])=>`<h3>${esc(c.h.devices?.[id]?.name_by_user||c.h.devices?.[id]?.name||rows[0][1])}</h3>${rows.map(([k,name,valid])=>row(esc(name),valid?esc(k):'Check units or state')).join('')}`).join('')
}

function drill16(c){
 const d=c.d,q=d.policy?.quiet||[0,0],zones=Object.entries(d.studio?.zones||{}).filter(([,z])=>z.limit);
 const cases=[['alarm','Detector alarm'],['inner17','Inward report · inner zone'],['official','Agency update'],['escalated','Escalation'],['arrival16','Possible transport'],['restored16','Coverage recovery'],...zones.map(([k])=>['area16:'+k,k])];
 const chosen=cases.find(([k])=>c.drill16===k)||cases[0],key=chosen[0],zone=zones.find(([k])=>'area16:'+k===key)?.[1],alarm=key==='alarm';
 const hour=c.hour16??Number(new Intl.DateTimeFormat('en-GB',{timeZone:d.zone,hourCycle:'h23',hour:'2-digit'}).format(new Date()));
 const category=zone||key==='inner17'||key.endsWith('16')?'intelligence':key;
 return `<section class="deck11 field15"><div class="bar12"><h2>Notification rehearsal</h2><b class="flag15">Offline · no delivery</b></div>
 <div class="options16"><select id="drill16" aria-label="Fictional event">${cases.map(([k,name])=>`<option value="${esc(k)}" ${key===k?'selected':''}>${esc(name)}</option>`).join('')}</select>
 <select id="hour16" aria-label="Fictional local hour">${Array.from({length:24},(_,i)=>`<option value="${i}" ${i===hour?'selected':''}>${String(i).padStart(2,'0')}:00</option>`).join('')}</select>${esc(d.zone)}</div>
 <p>Example · ${esc(d.name)} · ${esc(chosen[1])}${zone?' · threshold held for '+(zone.hold||0)+' min':''}</p>
 <div class="cells11">${(d.simulation||[]).map(a=>{
 const id=a.history_number||a.number,s=alarm?a.alarm:a.normal;
 const reason=!current10(c)||d.storage_error?'Unavailable':a.excluded.includes(category)?'Category or profile off':key==='inner17'&&a.inner17!=='Eligible'?esc(a.inner17||'Rule off'):key==='arrival16'&&!d.lens?.arrivalNotice||key==='restored16'&&!d.lens?.restoreNotice?'Rule off':zone&&!zone.route?.includes(id)?'Zone excluded':!alarm&&d.paused>c.now?'Paused':!(key==='inner17'&&a.night17)&&(!alarm||!d.lens?.override)&&(hour-q[0]+24)%24<(q[1]-q[0]+24)%24?'Quiet hours':'Eligible';
 return `<article><b>Device ${id}</b><strong>${reason}</strong><small>${s?.push?.sound?.critical?'Critical · '+esc(s.push.sound.name):s?.channel==='alarm_stream'?'Alarm stream':s?.channel?'Standard sound':'Device default'}</small></article>`
 }).join('')||'Phone targets disabled'}</div><small>Hypothetical new event. Cooldowns, duplicates, incident overrides and handset settings still apply at delivery.</small></section>`
}
function dossier16(c){
 const d=c.d,report=d.reports.find(r=>r.id===c.caseId)||d.reports[0];
 if(!report)return '';
 const associations=(d.log15?.associations||[]).filter(a=>a[0]===report.id&&!['Linked locally','Dismissed'].includes(a[2]));
 const groups=new Set(associations.map(x=>x[1])),points=d.points.filter(p=>groups.has(p.group)).sort((a,b)=>a.t-b.t);
 const sources=new Set(points.map(x=>x.source));
 return `<section class="deck11 field15"><div class="bar12"><h2>Incident evidence · ${esc(report.name)}</h2><b class="flag15">${current10(c)&&!report.out&&!report.missing&&(!report.expires||c.now<report.expires)&&current8(d.health[report.agency],c.online,c.now)&&!d.health[report.agency].error?'Agency · '+esc(report.status):'Last known record'}</b></div>
 <div class="cells11"><article><b>Observation groups</b><strong>${groups.size} · ${points.length} points</strong><small>${esc([...sources].join(' · ')||'No comparison')}</small></article><article><b>Timing and geometry</b><strong>${associations.filter(a=>a[3]&&a[4]).length} joint matches</strong><small>Within six hours and inside published area</small></article><article><b>Observation span</b><strong>${points.length?Math.round((points.at(-1).t-points[0].t)/60)+' min':'—'}</strong><small>Retained group records</small></article></div>
 <small>Review provenance below. These observations cannot establish fire identity, size, spread or resolution.</small></section>`
}
function sharing16(c){
 const map=new Map();
 for(const e of c.all){
 const d=e.attributes.fwg;
 if(c.h.connected===false||e.state==='unavailable'||!(c.now>=d.focus?.at&&c.now-d.focus.at<180))continue;
 for(const r of d.reports)if(!r.missing&&!r.out&&(!r.expires||r.expires>c.now)&&current8(d.health[r.agency],true,c.now)&&!d.health[r.agency].error){
 const key=r.agency+' · '+r.id;if(!map.has(key))map.set(key,[]);
 map.get(key).push({d,r,index:c.all.indexOf(e),t:d.lifecycles?.[r.id]?.first||r.first||null})
 }}
 const groups=[...map].filter(([,rows])=>rows.length>1);
 return `<section class="deck11 field15"><h2>Shared incident sequence</h2>${groups.map(([key,list])=>`<b>${esc(key)}</b>${list.sort((a,b)=>(a.t??Infinity)-(b.t??Infinity)).map(({d,r,t,index})=>row(`<button data-place15="${index}">${esc(d.name)}</button> · `+(t?c.date(t):'First seen unknown'),c.distance(r.km)+' · Place alignment '+(d.studio?.facts['Wind aligned']==null?'unknown':d.studio.facts['Wind aligned']?'possible':'absent')+' · '+(d.watch?.[r.id]?.ack?'Acknowledged':d.watch?.[r.id]?'Watching':'Unwatched')+' · '+(d.profile?.phones||0)+' targets')).join('')}`).join('')||'No shared current records among visible places.'}<small>Watch status and notification policy remain independent per place. Times use the selected place. Alignment is place-wide and cannot attribute smoke to the incident.</small></section>`
}


function editor16(e){
 e.insertAdjacentHTML('beforeend','<label><input type="checkbox" id="adaptive16" '+(e.c.adaptive16?'checked':'')+'> Adaptive command centre · prioritise live evidence</label>');
 e.querySelector('#adaptive16').onchange=ev=>{
  e.c={...e.c,adaptive16:ev.target.checked};
  e.dispatchEvent(new CustomEvent('config-changed',{detail:{config:e.c},bubbles:true,composed:true}))
 }
}
function polygon16(c,a){
 const r=a.hole==null?a.ring:a.holes?.[a.hole]||[];
 return `<div class="editor16"><div class="options16">
 <label>Colour <select id="tone16">${['Signal','Amber','Primary','Text'].map((k,i)=>`<option value="${i}" ${i===a.tone?'selected':''}>${k}</option>`).join('')}</select></label>
 <label>Hold minutes <input type="number" id="hold16" min="0" max="1440" value="${+a.hold||0}"></label>
 <button id="hole16" ${a.hole==null?(a.ring.length<3||a.holes?.length>=4?'disabled':''):r.length<3?'disabled':''}>${a.hole==null?'Draw exclusion':'Finish exclusion'}</button>
 ${a.holes?.length?'<button id="drop16">Remove last exclusion</button>':''}</div>
 <small>${a.hole==null?'Outer boundary':'Exclusion '+(a.hole+1)} · Select a corner, then tap a replacement position on the map.</small>
 <div class="options16">${r.map(([x,y],i)=>`<button data-vertex16="${i}" aria-pressed="${a.vertex===i}" title="${x}, ${y}">${i+1}</button>`).join('')}</div>
 <div class="options16">${a.limit?'Custom advisory recipients '+(c.d.simulation||[]).map(p=>`<label><input type="checkbox" data-route16="${p.history_number||p.number}" ${a.route?.includes(p.history_number||p.number)?'checked':''}>Device ${p.history_number||p.number}</label>`).join(''):''}</div>
 <small>Opt in per device. Requires intelligence alerts. Quiet hours, profile and cooldown still apply. Hold time affects phone advisories only.</small></div>`
}
function stop16(c){clearInterval(c.clock16);c.clock16=null}
function bind16(c,root,submit,pairs){
 const el=k=>root.getElementById(k+'16'),on=(k,fn,mode='onclick')=>{if(el(k))el(k)[mode]=fn};
 const all=(name,fn)=>root.querySelectorAll('[data-'+name+'16]').forEach(b=>b.onclick=()=>fn(+b.dataset[name+'16'],b));
 if(c.view!=='map'||c.cursor||!current10(c)||!el('windplay')||el('windplay').disabled)stop16(c);
 on('mode',e=>{const v=e.target.value;if(v==='wall')return c.action('nine-wall');c.mode16=v==='auto'?null:v;c.auto16=v==='auto';c.draw()},'onchange');
 on('open',()=>{const k=el('open').closest('[data-view16]').dataset.view16;if(k==='map'){c.wind=true;c.corridor=true;c.wind11=0;c.scope='local'}c.action('view-'+k)});
 const step=n=>{c.wind11=n;c.wind=true;c.corridor=true;c.scope='local';if(c.view!=='map')c.action('view-map');else c.draw()};
 all('wind',n=>{stop16(c);step(n)});
 on('windplay',()=>{
  if(c.clock16){stop16(c);return c.draw()}
  c.clock16=setInterval(()=>{if(!c.isConnected||document.hidden||!current10(c)||c.cursor||c.view!=='map'){stop16(c);return}
   if(c.wind11>=47){stop16(c);return c.draw()}step(Math.max(0,c.wind11||0)+1)
  },matchMedia('(prefers-reduced-motion: reduce)').matches?2000:1100);
  step(c.wind11>=47?0:Math.max(0,c.wind11||0))
 });
 on('windstop',()=>{stop16(c);step(0)});
 on('density',e=>{c.compare17=0;c.density16=+e.target.value;c.draw()},'onchange');
 all('jump',time=>{if(time){c.stop();c.seek(time)}});
 for(const k of ['hour','drill'])on(k,e=>{c[k+'16']=k==='hour'?+e.target.value:e.target.value;c.draw()},'onchange');
 all('service',(i,b)=>{if(b.dataset.ready)return submit('service16',String(i));b.dataset.ready=1;b.textContent='Confirm service today'});
 for(const op of ['edit','copy'])all(op,i=>{
  const [name,z]=pairs[i],a=structuredClone(z);
  c.sketch15={...a,name:op==='copy'?name+' copy':name,original:op==='edit'?name:null,route:op==='edit'?(a.route||[]):[]};c.measure=false;c.draw()
 });
 const a=c.sketch15;if(!a)return;
 a.holes??=[];a.route??=[];
 if(a.original&&root.getElementById('zone15'))root.getElementById('zone15').readOnly=true;
 on('tone',e=>{a.tone=+e.target.value;c.draw()},'onchange');
 on('hold',e=>a.hold=e.target.valueAsNumber,'oninput');
 all('route',(n,b)=>{a.route=a.route.filter(x=>x!==n);if(b.checked)a.route.push(n)});
 all('vertex',i=>{a.vertex=a.vertex===i?null:i;c.draw()});
 on('hole',()=>{a.vertex=null;if(a.hole==null){a.holes.push([]);a.hole=a.holes.length-1}else a.hole=null;c.draw()});
 on('drop',()=>{a.holes.pop();a.vertex=a.hole=null;c.draw()});
}

const modes15={overview:'Everyday',map:'Wind & zones',incidents:'Incident',house:'Household',air:'Atmosphere',timeline:'Playback',sites:'Portfolio',wall:'Wall display'};
function switch15(c){
 const a=c.settings.workspaces||{};
 return `<select id="space15" aria-label="Switch workspace"><option value="">Workspace</option>${Object.entries(modes15).filter(([k])=>!c.settings.hidden?.includes(k==='wall'?'overview':k)).map(([k,n])=>`<option value="${k}">${n}</option>`).join('')}${Object.keys(a).map((k,i)=>`<option value="slot${i}">${esc(a[k].name)}</option>`).join('')}</select>`
}
function editor15(e){
 const groups=e.c.workspaces||{};
 e.insertAdjacentHTML('beforeend',`<fieldset><legend>Named workspaces · this card</legend><label>Save to <select id="slot15">${Array.from({length:6},(_,i)=>`<option value="${i}">${i+1} · ${esc(groups[i]?.name||'Empty')}</option>`).join('')}</select></label> <input id="name15" placeholder="Workspace name" maxlength="35" aria-label="Workspace name"><select id="start15" aria-label="Starting page">${Object.entries(modes15).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select><p>Widgets to show</p>${Object.entries(widgets12).map(([k,n])=>`<label><input type="checkbox" checked data-show15="${k}"> ${n}</label>`).join('')}<button type="button" id="save15">Save workspace</button><button type="button" id="delete15">Remove workspace</button></fieldset>`);
 const read=k=>e.querySelector('#'+k+'15');
 read('slot').onchange=()=>{const v=groups[read('slot').value];read('name').value=v?.name||'';read('start').value=v?.page||'overview';e.querySelectorAll('[data-show15]').forEach(el=>el.checked=!v?.omit?.includes(el.dataset.show15))};
 read('slot').onchange();
 for(const op of ['save','delete'])read(op).onclick=()=>{
  const id=read('slot').value,workspace={...groups};
  if(op==='delete')delete workspace[id];else{
   const page=read('start').value,omit=[...e.querySelectorAll('[data-show15]:not(:checked)')].map(el=>el.dataset.show15);
   workspace[id]={name:read('name').value.trim()||modes15[page],page,omit,widgets:widgetOrder12(e.c),mobileWidgets:e.c.mobileWidgets||[],sizes:e.c.sizes||{},dense:!!e.c.dense,height:e.c.height||'auto',rate:e.c.rate||'1'}
  }
  const config=e.c={...e.c,workspaces:workspace};e.render();e.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}))
 }
}
function evidence15(c){
 const a=c.d.studio;if(!a)return '';
 const live=current10(c),h=live?a.today:null;
 const sections=Object.entries(a.facts);
 return `<section class="deck11 field15"><div class="bar12"><h2>Smoke evidence</h2><span class="flag15">${live&&a.complete?'Conditional · source unknown':'Coverage limited'}</span></div>
 <div class="facts15">${sections.map(([k,v])=>`<article><small>${esc(k)}</small><strong>${!live||v==null?'? Unknown':v?'✓ Present':'– Absent'}</strong></article>`).join('')}</div>
 <p>${live&&a.complete?a.score+' indicators present. ':''}An aligned wind sector is a screening estimate. Indoor sources remain possible.</p>
 <div class="cells11"><article><b>Today · ${esc(c.d.zone)}</b>${row('Alignment',h?Math.floor(h.minutes)+' min':'—')}${row('Indoor elevation',h?Math.floor(h.indoor)+' min':'—')}${row('Outdoor maximum',unit13(c,h?.peak))}</article><article><b>Local model comparison · 1 h</b>${live&&a.adjusted?row(esc(a.adjusted[0])+' · '+a.adjusted[1]+' samples',unit13(c,a.adjusted[2])+' → '+unit13(c,a.adjusted[3])):'<p>Adjustment off or fewer than 24 comparable hours.</p>'}<small>Original → experimental estimate using sector bias. Automations always use the original model.</small></article></div>
 <details><summary>Median model bias by time, season and wind</summary>${Object.entries(a.bias).map(([k,[n,b]])=>row(esc(k)+' · '+n+' h',unit13(c,b))).join('')||'Waiting for matched outdoor measurements.'}</details></section>`
}
function calendar15(c){
 const days={...c.d.log15?.days},s=c.d.studio;if(s?.date&&s.today)days[s.date]=s.today;const list=Object.keys(days).sort(),months=[...new Set(list.map(k=>k.slice(0,7)))].reverse();
 const month=months.includes(c.month15)?c.month15:months[0];
 if(!month)return '<section class="deck11 field15">Exposure calendar · waiting for local history</section>';
 const count=new Date(Date.UTC(+month.slice(0,4),+month.slice(-2),0)).getUTCDate(),week=(new Date(month+'-01T12:00:00Z').getUTCDay()+6)%7;
 const key=c.day15?.startsWith(month)&&days[c.day15]?c.day15:list.filter(x=>x.startsWith(month)).at(-1),v=days[key];
 const slice=list.filter(s=>s.startsWith(month)).map(k=>days[k]);
 return `<section class="deck11 field15"><div class="bar12"><h2>Exposure calendar</h2><select id="month15" aria-label="Exposure month">${months.map(k=>`<option ${k===month?'selected':''}>${k}</option>`).join('')}</select></div>
 <div class="calwrap15"><div class="cal15">${['M','T','W','T','F','S','S'].map(x=>'<small>'+x+'</small>').join('')}${'<i></i>'.repeat(week)}${Array.from({length:count},(_,i)=>{
 const date=month+'-'+String(i+1).padStart(2,'0'),a=days[date];
 return `<button data-day15="${date}" aria-label="${date} ${a?Math.floor(a.minutes)+' minutes aligned':'no record'}" aria-pressed="${key===date}" ${a?'':'disabled'} style="--level:${a?Math.min(76,5+a.minutes/5):0}%">${i+1}${a?.gap?'•':''}</button>`}).join('')}</div>
 <article><b>${key} · ${esc(c.d.zone)}</b>${row('Wind alignment',Math.floor(v.minutes)+' min')}${row('Indoor elevation',Math.floor(v.indoor)+' min')}${row('Outdoor peak',unit13(c,v.peak))}${row('Heat / agency records',v.heat+' / '+v.reports)}${row('Monitoring / gaps',dur13(v.covered)+' / '+dur13(v.gap))}${row('Month · alignment',Math.floor(slice.reduce((n,a)=>n+a.minutes,0))+' min')}</article></div>
 <small>Deeper colour means more alignment time. • marks interrupted or limited coverage. Blank dates lack records. Counts are daily maxima. Alignment alone cannot establish exposure.</small></section>`
}
function household15(c){
 const d=c.d,a=d.studio;if(!a)return '';
 const live=current10(c),roll=d.evolution,gear=d.focus?.equipment||[],devices=d.review.devices||[];
 const registry=c.h.entities||{},found=new Map();
 if(c.editable)for(const [id,r] of Object.entries(registry)){
 const value=c.h.states[id];if(!value||!r.device_id||!['pm25','pm10','carbon_monoxide','carbon_dioxide','volatile_organic_compounds','humidity','temperature','aqi'].includes(value.attributes.device_class))continue;
 if(!found.has(r.device_id))found.set(r.device_id,[]);found.get(r.device_id).push(id)
 }
 const guidance=!live?'Check connectivity and source times.':gear.some(x=>x.status==='alarm')?'Detector reports an alarm. Review the detector and follow local emergency guidance.':a.bad.length||roll.bad.length?'Review unavailable sensors and unit mappings.':a.order.length?'Compare room and outdoor trends. Check ventilation and purifier status.':a.facts['Wind aligned']?'Review outdoor particles, the forecast and official updates.':'Review monitor reporting intervals and scheduled maintenance.';
 return `<section class="deck11 field15"><div class="bar12"><h2>Household readiness</h2><span class="flag15">${live?(roll.checks||roll.bad).length+' input checks':'Last known status'}</span></div><p>${guidance}</p>
 <div class="cells11">${d.room_quality.filter(r=>r.key!=='outdoor').map(r=>{
 const i=d.room_quality.indexOf(r),tag=a.order.find(x=>x[0]===i),p=r.spark||[],change=p.length>1&&p.at(-1)[0]-p.at(-2)[0]<=1800?p.at(-1)[1]-p.at(-2)[1]:null;
 return `<article><b>${esc(r.name)}</b><strong>${unit13(c,live&&r.status==='current'?r.value:null)}</strong>${chart10(p,r.limit,c.now,24)||''}${row('Last change',unit13(c,live&&r.status==='current'?change:null))}${row('Observed coverage',dur13(r.coverage))}${row('Elevated',dur13(r.elevated))}${row('Timing',live&&tag?esc(tag[1])+(tag[2]?' · '+dur13(tag[2]):''):'Inconclusive')}</article>`}).join('')}</div>
 <small>Timing supports investigation only. Reporting does not verify physical alarm function.</small>
 <details open><summary>Equipment and maintenance</summary>${gear.map(x=>row(esc(x.name)+' · '+esc(x.kind),live?esc(x.status):'Unknown')).join('')}${row('Manual review',esc(d.focus.maintenance||'Unscheduled'))}${devices.map((x,i)=>row(esc(x.name),live?esc(x.status)+(a.due.includes(i+1)?' · review due':' · '+esc(a.dates?.[i]||'Unscheduled')):'Unknown')).join('')}</details>
 <details><summary>Monitor channels and cadence</summary>${roll.channels.map(m=>`<h3>${esc(m.name)}</h3>${esc(a.notes[m.slot-1])}${m.values.map(v=>row(esc(v.name),live?esc(v.quality||'Unavailable')+' · '+(v.cadence?v.cadence+' s':'—'):'Unknown')).join('')}`).join('')}${(d.log15?.disputes||[]).slice(-8).reverse().map(([t,k,v])=>row(c.date(t)+' · '+esc(k),unit13(c,v))).join('')}</details>
 ${c.editable?`<details><summary>Discover monitors by Home Assistant device</summary>${[...found].filter(([,ids])=>ids.some(id=>['pm25','carbon_dioxide','carbon_monoxide'].includes(c.h.states[id].attributes.device_class))).map(([k,ids])=>row(esc(c.h.devices?.[k]?.name_by_user||c.h.devices?.[k]?.name||'Monitor'),ids.map(esc).join(' · '))).join('')||'No grouped air channels available.'}</details>`:''}
 <details><summary>Purifier comparisons and cost</summary>${a.trends.map(([i,j,base,value])=>row(esc(devices[i]?.name)+' · '+esc(d.room_quality[j]?.name),c.fmt(base)+'% median → '+c.fmt(value)+'%')).join('')}${roll.sessions.slice(-12).map(x=>row(esc(devices[x.fan]?.name)+' · '+c.date(x.start),x.per==null?'No usable meter span':c.fmt(x.per)+' pp/kWh · '+(x.cost==null?'No tariff':c.fmt(x.cost)+' local currency'))).join('')||'No measured runs.'}<small>Percentage points per kWh. Comparable runs need similar duration and outdoor PM. Do not sum costs across rooms for one run.</small></details></section>`
}
function globe15(c,canvas){
 if(!canvas)return;
 const W=canvas.clientWidth,H=canvas.clientHeight;if(!W||!H)return;
 canvas.width=W*2;canvas.height=H*2;
 const g=canvas.getContext('2d');g.scale(2,2);
 const colors=getComputedStyle(canvas),color=k=>colors.getPropertyValue(k).trim(),scale=Math.min(W/360,H/180),lon=x=>W/2+x*scale,lat=y=>H/2-y*scale;
 g.fillStyle=color('--aqua');g.strokeStyle=colors.color;g.lineWidth=.6;
 for(const list of Object.values(borders))for(const line of list){
  g.beginPath();let x0,gap=false;
  for(let i=0;i<line.length;i+=2){
   let x=lon(line[i]),y=lat(line[i+1]);
   if(x0!=null&&Math.abs(x-x0)>180*scale){gap=true;g.moveTo(x,y)}else g.lineTo(x,y);x0=x
  }
  g.globalAlpha=.23;if(!gap)g.fill();g.globalAlpha=.35;g.stroke()
 }
 const marks=c.all.map((e,i)=>{
  const d=e.attributes.fwg,v=d.location,x=lon(v.longitude),y=lat(v.latitude);
  const active=c.h.connected!==false&&e.state!=='unavailable'&&c.now>=d.focus?.at&&c.now-d.focus.at<180;
  g.fillStyle=!active?colors.color:d.focus.agency_count||d.focus.attention==='alarm'?color('--heat12'):color('--aqua');
  for(const r of [14,5]){g.beginPath();g.arc(x,y,r,0,2*Math.PI);g.globalAlpha=r===5?1:.25;g.fill();g.stroke()}
  if(e.entity_id===c.idPlace){g.globalAlpha=1;g.beginPath();g.arc(x,y,9,0,2*Math.PI);g.stroke()}
  return {i,x,y}
 });
 canvas.onclick=e=>{
  const closest=marks.map(m=>({...m,r:Math.hypot(m.x-e.offsetX,m.y-e.offsetY)})).sort((a,b)=>a.r-b.r)[0];
  if(closest?.r<=20)c.action('site-'+closest.i)
 }
}
function portfolio15(c){
 const a=c.all.map((e,i)=>{const d=e.attributes.fwg,s=d.studio,current=c.h.connected!==false&&e.state!=='unavailable'&&c.now>=d.focus?.at&&c.now-d.focus.at<180;
 return {i,d,s,current,rank:current?d.focus.attention==='alarm'?100:d.focus.agency_count?50:s?.score||0:25}});
 a.sort((x,y)=>c.priority15==='alignment'?(y.current?y.s?.today.minutes||0:-1)-(x.current?x.s?.today.minutes||0:-1):c.priority15==='equipment'?((y.d.evolution?.checks||y.d.evolution?.bad)?.length||0)-((x.d.evolution?.checks||x.d.evolution?.bad)?.length||0):y.rank-x.rank);
 return `<section class="deck11 field15"><div class="bar12"><h2>Property portfolio</h2><select id="rank15" aria-label="Portfolio priority">${['Attention','Alignment','Equipment'].map(x=>`<option ${c.priority15===x.toLowerCase()?'selected':''}>${x}</option>`).join('')}</select></div><div class="world15"><div><canvas id="globe15" role="img" aria-label="World map of monitored places"></canvas><small>Natural Earth · Select a marker or use the place list. Ring marks the selected place.</small></div><div class="cells11">${a.map(({i,d,s,current})=>`<article><b>${esc(d.name)}</b> · ${new Date().toLocaleTimeString(c.h.language,{timeZone:d.zone,hour:'2-digit',minute:'2-digit'})}<strong>${current?esc(d.focus.attention):'Stale'}</strong>${row('Aligned today',current&&s?Math.floor(s.today.minutes)+' min':'—')}${row('Shares / input checks',current?(d.insight13?.shared.length||0)+' / '+((d.evolution?.checks||d.evolution?.bad)?.length??'—'):'—')}${row('Feed gaps',current?d.focus.gaps.map(esc).join(' · ')||'None flagged':'Unknown')}<button data-place15="${i}">Open place</button></article>`).join('')}</div></div></section>`
}
function associations15(c){
 const d=c.d,r=d.reports.find(r=>r.id===c.caseId)||d.reports[0];if(!r)return '';
 const associations=(d.log15?.associations||[]).filter(a=>a[0]===r.id),options=[...new Set([...associations.map(x=>x[1]),...d.points.map(p=>p.group).filter(Boolean)])];
 return `<section class="deck11 field15"><div class="bar12"><h2>Incident evolution</h2><b>${esc(r.name)}</b></div>
 <div class="cells11">${associations.map(([,key,status,inside,near,count])=>{
 const pts=d.points.filter(x=>x.group===key).sort((a,b)=>a.t-b.t),power=pts.filter(x=>Number.isFinite(x.frp)),start=pts[0],last=pts.at(-1);
 return `<article><b>${esc(key)} · ${esc(status)}</b>${row('Area / time', (inside?'In boundary':'Overlap unverified')+' · '+(near?'Within 6 h':'Timing unclear'))}${row('Current observations',count)}${start?row('First / latest',c.date(start.t)+' → '+c.date(last.t))+row('Distance to place',c.distance(start.km)+' → '+c.distance(last.km))+row('Observed span from first',c.distance(Math.max(...pts.map(p=>km15(start,p)))))+row('Radiative power',power.length?c.fmt(power[0].frp)+' → '+c.fmt(power.at(-1).frp)+' MW':'—')+row('Confidence mix',[...new Set(pts.map(p=>p.conf))].slice(0,8).map(v=>esc(v)+' × '+pts.filter(p=>p.conf===v).length).join(' · ')):''}</article>`}).join('')||'No current spatial match.'}</div>
 ${c.editable&&options.length?`<div class="bar12"><select aria-label="Observation group" id="group15">${options.map(k=>`<option>${esc(k)}</option>`).join('')}</select>${['Dismiss','Automatic','Link locally'].map((n,i)=>`<button data-rule15="${i-1}">${n}</button>`).join('')}</div>`:''}
 <small>Local review only. Timing, proximity and apparent changes cannot verify spread or fire identity. Metrics use retained observations.</small><details><summary>Association history</summary>${(d.log15?.journal||[]).filter(x=>x[1]===r.id).reverse().map(([t,id,k,status])=>row(c.date(t),esc(k+' · '+status))).join('')}</details></section>`
}
function km15(a,b){
 const v=Math.sin((a.lat-b.lat)*rad/2)**2+Math.cos(a.lat*rad)*Math.cos(b.lat*rad)*Math.sin((a.lon-b.lon)*rad/2)**2;
 return 12742*Math.asin(Math.min(1,Math.sqrt(v)))
}
function draw15(c){
 const z=Object.entries(c.d.studio?.zones||{}),a=c.sketch15;
 return `<section class="deck11 field15 zones15"><div class="bar12"><b>Custom zones · ${z.length} / 12</b>${c.editable?'<button id="sketch15">'+(a?'Cancel drawing':'Draw polygon')+'</button><button id="import15">Import GeoJSON</button><input type="file" hidden id="file15" accept=".geojson,.json">':''}${z.length?'<button id="export15">Export zones</button>':''}</div>
 ${a?`<div class="bar12"><input id="zone15" maxlength="60" placeholder="Zone name" value="${esc(a.name)}" aria-label="Zone name"><label>Detections <input id="limit15" type="number" min="0" max="100" value="${a.limit}" aria-label="Zone threshold"></label><button id="undo15">Undo</button><button id="finish15" ${a.ring.length<3?'disabled':''}>Save · ${a.ring.length} vertices</button></div><small>Tap the map inside the radius. Use 3–64 points and a unique name. Zero excludes this area from custom zone counts only.</small>${polygon16(c,a)}`:''}
 ${z.map(([k,v],i)=>row(esc(k)+(v.limit?' · '+(current10(c)?v.count??'Coverage incomplete':'—')+' / '+v.limit:' · Exclusion'),c.editable?`<span><button data-edit16="${i}">Edit</button><button data-copy16="${i}">Copy</button><button data-remove15="${i}">Remove</button></span>`:'')).join('')}
 ${c.import15?.length?`<select id="pick15" aria-label="Imported polygons"><option value="" disabled selected>Choose imported polygon</option>${c.import15.map((x,i)=>`<option value="${i}">${esc(x.name)||i+1}</option>`).join('')}</select>`:''}
 <small>Counts use available detections over 24 h. Shading shows directional uncertainty. Wind speed, gusts and hourly turns change the fan. Length is illustrative, never a plume forecast.</small></section>`
}
function export15(name,obj){
 const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(new Blob([JSON.stringify(obj,null,2)],{type:'application/json'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function bind15(c,root){
 const el=id=>root.getElementById(id+'15'),on=(id,fn,k='onclick')=>{if(el(id))el(id)[k]=fn};
 globe15(c,el('globe'));
 const zones=c.d.studio?.zones||{},pairs=Object.entries(zones),idPlace=c.idPlace;
 const submit=async(action,uid,params={})=>{
  try{
   if(!c.editable||c.idPlace!==idPlace)return;
   if(c.h.demo){
    if(action==='polygon')Object.defineProperty(zones,uid,{value:{ring:params.vertices,holes:params.holes,tone:params.tone,hold:params.hold,route:params.numbers,limit:params.delay,count:null},enumerable:true,configurable:true});
    if(action==='site17')c.d.pulse.sites.find(a=>a[0]===uid)[3]=params.label;if(action==='remove_polygon')delete zones[uid];if(action==='service16')c.d.lens.service[uid]=[[c.now,0]];
    if(action==='associate')c.d.log15.journal.push([c.now,uid,params.label,['Dismissed','Automatic','Linked locally'][params.delay+1]])
   }else await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:idPlace,action,uid,...params});
   if(c.idPlace!==idPlace)return;c.sketch15=null;c.problem=''
  }catch{c.problem='Change unavailable. Check permissions, location, radius and geometry.'}c.draw()
 };
 bind17(c,root,submit);bind16(c,root,submit,pairs);on('space',e=>{
  const k=e.target.value;if(!k)return;
  stop16(c);const original=c.config15||c.settings,s=k.startsWith('slot')?Object.values(original.workspaces||{})[Number(k.slice(4))]:null,page=s?.page||k;
  c.settings={...original,...s};c.working15=s;c.stop();c.cursor=null;c.wall9=page==='wall';c.view=c.wall9?'overview':page;c.loaded10=true;c.scope='local';c.theatre10=false;c.speed=Number(c.settings.rate)||1;c.sketch15=null;c.draw()
 },'onchange');
 on('month',e=>{c.month15=e.target.value;c.draw()},'onchange');
 on('rank',e=>{c.priority15=e.target.value.toLowerCase();c.draw()},'onchange');
 for(const b of root.querySelectorAll('[data-day15]'))b.onclick=()=>{c.day15=b.dataset.day15;c.draw()};
 for(const b of root.querySelectorAll('[data-place15]'))b.onclick=()=>c.action('site-'+b.dataset.place15);
 for(const b of root.querySelectorAll('[data-rule15]'))b.onclick=()=>submit('associate',(c.d.reports.find(r=>r.id===c.caseId)||c.d.reports[0]).id,{label:el('group').value,delay:Number(b.dataset.rule15)});
 for(const b of root.querySelectorAll('[data-remove15]'))b.onclick=()=>{const k=pairs[+b.dataset.remove15][0];if(b.dataset.ready)return submit('remove_polygon',k);b.dataset.ready='1';b.textContent='Confirm removal'};
 on('sketch',()=>{c.measure=false;c.sketch15=c.sketch15?null:{name:'',limit:1,ring:[]};c.draw()});
 on('zone',e=>c.sketch15.name=e.target.value,'oninput');on('limit',e=>c.sketch15.limit=e.target.valueAsNumber,'oninput');
 on('undo',()=>{const a=c.sketch15;(a.hole==null?a.ring:a.holes[a.hole]).pop();a.vertex=null;c.draw()});
 on('finish',()=>{
  const {name,limit,ring}=c.sketch15;
  if(!name.trim()||(Object.hasOwn(zones,name.trim())&&name.trim()!==c.sketch15.original)||c.sketch15.hole!=null||!Number.isInteger(c.sketch15.hold??0)||(c.sketch15.hold??0)<0||(c.sketch15.hold??0)>1440||!Number.isInteger(limit)||limit<0||limit>100||ring.some(([lon,lat])=>km15({lat,lon},{lat:c.d.location.latitude,lon:c.d.location.longitude})>c.d.radius)){c.problem='Use a new name, 0–100 detections and points within the monitoring radius.';return c.draw()}
  return submit('polygon',name.trim(),{vertices:ring,delay:limit,holes:c.sketch15.holes||[],tone:c.sketch15.tone||0,hold:c.sketch15.hold||0,numbers:limit?c.sketch15.route||[]:[]})
 });
 on('export',()=>export15('fire-watch-zones.geojson',{type:'FeatureCollection',features:pairs.map(([name,z])=>({type:'Feature',properties:{name,limit:z.limit,tone:z.tone||0},geometry:{type:'Polygon',coordinates:[z.ring,...(z.holes||[])].map(r=>[...r,r[0]])}}))}));
 on('import',()=>el('file').click());
 on('file',async e=>{
  try{
   const file=e.target.files[0];if(!file||file.size>150000)throw Error();
   const raw=JSON.parse(await file.text()),items=raw.type==='FeatureCollection'?raw.features:[raw];
   if(!Array.isArray(items)||!items.length||items.length>12||idPlace!==c.idPlace)throw Error();
   const data=items.map(x=>{
    const g=x.geometry||x,ring=g.coordinates[0].slice();
    if(g.type!=='Polygon'||g.coordinates.length>5||ring.length<4||ring.length>65||ring.some(p=>!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite))||String(ring[0])!==String(ring.pop()))throw Error();
    const holes=g.coordinates.slice(1).map(h=>{if(!Array.isArray(h)||h.length<4||h.length>65||h.some(p=>!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite))||String(h[0])!==String(h.at(-1)))throw Error();return h.slice(0,-1)});
    return {ring,holes,tone:[0,1,2,3].includes(x.properties?.tone)?x.properties.tone:0,name:String(x.properties?.name||'').slice(0,60),limit:Number(x.properties?.limit??1)}
   });
   c.import15=data;c.sketch15=data[0];c.problem='Review each imported shape before saving.';c.draw()
  }catch{c.problem='Choose GeoJSON with up to twelve simple, closed polygons.';c.draw()}
 },'onchange');
 on('pick',e=>{c.sketch15=c.import15[+e.target.value];c.draw()},'onchange');
 on('summary',()=>export15('incident-review.json',{asOf:c.date(c.cursor||c.now),place:c.d.name,snapshot:frame17(c,c.cursor||c.now),bookmarks:marks17(c).filter(([a])=>a<=(c.cursor||c.now)),limitations:"Null fields are gaps. Counts include only retained records.",events:timeline11(c).filter(x=>x[0]<=(c.cursor||c.now)),note:'Observed history only. Heat is unconfirmed.'}));
 on('tour',()=>{c.theatre10=true;c.pause11=true;c.view='timeline';c.stop();c.cursor=c.cursor||c.now-c.hours*3600;c.action('play');c.draw()});
}
function replay15(c,t){
 const asOf=snapshot18(c.source18||c.d,t,c.known12),points=asOf.points.filter(x=>x.t<=t&&t-x.t<=86400&&(!c.known12||x.received<=t)),wind=asOf.archive?.find(r=>r.t<=t&&t-r.t<3600),index=(c.d.story?.history||[]).filter(x=>x[0]<=t&&x[1]!=='Trigger');
 const evt=timeline11(c).filter(x=>x[0]<=t&&x[2]!=='heat').slice(0,4);
 return `<section class="deck11 field15"><div class="bar12"><h2>Incident playback</h2><button id="tour15">Play to next event</button><button id="summary15">Export review</button></div>
 <div class="facts15">${[['24 h observations',points.length],['Model wind',wind?compass(wind.wind_direction_10m):'—'],['Model PM2.5',unit13(c,wind?.pm)],['Equipment changes',index.length],['Cursor',c.date(t,false)]].map(([k,v])=>`<article><small>${k}</small><strong>${v}</strong></article>`).join('')}</div>
 ${evt.map(([at,label])=>row(c.date(at),esc(label))).join('')}<small>Export includes this place name and retained timeline events through the cursor. Keep location history private.</small></section>`
}
function flow15(c){
 const s=c.d.review?.screen,raw=current10(c)?s?.hours?.slice(c.second13?24:0,c.second13?48:24)||[]:[],path=raw.map(([t,k,pm,angle,speed],i)=>{
 const x=i*18+10,y=49-Math.min(42,(pm||0)*1.15);
 return `<g transform="translate(${x} 0)"><title>${esc(c.date(t))} · ${unit13(c,pm)}</title>${angle!=null?`<path transform="translate(0 62) rotate(${+angle+180})" fill="currentColor" d="M0 -6L4 5L0 3L-4 5Z" opacity="${speed>=c.d.wind_min?1:.5}"/>`:''}<rect x="-7" width="14" rx="3" y="${y}" height="${49-y}" fill="${k?'var(--heat12)':'var(--aqua)'}" opacity=".8"/></g>`
 }).join('');
 return `<section class="deck11 field15"><div class="bar12"><h2>Wind and particles</h2><b>${raw.length?c.date(raw[0][0]):'Awaiting forecast'}</b></div><svg class="flow15" viewBox="0 0 434 76" role="img" aria-label="24 hourly model particle bars with downwind arrows">${path}</svg><small>Arrows point downwind. Bars show model PM2.5, clipped at 36.5 µg/m³. Highlighted hours have conditional alignment.</small></section>`
}
function mark15(c){
 if(!c.d.studio||!current10(c))return '';
 return `<div class="mark15" aria-hidden="true"><svg viewBox="0 0 260 88" preserveAspectRatio="none">${Array.from({length:14},(_,i)=>`<path d="M0 ${7+i*5} C65 ${70+i*2} 98 ${-24+i*7} 152 ${22+i*3} S220 ${57+i*4} 260 ${14+i*5}" fill="none" stroke="currentColor" opacity="${.55-i*.025}"/>`).join('')}</svg></div>`
}

function ribbon14(c,first){
 const e=c.d.evolution;if(!e||!current10(c))return '';
 const visible=e.active?.find(a=>a.start===first?.start&&a.end===first?.end);
 const x=visible&&c.d.story?.changes?.findLast(v=>v.id===visible.id);
 return button('v14-air',e.uncertain?'Limited outlook ↗':x?'Forecast · '+esc(x.kinds.join(' + '))+' ↗':'Compare outlooks ↗','Review conditional forecasts and revisions')
}
function air14(c){
 const d=c.d,e=d.evolution;if(!e)return '';
 const changes=d.story?.changes||[],base=e.baseline,live=current10(c),window=e.active[0],last=window&&changes.filter(x=>x.id===window.id).slice(-4).reverse();
 const all=last?.length?[window,...last.filter(x=>x.t!==last[0].t)]:window?[window]:[];
 const start=Math.min(c.now,...all.map(x=>x.start)),span=Math.max(43200,...all.map(x=>x.end-start));
 const bands=all.map((x,i)=>`<div class="band14"><small>${i?c.date(x.t):'Latest'}</small><div><i style="left:${100*(x.start-start)/span}%;width:${100*(x.end-x.start)/span}%"></i></div><b>${c.date(x.start,false)} → ${c.date(x.end,false)}</b></div>`).join('');
 return `<section class="deck11 panel14 journey14"><div class="bar12"><h2>Forecast revisions</h2><b>${!live||e.uncertain?'Comparison paused':window?'Window / '+esc(window.id.slice(0,5)):'No current match'}</b></div>
 ${live?bands:''}
 <div class="cells11"><article><b>Wind shifts · 6 h</b><strong>${live&&e.turn!=null?c.fmt(e.turn)+'°':'—'}</strong><small>Largest turn between consecutive usable hours</small></article><article><b>Outdoor reference</b><strong>${unit13(c,live?base?.value:null)}</strong><small>${base?.n||0} comparable days · local hour and season${live&&base?.high?' · unusually high now':''}</small></article></div>
 <div class="scroll11">${changes.slice(-32).reverse().map(x=>row(c.date(x.t)+' · '+esc(change14(x)),c.date(x.start)+' → '+c.date(x.end)+' · '+unit13(c,x.peak))).join('')||'No saved revisions yet.'}</div>
 <small>Conditional alignment only. Times refer to saved model windows. A withdrawal means the forecast changed. Smoke and clearance remain unverified.</small>
 <h3>Model accuracy by lead time</h3><div class="leads14">${e.lead.map(([h,n,a,b])=>`<article><b>${h} h</b><strong>${a==null?'—':c.fmt(a)}</strong><div><i style="width:${100*a/Math.max(1,...e.lead.map(x=>x[2]))}%"></i></div><small>${n} h · ${b==null?'—':(b>0?'+':'')+c.fmt(b)}</small></article>`).join('')}</div>
 <small>Mean absolute error in µg/m³ · matched hours and bias (forecast minus outdoor measurement). Empty columns have no matched hours.</small></section>`
}
function monitors14(c){
 const d=c.d,e=d.evolution;if(!e)return '';
 const live=current10(c),name=i=>esc(d.room_quality[i]?.name||'Room');
 return `<section class="deck11 panel14 journey14"><div class="bar12"><h2>Air monitors</h2><b>${live?e.channels.length+' / 4 profiles':'Last known equipment'}</b></div>
 <div class="cells11">${e.channels.map(m=>`<article><b>${m.slot} · ${esc(m.name)}</b>${m.values.map(v=>row(esc(v.name),live&&v.value!=null?c.fmt(v.value)+' '+esc(v.unit)+' · '+c.date(v.at,false):'Unavailable')).join('')}</article>`).join('')||'Choose sensors for each monitor in the integration options.'}</div>
 ${live?e.pairs.map(v=>row('Profiles '+esc(v.pair)+' · '+v.count+' pairs',unit13(c,v.delta)+(v.same?' · check for duplicated sensors':v.disagree?' · sustained difference':' · latest difference'))).join(''):''}
 <small>Only paired PM2.5 reports from the same comparison area are compared. Monitor readings cannot confirm a fire or replace alarms.</small>
 <h3>Room response</h3>${e.response.map(([i,n,typ,p,lag])=>row(name(i)+(live&&e.late.includes(i)?' · prolonged rise':''),n+' returns · median '+dur13(typ)+' / '+p+' paired rises · lag '+dur13(lag))).join('')||'Waiting for room events.'}
 <h3>Purifier sessions</h3><div class="cells11">${e.sessions.slice(-12).reverse().map(s=>`<article><b>${esc(d.review.devices[s.fan]?.name)} · ${name(s.index)}</b>${row(c.date(s.start),dur13(s.end-s.start))}${row('After vs before',c.fmt(-s.pct)+'%')}${row('During / outdoors',unit13(c,s.during)+' / '+unit13(c,s.outdoor))}${row('Energy',s.wh==null?'—':c.fmt(s.wh)+' Wh')}</article>`).join('')||'No comparable completed runs.'}</div><small>Observed associations only. Other sources and ventilation can affect the result.</small></section>`
}
function chapters14(d){
 return [...(d.archive16?.trail||[]).map(([t,k])=>[t,k.replaceAll('_',' '),'automation']),...(d.archive16?.shared||[]).map(([t,id,label])=>[t,id+' · sharing · '+label,'agency']),...(d.log15?.signals||[]).map(([t,v])=>[t,v.replaceAll('_',' '),'automation']),...(d.log15?.journal||[]).map(([t,id,k,v])=>[t,id+' · '+k+' · '+v,'association']),...(d.story?.changes||[]).map(x=>[x.t,'Forecast · '+change14(x),'forecast']),...(d.story?.history||[]).map(([t,k,v])=>[t,k+' · '+v.replaceAll('_',' '),k==='Trigger'?'automation':'equipment']),...(d.story?.relations||[]).map(([t,a,b,k])=>[t,'Heat · '+a+' / '+b+' · '+k,'association']),...(d.decisions||[]).map(v=>[v.t,v.event+' · '+v.result,'delivery'])]
}
function at14(c,t,changes){
 const events=changes.filter(x=>x[0]<=t);
 return `<div class="at14"><h3>At cursor · ${c.date(t)}</h3>${[['Forecast','forecast'],['Household','equipment'],['Automation','automation'],['Delivery decision','delivery'],['Agency','agency']].map(([name,key])=>{const v=events.find(x=>x[2]===key);return row(name,v?c.date(v[0])+' · '+esc(v[1]):'No earlier record')}).join('')}</div>`
}
function thread14(c,places=false){
 const d=c.d,reports=d.reports,r=reports.find(x=>x.id===c.caseId)||reports[0];
 if(!r)return '';
 const history=d.lifecycles?.[r.id],watch=d.watch?.[r.id],entries=[...(history?.changes||[]).map(([t,k,v])=>[t,k,k==='boundary'?c.distance(v):String(v)]),...(d.decisions||[]).filter(x=>x.event==='watch · '+r.id||x.event==='official · '+r.id||x.event.startsWith('zone:')&&x.event.split(':').slice(2).join(':')===r.id).map(v=>[v.t,v.device?'Device '+v.device:'Watch',v.result])];
 const records=c.all.flatMap((a,i)=>{const site=a.attributes.fwg,match=site.reports.find(b=>b.id===r.id&&b.agency===r.agency);
 if(!match)return [];
 const ok=c.online&&a.state!=='unavailable'&&current8(site.health[r.agency],true,c.now)&&!match.missing&&!(match.expires&&match.expires<=c.now);
 return [`<article><b>${esc(site.name)}</b>${row(ok?esc(match.status):'Last known',c.distance(match.km)+' · '+compass(match.deg))}${row('Review',site.watch?.[r.id]?.ack?'Acknowledged':site.watch?.[r.id]?'Watching':'Default')}${b11('go-'+i,'Open location')}</article>`]});
 return `<section class="deck11 panel14 journey14"><div class="bar12"><h2>${esc(r.name)}</h2><b>${history?.resolved||r.out?'Agency resolution recorded':watch?.ack?'Acknowledged':watch?'Watching':'Agency record'}</b></div><div class="cells11">${records.join('')}</div>
 ${places?button('v14-incidents','Choose incident','Review local records'):`<h3>Agency updates &amp; delivery decisions</h3><div class="scroll11">${entries.sort((a,b)=>b[0]-a[0]).slice(0,32).map(([t,k,v])=>row(c.date(t)+' · '+esc(k),esc(v))).join('')||'No recorded changes.'}</div><small>Agency records are matched by source and identifier. A missing update leaves the last reported state unresolved.</small>`}</section>`
}
function links14(c){
 const d=c.d,groups=new Map();
 for(const p of d.points){if(!p.group)continue;if(!groups.has(p.group))groups.set(p.group,[]);groups.get(p.group).push(p)}
 return `<section class="deck11 panel14 journey14"><h2>Heat observation history</h2><div class="scroll11">${[...groups].slice(0,48).map(([k,points])=>{
 points.sort((a,b)=>b.t-a.t);const p=points[0],gap=Math.max(...points.map((x,i)=>i?points[i-1].t-x.t:0));
 return `<article><b>${esc(k)} · ${esc(p.source)} · ${esc(p.conf)} confidence</b>${row('First / latest',c.date(points.at(-1).t)+' → '+c.date(p.t))}${row('Age / largest gap',dur13(c.now-p.t)+' / '+(points.length>1?dur13(gap):'—'))}</article>`}).join('')||'No grouped observations.'}</div>
 ${(d.story?.relations||[]).slice(-8).reverse().map(([t,a,b,v])=>row(c.date(t),esc(a+' / '+b+' · '+v))).join('')}
 <small>Groups link within 3 km and separate when observations move apart. Proximity and gaps cannot establish fire identity, spread or resolution.</small></section>`
}
function brief14(c){
 const e=c.d.evolution;if(!e)return '';
 return `<section class="deck11 panel14 journey14"><div class="bar12"><h2>Daily briefing</h2><b>Preview only</b></div><p>${current10(c)?esc(e.preview):'Awaiting current data.'}</p>
 ${row('Local hour',String(e.hour??8).padStart(2,'0')+':00 · '+(e.daily?'Opted in':'Off'))}${row('Forecast changes',e.revisions?'Opted in':'Off')}
 ${c.d.studio?`<h3>Weekly preview</h3><p>${current10(c)?esc(c.d.studio.week):'Waiting for live data'}</p>${row('Monday summary',c.d.studio.weekly?'Opted in':'Off')}${row('Second follow-up',c.d.studio.stage?c.d.studio.stage+' min':'Off')}${row('Group identical bulletins',c.d.studio.combine?'Opted in':'Off')}`:''}
 <small>Configure these in integration options. Phone selection, advisory routing and quiet hours still apply.</small>${button('v14-incidents','Open incident history','Agency and delivery decisions')}</section>`
}
function regions15(){
 const refs=[['Northern Territory','Dispatch and warning types','https://www.pfes.nt.gov.au/incidentmap/about.html'],['Victoria','Feed by request','https://support.emergency.vic.gov.au/hc/en-gb/articles/235717508-How-do-I-access-the-VicEmergency-data-feed'],['Africa · AFIS','Account-based API','https://www.afis.co.za/afisapi/'],['Southeast Asia · ASMC','Satellite hotspot maps','https://asmc.asean.org/asmc-hotspot/'],['Europe · MeteoAlarm','Warnings portal','https://api.meteoalarm.org/'],['Global · GWIS','Fire danger forecast','https://gwis.jrc.ec.europa.eu/about-gwis/technical-background/fire-danger-forecast']];
 return `<details class="deck11 field15"><summary>More regional services · manual access</summary>${refs.map(([k,t,url])=>row(`<a class="link" href="${url}" target="_blank" rel="noopener noreferrer">${k} ↗</a>`,t)).join('')}<small>Links only. No additional polling or verified incident coverage.</small></details>`
}
function checks14(c){
 const e=c.d.evolution;if(!e)return '';
 return `<section class="deck11 panel14 journey14"><h2>Automation checks</h2>${row('Forecast continuity',current10(c)&&!e.uncertain?'Usable':'Paused') }${row('Equipment to review',current10(c)?e.bad.map(esc).join(', ')||'None flagged':'Awaiting current data')}
 <small>Changes require consecutive evaluations. Reconnects establish a new baseline. Only an explicit agency record can indicate resolution.</small>
 <div class="scroll11">${(c.d.story?.history||[]).filter(x=>x[1]==='Trigger').slice(-12).reverse().map(([t,k,v])=>row(c.date(t),esc(v.replaceAll('_',' ')))).join('')||'No recent transitions recorded.'}</div></section>`
}
function editor14(e){
 const mobile=widgetOrder12({...e.c,widgets:e.c.mobileWidgets||e.c.widgets});
 const slots=['A','B','C'],save=config=>{e.c=config;e.render();e.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}))};
 e.insertAdjacentHTML('beforeend',`<fieldset><legend>Desktop width · mobile order</legend>${mobile.map((k,i)=>`<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px"><label style="flex:1">${widgets12[k]} <select data-size14="${k}">${['Full','Half','Third','Two thirds'].map((v,j)=>`<option value="${[6,3,2,4][j]}" ${(e.c.sizes?.[k]||6)===[6,3,2,4][j]?'selected':''}>${v}</option>`).join('')}</select></label>${[-1,1].map(n=>`<button type="button" data-mobile14="${i}" data-step="${n}" aria-label="Move ${widgets12[k]} ${n===1?'down':'up'} on mobile" ${mobile[i+n]?'':'disabled'}>${n===1?'↓':'↑'}</button>`).join('')}</div>`).join('')}
 </fieldset><fieldset><legend>Saved layouts · this card</legend>${slots.map(k=>`<div style="padding:5px">Layout ${k} <button type="button" data-save14="${k}">${e.c.layouts?.[k]?'Replace':'Save'}</button> <button type="button" data-use14="${k}" ${e.c.layouts?.[k]?'':'disabled'}>Apply</button></div>`).join('')}</fieldset>`);
 e.querySelectorAll('[data-size14]').forEach(a=>a.onchange=()=>save({...e.c,sizes:{...e.c.sizes,[a.dataset.size14]:+a.value}}));
 e.querySelectorAll('[data-mobile14]').forEach(a=>a.onclick=()=>{const i=+a.dataset.mobile14;mobile.splice(i+Number(a.dataset.step),0,...mobile.splice(i,1));save({...e.c,mobileWidgets:mobile})});
 const layout={widgets:widgetOrder12(e.c),mobileWidgets:mobile,sizes:e.c.sizes||{},hidden:e.c.hidden||[],order:e.c.order||[],mapFirst:e.c.mapFirst!==false};
 e.querySelectorAll('[data-save14]').forEach(a=>a.onclick=()=>save({...e.c,layouts:{...e.c.layouts,[a.dataset.save14]:layout}}));
 e.querySelectorAll('[data-use14]').forEach(a=>a.onclick=()=>{const src=e.c.layouts[a.dataset.use14];save({...e.c,...Object.fromEntries(Object.keys(layout).map(k=>[k,src[k]]))})})
}
const grade13=['Insufficient','Limited','Moderate','Strong'];
const unit13=(c,n)=>Number.isFinite(n)?c.fmt(n)+' µg/m³':'—';
const dur13=n=>n==null?'—':Math.round(n/60)+' min';
function pulse13(c){
 const d=c.d,x=d.insight13,live=current10(c),s=d.review?.screen;
 if(!x)return '';
 const w=s?.windows?.find(a=>c.second13?a.end>s.hours[24]?.[0]:a.start<s.hours[0][0]+86400),q=x.quality;
 const paths=['M3 17h3v-6h3v6h3V7h3v10h3V3h3v14','M2 7h13a3 3 0 1 0-3-3M2 12h17a3 3 0 1 1-3 3M2 17h6a3 3 0 1 1-3 3','M2 12L12 3l10 9M5 10v11h14V10M9 21v-7h6v7','M3 4h8v7H3zM14 4h7v7h-7zM3 14h8v7H3zM14 14h7v7h-7z'];
 const cards=[
 ['air','Evidence quality',grade13[q.grade],q.reasons.length?q.reasons.length+(q.reasons.length===1?' limitation':' limitations'):'All checks available'],
 ['air','Aligned window peak',unit13(c,w?.highest),w?.at!=null?c.date(w.at,false)+' · model PM2.5':'No model peak'],
 ['house','Detector reports',x.alarms?x.reporting+' / '+x.alarms:'Unmapped',d.focus?.attention==='alarm'?'Alarm reported':'Review equipment'],
 ['sites','Locations',c.all.length+' monitored',x.shared.length+' shared agency records']];
 return `<div class="pulse13">${cards.map(([view,k,v,n],i)=>`<button data-do="v13-open-${view}" ${c.settings.hidden?.includes(view)?"disabled":""} class="p13-${i}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[i]}"/></svg><span>${k}<strong>${live?esc(v):'—'}</strong><small>${live?esc(n):'Last update unavailable'}</small></span></button>`).join('')}</div>`
}
function regional13(){
 const sources=[
 ['Australian Capital Territory','Dispatch records and warnings are separate','https://esa.act.gov.au/be-emergency-ready/warnings-alerts'],
 ['Tasmania','TasALERT · permission required for reuse','https://alert.tas.gov.au/about-app'],
 ['Alberta','Wildfire maps and account-based GIS downloads','https://www.alberta.ca/wildfire-maps-and-data'],
 ['Europe · EFFIS','Map layers and access information','https://forest-fire.emergency.copernicus.eu/downloads-instructions'],
 ['Brazil · INPE','Satellite observations and provisional events','https://terrabrasilis.dpi.inpe.br/queimadas/portal/pages/secao_downloads/dados-abertos/'],
 ['New Zealand','Recent incident history','https://www.fireandemergency.nz/incidents-and-news/incident-reports/']];
 return `<details id="regions13" class="deck11 panel13"><summary>Regional references · ${sources.length} agency sites</summary>${sources.map(([k,v,href])=>row(`<a href="${href}" target="_blank" rel="noreferrer noopener">${k} ↗</a>`,v)).join('')}<small>These references open on request. They do not add incident coverage or change the configured feeds.</small></details>`
}
function evidence13(c){
 const x=c.d.insight13;if(!x)return '';
 const q=x.quality;
 return `<section class="deck11 panel13"><div class="bar12"><h2>Forecast evidence</h2><strong>${current10(c)?grade13[q.grade]:'Last known'}</strong></div>
 <p>${q.reasons.map(esc).join(' · ')||'All monitored inputs available'}. This describes input quality, not the probability of fire or smoke.</p>
 ${row('Measured minus saved forecast',current10(c)?unit13(c,x.error):'—')}
 <div class="cells11">${x.scores.map(r=>`<article><b>${r.days} days · ${r.n} matched hours</b>${row('Mean absolute error',unit13(c,r.mae))}${row('Model bias',unit13(c,r.bias))}</article>`).join('')}</div>
 <small>Completed hours with outdoor measurements and a forecast saved at least one hour ahead. Positive bias means the model was higher. Enable extended history for 90 days.</small>
 <h3>Satellite coverage</h3>${q.sources.map(f=>row(esc(f.key)+' · '+(f.healthy&&current10(c)?'current':'check feed'),f.count+' in 24 h · '+(f.latest?c.date(f.latest):'No retained detections'))).join('')}
 <small>Feed health and observation counts are separate. No observation does not establish satellite coverage or extinction.</small></section>`
}
function house13(c){
 const d=c.d,x=d.insight13,live=current10(c);
 if(!x)return '';
 const rooms=x.rooms,devices=d.review.devices,gear=d.focus.equipment||[],sort=c.sort13||'lag';
 return `<section class="deck11 panel13"><div class="bar12"><h2>Household readiness</h2><b>${live?x.alarms?x.reporting+' of '+x.alarms+' detectors reporting':'No detectors selected':'Last known reports'}</b></div>
 <div class="cells11">${[...gear,...devices,...d.room_quality].map(a=>`<article><strong>${esc(a.name)}</strong>${row(esc(a.kind|| (a.periods?'Fan':'PM2.5')),esc(a.status))}</article>`).join('')||'Map devices in the integration options.'}</div>
 <div class="bar12"><h3>Room comparison · 24 h</h3>${['lag','first','rise'].map((k,i)=>button('v13-'+k,['Outdoor lag','First elevated','Largest rise'][i],'Sort rooms',k===sort)).join('')}</div>
 <div class="cells11">${[...rooms].sort((a,b)=>sort==='rise'?(b.rise??-1)-(a.rise??-1):(a[sort]??Infinity)-(b[sort]??Infinity)).map(a=>{
 const r=d.room_quality[a.index];
 return `<article><strong>${esc(r.name)}</strong>${row('First elevated',a.first?c.date(a.first):'—')}${row('Largest step',unit13(c,a.rise))}${row('Outdoor lag',dur13(a.lag))}${row('Last return interval',dur13(a.recovery))}${chart10(r.spark||[],r.limit,c.now,24)||''}</article>`}).join('')||'Waiting for a room monitor.'}</div>
 <small>Largest step uses consecutive readings up to 30 minutes apart. Outdoor lag is a timing association only. Indoor sources remain possible.</small>
 ${devices.map(a=>`<h3>${esc(a.name)} · observed runs</h3>${(a.summary||[]).map(r=>`<article><b>${esc(d.room_quality[r.index].name)} · ${r.sessions.length} comparable · ${dur13(r.runtime)}</b>${row('Median change after run',unit13(c,r.delta))}${r.sessions.map(([t,end,during,after,recovery])=>row(c.date(t)+' · '+dur13(end-t),unit13(c,during)+' during · '+unit13(c,after)+' after · return '+dur13(recovery))).join('')}</article>`).join('')||'Awaiting a complete session with two or more readings during the run.'}`).join('')}
 <small>Changes are relative to the preceding median. Return is measured from start to a post-run sample at or below that median after an elevated run. Changes cannot prove purifier effectiveness.</small></section>`
}
function wizard13(c){
 if(!c.editable)return '';
 const step=c.setup13||0,items=c.d.room||[];
 const status=items.filter(a=>current10(c)&&observed(c,a.key)!=null);
 return `<section class="deck11 panel13"><div class="bar12"><h2>Connect an air monitor</h2>${['1 · Discover','2 · Map','3 · Verify'].map((v,i)=>button('v13-guide'+i,v,v,i===step)).join('')}</div>
 ${step===0?'<p>Pair the monitor in its Home Assistant integration. Expand a measurement to check candidates available to this account.</p>'+devices11(c):step===1?`<p>Open Fire Watch Global → Configure → Air and weather sensors. Select the correct room, unit and measurement. Only map actual CO and HCHO readings. Leave unsupported fields empty.</p>${c.h.demo?'Simulated setup':`<a class="link" href="/config/integrations/integration/ha_fire_watch_global">Integration settings ↗</a>`}`:`<b>${status.length} of ${items.length} mapped readings current</b>${items.map(r=>row(esc(r.entity),status.includes(r)?esc(String(r.value)+' '+(r.unit||r.key)):'Check device, age and unit')).join('')}${setup12(c)}`}
 <small>Read-only setup. Confirm the values on the device display. A manufacturer AQI has its own scale and is excluded from PM2.5 calculations.</small></section>`
}
function incident13(c){
 const d=c.d,items=d.reports||[],r=items.find(v=>v.id===c.caseId)||items[0],list=Object.entries(d.summary?.repeat||{}).sort((a,b)=>b[1]-a[1]);
 const due=memory11(c,'dates13')||{};
 const site=r?c.all.filter(a=>a.attributes.fwg.reports.some(b=>b.id===r.id&&b.agency===r.agency)).map(a=>a.attributes.fwg.name):[];
 const groups=r?(r.matches||[]).map(k=>d.book?.tracks?.[k]).filter(Boolean):[];
 const h=d.review?.screen.hours?.[0];
 const history=r?d.lifecycles?.[r.id]:null;
 return `<section class="deck11 panel13"><div class="bar12"><h2>Incident investigation</h2>${r?`<select id="case13" aria-label="Agency record">${items.map((v,i)=>`<option value="${i}" ${r.id===v.id?'selected':''}>${esc(v.name)}</option>`).join('')}</select>`:''}</div>
 ${r?`<h3>${esc(r.agency)} · ${esc(r.name)}</h3>
 ${row(r.missing||!current10(c)||!c.usable(r.agency)||r.expires&&r.expires<=c.now?'Last known status':'Agency status',esc(r.status))}
 ${row('Places with this record',site.map(esc).join(' · '))}
 ${row('Published boundary',r.edge!=null?c.distance(r.edge):'Unavailable')}
 ${row('Model wind at place',current10(c)&&h?.[3]!=null?compass(h[3])+' · '+c.fmt(h[4])+' km/h':'—')}
 ${row('Nearby heat groups',groups.length+' · '+groups.reduce((a,b)=>a+b.count,0)+' observations')}
 ${(history?.changes||[]).slice(-5).map(([t,k,v])=>row(c.date(t)+' · '+esc(k),k==='boundary'?c.distance(v):esc(String(v)))).join('')}
 <small>Proximity does not establish an incident match. Boundary changes can reflect mapping revisions.</small>`:'No local agency records available.'}
 <h3>Repeated heat · ${list.length} cells</h3>
 <div class="scroll11">${list.slice(0,80).map(([k,n])=>`<article><b>${esc(k)}° · ${n} days</b>${row('Local label',tagCell(c,k))}${row('Review on this browser',due[k]>c.now?c.date(due[k]):'Due for review')}<button data-review13="${esc(k)}">Review in 7 days</button></article>`).join('')||'No cells with observations on three or more days.'}</div>
 <small>Labels are local classifications. Review dates stay in this browser and do not suppress notifications.</small></section>`
}
function notices13(c){
 const d=c.d;
 return `<section class="deck11 panel13"><h2>Incident reminders</h2>${Object.entries(d.watch||{}).map(([id,r])=>{
 const resolved=d.lifecycles?.[id]?.resolved||d.reports.some(q=>q.id===id&&q.out);
 const rows=(d.decisions||[]).filter(v=>v.event==='official · '+id||v.event.startsWith('zone:')&&v.event.split(':').slice(2).join(':')===id);
 return `<article><div class="bar12"><b>${esc(r.name||id)}</b><strong>${resolved?'Agency resolution recorded':r.ack?'Acknowledged':'Watching'}</strong></div>
 ${c.editable&&!resolved?`<label>One follow-up if unacknowledged <select data-escalate14="${esc(id)}">${[0,15,30,60,120,360].map(n=>`<option value="${n}" ${(r.escalate||0)===n?'selected':''}>${n?n+' min':'Off'}</option>`).join('')}</select></label><label>Review schedule <select data-remind13="${esc(id)}">${[-1,0,1,3,6,12,24].map(n=>`<option value="${n}" ${(r.hours??-1)===n?'selected':''}>${n===-1?'Place default':n?n+' h':'Off'}</option>`).join('')}</select></label>`:''}
 ${rows.slice(-6).reverse().map(v=>row(c.date(v.t)+' · device '+v.device,esc(v.result))).join('')||'<p>No individual delivery records.</p>'}</article>`}).join('')||'Watch an agency report to customise its review schedule.'}
 <small>Changes apply to future reminders. Phone opt-in, quiet hours and acknowledgement still apply. Combined digests have no single incident owner.</small></section>`
}
function places13(c){
 return `<section class="deck11 panel13"><h2>Compare monitored places</h2><div class="cells11">${c.all.map(e=>{
 const d=e.attributes.fwg,x=d.insight13,s=d.review?.screen,live=e.state!=='unavailable'&&c.h.connected!==false&&c.now>=d.focus?.at&&c.now-d.focus.at<180;
 return `<article><strong>${esc(d.name)} · ${live?esc(d.focus.attention):'Stale'}</strong>${live&&x?row('Evidence',grade13[x.quality.grade])+row('Detectors reporting',x.reporting+' / '+x.alarms)+row('First aligned window',s?.windows.length?c.date(s.windows[0].start):'No window shown')+row('Model PM2.5',unit13(c,s?.hours[0][2])):'No current comparison'}</article>`}).join('')}</div><small>Times use the selected place time zone. Alignment is conditional.</small></section>`
}
function bind13(c,root){
 const wind=root.querySelector('#wind13');
 if(wind)wind.onchange=()=>{c.wind11=Number(wind.value);c.wind=true;c.corridor=true;c.draw()};
 const select=root.querySelector('#case13');
 if(select)select.onchange=()=>{c.caseId=c.d.reports[+select.value].id;c.draw()};
 root.querySelectorAll('[data-review13]').forEach(el=>el.onclick=()=>{
 const dates=memory11(c,'dates13')||{};dates[el.dataset.review13]=c.now+7*86400;memory11(c,'dates13',dates);c.draw()
 });
 root.querySelectorAll('[data-escalate14]').forEach(el=>el.onchange=async()=>{
 const uid=el.dataset.escalate14,delay=Number(el.value);
 try{if(c.h.demo)c.d.watch[uid].escalate=delay;
 else await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:c.idPlace,uid,action:'escalate',delay});
 c.problem=''}catch{c.problem='Escalation was not saved.'}c.draw()
 });
 root.querySelectorAll('[data-remind13]').forEach(el=>el.onchange=async()=>{
 const uid=el.dataset.remind13,delay=Number(el.value);
 try{if(c.h.demo)c.d.watch[uid].hours=delay;
 else await c.h.callWS({type:'ha_fire_watch_global/watch',entity_id:c.idPlace,uid,action:'reminder',delay});
 c.problem=''}catch{c.problem='Reminder change was not saved.'}c.draw()
 });
}
function compareMap13(c,stamp,j){
 const d=c.d,lat=d.location.latitude*rad,lon=d.location.longitude;
 const frame=(d.frames||[]).filter(f=>f.t<=stamp&&stamp-f.t<(f.interval||10800)).at(-1);
 function project(x,y){
 const L=(x-lon)*rad,B=y*rad,u=Math.cos(B)*Math.sin(L),v=Math.cos(lat)*Math.sin(B)-Math.sin(lat)*Math.cos(B)*Math.cos(L);
 const k=Math.hypot(u,v),angle=Math.atan2(k,Math.sin(lat)*Math.sin(B)+Math.cos(lat)*Math.cos(B)*Math.cos(L));
 const factor=k?637100*angle/(k*d.radius):0;
 return [(factor*u).toFixed(2),(-factor*v).toFixed(2)]
 }
 const paths=[];
 for(const [key,lines] of Object.entries(c.coast||{})){
 const [x,y]=key.split(',').map(Number),reach=d.radius/90+4;
 if(Math.abs(y*5+2.5-d.location.latitude)>reach||Math.abs((x*5+2.5-lon+540)%360-180)*Math.cos(lat)>reach)continue;
 for(const line of lines){
 let a=line[0],b=line[1],s='M'+project(a/1000,b/1000);
 for(let i=2;i<line.length;i+=2){a+=line[i];b+=line[i+1];s+='L'+project(a/1000,b/1000)}
 paths.push(s)
 }}
 const outline=(frame?.shapes||[]).flatMap(f=>f.rings.map(r=>'M'+r.map(([x,y])=>project(x,y)).join('L')+'Z')).join('');
 const changes=Object.values(d.lifecycles||{}).map(r=>r.changes.filter(a=>a[0]<=stamp&&a[1]!=='boundary').at(-1)).filter(Boolean);
 return {svg:`<path d="${paths.join('')}" fill="none" stroke="var(--shore)" stroke-width=".9"/><path d="${outline}" fill="none" stroke="var(--heat12)" stroke-width="1.6" stroke-dasharray="4 2"/>`,
 detail:`<small>${!frame||frame.unsupported?'No boundary snapshot':c.date(frame.t)+' · '+frame.shapes.length+' outlines'+(frame.limited?' · limited':'')} · ${changes.length} agency histories</small>
 <label>${j?'B':'A'} · UTC <input data-stamp13="${j}" type="datetime-local" value="${new Date(stamp*1000).toISOString().slice(0,16)}"></label>`};
}
const act12=(id,text,on)=>button('twelve-'+id,text,text,on);
function outlook12(c,full=false){
 const d=c.d,s=current10(c)&&d.review?.screen,offset=c.second13?24:0,hh=(s?.hours||[]).slice(offset,offset+24),windows=s?.windows||[];
 const f=d.focus,nearest=c.points.reduce((n,p)=>n&&n.km<p.km?n:p,null);
 const report=d.reports.find(r=>!r.out&&!r.missing&&c.usable(r.agency)&&(!r.expires||r.expires>c.now));
 const alarm=d.alarms?.some(id=>{const v=c.h.states[id],age=c.now-Date.parse(v?.last_reported||v?.last_updated)/1000;return v?.state==='on'&&!v.attributes?.restored&&age>=0&&age<=86400});
 const mode=!c.online?'offline':alarm||s&&f?.attention==='alarm'?'house':c.settings.adaptive===false?'summary':report?'incidents':!s||!c.complete||d.limited?'system':s.rank>0?'air':nearest?'map':'summary';
 const headline={house:'Household detector report',offline:'Connection lost',system:'Coverage incomplete',incidents:report?.name,air:'Possible smoke exposure',map:nearest?c.distance(nearest.km)+' · '+compass(nearest.deg)+' heat':'Satellite heat',summary:d.name};
 const label={house:'Review alarms',offline:'Check connection',system:'Review gaps',incidents:'Review report',air:'Review evidence',map:'Explore heat',summary:'View outlook'};
 const first=windows.find(x=>hh.length&&x.end>hh[0][0]&&x.start<=hh.at(-1)[0]),title=first?(first.start<=c.now?'Aligned now':'From '+c.date(first.start,false)):'No indicated window';
 const chart=hh.map(([t,v,pm],i)=>{
 const tip=esc(c.date(t)+' · '+(v==null?'Wind screen unavailable':v?'Aligned':'No match')+' · '+particle(c,pm));
 return `<button class="${v==null?'void':v?'possible':''}" title="${tip}" aria-label="${tip}" data-do="twelve-hour-${i+offset}"><i style="height:${pm==null?0:Math.min(100,8+pm*92/Math.max(35,...hh.map(x=>x[2]||0)))}%"></i></button>`
 }).join('');
 const ring=`<svg class="bearing12" viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="37" fill="none" stroke="currentColor" stroke-dasharray="1 3.84" stroke-width="4"/><circle cx="40" cy="40" r="30" stroke="currentColor" stroke-opacity=".3" fill="none"/>${hh[0]?.[3]!=null?`<path d="M40 13L48 48L40 42L32 48Z" transform="rotate(${Number(hh[0][3])} 40 40)" fill="currentColor"/>`:''}<circle cx="40" cy="40" r="4" fill="var(--paper)" stroke="currentColor"/></svg>`;
 return `<section class="out12 m-${mode}">${mark15(c)}<div class="lead12">${ring}<div><small class="eyebrow">${full?'Atmosphere':mode==='incidents'?esc(report.agency)+' · agency update':'Local briefing'}</small><strong>${full?'Smoke outlook':esc(headline[mode])}</strong><small>${mode==='incidents'&&!full?esc(report.status)+' · '+c.distance(report.edge??report.km):hh[0]?.[3]!=null?'Wind from '+compass(hh[0][3])+' · '+c.fmt(hh[0][4])+' km/h':'Model wind unavailable'}</small></div></div>
 <div class="hours12"><div class="bar12"><b>${s&&c.usable('Weather')?first?title+' → '+c.date(first.end,false):s.complete===48?title:'Limited forecast':'Outlook unavailable'}</b><small>${s?.complete??0}/48 h · wind + PM</small></div>
 <div class="switch13">${button("v13-day1","Now – 24 h","First forecast day",!offset)}${button("v13-day2","24 – 48 h","Second forecast day",!!offset)}${full?'':ribbon14(c,first)}</div><div class="bars12">${chart||'<small>Awaiting current data</small>'}</div><div class="axis12">${[0,6,12,18,24].map(n=>'<span>'+(n+offset?'+'+(n+offset)+' h':'Now')+'</span>').join('')}</div></div>
 ${full?'':act12('jump-'+(['summary','offline'].includes(mode)?mode==='offline'?'system':'air':mode),label[mode])}
 <div class="key12"><span>Wind alignment · conditional</span><span>Bar height · model PM2.5</span>${s?.conflict?'<b>Station and model disagree</b>':s?.local!=null?'Station '+(s.local?'aligned':'not aligned'):'Local wind unavailable'}</div></section>
 ${full?`<section class="deck11"><h2>What could change?</h2>${windows.map(x=>row(c.date(x.start)+' → '+c.date(x.end),c.fmt((x.end-Math.max(x.start,c.now))/3600)+' h · '+(x.peak>1?'elevated particle forecast':'wind aligned')+(x.at?' · peak '+unit13(c,x.highest)+' at '+c.date(x.at,false):''))).join('')||'No usable alignment window identified.'}
 <p>Based on surface wind and heat observed in the last six hours. Each future hour assumes those sources persist. Hatching marks unknown alignment. Missing particle data has no bar. These windows cannot establish arrival time, origin or clearance.</p>${s?.conflict?'<p class="warn">Station and model wind give different screening results. Review the station age and local conditions.</p>':''}</section>`:''}`
}
function rooms12(c){
 const d=c.d,r=d.review,rooms=d.room_quality||[],outside=rooms.find(q=>q.key==='outdoor');
 const paired=[...(d.focus?.possible||[])].sort((a,b)=>a.lag-b.lag);
 return `<section class="deck11"><div class="bar12"><h2>Indoor response</h2><small>PM2.5 · µg/m³</small></div><p>${!current10(c)?'Last known data':paired.length?'First paired rise · '+esc(rooms[paired[0].index]?.name)+' · '+Math.round(paired[0].lag/60)+' min after outdoor rise':'No current paired rise established.'} Particle timing alone cannot identify smoke.</p>
 <div class="cells11">${rooms.map((q,i)=>{
 const m=r?.metrics[i],pair=paired.find(a=>a.index===i);
 return `<article><b>${esc(q.name)}</b>${row('Current',current10(c)&&q.status==='current'?particle(c,q.value):'—')}${row('From typical',m?.delta!=null&&current10(c)?(m.delta>0?'+':'')+c.fmt(m.delta)+(m.unusual?' · unusual':''):'—')}
 ${pair?row('Outdoor lag',Math.round(pair.lag/60)+' min'):''}${q.event?row('Episode peak',particle(c,q.event.peak)):''}${outside&&pair&&outside.value>0?row('Indoor / outdoor',Math.round(100*q.value/outside.value)+'%'):''}
 ${q.returned?row('Return after',Math.round(q.returned.duration/60)+' min'):''}
 ${(m?.stats||[]).map(([span,v,n])=>row(span+' d · '+n+' samples',v==null?'Learning':c.fmt(v))).join('')}</article>`
 }).join('')||'Configure PM2.5 entities under Air.'}</div>
 <small>Same local hour on prior dates. Longer windows match weekdays or weekends. Three samples minimum. A 90-day comparison requires extended history.</small>
 <h3>Purifiers & fans · observation only</h3>${r?.devices.map(device=>`<article><b>${esc(device.name)} · ${esc(device.status)}</b>${device.periods.map(([start,end,measure])=>`<p>${c.date(start)} → ${end?c.date(end):'Running'}</p>${measure.map(([idx,...v])=>row(esc(rooms[idx]?.name),v.map(n=>n==null?'—':c.fmt(n)).join(' → '))).join('')}`).join('')||'<p>Waiting for an observed off → on change.</p>'}</article>`).join('')||'<p>Select a fan entity in Configure → Air to compare readings.</p>'}
 <small>Median PM2.5 in the preceding 30 minutes, during operation and up to 30 minutes afterwards. Changes may have other causes.</small></section>`
}
function setup12(c){
 const d=c.d;
 if(!c.editable)return '';
 return `<details class="deck11" id="setup12"><summary>Commission an air monitor</summary><ol><li>Pair the monitor in its own integration. Open Air monitor compatibility below to review candidates.</li><li>Under Configure → Air, assign distinct indoor, outdoor and additional room sensors. Confirm physical placement.</li><li>Check the live units and report intervals. Compare values against the display on the device.</li></ol>
 ${(d.room||[]).map(r=>{const s=c.h.states[r.entity],u=s?.attributes.unit_of_measurement;return row(esc(r.key)+' · '+esc(r.entity),esc(u||'No unit')+' · '+(r.value==null?'Check mapping or availability':c.date(r.t)))}).join('')}
 ${(d.room_quality||[]).map(q=>{const a=q.spark||[],deltas=a.slice(1).map((x,i)=>x[0]-a[i][0]).sort((a,b)=>a-b);return row(esc(q.name)+' · '+esc(q.status)+(q.cadence?' · reports ~'+q.cadence+' s':''),deltas.length?'Stored interval ~'+Math.round(deltas[Math.floor(deltas.length/2)]/60)+' min':'Collecting')}).join('')}<small>Stored samples are summarised every 15 minutes. Monitor reporting can be more frequent. Consumer measurements do not replace dedicated alarms.</small></details>`
}
function tracks12(c){
 const d=c.d,entries=Object.entries(d.book?.tracks||{});
 return `<section class="deck11"><h2>Observation tracks</h2><small>Nearby acquisitions grouped within 3 km and 12 hours. References persist with retained observations. Change describes sampled heat counts, never verified spread or extinction.</small>
 <div class="scroll11">${entries.map(([key,g])=>`<details><summary>${esc(key.slice(0,10))} · ${esc(g.status)} · ${g.count} observations · ${c.distance(g.nearest)}</summary>
 ${row('First → last',c.date(g.first)+' → '+c.date(g.last))}${row('Sensors',g.sources.map(esc).join(', '))}${row('3-hour counts',g.bins.join(' / '))}${row('Nearby reports',g.reports.map(esc).join(', ')||'—')}${b11('seek-'+g.last,'Replay latest')}</details>`).join('')||'Waiting for tracked acquisitions.'}</div>
 <h3>Published boundary history</h3>${Object.entries(d.lifecycles||{}).slice(0,25).map(([id,r])=>{
 const a=r.changes.filter(x=>x[1]==='boundary');
 return `<details><summary>${esc(id)} · ${r.resolved?'Explicit resolution':esc(r.status||'Last report')} · ${a.length} distances</summary>${a.length?spark(a.map(v=>v[2])):''}${row('Closest',r.closest!=null?c.distance(r.closest)+' · '+c.date(r.closest_at):'—')}${r.changes.map(([t,k,v])=>row(c.date(t),esc(k)+' · '+(k==='boundary'?c.distance(v):esc(v)))).join('')}</details>`
 }).join('')||'No retained boundary records.'}<small>Distances are measured from the location. Changes may reflect mapping revisions.</small></section>`
}
function policy12(c){
 const d=c.d;
 return `<section class="deck11"><h2>Delivery history</h2><small>${d.review?.grouping?'Grouping enabled':'Grouping off'} · ${esc(d.focus?.policy)} · ${esc(d.delivery)} · Device numbers are local aliases. Service acceptance cannot confirm receipt.</small><div class="scroll11">${[...(d.decisions||[])].reverse().map(a=>row(c.date(a.t)+' · '+(a.device?'Device '+a.device:'Place'),esc(a.event)+' · '+esc(a.result))).join('')||'No recorded decisions.'}</div></section>`
}
function comparison12(c,t){
 const d=c.d,cut=c.now-c.hours*3600;
 const stamps=[c.compare11,t];
 return `<small>Same scale · A stays fixed while B follows playback. Dashed outlines are archived agency boundaries. Times below each plot can be entered in UTC.</small><div class="cells11 compare12">${stamps.map((stamp,j)=>{
 const map=compareMap13(c,stamp,j);const points=snapshot18(c.source18||c.d,stamp,c.known12).points.filter(p=>p.t<=stamp&&p.t>stamp-86400&&(!c.known12||p.received<=stamp));
 return `<article><b>${j?'B':'A'} · ${c.date(stamp)}</b><svg viewBox="-110 -110 220 220" role="img" aria-label="North-up heat comparison"><circle r="100" fill="var(--sea)" stroke="var(--hair)"/>${map.svg}<circle r="50" fill="none" stroke="var(--hair)"/><text x="0" y="-85" text-anchor="middle" fill="currentColor" font-size="10">N</text>
 ${points.map(p=>`<circle cx="${Math.sin(p.deg*rad)*p.km*100/d.radius}" cy="${-Math.cos(p.deg*rad)*p.km*100/d.radius}" r="3.3" fill="${tone(p)}" stroke="var(--ink)" stroke-width=".5"/>`).join('')}<circle r="4" fill="var(--accent)" stroke="var(--ink)"/></svg>
 <small>${points.length} observed · ${c.distance(d.radius)} · ${stamp-cut<86400?'Partial history':'24 h'}</small>${map.detail}</article>`
 }).join('')}</div>`
}

function tools12(c,t){
 const start=c.start12,end=c.end12;
 return `<div class="bar11 time12">${act12('known',c.known12?'Known then':'Observed then',!!c.known12)}${act12('start',start?'From '+c.date(start):'Set start')}${act12('end',end?'To '+c.date(end):'Set end')}${act12('range','Play range')}${act12('reset','Clear range')}</div>
 <small>${c.known12?'Known then uses HA receipt times. Older readings without receipts are excluded.':'Heat is plotted by acquisition time, including late arrivals.'} Other layers retain their own timestamps.</small>`
}
function action12(c,k){
 if(k.startsWith('hour-'))return c.action('ten-'+k);
 if(k==='jump-incidents'){const r=c.d.reports.find(r=>!r.out&&!r.missing&&c.usable(r.agency)&&(!r.expires||r.expires>c.now));if(r)c.caseId=r.id}
 if(k.startsWith('jump-'))return c.action('view-'+k.slice(5));
 if(k==='known'){c.stop();c.known12=!c.known12}
 if(k==='start'||k==='end'){c.stop();c[k+'12']=c.cursor||c.now}
 if(k==='reset'){c.stop();c.start12=c.end12=null;c.problem=''}
 if(k==='range'){
  c.stop();
  if(!c.start12||!c.end12||c.start12>=c.end12||c.start12<c.now-c.hours*3600)c.problem='Select a retained start and a later end with the timeline.';
  else{c.problem='';c.cursor=c.start12;c.range12=true;return c.action('play')}
 }
 if(k==='image'){c.image12=!c.image12;c.tiles=c.image12;c.tileError=false}
 if(k==='near')c.byNear12=!c.byNear12;

 c.draw()
}
function shared12(c){
 const incidents=new Map();
 for(const e of c.all){
 const d=e.attributes.fwg;
 for(const r of d.reports||[]){
 if(r.missing||r.out||e.state==='unavailable'||c.h.connected===false||!current8(d.health[r.agency],true,c.now)||(r.expires&&r.expires<=c.now))continue;
 const k=r.agency+' · '+r.id;if(!incidents.has(k))incidents.set(k,[]);incidents.get(k).push(d.name)
 }}
 return `<section class="deck11"><div class="bar12"><h2>Shared agency records</h2>${act12('near','Nearest heat first',!!c.byNear12)}</div>${[...incidents].filter(([,v])=>v.length>1).map(([k,v])=>row(esc(k),v.map(esc).join(' · '))).join('')||'No current report IDs shared across places.'}</section>`
}
function recurring12(c){
 const d=c.d;
 return `<details class="deck11" id="repeat12"><summary>Recurring sources & filter history</summary><small>Current 24-hour counts compared with the previous retained days. A flag means at least three observations and more than twice the daily average. No automatic suppression.</small>
 ${Object.entries(d.labels||{}).slice(0,100).map(([k,label])=>{
 const [a,b]=k.split(',').map(Number),near=d.points.filter(p=>Math.abs(p.lat-a)<=.005&&Math.abs(p.lon-b)<=.005),today=near.filter(p=>c.now-p.t<86400).length;
 const prior=(near.length-today)/Math.max(1,d.retention-1),unusual=d.retention>1&&near.length>today&&today>=3&&today>2*prior;
 return row(esc(label)+' · '+esc(k),today+' observed'+(unusual?' · check increase':''))
 }).join('')}
 ${Object.values(d.masks||{}).map(m=>row(esc(m.label||'Temporary filter'),(m.until<=c.now+3600?'Expiring soon · ':'')+c.date(m.until))).join('')}
 ${[...(d.book?.filter_log||[])].reverse().map(([t,k,label])=>row(c.date(t),esc(k)+' · '+esc(label))).join('')}</details>`
}
function system12(c){
 const d=c.d,ver=d.review?.version;
 const size=new TextEncoder().encode(JSON.stringify(d.book||{})).length;
 return `<section class="deck11"><div class="bar12"><h2>Installation</h2><b>Card 2.0.0 · Core integration ${esc(ver||'awaiting refresh')}</b></div>
 ${ver!=='2.0.0'?'<p class="warn">Check the installed version and reload the dashboard after updating.</p>':''}
 ${row('Journal & analysis loaded',Math.round(size/1024)+' KiB')+row('Heat observations',d.retained_count??d.points.length)+row('Last successful save',c.date(d.saved_at))+row('Failed saves',d.save_failures||0)}
 ${row('Hourly baseline samples',d.review?.total??'—')}${row('Stored sample growth · UTC day',d.review?.growth??'—')}
 <small>Snapshot size excludes private baseline samples. Back up before upgrading and check sensor mappings after restore.</small></section>`
}
const widgets12={body:'Map and playback',hero10:'Property briefing',forecast10:'Forecast ribbon',stats:'Weather statistics',command:'Activity summary'};
function widgetOrder12(settings){
 const keys=Object.keys(widgets12),preferred=settings.widgets||[];
 if(!preferred.length&&settings.mapFirst===false)[keys[0],keys[1]]=[keys[1],keys[0]];
 return [...new Set([...preferred.filter(k=>keys.includes(k)),...keys])]
}
function arrange12(c,root){
 c.grid14?.disconnect();
 if(c.view!=='overview'||c.cursor||c.theatre10)return;
 const card=root.querySelector('ha-card'),list=widgetOrder12(c.clientWidth<=640&&c.settings.mobileWidgets?.length?{...c.settings,widgets:c.settings.mobileWidgets}:c.settings);
 if(!c.settings.widgets?.length&&!c.settings.mobileWidgets?.length&&!c.settings.sizes)return;
 for(const k of list)if(c.settings.omit?.includes(k))card.querySelector(':scope > .'+k)?.classList.add('omitted15');
 const items=list.filter(k=>!c.settings.omit?.includes(k)).map(k=>card.querySelector(':scope > .'+k)).filter(Boolean);
 const anchor=[...card.children].find(el=>items.includes(el));if(!anchor)return;
 const holder=document.createElement('div');holder.className='widgets14';card.insertBefore(holder,anchor);
 items.forEach(el=>{
  const slot=document.createElement('div'),key=list.find(k=>el.classList.contains(k)),size=c.settings.sizes?.[key];
  slot.dataset.panel14=key;
  if([2,3,4,6].includes(size))slot.style.setProperty('--span14',size);
  holder.append(slot);slot.append(el)
 });
 // Use intrinsic widget heights so shorter panels can share a column.
 if(c.settings.sizes&&card.clientWidth>980){
  const size=el=>{el.style.gridRowEnd='span '+Math.max(1,Math.ceil((el.offsetHeight+6)/4))};
  holder.style.gridAutoRows='4px';
  c.grid14=new ResizeObserver(items=>items.forEach(({target})=>size(target)));
  for(const el of holder.children){size(el);c.grid14.observe(el)}
 }
}
function editor12(e){
 const list=widgetOrder12(e.c);
 e.insertAdjacentHTML('beforeend',`<fieldset><legend>Overview widgets · drag or use arrows</legend>${list.map((k,i)=>`<div draggable="true" data-widget="${k}" style="padding:7px;cursor:grab"><button type="button" data-offset="-1" aria-label="Move ${widgets12[k]} up">↑</button> <button type="button" data-offset="1" aria-label="Move ${widgets12[k]} down">↓</button> ${widgets12[k]}</div>`).join('')}</fieldset>`);
 function move(a,b){
  if(a<0||b<0||b>=list.length||b===a)return;
  list.splice(b,0,...list.splice(a,1));const config=e.c={...e.c,widgets:list};e.render();e.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}))
 }
 e.querySelectorAll('[data-widget]').forEach((el,i)=>{
 el.ondragstart=x=>x.dataTransfer.setData('text/plain',el.dataset.widget);el.ondragover=x=>x.preventDefault();
 el.ondrop=x=>{x.preventDefault();move(list.indexOf(x.dataTransfer.getData('text/plain')),i)};
 el.querySelectorAll('button').forEach(btn=>btn.onclick=()=>move(i,i+Number(btn.dataset.offset)))
 })
}
class GlobalCard extends HTMLElement {
 static getConfigElement(){return document.createElement('fire-watch-global-editor')}
 static getStubConfig(){return {type:'custom:fire-watch-global'}}
 constructor(){
  super();this.attachShadow({mode:'open'});this.settings={};this.rings=true;this.wind=true;this.reset();
  this.resize=new ResizeObserver(()=>{if(this.clientWidth!==this.oldWidth){this.oldWidth=this.clientWidth;this.draw()}});
 }
 reset(){stop16(this);this.trial17=null;this.compare17=0;this.stage17=0;this.density16=0;this.mode16=null;this.auto16=false;this.drill16=null;this.hour16=null;this.sketch15=null;this.import15=null;this.second13=false;this.setup13=0;this.sort13='lag';this.known12=false;this.image12=false;this.start12=this.end12=this.range12=null;this.byNear12=false;this.last11=Date.now();this.wind11=0;this.opacity11=75;this.check11=false;this.pause11=false;this.compare11=null;this.search11='';this.explain11=false;this.why10=false;this.theatre10=false;this.alpha10=[100,100,100,100];this.loaded10=false;this.notice10="";this.invest9=null;this.shift9=0;this.cover9="heat";this.country9=null;this.wall9=!!this.settings.wall;this.result9=null;this.ruleDraft={};this.month8=0;this.smoke8=null;this.day8=null;this.sim8=null;this.zonesOn=[true,true,true];this.otherPlaces=false;this.goes=false;this.priority=null;this.visit=null;this.caseId=null;this.before=this.after=null;this.split=false;this.pair=null;this.limit=80;this.measure=false;this.line=[];this.preset=1;this.problem='';this.highlight=null;this.message="";this.sim=null;this.showReports=true;this.showSmoke=true;this.view=pages.includes(this.settings.view)?this.settings.view:'overview';this.scope='local';this.speed=[2,4,8,16].includes(+this.settings.rate)?+this.settings.rate:1;this.hour=0;this.days=1;this.fwi=false;this.heat=true;this.confidence=true;this.corridor=true;this.dragging=false;this.zoom=0;this.dx=this.dy=0;this.chosen=null;this.cursor=null;this.tiles=false;this.tileError=false;this.stop();this.fold=false;this.rings=true;this.wind=true;
  for(const key of ['heat','wind','confidence','corridor','rings','showReports','showSmoke'])if(typeof this.settings[key]==='boolean')this[key]=this.settings[key];
  if(this.settings.hidden?.includes(this.view))this.view='overview';}
 connectedCallback(){
  this.watcher=setInterval(()=>{rotate11(this);if(this.stamp&&this.offsetWidth&&!document.hidden&&this.stamp!==this.themeStamp())this.draw()},1000);
  this.resize.observe(this);this.timer=setInterval(()=>this.draw(),30000);
  shore??=fetch(new URL('coast.json',import.meta.url)).then(r=>r.json()).catch(()=>null);
  shore.then(x=>{this.coast=x;this.draw()});this.draw();
 }
 themeStamp(){const s=getComputedStyle(this);return ['--ha-card-background','--card-background-color','--primary-color','--primary-text-color','--secondary-text-color','--accent-color','--ha-font-family-body','--divider-color','--warning-color','--success-color','--ha-card-border-radius','--ha-font-family-heading','--ha-card-border-color','--error-color','--primary-background-color','--ha-button-border-radius','--input-fill-color','--paper-font-body1_-_font-family','--ha-color-primary-50'].map(k=>s.getPropertyValue(k)).join('|')}
 disconnectedCallback(){this.mapObserver171?.disconnect();stop16(this);this.base=null;clearInterval(this.watcher);clearInterval(this.timer);this.resize.disconnect();this.grid14?.disconnect();this.stop()}
 setConfig(config){this.config15=config;this.settings=config;this.idPlace=config.entity;this.reset();this.draw()}
 set hass(h){
  const old=this.h;this.h=h;if(old?.connected!==h.connected)this.pool=null;
  const entry=h.states[this.idPlace];
  if(!this.wall9&&this.view!=='sites' && old && old.user?.id===h.user?.id&&old.user?.is_admin===h.user?.is_admin&& old.connected===h.connected && entry && entry===old.states[this.idPlace] && h.language===old.language && [this.d?.indoor,this.d?.outdoor,...(this.d?.alarms||[]),...(this.d?.batteries||[])].every(k=>old.states[k]===h.states[k])&&places(h).length===this.all?.length)return;
  this.draw();
 }
 getCardSize(){return 14}
 getGridOptions(){return {columns:36,min_columns:6,rows:'auto'}}
 distance(k){return this.fmt(k*(this.us?.621371:1))+' '+(this.us?'mi':'km')}
 fmt(v){return Number(v).toLocaleString(this.h.language,{maximumFractionDigits:1})}
 date(t,day=true){
  if(!t)return '—';
  try{return new Date(t*1000).toLocaleString(this.h.language,{timeZone:this.d.zone,...(day?{month:'short',day:'numeric'}:{}),hour:'2-digit',minute:'2-digit',timeZoneName:'shortOffset'})}catch{return '—'}
 }
 stop(){clearInterval(this.player);this.player=null;this.range12=false}
 seek(t){this.cursor=t>=this.now?null:t;this.chosen=null;if(!this.cursor)this.stop();this.draw()}
 house(d,now,online){
  let html='';
  for(const id of [...d.alarms,d.indoor].filter(Boolean)){
   const state=this.h.states[id],a=state?.attributes||{},name=esc(a.friendly_name||id);
   const pm=id===d.indoor;
   const alarm=!pm&&!a.restored&&state?.state==='on';
   const age=now-Date.parse(state?.last_reported||state?.last_updated)/1000;
   const status=this.d.brief18?.detectors?.[d.alarms.indexOf(id)]?.status;
   const valid=(!status||['current','restored'].includes(status))&&online&&state&&!a.restored&&age>=-60&&age<=(pm?1800:86400)&&(pm?a.device_class==='pm25'&&['µg/m³','μg/m³','ug/m³'].includes(a.unit_of_measurement)&&state.state.trim()!==''&&Number.isFinite(+state.state)&&+state.state>=0:['smoke','gas','carbon_monoxide'].includes(a.device_class)&&state.state==='off');
   html+=`<span class="${alarm?'alert':valid?'hint':'warn'}">${name} · <b>${alarm?'ALARM'+(alarm181(this,id)?' (last report)':''):!valid?'Check source':pm?this.fmt(state.state)+' µg/m³':'Off'}</b></span>`;
  }
  return html?`<div class="strip device"><b>${online?'Household · current':'Household · last report'}</b>${html}</div>`:'';
 }
 draw(){
  if(!this.h||!this.isConnected)return;
  const root=this.shadowRoot, h=this.h,all=this.all=places(h);
  openLink(this,all);this.pair=null;
  const entity=this.idPlace?h.states[this.idPlace]:all[0];
  const currentData=this.source18=layerData(this,entity);
  const d=this.d=this.cursor&&currentData?snapshot18(currentData,this.cursor,this.known12):currentData;
  const navScroll=root.querySelector('nav')?.scrollLeft||0;
  const drafts11=this.rendered11===entity?.entity_id&&this.editable?[...root.querySelectorAll('.entry11')].map(a=>[a.querySelector('button[data-do^="eleven-note-"]')?.dataset.do,a.querySelector('input')?.value,a.querySelector('select')?.value]).filter(x=>x[0]&&x[0]!==this.saved11):[];
  this.rendered11=entity?.entity_id;this.saved11=null;
  const oldDetails=[...root.querySelectorAll('details[open]')].map(x=>x.id).filter(Boolean);
  // HA can attach its slot asynchronously. Preserve the actual scrolling ancestors.
  const previousHost=root.querySelector('ha-card');
  const oldPlay=this.lastLive19!==!this.cursor?root.querySelector('[data-do="play"]')?.getBoundingClientRect().top:null;
  const keepPosition=this.lastPage171===this.view;
  this.lastPage171=this.view;
  const scrollers=[];
  for(let node=this;node;node=node.parentElement||node.getRootNode().host){
   if(node.scrollTop)scrollers.push([node,node.scrollTop])
  }
  const scroll=root.querySelector('.list')?.scrollTop||0;
  const focus=root.activeElement?.dataset.do;
  const active18=root.activeElement;
  const id18=active18?.id;
  const note18=root.querySelector('#note17')?.value;
  const retain18=this.lastPlace18===entity?.entity_id;
  this.lastPlace18=entity?.entity_id;
  if(root.activeElement?.type==='range' && this.dragging&&this.online===(h.connected!==false&&entity?.state!=='unavailable'))return;
  if(!d){this.stamp=null;root.innerHTML=`<style>${css}${css18}${css19}${style20}</style><ha-card><header>Fire Watch Global · Waiting for the selected monitoring place</header></ha-card>`;return}
  if(this.idPlace!==entity.entity_id){stop16(this);this.hour16=null;this.drill16=null;this.sketch15=null;this.import15=null}this.idPlace=entity.entity_id;
  const layout=this.settings.layout||d.focus?.layout||'standard';
  if(!this.loaded10){prefs10(this,'read');this.loaded10=true;if(this.settings.wall===undefined)this.wall9=layout==='wall'}
  this.us=this.settings.units==='us'||(!this.settings.units&&(h.config?.unit_system?.length==='mi'||h.config?.unit_system?.temperature==='°F'));
  if(this.place19!==this.idPlace+'|'+h.user?.id){this.place19=this.idPlace+'|'+h.user?.id;this.location19=this.confirm19=this.sensor19=this.follow19=null;this.samples19=[];this.open20=false;this.event20=null;this.sim20=null;this.readTick20=null;this.read20=null;this.from20=null;this.loop20=false;this.filter20=''}
  if(this.sensor19){
   const s=h.states[this.sensor19],at=candidate191(s,Math.floor(Date.now()/1000));
   if(Number.isFinite(at)&&at>(this.samples19.at(-1)||0)){this.samples19.push(at);this.samples19=this.samples19.slice(-33)}
  }
  const now=this.now=Math.floor(Date.now()/1000),live=!this.cursor,t=this.cursor||now,online=h.connected!==false&&entity.state!=='unavailable';
  this.online=online;this.editable=online&&!!(h.demo||h.user?.is_admin);
  this.frame=!live?(d.frames||[]).filter(f=>f.t<=t&&t-f.t<(f.interval||10800)).at(-1):null;
  const good=(k,a=d.health[k])=>current8(a,online,now);
  const complete=['NOAA-20','NOAA-21','MODIS'].every(k=>good(k)&&!d.health[k].error);
  const hour=k=>good(k)&&!d.health[k].error?d[k].find(a=>a.t<=now&&now<a.t+3600):null;
  const weather=hour('Weather'),air=hour('Air');
  const points=d.points.filter(p=>p.t<=t&&p.t>t-86400&&(live||!this.known12||p.received<=t)&&(!live||(good(p.source)&&!d.health[p.source].error)));
  const near=points.reduce((a,p)=>!a||a.km>p.km?p:a,null);
  const current=points.find(p=>p.id===this.chosen)||near;
  const active=points.indexOf(current);
  this.points=points;this.index=active;
  const aligned=live&&weather&&weather.wind_speed_10m>=(d.wind_min??5)&&points.some(p=>now-p.t<=21600&&p.km<=100&&Math.abs((p.deg-weather.wind_direction_10m+540)%360-180)<=(d.angle??30));
  const available=complete&&!d.limited;
  const status=!online?'Disconnected':!d.updated?'Starting':!available?'Limited coverage':'Feeds current';
  this.plumes=(d.plumes?.length?d.plumes:(d.plume_times||[]).map(t=>({t,ring:[]}))).filter(p=>now>=p.t&&now-p.t<86400);this.usable=k=>good(k)&&!d.health[k].error;this.complete=complete;
  const errors=Object.keys(d.health).filter(k=>!good(k)||d.health[k].error);
  const wind=v=>this.fmt(this.us?v*.621371:v)+(this.us?' mph':' km/h');
  const pm=air?d.Air.filter(a=>a.t>=air.t).slice(0,48).map(a=>a.pm2_5):[];
  if(air){const gap=d.Air.filter(a=>a.t>=air.t).findIndex((a,i)=>a.t!==air.t+i*3600);if(gap>=0)pm.splice(gap)}
  const step=3600;
  this.imageDate12??='2025-09-01';
  const historical=(d.archive||[]).find(a=>a.t<=t&&t<a.t+3600);
  const windFrame=live?wind11(this,weather):historical;
  const wide=this.view==='map'&&this.scope!=='local';
  const visible=!wide&&!['system','air','incidents','house','sites','alerts'].includes(this.view);
  const quality=new Map((d.history_health||[]).map(q=>[q.hour,q.feeds===3&&!q.limited]));
  const covered=i=>quality.get(Math.floor(now/3600)-hours+1+i);
  const hours=24*(d.retention||7);this.hours=hours;
  const bars=Array(hours).fill(0);
  for(const p of d.points){const i=hours-1-Math.floor((now-p.t)/step);if(i>=0&&i<hours)bars[i]++}
  const b=button;
  const polar=Math.abs(d.location.latitude)+d.radius/110>84;
  root.innerHTML=`<style>${css}${css18}${css19}${style20}</style><ha-card class="theme12 ${this.settings.phoneMap?'phoneMap12':''} ${this.settings.height==='tall'?'tall11':this.settings.height==='short'?'short11':''} ${this.settings.dense?'dense11':''} ${this.theatre10?'theatre10':''} ${layout==='compact'?'compact10':''} mode-${['light','dark','contrast'].includes(this.settings.theme)?this.settings.theme:'auto'} ${this.settings.still?'no-animation':''} ${this.fold?'folded':''} view-${this.view} ${wide?'scope-wide':''} ${this.wall9&&this.view==='overview'?'wall wall9':''}">
   <header><div class="brand">${icon} Fire Watch Global${h.demo?'<small class="sim15">Demo</small>':''}</div>${h.demo?'<span class="tag">Simulation</span>':''}
   <div class="spacer"></div><span class="pill"><i class="dot" style="--dot:${available?'#17bc99':'#f7a437'}"></i>${status}</span>
   <select id="place15" aria-label="Place">${options(all,this.idPlace)}</select>${switch15(this)}${this.requestFullscreen?b('full','⛶','Toggle fullscreen'):''}</header>${navigation(this)}
   ${!available||errors.length||d.storage_error||d.delivery==='Service error'||this.tileError?`<div class="strip warn" role="status">${!online?'Connection lost. Last known reports only. ':!d.updated?'Waiting for first reports. ':''}${errors.length?'Delayed or unavailable · '+errors.map(esc).join(', ')+'. Check source times. ':''}${d.limited?'History capped at 1,500 observations. ':''}${d.storage_error?'Storage error. Phone alerts suspended. ':''}${d.delivery==='Service error'?'Phone delivery error. ':''}${this.tileError?'Map tiles unavailable. Local plot restored.':''}</div>`:''}
   ${this.layerStatus?`<div class="strip" role="status">${this.layerStatus}</div>`:''}${this.problem?`<p class="strip warn">${esc(this.problem)}</p>`:''}
   ${status18(this)}${render20(this)}${extras18(this)}
   ${agencyAlerts(this)}${waPanel(this)}${field16(this)}
   ${live&&this.view==='overview'?focus10(this)+outlook12(this)+pulse13(this)+(this.settings.mapFirst!==false?screen11(this):'')+(this.settings.mapFirst===false?'<div class="hero10">'+brief9(this,this.wall9)+(commandView(this,weather,aligned)||incidentMode(this))+'</div>'+screen11(this):''):''}
   ${d.paused>now&&!['alerts','incidents'].includes(this.view)?`<div class="strip warn">Built-in advisories snoozed until ${this.date(d.paused)}. Physical alarms unaffected.</div>`:''}
   ${Object.keys(d.masks||{}).length?`<div class="strip warn">Temporary heat filters · ${Object.keys(d.masks).length} · some alerts suppressed. ${button('eleven-areas','Review filters','Review heat filters')}</div>`:''}
   ${this.house(d,now,online)}
   ${this.view==='house'?(d.pulse?rooms17(this):'')+equipment16(this)+household15(this)+monitors14(this)+house13(this)+wizard13(this)+rooms12(this)+household10(this)+lab11(this):''}
   ${this.view==='air'?(d.pulse?air17(this):'')+outlook12(this,true)+evidence15(this)+flow15(this)+calendar15(this)+air14(this)+evidence13(this)+grade11(this):''}
   ${this.view==='system'?planner17(this)+compare16(this)+system12(this)+checks14(this)+regional13()+regions15()+health11(this):''}
   ${this.view==='timeline'?studio17(this,t)+replay15(this,t)+recurring12(this)+days11(this):''}
   ${this.view==='sites'?portfolio15(this)+sharing16(this)+places13(this)+thread14(this,true)+shared12(this)+sites11(this):''}
   ${this.view==='incidents'?(d.pulse?investigation17(this):'')+dossier16(this)+associations15(this)+incident13(this)+thread14(this)+links14(this)+groups11(this)+tracks12(this):''}
   ${this.view==='air'?outlook10(this):''}
   ${this.view==='system'?check10(this)+catalogue9(this):''}
   ${this.view==='house'?roomDesk9(this):''}
   ${this.view==='air'?signals9(this):''}
   ${this.view==='alerts'?drill16(this)+brief14(this)+notices13(this)+policy12(this)+health9(this):''}
   ${this.view==='timeline'&&live?evolution9(this):''}

   ${this.view==='air'?airDesk(this,weather,air,aligned)+airReport(this,air,weather):''}
   ${this.view==='timeline'?playbackDesk(this,t,historical):''}
   ${this.view==='incidents'?caseDesk(this):''}
   ${this.view==='sites'?allWatches(this):''}
   ${this.view==='system'?diagnostics(this):''}

   ${live&&this.view==='air'?smokePanel(this,weather,air,aligned):''}
   ${this.view==='map'?mapView(this):this.view==='air'?airView(this,air,weather,online,wind):this.view==='system'?sources(this)+systemView(this,good):''}
   ${this.view==='timeline'?`<div class="hint">${live?'Select a replay hour to see archived model conditions.':historical?'Archived model · '+wind(historical.wind_speed_10m)+' from '+compass(historical.wind_direction_10m)+' · PM2.5 '+(historical.pm??'—')+' µg/m³':'No archived model for this hour.'} Striped bars mark missing or limited feed records. A quiet hour does not establish safety.</div>`:''}
   ${this.view==='sites'?sites(this):this.view==='alerts'?watchBar(this)+replay8(this)+notifications(this):this.view==='incidents'?watchBar(this)+incidentPanel(this)+cataloguePanel(this):this.view==='house'?safety(this)+homePanel(this,air,online)+trends(this)+notifications(this):this.view==='air'?windPanel(this,weather,wind)+air8(this):this.view==='timeline'?historyDesk(this)+historyPanel(this)+activityDeck(this):this.view==='map'&&!wide?zoneDeck(this)+`<div class="strip">${mapTools(this)}</div>`:''}
   ${this.view==='map'&&!wide?(live?draw15(this)+transport16(this):'')+map11(this,windFrame)+tools10(this)+(!polar&&!h.demo?`<div class="strip"><label>Archive date (UTC) <input id="archive12" type="date" min="2001-01-01" max="${new Date(now*1000).toISOString().slice(0,10)}" value="${this.imageDate12}"></label> ${act12('image',this.image12?'Local plot':'NASA satellite',!!this.image12)} Regional Terra imagery for ${this.imageDate12} UTC · 250 m source, cloud and gaps possible. Sends visible tile requests to NASA. No live fire imagery.</div>`:''):''}
   <div class="body"><section class="scene">
   <div class="map"><div class="surface"><div class="tiles"></div><canvas></canvas></div>
   <div class="layers">${b('rings','Radius','Distance rings',this.rings)}${windFrame?b('wind','Wind','Wind toward',this.wind):''}${!polar&&!h.demo?b('tiles','Streets','Load OpenStreetMap tiles for this area',this.tiles):''}</div>
   <div class="north">N<span>▲</span></div>
   <div class="controls">${b('fold',this.fold?'◧':'◨','Toggle map details',this.fold)}${b('in','+','Zoom in')}${b('out','−','Zoom out')}${b('home','⌖','Fit watch radius')}</div>
   <div class="scale">${this.image12?'Archive · '+this.imageDate12:this.tiles?'Street map':polar?'Polar plot':this.coast?'Natural Earth · 1:10m':'Local plot'}</div>
   <div class="mapnote">${this.image12?'<a href="https://www.earthdata.nasa.gov/" target="_blank" rel="noopener">NASA GIBS ↗</a>':this.tiles?attr:live?'24 h · '+this.date(t,false):'Replay · '+this.date(t)}</div>
   </div>
   ${this.pair?`<div class="divider">A <input class="wipe" type="range" min="0" max="100" aria-label="Boundary comparison divider" value="${this.wipe??50}"> B</div>`:''}
    <div class="legend"><span><i class="key" style="--k:#2ddabb"></i>Station</span><span class="spacer"></span>Confidence ${['Low','Nominal','High'].map((k,i)=>`<span><i class="key" style="--k:${['#ffda72','#ffa34d','#ff6946'][i]}"></i>${k}</span>`).join('')}</div>
   <div class="playback"><div class="row"><b>${live?(d.retention||7)+' d':this.date(t)}</b>
   <div class="actions">${b('speed',this.speed+'×','Change playback speed')}${b('play',this.player?'Ⅱ Pause':'▶ Play','Toggle playback')}${b('live','Live','Return to live',live)}</div></div>
   <div class="track"><div class="bars">${bars.map((n,i)=>`<i data-gap="${!covered(i)}" title="${covered(i)?'Feeds available':'Missing or limited feed record'}" style="${covered(i)?'':"background:repeating-linear-gradient(45deg,#a8bad1 0 2px,#5d718a 2px 4px);min-height:9px;"}height:${100*n/Math.max(1,...bars)}%;opacity:${i>hours-1-(now-t)/step?.24:1}"></i>`).join('')}</div>
   <input aria-label="Replay hour" data-do="time" type="range" min="0" max="${hours}" value="${hours-Math.round((now-t)/step)}"></div>
   <div class="hours"><span>−${hours} h</span><span>−${hours*2/3} h</span><span>−${hours/3} h</span><span>Now</span></div>
   <div class="reel10">${b('ten-prev','‹ Previous event','Previous event')}${b('ten-next','Next event ›','Next event')}${b('ten-theatre',this.theatre10?'Exit focus':'Focus replay','Focus replay',this.theatre10)}${b('ten-mode','Layers','Map layers')}</div>
   ${!live?`<div class="frameTime">${this.pair?'Comparing archived boundaries':this.frame?.unsupported?"Boundary coverage unsupported":this.frame?this.date(this.frame.t)+' · '+this.frame.shapes.length+' archived outline'+(this.frame.shapes.length===1?'':'s')+(this.frame.limited?' · partial':''):'No boundary snapshot for this hour'} · no interpolation</div>`:''}
   ${this.view==='timeline'?replay16(this,t):''}${live?'':replay10(this,t)}${this.view==='timeline'||!live?replay11(this,t):''}</div>
   </section>
   <aside><div class="panel"><div class="top"><span class="eyebrow">${live?'Satellite heat':'Replay evidence'}</span><div class="tabs">${b('prev','‹','Previous detection')}${b('next','›','Next detection')}</div></div>
   ${current?`<h2><i class="key" style="--k:${tone(current)}"></i> ${this.distance(current.km)} ${compass(current.deg)}</h2>
   <small>${this.date(current.t)} · ${esc(current.source)} ${current.source==='MODIS'?esc(current.sat):'VIIRS'}</small>
   <div class="hint">Fire unconfirmed · ${Math.max(0,Math.floor((t-current.t)/60))} min before view · ${esc(current.sat||current.source)}</div>
   ${row('Confidence',esc(current.conf))}${row('Radiative power',this.fmt(current.frp)+' MW')}
   <a class="link" href="https://www.google.com/maps/@?api=1&map_action=map&center=${Number(current.lat)}%2C${Number(current.lon)}&zoom=16&basemap=satellite" rel="noopener noreferrer" target="_blank">Satellite close-up ↗</a>`:`<h2>${available&&live?'No recent heat':'No observations'}</h2><p>Missing detections cannot establish safety or extinction.</p>`}
   </div><div class="panel"><div class="top"><span class="eyebrow">Atmosphere · now</span></div>
   <div class="hint ${aligned?'warn':''}">${!live?'Wind screening paused in replay.':!weather?'Wind screen unavailable.':aligned?'Wind aligns with recent heat. Possible smoke, unverified.':!available?'Incomplete wind screen.':'No wind alignment found. Smoke remains possible.'}</div>
   ${weather?row('Temperature · RH',this.fmt(this.us?weather.temperature_2m*1.8+32:weather.temperature_2m)+(this.us?' °F':' °C')+' · '+weather.relative_humidity_2m+'%')+row('Gust · rain',wind(weather.wind_gusts_10m)+' · '+(this.us?(weather.precipitation/25.4).toFixed(2)+' in':this.fmt(weather.precipitation)+' mm')):''}
   ${air?`<div class="labels"><b>PM2.5 · ${pm.length} h</b><span>Peak ${this.fmt(Math.max(...pm))} µg/m³</span></div>${spark(pm)}<div class="labels"><span>${this.date(air.t,false)}</span><span>${this.date(air.t+(pm.length-1)*3600,false)}</span></div>`:'<small>Enable forecasts in integration settings for atmospheric context.</small>'}
   </div></aside></div>
   ${live&&this.view==='overview'&&this.settings.mapFirst!==false?'<div class="hero10">'+brief9(this,this.wall9)+(commandView(this,weather,aligned)||incidentMode(this))+'</div>':''}
   ${live&&this.view==="overview"&&this.settings.ribbon!==false?outlook10(this):""}
   ${this.view==='overview'?(live?'<div class="command">'+briefing(this,live,aligned,weather)+digest(this)+'</div>':briefing(this,live,aligned,weather)):''}
   <div class="stats">
   ${stat(live?'Heat · 24 h':'Replay · 24 h',points.length||(!live||available?0:'—'),live&&!available&&points.length?'+':'',this.distance(d.radius)+' radius')}
   ${stat('Nearest heat',near?this.distance(near.km).split(' ')[0]:'—',near?(this.us?'mi':'km')+' '+compass(near.deg):'',near?this.date(near.t):'No usable reading')}
   ${stat('Wind · now',weather?wind(weather.wind_speed_10m).split(' ')[0]:'—',weather?(this.us?'mph':'km/h'):'',weather?'From '+compass(weather.wind_direction_10m)+' · '+weather.wind_direction_10m+'°':'Model unavailable')}
   ${stat('PM2.5 · now',air?this.fmt(air.pm2_5):'—',air?'µg/m³':'',air?'Outdoor estimate':d.models?'Model unavailable':'Forecasts off')}
   </div>

   ${live&&this.view==='overview'&&this.settings.smokeDetail!==false?smokePanel(this,weather,air,aligned):''}
   ${inspector(this,current,t)}
   <details class="strip" id="evidence"><summary>Observations (${points.length}) · ${esc(d.zone)}</summary><div class="list">${points.slice(0,this.limit).map((p,i)=>`<button data-item="${i}"><i class="key" style="--k:${tone(p)}"></i>${this.date(p.t)} <span class="spacer"></span>${esc(p.source)} · ${esc(p.conf)} <b>${this.distance(p.km)} ${compass(p.deg)}</b></button>`).join('')}${points.length>this.limit?button('more','Load more','Show another 80 observations'):''}</div></details>
   <details class="strip" id="health"><summary>Source health · ${esc(d.region.replaceAll('_',' '))} · Phones ${esc(d.delivery)}</summary>
   ${Object.entries(d.health).map(([k,a])=>row(esc(k)+' · '+esc(a.error||(good(k)?'Current':'Stale')),`${d[k]?'Fetched':'File'} ${this.date(a.stamp)} · Next check ${this.date(a.due)}`)).join('')}
   <small>${esc(d.zone)} · Last cycle ${this.date(d.updated)}. Cached reports can remain visible during backoff.</small></details>
   ${credits7(this)}<footer><a href="https://firms.modaps.eosdis.nasa.gov/" target="_blank" rel="noopener">NASA FIRMS ↗</a>${d.models?' · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · CAMS':''}<span class="spacer"></span>Observation gaps never establish extinction. Follow local authorities.</footer>${dock17(this)}
  </ha-card>`;
    root.querySelectorAll('.canada8 img').forEach(img=>img.onerror=()=>{const panel=img.closest('.canada8');if(panel)panel.textContent='Regional forecast or legend unavailable. Check Environment Canada.'});
    root.querySelector('ha-card').classList.toggle('comparing',!!this.pair);

  arrange12(this,root);translate8(root,h.language);this.stamp=this.themeStamp();
  if(this.view==='alerts')root.querySelectorAll('[data-rule]').forEach(el=>{el.oninput=()=>{this.ruleDraft??={};this.ruleDraft[el.dataset.rule]=el.value}});
  // Put the map and playback controls ahead of advanced tools on a narrow card.
  if(this.view==='map'&&!wide&&this.clientWidth<=680){
   const anchor=root.querySelector('.band18'),scene=root.querySelector('.body');
   if(anchor&&scene)anchor.after(scene)
  }
  layout19(this,root,wide);decorate20(this,root,wide);
  const box=root.querySelector(wide?'.earth':'.map'),host=root.querySelector('ha-card');
  this.mapObserver171?.disconnect();
  const paint=()=>{
   if(!host?.isConnected||!box?.clientWidth||!box.clientHeight)return;
   this.mapObserver171?.disconnect();
   this.paint=palette(this);
   if(visible)plot(this,this.pair?[]:points,this.pair?null:windFrame,this.confidence?tone:()=>'#ffa34d');
   if(wide&&!this.layerStatus)atlas(this,borders);
  };
  if((visible||wide)&&box){
    if(box.clientWidth&&box.clientHeight)paint();
    else {this.mapObserver171=new ResizeObserver(paint);this.mapObserver171.observe(box)}
  }
  if(!keepPosition||!scrollers.length)this.lastLive19=live;
  if(keepPosition&&previousHost&&scrollers.length){
   const restore=()=>{
    if(!host.isConnected)return;
    for(const [node,y] of scrollers)node.scrollTop=y;
    const play=root.querySelector('[data-do="play"]');
    if(play&&oldPlay>8&&oldPlay<innerHeight-12&&this.lastLive19!==live){
      const delta=play.getBoundingClientRect().top-oldPlay;
      scrollers[0][0].scrollTop+=delta;
    }
    this.lastLive19=live
   };
   // Restore once after HA attaches its slot. A second frame could undo a user's next scroll.
   queueMicrotask(restore)
  }
  root.querySelector('nav').scrollLeft=navScroll;
  oldDetails.forEach(id=>{const item=root.getElementById(id);if(item)item.open=true});
  root.querySelector('.list').scrollTop=scroll;
  if(retain18&&keepPosition){
   if(note18&&root.querySelector('#note17'))root.querySelector('#note17').value=note18;
   if(id18)root.getElementById(id18)?.focus({preventScroll:true});
  }
  if(focus)root.querySelector('[data-do="'+focus+'"]')?.focus({preventScroll:true});
  const search=root.querySelector('[type=search]');
  if(search)search.onkeydown=e=>{if(e.key==='Enter')this.action('find')};
  for(const [id,v,label] of drafts11){const el=root.querySelector('[data-do="'+id+'"]')?.closest('.entry11');if(el){el.querySelector('input').value=v;el.querySelector('select').value=label}}
  bind20(this,root);bind19(this,root);bind18(this,root);bind13(this,root);bind15(this,root);
  root.querySelectorAll('[data-stamp13]').forEach(el=>el.onchange=()=>{
   const t=Date.parse(el.value+'Z')/1000;
   if(!Number.isFinite(t)||t<now-hours*3600||t>now){this.problem='Select a UTC time inside the retained timeline.';return this.draw()}
   this.stop();this.problem='';
   if(el.dataset.stamp13==='0'){this.compare11=t;this.draw()}else this.seek(t)
  });
  const date12=root.querySelector('#archive12');
  if(date12)date12.onchange=()=>{if(date12.value&&date12.validity.valid){this.imageDate12=date12.value;this.draw()}};
  setupDesk(this,root);const search11=root.querySelector('#search11');if(search11)search11.onkeydown=e=>{if(e.key==='Enter')this.action('eleven-find')};
  const country=root.querySelector('.country9');
  if(country)country.onchange=()=>{this.country9=country.value;this.draw()};
  const earth=root.querySelector('.atlas9 svg');
  if(earth)earth.onclick=e=>{if(e.target.dataset.land){this.country9=e.target.dataset.land;this.draw()}};
  root.querySelector('#place15').onchange=e=>{this.reset();this.idPlace=e.target.value;this.pool=null;this.draw()};
  root.querySelector('.track input').onpointerdown=()=>{this.dragging=true;this.stop()};
  root.querySelector('.track input').onpointerup=root.querySelector('.track input').onpointercancel=()=>{this.dragging=false};
  root.querySelector('.track input').oninput=e=>{const label=root.querySelector('.playback .row b');if(label)label.textContent=this.date(now-(hours-Number(e.target.value))*3600)};
  root.querySelector('.track input').onchange=e=>{this.dragging=false;this.stop();this.seek(now-(hours-Number(e.target.value))*3600)};
  root.querySelectorAll('[data-alpha]').forEach(el=>el.onchange=()=>{this.alpha10[+el.dataset.alpha]=+el.value;this.draw()});
  root.querySelectorAll('button[data-do],button[data-item]').forEach(el=>el.onclick=()=>this.action(el.dataset.do,el.dataset.item));
 }
 action(id,i){
  if(id?.startsWith('view-')&&id!=='view-map')this.sketch15=null;
  if(id?.startsWith('v14-'))return this.action('view-'+id.slice(4));
  this.last11=Date.now();if(id?.startsWith('v13-')){
  const op=id.slice(4);
  if(op.startsWith('open-'))return this.action('view-'+op.slice(5));
  if(op.startsWith('day'))this.second13=op==='day2';
  else if(op.startsWith('guide'))this.setup13=+op.at(-1);
  else this.sort13=op;
  return this.draw()
  }
  if(id?.startsWith('twelve-'))return action12(this,id.slice(7));if(id?.startsWith('eleven-'))return action11(this,id);if(id==='ten-theatre'){
   this.theatre10=!this.theatre10;
   this.draw();
   if(this.theatre10)this.shadowRoot.querySelector('.body')?.scrollIntoView({block:'start'});
   return
  }
  if(id==='ten-why'){this.why10=!this.why10;return this.draw()}
  if(id==='ten-prev'||id==='ten-next')return navigate10(this,id==='ten-prev'?-1:1);
  if(id==='ten-mode')return this.action('view-map');
  if(id==='ten-store'||id==='ten-reset'){prefs10(this,id.slice(4));return this.draw()}
  if(id?.startsWith('ten-hour-')){this.action('view-air');this.action('hour-'+id.slice(9));this.shadowRoot.querySelector('.horizon')?.scrollIntoView({block:'nearest'});return}
  if(id?.startsWith('nine-')||id?.startsWith('view9-'))return action9(this,id);
  if(/^(un)?route8-/.test(id))return saveRoute8(this,id);
  if(id?.startsWith('lab-'))return labAction(this,id);
  if(/^(watch-|remove-|ack-|pause$|resume$)/.test(id)){const [op,n]=id.split('-');return changeWatch(this,op,Number(n))}
  if(id.startsWith('summary-'))return this.action('view-'+id.split('-')[1]);
  if(id==='jump-incidents'&&this.priority)this.caseId=this.priority;
  if(id==='priority-map'){const n=this.d.reports.findIndex(r=>r.id===this.priority);if(n>=0)return this.action('report-'+n);return}
  if(id.startsWith('zone-')){const n=Number(id.slice(5));this.zonesOn[n]=!this.zonesOn[n];this.draw();return}
  if(id==='places7'){this.otherPlaces=!this.otherPlaces;this.draw();return}
  if(id==='goes7'){this.goes=!this.goes;this.draw();return}
  if(id==='redact')return exportHealth(this);
  if(id.startsWith('follow-')){
   const [,site,n]=id.split('-'),e=this.all[+site];this.reset();this.idPlace=e.entity_id;
   this.caseId=Object.keys(e.attributes.fwg.watch)[+n];this.view='incidents';
   if(!e.attributes.fwg.reports.some(r=>r.id===this.caseId))this.problem='Watched report no longer listed. Review last known status below.';
   return this.draw()
  }
  if(id==='case-replay'||id==='case-map'||id==='confirmcase'){
   const r=this.d.reports.find(x=>x.id===this.caseId)||this.d.reports[0];
   this.caseId=r.id;
   if(id==='case-map')return this.action('report-'+this.d.reports.indexOf(r));
   if(id==='confirmcase')return changeWatch(this,'ack',Object.keys(this.d.watch).indexOf(r.id));
   this.view='timeline';this.showReports=true;this.scope='local';this.stop();
   return this.seek(seriesFor(this,r.id).at(-1)?.t||r.history?.at(-1)?.[0]||this.now-3600)
  }
  if(id.startsWith('mark-')){this.stop();this.split=false;return this.seek(+id.split('-')[2])}
  if(id==='split'){
   this.stop();this.split=!this.split;this.showReports=true;
   if(this.split){
    this.returnMap=[this.dx,this.dy,this.zoom];const f=this.d.frames.find(s=>s.shapes.length);
    const shape=f?.shapes.find(s=>s.id===this.caseId)||f?.shapes[0],ring=shape?.rings?.[0];
    if(ring?.length){
     this.zoom=2;this.center={lat:ring.reduce((a,p)=>a+p[1],0)/ring.length,lon:ring.reduce((a,p)=>a+p[0],0)/ring.length}
    }
   }else if(this.returnMap)[this.dx,this.dy,this.zoom]=this.returnMap;
   return this.draw()
  }
  if(id==='measure'){this.measure=!this.measure;this.line=[];this.message=this.measure?'Select two locations on the map.':'';this.draw();return}
  if(id==='preset'){this.preset=this.preset%3+1;this.draw();return}
  if(id==='boundary'){this.highlight=this.highlight?null:this.d.reports.find(r=>r.rings?.length&&!r.missing&&!r.out)?.id;this.draw();return}
  if(id==='more'){this.limit+=80;this.draw();return}
  if(id.startsWith('jump-'))return this.action('view-'+id.slice(5));
  if(id.startsWith('site-')){const e=this.all[Number(id.slice(5))];this.reset();this.idPlace=e.entity_id;this.view='overview';this.draw();return}
  if(id==='fold'){this.fold=!this.fold;this.draw();return}
  if(id.startsWith('sim-')){this.sim=id.slice(4);this.draw();return}
  if(id.startsWith('report-')){
   const r=this.d.reports[Number(id.slice(7))];
   this.stop();this.cursor=null;this.view='map';this.scope='local';this.showReports=true;
   this.highlight=r.id;this.center={lat:r.point[1],lon:r.point[0]};this.zoom=2;this.message=r.name+' · '+r.status;
   this.draw();return
  }
  if(id==='reports'||id==='plumes'){
   if(id==='reports')this.showReports=!this.showReports;else this.showSmoke=!this.showSmoke;
   this.draw();return
  }
  if(id==='save'||id==='recall'){
   try{
    const key='fwg-view-'+this.idPlace+(this.preset===1?'':'-'+this.preset);
    if(id==='save'){
     localStorage.setItem(key,JSON.stringify([this.zoom,this.dx,this.dy,...['wind','rings','showSmoke','showReports','heat','corridor','confidence'].map(k=>+this[k])]));
     this.message='Map view saved.';
    }else{
     const v=JSON.parse(localStorage.getItem(key));
     if(!Array.isArray(v)||![3,10].includes(v.length)||!v.every(Number.isFinite)||Math.abs(v[0])>10||Math.max(Math.abs(v[1]),Math.abs(v[2]))>10000000)throw Error();
     [this.zoom,this.dx,this.dy]=v;if(v.length===10)['wind','rings','showSmoke','showReports','heat','corridor','confidence'].forEach((k,i)=>this[k]=!!v[i+3]);this.message='View restored.';
    }
   }catch{this.message='No saved position available.'}
   this.draw();return
  }
  if(id==='find'){
   const q=this.shadowRoot.querySelector('input[type=search]').value.trim().toLowerCase();
   const j=(this.d.reports||[]).findIndex(r=>!r.missing&&!r.out&&this.usable(r.agency)&&(r.name+' '+r.id).toLowerCase().includes(q));
   if(q&&j>=0)return this.action('report-'+j);
   const k=this.points.findIndex(p=>(p.source+' '+p.group).toLowerCase().includes(q));
   if(q&&k>=0){this.message='Heat observation selected.';this.heat=true;return this.action('',String(k))}
   this.message='No matching visible record.';this.draw();return
  }
  if(id==='full'){(document.fullscreenElement?document.exitFullscreen():this.requestFullscreen()).then(()=>this.draw()).catch(()=>{});return}
  if(id.startsWith('view-')){
   if(this.split&&this.returnMap)[this.dx,this.dy,this.zoom]=this.returnMap;this.stop();this.split=false;this.view=id.slice(5);this.theatre10=false;
   if(!['timeline','overview'].includes(this.view))this.cursor=null;
   if(this.view!=='map'){if(this.image12)this.tiles=false;this.image12=false;this.scope='local';this.measure=false;this.line=[]}this.fold=false;
   this.draw();return
  }
  if(id.startsWith('scope-')){this.stop();this.cursor=null;this.scope=id.slice(6);this.draw();return}
  if(id.startsWith('hour-')){this.hour=Number(id.slice(5));this.draw();return}
  if(id.startsWith('day-')){this.days=Number(id.slice(4));this.draw();return}
  if(id==='tiles'&&this.image12){this.image12=false;this.tiles=true;return this.draw()}
  if(id==='speed'){this.speed=this.speed>=16?1:this.speed*2;if(this.player){this.stop();this.action('play')}else this.draw();return}
  if(id==='play'){this.split=false;
   if(this.player)this.stop();
   else {this.cursor??=this.now-this.hours*3600;this.chosen=null;this.player=setInterval(()=>step11(this),800/this.speed)}
  }else if(id==='live'){this.loop20=false;this.day8=null;this.seek(this.now);return}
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
  const order=this.c.order||pages;
  const toggles={heat:'Heat markers',rings:'Radius circles',wind:'Wind direction',confidence:'Confidence colours',showReports:'Agency layer',showSmoke:'Smoke layer',corridor:'Wind sector',adaptive:'Adaptive incident focus',particles7:'Wind particles',phoneMap:'Prioritise map on phones',mapFirst:'Show map before briefing',ribbon:'Hourly forecast strip',smokeDetail:'Detailed smoke widget',dense:'Dense layout',still:'Reduce motion'};
  this.insertAdjacentHTML('beforeend',`<p><label>Layout <select name="layout"><option value="">Integration</option><option value="standard">Standard</option><option value="compact">Compact</option><option value="wall">Wall display</option></select></label></p><p><label>Appearance <select name="theme"><option value="">Follow Home Assistant</option><option value="light">Light</option><option value="dark">Dark</option><option value="contrast">High contrast</option></select></label></p>
   <fieldset><legend>Default layers</legend>${Object.entries(toggles).map(([key,label])=>`<label style="display:block;padding:6px"><input type="checkbox" name="${key}" ${(this.c[key]??!['phoneMap','still','dense'].includes(key))?'checked':''}> ${label}</label>`).join('')}</fieldset>
   <fieldset><legend>Visible pages · move up or down</legend>${order.filter(v=>pages.includes(v)).map((key,i)=>`<p><button data-shift="-1" data-page="${key}" aria-label="Move ${key} up">↑</button><button data-shift="1" data-page="${key}" aria-label="Move ${key} down">↓</button> <label><input type="checkbox" data-toggle="${key}" ${key==='overview'?'disabled':''} ${this.c.hidden?.includes(key)?'':'checked'}> ${key}</label></p>`).join('')}</fieldset>`);
  for(const [key,title,items] of [['height','Map height',['auto','tall','short']],['rate','Playback speed',['1','2','4','8','16']],['graph','Graph hours',['24','12','6']],['rotate','Wall rotation in seconds',['0','30','60','120']]]){
   this.insertAdjacentHTML('beforeend',`<p><label>${title} <select name="${key}">${items.map(x=>`<option>${x}</option>`).join('')}</select></label></p>`);
   this.querySelector('[name="'+key+'"]').value=this.c[key]||items[0]
  }
  this.querySelector('[name="theme"]').value=this.c.theme||'';
  editor12(this);translate8(this,this.h.language);this.querySelectorAll('button[data-shift]').forEach(el=>el.onclick=()=>{
    const list=[...order],a=list.indexOf(el.dataset.page),b=a+Number(el.dataset.shift);
    if(!list[b])return;
    [list[a],list[b]]=[list[b],list[a]];
    const config=this.c={...this.c,order:list};this.render();this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}))
  });
  this.querySelector('[name="layout"]').value=this.c.layout||'';
  this.querySelector('[name="units"]').value=this.c.units||'';
  this.querySelector('[name="view"]').value=this.c.view||'overview';
  this.querySelector('[name="wall"]').checked=!!this.c.wall;
  this.querySelectorAll('select,input').forEach(el=>el.onchange=()=>{
   const config={...this.c};if(el.dataset.toggle)config.hidden=[...this.querySelectorAll('input[data-toggle]:not(:checked)')].map(x=>x.dataset.toggle);else if(el.type==='checkbox')config[el.name]=el.checked;else if(el.value)config[el.name]=el.value;else delete config[el.name]; if(el.name==='layout')delete config.wall;
   this.c=config;this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  });
  editor14(this);editor15(this);editor16(this);editor20(this);
 }
}
if(!customElements.get('fire-watch-global')){
 customElements.define('fire-watch-global-editor',Editor);
 customElements.define('fire-watch-global',GlobalCard);
 (window.customCards??=[]).push({type:'fire-watch-global',name:'Fire Watch Global',description:'Satellite heat, smoke screening and seven-day replay',preview:true});
}
