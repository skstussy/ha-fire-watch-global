const now=Math.floor(Date.now()/1000), base=Math.floor(now/3600)*3600;
const names=['NOAA-20','NOAA-21','MODIS','Weather','Air'];
function demo(name,lat,lon,zone){
 const health=Object.fromEntries(names.map(k=>[k,{at:now-440,stamp:now-900,interval:3600,due:now+3160,error:''}]));
 const points=Array.from({length:84},(_,i)=>{
  const t=now-Math.round(3600*(1.1+i*.83+.28*Math.sin(i)));
  let deg=(i*137+320)%360,km=14+(i*17)%44;
  if(i%4===2){deg=43+i*.5;km=40+i%4}
  if(i===0)km=8.7;
  return {id:String(i),t,source:names[i%3],sat:i%3===2?'A':'',km,deg,lat:lat+km*Math.cos(deg*rad)/111,lon:lon+km*Math.sin(deg*rad)/(111*Math.cos(lat*rad)),frp:12.8+i*3,conf:['high','nominal','63%','low','high','88%'][i%6]};
 });
 const Air=[11,13,16,16,21,28,24,17,14,9,12,8].map((pm2_5,i)=>({t:base+3600*i,pm2_5}));
 const Weather=[{t:base,temperature_2m:27,wind_direction_10m:318,wind_speed_10m:22,wind_gusts_10m:39,relative_humidity_2m:32,precipitation:0}];
 const fwg={name,location:{latitude:lat,longitude:lon},radius:65,points,zone,health,Weather,Air,alarms:[],delivery:'Off',region:name==='Harbour Ridge'?'Australia_NewZealand':'USA_contiguous_and_Hawaii',updated:now-440,models:true};
 return {entity_id:'sensor.'+name.split(' ')[0].toLowerCase(),state:'28',attributes:{fwg}};
}
const card=document.querySelector('fire-watch-global');
card.setConfig({type:'custom:fire-watch-global'});
card.hass={language:'en-GB',demo:true,connected:true,states:{'sensor.harbour':demo('Harbour Ridge',-33.72,150.90,'Australia/Sydney'),'sensor.pine':demo('Pine Valley',37.7,-122.25,'America/Los_Angeles')}};
