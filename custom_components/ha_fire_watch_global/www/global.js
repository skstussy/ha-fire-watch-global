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
 <defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="var(--accent)" stop-opacity=".4"/><stop offset="1" stop-color="var(--accent)" stop-opacity=".03"/></linearGradient></defs>
 <path d="M0 54 L${path} L275 54Z" fill="url(#fill)"/><polyline points="${path}" fill="none" stroke="var(--aqua)" stroke-width="2.7" stroke-linejoin="round"/></svg>`;
}
const pages=['overview','map','incidents','air','house','timeline','sites','alerts','system'];
const paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z M9 3v15 M15 6v15','M2 8h11a3 3 0 1 0-3-3 M2 12h17a3 3 0 1 1-3 3 M2 16h6a3 3 0 1 1-3 3','M3 12a9 9 0 1 0 3-6L3 9 M3 4v5h5 M12 7v5l4 2','M4 7h16 M4 12h16 M4 17h16 M7 5v4 M15 10v4 M10 15v4'];
const agencyLinks={QLD:'https://www.data.qld.gov.au/dataset/queensland-fire-and-rescue-current-bushfire-incidents',NSW:'https://www.rfs.nsw.gov.au/fire-information/fires-near-me',BC:'https://wildfiresituation.nrs.gov.bc.ca/map',US:'https://www.nifc.gov/fire-information/maps'};
function incidentPanel(c){
 const d=c.d;
 const link=k=>`<a target="_blank" rel="noopener noreferrer" href="${agencyLinks[k]}">${k==='QLD'?'Queensland Fire Department':k==='US'?'NIFC':k==='NSW'?'NSW RFS':'BC Wildfire'} ↗</a>`;
 const reports=d.reports||[];
 const active=Object.keys(agencyLinks).filter(k=>d.health[k]);
 return `<section class="horizon"><div class="row"><b class="eyebrow">Agency reports · ${esc(d.country||'XX')}</b><span>${active.map(link).join(' · ')}</span></div>
 <h2>${!d.authorities?'Agency monitoring off':!active.length?'No supported agency for this place':reports.length?reports.length+' retained report'+(reports.length===1?'':'s'):'No local reports returned'}</h2>
 <small>Records depend on agency coverage and agency reporting and available boundaries. Heat within 5 km is shown separately. A missing report cannot establish resolution.</small>
 ${d.unlinked_count?`<p class="hint warn">${d.unlinked_count} published boundaries without matching incident points. Amber outlines on the live map when current. Status unknown.</p>`:''}
 ${d.reports_limited?'<p class="hint warn">Partial result · reports or boundaries may be missing.</p>':''}</section>
 <section class="cards">${reports.map((r,i)=>{
 const current=!r.missing&&(!r.expires||r.expires>c.now)&&c.usable(r.agency)&&c.now-r.seen<=10800;
 return `<article class="incident"><div class="row"><span class="eyebrow">${link(r.agency)}</span><span class="pill">${current?(r.out?'Reported out':'Published'):'Last known'}</span></div>
 <h2>${esc(r.name)}</h2><small>${c.distance(r.km)} ${compass(r.deg)} · ${esc(r.id)}</small>
 <div class="hint ${current&&!r.out?'warn':''}">${r.prior?esc(r.prior)+' → ':''}<b>${esc(r.status)}</b> ${esc(r.level)}</div>
 ${row('Last listed',c.date(r.seen))}${row(r.agency==='BC'?r.out?'Out date':'Ignition date':'Source updated',r.agency==='BC'&&r.date?new Date(r.date*1000).toISOString().slice(0,10):c.date(r.date))}
 ${current&&!r.out&&r.edge!=null&&(!r.boundary||c.usable(r.boundary))?row('Nearest published edge · approx.',c.distance(r.edge)):''}
 ${r.history?.length?`<details id="change-${i}"><summary>Report history · ${r.history.length}</summary>${r.history.map(([t,s,l])=>row(c.date(t),esc(s)+' · '+esc(l))).join('')}<small>Times reflect local receipt of agency changes.</small></details>`:''}
 ${row('Recent heat groups',current&&!r.out&&c.complete?(r.matches||[]).filter(k=>r.match_until?.[k]>c.now).length:'—')}
 ${current&&!r.out?button('report-'+i,'Locate on map ↗','Locate agency point'):'<small>Check agency guidance for current information.</small>'}</article>`
 }).join('')}</section>
 <div class="strip"><small>Queensland Fire Department · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. NSW RFS Current Incidents information by NSW Rural Fire Service · <a href="https://creativecommons.org/licenses/by/3.0/au/">CC BY 3.0 AU</a>. Contains information licensed under the <a href="https://www2.gov.bc.ca/gov/content?id=A519A56BC2BF44E4A008B33FCF527F61">Open Government Licence – British Columbia</a>. US data from NIFC WFIGS. Filtered and simplified for display.</small></div>`;
}
function homePanel(c,air,online){
 const d=c.d,names={indoor:'PM2.5',dust:'PM10',co:'CO',co2:'CO₂',voc:'TVOC',formaldehyde:'HCHO',temp:'Temperature',rh:'Humidity'};
 const series=(d.indoor_log||[]).filter(([t])=>c.now-t<=86400);
 const nums=series.slice(0,-1).map(r=>r[1]).sort((a,b)=>a-b);
 const baseline=nums.length>=4?(nums[Math.floor(nums.length/2)]+nums[Math.ceil(nums.length/2)-1])/2:null;
 const room=(d.room||[]).map(r=>({...r,value:online&&c.h.states[r.entity]&&c.now-r.t>=0&&c.now-r.t<=1800&&!['unknown','unavailable'].includes(c.h.states[r.entity].state)?r.value:null}));
 const current=room.find(r=>r.key==='indoor')?.value;
 return `<section class="dual"><article><b class="eyebrow">Room history · up to 24 hours</b>
 <h2>${current!=null?c.fmt(current)+' µg/m³':'No fresh PM2.5'}</h2>
 ${series.length>=2?spark(series.map(r=>r[1])):'<p>Choose an indoor PM2.5 entity to build a local history.</p>'}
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
 ${row('Local quiet hours',p.quiet[0]===p.quiet[1]?'Disabled':p.quiet.map(v=>String(v).padStart(2,'0')+':00').join(' – '))}
 ${row('Escalation',p.escalate?'Enabled':'Off')}${row('Agency updates',p.agency?'Enabled':'Off')}
 <small>Change recipients, events and sound requests in integration options.</small></section>`:''}
 <section class="dual"><article><span class="eyebrow">Notification centre</span>
 ${row('Phone service',esc(d.delivery))}${row('Physical alarm alerts',d.alarm_notify?'Enabled':'Off')}
 <p>Silent preview · no phone, sound, HA event or state change</p>
 <div class="row">${['heat','alarm','smoke'].map(k=>button('sim-'+k,k==='heat'?'Heat':k==='alarm'?'Alarm':'Wind','Preview '+k,c.sim===k)).join('')}</div>
 ${c.sim?`<div class="preview" role="status"><b>SIMULATION · ${esc(d.name)}</b><p>${{heat:'1 new satellite heat detection, nearest 3.2 km. Fire unconfirmed.',alarm:'Household alarm · Example smoke detector',smoke:'Wind aligns with recent heat. Smoke exposure is possible, unverified.'}[c.sim]}</p><small>No notification sent</small></div>`:''}
 ${c.h.demo?'':'<a class="link" download="FireWatch.wav" href="/ha_fire_watch_global_v0.4.1/FireWatch.wav">Download FireWatch.wav ↓</a>'}
 </article><article><span class="eyebrow">Recent activity · last 40</span><div class="journal">${(d.journal||[]).map(r=>row(c.date(r.t)+' · '+esc(r.kind),esc(r.status))).join('')||'No recorded activity yet.'}</div></article></section>`;
}
function windPanel(c,weather,wind){
 const d=c.d,route=d.route;
 const slots=weather&&c.complete?(d.windows||[]).filter(x=>x.end>c.now):[];
 return `<section class="dual"><article><span class="eyebrow">Conditional wind windows</span>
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
 return `<section class="dual"><article><div class="row"><b>Observation history</b><small>30 UTC days</small></div>
 <div class="hist">${list.map(a=>`<i title="${a?new Date(a.day*86400000).toISOString().slice(0,10)+' · '+a.count:'Missing'}" style="height:${a?Math.max(4,a.count*100/max):7}%;background:${!a?'var(--hair)':a.partial?'#ed9852':'#24b49e'}"></i>`).join('')}</div>
 <small>Grey missing · amber partial · teal recorded</small>
 ${row(c.cursor?'Replay · 24 h':'Rolling 24 h',today+' retained')}
 ${[7,30].map(n=>{const a=list.slice(-n).filter(Boolean);return row(n+' UTC days · '+a.length+' recorded',a.length?a.reduce((v,x)=>v+x.count,0)+' signals':'—')}).join('')}
 <small>Daily retained count peaks. Different observation coverage can change totals.</small></article>
 <article><span class="eyebrow">Repeated heat · review</span>${rep.slice(0,6).map(([xy,n])=>row(esc(xy)+'°',n+' days')).join('')||'No grid cells observed on at least three days.'}
 <p><small>Rounded 0.01° cells. Repetition does not determine the cause. No alerts are suppressed.</small></p>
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
 ${button('find','Find','Locate matching record')}${button('save','Save view','Save position on this browser')}${button('recall','Restore','Restore saved view')}
 ${button('reports','Agency','Agency markers and simplified boundaries',c.showReports)}${button('plumes','Smoke','NOAA overhead smoke',c.showSmoke)}</div>
 <small>${esc(c.message)} ◆ Agency point · coral outline published perimeter · violet NOAA smoke overhead · amber estimated wind sector. ${c.d.hms?c.usable('NOAA')&&c.plumes.length?'NOAA HMS · latest analysis '+c.date(Math.max(...c.plumes.map(r=>r.t))):'NOAA smoke unavailable.':'NOAA layer off in settings.'}</small>`
}

paths.splice(2,0,'M12 3 2 21h20z M12 10v4 M12 17v1');
paths.splice(4,0,'M3 11 12 3 21 11v10H3z M9 20v-7h6v7');
paths.splice(6,0,'M12 22S4 14 4 9a8 8 0 1 1 16 0c0 5-8 13-8 13Z M15 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0','M5 17h14l-2-4V8a5 5 0 0 0-10 0v5Z M10 20h4');
function navigation(card){
 const es=card.h.language?.startsWith('es');
 const labels=es?['Resumen','Mapa','Incidentes','Atmósfera','Hogar','Historial','Lugares','Avisos','Sistema']:['Overview','Live map','Incidents','Atmosphere','Home safety','Timeline','Locations','Notifications','System'];
 return `<nav>${(card.settings.order||pages).filter(key=>pages.includes(key)&&!card.settings.hidden?.includes(key)).map(key=>`<button data-do="view-${key}" aria-pressed="${card.view===key}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[pages.indexOf(key)]}"/></svg>${labels[pages.indexOf(key)]}</button>`).join('')}</nav>`;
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

function layerData(c,entity){
 const d=entity?.attributes?.fwg;
 c.layerStatus='';
 if(!d||!d.revision||!c.h.callWS)return d;
 const key=entity.entity_id+'|'+d.revision;
 if(c.pool?.key!==key)c.pool={key};
 const pool=c.pool;
 const requested=c.view==='map'?[c.scope==='local'?'local':'atlas']:['overview','timeline','house'].includes(c.view)?['history']:[];
 const result={...d};
 for(const layer of requested){
  if(pool[layer]?.data){
   const {rings,...parts}=pool[layer].data;
   Object.assign(result,parts);
   if(rings)result.reports=d.reports.map(r=>({...r,rings:rings[r.id]||[]}));
   continue;
  }
  c.layerStatus=pool[layer]?.failed?'Layer unavailable · retrying on refresh':'Loading '+layer+' data…';
  if(pool[layer]?.loading||pool[layer]?.retry>Date.now()||c.h.connected===false)continue;
  pool[layer]={loading:true};
  c.h.callWS({type:'ha_fire_watch_global/layers',entity_id:entity.entity_id,layer}).then(response=>{
   if(response.revision!==d.revision)throw Error();
   pool[layer]=response;
  }).catch(()=>pool[layer]={failed:true,retry:Date.now()+28000}).finally(()=>{if(c.pool===pool)c.draw()});
 }
 return result
}
function sites(c){
 const stats=c.all.map((e,i)=>{
  const d=e.attributes.fwg;
  const ready=c.h.connected!==false&&e.state!=='unavailable';
  const good=k=>{const a=d.health[k];return ready&&a?.at>0&&!a.error&&c.now-a.at>=0&&c.now-a.at<=Math.min(10800,a.interval+1800)&&c.now-a.stamp<=10800};
  const feeds=['NOAA-20','NOAA-21','MODIS'].filter(good).length;
  const heat=d.points.filter(p=>p.t<=c.now&&p.t>c.now-86400&&good(p.source));
  const near=Math.min(...heat.map(p=>p.km));
  const reports=(d.reports||[]).filter(r=>!r.missing&&!r.out&&good(r.agency)&&(!r.expires||r.expires>c.now)).length;
  const local=new Intl.DateTimeFormat(c.h.language,{timeZone:d.zone,hour:'2-digit',minute:'2-digit'}).format(new Date(c.now*1000));
  return {feeds,card:`<article class="place"><div class="row"><b class="eyebrow">${esc(d.country)} · ${local}</b><span>${feeds}/3 feeds</span></div>
  <h2>${esc(d.name)}</h2><small>${esc(d.zone)} · ${c.distance(d.radius)} radius</small>
  ${row('Satellite heat',feeds?heat.length+(feeds<3||d.limited?' +':''):'Unknown')}
  ${row('Nearest',Number.isFinite(near)?c.distance(near):'—')}
  ${row('Agency reports',Object.keys(agencyLinks).some(good)?reports:'—')}
  ${row('Feed issues',ready?esc(Object.keys(d.health).filter(k=>!good(k)).join(', ')||'None reported'):'Offline')}
  ${button('site-'+i,'Open place ↗','Open monitoring place')}</article>`}
 });
 return `<section class="horizon"><span class="eyebrow">Network overview</span><h2>${stats.length} monitored · ${stats.filter(s=>s.feeds===3).length} with all satellite feeds current</h2><small>Clocks use each place’s time zone. Counts may overlap.</small></section><section class="cards">${stats.map(s=>s.card).join('')}</section>`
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
function agencyAlerts(c){
 const list=c.usable('NWS')?(c.d.warnings||[]).filter(w=>w.expires>c.now):[];
 return list.map(w=>`<div class="strip warn"><b>US NWS · ${esc(w.event)}</b>　${esc(w.headline)} · Expires ${c.date(w.expires)} <a href="https://www.weather.gov/" target="_blank" rel="noopener">NWS ↗</a></div>`).join('')
}
function palette(c){
 const s=getComputedStyle(c.shadowRoot.querySelector('.map'));
 return ['--sea','--ocean','--shore','--mesh','--land','--wind'].map(k=>s.getPropertyValue(k).trim()).map((v,i)=>{
  const probe=document.createElement('span');probe.style.color=v;c.shadowRoot.querySelector('.map').append(probe);
  const rgb=getComputedStyle(probe).color;probe.remove();return rgb
 })
}

class GlobalCard extends HTMLElement {
 static getConfigElement(){return document.createElement('fire-watch-global-editor')}
 static getStubConfig(){return {type:'custom:fire-watch-global'}}
 constructor(){
  super();this.attachShadow({mode:'open'});this.settings={};this.rings=true;this.wind=true;this.reset();
  this.resize=new ResizeObserver(()=>{if(this.clientWidth!==this.oldWidth){this.oldWidth=this.clientWidth;this.draw()}});
 }
 reset(){this.message="";this.sim=null;this.showReports=true;this.showSmoke=true;this.view=pages.includes(this.settings.view)?this.settings.view:'overview';this.scope='local';this.speed=1;this.hour=0;this.days=1;this.fwi=false;this.heat=true;this.confidence=true;this.corridor=true;this.dragging=false;this.zoom=0;this.dx=this.dy=0;this.chosen=null;this.cursor=null;this.tiles=false;this.tileError=false;this.stop();this.fold=false;this.rings=true;this.wind=true;
  for(const key of ['heat','wind','confidence','corridor','rings','showReports','showSmoke'])if(typeof this.settings[key]==='boolean')this[key]=this.settings[key];
  if(this.settings.hidden?.includes(this.view))this.view='overview';}
 connectedCallback(){
  this.watcher=setInterval(()=>{if(this.stamp&&this.offsetWidth&&!document.hidden&&this.stamp!==this.themeStamp())this.draw()},1000);
  this.resize.observe(this);this.timer=setInterval(()=>this.draw(),30000);
  shore??=fetch(new URL('coast.json',import.meta.url)).then(r=>r.json()).catch(()=>null);
  shore.then(x=>{this.coast=x;this.draw()});this.draw();
 }
 themeStamp(){const s=getComputedStyle(this);return ['--ha-card-background','--card-background-color','--primary-color','--primary-text-color'].map(k=>s.getPropertyValue(k)).join('|')}
 disconnectedCallback(){clearInterval(this.watcher);clearInterval(this.timer);this.resize.disconnect();this.stop()}
 setConfig(config){this.settings=config;this.idPlace=config.entity;this.reset();this.draw()}
 set hass(h){
  const old=this.h;this.h=h;if(old?.connected!==h.connected)this.pool=null;
  const entry=h.states[this.idPlace];
  if(this.view!=='sites' && old && old.connected===h.connected && entry && entry===old.states[this.idPlace] && h.language===old.language && [this.d?.indoor,...(this.d?.alarms||[]),...(this.d?.batteries||[])].every(k=>old.states[k]===h.states[k])&&places(h).length===this.all?.length)return;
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
  const d=this.d=layerData(this,entity);
  const navScroll=root.querySelector('nav')?.scrollLeft||0;
  const oldDetails=[...root.querySelectorAll('details[open]')].map(x=>x.id);
  const scroll=root.querySelector('.list')?.scrollTop||0;
  const focus=root.activeElement?.dataset.do;
  if(root.activeElement?.type==='range' && this.dragging)return;
  if(!d){this.stamp=null;root.innerHTML=`<style>${css}</style><ha-card><header>Fire Watch Global · Waiting for the selected monitoring place</header></ha-card>`;return}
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
  this.plumes=(d.plumes?.length?d.plumes:(d.plume_times||[]).map(t=>({t,ring:[]}))).filter(p=>now>=p.t&&now-p.t<86400);this.usable=k=>good(k)&&!d.health[k].error;this.complete=complete;
  const errors=Object.keys(d.health).filter(k=>!good(k)||d.health[k].error);
  const wind=v=>this.fmt(this.us?v*.621371:v)+(this.us?' mph':' km/h');
  const pm=air?d.Air.filter(a=>a.t>=air.t).slice(0,48).map(a=>a.pm2_5):[];
  if(air){const gap=d.Air.filter(a=>a.t>=air.t).findIndex((a,i)=>a.t!==air.t+i*3600);if(gap>=0)pm.splice(gap)}
  const step=3600;
  const historical=(d.archive||[]).find(a=>a.t<=t&&t<a.t+3600);
  const windFrame=live?weather:historical;
  const wide=this.view==='map'&&this.scope!=='local';
  const visible=!wide&&!['system','air','incidents','house','sites','alerts'].includes(this.view);
  const quality=new Map((d.history_health||[]).map(q=>[q.hour,q.feeds===3&&!q.limited]));
  const covered=i=>quality.get(Math.floor(now/3600)-hours+1+i);
  const hours=24*(d.retention||7);this.hours=hours;
  const bars=Array(hours).fill(0);
  for(const p of d.points){const i=hours-1-Math.floor((now-p.t)/step);if(i>=0&&i<hours)bars[i]++}
  const b=button;
  const polar=Math.abs(d.location.latitude)+d.radius/110>84;
  root.innerHTML=`<style>${css}</style><ha-card class="mode-${['light','dark','contrast'].includes(this.settings.theme)?this.settings.theme:'auto'} ${this.settings.still?'no-animation':''} ${this.fold?'folded':''} view-${this.view} ${wide?'scope-wide':''} ${this.settings.wall?'wall':''}">
   <header><div class="brand">${icon} Fire Watch Global</div>${h.demo?'<span class="tag">Simulation</span>':''}
   <div class="spacer"></div><span class="pill"><i class="dot" style="--dot:${available?'#17bc99':'#f7a437'}"></i>${status}</span>
   <select aria-label="Place">${options(all,this.idPlace)}</select>${this.requestFullscreen?b('full','⛶','Toggle fullscreen'):''}</header>${navigation(this)}
   ${!available||errors.length||d.storage_error||d.delivery==='Service error'||this.tileError?`<div class="strip warn" role="status">${!online?'Connection lost. Last known reports only. ':!d.updated?'Waiting for first reports. ':''}${errors.length?'Delayed or unavailable · '+errors.map(esc).join(', ')+'. Check source times. ':''}${d.limited?'History capped at 1,500 observations. ':''}${d.storage_error?'Storage error. Phone alerts suspended. ':''}${d.delivery==='Service error'?'Phone delivery error. ':''}${this.tileError?'Street tiles unavailable. Local plot restored.':''}</div>`:''}
   ${this.layerStatus?`<div class="strip" role="status">${this.layerStatus}</div>`:''}${agencyAlerts(this)}
   ${this.house(d,now,online)}
   ${this.view==='overview'?briefing(this,live,aligned,weather):''}
   <div class="stats">
   ${stat(live?'Heat · 24 h':'Replay · 24 h',points.length||(!live||available?0:'—'),live&&!available&&points.length?'+':'',this.distance(d.radius)+' radius')}
   ${stat('Nearest heat',near?this.distance(near.km).split(' ')[0]:'—',near?(this.us?'mi':'km')+' '+compass(near.deg):'',near?this.date(near.t):'No usable reading')}
   ${stat('Wind · now',weather?wind(weather.wind_speed_10m).split(' ')[0]:'—',weather?(this.us?'mph':'km/h'):'',weather?'From '+compass(weather.wind_direction_10m)+' · '+weather.wind_direction_10m+'°':'Model unavailable')}
   ${stat('PM2.5 · now',air?this.fmt(air.pm2_5):'—',air?'µg/m³':'',air?'Outdoor estimate':d.models?'Model unavailable':'Forecasts off')}
   </div>
   ${this.view==='map'?mapView(this):this.view==='air'?airView(this,air,weather,online,wind):this.view==='system'?systemView(this,good):''}
   ${this.view==='timeline'?`<div class="hint">${live?'Select a replay hour to see archived model conditions.':historical?'Archived model · '+wind(historical.wind_speed_10m)+' from '+compass(historical.wind_direction_10m)+' · PM2.5 '+(historical.pm??'—')+' µg/m³':'No archived model for this hour.'} Striped bars mark missing or limited feed records. A quiet hour does not establish safety.</div>`:''}
   ${this.view==='sites'?sites(this):this.view==='alerts'?notifications(this):this.view==='incidents'?incidentPanel(this):this.view==='house'?safety(this)+homePanel(this,air,online)+trends(this)+notifications(this):this.view==='air'?windPanel(this,weather,wind):this.view==='timeline'?historyPanel(this):this.view==='map'&&!wide?`<div class="strip">${mapTools(this)}</div>`:''}
   <div class="body"><section class="scene">
   <div class="map"><div class="surface"><div class="tiles"></div><canvas></canvas></div>
   <div class="layers">${b('rings','Radius','Distance rings',this.rings)}${windFrame?b('wind','Wind','Wind toward',this.wind):''}${!polar&&!h.demo?b('tiles','Streets','Load OpenStreetMap tiles for this area',this.tiles):''}</div>
   <div class="north">N<span>▲</span></div>
   <div class="controls">${b('fold',this.fold?'◧':'◨','Toggle map details',this.fold)}${b('in','+','Zoom in')}${b('out','−','Zoom out')}${b('home','⌖','Fit watch radius')}</div>
   <div class="scale">${this.tiles?'Street map':polar?'Polar plot':this.coast?'Natural Earth · 1:10m':'Local plot'}</div>
   <div class="mapnote">${this.tiles?attr:live?'24 h · '+this.date(t,false):'Replay · '+this.date(t)}</div>
   </div>
   <div class="legend"><span><i class="key" style="--k:#2ddabb"></i>Station</span><span class="spacer"></span>Confidence ${['Low','Nominal','High'].map((k,i)=>`<span><i class="key" style="--k:${['#ffda72','#ffa34d','#ff6946'][i]}"></i>${k}</span>`).join('')}</div>
   <div class="playback"><div class="row"><b>${live?(d.retention||7)+' d':this.date(t)}</b>
   <div class="actions">${b('speed',this.speed+'×','Change playback speed')}${b('play',this.player?'Ⅱ Pause':'▶ Play','Toggle playback')}${b('live','Live','Return to live',live)}</div></div>
   <div class="track"><div class="bars">${bars.map((n,i)=>`<i data-gap="${!covered(i)}" title="${covered(i)?'Feeds available':'Missing or limited feed record'}" style="${covered(i)?'':"background:repeating-linear-gradient(45deg,#a8bad1 0 2px,#5d718a 2px 4px);min-height:9px;"}height:${100*n/Math.max(1,...bars)}%;opacity:${i>hours-1-(now-t)/step?.24:1}"></i>`).join('')}</div>
   <input aria-label="Replay hour" data-do="time" type="range" min="0" max="${hours}" value="${hours-Math.round((now-t)/step)}"></div>
   <div class="hours"><span>−${hours} h</span><span>−${hours*2/3} h</span><span>−${hours/3} h</span><span>Now</span></div></div>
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
   ${inspector(this,current,t)}
   <details class="strip" id="evidence"><summary>Observations (${points.length}) · ${esc(d.zone)}</summary><div class="list">${points.map((p,i)=>`<button data-item="${i}"><i class="key" style="--k:${tone(p)}"></i>${this.date(p.t)} <span class="spacer"></span>${esc(p.source)} · ${esc(p.conf)} <b>${this.distance(p.km)} ${compass(p.deg)}</b></button>`).join('')}</div></details>
   <details class="strip" id="health"><summary>Source health · ${esc(d.region.replaceAll('_',' '))} · Phones ${esc(d.delivery)}</summary>
   ${Object.entries(d.health).map(([k,a])=>row(esc(k)+' · '+esc(a.error||(good(k)?'Current':'Stale')),`${d[k]?'Fetched':'File'} ${this.date(a.stamp)} · Next check ${this.date(a.due)}`)).join('')}
   <small>${esc(d.zone)} · Last cycle ${this.date(d.updated)}. Cached reports can remain visible during backoff.</small></details>
   <footer><a href="https://firms.modaps.eosdis.nasa.gov/" target="_blank" rel="noopener">NASA FIRMS ↗</a>${d.models?' · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · CAMS':''}<span class="spacer"></span>Observation gaps never establish extinction. Follow local authorities.</footer>
  </ha-card>`;
    if(visible||wide)this.paint=palette(this);
  this.stamp=this.themeStamp();
  if(visible)plot(this,points,windFrame,this.confidence?tone:()=>'#ffa34d');
  if(wide&&!this.layerStatus)atlas(this,borders);
  root.querySelector('nav').scrollLeft=navScroll;
  oldDetails.forEach(id=>{const item=root.getElementById(id);if(item)item.open=true});
  root.querySelector('.list').scrollTop=scroll;
  if(focus)root.querySelector('[data-do="'+focus+'"]')?.focus({preventScroll:true});
  const search=root.querySelector('[type=search]');
  if(search)search.onkeydown=e=>{if(e.key==='Enter')this.action('find')};
  root.querySelector('select').onchange=e=>{this.reset();this.idPlace=e.target.value;this.pool=null;this.draw()};
  root.querySelector('.track input').onpointerdown=()=>{this.dragging=true;this.stop()};
  root.querySelector('.track input').onpointerup=root.querySelector('.track input').onpointercancel=()=>{this.dragging=false};
  root.querySelector('.track input').onchange=e=>{this.dragging=false;this.stop();this.seek(now-(hours-Number(e.target.value))*3600)};
  root.querySelectorAll('button[data-do],button[data-item]').forEach(el=>el.onclick=()=>this.action(el.dataset.do,el.dataset.item));
 }
 action(id,i){
  if(id.startsWith('site-')){const e=this.all[Number(id.slice(5))];this.reset();this.idPlace=e.entity_id;this.view='overview';this.draw();return}
  if(id==='fold'){this.fold=!this.fold;this.draw();return}
  if(id.startsWith('sim-')){this.sim=id.slice(4);this.draw();return}
  if(id.startsWith('report-')){
   const r=this.d.reports[Number(id.slice(7))];
   this.stop();this.cursor=null;this.view='map';this.scope='local';this.showReports=true;
   this.center={lat:r.point[1],lon:r.point[0]};this.zoom=2;this.message=r.name+' · '+r.status;
   this.draw();return
  }
  if(id==='reports'||id==='plumes'){
   if(id==='reports')this.showReports=!this.showReports;else this.showSmoke=!this.showSmoke;
   this.draw();return
  }
  if(id==='save'||id==='recall'){
   try{
    const key='fwg-view-'+this.idPlace;
    if(id==='save'){
     localStorage.setItem(key,JSON.stringify([this.zoom,this.dx,this.dy]));
     this.message='Map view saved.';
    }else{
     const v=JSON.parse(localStorage.getItem(key));
     if(!Array.isArray(v)||v.length!==3||!v.every(Number.isFinite)||Math.abs(v[0])>10||Math.max(Math.abs(v[1]),Math.abs(v[2]))>10000000)throw Error();
     [this.zoom,this.dx,this.dy]=v;this.message='View restored.';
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
   this.stop();this.view=id.slice(5);
   if(!['timeline','overview'].includes(this.view))this.cursor=null;
   if(this.view!=='map')this.scope='local';this.fold=false;
   this.draw();return
  }
  if(id.startsWith('scope-')){this.stop();this.cursor=null;this.scope=id.slice(6);this.draw();return}
  if(id.startsWith('hour-')){this.hour=Number(id.slice(5));this.draw();return}
  if(id.startsWith('day-')){this.days=Number(id.slice(4));this.draw();return}
  if(id==='speed'){this.speed=this.speed===4?1:this.speed*2;if(this.player){this.stop();this.action('play')}else this.draw();return}
  if(id==='play'){
   if(this.player)this.stop();
   else {this.cursor??=this.now-this.hours*3600;this.chosen=null;this.player=setInterval(()=>this.seek(this.cursor+3600>=this.now-60?this.now:this.cursor+3600),800/this.speed)}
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
  const order=this.c.order||pages;
  const toggles={heat:'Heat markers',rings:'Radius circles',wind:'Wind direction',confidence:'Confidence colours',showReports:'Agency layer',showSmoke:'Smoke layer',corridor:'Wind sector',still:'Reduce motion'};
  this.insertAdjacentHTML('beforeend',`<p><label>Appearance <select name="theme"><option value="">Follow Home Assistant</option><option value="light">Light</option><option value="dark">Dark</option><option value="contrast">High contrast</option></select></label></p>
   <fieldset><legend>Default layers</legend>${Object.entries(toggles).map(([key,label])=>`<label style="display:block;padding:6px"><input type="checkbox" name="${key}" ${(this.c[key]??key!=='still')?'checked':''}> ${label}</label>`).join('')}</fieldset>
   <fieldset><legend>Visible pages · move up or down</legend>${order.filter(v=>pages.includes(v)).map((key,i)=>`<p><button data-shift="-1" data-page="${key}" aria-label="Move ${key} up">↑</button><button data-shift="1" data-page="${key}" aria-label="Move ${key} down">↓</button> <label><input type="checkbox" data-toggle="${key}" ${key==='overview'?'disabled':''} ${this.c.hidden?.includes(key)?'':'checked'}> ${key}</label></p>`).join('')}</fieldset>`);
  this.querySelector('[name="theme"]').value=this.c.theme||'';
  this.querySelectorAll('button[data-shift]').forEach(el=>el.onclick=()=>{
    const list=[...order],a=list.indexOf(el.dataset.page),b=a+Number(el.dataset.shift);
    if(!list[b])return;
    [list[a],list[b]]=[list[b],list[a]];
    const config=this.c={...this.c,order:list};this.render();this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}))
  });
  this.querySelector('[name="units"]').value=this.c.units||'';
  this.querySelector('[name="view"]').value=this.c.view||'overview';
  this.querySelector('[name="wall"]').checked=!!this.c.wall;
  this.querySelectorAll('select,input').forEach(el=>el.onchange=()=>{
   const config={...this.c};if(el.dataset.toggle)config.hidden=[...this.querySelectorAll('input[data-toggle]:not(:checked)')].map(x=>x.dataset.toggle);else if(el.type==='checkbox')config[el.name]=el.checked;else if(el.value)config[el.name]=el.value;else delete config[el.name];
   this.c=config;this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  });
 }
}
if(!customElements.get('fire-watch-global')){
 customElements.define('fire-watch-global-editor',Editor);
 customElements.define('fire-watch-global',GlobalCard);
 (window.customCards??=[]).push({type:'fire-watch-global',name:'Fire Watch Global',description:'Satellite heat, smoke screening and seven-day replay',preview:true});
}
