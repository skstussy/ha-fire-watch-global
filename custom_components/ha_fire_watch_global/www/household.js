export function household20(c,d,esc,readings,read){
 const t=c.event20?.time||c.now-7200;
 const run=(d.issues20||[]).findLast(x=>x.id===c.event20?.point);
 const start=run?.start||t,end=run?.end||t+3600;
 const list=[['Outdoor sensor',d.measurements?.outdoor||[]],['Indoor sensor',d.measurements?.indoor||[]],...(d.traces||[]).map((a,i)=>[c.h.states[d.rooms20?.[i]]?.attributes.friendly_name||'Room '+(i+1),a]),['Outdoor model',(d.archive||[]).map(a=>[a.t,a.pm])]];
 const rows=list.map(([n,points])=>`<div class="values20"><b>${esc(n)}</b>${readings(points,start,end).map(v=>`<span>${v?c.fmt(v.mean)+' · '+v.count:'Gap'}</span>`).join('')}</div>`).join('');
 const notes=(d.alarms||[]).map((id,i)=>{
  const s=c.h.states[id],label=s?.attributes?.friendly_name||id;
  const key='maintenance20.'+id;
  const note=read(c,key)||'';
  const at=Date.parse(s?.last_reported||s?.last_updated)/1000;
  return `<details id="record20-${i}"><summary>${esc(label)} · ${esc(d.brief18?.detectors?.[i]?.status||'Verify report')}</summary>
  <p>${esc(s?.attributes.device_class||'Unassigned')} · ${Number.isFinite(at)&&!s?.attributes?.restored?c.date(at):'Last genuine report unavailable'}</p>
  <label>Maintenance note on this browser <input data-note20="${i}" maxlength="160" value="${esc(note)}"></label>
  <button data-save20="${i}">Save note</button></details>`
 }).join('');
 return `<section class="studio20"><h2>Room comparison</h2>
 <p>${run?'Issued wind window':c.event20?'Hour from selected event':'Recent comparison period'} · ${c.date(start)} – ${c.date(end)}</p>
 <div class="values20"><b>PM2.5</b><span>Before</span><span>During</span><span>After</span></div>
 ${rows}<small>Mean µg/m³ · sample count in equal intervals. Gaps include future periods. Timing alone cannot identify smoke.</small>
 ${notes?'<h3>Detector maintenance</h3>'+notes:''}</section>`
}

export function assign20(c,esc){
 const id=c.sensor19,slot=c.location19;
 if(!id||c.confirm19!==id+'|'+slot||!c.editable)return '';
 return `<details id="assign20"><summary>Review assignment</summary>
 <p>${esc(c.d.name)} · ${esc(slot)} PM2.5 · ${esc(id)}</p>
 <small>This saves one measurement channel and reloads this place. Phone policies and detectors stay unchanged.</small>
 <button id="apply20" ${c.h.demo?'disabled':''}>Confirm and save ${esc(slot)} sensor</button>
 ${c.h.demo?'Preview only':''}</details>`
}
