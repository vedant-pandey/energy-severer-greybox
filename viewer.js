'use strict';
const S=window.Scene,{v,add,sub,mul,dot,cross,len,unit,mix,mixv,clamp,smooth,pulse}=S;
const $=id=>document.getElementById(id),film=$('film'),ctx=film.getContext('2d'),map=$('minimap').getContext('2d');
const W=film.width,H=film.height,near=.12;
let frame=0,playing=false,anchor=0,anchorFrame=0,faces=[],cam,right,up,forward,focal,state;
const rgb=(a)=>'rgb('+a.map(x=>Math.round(clamp(x,0,255))).join(',')+')';
const color=(base,k=1)=>rgb(base.map(x=>x*k));
function view(p){let d=sub(p,cam);return [dot(d,right),dot(d,up),dot(d,forward)]}
function point(p){let q=view(p);return q[2]>near?[W/2+q[0]*focal/q[2],H/2-q[1]*focal/q[2],q[2]]:null}
function poly(points,fill,stroke=null,alpha=1){
 let a=points.map(view),b=[];for(let i=0;i<a.length;i++){let x=a[i],y=a[(i+1)%a.length];if(x[2]>=near)b.push(x);if((x[2]>=near)!==(y[2]>=near))b.push(mixv(x,y,(near-x[2])/(y[2]-x[2])));}
 if(b.length<3)return;let pts=b.map(q=>[W/2+q[0]*focal/q[2],H/2-q[1]*focal/q[2]]);faces.push({pts,z:b.reduce((s,q)=>s+q[2],0)/b.length,fill,stroke,alpha});
}
function shade(base,normal){const sun=unit(v(-.65,.75,-.25));let k=.46+.42*Math.max(0,dot(normal,sun))*state.sunlight+.17*state.sunlight+.15*Math.max(0,dot(normal,v(.7,.7,0)))*(1-state.sunlight);return color(base,k)}
function box(c,size,base,yaw=0){let [x,y,z]=size.map(a=>a/2),cos=Math.cos(yaw),sin=Math.sin(yaw);let p=[[-x,-y,-z],[x,-y,-z],[x,y,-z],[-x,y,-z],[-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z]].map(q=>add(c,v(q[0]*cos-q[2]*sin,q[1],q[0]*sin+q[2]*cos)));for(const ix of [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]){let a=ix.map(j=>p[j]),n=unit(cross(sub(a[1],a[0]),sub(a[2],a[0])));if(dot(n,sub(cam,a[0]))>0)poly(a,shade(base,n),'#10171866');}}
function tube(a,b,r,base,glow=false,sides=8){let d=unit(sub(b,a)),u=unit(cross(d,Math.abs(d[1])>.9?v(1,0,0):v(0,1,0))),w=cross(d,u);if(len(sub(a,b))<.0001)return;
let c=Array.from({length:sides},(_,i)=>mul(add(mul(u,Math.cos(i*Math.PI*2/sides)),mul(w,Math.sin(i*Math.PI*2/sides))),r));
for(let i=0;i<sides;i++){let j=(i+1)%sides;poly([add(a,c[i]),add(a,c[j]),add(b,c[j]),add(b,c[i])],glow?rgb(base):shade(base,unit(add(c[i],c[j]))),null,glow?.75:1)}poly(c.map(q=>add(a,q)),rgb(base));poly(c.map(q=>add(b,q)),rgb(base));}
function disc(c,r,fill,alpha=1){poly(Array.from({length:28},(_,i)=>add(c,v(r*Math.cos(i*2*Math.PI/28),0,r*Math.sin(i*2*Math.PI/28)))),fill,null,alpha)}
function label(p,text,col){const q=point(p);if(!q)return;ctx.save();ctx.font='bold 13px system-ui';const width=ctx.measureText(text).width+16;ctx.fillStyle='#0d171fbd';ctx.fillRect(q[0]-width/2,q[1]-15,width,23);ctx.fillStyle=col;ctx.textAlign='center';ctx.fillText(text,q[0],q[1]+1);ctx.restore()}
function terrain(){
 // Floor is rendered as horizontal polygons with near-plane clipping.
 const grass=mixv([28,45,48],[87,109,65],state.sunlight);
 poly([v(-150,0,-150),v(150,0,-150),v(150,0,150),v(-150,0,150)],rgb(grass));
 // Broken tile ring; 2 m modular stone paving.
 for(let i=0;i<15;i++)for(let j=0;j<15;j++){
  let x=i*2-14,z=j*2-14,damaged=state.ruin*(Math.abs(z)>2&&Math.abs(z)<10&&Math.abs(x)<12?1:0),seed=(i*73+j*37)%11;
  let dy=damaged*(seed%5)*.06,base=[143+seed*2,148+seed*2,142+seed*2];box(v(x,.25-dy,z),v(1.97,.5,1.97),base,0);
  if(damaged>.6&&seed%4===0)box(v(x+.5,.46+dy,z-.42),v(.65,.35,.55),[118,126,120],seed*.75);
 }
 box(v(-8,1,-5),v(1,1,1),[206,196,164]);
 // distant low-poly hills and a few distinct stone markers for parallax
 for(let i=0;i<28;i++){let a=i*2*Math.PI/28,r=78+(i*17%29),x=r*Math.cos(a),z=r*Math.sin(a);let c=v(x,0,z),p=v(x,5+(i*19%8),z);let a1=v(x-12,0,z-10),a2=v(x+16,0,z-7),a3=v(x+7,0,z+13),a4=v(x-15,0,z+8);for(let [a,b] of [[a1,a2],[a2,a3],[a3,a4],[a4,a1]])poly([a,b,p],color(grass,.63+i%3*.08))}
}
function fighter(base,h,other,hero){
 let d=unit(v(other[0]-base[0],0,other[2]-base[2])),side=cross(v(0,1,0),d),yaw=Math.atan2(-d[0],d[2]);let e=state.event?.[2],phase=state.phase,active=['melee','air','finish'].includes(e),a=active?Math.sin(phase*12*Math.PI):0;
 let down=hero?0:state.down, col=hero?[88,146,190]:[136,167,112],dark=hero?[48,75,106]:[78,103,80],skin=[180,184,174];
 const local=(x,y,z)=>add(base,add(add(mul(side,x*h),v(0,y*h*(1-down*.67),0)),mul(d,(z+down*y*.65)*h)));
 disc(v(base[0],.514,base[2]),h*.28,'#101b20',.48);
 let hip=local(0,.49,0),chest=local(0,.72,0),head=local(0,.9,0);
 box(hip,v(h*.27,h*.16,h*.17),dark,yaw);box(chest,v(h*.32,h*.31*(1-down*.65),h*.19),col,yaw);box(head,v(h*.17,h*.20,h*.17),skin,yaw);
 for(let s of [-1,1]){let knee=local(s*.095,.265,.08+a*s*.12),foot=local(s*.10,.045,-a*s*.14);tube(local(s*.085,.49,0),knee,h*.062,dark);tube(knee,foot,h*.05,col);box(foot,v(h*.12,h*.09,h*.20),dark,yaw)}
 let grip;
 for(let s of [-1,1]){
 let shoulder=local(s*.18,.83,0),elbow=local(s*.23,.65,.10+a*s*.05),hand=local(s*.20,.55,.17);
 if(hero&&s===1){let block=['blast','cut','beam','melee','finish','air'].includes(e);let ready=state.t>=36&&state.t<291;let lift=block? .15+.08*Math.sin(phase*Math.PI*4):0;hand=local(.21,.55+lift,ready?.28:-.13);if(block)elbow=local(.24,.71,.15);grip=hand;}
 if(!hero&&(['charge','blast','beam','cut'].includes(e)||active)){hand=local(s*.15,.7+Math.sin(phase*3)*.05,.36+active*a*.12)}
 tube(shoulder,elbow,h*.045,col);tube(elbow,hand,h*.039,dark);box(hand,v(h*.075,h*.075,h*.075),skin,yaw)
 }
 if(hero&&grip){let block=['blast','cut','beam','melee','finish','air'].includes(e),swing=block?Math.sin(phase*Math.PI*6)*.65:0;let axis=unit(add(v(0,state.t<36||state.t>291?-.75:.92,0),add(mul(d,state.t<36?-.45:.18+swing),mul(side,swing+.1))));const tip=add(grip,mul(axis,1.25));tube(grip,tip,.032,[205,224,230],block,5);tube(add(grip,mul(side,-.11)),add(grip,mul(side,.11)),.032,[183,154,82]);return {grip,tip}}
 return null;
}
function effects(sword){
 const e=state.event?.[2];if(!e||!sword)return;let a=add(state.rival,v(0,1.45,0)),b=sword.grip,d=unit(sub(b,a)),side=unit(cross(v(0,1,0),d));
 function ray(x,y,r){tube(x,y,r,[81,230,200],true,10);tube(x,y,r*.40,[218,255,227],true,8)}
 if(e==='beam'){const intensity=smooth(state.phase*5)*(1-smooth((state.phase-.9)*10));ray(a,b,.45*intensity+.08);if(state.phase>.12){for(let j of [-1,1])ray(b,add(b,add(mul(d,23),mul(side,j*9))),.25*intensity+.05)}}
 if(e==='blast'||e==='cut'){let p=(state.phase*(e==='cut'?3:1))%1;if(p<.75){let q=mixv(a,b,p/.75);ray(add(q,mul(d,-.9)),q,.18)}else if(e==='cut'){for(let j of [-1,1])ray(b,add(b,add(mul(d,(p-.75)*20),mul(side,j*(p-.75)*12))),.12)}}
 if(e==='charge'){let r=.45+.65*state.phase;for(let j=0;j<8;j++){let ang=j*Math.PI/4+state.t;let q=add(a,v(r*Math.cos(ang),.22*Math.sin(ang*2),r*Math.sin(ang)));ray(q,add(a,v(0,.1,0)),.035)}disc(v(state.rival[0],.53,state.rival[2]),r*1.5,'#7cf3b5',.18)}
 if(e==='finish'){ray(sword.grip,sword.tip,.10);let k=pulse(state.phase,0,1);disc(v(state.hero[0],.55,state.hero[2]),.4+2*k,'#9fe9dc',.23)}
}
function scene(){
 state=S.sample(frame);cam=state.camera;forward=unit(sub(state.look,cam));right=unit(cross(forward,v(0,1,0)));up=cross(right,forward);focal=W*state.lens/36;faces=[];
 let day=state.sunlight,tw=state.twilight;
 let g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,rgb(mixv([12,22,45],[76,129,175],day)));g.addColorStop(.6,rgb(add(mixv([51,66,98],[235,183,112],day),v(tw*24,0,0))));g.addColorStop(1,rgb(mixv([20,30,44],[170,169,111],day)));ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
 let sun=point(add(cam,v(-55,15-26*(state.t/300),110))),moon=point(add(cam,v(80,30,-110)));
 if(sun&&day>.02){ctx.fillStyle='rgba(255,216,139,'+day+')';ctx.beginPath();ctx.arc(sun[0],sun[1],Math.min(80,4300/sun[2]),0,Math.PI*2);ctx.fill()}
 if(moon){ctx.fillStyle='rgba(223,235,249,'+(1-day)*.9+')';ctx.beginPath();ctx.arc(moon[0],moon[1],Math.min(45,3000/moon[2]),0,Math.PI*2);ctx.fill()}
 terrain();let sword=fighter(state.hero,1.75,state.rival,true);fighter(state.rival,2.13,state.hero,false);effects(sword);
 faces.sort((a,b)=>b.z-a.z);for(let f of faces){ctx.globalAlpha=f.alpha;ctx.beginPath();f.pts.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fillStyle=f.fill;ctx.fill();if(f.stroke){ctx.strokeStyle=f.stroke;ctx.lineWidth=.8;ctx.stroke()}}ctx.globalAlpha=1;
 if($('labels').checked){label(add(state.hero,v(0,2.03,0)),'1.75 m · Blade wielder','#a9d7ff');label(add(state.rival,v(0,2.4*(1-state.down*.6),0)),'2.13 m · Opponent','#c0e1a1');label(v(-8,1.7,-5),'1 m cube','#ede0ba')}
 const timecode=[0,Math.floor(state.t/60),Math.floor(state.t%60),frame%24].map(x=>String(x).padStart(2,'0')).join(':');$('tc').textContent=timecode;$('frame').textContent=String(frame).padStart(4,'0')+' / 7199';$('lens').textContent=state.lens.toFixed(1)+' mm';$('height').textContent=cam[1].toFixed(1)+' m';$('range').textContent=state.r.toFixed(1)+' m';$('shotBadge').textContent='0'+(state.shot+1)+' / 04';$('lightBadge').textContent=state.t<115?'Golden hour':state.t<165?'Sunset':state.t<228?'Twilight':'Moonlight';$('shotName').textContent=S.shots[state.shot].name;$('lesson').textContent=S.shots[state.shot].lesson;$('caption').textContent=state.event?.[3]||['Approach across the tournament platform.','The two fighters reset their stance.','The arena bears the impact of the split attack.','Silence returns to the ruined arena.'][state.shot];$('scrub').value=frame;
 [...$('segments').children].forEach((e,i)=>e.classList.toggle('active',i===state.shot));minimap();
}
function minimap(){let w=230,c=w/2,scale=3.5;let p=q=>[c+q[0]*scale,c+q[2]*scale];map.fillStyle='#11181a';map.fillRect(0,0,w,w);map.fillStyle='#2b3834';map.fillRect(c-15*scale,c-15*scale,30*scale,30*scale);map.strokeStyle='#65716b';map.strokeRect(c-15*scale,c-15*scale,30*scale,30*scale);map.strokeStyle='#78934c';map.beginPath();for(let f=0;f<S.TOTAL;f+=72){let q=p(S.sample(f).camera);f?map.lineTo(...q):map.moveTo(...q)}map.stroke();function marker(q,col,r){map.fillStyle=col;map.beginPath();map.arc(...p(q),r,0,2*Math.PI);map.fill()}marker(state.hero,'#76b6e7',4);marker(state.rival,'#9ab688',4);marker(cam,'#d5ef8f',5);map.strokeStyle='#d5ef8f';map.beginPath();map.moveTo(...p(cam));map.lineTo(...p(state.look));map.stroke()}
function seek(f){frame=clamp(Math.round(f),0,S.TOTAL-1);anchorFrame=frame;anchor=performance.now();scene()}
function play(){if(playing){playing=false;$('play').textContent='▶ Play';return}if(frame===S.TOTAL-1)seek(0);playing=true;anchorFrame=frame;anchor=performance.now();$('play').textContent='Ⅱ Pause';requestAnimationFrame(tick)}
function tick(now){if(!playing)return;let f=Math.min(S.TOTAL-1,anchorFrame+Math.floor((now-anchor)*S.FPS*Number($('speed').value)/1000));if(f!==frame){frame=f;scene()}if(frame===S.TOTAL-1){playing=false;$('play').textContent='▶ Play';return}requestAnimationFrame(tick)}
$('play').onclick=play;$('prev').onclick=()=>{if(playing)play();seek(frame-1)};$('next').onclick=()=>{if(playing)play();seek(frame+1)};$('reset').onclick=()=>seek(0);$('scrub').oninput=e=>seek(Number(e.target.value));$('speed').onchange=()=>{anchorFrame=frame;anchor=performance.now()};$('labels').onchange=scene;
S.shots.forEach((s,i)=>{let b=document.createElement('button');b.style.setProperty('--duration',s.end-s.start);b.innerHTML='0'+(i+1)+' · '+s.name+'<span>'+Math.floor(s.start/60)+':'+String(s.start%60).padStart(2,'0')+'</span>';b.onclick=()=>seek(s.start*S.FPS);$('segments').append(b)});
document.addEventListener('keydown',e=>{if(['INPUT','SELECT','BUTTON'].includes(e.target.tagName))return;if(e.code==='Space'){e.preventDefault();play()}if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();if(playing)play();seek(frame+(e.key==='ArrowRight'?1:-1))}});
scene();
