export const icon="<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 128 128\" width=\"40\" height=\"40\">\n<defs><linearGradient id=\"sun\" x1=\"0\" y1=\"1\" x2=\".7\" y2=\"0\"><stop stop-color=\"#fb4c28\"/><stop offset=\".57\" stop-color=\"#ff8933\"/><stop offset=\"1\" stop-color=\"#ffcf63\"/></linearGradient></defs>\n<rect x=\"0\" y=\"0\" width=\"128\" height=\"128\" rx=\"31\" fill=\"#102332\"/>\n<g fill=\"none\" stroke=\"#50dfce\" stroke-width=\"4\"><circle cx=\"64\" cy=\"67\" r=\"46\"/>\n<ellipse cx=\"64\" cy=\"67\" rx=\"25\" ry=\"46\"/><path d=\"M18 67h92M24 44q40 9 80 0M24 90q40-9 80 0\"/></g>\n<path d=\"M59 8C66 39 28 49 28 77a36 36 0 0 0 72 0q0-21-17-36l-2 14Q82 25 59 8Z\" fill=\"url(#sun)\" stroke=\"#102332\" stroke-width=\"6\"/>\n<path d=\"M62 59c5 15-15 19-14 33a16 16 0 0 0 32-2q0-17-18-31\" fill=\"#fff2b8\"/>\n</svg>";
export const css=`:host{display:block;container-type:inline-size;color:var(--primary-text-color,#182e39);font:14px/1.45 var(--ha-font-family-body,system-ui,sans-serif);--muted:var(--secondary-text-color,#546c78);--ink:var(--primary-text-color,#182e39);--hair:color-mix(in srgb,var(--ink) 14%,transparent);--sub:color-mix(in srgb,var(--ink) 4%,transparent);--accent:var(--primary-color,#087f74);--aqua:#63e3cd;--amber:#ffab52}
*{box-sizing:border-box}ha-card{display:block;overflow:hidden;background:var(--ha-card-background,var(--card-background-color,#fff));border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,20px);color:inherit}
header,footer,.row,.actions,.tabs,.legend,.line,.device,.labels,.top,.hours{display:flex;align-items:center;gap:10px}.row,.line,.top,.hours{justify-content:space-between}
header,footer{padding:16px 20px;flex-wrap:wrap}header{border-bottom:1px solid var(--hair)}.brand{display:flex;align-items:center;gap:10px;font-weight:750;letter-spacing:-.6px;font-size:20px}
small,.muted,footer,.labels,.hours{color:var(--muted);font-size:12px}
b,strong{font-weight:680}.spacer{flex:1}button,select,a,input{font:inherit;color:inherit;cursor:pointer}button,select,.link{border-radius:10px;padding:7px 11px;min-height:34px;border:1px solid var(--hair);background:var(--sub);font-weight:600;text-decoration:none}select{max-width:190px;color:var(--ink);background:var(--card-background-color,#fff)}button:hover,.link:hover{filter:brightness(1.14);border-color:var(--accent)}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #00b6be;outline-offset:2px}
.tag,.eyebrow,.pill{font-size:10.5px;letter-spacing:1.25px;font-weight:750;text-transform:uppercase}
.tag,.pill{display:inline-flex;align-items:center;gap:6px;padding:5px 9px;border-radius:7px;background:var(--sub);letter-spacing:.75px}
.dot,.key{width:8px;height:8px;border-radius:50%;background:var(--dot,#19bd91);display:inline-block}
.tag{background:#ff9f311c;color:inherit}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:18px 0}.stat{padding:0 20px;border-right:1px solid var(--hair)}.stat:last-child{border:none}.eyebrow{color:var(--muted);display:block}.num{font-size:clamp(21px,4cqw,30px);font-weight:670;letter-spacing:-1px;line-height:1.3;font-variant-numeric:tabular-nums}.unit{font-size:14px;letter-spacing:0;font-weight:550}
.body{display:grid;grid-template-columns:minmax(0,1fr) minmax(276px,31%);gap:14px;padding:0 16px}.scene,.panel,.strip{border:1px solid var(--hair);border-radius:16px;min-width:0;overflow:hidden}
.scene{background:#0d2130;color:#ebf7fd;display:flex;flex-direction:column}.map{isolation:isolate;flex:1;position:relative;min-height:372px;overflow:hidden;background:#102938;touch-action:none}.surface,canvas,.tiles{position:absolute;inset:0;width:100%;height:100%}.tiles img{position:absolute;width:256px;height:256px}.map canvas{cursor:grab}canvas:active{cursor:grabbing}
.pin{position:absolute;transform:translate(-50%,-50%);min-height:0;border-radius:50%;width:28px;height:28px;padding:0;font:750 12px system-ui;background:var(--heat);color:#19212a;border:2px solid #fff8;box-shadow:0 0 0 6px color-mix(in srgb,var(--heat) 15%,transparent),0 0 16px #020d15}
.pin:empty{width:14px;height:14px}.pin:before{content:"";position:absolute;inset:-8px}.pin.chosen{z-index:2;outline:2px solid white;outline-offset:5px;box-shadow:0 0 0 13px #ff732d47,0 0 30px #ff782b}
.controls,.layers,.scale,.north,.mapnote{position:absolute;z-index:3;display:flex;gap:5px}.controls{flex-direction:column;right:13px;top:54px}.north{right:22px;top:14px;flex-direction:column;gap:0;font:bold 11px system-ui;align-items:center;color:white;text-shadow:0 1px 4px #000}.layers{left:12px;top:12px;flex-wrap:wrap;max-width:calc(100% - 55px)}.map button:not(.pin),.mapnote,.scale{background:#091b29df;border:1px solid #ffffff30;color:#e6f5fc;font-size:12px;backdrop-filter:blur(5px)}.layers button{padding:6px 10px}.map .controls button{font-size:19px!important;line-height:1;width:36px;padding:7px}.map button[aria-pressed=true]{color:var(--aqua);border-color:#68e2cd66;background:#113e42ee}.scale,.mapnote{bottom:10px;padding:4px 7px;font-size:10px;border-radius:5px}.scale{left:12px}.mapnote{right:12px}
.legend{padding:9px 15px;font-size:11px;color:#c0d7e5;flex-wrap:wrap;border-top:1px solid #ffffff13}.legend span{display:flex;align-items:center;gap:5px}.legend .key{background:var(--k)}
.playback{background:#10293a;border-top:1px solid #ffffff17;padding:13px 16px}.playback button{border-color:#ffffff24;background:#ffffff08;font-size:12px}.playback .active,.playback [aria-pressed=true]{color:var(--aqua);background:#54e5d418}.playback small,.hours{color:#acc5d6;font-size:11px}.playback .row{flex-wrap:wrap}.track{position:relative;margin:9px 0 1px;height:36px}.bars{position:absolute;inset:0 6px 8px;display:flex;align-items:flex-end;gap:2px}.bars i{flex:1;background:#ffa653;border-radius:2px 2px 0 0;min-height:2px}.track input{position:absolute;bottom:0;margin:0;width:100%;height:14px;accent-color:var(--aqua)}
aside{display:flex;flex-direction:column;gap:12px;min-width:0}.panel{padding:15px;flex:1 0 auto}.panel h2{font-size:21px;font-weight:690;line-height:1.3;letter-spacing:-.6px;margin:9px 0 3px}.line{border-top:1px solid var(--hair);padding:8px 0;font-size:12px;flex-wrap:wrap}.line span{color:var(--muted)}.top{margin-bottom:8px}.link{display:block;margin-top:7px;font-size:13px;text-align:center}.tabs{gap:4px}.tabs button{padding:2px 9px;min-height:29px}.hint{font-size:12px;border-radius:10px;padding:10px 12px;background:var(--sub);margin:10px 0}.hint.warn,.warn{background:#f6a33021;border-left:3px solid #f79525}.alert{background:#b82531;color:white}.forecast{display:block;width:100%;height:52px}.labels{justify-content:space-between;font-size:11px}
.strip{margin:13px 16px 0;padding:12px 15px;overflow-wrap:anywhere}.device{gap:8px;flex-wrap:wrap}.device span{padding:7px 10px;border-radius:9px;font-size:12px}.strip .hint{margin:0}.list{max-height:230px;overflow:auto}.list button{display:flex;gap:8px;width:100%;align-items:center;flex-wrap:wrap;margin:4px 0;font-size:12px}.list .key{background:var(--k)}
summary{cursor:pointer;font-weight:610;font-size:13px}details[open] summary{margin-bottom:10px}footer{font-size:11px;gap:7px}footer a{text-underline-offset:3px}
:host(:fullscreen){height:100%;overflow:auto;background:var(--card-background-color,#fff)}:host(:fullscreen) .map{min-height:max(430px,55vh)}
@container(max-width:840px){.body{grid-template-columns:100%}aside{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.stat{padding:0 12px}.map{min-height:400px}}
@container(max-width:600px){.stats{grid-template-columns:1fr 1fr;row-gap:14px;padding:13px 0}.stat:nth-child(2){border:0}.stat small{font-size:11px}.body{padding:0 9px;gap:10px}.strip{margin:10px 9px 0;padding:11px}.brand{font-size:17px}.brand svg{width:31px}header,footer{gap:7px;padding:11px}header .spacer{display:none}header .brand{margin-right:auto}header select{max-width:48%}.map{min-height:335px}.playback{padding:10px}.playback button,.layers button{padding:5px 8px}.legend{gap:8px;padding:8px}.controls{right:8px}.layers{left:8px;top:8px}.eyebrow{letter-spacing:.8px}.tabs{gap:3px}.scene .mapnote{max-width:60%}aside{display:flex}.panel{padding:13px}.hours{font-size:10px}.device{align-items:stretch}.strip .line{display:grid;gap:3px}.labels{flex-wrap:wrap}}
nav{display:flex;align-items:stretch;background:var(--sub);border-bottom:1px solid var(--hair);padding:0 16px;gap:6px}
nav button{flex:1;padding:14px 4px;font-size:13px;display:flex;align-items:center;justify-content:center;gap:7px;border:0;border-radius:0;border-bottom:3px solid transparent;color:var(--muted);background:none}
nav svg{height:17px;width:17px;fill:none;stroke:currentColor;stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}
nav button[aria-pressed=true]{color:var(--ink);border-color:#ff833d;background:linear-gradient(0deg,#ff8b311a,transparent)}
.stat .num{margin:4px 0 1px}.stat:first-child .eyebrow:before,.stat:nth-child(2) .eyebrow:before,.stat:nth-child(3) .eyebrow:before,.stat:nth-child(4) .eyebrow:before{content:"";display:inline-block;vertical-align:1px;width:7px;height:7px;border-radius:2px;background:#ff7a42;margin-right:7px}
.stat:nth-child(2) .eyebrow:before{background:#ffa548}.stat:nth-child(3) .eyebrow:before{background:#5dabe7}.stat:nth-child(4) .eyebrow:before{background:#1bb69b}
.stat .num,.panel h2,.horizon h2{font-variant-numeric:tabular-nums}
.panel:first-child{background:linear-gradient(122deg,#fe8c310b,transparent 63%)}.panel:last-child{background:linear-gradient(135deg,#18baa607,transparent 70%)}
.dual{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:12px 16px}.strip .dual{margin:0}
article,.atlas{border-radius:16px;border:1px solid var(--hair);padding:17px;min-width:0}
article .eyebrow{margin:0 0 14px}.dual .row,.atlas .row,.horizon .row{flex-wrap:wrap}
.dual h2,.horizon h2{font-size:clamp(22px,3.8cqw,34px);letter-spacing:-.8px;margin:6px 0}
.horizon,.atlas{margin:14px 16px;background:linear-gradient(145deg,#14ac9610,transparent 60%)}
.hourly{display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:4px;margin:20px 0}
.hourly button{min-width:0;height:110px;padding:2px 2px 6px;display:flex;flex-direction:column;justify-content:flex-end;gap:6px;align-items:center;border:1px solid transparent;font:11px system-ui}
.hourly button[aria-pressed=true]{border-color:var(--signal);background:color-mix(in srgb,var(--signal) 13%,transparent)}
.hourly i{width:83%;background:linear-gradient(var(--signal),color-mix(in srgb,var(--signal) 40%,transparent));border-radius:4px 4px 2px 2px}
.earth{position:static;display:block;width:100%;height:clamp(250px,49cqw,620px);margin:12px 0;border-radius:12px;cursor:crosshair}.atlas .tabs,.fwi{display:flex;flex-wrap:wrap;gap:7px}
.atlas .tabs button{min-height:36px;font-size:13px}
.atlas [aria-pressed=true]{border-color:var(--aqua);background:var(--sea)}.atlas small{display:block;margin-top:8px}
.fwi{border-top:1px solid var(--hair);margin-top:14px;padding-top:14px;justify-content:space-between}.fwi>div{flex:1;min-width:160px}.fwi .tabs{margin:10px 0}.fwi img{width:146px;align-self:center;background:#fff}
.provider{padding:12px 0;border-top:1px solid var(--hair)}.provider span{font-size:12px}
.stats,.brand,nav,.strip{overflow-wrap:anywhere}.view-air .body,.view-system .body,.scope-wide .body,.view-air #evidence,.view-system #evidence,.scope-wide #evidence,.scope-wide #inspector,.view-air #inspector,.view-system #inspector,.view-system #health{display:none}
.view-timeline .map,.view-map .map{min-height:max(420px,46vh)}
.view-map .body{grid-template-columns:minmax(0,1fr)}.view-map aside{display:grid;grid-template-columns:1fr 1fr}
.view-timeline .track{height:74px}.view-timeline .playback{order:-1}
.bars{gap:1px}.bars i{min-width:0}.view-timeline .hint{margin:8px 16px}.view-timeline aside .hint{margin:10px 0}
.wall .map{min-height:56vh}.wall{font-size:16px}.wall .stat .num{font-size:36px}
@container(max-width:1120px){
.hourly{grid-template-columns:repeat(12,minmax(0,1fr))}.hourly button{height:86px}
}
@container(max-width:820px){
.dual{grid-template-columns:minmax(0,1fr)}
nav{padding:0 6px;gap:0}nav button{flex-direction:column;font-size:12px;gap:4px;padding:10px 2px}.provider small{display:block}
}
@container(max-width:560px){
nav button{font-size:10px;letter-spacing:-.2px}nav svg{height:16px}.hourly{grid-template-columns:repeat(6,minmax(0,1fr))}
.hourly button{height:62px}.dual,.atlas,.horizon{margin:10px 9px}.atlas,article{padding:12px}
.view-map aside{display:flex}.stat .eyebrow{letter-spacing:.4px}.playback .actions{gap:4px}
.atlas .tabs{gap:4px}.atlas .tabs button{font-size:12px;padding:5px 7px}
.view-timeline .map,.view-map .map{min-height:365px}.stat .num{font-size:22px}
}
.brief{color:#eaf6ff;position:relative;display:flex;align-items:center;justify-content:space-between;gap:18px;isolation:isolate;overflow:hidden;padding:19px 27px;margin:16px 16px 0;border-radius:16px;background:radial-gradient(ellipse at 82% 20%,#28546688,transparent 65%),linear-gradient(117deg,#0b2332,#15344a 58%,#173242)}
.brief:after{content:"";position:absolute;inset:-230px -140px -240px 36%;z-index:-1;transform:rotate(-23deg);background:repeating-radial-gradient(ellipse at 58% 52%,transparent 0 16px,#a9fff81a 17px 18px,transparent 19px 31px);mask-image:linear-gradient(90deg,transparent,black 60%)}
.brief h2{margin:5px 0 6px;font-size:clamp(19px,3.1cqw,32px);font-weight:650;line-height:1.16;letter-spacing:-.7px;overflow-wrap:anywhere}
.brief .eyebrow{display:flex;align-items:center;color:#7ee1d6;font-weight:700;gap:7px}
.brief .eyebrow:before{content:"";width:16px;height:2px;background:#6ae4c7}
.brief span:last-child,.brief small{color:#c7dcea;font-size:13px}.dial{display:flex;flex-direction:column;align-items:center;flex-shrink:0;gap:2px}.dial svg{width:90px;margin-top:-7px}.dial text{fill:#f4fbff;text-anchor:middle;font-weight:660;font-size:11px}
.view-incidents .body,.view-house .body,.view-incidents #inspector,.view-house #inspector,.view-incidents #evidence,.view-house #evidence{display:none}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:12px;margin:14px 16px;overflow-wrap:anywhere}
.incident{background:linear-gradient(145deg,#ff7e3412,transparent 65%)}.incident h2{letter-spacing:-.3px;line-height:1.25;margin:12px 0 3px}
.incident button,.tools button{font-size:13px}.incident button{margin-top:8px}.journal{max-height:300px;overflow:auto}
.tools{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:9px}.tools input{background:var(--sub);border:1px solid var(--hair);border-radius:8px;padding:9px;min-width:0;flex:1 1 175px}.tools input::placeholder{color:var(--muted)}.tools [aria-pressed=true],.view-house [aria-pressed=true],.view-alerts [aria-pressed=true]{border-color:var(--aqua);background:var(--sea)}
.map .agencyPin{position:absolute;transform:translate(-50%,-50%);z-index:2;border:2px solid #ffebe4!important;background:#d73a48!important;font-size:16px!important;border-radius:9px;padding:2px;min-height:29px;width:29px;box-shadow:0 2px 8px #0006}
.preview{background:var(--sea);border:1px solid var(--hair);color:var(--ink);border-radius:13px;margin-top:12px;padding:14px}.preview small{color:var(--aqua)}.hist{height:94px;display:flex;align-items:flex-end;gap:3px;margin:13px 0}.hist i{flex:1;border-radius:4px 4px 1px 1px}
.view-timeline .dual{align-items:start}.view-house .row{flex-wrap:wrap}.view-house .forecast{height:96px}.view-house .strip,.view-incidents .strip{margin-bottom:12px}
nav button{min-width:0}
@container(max-width:975px){nav button{font-size:12px;gap:4px;flex-direction:column}}
@container(max-width:620px){nav{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;padding:0 4px}nav button{font-size:10.5px;min-height:45px;padding:6px 1px;gap:3px}
.brief{padding:14px;margin:10px 9px 0;gap:8px}.brief h2{font-size:19px}.dial svg{width:68px}.dial small{font-size:10px}.brief span:last-child{font-size:11px}.cards{margin:10px 9px}.tools input{flex-basis:100%}
}

section.horizon{padding:18px;border:1px solid var(--hair);border-radius:16px}section.horizon h2{font-size:clamp(19px,3cqw,27px);margin:8px 0}.vector{display:flex;align-items:center;gap:9px;color:var(--aqua);margin-top:12px;font-weight:650}
.vector svg{transition:transform .45s ease}.no-animation .vector svg,.mode-contrast .vector svg{transition:none}
@media(prefers-reduced-motion:reduce){.vector svg{transition:none}}
/* Resolve the same theme palette for HTML, SVG and both canvas renderers. */
.mode-light{--card-background-color:#fff;--ha-card-background:#fff;--primary-text-color:#162f41;--secondary-text-color:#506577;--primary-color:#087d77;color-scheme:light}
.mode-dark{--card-background-color:#101d2c;--ha-card-background:#101d2c;--primary-text-color:#f1f8fd;--secondary-text-color:#acbfce;--primary-color:#53decb;color-scheme:dark}
.mode-contrast{--card-background-color:#000;--ha-card-background:#000;--primary-text-color:white;--secondary-text-color:white;--primary-color:#ffed52;color-scheme:dark}
ha-card{--paper:var(--ha-card-background,var(--card-background-color,#fff));--ink:var(--primary-text-color,#182e39);--muted:var(--secondary-text-color,#546c78);--accent:var(--primary-color,#087f74);--aqua:color-mix(in srgb,var(--accent),var(--ink) 38%);--hair:color-mix(in srgb,var(--ink) 17%,transparent);--sub:color-mix(in srgb,var(--ink) 5%,transparent);--ocean:color-mix(in srgb,var(--paper),var(--ink) 5%);--sea:color-mix(in srgb,var(--paper),var(--accent) 18%);--shore:color-mix(in srgb,var(--accent),var(--ink) 38%);--mesh:color-mix(in srgb,var(--ink) 10%,transparent);--land:color-mix(in srgb,var(--paper),var(--ink) 19%);--wind:color-mix(in srgb,var(--ink),var(--accent) 40%);color:var(--ink);accent-color:var(--accent)}
ha-card.mode-contrast{--hair:white;--wind:white;--shore:yellow;--mesh:#ffffff33}
.brief{background:radial-gradient(ellipse at 82% 35%,var(--sea),transparent 66%),linear-gradient(120deg,var(--ocean),var(--sea));color:var(--ink);border:1px solid var(--hair);box-shadow:inset 4px 0 var(--accent)}
.brief:after{background:repeating-radial-gradient(ellipse at 58% 52%,transparent 0 16px,var(--mesh) 17px 18px,transparent 19px 31px)}
.brief.priority{box-shadow:inset 5px 0 #ef4535}.brief .eyebrow,.brief small,.brief span:last-child{color:var(--ink)}.brief .eyebrow:before{background:var(--accent)}
.dial text{fill:var(--ink)}.dial circle[stroke]{stroke:var(--shore)}.dial circle:last-child,.dial path{fill:var(--wind)}
nav button[aria-pressed=true]{border-color:var(--accent);background:linear-gradient(0deg,var(--sea),transparent)}
.map,.scene,.legend,.playback,.mapnote,.scale,.map button:not(.pin,.agencyPin){color:var(--ink);background:var(--paper);border-color:var(--hair)}
.map{background:var(--ocean)}.map button[aria-pressed=true]:not(.pin){background:var(--sea);border-color:var(--aqua);color:var(--ink)}
.north{color:var(--ink);text-shadow:none;background:var(--paper);border-radius:8px;padding:3px}
.playback button{color:var(--ink);background:var(--sub);border-color:var(--hair)}.playback small,.hours,.legend{color:var(--muted)}.playback [aria-pressed=true],.playback .active{color:var(--ink);background:var(--sea)}
button:focus-visible,a:focus-visible,input:focus-visible{outline-color:var(--aqua)}
.controls [data-do=fold]{width:auto;min-width:40px;padding:5px;font-size:11px}
.folded .body{grid-template-columns:1fr}.folded aside,.folded #inspector,.folded #evidence,.folded .stats,.folded .brief,.view-sites .body,.view-alerts .body,.view-sites #inspector,.view-alerts #inspector,.view-sites #evidence,.view-alerts #evidence,.view-sites .stats,.view-alerts .stats{display:none}
:host(:fullscreen) .folded .map{min-height:69vh}
.place{background:linear-gradient(140deg,var(--sea),transparent 65%);border-top:3px solid var(--accent)}.place button,.incident button{margin-top:12px}
.trend,.trend span{display:flex;gap:3px;align-items:end;height:92px}.trend{margin:14px 0;background:repeating-linear-gradient(0deg,var(--hair) 0 1px,transparent 1px 23px)}.trend span{flex:1;gap:1px}.trend i{flex:1;background:var(--aqua);border-radius:3px 3px 0 0}.trend i+i{background:#eb9037}
.windwave{pointer-events:none;position:absolute;transform-origin:0 0}.windwave i{position:absolute;border-top:2px solid var(--wind);border-right:2px solid var(--wind);width:9px;height:9px;animation:stream var(--pace) linear infinite}.windwave i+i{animation-delay:calc(var(--pace)*-.33)}.windwave i:last-child{animation-delay:calc(var(--pace)*-.66)}
@keyframes stream{0%{transform:translate(20px,-4px) rotate(45deg);opacity:0}40%{opacity:.9}100%{transform:translate(98px,-4px) rotate(45deg);opacity:0}}
@media(prefers-reduced-motion:reduce){.windwave{display:none}}
@container(max-width:980px){nav button{flex-direction:column;font-size:11px}nav{gap:1px}}
@container(max-width:680px){
 ha-card{display:flex;flex-direction:column;overflow:clip}nav{display:flex;order:20;position:sticky;bottom:0;background:var(--paper);z-index:30;overflow-x:auto;scrollbar-width:thin;border-top:1px solid var(--hair);padding-bottom:env(safe-area-inset-bottom,0px)}
 nav button{flex:0 0 82px;min-height:56px;scroll-snap-align:start}button:not(.pin,.agencyPin,.hourly button){min-height:42px}
 .view-incidents .cards{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:10px}.incident{flex:0 0 94%;scroll-snap-align:start}
 .view-sites .cards{grid-template-columns:1fr}.line{flex-wrap:wrap}.trend{gap:1px}
}

.matrix,.modebar{margin:14px 16px;border:1px solid var(--hair);padding:16px 18px;border-radius:16px;background:linear-gradient(112deg,var(--sub),transparent);min-width:0;overflow-wrap:anywhere}
.matrix .row,.modebar{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.matrix .row{justify-content:space-between}.matrix .row>b{font-size:14px}.matrix a{color:var(--aqua)}
.modebar{margin-bottom:0;background:linear-gradient(100deg,#f6922c22,transparent);padding:9px 15px;border-color:#e998405a}
.modebar b{font-size:12px;letter-spacing:.085em;text-transform:uppercase}.modebar span{font-size:13px}.modebar button{margin-left:auto;padding:3px 11px}.modebar.danger{border-color:#da3c49;background:#eb344224}
.beacon{width:10px;height:10px;border-radius:100%;background:#f28b2e;box-shadow:0 0 0 4px #e980331f;margin-right:4px}.danger .beacon{background:#ee3544}
.matrix.warning{border-left:4px solid #f79525}.watchline{border-top:1px solid var(--hair);padding:9px 0;margin-top:9px}.frameTime{padding:8px 14px;background:var(--sea);font-size:12px}
.periods,.signals,.coverage{display:grid;gap:8px;margin:12px 0;grid-template-columns:repeat(6,minmax(0,1fr))}
.periods{grid-template-columns:repeat(4,minmax(0,1fr))}.coverage{grid-template-columns:repeat(auto-fit,minmax(130px,1fr))}
.periods div,.signals div,.coverage div{background:var(--sub);padding:10px;border-radius:10px;display:grid;gap:3px;line-height:1.45;min-width:0;align-content:start;overflow-wrap:anywhere}
.signals div{border-top:2px solid var(--shore)}.signals div:nth-child(1),.signals div:nth-child(3){border-color:#ee9a53}.signals strong{font-size:clamp(13px,1.5cqw,17px);font-variant-numeric:tabular-nums}
.coverage .available{border-left:3px solid var(--accent);background:var(--sea)}.periods div{font-size:12px;padding:8px 6px}.periods small{font-size:11px}.group{margin:12px 0}.group summary{color:var(--aqua)}
.agencyPin.selectedReport{outline:3px solid var(--ink);outline-offset:4px}.incident button+button{margin-left:4px}
@container(max-width:930px){.signals{grid-template-columns:repeat(3,minmax(0,1fr))}.periods{grid-template-columns:1fr 1fr}}
@container(max-width:620px){.matrix,.modebar{margin:10px 9px;padding:12px}.signals{grid-template-columns:1fr 1fr;gap:6px}.matrix .row{align-items:start}.modebar span:not(.beacon){width:100%}.incident button+button{margin-left:0}.view-overview .matrix{order:2}.view-overview .body,.view-overview details,.view-overview footer{order:3}.coverage{grid-template-columns:1fr 1fr}}
.dispatch{margin:12px 20px;display:grid;grid-template-columns:1.5fr repeat(4,1fr);border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,16px);overflow:hidden;background:linear-gradient(115deg,color-mix(in srgb,var(--accent) 12%,transparent),transparent 70%);align-items:stretch}
.dispatch>div,.dispatch .digest{padding:12px 16px;text-align:left;display:grid;align-content:center;gap:3px;min-width:0;overflow-wrap:anywhere}
.dispatch .digest{background:transparent;border:0;border-radius:0;border-left:1px solid var(--hair);color:var(--muted);font:inherit;font-size:12px}
.dispatch .digest:hover{background:var(--sea);color:var(--ink)}
.dispatch strong{font-size:16px;color:var(--ink);letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.dispatch .digest strong{font-size:23px;line-height:1.2}
.readouts,.slots{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}
.slots{grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.readouts>div,.slots>div{display:grid;align-content:start;min-width:0;background:var(--sub);padding:12px;border-radius:12px;overflow-wrap:anywhere}
.slots>div{border-top:3px solid var(--hair)}.slots .hit{border-color:var(--warning-color,#de8033);background:color-mix(in srgb,var(--warning-color,#de8033) 10%,transparent)}
.marks{display:flex;gap:6px;flex-wrap:wrap}.reel .wipe{width:100%;accent-color:var(--accent);min-height:30px}
.matrix select{max-width:100%;color:var(--ink);background:var(--ha-card-background,var(--card-background-color,inherit));border:1px solid var(--hair);padding:8px;font:inherit;border-radius:9px}
.reel label{display:flex;align-items:center;gap:8px;margin-bottom:8px}.reel select{min-width:0}
.case h2{font-family:var(--ha-font-family-heading,inherit);font-size:clamp(21px,3cqw,32px);margin:10px 0;letter-spacing:-.035em}
.case svg{width:100%;max-height:54px}
.docket{padding:10px 0;border-bottom:1px solid var(--hair)}
.wall .dispatch .digest strong{font-size:30px}
@container(max-width:760px){.dispatch{grid-template-columns:repeat(4,minmax(0,1fr));margin:8px 10px}.dispatch>div{grid-column:1/-1;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;padding:9px}.dispatch .digest{padding:8px;border-top:1px solid var(--hair);font-size:11px}.dispatch .digest strong{font-size:18px}.slots{grid-template-columns:repeat(3,1fr)}.readouts{grid-template-columns:minmax(0,1fr)}}
@container(max-width:390px){.dispatch{grid-template-columns:repeat(2,1fr)}.dispatch .digest{display:flex;align-items:center;gap:7px}.slots>div{padding:7px}}

.command{display:grid;grid-template-columns:1fr 1.1fr;gap:12px;margin:14px 16px 0}
.command .brief,.command .dispatch{margin:0;min-width:0}
.command .brief{padding:15px 18px}.command .dial{width:88px;flex-shrink:0}
.command .brief h2{font-size:clamp(20px,2.35cqw,29px);line-height:1.15;overflow-wrap:anywhere}
.command .dispatch{grid-template-columns:repeat(4,minmax(0,1fr))}
.command .dispatch>div{grid-column:1/-1;display:flex;align-items:center;flex-wrap:wrap;justify-content:space-between;gap:6px;border-bottom:1px solid var(--hair);padding:8px 12px}
.command .dispatch .digest{padding:10px 12px;line-height:1.25}
.command .dispatch .digest:first-of-type{border-left:0}
.view-overview .strip.device{margin-bottom:0;padding:7px 14px}
.view-overview .modebar{margin-top:10px;padding:6px 14px}
.view-overview .stats{padding:14px 0}
.view-overview .brief h2,.dispatch strong{font-family:var(--ha-font-family-heading,inherit)}
@container(max-width:900px){.command{grid-template-columns:1fr;gap:8px;margin:10px 9px 0}.command .dispatch .digest{padding:8px}.command .dispatch>div{padding:6px 9px}.command .brief{padding:12px}.command .dial{width:72px}}
@container(max-width:620px){.view-overview .body{order:1}.command .dispatch>div>strong{display:none}.command .dispatch .digest{display:grid;align-content:start;padding:6px;gap:2px}.command .dispatch .digest strong{font-size:16px}}
@container(max-width:360px){.command .dispatch{grid-template-columns:1fr 1fr}.command .dispatch .digest{display:flex;align-items:center;gap:8px}}

.comparing .dual,.comparing .stats,.comparing .playback,.comparing aside,.comparing .legend,.comparing .layers,.comparing .mapnote,.comparing #evidence,.comparing>.hint,.comparing .controls,.comparing .reel>.readouts:first-of-type{display:none}
.comparing .body{grid-template-columns:1fr}.comparing .map{min-height:340px;height:47vh}
.divider{display:flex;align-items:center;gap:15px;background:var(--sub);padding:8px 14px;font-weight:700}
.divider .wipe{flex:1;min-width:0;accent-color:var(--accent);height:32px;cursor:ew-resize}
@container(max-width:620px){.modebar:not(.danger) span:not(.beacon){width:auto;flex:1;min-width:105px}.modebar:not(.danger) b{font-size:10px}.modebar:not(.danger){gap:5px}}

/* Keep sticky navigation above the initial map viewport, away from marker hit areas. */
@container(max-width:680px){
 nav{order:0;top:0;bottom:auto;padding-bottom:0;border-bottom:1px solid var(--hair)}
 .view-overview .stats{order:2}
 .view-overview .matrix{order:3}
 .view-overview .body{order:1}
 .view-overview details,.view-overview footer{order:4}
 .map button,button[data-do],.track input,.wipe{scroll-margin-block:78px}
}
.ops7{display:grid;grid-template-columns:minmax(0,1fr) 118px minmax(160px,.55fr) auto;align-items:center;gap:16px;position:relative;overflow:hidden;margin:14px 16px 0;padding:12px 22px;color:var(--ink);background:radial-gradient(ellipse at 30% 100%,color-mix(in srgb,var(--warning-color,#ef9234) 13%,transparent),transparent 55%),linear-gradient(112deg,var(--sea),var(--sub));border-radius:var(--ha-card-border-radius,16px);border:1px solid var(--hair);box-shadow:inset 4px 0 var(--warning-color,#ec8433)}
.ops7:before{content:"";position:absolute;inset:0;opacity:.27;pointer-events:none;background:repeating-radial-gradient(ellipse 185px 80px at 82% 120%,transparent 0 12px,var(--hair) 13px 14px,transparent 15px 23px);mask-image:linear-gradient(to left,black,transparent)}
.ops7>*{z-index:1;min-width:0;overflow-wrap:anywhere}
.opLead h2,.opMetric strong{font-family:var(--ha-font-family-heading,inherit);font-size:clamp(20px,2.65cqw,36px);line-height:1.2;letter-spacing:-.04em;margin:5px 0;font-weight:700}
.opLead .eyebrow i{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:9px;background:var(--warning-color,#ed8b2c);box-shadow:0 0 0 4px color-mix(in srgb,var(--warning-color,#ed8b2c) 20%,transparent)}
.opScope svg{display:block;color:var(--wind);width:104px;height:104px}
.opMetric,.opActions{display:grid;gap:4px}.opActions button:first-child{background:var(--ink);color:var(--paper)}.alarm7{box-shadow:inset 5px 0 var(--error-color,#df3828)}
.ops7~.command .brief{display:none}.ops7~.command{grid-template-columns:1fr}.ops7~.command .dispatch{grid-template-columns:1.4fr repeat(4,minmax(0,1fr))}.ops7~.command .dispatch>div{grid-column:auto;display:grid;border:0}.ops7~.command .digest:first-of-type{border-left:1px solid var(--hair)}
.zones7{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:12px 0}.zones7>div,.zones7>button{display:grid;text-align:left;gap:5px;min-width:0;white-space:normal;align-content:start;background:var(--sub);padding:12px;border:1px solid var(--hair);border-radius:12px;overflow-wrap:anywhere;color:var(--ink)}
.zones7>button[aria-pressed=true]{border-top:3px solid var(--accent);background:var(--sea);color:var(--ink)}
.zones7>button[aria-pressed=true]:first-child{border-top-color:var(--wind)}.zones7>button[aria-pressed=true]:last-child{border-top-color:var(--mesh)}
.zones7 strong{font-size:clamp(15px,1.6cqw,22px);letter-spacing:-.025em;font-variant-numeric:tabular-nums}
.meter7{display:grid;gap:3px}.meter7 i{height:6px;border-radius:7px;background:var(--accent)}.meter7 i:first-child{opacity:.48}
.rail7{margin:10px 0;padding:10px 0;border-top:1px solid var(--hair)}.rail7>div{max-height:330px;overflow:auto}.rail7>div>div{display:grid;grid-template-columns:minmax(100px,1fr) 1fr 3fr;gap:10px;position:relative;border-left:2px solid var(--shore);padding:10px 12px;margin-left:6px}.rail7>div>div:before{content:'';position:absolute;width:8px;height:8px;border-radius:50%;left:-5px;top:15px;background:var(--accent)}
.rail7 time,.zones7 span,.opLead>span{font-size:13px;color:var(--muted)}
.credit7{display:grid;gap:5px}.credit7 a{color:inherit;text-decoration:underline}
.drift7{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.drift7 i{position:absolute;width:18px;height:2px;background:linear-gradient(90deg,transparent,var(--wind));animation:drift7 var(--rate7) infinite linear}
@keyframes drift7{0%{opacity:0;transform:rotate(var(--angle7))}30%,70%{opacity:.62}100%{opacity:0;transform:translate(var(--x7),var(--y7)) rotate(var(--angle7))}}
@media(prefers-reduced-motion:reduce){.drift7,.windwave{display:none}}
@container(max-width:900px){.ops7{grid-template-columns:minmax(0,1fr) 80px auto;gap:10px}.opActions{display:flex;grid-column:1/-1}.opScope svg{width:72px;height:72px}.ops7~.command .dispatch{grid-template-columns:repeat(4,minmax(0,1fr))}.ops7~.command .dispatch>div{grid-column:1/-1;display:flex}}
@container(max-width:620px){.ops7{margin:10px 9px 0;padding:13px;grid-template-columns:minmax(0,1fr) auto}.opScope{display:none}.opMetric{text-align:right}.opActions button{flex:1}.zones7{grid-template-columns:1fr}.zones7>button{grid-template-columns:1fr auto;gap:3px;padding:9px}.zones7>button small{grid-column:1/-1}.rail7>div>div{grid-template-columns:1fr 1fr;gap:3px}.rail7>div>div span{grid-column:1/-1}.opLead .eyebrow,.opMetric .eyebrow{font-size:10px}.opMetric{max-width:115px}.ops7~.command .dispatch>div{padding:5px 9px}}
@container(max-width:360px){.ops7~.command .dispatch{grid-template-columns:1fr 1fr}.opMetric{max-width:92px}}
.lab8{padding:clamp(12px,2.4cqw,28px);border-block:1px solid var(--hair);color:var(--ink);background:linear-gradient(120deg,color-mix(in srgb,var(--accent) 6%,transparent),transparent 60%),var(--paper);overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.lab8 h2,.lab8 h3{margin:5px 0 9px;letter-spacing:-.025em}
.mast8,.rules8{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;align-items:center;margin:8px 0 13px}
.grid8{display:grid;grid-template-columns:minmax(0,2fr) minmax(220px,1fr);gap:20px;margin:12px 0}
.lab8 article{background:var(--sub);border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,15px);padding:15px;min-width:0}
.calendar8{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;margin-bottom:8px}
.lab8 .calendar8 button{border:1px solid var(--hair);background:color-mix(in srgb,var(--warning-color,#e89038) var(--weight),transparent);border-radius:8px;display:grid;gap:2px;min-width:0;min-height:49px;padding:6px 2px;color:var(--ink)}
.calendar8 button small{font-size:11px;color:inherit;white-space:normal}
.lab8 button[aria-pressed=true],.lab8 :focus-visible{outline:2px solid var(--aqua);outline-offset:1px}
.lab8 .calendar8 .gap8{background:repeating-linear-gradient(135deg,var(--sub) 0 2px,transparent 2px 6px)}
.compare8 strong{display:block;font-size:clamp(28px,5cqw,52px);line-height:1.1;letter-spacing:-.04em;margin-top:8px}
.bar8 i{background:var(--aqua);display:block;height:6px;border-radius:4px;margin:7px 0}.bar8 i+i{background:var(--muted)}
.rail8{display:grid;grid-template-columns:76px repeat(24,minmax(23px,1fr));gap:2px;overflow:auto;padding:5px 3px;margin-block:10px}
.rail8 button,.rail8>div{padding:0;border:0;background:none;display:grid;grid-template-rows:repeat(5,30px) 16px;gap:3px;min-width:0;min-height:0;align-items:center}
.rail8 button{border-radius:4px}.rail8 button:disabled{opacity:.25}
.rail8 i{display:block;width:100%;height:100%;background:linear-gradient(to top,var(--aqua) var(--height),var(--sub) var(--height));border-radius:3px}
.rail8 .lane0,.rail8 .lane3{background:linear-gradient(to top,var(--warning-color,#e89038) var(--height),var(--sub) var(--height))}
.rail8 .lane1{border-bottom:1px dashed var(--muted)}
.lab8 details{margin-top:15px}.scroll8{max-height:260px;overflow:auto}.radar8{position:relative;width:min(100%,260px);margin:auto;aspect-ratio:1;border-radius:50%;display:grid;place-items:center;border:1px solid var(--hair);background:repeating-radial-gradient(closest-side,var(--sub) 0 23%,var(--hair) 24% 25%)}.radar8 i{position:absolute;transform:translate(-50%,-50%);aspect-ratio:1;border-radius:50%;background:var(--warning-color,#e89038);border:1px solid var(--ink)}
.rules8{align-items:end;justify-content:start}.rules8 label{display:grid;font-size:12px;gap:4px;flex:1 1 105px}.rules8 input{color:var(--ink);background:var(--sub);padding:9px;border-radius:7px;border:1px solid var(--hair);width:100%;font:inherit}
.canada8>div{display:flex;background:white;align-items:center}.canada8 .plume8{width:80%;position:relative;aspect-ratio:2}.plume8 svg,.plume8 img{position:absolute;width:100%;height:100%;inset:0}.plume8 svg{z-index:1}.canada8>div>img{width:20%}
@container(max-width:760px){.grid8{grid-template-columns:1fr;gap:10px}.lab8 .calendar8 button{padding:4px 1px;white-space:normal}.rail8>div{position:sticky;left:0;background:var(--paper)}}
@container(max-width:480px){.calendar8{grid-template-columns:repeat(4,minmax(0,1fr))}.lab8 .line{flex-wrap:wrap}.lab8 .line b{max-width:100%}}

.route8{border-top:1px solid var(--hair);padding:12px 0;overflow-wrap:anywhere}.route8 label{display:inline-block;margin:6px;max-width:100%}.route8 select,.route8 input[type=number]{display:block;color:var(--ink);background:var(--paper);border:1px solid var(--hair);padding:6px;border-radius:8px;max-width:100%}.route8 input{accent-color:var(--accent)}
@media(prefers-reduced-motion:reduce){.lab8 *{animation:none!important;transition:none!important}}
.activity9{padding:clamp(12px,2cqw,24px);border-bottom:1px solid var(--hair)}
.brief9{isolation:isolate;position:relative;padding:clamp(15px,2.1cqw,32px);color:var(--ink);overflow:hidden;background:linear-gradient(105deg,var(--paper) 26%,color-mix(in srgb,var(--accent) 10%,var(--paper)));border-bottom:1px solid var(--hair)}
.brief9:before{content:'';position:absolute;pointer-events:none;inset:0;z-index:-1;background:repeating-radial-gradient(ellipse at 91% 115%,transparent 0 23px,var(--hair) 24px,transparent 25px 42px);mask-image:linear-gradient(90deg,transparent 25%,black);opacity:.55}
.brief9 h2{font-size:clamp(19px,2.2cqw,32px);line-height:1.21;max-width:35em;letter-spacing:-.028em;margin:12px 0 22px;text-wrap:balance}
.tiles9,.rooms9{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(6px,1cqw,16px);margin:12px 0 18px}
.rooms9{grid-template-columns:repeat(auto-fit,minmax(min(100%,214px),1fr))}
.tiles9>div,.tiles9 button{position:relative;display:grid;justify-items:start;text-align:left;gap:6px;white-space:normal;color:var(--ink);padding:clamp(9px,1.35cqw,22px);border-radius:var(--ha-card-border-radius,16px);border:1px solid var(--hair);background:color-mix(in srgb,var(--paper) 85%,transparent);min-width:0;overflow-wrap:anywhere}
.tiles9 button:hover{border-color:var(--accent);background:var(--sub)}
.tiles9 strong,.rooms9 strong{font-size:clamp(24px,2.6cqw,44px);line-height:1.07;letter-spacing:-.03em;font-variant-numeric:tabular-nums;color:var(--aqua)}
.tiles9 button:first-child strong{color:color-mix(in srgb,var(--warning-color,#e98524) 68%,var(--ink))}
.stamp9,.evo9 small,.tiles9 small{display:block}
.screen9{padding:clamp(18px,3cqw,45px)}.screen9 h2{font-size:clamp(26px,3.5cqw,58px)}.screen9 .tiles9 strong{font-size:clamp(32px,5cqw,82px)}.screen9 .mast8:first-child{font-size:clamp(15px,2cqw,30px)}
.screen9 .eyebrow,.screen9 .stamp9{font-size:clamp(15px,2cqw,26px)}
.wall9 .command,.wall9 .body aside,.wall9 #health,.wall9 #evidence,.wall9 footer{display:none}
.wall9 .body{grid-template-columns:1fr}
.invest9{background:var(--sub);border:1px solid var(--hair);padding:14px;border-radius:var(--ha-card-border-radius,14px);margin:12px 0}
.scroll9{max-height:380px;overflow:auto}
.evo9{display:grid;grid-template-columns:1fr 1fr 1fr;align-items:center;gap:12px;border-top:1px solid var(--hair);padding:12px 0;overflow-wrap:anywhere}
.bars9{display:flex;gap:4px}.bars9 span{border-radius:5px;flex:1;text-align:center;padding:6px 1px;background:linear-gradient(0deg,color-mix(in srgb,var(--accent) 36%,transparent) var(--v),var(--sub) var(--v))}
.atlas9 svg{background:var(--sub);width:100%;border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,14px)}
.atlas9 path{stroke:var(--paper);stroke-width:.22;fill:var(--hair);cursor:pointer}.atlas9 .yes9{fill:var(--aqua)}.atlas9 .picked9,.atlas9 path:hover{fill:var(--warning-color,#ea8725);stroke:var(--ink);stroke-width:.55}
.atlas9 select{width:100%;max-width:100%}
@container(max-width:680px){.tiles9{grid-template-columns:repeat(2,minmax(0,1fr))}.evo9{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.evo9>div:first-child{grid-column:1/-1}.brief9 .mast8{row-gap:8px}.screen9 .tiles9 button{min-height:104px}}
@media(forced-colors:active){.atlas9 .yes9{fill:LinkText}.atlas9 .picked9{fill:Highlight}.brief9 button{border:1px solid ButtonText}}


ha-card.mode-auto{font-family:var(--ha-font-family-body,var(--paper-font-body1_-_font-family,inherit));--accent:var(--primary-color,#087f74);--amber:var(--warning-color,#e68924);--aqua:var(--success-color,var(--accent));--hair:var(--divider-color,color-mix(in srgb,var(--ink) 15%,transparent));border:var(--ha-card-border-width,1px) solid var(--ha-card-border-color,var(--hair));box-shadow:var(--ha-card-box-shadow,none)}
ha-card.mode-auto :is(input,select,option,textarea){background:var(--input-fill-color,var(--paper));color:var(--input-ink-color,var(--ink));accent-color:var(--accent)}
ha-card :is(h1,h2,h3,.brand,.num){font-family:var(--ha-font-family-heading,inherit)}
ha-card :is(button,a,input,select,summary):focus-visible{outline:3px solid var(--accent);outline-offset:-3px}
.focus10,.line10,.pill10,.hero10{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.focus10{padding:12px 18px;justify-content:space-between;--status:var(--accent);background:linear-gradient(105deg,color-mix(in srgb,var(--status) 9%,transparent),transparent 70%);border-bottom:1px solid var(--hair)}
.focus10.level-watch{--status:var(--amber)}.focus10.level-alarm,.focus10.level-priority{--status:var(--error-color,#f15e45)}.focus10.level-incomplete{--status:var(--muted)}
.line10 strong{font-size:16px}.line10>span{font-size:12px;color:var(--muted)}.line10 button{font-size:12px}
.pill10{padding:6px 10px;gap:8px;border:1px solid color-mix(in srgb,var(--status) 50%,transparent);border-radius:30px;background:color-mix(in srgb,var(--status) 12%,var(--paper));font-weight:750;font-size:12px;letter-spacing:.08em;text-transform:uppercase}
.pill10 i{display:inline-block;border-radius:100%;height:9px;width:9px;background:var(--status);box-shadow:0 0 0 4px color-mix(in srgb,var(--status) 16%,transparent)}
.hero10{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);align-items:stretch;padding:14px 16px 0;gap:14px}
.hero10>*{min-width:0}.hero10 .ops7{margin:0;padding:14px 18px;gap:8px;grid-template-columns:1fr 86px;grid-template-rows:auto auto}
.hero10 .opScope{grid-row:1;grid-column:2;width:86px;height:86px;display:block}
.hero10 .opMetric strong,.hero10 .opLead h2{font-size:clamp(18px,2.1cqw,28px)}
.hero10 .opActions{display:grid;gap:4px}
.hero10 .brief9{padding:16px 18px;border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,16px);align-content:center}
.hero10 .brief9 h2{font-size:clamp(17px,1.7cqw,25px);margin:8px 0;letter-spacing:-.025em}
.hero10 .tiles9{margin:12px 0 8px;gap:6px}
.hero10 .tiles9 button{border:0;background:var(--sub);min-height:60px;gap:1px;padding:9px 10px}
.hero10 .tiles9 strong{font-size:clamp(19px,2.1cqw,29px)}
.hero10 .tiles9 span{font-size:12px}
.hero10 .stamp9{display:inline;font-size:12px;margin-left:5px}
.hero10 .brief9>small{display:none}
.hero10 .brief9 .mast8{gap:4px 12px}
.hero10 .brief9 .mast8>div:first-child{display:none}
.hero10 .brief9 .mast8 button{font-size:12px;padding:4px 10px;min-height:30px}
.view-overview .body{margin-top:14px}
.view-overview .strip.device{margin:10px 16px 0;min-height:34px}
.why10,.forecast10,.film10{padding:16px;margin:14px 16px;border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,16px);background:linear-gradient(135deg,var(--sub),transparent)}
.film10{margin:0;border-radius:0;border:0;border-top:1px solid var(--hair)}
.spark10{display:block;width:100%;height:60px;margin:6px 0;background:var(--sub);border-radius:8px}
.why10 .rooms9{grid-template-columns:repeat(auto-fit,minmax(min(100%,245px),1fr))}
.forecast10{order:2}.ribbon10{display:grid;grid-template-columns:repeat(48,minmax(0,1fr));gap:2px;margin-top:12px}
.ribbon10 button{height:80px;position:relative;border:0;border-radius:5px 5px 0 0;min-width:0;padding:0;border-bottom:4px solid var(--aqua)}
.ribbon10 span{font-size:10px;position:absolute;top:2px;left:0}.ribbon10 i{position:absolute;inset:auto 0 0;height:calc(var(--pc) * .72);background:color-mix(in srgb,var(--accent) 56%,transparent);border-radius:4px 4px 0 0}
.ribbon10 .align{border-color:var(--amber)}.ribbon10 .align i{background:var(--amber)}.ribbon10 .gap{border-color:var(--muted);background:repeating-linear-gradient(45deg,transparent 0 3px,var(--sub) 3px 6px)}
.ribbon10 button:hover,.ribbon10 button:focus-visible{background:var(--hair)}
.reel10{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px}.reel10 button{font-size:12px;min-height:32px;flex:1}
#opacity10 label{display:grid;gap:6px;font-size:12px}#opacity10 input{width:100%}
.view-overview .body .map{min-height:360px;height:clamp(360px,42cqw,510px)}
.view-overview.wall9 .map{height:clamp(390px,53vh,850px)}
.compact10 .body{grid-template-columns:minmax(0,1fr)}.compact10 .hero10{grid-template-columns:1fr}
.compact10 .body .map{height:350px;min-height:300px}
.compact10 .hero10 .ops7{grid-template-columns:1fr auto}.compact10 .hero10 .opScope{display:none}
.compact10 .hero10 .opActions{display:flex}
@container(max-width:930px){
 .hero10{grid-template-columns:1fr;padding:10px 12px 0;gap:10px}.hero10 .ops7{grid-template-columns:minmax(0,1fr) auto auto;padding:12px;grid-template-rows:auto}
 .hero10 .opScope{display:none}.hero10 .brief9{padding:10px 14px}.hero10 .opLead h2{margin:3px 0}.hero10 .opActions button{min-height:32px}
}
@container(max-width:620px){
 .focus10{gap:5px;padding:10px 12px}.line10{gap:6px 10px;justify-content:space-between;width:100%}.line10>span{font-size:11px}.hero10{gap:8px;padding:10px 9px 0}
 .hero10 .ops7{grid-template-columns:minmax(0,1fr) auto;grid-row:1;padding:10px 12px;gap:6px}
 .hero10 .opActions{display:flex;grid-column:1/-1}
 .hero10 .tiles9{grid-template-columns:1fr 1fr;margin-top:6px;gap:4px}
 .hero10 .tiles9 button{grid-template-columns:auto 1fr;align-items:center;gap:8px;padding:8px;min-height:48px}
 .hero10 .tiles9 span{font-size:11px}
 .hero10 .brief9 h2{font-size:16px}
 .hero10 .brief9 .mast8{font-size:11px}.hero10 .brief9 .mast8 small{display:none}
 .hero10 .stamp9{margin:0}
 .view-overview .body .map{min-height:300px;height:45vh}
 .view-overview .strip.device{margin:8px 9px 0}.why10,.forecast10{padding:12px;margin:10px 9px}
 .ribbon10{gap:1px}.ribbon10 span{font-size:9px}
 .view-overview .command{order:3}
}
@media(forced-colors:active){.ribbon10 button,.line10 button,.pill10{border:1px solid ButtonText}.ribbon10 .align{border-bottom:5px solid Highlight}}
@media(prefers-reduced-motion:no-preference){.film10 .mast8{animation:fwg-enter .22s ease-out}.map .pin{transition:box-shadow .18s ease}.ribbon10 button{transition:background .2s}}
@keyframes fwg-enter{from{opacity:.4;transform:translateY(3px)}to{opacity:1;transform:none}}
.no-animation *{animation:none!important;transition:none!important}

.hero10 .tiles9 button strong,.rooms9 article strong{color:color-mix(in srgb,var(--accent) 37%,var(--ink))}
.hero10 .tiles9 button:first-child strong{color:color-mix(in srgb,var(--amber) 52%,var(--ink))}
.hero10 .tiles9 button:hover{outline:1px solid var(--accent)}
.change10{display:flex;gap:4px 10px;flex-wrap:wrap;font-size:12px;color:var(--ink);margin-top:6px}.change10 small{color:var(--muted)}
.theatre10>.body{grid-template-columns:1fr;order:0}.theatre10>.body aside,.theatre10>.hero10,.theatre10>.command,.theatre10>.stats,.theatre10>.forecast10{display:none}
.theatre10>.body .map,:host(:fullscreen) .theatre10>.body .map{height:clamp(300px,55vh,940px);min-height:300px}
.theatre10>.body .reel10 button{min-height:42px}
@container (max-width:620px){.hero10 .brief9{padding:10px}.change10 small{font-size:11px}.hero10 .brief9 .mast8 button{min-height:38px}.reel10 button{min-width:42%;min-height:40px}.compact10 .hero10 .opActions{grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media(forced-colors:active){.map .pin,.agencyPin{border:2px solid CanvasText}.map .pin.chosen{outline:3px solid Highlight}.spark10 path{stroke:CanvasText}}
ha-card.view-overview .body{order:0}.view-timeline .scene .playback{order:1}.deck11,.screen11{margin:12px 16px;padding:14px 16px;border-radius:var(--ha-card-border-radius,16px);border:1px solid var(--hair);background:linear-gradient(110deg,color-mix(in srgb,var(--accent) 8%,transparent),transparent 64%),var(--sub);overflow-wrap:anywhere;min-width:0}
.deck11 .line{flex-wrap:wrap}.deck11 h2{margin:0 0 6px;letter-spacing:-.04em;font-size:19px}.deck11 details{padding:9px 0;border-top:1px solid var(--hair)}.deck11 summary{cursor:pointer;font-weight:600}.deck11 input,.deck11 select{background:var(--sub);color:var(--ink);border:1px solid var(--hair);border-radius:9px;min-width:0;max-width:100%;padding:9px;font:inherit}.deck11 option{background:var(--paper,var(--card-background-color,Canvas));color:var(--ink)}
.bar11,.screen11,.trace11,.cells11{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.bar11 h2{margin-right:auto}.screen11{gap:12px;justify-content:space-between;padding:12px 16px}.screen11 strong,.screen11 b{display:block}.screen11 strong{font-size:clamp(16px,1.7cqw,23px);letter-spacing:-.035em}.screen11 button.trace11{border:none;background:none;gap:4px 10px;padding:4px;font-size:12px;justify-content:flex-start}.trace11 span{display:flex;align-items:center;gap:4px}.trace11 i{border-radius:50%;display:inline-block;width:9px;height:9px;border:1px solid var(--muted)}.trace11 .lit i{background:var(--amber);border-color:transparent;box-shadow:0 0 0 3px color-mix(in srgb,var(--amber) 13%,transparent)}.trace11 .unknown i{border-style:dashed}.screen11>button:last-child{background:var(--ink);color:var(--paper,var(--card-background-color,Canvas));border-radius:30px;padding:10px 15px}
.cells11{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(210px,100%),1fr));align-items:stretch;margin-top:10px}.cells11 article,.entry11{background:var(--sub);border:1px solid var(--hair);padding:12px;border-radius:12px;min-width:0}.scroll11{max-height:320px;overflow:auto;overscroll-behavior:contain;margin-top:8px}.scroll11>button{display:block;width:100%;border:0;border-left:3px solid var(--accent);text-align:left;margin:4px 0}.scroll11>button b{margin-right:10px}.scroll11>button.heat{border-color:var(--amber)}.scroll11>button.agency{border-color:var(--error-color,var(--amber))}.scroll11>button.phone{border-color:var(--muted)}
.playback .deck11{margin:0;border:0;border-top:1px solid var(--hair);border-radius:0}.playback .bar11 button{font-size:12px}.playback .bar11{margin-bottom:10px}.view-overview .panel .screen11{margin:0}
ha-card:not(.theatre10):not(.wall9).tall11 .body .map{height:clamp(400px,56vh,750px)}ha-card:not(.theatre10):not(.wall9).short11 .body .map{height:310px;min-height:260px}
ha-card.dense11 .hero10 .brief9,ha-card.dense11 .ops7,ha-card.dense11 .panel{padding:10px}ha-card.dense11 .deck11,ha-card.dense11 .screen11{padding:8px;margin-block:6px}.view-overview .scene{box-shadow:0 10px 35px color-mix(in srgb,var(--ink) 6%,transparent)}
@container (min-width:950px){.view-overview .hero10 .brief9,.view-overview .hero10 .ops7{padding:13px 16px}.view-overview .tiles9 button{min-height:48px;padding:5px 9px}.view-overview .hero10 .tiles9{margin:6px 0}.view-overview .hero10 h2{margin:4px 0}}
@container (max-width:760px){.deck11,.screen11{padding:12px;margin:10px}.screen11{display:grid;grid-template-columns:1fr 1fr;gap:7px}.screen11>div:first-child,.screen11 button.trace11{grid-column:1/-1}.screen11 button.trace11{display:grid;grid-template-columns:repeat(3,1fr);width:100%}.screen11 button.trace11>span:last-child{display:none}.screen11>button:last-child{font-size:12px;padding:9px}.deck11 button{min-height:38px}.deck11 .line{gap:4px}.bar11>*{max-width:100%}}

ha-card{--heat12:var(--warning-color,#ee932b);--alert12:var(--error-color,#e45442);--cool12:var(--success-color,#19af96);--edge12:color-mix(in srgb,var(--accent) 35%,var(--ink))}
.out12{display:grid;align-items:center;grid-template-columns:minmax(195px,.83fr) minmax(250px,1.6fr) auto;gap:7px 24px;position:relative;overflow:hidden;margin:12px 16px 0;border-radius:var(--ha-card-border-radius,16px);padding:15px 18px 12px;border:1px solid var(--hair);background:radial-gradient(ellipse at 0% 30%,color-mix(in srgb,var(--accent) 15%,transparent),transparent 67%),linear-gradient(120deg,transparent,var(--sub));isolation:isolate}
.out12:before{content:'';position:absolute;z-index:-1;inset:0;background:repeating-radial-gradient(circle at 48px 42px,transparent 0 14px,color-mix(in srgb,var(--accent) 8%,transparent) 15px,transparent 16px 22px);mask-image:linear-gradient(to right,#000,transparent 46%)}
.lead12,.bar12,.key12,.axis12{display:flex;gap:10px;align-items:center;min-width:0}.bar12,.axis12{justify-content:space-between;flex-wrap:wrap}.lead12 strong{display:block;font-weight:700;font-family:var(--ha-font-family-heading,inherit);line-height:1.17;font-size:clamp(18px,2.15cqw,28px);letter-spacing:-.035em;overflow-wrap:anywhere;margin:3px 0}.bearing12{flex:0 0 64px;width:64px;height:64px;color:var(--edge12);transform:rotate(0deg)}
.m-house .bearing12,.m-system .bearing12{color:var(--alert12)}.m-incidents .bearing12,.m-air .bearing12{color:var(--heat12)}
.key12{grid-column:2/-1;gap:6px 16px;flex-wrap:wrap;font-size:11px;color:var(--muted)}.key12 span:before{content:'';display:inline-block;margin-right:6px;width:9px;height:9px;border-radius:3px;background:var(--heat12)}.key12 span+span:before{background:var(--aqua)}.hours12{min-width:0}.bars12{display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:3px;margin:6px 0 1px}
.bars12 button{background:var(--sub);display:flex;align-items:end;padding:0;border:0;border-radius:4px;min-height:0;height:33px;overflow:hidden;min-width:0;position:relative}
.bars12 button i{display:block;width:100%;border-radius:3px;background:color-mix(in srgb,var(--aqua) 70%,transparent)}
.bars12 .possible{box-shadow:inset 0 3px var(--heat12);background:color-mix(in srgb,var(--heat12) 12%,transparent)}.bars12 .possible i{background:var(--heat12)}.bars12 .void{background:repeating-linear-gradient(125deg,var(--sub) 0 3px,var(--hair) 4px 5px)}.axis12{font-size:10px;color:var(--muted);font-variant-numeric:tabular-nums}
.out12>button{padding:11px 17px;min-height:42px;background:var(--ink);color:var(--paper);border-radius:var(--ha-button-border-radius,12px)}
.out12+.screen11{margin-top:7px;padding-block:9px}.view-air .out12{grid-template-columns:1fr 2fr}.compare12 svg{width:100%;max-height:230px;display:block}
.time12{margin-top:10px}.theme12 .map .pin[data-level=low]:empty{border-radius:5px}.theme12 .map .pin[data-level=high]:empty:after{content:'+';position:absolute;inset:0;display:grid;place-items:center;line-height:1;font-size:12px;color:#171717;font-weight:bold}
.theme12 .pin:focus-visible,.theme12 button:focus-visible,.theme12 select:focus-visible,.theme12 summary:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
.theme12 .map .pin:before{content:'';position:absolute;inset:-6px}
.theme12 .bar12>*{max-width:100%;overflow-wrap:anywhere}.theme12 .bar12 b{font-size:13px}
@container(max-width:950px){.out12{grid-template-columns:1fr 1.6fr;gap:8px 12px}.key12{grid-column:2}.out12>button{grid-column:1;grid-row:2;justify-self:start;min-height:34px;padding:6px 12px}.bearing12{flex-basis:45px;width:45px;height:45px}}
@container(max-width:640px){.out12,.view-air .out12{margin:10px;grid-template-columns:1fr auto;padding:12px;gap:9px}.lead12{gap:7px}.hours12,.key12{grid-column:1/-1}.out12>button{grid-column:2;grid-row:1;max-width:92px;font-size:12px;min-height:42px}.out12 .eyebrow{font-size:10px}.lead12 small{font-size:11px}.key12{font-size:10px}.bars12{gap:2px}.bars12 button{height:29px}.theme12 .time12 button{min-height:42px}.phoneMap12 .screen11{order:1}.phoneMap12 .body{order:0}.phoneMap12 .hero10{order:2}.view-air .lead12{grid-column:1/-1}}
@container(max-width:370px){.bearing12{display:none}.out12 .bar12{gap:3px}.bars12 button{height:25px}.out12{margin-inline:8px}}
@media(forced-colors:active){.bars12 button i{background:ButtonText}.bars12 .possible{outline:1px solid Highlight}.out12{border:1px solid CanvasText}}
.theme12{--r13:var(--ha-card-border-radius,18px);--gap13:var(--grid-card-gap,10px);--shade13:color-mix(in srgb,var(--accent) 7%,var(--paper));--high13:var(--warning-color,#f79539);--heat12:color-mix(in srgb,var(--high13) 85%,var(--ink));--alert12:var(--error-color,#db4545);font-family:var(--ha-font-family-body,var(--paper-font-body1_-_font-family,inherit))}
.theme12 #wind13{max-width:100%;min-width:0;background:var(--paper);color:var(--ink);padding:7px;border:1px solid var(--hair);border-radius:var(--ha-button-border-radius,10px)}
.theme12 .panel13,.theme12 .panel14,.theme12 .out12,.pulse13 button{border-radius:var(--r13);border:var(--ha-card-border-width,1px) solid var(--ha-card-border-color,var(--hair))}
.pulse13{margin:9px 20px;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--gap13)}
.pulse13 button{min-width:0;display:flex;align-items:center;gap:12px;padding:12px 14px;text-align:start;background:linear-gradient(115deg,var(--shade13),var(--paper));font-size:12px;color:var(--muted);line-height:1.4;white-space:normal;overflow-wrap:anywhere}
.pulse13 button:hover{border-color:var(--accent);background:var(--shade13)}
.pulse13 button svg{width:26px;flex:none;stroke:color-mix(in srgb,var(--aqua),var(--ink) 25%);stroke-linecap:round;stroke-linejoin:round;stroke-width:1.7;fill:none}
.pulse13 button.p13-1 svg{stroke:var(--heat12)}
.pulse13 button strong{display:block;color:var(--ink);font-family:var(--ha-font-family-heading,inherit);font-size:clamp(15px,1.6cqw,20px);font-variant-numeric:tabular-nums;letter-spacing:-.025em}
.pulse13 button small{font-size:11px}
.switch13{display:flex;align-items:center;gap:4px;margin-block:6px}
.switch13 button{padding:4px 12px;border:0;background:transparent;font-size:11px;min-height:28px;color:var(--muted)}
.switch13 button[aria-pressed=true]{background:color-mix(in srgb,var(--accent) 14%,var(--paper));color:var(--ink);font-weight:700}
.panel13 article,.compare12 article{background:var(--shade13);border:1px solid var(--hair);border-radius:var(--r13);padding:13px;min-width:0;overflow-wrap:anywhere}
.panel13 select,.panel13 button,.compare12 input{min-width:0;max-width:100%;font:inherit;background:var(--paper);border:1px solid var(--hair);color:var(--ink);padding:8px;border-radius:10px}
.panel13 button[aria-pressed=true]{background:var(--ink);color:var(--paper)}
.panel13 .line,.panel13 label,.compare12 label{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center}
.panel13 article+article{margin-top:5px}.panel13 .cells11 article{margin-top:0}
.theme12 .compare12 svg{max-height:360px;border-radius:12px;background:var(--ocean);display:block;margin-block:9px}
.theme12 .compare12 small{display:block;margin-bottom:8px}
.theme12 :focus-visible{outline:3px solid var(--accent);outline-offset:2px}
@container(max-width:960px){.pulse13{grid-template-columns:repeat(2,minmax(0,1fr))}}
@container(max-width:640px){.pulse13{margin:8px 10px;gap:6px}.pulse13 button{padding:10px;gap:7px;font-size:11px}.pulse13 button svg{width:19px}.pulse13 button small{font-size:10px}.compare12 input{width:100%}.theme12 .compare12{grid-template-columns:1fr}.panel13 .cells11{grid-template-columns:1fr}.theme12 .bars12 button{height:38px}.theme12 .switch13 button{min-height:34px}}
@container(max-width:400px){.pulse13 button svg{display:none}.switch13 button{padding-inline:8px}}
@media(prefers-reduced-motion:reduce){.theme12 *{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
.widgets14{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));align-items:start}.widgets14>*{container-type:inline-size;min-width:0;grid-column:span var(--span14,6);overflow-wrap:anywhere}
.journey14,.at14{overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.journey14 .cells11,.leads14{margin:12px 0}.journey14 article strong{display:block;font-size:1.45em;letter-spacing:-.03em;margin:6px 0}
.band14{display:grid;grid-template-columns:145px 1fr auto;align-items:center;gap:14px;padding-block:7px;font-size:12px}
.band14>div,.leads14 article>div{position:relative;background:color-mix(in srgb,var(--ink) 8%,transparent);height:9px;border-radius:7px;overflow:hidden}
.band14 i,.leads14 i{position:absolute;height:100%;border-radius:7px;background:var(--aqua);inset-block-start:0}
.band14:first-of-type i,.bar12+.band14 i{background:var(--heat12)}
.leads14{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px}.leads14 article{padding:12px;background:color-mix(in srgb,var(--aqua) 6%,var(--paper));border:1px solid var(--hair);border-radius:var(--ha-card-border-radius,12px)}
.leads14 article>div{height:5px;margin:10px 0}.at14{padding:12px;margin-block:12px;background:color-mix(in srgb,var(--aqua) 6%,var(--paper));border-inline-start:3px solid var(--aqua)}
.theme12 .switch13 [data-do=v14-air]{margin-inline-start:auto;background:color-mix(in srgb,var(--heat12) 12%,transparent);color:var(--ink);border:1px solid color-mix(in srgb,var(--heat12) 42%,transparent)}
.theme12 .switch13{flex-wrap:wrap}
@container(max-width:980px){.leads14{grid-template-columns:repeat(3,minmax(0,1fr))}.widgets14>*{grid-column:span 6}}
@container(max-width:640px){.band14{grid-template-columns:1fr auto;gap:5px}.band14>div{grid-column:1/-1;grid-row:2}.leads14 article{padding:7px}.theme12 .switch13 [data-do=v14-air]{margin:0}.journey14 .cells11{grid-template-columns:minmax(0,1fr)}}
@container(max-width:355px){.leads14{grid-template-columns:repeat(2,minmax(0,1fr))}}
.sim15{display:none}@container(max-width:480px){.theme12 header .brand{font-size:14px;gap:4px}.sim15{display:inline;font-size:9px;text-transform:uppercase;letter-spacing:.04em;color:var(--heat12)}}
.drawing15 .pin,.drawing15 .agencyPin,.drawing15 .surface>*:not(canvas){pointer-events:none!important}.drawing15 canvas{cursor:crosshair}.theme12 .drawing15 .pin,.theme12 .drawing15 .agencyPin{opacity:.3}
.theme12 .omitted15{display:none!important}
@container(max-width:480px){.theme12 header{display:grid;grid-template-columns:minmax(0,1.18fr) minmax(0,1fr) auto;gap:7px}.theme12 header .brand{grid-column:1/3;grid-row:1}.theme12 header .tag{display:none}.theme12 header .spacer{display:none}.theme12 header .pill{grid-row:1;grid-column:3;justify-self:end;font-size:9px}.theme12 header select,.theme12 header #space15{width:100%;max-width:100%;min-width:0}.theme12 header #space15{grid-column:2}.theme12 header #place15{grid-column:1;padding-inline:5px;text-overflow:ellipsis}.theme12 header button{grid-column:3;justify-self:end}.theme12 .mark15{opacity:.25}}
.world15{display:grid;grid-template-columns:1.6fr 1fr;gap:16px;align-items:center;margin-block:10px}
#globe15{position:static;height:auto;display:block;width:100%;aspect-ratio:2/1;border-radius:var(--r13);background:radial-gradient(ellipse,color-mix(in srgb,var(--aqua) 12%,var(--paper)),var(--paper));cursor:pointer}
.world15 .cells11{max-height:490px;overflow:auto;grid-template-columns:minmax(0,1fr)}
@container(max-width:800px){.world15{grid-template-columns:minmax(0,1fr)}}
.field15{font-variant-numeric:tabular-nums;overflow-wrap:anywhere;border-radius:var(--r13);background:linear-gradient(125deg,color-mix(in srgb,var(--aqua) 6%,var(--paper)),var(--paper) 48%);border:var(--ha-card-border-width,1px) solid var(--ha-card-border-color,var(--hair))}
.field15 h2{letter-spacing:-.035em}.field15 summary{cursor:pointer;font-weight:600;padding-block:12px}.field15 details{border-top:1px solid var(--hair);margin-top:8px}.field15 strong{display:block;font-size:1.18em;margin-top:6px;color:var(--ink)}
.field15 input,.field15 select,.theme12 #space15{max-width:100%;min-width:0;padding:8px 10px;min-height:36px;border:1px solid var(--hair);border-radius:var(--r13);background:var(--paper);color:var(--ink);font:inherit}.theme12 #space15{max-width:145px;font-size:12px}.field15 .bar12{flex-wrap:wrap;gap:8px}.field15 .bar12 input[type=number]{width:72px}
.facts15{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:var(--gap13);margin-block:14px}
.field15 article{border-radius:var(--r13);background:color-mix(in srgb,var(--aqua) 6%,var(--paper));padding:14px;min-width:0;border:1px solid var(--hair)}
.flag15{background:color-mix(in srgb,var(--heat12) 15%,transparent);padding:6px 12px;border-radius:24px;color:var(--ink);font-size:12px}
.calwrap15{display:grid;grid-template-columns:1.3fr 1fr;gap:16px;align-items:center;margin-block:14px}.cal15{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;text-align:center}.theme12 .cal15 button{padding:2px;border-radius:8px;font-weight:650;min-height:38px;color:var(--ink);background:color-mix(in srgb,var(--heat12) var(--level),var(--paper));border:1px solid var(--hair)}
.theme12 .cal15 button[aria-pressed=true]{outline:2px solid var(--accent);outline-offset:1px}.cal15 button:disabled{opacity:.38}.flow15{width:100%;max-height:166px;color:var(--ink);display:block;margin-block:12px}
.theme12 .out12{position:relative;isolation:isolate;overflow:hidden}.mark15{position:absolute;inset:0 auto 0 0;width:36%;pointer-events:none;mask-image:linear-gradient(90deg,#000,transparent);z-index:-1;opacity:.55;color:var(--aqua)}.mark15 svg{height:100%;width:100%}
.theme12 .lead12 strong{font-weight:750;letter-spacing:-.035em}.theme12 .pulse13 button{position:relative;overflow:hidden;background:linear-gradient(120deg,color-mix(in srgb,var(--aqua) 8%,var(--paper)),var(--paper))}.theme12 .pulse13 button>svg{border-radius:30%;padding:6px;background:color-mix(in srgb,var(--aqua) 10%,transparent);box-sizing:content-box}
.theme12 .pulse13 .p13-1>svg{background:color-mix(in srgb,var(--heat12) 12%,transparent)}.theme12 .screen11{border-radius:var(--r13)}.theme12 .panel,.theme12 .map{border-color:var(--ha-card-border-color,var(--hair))}
@container(max-width:940px){.facts15{grid-template-columns:repeat(3,minmax(0,1fr))}.theme12 #space15{max-width:116px}}
@container(max-width:700px){.calwrap15{grid-template-columns:1fr}.facts15{grid-template-columns:repeat(2,minmax(0,1fr))}.theme12 #space15{max-width:96px;padding-inline:5px}.field15 article{padding:9px}.field15 .cells11{grid-template-columns:minmax(0,1fr)}.mark15{width:80%;opacity:.38}.theme12 .pulse13 button>svg{padding:2px}}
@container(max-width:440px){.cal15{gap:3px}.theme12 .cal15 button{font-size:11px;min-width:0;min-height:34px}.theme12 header{flex-wrap:wrap}.theme12 #space15{max-width:114px}.theme12 .pulse13 button{padding-inline:9px}}
@media(forced-colors:active){.theme12 button{border:1px solid ButtonText}.theme12 .mark15{display:none}}
.theme12 .command16,.theme12 .sync16{position:relative;isolation:isolate;overflow:hidden;border-radius:var(--r13);background:var(--paper);border:1px solid var(--hair);margin:14px 16px 0;line-height:1.5;font-variant-numeric:tabular-nums}
.theme12 .command16{background:radial-gradient(ellipse at 49% 55%,color-mix(in srgb,var(--aqua) 16%,transparent),transparent 65%),var(--paper)}
.command16:before{content:'';position:absolute;inset:0;opacity:.105;z-index:-1;background:repeating-radial-gradient(ellipse 39% 107% at 45% 78%,transparent 0 13px,currentColor 14px,transparent 15px 22px);mask-image:linear-gradient(90deg,transparent 18%,black 46%,transparent 83%)}
.mast16{display:grid;grid-template-columns:minmax(0,1.18fr) minmax(120px,.54fr) minmax(0,1fr);gap:24px;padding:22px;align-items:center}
.mast16>*{min-width:0;overflow-wrap:anywhere}
.theme12 .mast16 h2{font-size:clamp(21px,2.1cqw,38px);line-height:1.14;letter-spacing:-.035em;margin:.25em 0}
.theme12 .mast16 strong span{display:inline-block}.theme12 .mast16 strong{font-size:clamp(17px,1.55cqw,28px);display:block;letter-spacing:-.02em}
.theme12 .instrument16{text-align:center}.instrument16 svg{width:100%;max-width:198px;display:block;margin:auto}
.options16{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin-top:10px}
.theme12 .options16>*{min-width:0;max-width:100%}
.theme12 #open16{font-weight:700}
.theme12 #open16{background:color-mix(in srgb,var(--aqua) 21%,var(--paper));color:inherit;border:1px solid var(--aqua)}
.bars16{display:flex;height:94px;align-items:stretch;gap:2px;border-bottom:1px solid var(--hair);background:repeating-linear-gradient(0deg,transparent 0 22px,var(--hair) 23px)}
.theme12 .bars16 button{position:relative;min-height:0;flex:1;padding:0;margin:0;min-width:0;border:0;background:none;border-radius:2px}
.bars16 button:before{content:'';position:absolute;inset:auto 0 0;height:var(--fill16);background:var(--ink16);border-radius:4px 4px 0 0}
.bars16 button:disabled:before{height:4px;background:currentColor}
.bars16 button:hover:before{background:currentColor}
.flow16{display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:3px;margin:12px 0}
.theme12 .flow16 button{display:grid;padding:4px 0;min-width:0;font-size:11px;place-items:center}
.flow16 span{display:inline-block;font-size:18px}
.theme12 .editor16,.theme12 .maintenance16{border-block-start:1px solid var(--hair);padding:10px 0}
.editor16 input[type=number]{max-width:95px}
.theme12 .sync16{padding:14px;margin:6px 0}
.lane16{display:grid;align-items:center;grid-template-columns:75px minmax(0,1fr) minmax(66px,auto);gap:8px;margin:3px 0}
.lane16>div{position:relative;height:20px;background:color-mix(in srgb,var(--aqua) 9%,transparent);border-radius:3px}
.lane16>div:after,.lane16 i{position:absolute;content:'';top:0;height:100%;width:3px;background:var(--aqua)}
.lane16>div:after{left:var(--cursor);background:currentColor;width:1px}
.lane16:nth-child(2n) i{background:var(--heat12)}
.theme12 .lane16 button{min-height:28px;padding:3px;font-size:11px}
.theme12 .command16 :focus-visible,.theme12 .field15 :focus-visible,.sync16 :focus-visible{outline:2px solid currentColor;outline-offset:2px}
@container(max-width:900px){.mast16{grid-template-columns:minmax(0,1fr) minmax(104px,28%);gap:10px}.scope16{grid-column:1/-1}.bars16{height:60px}.flow16{grid-template-columns:repeat(12,minmax(0,1fr))}}
@container(max-width:520px){.mast16{padding:12px;grid-template-columns:minmax(0,1fr) 90px}.theme12 .command16{margin:10px 9px 0}.theme12 .options16 button,.theme12 .options16 select{padding:7px;font-size:12px}.theme12 .mast16 h2{font-size:19px}.theme12 .sync16{padding:8px}.flow16{grid-template-columns:repeat(8,minmax(0,1fr))}}
@media(prefers-reduced-motion:no-preference){.flow16 span,.bars16 button:before{transition:transform .4s ease,height .4s ease}}
.theme12 nav.nav17{display:flex;gap:6px;align-items:stretch;padding:0 14px;background:var(--paper);border-bottom:1px solid var(--hair);overflow:visible}
.nav17>div{display:flex;flex:1 1 auto;min-width:0}
.theme12 .nav17 button{flex:1 1 auto;min-width:0;gap:5px;font-size:clamp(11px,1cqw,15px);white-space:normal;overflow-wrap:anywhere}
.theme12 .prime17 button{font-weight:700}.theme12 .more17{flex:0 1 38%;border-left:1px solid var(--hair)}
.theme12 .more17 button{font-size:12px}.theme12 .more17 svg{display:none}
.theme12 .nav17 button[aria-pressed=true],.theme12 .panel17 button[aria-pressed=true]{box-shadow:inset 0 -3px var(--aqua);background:var(--shade13);color:var(--ink)}
.metrics17{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--hair);border-block:1px solid var(--hair)}
.theme12 .metrics17 button{border:0;border-radius:0;background:var(--paper);color:var(--ink);text-align:start;padding:14px clamp(12px,1.8cqw,28px);overflow-wrap:anywhere;white-space:normal;line-height:1.45}
.theme12 .metrics17 button:hover{background:var(--shade13)}
.theme12 .metrics17 strong,.theme12 .panel17 strong{font-size:clamp(18px,1.75cqw,30px);letter-spacing:-.035em;display:block}
.theme12 .metrics17 small:first-child{font-size:11px;font-weight:700;letter-spacing:.065em;text-transform:uppercase}
.basis17{padding:10px 18px}.basis17 summary,.panel17 summary{cursor:pointer;font-weight:600;line-height:1.5}
.theme12 .panel17{background:linear-gradient(115deg,var(--shade13),var(--paper) 60%);font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.theme12 .panel17 h2{letter-spacing:-.03em;font-size:clamp(20px,1.85cqw,32px);margin:3px 0 14px}
.theme12 .panel17 h3{margin:4px 0 10px}
.grid17{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:var(--gap13);margin-block:10px}
.grid17>*{min-width:0}.theme12 .panel17 article{display:block;background:var(--paper);border-radius:var(--r13);border:1px solid var(--hair);padding:14px}
.panel17 article+article:not(.grid17>*){margin-top:8px}.panel17 details{padding:12px 0;border-top:1px solid var(--hair)}
.theme12 .panel17 progress{display:block;width:100%;accent-color:var(--aqua);margin:6px 0}
.range17{height:10px;background:repeating-linear-gradient(90deg,var(--hair) 0 1px,transparent 1px 12.5%),var(--shade13);position:relative;border-radius:6px;margin:10px 0}
.range17 i{position:absolute;border-radius:6px;inset-block:0;background:linear-gradient(90deg,var(--heat12),var(--aqua))}
.bins17{display:flex;height:60px;align-items:end;gap:4px;margin:10px 0}
.bins17 i{flex:1;background:linear-gradient(var(--heat12),var(--shade13));border-radius:4px}
.flow17{position:absolute;inset:0;pointer-events:none;width:100%;height:100%;color:var(--aqua);opacity:.56;overflow:hidden}
@media(prefers-reduced-motion:no-preference){.theme12:not(.no-animation) .flow17 path{animation:stream17 var(--rate17) linear infinite}}
@keyframes stream17{to{stroke-dashoffset:-100}}
.theme12 .nav17 button:focus-visible,.theme12 .metrics17 button:focus-visible{outline-offset:-4px;outline:2px solid currentColor}
@container(max-width:1120px){.theme12 nav.nav17{flex-direction:column;gap:0;padding:0 5px}.theme12 .more17{border-left:none;border-top:1px solid var(--hair)}.theme12 .nav17 button{flex:1 1 0;min-height:42px;padding:6px 2px}.theme12 .prime17 button{flex-direction:column;font-size:12px}}
@container(max-width:620px){.theme12 .nav17{position:sticky;top:0}.theme12 .nav17 button{font-size:10px;min-height:44px}.theme12 .prime17 svg{width:18px}.metrics17{grid-template-columns:1fr 1fr}.theme12 .metrics17 button{padding:10px}.theme12 .metrics17 small{font-size:10px}.theme12 .basis17{font-size:12px}.theme12 .panel17 article{padding:10px}.theme12 .panel17 .line,.theme12 .basis17 .line{flex-wrap:wrap;gap:4px}}
@container(min-width:2100px){.theme12 .panel17,.theme12 .command16{padding:clamp(12px,1cqw,32px)}.theme12 .grid17{grid-template-columns:repeat(auto-fit,minmax(540px,1fr))}}
.dock17{display:none}
@container(max-width:680px){.theme12 .dock17{display:flex;order:25;justify-content:space-evenly;gap:3px;background:var(--paper);padding:7px 4px max(7px,env(safe-area-inset-bottom,0px));border-top:1px solid var(--hair)}.theme12 .dock17 button{font-size:11px;flex:1;min-width:0;white-space:normal;padding:4px 1px;overflow-wrap:anywhere}.theme12 .dock17 button[aria-pressed=true]{background:var(--shade13);border-color:var(--aqua)}}
`;
