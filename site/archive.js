// SBS Studio Index + 40-work Study Room. Original native UI, no autoplay/network/storage.
(()=>{
 'use strict';
 const $=id=>document.getElementById(id);
 const L=window.SBSLocale,t=(key,params)=>L.t(key,params);
 const art=JSON.parse($('artData').textContent);
 const works=JSON.parse($('archiveData').textContent).map(w=>({...w,...L.artwork(w.id)}));
 const studies=JSON.parse($('studyData').textContent);
 const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 const names={bold:'Bold / Neon',warm:'Warm / Editorial',emerald:'Urban / Emerald',kinetic:'Kinetic / Run',studio:'Studio / Ad',swiss:'Swiss / System',atelier:'Atelier / Plum',riso:'Riso / Lilac',quiet:'Quiet / Luxe',organic:'Organic / Form',y2k:'Y2K / Digital Pop',bauhaus:'Bauhaus / Mod'};
 const familyLetters={bold:'A',warm:'B',emerald:'C',kinetic:'D',studio:'E',swiss:'F',atelier:'G',riso:'H',quiet:'I',organic:'J',y2k:'K',bauhaus:'L'};
 const zoomLabelKeys={bold:'page.123',warm:'page.126',emerald:'page.139',kinetic:'page.148',studio:'page.157',swiss:'page.166',atelier:'page.175',riso:'page.184',quiet:'page.193',organic:'page.202',y2k:'page.211',bauhaus:'page.220'};
 const familyWorks=family=>works.filter(w=>w.family===family);
 const position=id=>works.findIndex(w=>w.id===id);
 const normalize=value=>position(value)>=0?value:(familyWorks(value)[0]||works[0]).id;
 const byId=id=>works[position(normalize(id))];
 const pad=n=>String(n).padStart(2,'0');
 function paintImage(img,work,full=false){
  img.decoding='async';if(img.hasAttribute('data-photo'))img.dataset.photo=work.id;
  const media=L.media&&L.media[work.id];
  if(!full&&media){
   img.srcset=media.srcset;
   img.sizes=img.closest('.archive-picks,.dialog-picks,.study-print-list')?'(max-width:760px) 18vw, 10vw':img.closest('.index-art')?'160px':img.closest('.study-stage')?'(max-width:760px) 80vw, 45vw':'(max-width:760px) 70vw, 38vw';
   img.src=media.preview;
  }else{img.removeAttribute('srcset');img.removeAttribute('sizes');img.src=art[work.id];}
 }
 function refreshImagesAndLabels(){
  document.querySelectorAll('[data-study] .study-print-list').forEach(ol=>ol.setAttribute('aria-label',t('archive.register.aria',{name:names[ol.closest('[data-study]').dataset.study]})));
  document.querySelectorAll('[data-photo]').forEach(img=>{const w=byId(img.dataset.photo),decorative=img.alt==='';paintImage(img,w);img.alt=decorative?'':w.alt;});
  document.querySelectorAll('[data-deck-pick],[data-dialog-pick]').forEach(b=>{const w=byId(b.dataset.deckPick||b.dataset.dialogPick);b.setAttribute('aria-label',t('archive.show',{code:w.code,title:w.title}));});
  document.querySelectorAll('[data-zoom]').forEach(b=>{const w=byId(b.dataset.zoom),key=zoomLabelKeys[b.dataset.zoom];b.setAttribute('aria-label',key?t(key):t('archive.enlarge',{code:w.code,title:w.title}));});
 }
 refreshImagesAndLabels();

 // Native modality, explicit Tab containment, reversible scroll lock, no menu-role misuse.
 const locks=new Set();let oldOverflow='';
 function lock(d){if(!locks.size)oldOverflow=document.body.style.overflow;locks.add(d);document.body.style.overflow='hidden';}
 function unlock(d){locks.delete(d);if(!locks.size)document.body.style.overflow=oldOverflow;}
 function closeModal(d){if(d.open)d.close();unlock(d);if(d.id==='navigationDialog')menuState(false);}
 function modalBehavior(d){
  let outsideDown=false;
  const outside=e=>{const r=d.getBoundingClientRect();return e.target===d&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom);};
  d.addEventListener('pointerdown',e=>{outsideDown=outside(e);});
  d.addEventListener('click',e=>{if(outsideDown&&outside(e))closeModal(d);outsideDown=false;});
  d.addEventListener('cancel',e=>{e.preventDefault();closeModal(d);});
  d.addEventListener('close',()=>{if(!d.open)unlock(d);});
  d.addEventListener('keydown',e=>{
   if(e.key!=='Tab')return;
   const xs=[...d.querySelectorAll('a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])')].filter(x=>x.tabIndex>=0&&x.getClientRects().length);
   if(!xs.length){e.preventDefault();return;}
   const first=xs[0],last=xs[xs.length-1],active=document.activeElement;
   if(e.shiftKey&&(active===first||!d.contains(active))){e.preventDefault();last.focus();}
   else if(!e.shiftKey&&(active===last||!d.contains(active))){e.preventDefault();first.focus();}
  });
 }
 const header=document.querySelector('.site-header'),menu=$('menuButton'),navigation=$('navigationDialog');
 modalBehavior(navigation);
 function menuState(open){header.dataset.menuOpen=String(open);menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',t(open?'nav.026':'nav.024'));}
 function closeMenu(){closeModal(navigation);}
 menu.addEventListener('click',()=>{
  if(navigation.open){closeMenu();return;}
  navigation.showModal();lock(navigation);menuState(true);navigation.scrollTop=0;$('closeNavigation').focus({preventScroll:true});
 });
 $('closeNavigation').addEventListener('click',closeMenu);
 navigation.addEventListener('close',()=>menuState(navigation.open));
 navigation.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{
  const target=document.querySelector(a.getAttribute('href'));
  closeMenu();
  if(target)requestAnimationFrame(()=>{const heading=target.querySelector('h2')||target;heading.tabIndex=-1;heading.focus({preventScroll:true});});
 }));
 const compact=matchMedia('(max-width:1100px)');
 compact.addEventListener('change',e=>{if(!e.matches&&navigation.open){closeMenu();requestAnimationFrame(()=>document.querySelector('.studio-mark').focus({preventScroll:true}));}});
 const destinations=['arah','cara-kerja','onboarding','install','notes'].map(id=>$(id));
 let queued=false;
 function currentSection(){
  queued=false;let id='';const mark=header.getBoundingClientRect().height+100;
  destinations.forEach(s=>{if(s.getBoundingClientRect().top<=mark)id=s.id;});
  document.querySelectorAll('[data-nav-section]').forEach(a=>{if(a.dataset.navSection===id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
  header.dataset.section=id||'top';
 }
 addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(currentSection);}},{passive:true});
 addEventListener('resize',currentSection);currentSection();

 // All sixty works share one embedded image table. Rear cards never blend families.
 const deck=$('workDeck'),hero=$('heroArchive');let active=0;
 const remembered={bold:0,warm:5,emerald:10,kinetic:15,studio:20,swiss:25,atelier:30,riso:35,quiet:40,organic:45,y2k:50,bauhaus:55};
 function setPickers(attribute,work){
  document.querySelectorAll('['+attribute+']').forEach(button=>{
   const w=byId(button.getAttribute(attribute)),selected=w.id===work.id;
   button.hidden=w.family!==work.family;
   button.tabIndex=selected?0:-1;
   if(selected)button.setAttribute('aria-current','true');else button.removeAttribute('aria-current');
  });
 }
 function show(index,animate=true){
  active=(index+works.length)%works.length;const work=works[active],family=familyWorks(work.family),local=family.findIndex(w=>w.id===work.id);
  remembered[work.family]=active;hero.dataset.family=work.family;deck.dataset.active=work.id;
  $('deckSlide').setAttribute('aria-label',t('archive.slide',{index:pad(active+1),total:pad(works.length),family:names[work.family],title:work.title}));
  for(const [slot,offset] of [['previous',-1],['current',0],['next',1]]){
   const w=family[(local+offset+family.length)%family.length],button=deck.querySelector('[data-deck-slot="'+slot+'"]'),image=button.querySelector('img');
   button.dataset.work=w.id;button.dataset.family=w.family;paintImage(image,w);image.alt=slot==='current'?w.alt:'';
   if(slot==='current')button.setAttribute('aria-label',t('archive.enlarge',{code:w.code,title:w.title}));
  }
  $('deckCount').textContent=pad(active+1)+' / '+pad(works.length);
  $('deckTitle').textContent=names[work.family].toUpperCase();
  $('deckDetail').textContent=work.code+' / '+work.title;
  $('deckFamilyCount').textContent=t('archive.family.count',{family:familyLetters[work.family],index:pad(local+1)});
  document.querySelectorAll('[data-deck-family]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.deckFamily===work.family)));
  setPickers('data-deck-pick',work);
  if(animate&&!reduced()){
   const front=deck.querySelector('[data-deck-slot="current"] img');
   if(front.animate)front.animate([{opacity:.55},{opacity:1}],{duration:240,easing:'ease-out'});
  }
 }
 $('deckPrev').addEventListener('click',()=>show(active-1));
 $('deckNext').addEventListener('click',()=>show(active+1));
 deck.querySelectorAll('[data-deck-slot]').forEach(button=>button.addEventListener('click',()=>{
  if(button.dataset.deckSlot==='current')openArt(button.dataset.work);else show(position(button.dataset.work));
 }));
 document.querySelectorAll('[data-deck-family]').forEach(b=>b.addEventListener('click',()=>show(remembered[b.dataset.deckFamily])));
 document.querySelectorAll('[data-deck-pick]').forEach(b=>b.addEventListener('click',()=>show(position(b.dataset.deckPick))));
 function pickerKeys(e,attribute,select){
  const button=e.target.closest('['+attribute+']');
  if(!button||!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return false;
  const xs=[...document.querySelectorAll('['+attribute+']')].filter(x=>!x.hidden),i=xs.indexOf(button);
  const next=e.key==='Home'?0:e.key==='End'?xs.length-1:(i+(e.key==='ArrowRight'?1:-1)+xs.length)%xs.length;
  e.preventDefault();select(position(xs[next].getAttribute(attribute)));xs[next].focus({preventScroll:true});return true;
 }
 hero.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return;
  if(pickerKeys(e,'data-deck-pick',show))return;
  if(e.target.closest('[data-deck-family]'))return;
  if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
   e.preventDefault();show(e.key==='Home'?0:e.key==='End'?works.length-1:active+(e.key==='ArrowRight'?1:-1));
  }
 });
 function swipe(area,step){
  let start=null,until=0;
  area.addEventListener('dragstart',e=>e.preventDefault());
  area.addEventListener('pointerdown',e=>{if(e.isPrimary===false||e.button>0)return;start={x:e.clientX,y:e.clientY,id:e.pointerId};});
  area.addEventListener('pointermove',e=>{if(!start)return;const dx=e.clientX-start.x,dy=e.clientY-start.y;if(Math.abs(dx)>12&&Math.abs(dx)>Math.abs(dy)*1.4&&area.setPointerCapture&&!area.hasPointerCapture(e.pointerId)){try{area.setPointerCapture(e.pointerId);}catch(_){}}});
  area.addEventListener('pointercancel',()=>{start=null;});
  area.addEventListener('pointerup',e=>{
   if(!start)return;const dx=e.clientX-start.x,dy=e.clientY-start.y;start=null;
   if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.4){until=performance.now()+400;step(dx<0?1:-1);}
  });
  // Cancel native movement only after a horizontal intent is clear; preserve vertical scrolling.
  area.addEventListener('touchmove',e=>{if(!start||!e.touches.length)return;const t=e.touches[0],dx=t.clientX-start.x,dy=t.clientY-start.y;if(Math.abs(dx)>12&&Math.abs(dx)>Math.abs(dy)*1.4&&e.cancelable)e.preventDefault();},{passive:false});
  area.addEventListener('touchend',e=>{if(performance.now()<until&&e.cancelable)e.preventDefault();},{passive:false});
  area.addEventListener('click',e=>{if(performance.now()<until){e.preventDefault();e.stopImmediatePropagation();}},true);
 }
 swipe(deck,delta=>show(active+delta));

 const dialog=$('artDialog'),dialogImg=$('dialogImage');let gallery=0,dialogFamily='bold';
 const galleryRemembered={bold:0,warm:5,emerald:10,kinetic:15,studio:20,swiss:25,atelier:30,riso:35,quiet:40,organic:45,y2k:50};modalBehavior(dialog);
 function renderGallery(index,loadImage=false){
  gallery=(index+works.length)%works.length;const work=works[gallery];dialogFamily=work.family;galleryRemembered[work.family]=gallery;
  dialog.dataset.family=work.family;dialog.dataset.work=work.id;
  $('dialogTitle').textContent=names[work.family];
  $('dialogIndex').textContent=t('room.001');
  $('dialogPosterTitle').textContent=work.title;
  $('dialogLayout').textContent=work.layout;
  $('dialogDescription').textContent=work.detail;
  $('dialogWorkCode').textContent=work.code+' / '+t(work.kind==='RUNTIME_STYLE_PILOT'?'archive.pilot':'archive.study');
  $('dialogWorkCount').textContent=pad(gallery+1)+' / '+pad(works.length);
  $('dialogRailLabel').textContent=t('archive.rail',{family:familyLetters[work.family],name:names[work.family].toUpperCase()});
  $('dialogStatus').textContent=t(work.kind==='RUNTIME_STYLE_PILOT'?'archive.status.pilot':'archive.status.study');
  const palette=$('dialogPalette');palette.replaceChildren();
  studies[work.family].swatches.forEach(s=>{const li=document.createElement('li'),chip=document.createElement('i'),name=document.createElement('span'),hex=document.createElement('code');chip.style.setProperty('--swatch',s.hex);name.textContent=t('palette.'+s.label);hex.textContent=s.hex;li.append(chip,name,hex);palette.append(li);});
  if(loadImage||dialog.open||L.mode==='portable')paintImage(dialogImg,work,true);dialogImg.alt=work.alt;
  const familySelect=$('dialogFamilySelect');if(familySelect)familySelect.value=work.family;
  setPickers('data-dialog-pick',work);
 }
 function openArt(id){
  if(navigation.open)closeMenu();renderGallery(position(normalize(id)),true);
  if(!dialog.open){dialog.showModal();lock(dialog);}
  dialog.scrollTop=0;$('closeDialog').focus({preventScroll:true});
 }
 document.querySelectorAll('[data-zoom]').forEach(b=>b.addEventListener('click',()=>openArt(b.dataset.zoom)));
 $('closeDialog').addEventListener('click',()=>closeModal(dialog));
 $('dialogPrev').addEventListener('click',()=>renderGallery(gallery-1));
 $('dialogNext').addEventListener('click',()=>renderGallery(gallery+1));
 const familySelect=$('dialogFamilySelect');
 if(familySelect)familySelect.addEventListener('change',()=>renderGallery(galleryRemembered[familySelect.value]));
 document.querySelectorAll('[data-dialog-pick]').forEach(b=>b.addEventListener('click',()=>renderGallery(position(b.dataset.dialogPick))));
 dialog.addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey)return;
  if(pickerKeys(e,'data-dialog-pick',renderGallery))return;
  if(e.target.closest('[data-gallery-family-select]'))return;
  if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
   e.preventDefault();renderGallery(e.key==='Home'?0:e.key==='End'?works.length-1:gallery+(e.key==='ArrowRight'?1:-1));
  }
 });
 swipe(document.querySelector('.dialog-image'),delta=>renderGallery(gallery+delta));
 $('dialogUseRoute').addEventListener('click',()=>{
  const family=dialogFamily;closeModal(dialog);
  requestAnimationFrame(()=>document.dispatchEvent(new CustomEvent('sbs:use-route',{detail:family})));
 });
 document.addEventListener('sbs:localechange',()=>{works.forEach(w=>Object.assign(w,L.artwork(w.id)));refreshImagesAndLabels();show(active,false);renderGallery(gallery);menuState(navigation.open);currentSection();});
 show(0,false);renderGallery(0);
})();
