/* SBS bilingual publication. Static HTML per locale; progressive in-place switching.
 * No storage, browser-language redirect, provider call, or input translation.
 * Only compiler-validated, first-party copy may be inserted as HTML.
 */
(()=>{
 'use strict';
 const payload=JSON.parse(document.getElementById('copyData').textContent);
 const catalogs=payload.catalogs,config=payload.config;
 const supported=Object.keys(catalogs);let locale=payload.initialLocale;
 const canonical=key=>config.base_url+(key==='id-ID'?'id/':'');
 function t(key,params={}){
  const value=catalogs[locale].messages[key];
  if(typeof value!=='string')throw new Error('Missing SBS copy: '+locale+' / '+key);
  const values={...payload.counts,...params};
  return value.replace(/\{([A-Za-z][\w]*)\}/g,(whole,k)=>Object.hasOwn(values,k)?String(values[k]):whole);
 }
 function metadata(){
  const m=catalogs[locale].metadata;
  document.documentElement.lang=locale;document.title=m.title;
  const set=(selector,value,attribute='content')=>{const el=document.querySelector(selector);if(el)el.setAttribute(attribute,value);};
  set('meta[name="description"]',m.description);set('link[rel="canonical"]',canonical(locale),'href');
  for(const [key,value] of Object.entries({title:m.social_title,description:m.social_description,url:canonical(locale),locale:locale.replace('-','_'),image:config.base_url+'assets/social/og-'+locale+'.jpg','image:alt':m.image_alt}))set('meta[property="og:'+key+'"]',value);
  for(const [key,value] of Object.entries({title:m.social_title,description:m.social_description,image:config.base_url+'assets/social/og-'+locale+'.jpg','image:alt':m.image_alt}))set('meta[name="twitter:'+key+'"]',value);
  const alternate=document.querySelector('meta[property="og:locale:alternate"]');if(alternate)alternate.content=(locale==='en-US'?'id-ID':'en-US').replace('-','_');
  const structured=document.getElementById('structuredData');
  if(structured){const data=JSON.parse(structured.textContent);for(const node of data['@graph']||[])if(node['@type']==='WebPage'){node['@id']=canonical(locale)+'#page';node.url=canonical(locale);node.inLanguage=locale;node.name=m.title;node.description=m.description;}structured.textContent=JSON.stringify(data);}
 }
 function apply(key,{historyMode='none',announce=false}={}){
  if(!supported.includes(key))return false;locale=key;
  document.querySelectorAll('[data-i18n-html]').forEach(el=>{el.innerHTML=t(el.dataset.i18nHtml);});
  for(const attribute of ['aria-label','placeholder','title','alt'])document.querySelectorAll('[data-i18n-'+attribute+']').forEach(el=>el.setAttribute(attribute,t(el.getAttribute('data-i18n-'+attribute))));
  document.querySelectorAll('[data-set-locale]').forEach(link=>{const selected=link.dataset.setLocale===locale;if(selected)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');});
  document.querySelectorAll('[data-question-count]').forEach(el=>{el.textContent=t('questions.count',{count:el.dataset.questionCount});});
  metadata();
  if(historyMode!=='none'){
   try{
    let next;
    if(payload.mode==='web'&&/^https?:$/.test(location.protocol))next=new URL(new URL(canonical(locale)).pathname+location.hash,location.origin);
    else{next=new URL(location.href);next.searchParams.set('lang',locale);}
    history[historyMode==='push'?'pushState':'replaceState']({sbsLocale:locale},'',next);
   }catch(_){/* Opaque-origin previews do not grant History API access. */}
  }
  document.dispatchEvent(new CustomEvent('sbs:localechange',{detail:{locale}}));
  const live=document.getElementById('localeStatus');if(announce&&live)live.textContent=t('language.changed');
  return true;
 }
 window.SBSLocale={get locale(){return locale;},get mode(){return payload.mode;},get media(){return payload.media;},get data(){return catalogs[locale];},config,t,set:apply,artwork:id=>catalogs[locale].artworks[id]};
 document.addEventListener('click',event=>{
  const link=event.target.closest('[data-set-locale]');
  if(!link||event.button>0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  event.preventDefault();if(link.dataset.setLocale!==locale)apply(link.dataset.setLocale,{historyMode:'push',announce:true});
 });
 addEventListener('popstate',event=>{
  let next=event.state&&event.state.sbsLocale;
  if(!supported.includes(next))try{next=payload.mode==='web'?(location.pathname.endsWith('/id/')||location.pathname.endsWith('/id/index.html')?'id-ID':'en-US'):new URL(location.href).searchParams.get('lang')||payload.initialLocale;}catch(_){next=payload.initialLocale;}
  if(next!==locale)apply(next);
 });
 let initial=locale;
 if(payload.mode==='portable')try{const requested=new URL(location.href).searchParams.get('lang');if(supported.includes(requested))initial=requested;}catch(_){}
 // Static snapshots already have translated content. This also handles an explicit offline URL choice.
 apply(initial);
})();
