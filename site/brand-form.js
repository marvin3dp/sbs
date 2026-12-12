'use strict';
const $=id=>document.getElementById(id);
const LC=window.SBSLocale;
const T=(key,params)=>LC.t(key,params);
const demo=JSON.parse($('demoData').textContent);
const colorKeys=['primary','secondary','accent','background','text'];
const colorDefaults=['#D0D1C7','#D0D1C7','#D0D1C7','#D0D1C7','#D0D1C7'];
const hexRE=/^#[0-9a-fA-F]{6}$/;
const routeNames={'editorial-bold':'Bold editorial','warm-editorial':'Warm editorial','urban-emerald':'Urban emerald','kinetic-run':'Kinetic run','studio-ad':'Studio ad','swiss-system':'Swiss system','atelier-plum':'Atelier plum','riso-lilac':'Riso lilac','quiet-luxe':'Quiet luxe','organic-form':'Organic form','y2k-pop':'Y2K digital pop','bauhaus-mod':'Bauhaus mod'};
const routeTypography={'editorial-bold':{display:'bundled:impact',body:'bundled:ui',serif:'bundled:serif'},'warm-editorial':{display:'bundled:impact',body:'bundled:ui',serif:'bundled:serif'},'urban-emerald':{display:'bundled:slab',body:'bundled:ui',serif:'bundled:script'},'kinetic-run':{display:'bundled:brush',body:'bundled:condensed',serif:'bundled:marker'},'studio-ad':{display:'bundled:tight',body:'bundled:ui',serif:'bundled:serif'},'swiss-system':{display:'bundled:swiss',body:'bundled:mono',serif:'bundled:swiss'},'atelier-plum':{display:'bundled:didone',body:'bundled:mono',serif:'bundled:serif'},'riso-lilac':{display:'bundled:syne',body:'bundled:mono',serif:'bundled:serif'},'quiet-luxe':{display:'bundled:cormorant',body:'bundled:ui',serif:'bundled:serif'},'organic-form':{display:'bundled:fraunces',body:'bundled:sans',serif:'bundled:serif'},'y2k-pop':{display:'bundled:chakra',body:'bundled:mono',serif:'bundled:serif'},'bauhaus-mod':{display:'bundled:bricolage',body:'bundled:ui',serif:'bundled:serif'}};
let step=0,currentCandidate=null,copyOperation=0;
let statusState={key:'form.067',kind:'',params:{}};
function status(key,kind='',params={}){statusState={key,kind,params};renderStatus();}
function resolveParams(params){const result={...params};if(result.fieldKey)result.field=T(result.fieldKey);if(result.colorKey)result.color=T(result.colorKey);return result;}
function renderStatus(){const s=$('formStatus');s.textContent=T(statusState.key,resolveParams(statusState.params));s.className='desk-status '+statusState.kind;}
function setStep(n){
 step=Math.max(0,Math.min(2,n));
 document.querySelectorAll('[data-panel]').forEach(el=>el.hidden=Number(el.dataset.panel)!==step);
 document.querySelectorAll('[data-step]').forEach(el=>{const selected=Number(el.dataset.step)===step;el.classList.toggle('active',selected);el.setAttribute('aria-selected',String(selected));el.tabIndex=selected?0:-1;});
 $('backStep').disabled=step===0;$('nextStep').classList.toggle('hidden',step===2);$('previewJson').classList.toggle('hidden',step!==2);
 $('nextStep').querySelector('span').textContent=T(step===0?'form.069':'form.next.voice');
 $('deskPageLabel').textContent=T(['form.007','form.page.visual','form.page.voice'][step]);$('deskPageNumber').textContent=String(step+1).padStart(2,'0');
}
function csv(id){return $(id).value.split(',').map(x=>x.trim()).filter(Boolean);}
function val(id){return $(id).value.trim();}
function luminance(hex){const c=[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4));return c[0]*.2126+c[1]*.7152+c[2]*.0722;}
function contrast(a,b){const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);}
function syncProof(){
 const name=val('f-name');$('proofName').textContent=name||T('form.proof.name');$('proofName').classList.toggle('is-long',name.length>22);
 $('proofIndustry').textContent=val('f-industry')||T('form.073');
 const route=val('f-route');$('proofRoute').textContent=routeNames[route]||(route==='custom'?T('route.custom'):T('form.078'));
 $('proofVoice').textContent=csv('f-traits').join(' / ')||T('form.081');
 $('proofMemory').textContent=T($('memoryConsent').checked?'form.proof.memory.yes':'form.083');
 const swatches=$('proofPalette').children;let filled=0;
 colorKeys.forEach((key,i)=>{const v=val('c-'+key),valid=hexRE.test(v),color=T('color.'+key),label=valid?color+' '+v.toUpperCase():T('form.color.unset',{color});if(valid)filled++;swatches[i].style.background=valid?v:colorDefaults[i];swatches[i].title=label;swatches[i].setAttribute('aria-label',label);});
 const bg=val('c-background'),fg=val('c-text'),pair=hexRE.test(bg)&&hexRE.test(fg),low=pair&&contrast(bg,fg)<4.5;
 $('proofCover').style.background=pair?bg:'';$('proofCover').style.color=pair?fg:'';$('proofCover').dataset.contrast=pair?(low?'low':'pass'):'unset';
 $('proofAccent').style.background=hexRE.test(val('c-primary'))?val('c-primary'):colorDefaults[0];
 $('proofPaletteNote').textContent=T('form.palette.count',{count:String(filled).padStart(2,'0')})+(filled?T(filled===5&&$('colorsConfirmed').checked?'form.palette.confirmed':'form.palette.pending'):'')+(low?T('form.palette.low'):'');
 $('handoffDraftState').textContent=T(currentCandidate?'form.handoff.ready':'page.080');
}
function updatePalette(){
 const swatches=$('palettePreview').children;
 colorKeys.forEach((k,i)=>{const v=val('c-'+k),valid=hexRE.test(v);if(valid)$('picker-'+k).value=v;swatches[i].style.background=valid?v:colorDefaults[i];swatches[i].setAttribute('aria-label',valid?T('color.'+k)+' '+v:T('form.color.unset',{color:T('color.'+k)}));});
 const bg=val('c-background'),fg=val('c-text');
 if(hexRE.test(bg)&&hexRE.test(fg)){const c=contrast(bg,fg);$('contrastInfo').textContent=T('form.contrast.result',{ratio:c.toFixed(2),result:T(c>=4.5?'form.contrast.pass':'form.contrast.low')});}
 else $('contrastInfo').textContent=T('form.contrast.empty');
 syncProof();
}
function invalidateCandidate(){const had=Boolean(currentCandidate);currentCandidate=null;$('jsonBox').classList.add('hidden');$('jsonOutput').value='';if(had)status('form.status.changed');syncProof();}
function problem(key,params={}){const error=new Error(T(key,resolveParams(params)));error.copyKey=key;error.copyParams=params;return error;}
function buildCandidate(){
 const fieldSets=[['f-name',0,'name'],['f-industry',0,'industry'],['f-offering',0,'offering'],['f-positioning',0,'positioning'],['f-audience',0,'audience'],['f-route',1,'route'],['f-mood',1,'mood'],['f-traits',2,'traits'],['f-caption',2,'caption'],['f-cta',2,'cta'],['f-pillars',2,'pillars']];
 for(const [id,p,label] of fieldSets){if(!val(id)){setStep(p);$(id).focus();throw problem('form.required',{fieldKey:'field.'+label});}}
 for(const k of colorKeys){if(!hexRE.test(val('c-'+k))){setStep(1);$('c-'+k).focus();throw problem('form.hex.error',{colorKey:'color.'+k});}}
 if(!$('colorsConfirmed').checked){setStep(1);throw problem('form.colors.error');}
 if(contrast(val('c-background'),val('c-text'))<4.5){setStep(1);throw problem('form.contrast.error');}
 if(!$('fontConsent').checked){setStep(1);throw problem('form.font.error');}
 if(!$('memoryConsent').checked){setStep(2);throw problem('form.memory.error');}
 if(!val('f-calls')||!val('f-usd')){setStep(2);throw problem('form.budget.empty');}
 const calls=Number(val('f-calls')),usd=Number(val('f-usd'));
 if(!Number.isInteger(calls)||calls<0||calls>100||!Number.isFinite(usd)||usd<0||usd>10000){setStep(2);throw problem('form.budget.error');}
 const palette=Object.fromEntries(colorKeys.map(k=>[k,val('c-'+k).toUpperCase()]));
 const candidate={schema_version:'1.0',name:val('f-name'),industry:val('f-industry'),offering:val('f-offering'),positioning:val('f-positioning'),audience:val('f-audience'),language:val('f-language'),voice:{traits:csv('f-traits'),avoid:csv('f-avoid'),caption_style:val('f-caption'),cta_style:val('f-cta')},visual:{palette,route:val('f-route'),signature:val('f-signature'),photo_mood:csv('f-mood'),photo_avoid:csv('f-photo-avoid'),typography:{...(routeTypography[val('f-route')]||routeTypography['editorial-bold']),license_confirmed:true},logo_asset:null,layout_donts:csv('f-layout-donts')},content_pillars:csv('f-pillars'),constraints:{people_policy:val('f-people'),claims_policy:'user-verified-only',prohibited:[]},defaults:{format:'portrait-3x4',publish_method:'manual',budget:{max_generation_calls:calls,max_estimated_usd:usd}},memory:{consent:true,retention:'until-deleted',store_feedback:$('feedbackConsent').checked}};
 const limits=[[candidate.voice.traits,6,'traits',60,true],[candidate.voice.avoid,20,'words',120,false],[candidate.visual.photo_mood,10,'mood',120,true],[candidate.visual.photo_avoid,20,'photos',150,false],[candidate.visual.layout_donts,20,'layouts',200,false],[candidate.content_pillars,10,'pillars',100,true]];
 for(const [items,max,label,maxChars,required] of limits){if(items.length>max||required&&items.length===0)throw problem('form.list.count',{fieldKey:'field.'+label,max});if(items.some(item=>item.length>maxChars))throw problem('form.list.length',{fieldKey:'field.'+label,max:maxChars});}
 return candidate;
}
async function copyText(text,button){
 const label=button.querySelector('[data-copy-label]')||button,context=label.dataset.copyContext||'',copyLocale=LC.locale;
 const original=label.dataset.originalLabel||label.textContent;label.dataset.originalLabel=original;const operation=String(++copyOperation);label.dataset.copyOperation=operation;
 let ok=false;
 try{if(navigator.clipboard){await navigator.clipboard.writeText(text);ok=true;}}catch(_){}
 if(!ok){const previous=document.activeElement,ta=document.createElement('textarea');ta.value=text;ta.style.cssText='position:fixed;top:0;left:0;opacity:0';document.body.appendChild(ta);ta.focus();ta.select();try{ok=document.execCommand('copy');}catch(_){}ta.remove();if(previous&&previous.isConnected)previous.focus({preventScroll:true});}
 if((label.dataset.copyContext||'')!==context||label.dataset.copyOperation!==operation||LC.locale!==copyLocale)return;
 label.textContent=T(ok?'copy.success':'copy.fallback');
 setTimeout(()=>{if(label.dataset.copyOperation===operation&&LC.locale===copyLocale)label.textContent=label.dataset.originalLabel||original;},1700);
 if(!ok){const output=button.id==='copyJson'?$('jsonOutput'):$(button.dataset.copy);if(output){output.focus({preventScroll:true});if(output.select)output.select();else{const range=document.createRange();range.selectNodeContents(output);const selection=getSelection();selection.removeAllRanges();selection.addRange(range);}}}
}
document.querySelectorAll('[data-step]').forEach(el=>el.addEventListener('click',()=>setStep(Number(el.dataset.step))));
$('nextStep').addEventListener('click',()=>setStep(step+1));$('backStep').addEventListener('click',()=>setStep(step-1));
$('brandTabs').addEventListener('keydown',event=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key))return;event.preventDefault();const next=event.key==='Home'?0:event.key==='End'?2:(step+(['ArrowLeft','ArrowUp'].includes(event.key)?2:1))%3;setStep(next);$('brandTab'+step).focus({preventScroll:true});});
const compactTabs=matchMedia('(max-width:760px)');function orientTabs(){$('brandTabs').setAttribute('aria-orientation',compactTabs.matches?'horizontal':'vertical');}orientTabs();compactTabs.addEventListener('change',orientTabs);
document.querySelectorAll('[data-edit-step]').forEach(button=>button.addEventListener('click',()=>{setStep(Number(button.dataset.editStep));const field=$(button.dataset.editField);field.focus({preventScroll:true});field.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'center'});}));
colorKeys.forEach(k=>{$('picker-'+k).addEventListener('input',()=>{$('c-'+k).value=$('picker-'+k).value.toUpperCase();$('colorsConfirmed').checked=false;updatePalette();invalidateCandidate();});$('c-'+k).addEventListener('input',()=>{$('colorsConfirmed').checked=false;updatePalette();invalidateCandidate();});});
$('brandForm').addEventListener('input',invalidateCandidate);$('brandForm').addEventListener('change',invalidateCandidate);
$('brandForm').addEventListener('submit',event=>{event.preventDefault();try{currentCandidate=buildCandidate();$('jsonOutput').value=JSON.stringify(currentCandidate,null,2);$('jsonBox').classList.remove('hidden');status('form.status.ready','success');syncProof();$('jsonOutput').focus({preventScroll:true});$('jsonBox').scrollIntoView({behavior:'instant',block:'start'});}catch(error){status(error.copyKey||'form.error.unexpected','error',error.copyParams||{});}});
$('copyJson').addEventListener('click',()=>{if(currentCandidate)copyText($('jsonOutput').value,$('copyJson'));});
$('downloadJson').addEventListener('click',()=>{if(!currentCandidate)return;const blob=new Blob([JSON.stringify(currentCandidate,null,2)+'\n'],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download='brand-candidate.json';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),15000);status('form.status.download','success');});
$('loadDemo').addEventListener('click',()=>{
 const e=LC.data.example;
 const map={'f-name':demo.name,'f-industry':e.industry,'f-offering':e.offering,'f-positioning':e.positioning,'f-audience':e.audience,'f-language':e.language,'f-route':demo.visual.route,'f-signature':demo.visual.signature,'f-mood':e.photo_mood.join(', '),'f-photo-avoid':e.photo_avoid.join(', '),'f-layout-donts':e.layout_donts.join(', '),'f-traits':e.traits.join(', '),'f-avoid':e.avoid.join(', '),'f-caption':e.caption_style,'f-cta':e.cta_style,'f-pillars':e.content_pillars.join(', '),'f-people':demo.constraints.people_policy,'f-calls':0,'f-usd':0};
 Object.entries(map).forEach(([k,v])=>$(k).value=v);colorKeys.forEach(k=>$('c-'+k).value=demo.visual.palette[k]);['colorsConfirmed','fontConsent','memoryConsent','feedbackConsent'].forEach(k=>$(k).checked=false);updatePalette();invalidateCandidate();status('form.status.demo');
});
document.querySelectorAll('[data-copy]').forEach(button=>button.addEventListener('click',()=>copyText($(button.dataset.copy).textContent,button)));
document.addEventListener('sbs:localechange',()=>{
 // Locale is presentation only. Never touch user values, consents, step, or candidate bytes.
 copyOperation++;const label=$('copyJson').querySelector('[data-copy-label]');label.dataset.copyOperation='';label.dataset.originalLabel=T('form.090');label.textContent=T('form.090');setStep(step);updatePalette();renderStatus();
});
setStep(0);updatePalette();renderStatus();
// No automatic network, browser storage, provider call, import, or approval.
