import {createRoom} from './scene.js';
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)];
const viewer=$('#viewer'),canvas=$('#room'),sheet=$('#sheet'),gallery=$('#gallery'),content=$('#content'),hint=$('#hint'),stick=$('#joystick');
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),rad=Math.PI/180;
const views=[
 ['Overview','room',3.25,1.48,1.31,1.381,-.07,100,60],
 ['Vanity','vanity',1.869,1.28,1.30,0,-.127,83,55],
 ['Bath','bath',1.81,2.05,1.30,1.39,-.30,88,61],
 ['Shower','shower',1.976,1.616,1.36,2.077,-.153,88,58],
 ['Plan','plan',1.38,1.60,6.61,2.32,-.88,56,42],
 ['Entry','entry',2.617,1.43,1.38,1.33,-.15,108,58],
 ['Toilet','toilet',1.495,1.89,1.37,3.08,-.18,86,53]
];
let room,active=0,v,dirty=false,night=0,failed=false,quiet=false,zoom=1,hideTimer,last=0,held=new Set(),slide=[0,0];
const pointers=new Map();
const materials=[
 {name:'Arabescato 4D',sub:'SapienStone porcelain',pic:'arab',view:3,txt:'The same white porcelain runs across the double vanity, up the backsplash and into the lit shower niche. A broader section on the shower base lets the grey and gold veins read from the doorway.',note:'The rendering uses SapienStone’s published slab image. Confirm vein placement on your slab. Have the fabricator verify a suitable slip-resistant shower finish, slope and drain detail before cutting.'},
 {name:'Warm oak',sub:'Framed double vanity',pic:'oak',view:1,txt:'Straight grain and slim framed drawers bring warmth to the cream tile. Two undermount basins keep the top clear, with a narrow shared tray in the middle.',note:'The proposed vanity is about 61 in wide on the former shower wall. Confirm both basin cutouts, drawer clearances and plumbing with the cabinetmaker.'},
 {name:'Sand limestone look',sub:'Floor and shower walls',pic:'sabbia',view:3,txt:'Large, pale porcelain tiles with a soft mineral texture keep the shower walls quiet around the veined niche. A close grout match carries that colour onto the floor.',note:'Select bathroom-rated tile and confirm wet-area slip resistance with the supplier.'},
 {name:'Satin white',sub:'Freestanding oval bath',color:'linear-gradient(135deg,#dedbd5,#fffefa 45%,#f1efeb 70%,#d6d3cf)',view:2,txt:'A compact oval bath sits below the existing window. The wall-mounted filler frees up both ends of the tub and leaves the curve of the rim uninterrupted.',note:'The model allows about 60 × 30 in for the tub. Check cleaning access, the window sill and the filler reach against the chosen model.'},
 {name:'Brushed nickel',sub:'Fittings and hardware',color:'linear-gradient(115deg,#736e64,#c4bfb5 18%,#efede9 30%,#aaa49a 49%,#dcd9d4 78%,#928c82)',view:3,txt:'Soft silver finishes link the rain head, hand shower, glass hinges, bath filler and vanity hardware. The narrow mirror frame picks up the same tone.'},
 {name:'Natural linen',sub:'Roman shade and sconces',color:'repeating-linear-gradient(0deg,#ccb89c66 0 1px,#ecdbc199 1px 2px),repeating-linear-gradient(90deg,#d1b995 0 1px,#ecd9ba 1px 3px)',view:2,txt:'A relaxed Roman shade softens the window. Pleated sconces give the same fabric effect beside the mirror and provide warm light at face height.',note:'Choose a moisture-tolerant shade and suitably rated lighting. Keep privacy glazing if the window is overlooked.'},
 {name:'Woven runner',sub:'Faded sand and olive',pic:'runner',view:1,txt:'A muted, patterned runner in front of the vanity repeats the oak and limestone tones. Choose a washable low pile with a nonslip backing.'}
];
function showHint(text,duration=4000){
 clearTimeout(hideTimer);hint.querySelector('span').textContent=text;hint.classList.remove('hide');
 if(duration)hideTimer=setTimeout(()=>hint.classList.add('hide'),duration);
}
function sizeFov(){
 const a=canvas.clientWidth/Math.max(1,canvas.clientHeight);
 let base;
 if(v.plan)base=v.pitch < -1.54?Math.max(.255,.21/a)*1.13:Math.max(.345,.321/a)*(a>1.1?1.12:1.03);
 else{
  const def=views[active]||views[0],blend=clamp((a-.5)/.95,0,1);
  const hfov=def[8]*(1-blend)+def[7]*blend;
  base=Math.max(Math.tan(hfov*.5*rad)/a,.519);
 }
 v.fov=2*Math.atan(base/zoom)/rad;
}
function defView(i){
 const [, ,x,y,z,yaw,pitch]=views[i];
 return {x,y,z,yaw,pitch,night,plan:i===4,cut:i===0};
}
function orbit(){
 const dist=8.85,c=Math.cos(v.pitch);
 v.x=1.35+Math.sin(v.yaw)*c*dist;
 v.y=1.60-Math.cos(v.yaw)*c*dist;
 v.z=1.03-Math.sin(v.pitch)*dist;
 $('#aerial').textContent=v.pitch< -1.54?'Angled view':'Top view';
}
$('#aerial').onclick=()=>{
 zoom=1;
 if(v.pitch< -1.54){v.pitch=-.88;v.yaw=2.32}
 else{v.pitch=-Math.PI/2+.0001;v.yaw=0}
 orbit();sizeFov();update();
};
function markView(i){
 $$('nav button').forEach((btn,k)=>btn.setAttribute('aria-pressed',String(k===i)));
}
function choose(i,transition=true){
 if(transition&&room&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  $('#transition').animate([{opacity:.29},{opacity:0}],{duration:340,easing:'ease-out'});
 }
 active=i;zoom=1;v=defView(i);sizeFov();markView(i);
 viewer.classList.toggle('plan',v.plan);
 $('#aerial').textContent='Top view';
 if(v.plan)orbit();
 if(failed){$('#poster').src=night&&i===0?'dusk.jpg':views[i][1]+'.jpg';return}
 if(room)showHint(v.plan?'Drag to rotate · Tap the floor to enter':'Drag to look around · Pinch or scroll to zoom',4400);
 update();
}
function zoomBy(k){
 zoom=clamp(zoom*k,v.plan?.77:v.cut?.96:.81,v.plan?3:3.9);sizeFov();update();
}
function update(){
 if(!dirty&&room){dirty=true;requestAnimationFrame(frame)}
}
const spots=[
 [[1.735,2.64,.668],1,[0,1,5]],
 [[.812,2.34,.398],3,[0,2,5]],
 [[.02,.767,1.312],0,[0,3,5]],
 [[1.52,2.83,.88],0,[1]],
 [[2.55,3.03,1.74],5,[1]],
 [[.248,2.39,.728],4,[2]],
 [[.081,2.34,1.754],5,[2]],
 [[.515,.075,1.02],4,[3]],
 [[.012,1.118,.77],2,[3]],
 [[1.9,2.364,.01],6,[1]]
].map(([p,id,which])=>{
 const b=document.createElement('button');b.className='point';b.innerHTML='<svg><use href="#plus"/></svg>';b.hidden=true;
 b.setAttribute('aria-label','Explore '+materials[id].name);b.title=materials[id].name;
 b.onclick=()=>detail(id);$('#points').append(b);return {p,id,b,which};
});
function pins(){
 const w=innerWidth,h=innerHeight,placed=[];
 for(const {p,b,which} of spots){
  let [x,y,z]=room.project(p);
  const small=w<650&&h>w;
  b.hidden=!which.includes(active)||v.free||v.plan||x<26||x>w-26||z<0||z>1||y<(h<520?65:91)||y>h-(h<520?88:small?119:156)||
   ((x<120||x>w-80)&&y>h-(small?294:215))||placed.some(a=>Math.hypot(a[0]-x,a[1]-y)<55);
  if(!b.hidden){b.style.left=x+'px';b.style.top=y+'px';placed.push([x,y])}
 }
}
function free(){
 if(v.plan)return;
 if(v.cut){v.cut=false;v.x=2.46;v.y=1.43;v.z=1.37;}
 v.free=true;markView(-1);
}
function canGo(x,y){
 return x>.14&&x<2.635&&y>.14&&y<3.05&&
 !(x>1.872&&y<1.108)&&!(x>1.24&&x<1.83&&y<.794)&&
 !(x<1.155&&y<1.603)&&!(x<.998&&y>1.479)&&!(x>.957&&y>2.491);
}
function walk(right,forward,dt){
 free();const d=Math.min(1,1/Math.hypot(right,forward))*dt*.84;
 const dx=d*(right*Math.cos(v.yaw)-forward*Math.sin(v.yaw)),dy=d*(right*Math.sin(v.yaw)+forward*Math.cos(v.yaw));
 if(canGo(v.x+dx,v.y))v.x+=dx;
 if(canGo(v.x,v.y+dy))v.y+=dy;
}
function frame(t){
 dirty=false;const dt=clamp((t-last)/1e3,.001,.045);last=t;
 if(Math.abs(night-v.night)>.002){v.night+=Math.sign(night-v.night)*Math.min(Math.abs(night-v.night),dt*2.4);update()}else v.night=night;
 const right=slide[0]+Number(held.has('d'))-Number(held.has('a')),fwd=slide[1]+Number(held.has('w'))-Number(held.has('s'));
 if(!v.plan&&(right||fwd)){walk(right,fwd,dt);update()}
 if(held.has('arrowright')||held.has('arrowleft')||held.has('arrowup')||held.has('arrowdown')){
  rotate((Number(held.has('arrowleft'))-Number(held.has('arrowright')))*dt*1.6,(Number(held.has('arrowup'))-Number(held.has('arrowdown')))*dt*1.2);update();
 }
 room.render(v);pins();
}
function rotate(dYaw,dPitch){
 v.yaw+=dYaw;
 if(!v.plan){
  v.pitch=clamp(v.pitch+dPitch,-1.44,1.44);
  if(v.cut&&(v.yaw<1.05||v.yaw>1.68||Math.abs(v.pitch)>.27))free();
 }else{
  const top=v.pitch< -1.54;v.pitch=clamp(v.pitch+dPitch,-Math.PI/2+.0001,-.77);if(top!==(v.pitch< -1.54))sizeFov();
  orbit();
 }
}
function touchData(){
 const [a,b]=[...pointers.values()];
 return !a?null:b?{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)}:{...a,d:0};
}
let tap;
canvas.addEventListener('pointerdown',e=>{
 if(!room)return;
 canvas.setPointerCapture(e.pointerId);
 pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 tap=pointers.size===1?{x:e.clientX,y:e.clientY}:null;
 hint.classList.add('hide');
});
canvas.addEventListener('pointermove',e=>{
 if(!pointers.has(e.pointerId))return;
 const before=touchData();pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});const after=touchData();
 if(tap&&Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>6)tap=null;
 if(after.d&&before.d)zoomBy(after.d/before.d);
 const factor=v.fov*rad/canvas.clientHeight;
 rotate((after.x-before.x)*(v.plan?.006:factor),(after.y-before.y)*factor);update();
});
function release(e){
 if(tap&&v.plan&&e.type==='pointerup'){
  const u=(tap.x-innerWidth/2)*2/innerHeight,vv=(innerHeight/2-tap.y)*2/innerHeight;
  const scale=Math.tan(v.fov*rad/2),c=Math.cos(v.pitch),s=Math.sin(v.pitch),sinY=Math.sin(v.yaw),cosY=Math.cos(v.yaw);
  const distance=-v.z/(s+c*vv*scale);
  const x=v.x+distance*(-sinY*c+scale*(u*cosY+vv*s*sinY)),y=v.y+distance*(cosY*c+scale*(u*sinY-vv*s*cosY));
  if(canGo(x,y)){choose(5);v.x=x;v.y=y;v.yaw=Math.atan2(x-.64,2.22-y);v.free=true;markView(-1);update()}
  else if(x<1.15&&y<1.59)choose(3);else if(x<1.05&&y>=1.59)choose(2);else if(x>=1.04&&y>2.45)choose(1);else if(y<.9)choose(6);else choose(5);
 }
 pointers.delete(e.pointerId);tap=null;
}
for(let e of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(e,release);
canvas.addEventListener('wheel',e=>{e.preventDefault();zoomBy(Math.exp(-e.deltaY*.0014))},{passive:false});
function moveStick(e){
 const r=stick.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
 const max=r.width*.27,scale=Math.max(max,Math.hypot(x,y));slide=[x/scale,-y/scale];
 stick.querySelector('span').style.transform='translate('+slide[0]*max+'px,'+(-slide[1]*max)+'px)';
 update();
}
stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);stick.classList.add('moving');moveStick(e);hint.classList.add('hide')};
stick.onpointermove=e=>{if(stick.hasPointerCapture(e.pointerId))moveStick(e)};
function stop(){slide=[0,0];held.clear();stick.classList.remove('moving');stick.querySelector('span').style.transform=''}
stick.onpointerup=stick.onlostpointercapture=stick.onpointercancel=window.onblur=stop;
function toggleUI(){
 quiet=!quiet;viewer.classList.toggle('quiet',quiet);const btn=$('#expand');
 btn.setAttribute('aria-label',btn.title=quiet?'Show controls':'Hide controls');
 btn.querySelector('use').setAttribute('href',quiet?'#close':'#full');
}
$('#expand').onclick=toggleUI;
window.addEventListener('keydown',e=>{
 if(sheet.open||gallery.open)return;
 const k=e.key.toLowerCase();
 if(k==='escape'&&quiet)toggleUI();
 if(k==='+'||k==='=')zoomBy(1.19);else if(k==='-')zoomBy(1/1.19);
 if(['w','s','a','d','arrowup','arrowright','arrowdown','arrowleft'].includes(k)){
  e.preventDefault();held.add(k);update();
 }
});
window.addEventListener('keyup',e=>held.delete(e.key.toLowerCase()));
$('#closer').onclick=()=>zoomBy(1.21);$('#wider').onclick=()=>zoomBy(1/1.21);$('#home').onclick=()=>choose(active);
$$('[data-view]').forEach(b=>b.onclick=()=>choose(+b.dataset.view));
$$('[data-night]').forEach(b=>b.onclick=()=>{
 night=+b.dataset.night;$$('[data-night]').forEach(el=>el.setAttribute('aria-pressed',String(el===b)));update()
});
function openSheet(html){
 stop();content.innerHTML=html;
 if(!sheet.open)sheet.showModal();
 sheet.scrollTop=0;
 $$('[data-go]').forEach(b=>b.onclick=()=>{sheet.close();choose(+b.dataset.go)});
 $$('[data-item]').forEach(b=>b.onclick=()=>detail(+b.dataset.item));
}
function swatch(m){return m.pic?'<img class="swatch" src="'+m.pic+'.webp" alt="">':'<span class="swatch" style="background:'+m.color+'"></span>'}
function list(){
 openSheet('<h2>Materials</h2><p>Warm oak and pale limestone tones frame the grey and gold veins of Arabescato 4D.</p>'+materials.map((m,i)=>'<button class="listItem" data-item="'+i+'">'+swatch(m)+'<span><strong>'+m.name+'</strong><small>'+m.sub+'</small></span><svg><use href="#plus"/></svg></button>').join('')+'<p class="note">The slab image is from <a href="https://www.sapienstone.com/en/products/arabescato-4d" target="_blank" rel="noopener">SapienStone</a>. Other finishes illustrate the proposed palette.</p>');
}
function detail(i){
 const m=materials[i];
 openSheet('<h2>'+m.name+'</h2>'+swatch(m)+'<h3>'+m.sub+'</h3><p>'+m.txt+'</p>'+(m.note?'<p class="note">'+m.note+'</p>':'')+'<button class="action" data-go="'+m.view+'">View '+['room','vanity','bath','shower'][m.view]+'</button><button class="action secondary" id="all">All materials</button>');$('#all').onclick=list;
}
$('#materials').onclick=list;
$('#about').onclick=()=>openSheet(`<h2>Explore the room</h2>
<p>Drag to look around and use the round control at the lower left to walk. Pinch or scroll to zoom. On a keyboard, use W A S D to move and the arrow keys to look around.</p>
<p>Tap a white marker to inspect a finish. Choose Plan to rotate the room from above or switch to a top view. Tap the floor to enter. Tap the camera to preview and save your angle.</p>
<button class="action" data-go="5">Stand at the doorway</button><button class="action secondary" data-go="6">View the toilet wall</button>
<h3>Design notes</h3>
<p>The shower now occupies the former vanity wall, beside the toilet. Its illuminated niche faces the entrance. The oak double vanity sits on the former shower wall, perpendicular to the tub below the window.</p>
<p>The overview cuts away the entry wall. The doorway view restores it. The overhead view opens the walls nearest you as you rotate. Measurements are estimates from the plan and photos.</p>
<p class="note">Concept only. The swap requires plumbing changes. Check floor framing, waste lines, waterproofing, toilet side clearance and both door swings on site. The niche on the window wall may need an insulated service wall.</p>
<p class="note">Slab reference by SapienStone. Oak, mineral texture and woodland source imagery adapted from <a href="https://polyhaven.com" target="_blank" rel="noopener">Poly Haven</a>. Rendered with Blender and <a href="three-LICENSE.txt" target="_blank">Three.js</a>.</p>`);
for(const d of [sheet,gallery]){
 d.querySelector('.dismiss').onclick=()=>d.close();
 d.onclick=e=>{if(e.target===d&&e.clientX<d.getBoundingClientRect().left)d.close()};
}
function showStill(useRender){
 const still=$('#still');
 const label=useRender?'Daylight rendering':(v.plan?'Plan':v.free?'Walkthrough':views[active][0])+' · '+(night?'Evening':'Daylight');
 let src=useRender?'overview.jpg':views[active][1]+'.jpg';
 if(!useRender&&room){
  try{room.render(v);const data=canvas.toDataURL('image/jpeg',.96);if(data.length>1024)src=data}catch(e){console.warn('Snapshot unavailable',e)}
 }
 still.src=src;still.alt=label;
 $('#download').href=src;$('#download').download='Arabescato-'+(useRender?'render':views[active][1])+(night&&!useRender?'-evening':'')+'.jpg';
 $('#caption').textContent=label;
 $('#togglePhoto').textContent=useRender?'Current view':'Daylight render';
 $('#togglePhoto').onclick=()=>showStill(!useRender);
}
$('#photo').onclick=()=>{stop();showStill(false);gallery.showModal()};
window.addEventListener('resize',()=>{room?.resize();sizeFov();update()});
choose(0,false);
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();viewer.classList.remove('ready');showHint('Restoring 3D view…',0)});
canvas.addEventListener('webglcontextrestored',()=>location.reload());
async function begin(){
 try{
  room=await createRoom(canvas);room.render(v);pins();viewer.classList.add('ready');
  showHint('Drag to look around · Use the pad to move',7600);
 }catch(e){
  console.warn('3D unavailable',e);room=null;failed=true;viewer.classList.add('failed');$('#poster').src=views[active][1]+'.jpg';
  showHint('Showing rendered views · 3D unavailable',0);
 }
}
begin();
