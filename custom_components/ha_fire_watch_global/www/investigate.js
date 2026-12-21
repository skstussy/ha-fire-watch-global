// Presentation joins use exact identities. Proximity alone never confirms an incident.
export function catalogue20(d){
 const events=new Map();
 for(const p of d.points||[]){
  const token='heat:'+p.id;
  events.set(token,{token,point:p.id,kind:'Satellite heat',time:p.t,label:p.source,km:p.km,deg:p.deg,received:p.received})
 }
 for(const r of d.reports||[]){
  const token='report:'+r.agency+':'+r.id;
  events.set(token,{token,agency:r.agency,report:r.id,kind:'Official record',time:r.date||r.seen,label:r.agency+' · '+r.status,km:r.km,deg:r.deg,received:r.seen})
 }
 for(const [i,r] of (d.decisions||[]).entries()){
  const token=JSON.stringify(['decision',r.event,r.t,r.device,r.result]);
  events.set(token,{token,decision:i,kind:'Alert decision',time:r.t,label:r.event+' · '+r.result,received:r.t})
 }
 return [...events.values()].sort((a,b)=>b.time-a.time)
}
export function shared20(c,esc,compass){
 const groups=new Map();
 c.all.forEach(({attributes:{fwg:d}},index)=>{
  for(const x of catalogue20(d)){
   if(x.decision!==undefined)continue;
   if(!groups.has(x.token))groups.set(x.token,[]);
   groups.get(x.token).push({index,d,x})
  }
 });
 const matches=[...groups.values()].filter(list=>list.length>1);
 return `<section class="studio20"><h2>Shared events · ${matches.length}</h2>
 <small>Same observation or agency identifier at multiple places. Local time and modelled alignment vary by place.</small>
 <div class="log20">${matches.slice(0,60).map(list=>`<details><summary>${esc(list[0].x.label)} · ${list.length} places</summary>${list.map(({index,d,x})=>{
 const active=c.online&&c.all[index].state!=='unavailable'&&c.now>=d.pulse?.at&&c.now-d.pulse.at<180;
 const wind=active&&x.point&&d.pulse?.windows?.some(w=>w.point===x.point);
 return `<button data-shared20="${index}" data-token20="${esc(x.token)}">${esc(d.name)} · ${new Date(x.time*1000).toLocaleString(c.h.language,{timeZone:d.zone})} · ${esc(d.zone)} · ${Number.isFinite(x.km)?c.distance(x.km)+' '+compass(x.deg):'Position unavailable'} · ${wind?'Conditional alignment':'Alignment unverified'}</button>`
 }).join('')}</details>`).join('')||'No shared identifiers in loaded records'}</div></section>`
}

export function directory20(d,esc){
 const entries=d.agency_sources||[];
 const capability={US:'Incident points · boundary feed · explicit fire-out time',BC:'Incident points · boundary feed · published out date or status',NSW:'Incident records · published out or extinguished status',QLD:'Vegetation fire reports · expiry only',SA:'South Australia · regional bulletin coverage'};
 return `<section class="studio20"><h2>Source capabilities · ${esc(d.country)}</h2>
 <p><b>Satellite heat</b> · Point detections, acquisition time and retained corrections. No official resolution.</p>
 ${entries.map(k=>{
 const reports=d.reports.filter(x=>x.agency===k);
 const history=(d.agencyLog181||[]).filter(x=>x[1]===k);
 return `<article><strong>${esc(k)}</strong><p>${esc(capability[k]||'Check authority scope and publication terms')}</p><p>Incidents · ${reports.length} retained · boundaries ${reports.some(x=>x.rings?.length||x.boundary)?'present':'unverified'} · ${history.length} recorded updates · ${history.filter(x=>x[5]).length} published resolutions</p></article>`
 }).join('')||'<p>No configured incident feed. Consult the regional directory for supported areas.</p>'}
 <small>Availability depends on location and reporting authority. Missing observations never establish resolution.</small></section>`
}

export function explain20(c,d,esc,compass,read,editions,good){
 const list=catalogue20(d);
 c.catalogue20=list;
 const chosen=list.find(x=>x.token===c.event20?.token);
 const rows=list.filter(x=>!c.kind20||x.kind===c.kind20);
 const at=c.cursor||c.now;
 const where=x=>Number.isFinite(x.km)?c.distance(x.km)+' '+(Number.isFinite(x.deg)?compass(x.deg):''):'';
 const showTime=t=>Number.isFinite(t)?c.date(t):'Unknown';
 const pick=x=>`<button data-pick20="${esc(x.token)}" aria-pressed="${chosen===x}"><small>${esc(x.kind)} · ${showTime(x.time)}</small>${esc(x.label)} · ${where(x)}</button>`;
 const current=c.d.points.find(x=>x.id===chosen?.point);
 const heat=d.points.find(x=>x.id===chosen?.point);
 const agency=c.d.reports.find(x=>x.id===chosen?.report&&x.agency===chosen?.agency);
 const source=heat?.source||chosen?.agency;
 const unlinked=read(c,'split20')||[];
 const grouped=heat?.group&&!unlinked.includes(heat.id)?d.points.filter(x=>x.group===heat.group&&x.id!==heat.id&&!unlinked.includes(x.id)):[];
 const links=(d.log15?.associations||[]).filter(a=>heat?.group&&a[1]===heat.group||agency&&a[0]===agency.id);
 const related=list.filter(x=>links.some(a=>heat?x.report===a[0]:x.point&&d.points.some(p=>p.id===x.point&&p.group===a[1])));
 const traces=heat?editions(heat).map(p=>[p.received,p.t,p.source+' · '+where(p)+' · '+(p.conf??'confidence unknown')]):
  agency?(d.agencyLog181||[]).filter(r=>r[1]===agency.agency&&r[2]===agency.id).map(r=>[r[0],r[3],r[6]?'Update missing':r[4]]):[];
 const dec=chosen&&d.decisions?.[chosen.decision],context=dec?.context19;
 const compared=(c.sim20||[]).filter(x=>x.t===dec?.t&&(!dec.device||dec.device===x.device)&&(x.key===dec.event||['satellite','advisory','nearby','aligned'].includes(dec.event)&&['heat','wind','heat + wind'].includes(x.key)));
 const audit=dec?`<div><b>Recorded · ${esc(dec.result)}</b>
 <p>${context?'Watch '+c.distance(context[0])+' · threshold '+c.distance(context[1])+' · '+(context[2]==null?'quiet time unknown':context[2]?'inside quiet hours':'outside quiet hours')+' · '+context[3]+' targets':'Policy snapshot unavailable'}</p>
 <p>${dec.evidence20?'Nearest heat · '+(dec.evidence20.distance==null?'unknown':c.distance(dec.evidence20.distance))+' · conditional path '+(dec.evidence20.wind?'present':'unverified'):'No recorded distance or wind assessment'}</p>
 <button id="simulate20" ${c.editable?'':'disabled'}>Compare current rules silently</button>
 <p>${c.sim20?esc(compared.map(x=>x.reason).join(', ')||(!c.d.brief18?.policy?.targets?'No configured recipients':'Missing matching event or routing inputs')):'No delivery or policy changes'}</p></div>`:'';
 const detail=chosen?`<div class="selected20" data-current20="true"><small>${esc(chosen.kind)} · ${where(current||agency||chosen)}</small>
 <h3>${esc(chosen.label)}</h3><p>Observed or issued · ${showTime(chosen.time)}<br>Recorded in HA · ${showTime(chosen.received)}</p>
 ${source?`<p>${esc(source)} · ${good(source)?'currently available':'check current feed'} · last download ${showTime(d.health?.[source]?.at)}<br>${esc(d.country)} · ${c.distance(d.radius)} radius</p>`:''}
 ${heat?`<p>${current?'Frame confidence · '+esc(current.conf??'unknown')+' · '+(Number.isFinite(current.frp)?current.frp+' MW':'power unavailable'):'Outside this frame'} · unconfirmed heat</p>`:''}
 ${audit}
 <div class="bar20">${heat?'<button id="locate20">Locate pin</button>':''}<button data-time20="${chosen.time}">Open timeline</button><button id="room20">Compare rooms</button></div>
 ${traces.length?'<h3>Observation and receipt history</h3>':''}
 ${traces.map(([seen,t,label])=>`<button ${seen?'data-receipt20="'+seen+'"':'disabled'}>${showTime(t)} → ${showTime(seen)} · ${esc(label)}${seen>at?' · later':''}</button>`).join('')}
 ${heat?.group?`<p>${grouped.length} nearby records grouped by proximity. This does not show fire movement.</p>
 <button id="isolate20">${unlinked.includes(heat.id)?'Restore group locally':'Separate locally'}</button>
 ${grouped.slice(0,4).map(p=>list.find(x=>x.point===p.id)).filter(Boolean).map(pick).join('')}`:''}
 ${related.length?'<p>Possible associations only</p>'+related.slice(0,4).map(pick).join(''):''}</div>`:'<p>Choose a record. Satellite, authority and notification records remain separate.</p>';
 return `<section class="studio20" id="desk20"><div class="bar20"><h2>Event investigation</h2><button id="close20">Close investigation</button></div>
 <div class="bar20">${['','Satellite heat','Official record','Alert decision'].map(x=>`<button data-kind20="${x}" aria-pressed="${c.kind20===x}">${x||'All'}</button>`).join('')}</div>
 <div class="split20"><div class="log20">${rows.slice(c.offset20||0,(c.offset20||0)+25).map(pick).join('')||'No matching records'}
 <div class="bar20"><button id="back20" ${c.offset20?'':'disabled'}>Previous</button><button id="more20" ${(c.offset20||0)+25<rows.length?'':'disabled'}>More</button></div></div>${detail}</div>
 <small>Archive review includes later records. Seek a receipt for the evidence available at that time.</small></section>`
}
