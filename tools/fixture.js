const now=Math.floor(Date.now()/1000), base=Math.floor(now/3600)*3600;
const names=['NOAA-20','NOAA-21','MODIS','Weather','Air'];
function demo(name,lat,lon,zone){
 const health=Object.fromEntries(names.map(k=>[k,{at:now-440,stamp:now-900,interval:3600,due:now+3160,error:''}]));
 const points=Array.from({length:183},(_,i)=>{
  const t=now-Math.round(3600*(1.1+i*.83+.28*Math.sin(i)));
  let deg=(i*137+320)%360,km=14+(i*17)%44;
  if(i%4===2){deg=43+i*.5;km=40+i%4}
  if(i===0)km=8.7;if(i===1){deg=330;km=12.4}
  return {id:String(i),t,source:names[i%3],sat:i%3===2?'A':i%3===1?'N21':'N20',km,deg,lat:lat+km*Math.cos(deg*rad)/111,lon:lon+km*Math.sin(deg*rad)/(111*Math.cos(lat*rad)),frp:12.8+i*3,conf:['high','nominal','63%','low','high','88%'][i%6]};
 });
 const Air=[11,13,16,16,21,28,24,17,14,9,12,8,8,12,15,19,22,23,26,20,14,11,9,7].map((pm2_5,i)=>({t:base+3600*i,pm2_5}));
 const Weather=[{t:base,temperature_2m:27,wind_direction_10m:318,wind_speed_10m:22,wind_gusts_10m:39,relative_humidity_2m:32,precipitation:0}];
 Weather.push(...Array.from({length:47},(_,i)=>({...Weather[0],t:base+(i+1)*3600,wind_speed_10m:Math.round(18+8*Math.sin(i*.45)+4*Math.cos(i*.73)),wind_direction_10m:(318+i*9)%360})));
 Air.push(...Air.map(s=>({t:s.t+86400,pm2_5:s.pm2_5+4})));
 const outlook=Array.from({length:48},(_,i)=>({t:base+3600*i,pm:Air[i].pm2_5,wind:Weather[i].wind_direction_10m,speed:Weather[i].wind_speed_10m,aligned:i<3||i>=17&&i<20||i>=33&&i<39}));
 const archive=Array.from({length:165},(_,i)=>({...Weather[0],wind_direction_10m:(318+i*16)%360,t:base-i*3600,pm:Air[i%12].pm2_5}));
 const world={};
 names.slice(0,3).forEach((key,i)=>{world[key]={meta:health[key],cells:[[23,-101,10+i],[42,-120,15],[63,110,9],[-25,25,6],[30,81,6],[-34,151,23],[41,24,11],[-15,-58,4]]}});
 points.forEach((p,i)=>{p.group=i%4===2?'harbour1':(i===0||i===7?'coast17':'g'+i);if(i===7){Object.assign(p,{lat:points[0].lat+.009,lon:points[0].lon,km:9.5,deg:324})}});
 const fwg={history_health:archive.map((r,i)=>({hour:r.t/3600,feeds:i>=78&&i<=85?1:3})),outlook,archive,world,world_enabled:true,country:name==='Harbour Ridge'?'AU':'US',name,location:{latitude:lat,longitude:lon},radius:65,points,zone,health,Weather,Air,alarms:[],indoor:'sensor.room',delivery:'Off',region:name==='Harbour Ridge'?'Australia_NewZealand':'USA_contiguous_and_Hawaii',updated:now-440,models:true};
 const point=[lon-.18,lat+.12];
 const agency=name==='Harbour Ridge'?'NSW':'US';
 health[agency]={...health.MODIS};health.Route={...health.MODIS};
 Object.assign(fwg,{profile:{phones:0,quiet:[22,7],escalate:false,agency:false},authorities:true,retention:7,baselines:[agency],reports:[{name:'Example ridge',id:'Demo 17',agency,point,km:21.4,deg:310,edge:17.4,history:[[now-18000,'Reported','Advice'],[now-2120,'Under control','Example only']],prior:'Reported',status:'Under control',level:'Example only',matches:['coast17'],match_until:{coast17:now+20000},date:now-2120,seen:now-1100,rings:[[[lon-.28,lat+.16],[lon-.18,lat+.2],[lon-.12,lat+.11],[lon-.23,lat+.08]]]}],
 room:[{key:'indoor',value:7.2,t:now-160,entity:'sensor.room',unit:'µg/m³'}],
 indoor_log:Array.from({length:72},(_,i)=>[now-(71-i)*900,Math.round(80+22*Math.sin(i/4)+8*Math.cos(i/2))/10]),
 days:[],summary:{days:Array.from({length:30},(_,i)=>({day:Math.floor(now/86400)-29+i,count:Math.floor(10+6*Math.cos(i*.7)+i*.3),partial:i===15})),repeat:{}},
 route:{agree:2,readings:[[base,23,320],[base,12,272],[base,22,318]]},
 windows:[{start:base,end:base+3*3600},{start:base+17*3600,end:base+20*3600}],
 journal:[{t:now-1500,kind:'Example agency update',status:'Simulation'}]});
 fwg.zones=[{name:'Inner',limit:5},{name:'Middle',limit:20},{name:'Outer',limit:65}];fwg.zone_counts=[0,1,0];fwg.labels={};
 fwg.analysis={covered:true,end:base,rows:names.slice(0,3).map((name,i)=>({name,previous:{peak:13+i*2,count:1+i,passes:2},recent:{peak:15+i,count:4-i,passes:3}}))};
 fwg.candidates=['0'];fwg.coincidence={eligible:8,paired:6,rises:2};fwg.trends={indoor:{n:4,delta:1.3},outdoor:{n:4,delta:2.7}};Air[0].dust=4;Air[0].aerosol_optical_depth=.124;
 fwg.threshold=35;fwg.duration={above:2700,covered:68400,threshold:35};
 fwg.arrivals=[{t:base+3600,count:3}];fwg.station_enabled=true;fwg.station={speed:18,from:320,at:now-80};
 fwg.verification={n:62,mae:3.7,latest:{t:base,saved:base-86400,sample:now-120,value:9.6,pm:12.2}};
 fwg.measurements=Object.fromEntries(['indoor','outdoor'].map((k,i)=>[k,Array.from({length:96},(_,j)=>[now-120-(95-j)*900,Math.round(7+i*3+35*Math.exp(-((j-68)**2)/6))])]));
 fwg.calendar={span:365,week:113,median:78,weeks:8,days:Array.from({length:365},(_,i)=>({day:Math.floor(now/86400)-364+i,count:Math.round(3+16*Math.abs(Math.cos(i*.63))+(i%13===0?22:0)),hours:i===364?new Date(now*1000).getUTCHours()+1:i%11?24:15,partial:i%11===0||i===364}))};
 for(const r of fwg.calendar.days.slice(-7))r.count=points.filter(p=>Math.floor(p.t/86400)===r.day).length;
 fwg.comparison={indoor:{peak:42,seconds:1200,limit:35,covered:82800},outdoor:{peak:45,seconds:1800,limit:35,covered:83700},pairs:[{t:now-21500,lag:900}]};
 fwg.control={paired:15,rises:2};fwg.decisions=[{t:now-2700,event:'Demo 17 · Middle',result:'Quiet hours'}];
 fwg.brief={at:now-30,comparable:true,previous:6,recent:9,multiple:2,count:2,facts:{wind:true,outdoor:false,model:true,plume:null},groups:[{id:points[0].group,last:points[0].t,trend:'more',bins:[1,3,5,6],feeds:['NOAA-20','NOAA-21']}]};
 fwg.room_quality=['Living room','Bedroom','Outdoor'].map((name,i)=>({name,at:now-180,status:'current',baseline:6+i,value:7.2+1.2*i,days:6}));
 fwg.focus={attention:'watch',reasons:['agency','heat','signals'],at:now,gaps:[],layout:'standard',policy:'home',maintenance:'2027-05-15',equipment:[{name:'Hall smoke alarm',kind:'smoke',at:now-420,status:'reporting'},{name:'Study smoke alarm',kind:'smoke',at:now-125,status:'reporting'},{name:'Kitchen gas alarm',kind:'gas',at:now-90,status:'reporting'},{name:'Hall battery',kind:'battery',at:now-420,status:'reporting',value:94}],possible:[],sustained:[]};
 fwg.room_quality.forEach((r,i)=>Object.assign(r,{key:i===2?'outdoor':i?'room':'indoor',limit:35,history:[{start:now-24000,end:now-21200}],coverage:81900,peak:43+i,elevated:2700,spark:Array.from({length:96},(_,j)=>[now-(95-j)*900,Math.round(7+i+3*Math.sin(j/5)+32*Math.exp(-Math.pow((j-66-i)/4,2)))])}));
 fwg.exposure={level:'Multiple clues',facts:{...fwg.brief.facts,heat:true,paired:false}};
 fwg.traces=[fwg.room_quality[1].spark];
 fwg.book={events:{'0-1':{start:now-24000,end:now-21200,below:now-20500,peak:43,name:'Living room',wind:320,heat:true}},days:{[Math.floor(now/86400)]:{pm:31,wind:29,agency:1}},scores:Object.fromEntries(Array.from({length:118},(_,j)=>[base-(j+1)*3600,[Math.round(5*Math.cos(j)),j*19%360,3]]))};
 points.forEach((p,i)=>p.received=Math.min(now,p.t+1800+(i%4)*60));
 fwg.review={version:'2.0.0',grouping:false,metrics:fwg.room_quality.map((r,i)=>({stats:[[7,6+i,5],[30,7+i,16],[90,8+i,55]],delta:r.value-8-i})),devices:[{name:'Study purifier',status:'off',periods:[[now-26800,now-21600,[[0,22,14,9],[1,18,12,10]]]]}],screen:{rank:1,local:null,complete:48,windows:fwg.windows||[{start:base,end:base+10800,peak:1}],hours:outlook.map((a,i)=>[a.t,a.aligned?1:0,a.pm,Weather[i].wind_direction_10m,Weather[i].wind_speed_10m])}};
 fwg.insight13={quality:{grade:2,reasons:['Local wind unverified'],sources:['NOAA-20','NOAA-21','MODIS'].map((key,i)=>({key,healthy:true,count:7+i,latest:now-2800*(i+1)}))},rooms:[{index:0,lag:900,rise:18.2,first:now-24000,recovery:2950},{index:1,lag:1800,rise:9.4,first:now-23100,recovery:2160}],scores:[7,30,90].map((days,i)=>({days,n:days*13,mae:3.5+i,bias:1.7-i})),alarms:3,reporting:3,shared:[]};
 fwg.review.screen.windows=[{start:base,end:base+10800,peak:1,highest:Math.max(...outlook.slice(0,3).map(h=>h.pm)),at:base+7200},{start:base+17*3600,end:base+20*3600,peak:2},{start:base+33*3600,end:base+39*3600,peak:1}];
 fwg.review.devices[0].summary=[{index:0,sessions:[[now-26800,now-21600,-8,-13,null]],delta:-13,runtime:5200}];
 const lead=fwg.review.screen.windows[0],win={...lead,id:'be572ef63d',peak:16};
 fwg.story={changes:[{...win,start:base+3600,end:base+7200,t:now-9700,kinds:['first']},{...win,start:base+3600,t:now-4900,kinds:['extended']},{...win,t:now-1800,kinds:['earlier']}],history:[[now-26800,'fan 1','on'],[now-21600,'fan 1','off'],[now-21000,'Trigger','fan_reduction']],relations:[[now-11800,'coast17','valley31','linked']]};
 fwg.evolution={channels:['Living area','Reference'].map((name,i)=>({name,slot:i+1,values:['PM2.5','CO₂','Humidity'].map((name,j)=>({name,value:[7.2+i,632+i,51-i][j],unit:['µg/m³','ppm','%'][j],at:now-150}))})),pairs:[{pair:'1-2',delta:-1,count:22}],baseline:{n:11,value:8.2},active:[win],turn:53,lead:[1,3,6,12,24,48].map((n,i)=>[n,88-i*5,[3.1,3.9,5.2,4.8,6.1,7.3][i],i-2.3]),response:[[0,7,3600,4,1200]],sessions:[{index:0,fan:0,start:now-26800,end:now-21600,pct:36,during:17,outdoor:24,wh:43}],late:[],bad:[],preview:'Conditional wind alignment in the next 48 hours. Review sources in Fire Watch Global.'};
 fwg.studio={facts:{'Recent heat':true,'Wind aligned':true,'Model PM':true,'Outdoor rise':false,'Paired rise':null},complete:true,score:3,order:[],today:{minutes:110,indoor:32,peak:24},due:[],bad:[],dates:['2027-03-01'],zones:{},bias:{Day:[144,2.4],Night:[120,-1.2],NW:[50,1.5]},adjusted:['NW',50,13,11.5],notes:['Reference checked this month'],trends:[[0,0,32,36,now-21600]],week:'7 days recorded · 305 min of conditional alignment. Check data gaps.'};
 fwg.log15={associations:[['Demo 17','coast17','Multiple cues',false,true,2,points[0].t]],signals:[[now-8200,'support_gained']],journal:[[now-4000,'Demo 17','coast17','Multiple cues']],days:Object.fromEntries(Array.from({length:48},(_,i)=>[new Date((now-i*86400)*1000).toISOString().slice(0,10),{heat:2+i%12,minutes:i?Math.round(210*Math.sin(i*.33)**2):110,indoor:32,peak:24+i%8,gap:i%7===1?2700:0,covered:76000,reports:i%3}]))};
 fwg.evolution.channels.forEach(m=>m.values.forEach(v=>Object.assign(v,{quality:'Reporting',cadence:180})));
 Object.assign(fwg.evolution.sessions[0],{cost:.16,per:837});
 fwg.book.tracks={coast17:{first:points[7].t,last:points[0].t,count:2,nearest:8.7,sources:['NOAA-20','NOAA-21'],reports:['Demo 17'],status:'Repeated',bins:[0,1,0,1]}};
 fwg.lifecycles={'Demo 17':{first:now-44800,last:now-500,closest:17.4,closest_at:now-500,changes:[[now-44800,'agency','Reported'],[now-500,'boundary',17.4]]}};
 fwg.health_log=Object.fromEntries(names.map(k=>[k,{checks:32,usable:31}]));
 fwg.agency_sources=[agency];fwg.hours19=Object.fromEntries(fwg.history_health.map(r=>[r.hour,r.feeds===3?7:2]));
 fwg.watch={};fwg.frames=Array.from({length:12},(_,i)=>({t:now-(12-i)*3600,interval:3600,shapes:[{id:'Demo 17',published:now-(12-i)*3600-750,edge:21-i*.3,rings:[fwg.reports[0].rings[0].map(([x,y])=>[x+i*.004,y])]}]}));
 fwg.turn={angle:124,t:base+3600*15,aligned:true};
 fwg.trend={delta:1.5,rapid:false,sustained:false};fwg.room.push({key:'outdoor',value:9.6,t:now-120,entity:'sensor.garden',unit:'µg/m³'});
 fwg.lens={arrival:{start:now+2580,end:now+4260,steps:[[now,318,22],[now+3600,327,23]],km:19.4,deg:318,at:now-3900,source:'NOAA-20'},full:true,trend:{label:'Recurring',hours:[24,24],counts:[18,21],blocks:[4,4]},feeds:['NOAA-20','NOAA-21','MODIS'].map((k,i)=>[k,true,now-400,now-3900-500*i,2,1980+i*30]),rooms:[0,1].map((index,i)=>({index,stats:[[22,6.3+i],[4,null],[8,7.4+i]],lag:1800+600*i,times:4})),devices:[],service:{},bulletins:[],shared:{},arrivalNotice:false,restoreNotice:false};
 fwg.archive16={trail:[],shared:[],density:Object.fromEntries(points.slice(0,25).map((p,i)=>[i,[1,i%4,p.lon,p.lat,2+i%7]]))};
 fwg.evolution.channels.forEach(m=>m.values.forEach((v,i)=>v.channel=['pm25','co2','rh'][i]));
 fwg.pulse={at:now,date:8,nearest:points[0].km,reports:1,windows:[fwg.lens.arrival,{...fwg.lens.arrival,km:32.6,source:'NOAA-21',deg:330,start:now+4670,end:now+6680}],total:2,score:{n:8,higher:3,excluded:2,last:[[now-72800,now-72200,6,3,1]]},factors:['Recent heat','Wind aligned','Agency context'],gaps:[],log:[[now,['Wind aligned'],[]]],issues:[],above:[],sites:[['18.5,-34',6,21,'Unreviewed']],monitors:[1,2].map(slot=>({slot,hours:147,start:now-8*86400,ok:3,flags:[],change:[now-7200,[['pm25',11,'µg/m³'],['co2',38,'ppm']]]})),lab:[[0,1,60,6,22.4,1.1]],passes:[[now+9120,'Example pass']],repeat:2};
 const nearest={...fwg.lens.arrival,point:points[0].id,origin:points[0].group,km:points[0].km,at:points[0].t,deg:points[0].deg};
 const earliest={...fwg.pulse.windows[1],point:points[1].id,origin:points[1].group,km:points[1].km,at:points[1].t,deg:points[1].deg,start:now+1960,end:now+3520};
 fwg.lens.arrival=nearest;fwg.pulse.windows=[earliest,nearest];
 fwg.brief18={nearest,earliest,policy:{mode:'monitor',quiet:[21,6],targets:0,exceptions:0},channels:[['1.1','pm25','µg/m³','Reporting',332,12,300]],sensitivity:[[now+2700,null,now+2867,now+2345],[null,now+2010,now+2178,now+1782]],review:{controls:[1,6],cases:[]},agencies:[[now-900,'NSW','Demo 17',now-1100,'Under control',false,false,null,['coast17']]]};
 fwg.issues20=[2950,1650].map((age,i)=>({at:now-age,id:points[0].id,source:points[0].source,obs:points[0].t,km:8.7,deg:320,angle:30,minimum:5,start:now+1600-i*1200,end:now+3100-i*950,inputs:[[base,298+i*25,19]],gaps:[],stamp:now-age-20}));
 fwg.review19={support:{[points[0].id]:Array.from({length:5},()=>[3,'direction outside sector'])},paths20:{[points[0].id]:[1,1,0,1,1].map(x=>x?[now+1200,now+3000]:[])}};
 return {entity_id:'sensor.'+name.split(' ')[0].toLowerCase(),state:'28',attributes:{fwg}};
}
const card=document.querySelector('fire-watch-global');
card.setConfig({type:'custom:fire-watch-global'});
card.hass={language:'en-GB',demo:true,connected:true,states:{'sensor.garden':{state:'9.6',attributes:{device_class:'pm25',unit_of_measurement:'µg/m³'},last_updated:new Date().toISOString()},'sensor.room':{state:'7.2',attributes:{device_class:'pm25',unit_of_measurement:'µg/m³',friendly_name:'Indoor PM2.5'},last_updated:new Date().toISOString()},'sensor.harbour':demo('Harbour Ridge',-33.72,150.90,'Australia/Sydney'),'sensor.pine':demo('Pine Valley',37.7,-122.25,'America/Los_Angeles')}};
