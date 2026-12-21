// Forecast runs remain distinct from verified observations.
export function weather20(c,d,esc) {
 const runs=d.issues20||[],latest=runs.at(-1),previous=runs.at(-2);
 const clock=t=>Number.isFinite(t)?c.date(t):'Unknown';
 const span=x=>x?clock(x.start)+' – '+clock(x.end):'No saved run';
 const heading=x=>x?.inputs?.[0]?.[1];
 const sector=(x,style)=>{
  const angle=heading(x);if(!Number.isFinite(angle))return '';
  const delta=Math.max(0,Math.min(60,x.angle||30))*Math.PI/180;
  const a=67*Math.sin(delta),b=67*Math.cos(delta);
  return `<path d="M0 0 L${-a} ${-b} A67 67 0 0 1 ${a} ${-b} Z" transform="rotate(${angle})" ${style} stroke-width="2"/>`
 };
 const current=c.online&&d.pulse?.at<=c.now&&c.now-d.pulse.at<180&&d.pulse.wind_status==='current';
 const data=d.comparison20||{},pairs=data.pairs||[];
 const support=d.review19?.support||{},paths=d.review19?.paths20||{};
 const windows=current?d.pulse.windows||[]:[];
 const refs=['Original','Turn −10°','Turn +10°','Speed −10%','Speed +10%'];
 const show=x=>x?esc(x.source)+' · '+c.distance(x.km)+' · '+span(x):'Unavailable';
 const compass=`<svg viewBox="-90 -90 180 180" class="sectors20" role="img" aria-label="Modelled wind from sector, north up">
 <circle r="67" fill="var(--sub)" stroke="var(--hair)"/><circle r="34" stroke="var(--hair)" fill="none"/>
 <path d="M-67 0H67 M0 -67V67" stroke="var(--hair)"/>
 ${sector(previous,'stroke="currentColor" stroke-dasharray="4 4" fill="none"')}
 ${sector(latest,'stroke="var(--accent)" fill="var(--accent)" fill-opacity=".26"')}
 <circle r="4" fill="currentColor"/><text text-anchor="middle" y="-73" fill="currentColor" font-size="11">N</text></svg>`;
 const cards=windows.slice(0,8).map(w=>`<details><summary>${esc(w.source)} · ${c.distance(w.km)} · travel scenarios</summary>
 ${(paths[w.point]||[]).map((p,i)=>{
 const [n,why]=support[w.point]?.[i]||[];
 return `<p><b>${refs[i]}</b> · ${p.length?span({start:p[0],end:p[1]}):why==='forecast gap'?'Insufficient forecast':'No complete path'} · ${n??'—'} supported bins · ${esc(why)}</p>`
 }).join('')||'No stored inputs'}</details>`).join('');
 return `<section class="studio20"><div class="bar20"><h2>Wind through time</h2><small>Conditional · surface wind</small></div>
 <div class="wind20">${compass}<div><b>Wind from · archived sectors</b>
 <p>Solid · ${heading(latest)??'—'}° · ${span(latest)}</p>
 <p>Dashed · ${heading(previous)??'—'}° · ${span(previous)}</p>
 <small>Each sector assumes a release at its issue time. It shows neither smoke extent nor a fire boundary.</small></div></div>
 <div class="pair20"><div><small>Nearest aligned heat</small>${show(current&&d.brief18?.nearest)}</div><div><small>Earliest window</small>${show(current&&d.brief18?.earliest)}</div></div>
 ${cards}
 <details id="archive20"><summary>Issued forecast archive · ${runs.length}</summary><div class="log20">${runs.slice().reverse().map(r=>`<details><summary>${clock(r.at)} · ${esc(r.source)}</summary>Heat · ${clock(r.obs)} · ${c.distance(r.km)} · ${r.deg}°<br>Window · ${span(r)}<br>Model timestamp · ${clock(r.stamp)} · sector ±${r.angle}° · minimum ${r.minimum} km/h<br>Gaps · ${esc(r.gaps?.join(', ')||'None recorded')}<br>${(r.inputs||[]).map(([t,a,v])=>clock(t)+' · '+a+'° · '+v+' km/h').join('<br>')}</details>`).join('')||'No archived issues for this place'}</div></details>
 <details id="match20"><summary>Equal-duration comparisons · ${pairs.length} pairs</summary>
 <small>Same UTC time, baseline within 5 µg/m³ and samples in each third. An increase cannot establish its cause.</small>
 ${Object.entries(data.excluded||{}).map(([why,n])=>`<p>${esc(why)} · ${n}</p>`).join('')}
 <div class="log20">${pairs.map(([a,b,x,u,v,y,z])=>`<p>${Math.round((b-a)/60)} min · ${clock(a)} from ${u} · ${v?'rise':'no rise'}<br>Reference · ${clock(x)} from ${y} · ${z?'rise':'no rise'}</p>`).join('')||'Waiting for sufficient measured coverage'}</div></details></section>`
}
