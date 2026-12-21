// Offline north-up plot. Detail tiles load only after a deliberate user click.

export const rad=Math.PI/180, R=6371.0088, wrap=x=>((x+180)%360+360)%360-180;
export function plot(card, points, weather, tone) {
 const root=card.shadowRoot, box=root.querySelector('.map'), layer=box.querySelector('canvas');
 const alpha=(card.alpha10||[100,100,100,100]).map(n=>n/100);
 const {latitude:lat,longitude:lon}=card.d.location;
 const W=box.clientWidth,H=box.clientHeight;
 if(!W||!H)return;
 const scale=Math.min(devicePixelRatio,2);
 layer.width=W*scale;layer.height=H*scale;
 const c=layer.getContext('2d');c.scale(scale,scale);
 const radius=card.d.radius, polar=Math.abs(lat)+radius/110>84;
 const zoom=Math.min(17,Math.max(1,Math.floor(Math.log2(Math.min(W,H)*.39*2*Math.PI*R*Math.cos(lat*rad)/(256*radius)))+card.zoom));
 const world=256*2**zoom, ppm=polar?Math.min(W,H)*.39/radius*2**card.zoom:world/(2*Math.PI*R*Math.cos(lat*rad));
 const merc=y=>(1-Math.asinh(Math.tan(y*rad))/Math.PI)/2*world;
 const ox=W/2-card.dx,oy=H/2-card.dy;
 function pos(a,b){
  if(polar){
   const x=wrap(b-lon)*rad,s=Math.sin(a*rad),v=Math.cos(a*rad);
   const d=R*Math.acos(Math.min(1,Math.max(-1,Math.sin(lat*rad)*s+Math.cos(lat*rad)*v*Math.cos(x))));
   const bearing=Math.atan2(v*Math.sin(x),Math.cos(lat*rad)*s-Math.sin(lat*rad)*v*Math.cos(x));
   return [ox+Math.sin(bearing)*d*ppm,oy-Math.cos(bearing)*d*ppm];
  }
  return [ox+wrap(b-lon)/360*world,oy+merc(a)-merc(lat)];
 }
 const tiles=card.tiles&&!polar;
 if(tiles){
  const left=world*(lon+180)/360-ox, top=merc(lat)-oy;
  const pane=box.querySelector('.tiles');
  const z=card.image12?Math.min(9,zoom):zoom, size=256*2**(zoom-z);
  for(let i=Math.floor(left/size);i*size<left+W;i++)for(let j=Math.max(0,Math.floor(top/size));j*size<Math.min(world,top+H);j++){
   const img=new Image();
   img.style.cssText=`left:${Math.round(i*size-left)}px;top:${Math.round(j*size-top)}px;width:${size}px;height:${size}px`;
   img.referrerPolicy="strict-origin-when-cross-origin";
   img.onerror=()=>{if(pane.isConnected){card.tiles=false;card.image12=false;card.tileError=true;card.draw()}};
   img.src=card.image12?`https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Terra_CorrectedReflectance_TrueColor/default/${card.imageDate12}/GoogleMapsCompatible_Level9/${z}/${j}/${((i%2**z)+2**z)%2**z}.jpeg`:`https://tile.openstreetmap.org/${zoom}/${(i+2**zoom)%2**zoom}/${j}.png`;
   pane.append(img);
  }
 }else{
  // Reuse only static cartography. Incident, time and wind layers always redraw.
  const key=JSON.stringify([lat,lon,W,H,scale,ox,oy,world,polar,!!card.coast,card.paint]);
  if(card.base?.key===key)c.drawImage(card.base.canvas,0,0,W,H);
  else{
  const grad=c.createRadialGradient(ox,oy,0,ox,oy,Math.max(W,H)*.75);
  grad.addColorStop(0,card.paint[0]);grad.addColorStop(1,card.paint[1]);c.fillStyle=grad;c.fillRect(0,0,W,H);
  c.strokeStyle=card.paint[3];c.lineWidth=1;c.beginPath();
  for(let x=ox%44;x<W;x+=44){c.moveTo(x,0);c.lineTo(x,H)}
  for(let y=oy%44;y<H;y+=44){c.moveTo(0,y);c.lineTo(W,y)}
  c.stroke();
  if(!polar && card.coast){
   const extent=Math.min(180,Math.max(W+Math.abs(card.dx),H+Math.abs(card.dy))*360/world+6);
   c.beginPath();
   for(const [id,lines] of Object.entries(card.coast)){
    const [i,j]=id.split(',').map(Number);
    if(Math.abs(wrap(i*5+2.5-lon))>extent||Math.abs(j*5+2.5-lat)>extent)continue;
    for(const line of lines){
     let x=line[0],y=line[1],p=pos(y/1000,x/1000);
     c.moveTo(...p);
     for(let k=2;k<line.length;k+=2){
      x+=line[k];y+=line[k+1];
      const q=pos(y/1000,x/1000);
      if(Math.abs(p[0]-q[0])>world/2)c.moveTo(...q);else c.lineTo(...q);
      p=q;
     }
    }
   }
   c.lineJoin='round';
   for(const [width,color] of [[16,'#64b9b310'],[6,'#61cfbe24'],[1.4,card.paint[2]]]){
    c.lineWidth=width;c.strokeStyle=color;c.stroke();
   }
  }
  if(layer.width*layer.height<=5000000){
    const canvas=document.createElement('canvas');canvas.width=layer.width;canvas.height=layer.height;
    canvas.getContext('2d').drawImage(layer,0,0);card.base={key,canvas}
  }else card.base=null;
  }
 }
 // Sample the spherical destination at each bearing.
 function end(km,deg){
  const d=km/R,t=deg*rad,f=lat*rad;
  const y=Math.asin(Math.sin(f)*Math.cos(d)+Math.cos(f)*Math.sin(d)*Math.cos(t));
  return pos(y/rad,lon+Math.atan2(Math.sin(t)*Math.sin(d)*Math.cos(f),Math.cos(d)-Math.sin(f)*Math.sin(y))/rad);
 }
 if(card.corridor&&card.view==='map'&&weather?.wind_speed_10m>=(card.d.wind_min??5)){
  let count=0;
  for(const p of points){
   if((card.cursor||card.now)-p.t>21600||p.km>100||count>=12)continue;
   count++;
   const [x,y]=pos(p.lat,p.lon),axis=(weather.wind_direction_10m+90)*rad;
   const speed=weather.wind_speed_10m,gust=Math.max(0,(weather.wind_gusts_10m??speed)-speed);
   const next=card.wind11===-1?null:card.d.Weather.find(r=>r.t===weather.t+3600);
   const turn=next?Math.abs((next.wind_direction_10m-weather.wind_direction_10m+540)%360-180):0;
   const spread=Math.min(82,(card.d.angle??30)+Math.min(20,gust*.5)+turn*.2)*rad;
   const len=Math.min(255,Math.max(45,ppm*Math.min(45,speed)));
   const fade=c.createRadialGradient(x,y,0,x,y,len);
   fade.addColorStop(0,card.paint[6]);fade.addColorStop(1,'transparent');
   c.beginPath();c.moveTo(x,y);c.arc(x,y,len,axis-spread,axis+spread);c.closePath();
   c.save();c.globalAlpha*=card.opacity11/210;c.fillStyle=fade;c.fill();
   c.strokeStyle=card.paint[6];c.lineWidth=1;c.setLineDash([4,4]);c.stroke();
   c.beginPath();c.moveTo(x,y);c.lineTo(x+len*Math.cos(axis),y+len*Math.sin(axis));c.stroke();c.restore();
  }
 }
 if(card.view==='map'&&!card.cursor){
   if(card.density16){
    const cells=new Map();
    for(const [,season,x,y,n] of Object.values(card.d.archive16?.density||{})){
      if(card.density16>1&&season!==card.density16-2)continue;
      const key=x+','+y;cells.set(key,[x,y,n+(cells.get(key)?.[2]||0)])
    }
    c.save();c.fillStyle=card.paint[6];for(const [x,y,n] of cells.values()){
     c.globalAlpha=Math.min(.75,.22+Math.log2(n)*.08);c.beginPath();c.arc(...pos(y,x),Math.min(28,5+Math.log2(n)*3),0,2*Math.PI);c.fill()
    }c.restore()
   }
   for(const z of [...Object.values(card.d.studio?.zones||{}),card.sketch15].filter(Boolean)){
    const edit=z===card.sketch15;
    c.save();c.beginPath();
    for(const [x,y] of z.ring)c.lineTo(...pos(y,x));
    if(!edit)c.closePath();
    for(const ring of z.holes||[]){if(!ring.length)continue;c.moveTo(...pos(ring[0][1],ring[0][0]));for(const [x,y] of ring.slice(1))c.lineTo(...pos(y,x));c.closePath()}
    c.strokeStyle=z.limit?[card.paint[5],card.paint[6],getComputedStyle(layer).getPropertyValue("--primary-color")||card.paint[5],getComputedStyle(layer).color][z.tone||0]:card.paint[6];c.lineWidth=2;c.setLineDash(edit?[5,4]:z.limit?[]:[8,3]);c.stroke();
    c.fillStyle=c.strokeStyle;c.globalAlpha=.13;c.fill("evenodd");c.globalAlpha=1;
    if(edit)for(const [x,y] of z.ring){c.beginPath();c.arc(...pos(y,x),4,0,2*Math.PI);c.fill()}
    c.restore()
   }
 }
 if(!card.cursor)for(const m of Object.values(card.d.masks||{})){
  if(m.until<=card.now)continue;
  const [x,y]=pos(m.lat,m.lon);c.save();c.strokeStyle=card.paint[5];c.lineWidth=2;c.setLineDash([5,4]);c.beginPath();c.arc(x,y,m.km*ppm,0,Math.PI*2);c.stroke();c.restore()
 }
 if(card.pair){
  const base=c.getImageData(0,0,layer.width,layer.height);
  card.drawSplit=value=>{
   c.putImageData(base,0,0);
   const x=W*value/100;
   card.pair.forEach((frame,i)=>{
    c.save();c.beginPath();c.rect(i?x:0,0,i?W-x:x,H);c.clip();
    for(const shape of frame.shapes)for(const ring of shape.rings){
     c.beginPath();for(const [lon,lat] of ring)c.lineTo(...pos(lat,lon));c.closePath();
     c.strokeStyle=i?'#f28543':'#169ed1';c.fillStyle=i?'#f2854340':'#169ed140';c.lineWidth=2.5;c.fill();c.stroke()
    }
    c.restore()
   });
   c.fillStyle=card.paint[5];c.fillRect(x-1,0,2,H);
   c.fillStyle='#162b40';c.fillRect(x-26,H*.55-12,52,24);
   c.fillStyle='white';c.font='bold 12px system-ui';c.fillText('A  |  B',x-16,H*.55+4);
   c.fillStyle='#14ac96';c.beginPath();c.arc(ox,oy,6,0,Math.PI*2);c.fill()
  };
  card.drawSplit(card.wipe??50)
 }
 c.save();c.globalAlpha=alpha[1];
 if(!card.pair&&card.cursor&&card.frame&&card.showReports){
  for(const shape of card.frame.shapes)for(const ring of shape.rings){
   c.beginPath();for(const [x,y] of ring)c.lineTo(...pos(y,x));c.closePath();c.strokeStyle='#ed8146';c.setLineDash([5,3]);c.lineWidth=2;c.stroke();c.setLineDash([]);c.fillStyle='#ed814620';c.fill()
  }
 }
 if(card.view==='map'&&!card.cursor){
   if(card.density16){
    const cells=new Map();
    for(const [,season,x,y,n] of Object.values(card.d.archive16?.density||{})){
      if(card.density16>1&&season!==card.density16-2)continue;
      const key=x+','+y;cells.set(key,[x,y,n+(cells.get(key)?.[2]||0)])
    }
    c.save();c.fillStyle=card.paint[6];for(const [x,y,n] of cells.values()){
     c.globalAlpha=Math.min(.75,.22+Math.log2(n)*.08);c.beginPath();c.arc(...pos(y,x),Math.min(28,5+Math.log2(n)*3),0,2*Math.PI);c.fill()
    }c.restore()
   }
  const outline=(ring,ink,fill)=>{
   if(ring.length<3)return;
   c.beginPath();
   for(const [b,a] of ring)c.lineTo(...pos(a,b));
   c.closePath();c.fillStyle=fill;c.fill();c.strokeStyle=ink;c.lineWidth=ink==='#d04a24'?3.6:1.8;c.stroke()
  };
  c.globalAlpha=alpha[2];
  if(card.showSmoke&&card.usable('NOAA')){
   for(const p of card.plumes)outline(p.ring,'#d0a4ff88','#ad84ff35')
  }
  c.globalAlpha=alpha[1];
  if(card.showReports)for(const e of card.d.unlinked||[])if(card.usable(e.feed))for(const ring of e.rings)outline(ring,'#d89739','#f0ac3f21');
  if(card.showReports)for(const r of card.d.reports||[]){
   if(r.missing||r.out||r.expires&&r.expires<=card.now||!card.usable(r.agency))continue;
   if(r.expires&&card.now>=r.expires)continue;
   for(const ring of (!r.boundary||card.usable(r.boundary))?r.rings||[]:[])outline(ring,card.highlight===r.id?'#d04a24':'#ff7478',card.highlight===r.id?'#ff784655':'#ff374631');
   const [a,b]=pos(r.point[1],r.point[0]);
   if(a<0||b<0||a>W||b>H)continue;
   const el=document.createElement('button');el.className='agencyPin';el.style.opacity=alpha[1];
   el.style.left=a+'px';el.style.top=b+'px';el.title=r.name+' · '+r.status;
   if(card.highlight===r.id)el.classList.add('selectedReport');
   el.textContent='◆';el.setAttribute('aria-label',el.title);
   el.onclick=()=>{card.caseId=r.id;card.view='incidents';card.draw();card.shadowRoot.querySelectorAll('.incident')[card.d.reports.indexOf(r)]?.scrollIntoView({block:'nearest'})};
   box.querySelector('.surface').append(el)
  }
 }
 c.restore();
 if(card.view==='map'&&!card.cursor){
   if(card.density16){
    const cells=new Map();
    for(const [,season,x,y,n] of Object.values(card.d.archive16?.density||{})){
      if(card.density16>1&&season!==card.density16-2)continue;
      const key=x+','+y;cells.set(key,[x,y,n+(cells.get(key)?.[2]||0)])
    }
    c.save();c.fillStyle=card.paint[6];for(const [x,y,n] of cells.values()){
     c.globalAlpha=Math.min(.75,.22+Math.log2(n)*.08);c.beginPath();c.arc(...pos(y,x),Math.min(28,5+Math.log2(n)*3),0,2*Math.PI);c.fill()
    }c.restore()
   }
  c.save();
  const colors=[card.paint[5],card.paint[2],card.paint[3]];
  for(const [i,z] of (card.d.zones||[]).entries()){
   if(!card.zonesOn[i])continue;
   c.beginPath();
   for(let a=0;a<=360;a+=2)c.lineTo(...end(z.limit,a));
   c.closePath();c.strokeStyle=colors[i];c.lineWidth=2;c.setLineDash(i===0?[]:[3+i*3,5]);c.stroke();
   if(i){c.moveTo(...end(card.d.zones[i-1].limit,0));for(let a=0;a<=360;a+=2)c.lineTo(...end(card.d.zones[i-1].limit,a));c.closePath()}
   c.fillStyle=colors[i];c.globalAlpha=.09;c.fill("evenodd");c.globalAlpha=1
  }
  c.setLineDash([]);
  if(card.goes&&card.usable('INPE'))for(const p of card.d.inpe?.points||[]){
   const [x,y]=pos(p.lat,p.lon);c.fillStyle='#ab65d8';c.fillRect(x-3,y-3,6,6);c.strokeStyle=card.paint[5];c.strokeRect(x-3,y-3,6,6)
  }
  if(card.otherPlaces)for(const e of card.all){
   if(e.entity_id===card.idPlace)continue;
   const d=e.attributes.fwg,[x,y]=pos(d.location.latitude,d.location.longitude);
   if(x<0||x>W||y<0||y>H)continue;
   c.font='bold 12px system-ui';c.fillStyle=card.paint[0];c.fillRect(x+6,y-13,c.measureText(d.name).width+8,19);
   c.fillStyle=card.paint[5];c.fillText(d.name,x+10,y);c.beginPath();c.arc(x,y,5,0,2*Math.PI);c.fill()
  }
  c.restore()
 }
 if(card.rings){
  for(const part of [.5,1]){
   c.beginPath();
   for(let t=0;t<=360;t+=2)c.lineTo(...end(radius*part,t));
   c.strokeStyle=tiles?'#006768':card.paint[2];c.lineWidth=1.2;c.setLineDash(part===1?[5,4]:[2,5]);c.stroke();c.setLineDash([]);
   if(part===1){c.fillStyle='#4fe6bd0a';c.fill()}
  }
 }
 c.save();c.globalAlpha=alpha[3];
 if(card.wind&&weather&&weather.wind_speed_10m>=1){
  box.querySelector('.windwave')?.remove();
  if(!card.settings.still&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
   box.querySelector('.drift7')?.remove();
   if(card.settings.particles7!==false){
    const trail=document.createElement('div');trail.className='drift7';trail.setAttribute('aria-hidden','true');
    const theta=(weather.wind_direction_10m+90)*rad,dx=90*Math.cos(theta),dy=90*Math.sin(theta);
    trail.style.cssText=`--x7:${dx}px;--y7:${dy}px;--angle7:${weather.wind_direction_10m+90}deg;--rate7:${Math.max(.9,5/(1+weather.wind_speed_10m/8))}s`;
    for(let j=0;j<64;j++){
     const dash=document.createElement('i');
     dash.style.cssText=`left:${j*31.3%120-10}%;top:${j*53.8%120-10}%;animation-delay:-${j*.317}s`;
     trail.append(dash)
    }
    box.querySelector('.surface').append(trail)
   }
   const el=document.createElement('div');el.className='windwave';el.setAttribute('aria-hidden','true');
   el.style.cssText=`left:${ox}px;top:${oy}px;transform:rotate(${weather.wind_direction_10m+90}deg);--pace:${Math.max(.7,5/(1+weather.wind_speed_10m/8))}s`;
   el.innerHTML='<i></i><i></i><i></i>';box.querySelector('.surface').append(el)
  }
  c.save();c.translate(ox,oy);c.rotate(weather.wind_direction_10m*rad);
  const len=Math.min(110,radius*ppm*.83);
  c.strokeStyle=tiles?'#1066a3':card.paint[5];c.lineWidth=2;c.beginPath();
  c.moveTo(0,0);c.lineTo(0,len);c.moveTo(-6,len-9);c.lineTo(0,len);c.lineTo(6,len-9);c.stroke();c.restore();
 }
 c.restore();box.querySelectorAll('.windwave,.drift7').forEach(el=>el.style.opacity=alpha[3]);
 function circle(r,color){
  c.fillStyle=color;c.beginPath();c.arc(ox,oy,r,0,Math.PI*2);c.fill();
 }
 circle(17,'#5dfcce28');circle(9,'#0d2435');circle(7,'white');circle(5,'#1ad1ac');
 const bins=[];
 for(const item of card.heat?points:[]){
  let [x,y]=pos(item.lat,item.lon);
  const separation=Math.hypot(x-ox,y-oy);
  if(separation<29){
   const a=item.deg*rad;
   const px=ox+29*Math.sin(a),py=oy-29*Math.cos(a);
   c.beginPath();c.moveTo(x,y);c.lineTo(px,py);c.strokeStyle=tone(item);c.lineWidth=1;c.stroke();
   x=px;y=py;
  }
  if(x<0||x>W||y<0||y>H)continue;
  if(item.id===card.chosen){bins.unshift({x,y,item,n:1});continue}
  let bin=bins.find(b=>b.item.id!==card.chosen&&Math.hypot(b.x-x,b.y-y)<(W<500?39:34));
  if(bin){
    const cx=bin.x+(x-bin.x)/(bin.n+1),cy=bin.y+(y-bin.y)/(bin.n+1);
    if(Math.hypot(cx-ox,cy-oy)>29){bin.x=cx;bin.y=cy}
    bin.n++;bin.sources.add(item.source);if(item.t>bin.item.t)bin.item=item;
  }else bins.push({x,y,item,n:1,sources:new Set([item.source])});
 }
 for(const b of bins){
  const m=document.createElement('button'), p=b.item,chosen=p.id===card.chosen;
  m.dataset.level=tone(p)==='#ff6946'?'high':tone(p)==='#ffda72'?'low':'nominal';m.className='pin'+(chosen?' chosen':'');
  m.style.cssText=`left:${b.x}px;top:${b.y}px;--heat:${tone(p)}`;
  m.style.opacity=chosen?1:alpha[0];
  m.title=`${b.n} × ${b.sources?[...b.sources].join(' + '):p.source} · ${card.distance(p.km)} · ${card.date(p.t)}`;
  m.setAttribute("aria-label",m.title);
  m.textContent=b.n>1?b.n:'';
  if(b.n>1)m.style.setProperty('min-width',Math.min(48,26+4*Math.ceil(Math.log10(b.n)))+'px');
  m.onclick=()=>{card.chosen=p.id;card.zoom=Math.min(10,card.zoom+(b.n>1?2:1));card.center=p;card.draw()};
  box.querySelector('.surface').append(m);
 }
 if(card.measure&&card.view==='map'){
  const xy=card.line.map(pt=>pos(...pt));
  c.strokeStyle=card.paint[5];c.lineWidth=2;c.setLineDash([6,3]);c.beginPath();
  xy.forEach(([x,y])=>c.lineTo(x,y));c.stroke();c.setLineDash([]);
  for(const [x,y] of xy){c.beginPath();c.arc(x,y,5,0,Math.PI*2);c.fillStyle=card.paint[5];c.fill()}
  layer.style.cursor='crosshair'
 }
 card.project=pos;
 card.scale=ppm;
 if(card.center){
  const [x,y]=pos(card.center.lat,card.center.lon);
  card.center=null;card.dx+=x-W/2;card.dy+=y-H/2;
  box.querySelectorAll('.pin,.agencyPin,.tiles img').forEach(el=>el.remove());
  return plot(card,points,weather,tone);
 }
 box.classList.toggle('drawing15',!!card.sketch15&&card.view==='map'&&!card.cursor);
 let start;
 box.onpointerdown=e=>{
  if(e.target!==layer||e.button!==0)return;
  if((card.measure||card.sketch15)&&card.view==='map'){
   const rect=layer.getBoundingClientRect(),x=e.clientX-rect.left-ox,y=e.clientY-rect.top-oy;
   let a,b;
   if(polar){
    const d=Math.hypot(x,y)/ppm/R,h=Math.atan2(x,-y),l=lat*rad;
    a=Math.asin(Math.sin(l)*Math.cos(d)+Math.cos(l)*Math.sin(d)*Math.cos(h))/rad;
    b=wrap(lon+Math.atan2(Math.sin(h)*Math.sin(d)*Math.cos(l),Math.cos(d)-Math.sin(l)*Math.sin(a*rad))/rad)
   }else{a=Math.atan(Math.sinh(Math.PI*(1-2*(merc(lat)+y)/world)))/rad;b=wrap(lon+360*x/world)}
   if(card.sketch15){const s=card.sketch15,r=s.hole==null?s.ring:s.holes[s.hole];if(s.vertex!=null){r[s.vertex]=[b,a];s.vertex=null}else if(r.length<64)r.push([b,a]);card.draw();return}
   if(card.line.length===2)card.line=[];
   card.line.push([a,b]);card.message='Select the end point.';
   if(card.line.length===2){
    const [u,v]=card.line[0],h=Math.sin((a-u)*rad/2)**2+Math.cos(u*rad)*Math.cos(a*rad)*Math.sin((b-v)*rad/2)**2;
    const bearing=(Math.atan2(Math.sin((b-v)*rad)*Math.cos(a*rad),Math.cos(u*rad)*Math.sin(a*rad)-Math.sin(u*rad)*Math.cos(a*rad)*Math.cos((b-v)*rad))/rad+360)%360;
    card.message='Straight-line distance · '+card.distance(card.radius11=2*R*Math.asin(Math.sqrt(Math.min(1,h))))+' · '+Math.round(bearing)%360+'°'
   }
   card.draw();return
  }
  box.setPointerCapture(e.pointerId);start=[e.clientX,e.clientY];
 };
 box.onpointermove=e=>{
  if(!start)return;
  const dx=e.clientX-start[0],dy=e.clientY-start[1];
  box.querySelector('.surface').style.transform=`translate(${dx}px,${dy}px)`;
 };
 box.onpointerup=e=>{
  if(!start)return;
  card.dx=Math.max(-W*4,Math.min(W*4,card.dx+start[0]-e.clientX));
  card.dy=Math.max(-H*4,Math.min(H*4,card.dy+start[1]-e.clientY));
  start=null;card.draw();
 };
 box.onpointercancel=()=>{start=null;card.draw()};
}
