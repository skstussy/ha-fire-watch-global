// One ordered set of evidence for both playback clocks. Times are UTC seconds.
export function sequence20(d) {
 const out=[];
 const add=(kind,t,seen,id,label,v)=>{if(Number.isFinite(t))out.push({kind,t,seen,id,label,v})};
 for(const p of d.points||[]){
  for(const x of [...(p.editions||[]),p.before,p].filter(Boolean))
   add('Satellite',x.t,x.received,p.id,x.source+(x.corrected?' · corrected':''),x.km);
 }
 for(const [seen,agency,id,t,status,out,missing] of d.agencyLog181||d.brief18?.agencies||[])
  add('Agency',missing?seen:t||seen,seen,id,agency+' · '+(missing?'Update missing':out?'Published resolution':status));
 for(const x of d.issues20||[])add('Wind',x.at,x.at,x.id,'Issued window',x.start);
 for(const [key,name] of [['indoor','Indoor'],['outdoor','Outdoor']])
  for(const [t,v] of d.measurements?.[key]||[])add(name,t,d.receipts18?.[key]?.[t],key,'Measured PM2.5',v);
 for(const x of d.archive||[])if(Number.isFinite(x.pm))add('Model',x.t,x.received,'model','Model PM2.5',x.pm);
 for(const [key,rows] of Object.entries(d.deviceLog19||{}))if(key.startsWith('alarms'))
  for(const [at,status,reported] of rows)add('Detector',at,at,key,'Readiness · '+status,reported);
 for(const x of d.decisions||[])add('Decision',x.t,x.t,x.event,x.result);
 return out.sort((a,b)=>a.t-b.t);
}
export function differences20(rows,t){
 return rows.filter(r=>(r.t<=t)!==(Number.isFinite(r.seen)&&r.seen<=t)||r.kind==='Wind'&&r.t<=t&&rows.some(a=>a.kind==='Wind'&&a.id===r.id&&a.t>t))
}
export function readings20(series,start,end){
 const span=end-start;
 if(!(span>0))return [];
 return [-1,0,1].map(i=>{
  const xs=series.filter(([t,v])=>t>=start+i*span&&t<start+(i+1)*span&&Number.isFinite(v));
  return xs.length?{count:xs.length,mean:xs.reduce((sum,x)=>sum+x[1],0)/xs.length}:null
 })
}
export function ruler20(c,d,rows,esc){
 const t=c.cursor||c.now,span=c.hours*3600,begin=c.now-span,scale=100/span;
 const stamp=x=>c.utc20?new Date(x*1000).toISOString().slice(0,16).replace('T',' ')+' UTC':c.date(x);
 const clock=r=>c.known12?r.seen:r.t;
 const tracks=['Satellite','Agency','Wind','Outdoor','Model','Indoor','Detector','Decision'];
 const lines=tracks.map(kind=>{
  const bins=new Map();
  for(const r of rows)if(r.kind===kind&&clock(r)>=begin&&clock(r)<=c.now){
   const x=Math.floor((clock(r)-begin)*scale*1.5);bins.set(x,clock(r))
  }
  return '<div class="lane20"><span>'+kind+'</span><div>'+[...bins.values()].map(at=>'<i style="left:'+((at-begin)*scale)+'%" title="'+esc(stamp(at))+'"></i>').join('')+
  (bins.size?'':'<em>Gap</em>')+'<b style="left:'+((t-begin)*scale)+'%"></b></div></div>'
 }).join('');
 const diffs=differences20(rows,t);
 const revisions=(d.issues20||[]).filter(x=>x.at>t);
 const earlier=(d.issues20||[]).filter(x=>x.at<=t);
 const times=[...new Set(rows.map(clock).filter(x=>x>=begin&&x<=c.now))].sort((a,b)=>a-b);
 const jumps=times.filter(x=>x>t);
 const render=(r,at)=>'<button data-time20="'+at+'">'+esc(stamp(at))+' · '+r.kind+' · '+esc(r.label)+'</button>';
 return '<section class="studio20"><div class="bar20"><h2>Evidence timeline</h2><button id="utc20">'+(c.utc20?'UTC':'Property time')+'</button></div>'+
 '<div class="bar20"><strong>'+esc(stamp(t))+'</strong><small>'+(c.known12?'Received by HA':'Observation time')+' · '+c.hours+' h</small></div>'+lines+
 '<div class="bar20"><small>'+esc(stamp(begin))+'</small><small>'+esc(stamp(c.now))+'</small></div><input id="seek20" aria-label="Evidence cursor" type="range" min="'+begin+'" max="'+c.now+'" value="'+t+'">'+
 '<div class="bar20">'+(times.some(a=>a<t)?'<button data-time20="'+times.filter(a=>a<t).at(-1)+'">Previous record</button>':'')+
 (jumps.length?'<button data-time20="'+jumps[0]+'">Next · skip '+Math.ceil((jumps[0]-t)/60)+' min</button>':'')+
 '<button id="start20">Set loop start</button><button id="end20" '+(!(c.from20<t)?'disabled':'')+'>Set end and loop</button><button id="stop20">End loop</button></div>'+
 '<small>Ticks show retained records. Blank intervals may include missing data. Detector ticks are readiness checks. Live alarms stay separate.</small>'+
 '<details id="changes20"><summary>Known then vs now · '+diffs.length+' differences</summary><div class="log20">'+revisions.map(x=>{const prior=earlier.findLast(y=>y.id===x.id);return render({kind:'Wind',label:(prior?stamp(prior.start)+' → ':'First issue · ')+stamp(x.start)},x.at)}).join('')+diffs.slice(-60).reverse().map(r=>render(r,r.t)+'<small>'+(r.kind==='Wind'?'Revised issue':r.seen?'Receipt '+esc(stamp(r.seen)):'Unknown receipt')+'</small>').join('')+'</div></details>'+
 '<details id="records20"><summary>Chronological list · '+times.length+' recorded times</summary><div class="log20">'+rows.filter(r=>clock(r)>=begin&&clock(r)<=c.now).sort((a,b)=>clock(b)-clock(a)).slice(0,150).map(r=>render(r,clock(r))).join('')+'</div></details></section>'
}
