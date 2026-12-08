/*
 * SBS / break the ordinary.
 * Original Canvas 2D implementation. Sample the actual, locally bundled SBS
 * letterforms, scatter those samples, then spring the SAME points home.
 * No library, image, remote font, WebGL context, or browser storage.
 */
(async()=>{
 'use strict';
 const trigger=document.getElementById('particleWord');
 const canvas=document.getElementById('particleCanvas');
 const hint=document.getElementById('particleHint');
 if(!trigger||!canvas)return;
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 const L=window.SBSLocale;const fullLabel=()=>L.t('page.132');
 const context=canvas.getContext('2d',{alpha:true});
 const mask=document.createElement('canvas');
 const source=mask.getContext('2d',{willReadFrequently:true});
 let width=0,height=0,pixelRatio=1,points=[],spacing=5,ready=false;
 let hovered=false,latched=false,scattering=false,inView=false,raf=0,resizeRAF=0,lastTime=0,lastPaint=0;
 let pointer={x:-9999,y:-9999};
 let color='#10110F';
 const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
 const random=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453123;return x-Math.floor(x);};
 function setHint(text){const icon=hint.querySelector('svg');hint.replaceChildren();if(icon)hint.append(icon);hint.append(document.createTextNode(' '+text));}
 function stop(){if(raf)cancelAnimationFrame(raf);raf=0;lastTime=0;lastPaint=0;trigger.dataset.animating='false';}
 function paintWord(){if(!context||!width)return;context.clearRect(0,0,width,height);context.drawImage(mask,0,0,width,height);}
 function settle(){
  stop();hovered=false;latched=false;scattering=false;pointer={x:-9999,y:-9999};
  points.forEach(p=>{p.x=p.ox;p.y=p.oy;p.vx=0;p.vy=0;});
  trigger.setAttribute('aria-pressed','false');
  if(ready&&!motion.matches){trigger.dataset.particleState='idle';paintWord();}
 }
 function fallback(state='fallback'){
  settle();ready=false;trigger.removeAttribute('data-enhanced');trigger.dataset.particleState=state;
  trigger.setAttribute('aria-disabled','true');
  refreshLabels();
 }
 function refreshLabels(){trigger.setAttribute('aria-label',ready&&!motion.matches?fullLabel():L.t('particle.static.aria'));setHint(L.t(motion.matches?'particle.reduced':ready?'particle.normal':'particle.unavailable'));}
 document.addEventListener('sbs:localechange',refreshLabels);
 if(!context||!source){fallback();return;}
 function visible(){const r=trigger.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth;}
 function canAnimate(){return ready&&!motion.matches&&inView&&!document.hidden;}
 function kick(){if(canAnimate()&&!raf){lastTime=0;lastPaint=0;trigger.dataset.animating='true';raf=requestAnimationFrame(frame);}}
 function scatter(next){
  if(!ready||motion.matches)return;
  inView=visible();
  if(next!==scattering){
   scattering=next;trigger.setAttribute('aria-pressed',String(next));trigger.dataset.particleState=next?'scattered':'returning';
   if(next)points.forEach(p=>{p.vx+=p.dx*2.1;p.vy+=p.dy*2.1;});
   else points.forEach(p=>{p.vx*=.48;p.vy*=.48;});
  }
  kick();
 }
 function frame(time){
  raf=0;if(!canAnimate()){stop();return;}
  const budget=width<600?1000/30:1000/60;
  if(lastPaint&&time-lastPaint<budget-.5){raf=requestAnimationFrame(frame);return;}
  const dt=lastTime?clamp((time-lastTime)/1000,.008,.04):1/60;lastTime=time;lastPaint=time;
  const out=scattering?1:0;
  const spring=scattering?12:64;
  const drag=Math.exp(-(scattering?5.8:11)*dt);
  const wave=time*.0008;
  const radius=Math.min(170,width*.32),radius2=radius*radius;
  let maxError=0,maxVelocity=0;
  context.clearRect(0,0,width,height);context.fillStyle=color;context.beginPath();
  for(const p of points){
   const tx=p.ox+out*(p.dx+Math.sin(wave+p.phase)*12);
   const ty=p.oy+out*(p.dy+Math.cos(wave*1.23+p.phase)*14);
   p.vx+=(tx-p.x)*spring*dt;p.vy+=(ty-p.y)*spring*dt;
   if(out){
    const dx=p.x-pointer.x,dy=p.y-pointer.y,d2=dx*dx+dy*dy;
    if(d2<radius2&&d2>.01){const d=Math.sqrt(d2),force=(1-d/radius)*1450*dt;p.vx+=dx/d*force;p.vy+=dy/d*force;}
   }
   p.vx*=drag;p.vy*=drag;p.x+=p.vx*dt;p.y+=p.vy*dt;
   if(!out){maxError=Math.max(maxError,Math.abs(p.x-p.ox)+Math.abs(p.y-p.oy));maxVelocity=Math.max(maxVelocity,Math.abs(p.vx)+Math.abs(p.vy));}
   if(p.x>-spacing&&p.x<width+spacing&&p.y>-spacing&&p.y<height+spacing){context.moveTo(p.x+p.r,p.y);context.arc(p.x,p.y,p.r,0,Math.PI*2);}
  }
  context.fill();
  if(!out&&maxError<.25&&maxVelocity<.5){
   points.forEach(p=>{p.x=p.ox;p.y=p.oy;p.vx=0;p.vy=0;});paintWord();trigger.dataset.particleState='idle';stop();return;
  }
  raf=requestAnimationFrame(frame);
 }
 function build(){
  if(motion.matches){fallback('static');return;}
  const rect=trigger.getBoundingClientRect();
  const w=Math.round(rect.width),h=Math.round(rect.height),dpr=Math.min(devicePixelRatio||1,2);
  if(w<1||h<1)return;
  if(ready&&w===width&&h===height&&dpr===pixelRatio)return;
  settle();ready=false;width=w;height=h;pixelRatio=dpr;
  color=getComputedStyle(trigger).color;
  mask.width=width;mask.height=height;
  source.clearRect(0,0,width,height);
  source.textAlign='left';source.textBaseline='alphabetic';source.fillStyle=color;
  let size=height;
  source.font='400 '+size+'px "ImpactDisplay"';
  let metrics=source.measureText('SBS');
  const capHeight=metrics.actualBoundingBoxAscent+metrics.actualBoundingBoxDescent;
  if(!Number.isFinite(capHeight)||capHeight<=0){fallback();return;}
  size*=height*.87/capHeight;
  source.font='400 '+size+'px "ImpactDisplay"';metrics=source.measureText('SBS');
  const glyphWidth=metrics.actualBoundingBoxLeft+metrics.actualBoundingBoxRight;
  const glyphHeight=metrics.actualBoundingBoxAscent+metrics.actualBoundingBoxDescent;
  if(!Number.isFinite(glyphWidth)||glyphWidth<=0||!Number.isFinite(glyphHeight)||glyphHeight<=0){fallback();return;}
  const inset=Math.max(3,width*.006);
  const stretch=(width-inset*2)/glyphWidth;
  const baseline=(height-glyphHeight)/2+metrics.actualBoundingBoxAscent;
  source.save();source.translate(inset+metrics.actualBoundingBoxLeft*stretch,baseline);source.scale(stretch,1);source.fillText('SBS',0,0);source.restore();
  const pixels=source.getImageData(0,0,width,height).data;
  const cap=width>700?6200:2800;
  spacing=Math.max(3,Math.floor(Math.sqrt(width*height*.45/cap)));
  let samples=[];
  do{
   samples=[];
   for(let y=Math.floor(spacing/2);y<height;y+=spacing){for(let x=Math.floor(spacing/2);x<width;x+=spacing){if(pixels[(y*width+x)*4+3]>130)samples.push({x,y});}}
   if(samples.length>cap)spacing++;
  }while(samples.length>cap);
  points=samples.map((p,i)=>{
   const angle=random(i+1)*Math.PI*2,amount=.35+random(i+800)*.65;
   return {ox:p.x,oy:p.y,x:p.x,y:p.y,vx:0,vy:0,dx:Math.cos(angle)*width*.31*amount+(p.x-width/2)*.2,dy:Math.sin(angle)*height*.92*amount,phase:random(i+2000)*Math.PI*2,r:spacing*(.24+random(i+4000)*.12)};
  });
  canvas.width=Math.round(width*pixelRatio);canvas.height=Math.round(height*pixelRatio);
  context.setTransform(pixelRatio,0,0,pixelRatio,0,0);
  ready=true;trigger.dataset.enhanced='true';trigger.dataset.particleCount=String(points.length);trigger.dataset.particleState='idle';trigger.dataset.animating='false';
  trigger.removeAttribute('aria-disabled');trigger.setAttribute('aria-label',fullLabel());trigger.setAttribute('aria-pressed','false');
  setHint(L.t('particle.normal'));
  paintWord();
 }
 function queueBuild(){if(resizeRAF)cancelAnimationFrame(resizeRAF);resizeRAF=requestAnimationFrame(()=>{resizeRAF=0;build();});}
 trigger.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hovered=true;scatter(true);}});
 trigger.addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){const r=trigger.getBoundingClientRect();pointer={x:e.clientX-r.left,y:e.clientY-r.top};}});
 trigger.addEventListener('pointerleave',e=>{if(e.pointerType==='mouse'){hovered=false;pointer={x:-9999,y:-9999};scatter(latched);}});
 trigger.addEventListener('click',e=>{
  // Mouse hover is momentary; real touch and native keyboard clicks are toggles.
  if(e.detail>0&&matchMedia('(hover: hover)').matches)return;
  latched=!latched;scatter(latched||hovered);
 });
 trigger.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();latched=false;hovered=false;pointer={x:-9999,y:-9999};scatter(false);}});
 trigger.addEventListener('blur',()=>{latched=false;hovered=false;pointer={x:-9999,y:-9999};scatter(false);});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)settle();});
 if('IntersectionObserver'in window){
  new IntersectionObserver(entries=>{inView=entries[0].isIntersecting;if(!inView)settle();else if(scattering)kick();},{threshold:0}).observe(trigger);
 }else{inView=true;}
 const onMotion=()=>{if(motion.matches)fallback('static');else{ready=false;queueBuild();}};
 if(motion.addEventListener)motion.addEventListener('change',onMotion);else motion.addListener(onMotion);
 try{
  if(document.fonts){await document.fonts.load('400 100px "ImpactDisplay"');await document.fonts.ready;}
  build();
  if('ResizeObserver'in window)new ResizeObserver(queueBuild).observe(trigger);else addEventListener('resize',queueBuild,{passive:true});
 }catch(_){fallback();}
})();
