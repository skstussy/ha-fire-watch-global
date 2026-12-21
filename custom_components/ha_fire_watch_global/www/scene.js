export const style20=`
.theme12{--tint20:color-mix(in srgb,var(--accent) 8%,var(--card-background-color,var(--sub)));--edge20:color-mix(in srgb,var(--ink) 15%,transparent)}
.theme12>.brief18{background:linear-gradient(110deg,var(--tint20),transparent);min-height:104px;border-radius:var(--ha-card-border-radius,18px);padding:clamp(16px,2.2cqw,30px)}
.theme12>.brief18:before{display:none}
.brief18 .actions20{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.theme12 .brief18 [data-route18]{background:var(--sub);color:var(--ink);border:1px solid var(--edge20)}
@container(max-width:680px){.brief18 .actions20{display:grid;grid-template-columns:1fr 1fr;width:100%}.theme12 .brief18 button{min-width:0;font-size:12px;padding-inline:6px;white-space:normal}}
.ridge20{mask-image:linear-gradient(90deg,transparent,#000 45%);position:absolute;inset:0 0 0 auto;height:100%;width:64%;z-index:-1;color:var(--accent);opacity:.28;pointer-events:none}
.theme12 .brief18 h2{line-height:1.05;letter-spacing:-.04em;font-size:clamp(24px,3cqw,38px)}
.theme12 .brief18 button,.studio20 button[aria-pressed=true],.theme12 #open20{background:var(--ink);color:var(--card-background-color,var(--ha-card-background,#fff));border-color:var(--ink);font-weight:650}
.theme12 .signal19{border-radius:var(--ha-card-border-radius,18px);background:transparent;gap:0}
.theme12 .signal19>div{background:transparent;padding:16px;border-inline-end:1px solid var(--hair)}
.theme12 .signal19>div:last-child{border:0}
.signal19 small:before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--accent);margin:0 7px 1px 0}
.theme12 .map{border-radius:var(--ha-card-border-radius,14px);isolation:isolate}
.theme12 .body>section{min-width:0}
.studio20,.dock20{color:var(--ink);margin:0 16px 14px;min-width:0;overflow-wrap:anywhere}
.studio20{border:1px solid var(--edge20);padding:clamp(12px,2cqw,22px);border-radius:var(--ha-card-border-radius,16px);background:linear-gradient(147deg,var(--tint20),transparent 65%);line-height:1.45}
.studio20 h2{font-size:clamp(19px,2cqw,26px);margin:0;letter-spacing:-.03em}
.studio20 h3{font-size:17px;line-height:1.3;margin:14px 0}
.studio20 details{margin-block:10px;border-top:1px solid var(--edge20);padding-block-start:10px}
.studio20 summary{cursor:pointer;font-weight:600;padding:8px 0}
.studio20 small,.dock20 small{display:block;color:inherit;font-size:12px;line-height:1.5}
.bar20,.dock20{display:flex;align-items:center;flex-wrap:wrap;gap:8px;justify-content:space-between}
.dock20{padding:6px 0}.dock20 strong{font-variant-numeric:tabular-nums}
.dock20 button,.studio20 button,.studio20 input{max-width:100%;min-height:40px;white-space:normal;overflow-wrap:anywhere}
.studio20 input[type=range]{width:100%;accent-color:var(--accent)}
.split20,.wind20,.pair20{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:16px;margin-block:14px}
.wind20{grid-template-columns:minmax(100px,180px) 1fr;align-items:center}
.sectors20{width:100%;max-height:180px}
.pair20>div,.selected20{border-radius:12px;background:var(--sub);padding:14px}
.pair20 small,.selected20>small{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.09em;margin-bottom:8px}
.log20{overflow:auto;max-height:405px;scrollbar-width:thin;overscroll-behavior:contain}
.log20>button,.selected20>button,.log20 details button{display:block;text-align:start;width:100%;padding:10px;margin-bottom:5px}
.lane20{display:grid;grid-template-columns:78px minmax(0,1fr);font-size:12px;align-items:center;margin:4px 0}
.lane20>div{position:relative;background:var(--sub);height:24px;border-radius:4px}
.lane20 i,.lane20 b{position:absolute;width:3px;top:5px;bottom:5px;background:var(--accent);border-radius:3px}
.lane20 b{background:var(--ink);top:-3px;bottom:-3px;width:2px}
.lane20 em{margin-left:8px;line-height:24px}
.values20{display:grid;grid-template-columns:1.3fr repeat(3,1fr);gap:6px;padding:10px 0;border-bottom:1px solid var(--hair);font-size:13px;font-variant-numeric:tabular-nums}
.theme12 :focus-visible{outline:3px solid var(--accent);outline-offset:2px}
@container(min-width:900px){.theme12.view-map:not(.theatre10):not(.folded):not(.comparing):not(.scope-wide) .body{grid-template-columns:minmax(0,1fr) minmax(270px,var(--pane20,31%))}}
@container(max-width:680px){.theme12 .signal19>div{padding:12px}.ridge20{width:90%;opacity:.14}.studio20,.dock20{margin-inline:8px}.split20,.pair20,.wind20{grid-template-columns:1fr}.split20>.log20{max-height:165px}.studio20 button,.dock20 button{min-height:44px}.resize20{display:none}.theme12 .brief18 h2{font-size:25px}.dock20 small{font-size:11px}.fold20{display:block!important;width:100%}.theme12 .body.hide20 aside{display:none!important}}
.fold20{display:none}
@media(prefers-reduced-motion:reduce){.theme12 *{animation:none!important;transition:none!important}}
`;

export function decorate20(c,root,wide){
 const heading=root.querySelector('.brief18');
 const dock=root.getElementById('open20')?.parentElement;
 if(heading&&dock&&!c.open20){
   const action=heading.querySelector('[data-route18]'),group=document.createElement('div');
   group.className='actions20';
   if(action){group.append(action,root.getElementById('open20'));heading.append(group);dock.remove()}
 }
 if(heading){
  const contours=Array.from({length:22},(_,i)=>`<path d="M0 ${142-i*3} C110 ${60+i},150 ${158-i*2},265 ${75-i*2} S405 ${112-i*3},530 ${32-i*2} S690 ${80-i*4},780 ${5-i*3}"/>`).join('');
  heading.insertAdjacentHTML('afterbegin',`<svg class="ridge20" aria-hidden="true" viewBox="0 0 760 150" preserveAspectRatio="none" fill="none" stroke="currentColor" stroke-width="1.25">${contours}</svg>`)
 }
 const scene=root.querySelector('.body');
 if(c.view!=='map'||!scene||wide||c.theatre10)return;
 if(c.open20){scene.before(root.getElementById('desk20'))}
 else if(dock&&scene.querySelector('aside'))scene.querySelector('aside').prepend(dock);
 const host=root.querySelector('ha-card');
 const apply=()=>host.style.setProperty('--pane20',(c.panel20||31)+'%');
 apply();
 scene.insertAdjacentHTML('afterend',`<div class="dock20"><label class="resize20">Detail width <input type="range" min="26" max="50" id="width20" value="${c.panel20||31}"></label><button class="fold20" id="fold20"></button></div>`);
 const range=root.getElementById('width20');
 range.oninput=()=>{c.panel20=+range.value;apply()};
 range.onchange=()=>c.draw();
 const btn=root.getElementById('fold20');
 scene.querySelector('.scene')?.after(btn);
 const fold=()=>{scene.classList.toggle('hide20',!!c.fold20);btn.textContent=c.fold20?'Show evidence ↑':'Hide evidence ↓';btn.setAttribute('aria-expanded',String(!c.fold20))};
 btn.onclick=()=>{c.fold20=!c.fold20;fold();if(!c.fold20)scene.querySelector('aside')?.scrollIntoView({block:'nearest'})};fold()
}
