// SBS profile handoff + Studio Dispatch. Native, bilingual, never auto-installs.
(()=>{
 'use strict';
 const L=window.SBSLocale,t=(key,params)=>L.t(key,params);
 const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
 const routeMeta={
  'editorial-bold':{sig:'loop',name:'Bold / Neon'},
  'warm-editorial':{sig:'underline',name:'Warm / Editorial'},
  'urban-emerald':{sig:'underline',name:'Urban / Emerald'},
  'kinetic-run':{sig:'underline',name:'Kinetic / Run'},
  'studio-ad':{sig:'pill',name:'Studio / Ad'},
  'swiss-system':{sig:'grid',name:'Swiss / System'},
  'atelier-plum':{sig:'hairline',name:'Atelier / Plum'},
  'riso-lilac':{sig:'halftone',name:'Riso / Lilac'},
  'quiet-luxe':{sig:'bracket',name:'Quiet / Luxe'},
  'organic-form':{sig:'organic',name:'Organic / Form'},
  'y2k-pop':{sig:'chrome',name:'Y2K / Digital Pop'},
  'bauhaus-mod':{sig:'bauhaus',name:'Bauhaus / Mod'}
 };
 const familyToRoute={bold:'editorial-bold',warm:'warm-editorial',emerald:'urban-emerald',kinetic:'kinetic-run',studio:'studio-ad',swiss:'swiss-system',atelier:'atelier-plum',riso:'riso-lilac',quiet:'quiet-luxe',organic:'organic-form',y2k:'y2k-pop',bauhaus:'bauhaus-mod'};
 function useRoute(route){
  const meta=routeMeta[route]||routeMeta['editorial-bold'];
  document.getElementById('f-route').value=route;
  document.getElementById('f-signature').value=meta.sig;
  invalidateCandidate();setStep(1);
  status('route.selected','',{name:meta.name});
  document.getElementById('f-route').focus({preventScroll:true});
  document.getElementById('onboarding').scrollIntoView({behavior:reduced()?'auto':'smooth'});
 }
 document.querySelectorAll('[data-use-route]').forEach(button=>button.addEventListener('click',()=>useRoute(button.dataset.useRoute)));
 document.addEventListener('sbs:use-route',e=>{if(familyToRoute[e.detail])useRoute(familyToRoute[e.detail]);});
 const agents={all:{label:'CLAUDE CODE + CODEX + CURSOR',flags:'-a claude-code -a codex -a cursor'},'claude-code':{label:'CLAUDE CODE',flags:'-a claude-code'},codex:{label:'CODEX',flags:'-a codex'},cursor:{label:'CURSOR',flags:'-a cursor'}};
 let installStage='local',agentTarget='all',copyContext=0;
 const slash=String.fromCharCode(92),stages=new Set(['local','doctor','chat']);
 function renderInstall(){
  const agent=agents[agentTarget];
  document.querySelectorAll('[data-install]').forEach(button=>{const selected=button.dataset.install===installStage;button.classList.toggle('active',selected);button.setAttribute('aria-pressed',String(selected));});
  document.querySelectorAll('[data-agent-target]').forEach(button=>{const selected=button.dataset.agentTarget===agentTarget;button.classList.toggle('active',selected);button.setAttribute('aria-pressed',String(selected));});
  const board=document.getElementById('dispatchBoard');board.dataset.stage=installStage;board.dataset.agent=agentTarget;
  document.getElementById('installMode').textContent=t('install.mode.'+installStage);
  document.getElementById('installActionTitle').textContent=t('install.title.'+installStage);
  document.getElementById('installLabel').textContent=t('install.label.'+installStage);
  const command=installStage==='local'?['npx skills add','  '+L.config.repository_source,'  --skill social-brand-studio',...agent.flags.split(' -a ').map((flag,i)=>'  '+(i===0?flag:'-a '+flag)),'  --copy'].join(' '+slash+'\n'):installStage==='doctor'?['python skills/social-brand-studio/scripts/studio.py','  --vault ./brand-vault doctor'].join(' '+slash+'\n'):t('install.chat.message');
  document.getElementById('installCode').textContent=command;
  document.getElementById('installCode').setAttribute('aria-label',t(installStage==='chat'?'install.aria.chat':'install.aria.command'));
  document.getElementById('installHelp').textContent=t('install.help.'+installStage);
  document.getElementById('installTarget').textContent=t(installStage==='doctor'?'install.target.source':'install.target.agents',{agents:agent.label});
  document.getElementById('agentChoiceNote').textContent=t(installStage==='local'?'page.090':'install.note.'+installStage);
  const label=document.querySelector('#copyInstall [data-copy-label]'),copyLabel=t(installStage==='chat'?'install.copy.chat':'page.085');label.dataset.copyContext=String(++copyContext);label.dataset.copyOperation='';label.dataset.originalLabel=copyLabel;label.textContent=copyLabel;
 }
 document.querySelectorAll('[data-install]').forEach(button=>button.addEventListener('click',()=>{
  if(!stages.has(button.dataset.install))return;installStage=button.dataset.install;renderInstall();
  if(matchMedia('(max-width:980px)').matches)document.querySelector('.dispatch-command').scrollIntoView({behavior:reduced()?'instant':'smooth',block:'start'});
 }));
 document.querySelectorAll('[data-agent-target]').forEach(button=>button.addEventListener('click',()=>{if(!Object.hasOwn(agents,button.dataset.agentTarget))return;agentTarget=button.dataset.agentTarget;renderInstall();}));
 document.addEventListener('sbs:localechange',renderInstall);
 renderInstall();
})();
