// EPSG:4326 for the public GWIS WMS. Only opted-in worldwide requests leave the browser.
const endpoint='https://maps.effis.emergency.copernicus.eu/gwis?SERVICE=WMS&VERSION=1.1.1&';
export function atlas(card,borders){
 const root=card.shadowRoot,canvas=root.querySelector('.earth');
 if(!canvas)return;
 const d=card.d,W=canvas.clientWidth,H=canvas.clientHeight;
 if(!W||!H)return;
 canvas.width=W*2;canvas.height=H*2;
 const c=canvas.getContext("2d");c.scale(2,2);
 const x=d.location.longitude,y=d.location.latitude,mode=card.scope;
 let lon=x,lat=y,span=25,high=16;
 const around=(v,center)=>center+((v-center+540)%360)-180;
 if(mode==='world'){lon=lat=0;span=360;high=180}
 if(mode==='country'){
  const lines=borders[d.country]||[];
  if(lines.length){
   const xs=[],ys=[];
   for(const line of lines)for(let i=0;i<line.length;i+=2){xs.push(around(line[i],x));ys.push(line[i+1])}
   const extent=a=>[Math.min(...a),Math.max(...a)];
   const [left,right]=extent(xs),[bottom,top]=extent(ys);
   lon=(left+right)/2;lat=(bottom+top)/2;span=(right-left)*1.15;high=(top-bottom)*1.15;
  }else{span=65;high=42}
 }
 const s=Math.min(W/span,H/high),proj=(a,b)=>[W/2+(around(b,lon)-lon)*s,H/2+(lat-a)*s];
 const shade=c.createLinearGradient(0,0,W,H);shade.addColorStop(0,card.paint[0]);shade.addColorStop(1,card.paint[1]);
 c.fillStyle=shade;c.fillRect(0,0,W,H);
 c.save();c.beginPath();c.rect(W/2-180*s,H/2+(lat-90)*s,360*s,180*s);c.clip();
 c.lineWidth=.7;c.strokeStyle=card.paint[3];c.beginPath();
 for(let i=-180;i<=180;i+=mode==='world'?30:5){
  const [a,b]=proj(i,i);c.moveTo(a,0);c.lineTo(a,H);c.moveTo(0,b);c.lineTo(W,b)
 }
 c.stroke();
 for(const [key,lines] of Object.entries(borders)){
  c.fillStyle=key===d.country?card.paint[2]:card.paint[4];
  c.strokeStyle=card.paint[2];
  for(const line of lines){
   c.beginPath();
   let last,gap=false;
   for(let i=0;i<line.length;i+=2){
    let [a,b]=proj(line[i+1],line[i]);
    if(last!=null&&Math.abs(a-last)>180*s){gap=true;c.moveTo(a,b)}else c.lineTo(a,b);
    last=a;
   }
   if(!gap)c.fill();c.stroke()
  }
 }
 const fwi=mode==='world'&&card.fwi&&!card.h.demo;
 if(fwi){
  const day=new Date((card.now+card.days*86400)*1000).toISOString().slice(0,10);
  const msg=root.querySelector('.fwiState');
  msg.textContent='Loading GWIS · '+day;
  if(!card.forecastImage||card.forecastImage.day!==day){
   const img=new Image();
   img.day=day;card.forecastImage=img;img.referrerPolicy="no-referrer";
   img.onload=()=>{if(card.isConnected&&card.fwi)atlas(card,borders)};
   img.onerror=()=>{img.failed=true;if(card.isConnected&&card.fwi)atlas(card,borders)};
   img.src=endpoint+'REQUEST=GetMap&LAYERS=ecmwf.fwi&STYLES=&FORMAT=image/png&TRANSPARENT=true&SRS=EPSG:4326&BBOX=-180,-90,180,90&WIDTH=1024&HEIGHT=512&TIME='+day;
  }
  const img=card.forecastImage;
  if(img.failed)msg.textContent='GWIS unavailable · '+day;
  else if(img.complete&&img.naturalWidth){
   c.globalAlpha=.84;c.drawImage(img,W/2-180*s,H/2-90*s,360*s,180*s);c.globalAlpha=1;
   msg.textContent='GWIS · ECMWF fire weather forecast · '+day+' UTC';
  }
 }
 const cells=new Map();
 let feeds=0;
 for(const entry of Object.values(d.world||{})){
  const a=entry.meta;
  if(card.h.connected===false||a.error||!a.at||card.now<a.at||card.now-a.at>Math.min(10800,a.interval+1800)||card.now-a.stamp>10800)continue;
  feeds++;
  for(const [lat,lon,n] of entry.cells){
   const k=lat+','+lon;
   cells.set(k,(cells.get(k)||0)+n)
  }
 }
 const markers=[];
 if(card.heat){
  for(const [k,n] of cells){
   const [a,b]=k.split(',').map(Number),[u,v]=proj(a,b);
   const size=Math.min(11,1.6+Math.log2(n)*.8);
   c.beginPath();c.arc(u,v,size,0,Math.PI*2);c.fillStyle=n>=50?'#ff6338cf':n>=10?'#ffad44bd':'#ffd67891';c.fill();
   markers.push({u,v,a,b,n});
  }
 }
 const [px,py]=proj(y,x);
 c.fillStyle='#16dec0';c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(px,py,5,0,Math.PI*2);c.fill();c.stroke();c.restore();
 const label=root.querySelector('.atlasStatus');
 label.textContent=d.world_enabled?feeds+'/3 current feeds · 2° cells · 24 h snapshot · select a dot':'World heat downloads off · enable in integration settings';
 canvas.onclick=e=>{
  const m=markers.reduce((best,z)=>{const dist=Math.hypot(z.u-e.offsetX,z.v-e.offsetY);return dist<best.dist?{...z,dist}:best},{dist:14});
  if(m.n)label.textContent=m.n+' satellite observations · cell centre '+m.a+'°, '+m.b+'° · unconfirmed';
 };
}

export const legendUrl=endpoint+'request=GetLegendGraphic&layer=ecmwf.fwi&format=image/png&STYLE=default';
