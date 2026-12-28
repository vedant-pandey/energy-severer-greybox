/* Deterministic blocking, seconds and metres. No external assets. */
(function(root){
'use strict';
const FPS=24, TOTAL=7200, END=300;
const shots=[
 {start:0,end:60,name:'The Arrival',lesson:'Establish the arena, height contrast and the blade’s absolute defence.'},
 {start:60,end:144,name:'The Unbreakable Blade',lesson:'Show physical blocks, energy cuts and the opponent’s escalating pressure.'},
 {start:144,end:228,name:'Breaking the Limits',lesson:'Demonstrate a split beam, environmental consequences and close combat.'},
 {start:228,end:300,name:'The Final Severance',lesson:'Show the final energy severance, composure and the ruined arena.'}
];
const v=(x=0,y=0,z=0)=>[x,y,z], add=(a,b)=>a.map((x,i)=>x+b[i]), sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,s)=>a.map(x=>x*s), dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], len=a=>Math.hypot(...a),unit=a=>mul(a,1/(len(a)||1)),mix=(a,b,t)=>a+(b-a)*t, mixv=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t)),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x);return x*x*(3-2*x)},pulse=(t,a,b)=>Math.sin(Math.PI*clamp((t-a)/(b-a)));
/* C1 cubic Hermite interpolation with time-weighted tangents. */
function curve(keys,t){if(t<=keys[0][0])return keys[0].slice(1);if(t>=keys.at(-1)[0])return keys.at(-1).slice(1);let i=0;while(t>=keys[i+1][0])i++;let a=keys[i],b=keys[i+1],p=keys[Math.max(0,i-1)],n=keys[Math.min(keys.length-1,i+2)],d=b[0]-a[0],u=(t-a[0])/d;return a.slice(1).map((x,j)=>{j++;let m0=(b[j]-p[j])/(b[0]-p[0]),m1=(n[j]-a[j])/(n[0]-a[0]);return (2*u**3-3*u*u+1)*x+(u**3-2*u*u+u)*d*m0+(-2*u**3+3*u*u)*b[j]+(u**3-u*u)*d*m1})}
const cameraKeys=[[0,20,1.5,-1.35,35],[18,12,1.3,-.8,32],[38,7,1.1,.1,29],[60,5,1.4,.9,28],[84,4.8,1.8,2.2,28],[108,5.8,2.3,3.6,28],[126,5,1.1,4.8,28],[144,6,2.5,5.8,28],[162,10,6.5,7,26],[184,16,12,8.4,24],[205,10,7.5,9.8,24],[228,6,3,11,24],[246,7,1.6,12.1,26],[264,7,1.3,13.3,29],[280,9,2.4,14.1,32],[300,25,5.5,14.65,35]];
const heroKeys=[[0,-10,0,2],[22,-4,0,1],[40,-2,0,0],[60,-2,0,0],[76,-1.5,0,-1],[90,-2.5,0,1.5],[104,0,1.7,1],[118,-2,0,0],[144,-3,0,0],[164,-4,0,0],[188,-4,0,0],[204,-1,0,0],[220,-1.3,0,-2],[228,-2,0,0],[248,-3,0,0],[261,-1.5,0,0],[268,2.6,0,0],[281,1,0,0],[300,1,0,0]];
const rivalKeys=[[0,3,0,0],[60,2,0,0],[76,1,0,-1],[90,1,0,1],[104,2,2.6,1],[118,1,0,0],[144,5,0,0],[164,7,0,0],[188,7,0,0],[204,1,0,0],[220,1,0,-2],[228,3,0,0],[248,5,0,0],[261,3,0,0],[268,0.2,0,0],[281,.4,0,0],[300,.4,0,0]];
const events=[
 [42,49,'blast','First test: an energy projectile strikes the blade.'],[64,79,'melee','The challenger closes the distance; the blade parries.'],[80,91,'cut','Energy is severed rather than absorbed.'],[96,112,'air','An aerial exchange above the platform.'],[119,132,'cut','Successive energy volleys are split.'],[134,144,'charge','The challenger gathers more power.'],[150,168,'charge','A massive beam charges.'],[168,195,'beam','The blade splits the sustained beam into two divergent paths.'],[198,225,'melee','Close combat resumes through the damaged stonework.'],[237,254,'charge','Moonlit final charge.'],[254,262,'blast','A final projectile meets the blade.'],[262,271,'finish','One decisive pass severs the remaining energy.'],[278,291,'sheath','The swordsman sheaths the blade as the camera withdraws.']
];
function sample(frame){let f=clamp(Math.floor(frame),0,TOTAL-1),t=f/FPS,shot=shots.findIndex(s=>t>=s.start&&t<s.end);
let hero=curve(heroKeys,t),rival=curve(rivalKeys,t);hero[1]=Math.max(0,hero[1])+.5;rival[1]=Math.max(0,rival[1])+.5;
if(t<6)hero[1]=0.5;let [r,y,angle,lens]=curve(cameraKeys,t);let center=mul(add(hero,rival),.5);const look=[center[0],Math.max(1.35,center[1]+.9),center[2]];let camera=[center[0]+r*Math.cos(angle),Math.max(.75,y),center[2]+r*Math.sin(angle)];
let sunlight=1-smooth((t-100)/128), twilight=pulse(t,90,232),event=events.find(e=>t>=e[0]&&t<e[1]);let phase=event?clamp((t-event[0])/(event[1]-event[0])):0;
return {f,t,shot,hero,rival,camera,look,lens,angle,r,sunlight,twilight,event,phase,ruin:smooth((t-176)/25),down:smooth((t-268)/9)};
}
const api={FPS,TOTAL,END,shots,events,sample,curve,cameraKeys,v,add,sub,mul,dot,cross,len,unit,mix,mixv,clamp,smooth,pulse};
if(typeof module!=='undefined')module.exports=api;else root.Scene=api;
})(typeof window!=='undefined'?window:globalThis);
