// Real bilingual / SEO / state-preservation checks. Not aesthetic approval.
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path'),assert=require('assert');
const {spawn,spawnSync}=require('child_process');const {pathToFileURL}=require('url');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'.test-artifacts','publication-2.4');fs.mkdirSync(OUT,{recursive:true});
const locales=['en-US','id-ID'],catalogs=Object.fromEntries(locales.map(l=>[l,JSON.parse(fs.readFileSync(path.join(ROOT,'site/locales',l+'.json'),'utf8'))]));
const pubConfig=JSON.parse(fs.readFileSync(path.join(ROOT,'site/publication.json'),'utf8'));const basePath=new URL(pubConfig.base_url).pathname.replace(/\/$/,'')+'/';
const t=(locale,key,params={})=>catalogs[locale].messages[key].replace(/\{(\w+)\}/g,(whole,key)=>Object.hasOwn(params,key)?params[key]:whole);
const checks=[],errors=[],requests=[],viewports=[];let BASE='';
function check(name,value){assert(value,name);checks.push(name);if(process.env.SBS_TEST_PROGRESS)console.error('PASS',name);}
function watch(page){page.on('pageerror',e=>{errors.push(e.message);console.error('PAGE ERROR',e.message);});page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});}
async function ready(page){await page.waitForFunction(()=>document.documentElement.dataset.sbsReady==='true',null,{timeout:10000});await page.evaluate(()=>document.fonts.ready);await page.locator('[data-deck-slot="current"] img').evaluate(i=>i.decode());}
async function change(page,locale,scope='.studio-header-actions'){await page.locator(scope+' [data-set-locale="'+locale+'"]').click();await page.waitForFunction(locale=>SBSLocale.locale===locale,locale);}
async function snapshot(page){return page.evaluate(()=>({fields:[...document.querySelectorAll('#brandForm input,#brandForm select,#brandForm textarea,#jsonOutput')].map(e=>[e.id,e.type==='checkbox'?e.checked:e.value]),panel:document.querySelector('[data-step][aria-selected="true"]').dataset.step,agent:document.getElementById('dispatchBoard').dataset.agent,mode:document.getElementById('dispatchBoard').dataset.stage,hero:document.getElementById('workDeck').dataset.active,gallery:document.getElementById('artDialog').dataset.work,dialogOpen:document.getElementById('artDialog').open,jsonVisible:!document.getElementById('jsonBox').classList.contains('hidden')}));}
async function fit(page,description){
 const bad=await page.evaluate(()=>{
  const bad=[];if(document.documentElement.scrollWidth>innerWidth+1)bad.push('document width');
  for(const e of document.querySelectorAll('h1,h2,h3')){const range=document.createRange();range.selectNodeContents(e);for(const r of range.getClientRects())if(r.width&&r.height&&(r.left<-.5||r.right>innerWidth+.5))bad.push(e.textContent.trim());}
  const h=document.querySelector('h1>span'),column=h.closest('.hero-copy').getBoundingClientRect(),r=document.createRange();r.selectNodeContents(h);if([...r.getClientRects()].some(a=>a.left<column.left-.5||a.right>column.right+.5))bad.push('masthead column');return bad;
 });check(description+' fits actual text and page width',bad.length===0||(()=>{console.error(bad);return false})());
}
async function startPreview(){
 const python=process.env.PYTHON||'python3';const built=spawnSync(python,['tools/build_site.py'],{cwd:ROOT,encoding:'utf8'});assert.equal(built.status,0,built.stderr);
 const child=spawn(python,['tools/preview_site.py','--port','0'],{cwd:ROOT,stdio:['ignore','pipe','pipe']});child.stderr.on('data',()=>{});
 const port=await new Promise((resolve,reject)=>{const timeout=setTimeout(()=>reject(Error('Public preview did not start')),15000);child.once('error',reject);child.once('exit',c=>reject(Error('Preview exited '+c)));child.stdout.on('data',chunk=>{const m=String(chunk).match(/0\.0\.0\.0:(\d+)/);if(m){clearTimeout(timeout);resolve(m[1]);}});});return {process:child,base:'http://127.0.0.1:'+port+basePath};
}
(async()=>{let browser,server;try{
 const preview=await startPreview();server=preview.process;BASE=preview.base;
 browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 // A browser's Indonesian preference must not redirect or replace the English root.
 const context=await browser.newContext({viewport:{width:1440,height:1000},locale:'id-ID'}),page=await context.newPage();watch(page);await page.goto(BASE);await ready(page);
 check('root remains English despite an Indonesian browser preference',await page.locator('html').getAttribute('lang')==='en-US'&&page.url()===BASE);
 check('public install command uses the actual repository',/npx skills add[\s\\]+marvin3dp\/sbs/.test(await page.locator('#installCode').textContent()));
 check('hidden enlarged poster is not fetched before opening the study room',await page.locator('#dialogImage').getAttribute('src')===null);
 check('public initial HTML contains no embedded JPEG payload',!fs.readFileSync(path.join(ROOT,'_site/index.html'),'utf8').includes('data:image/jpeg;base64,'));
 for(const locale of locales){
  await page.goto(BASE+(locale==='id-ID'?'id/':''));await ready(page);
  check(locale+' static title and description',await page.title()===catalogs[locale].metadata.title&&await page.locator('meta[name="description"]').getAttribute('content')===catalogs[locale].metadata.description);
  check(locale+' real canonical URL',await page.locator('link[rel="canonical"]').getAttribute('href')===pubConfig.base_url+(locale==='id-ID'?'id/':''));
  check(locale+' native language current-state is correct',await page.locator('.studio-header-actions [data-set-locale="'+locale+'"]').getAttribute('aria-current')==='page');
  check(locale+' three question counters are localized',await page.locator('[data-question-count]').evaluateAll((els,values)=>els.every(e=>e.textContent===values[e.dataset.questionCount]),Object.fromEntries(Array.from({length:27},(_,n)=>[String(n),t(locale,'questions.count',{count:n})]))));
  check(locale+' unselected brand does not acquire primary or consents',await page.locator('#c-primary').inputValue()===''&&!(await page.locator('#memoryConsent').isChecked())&&!(await page.locator('#colorsConfirmed').isChecked()));
 }
 // Semantic form errors translate their field names, not stale translated parameters.
 await page.locator('[data-step="2"]').click();await page.locator('#previewJson').click();await change(page,'en-US');
 check('an existing validation error translates the field name',await page.locator('#formStatus').textContent()===t('en-US','form.required',{field:t('en-US','field.name')}));
 await change(page,'id-ID');await page.locator('#loadDemo').click();await page.locator('#f-language').selectOption('en');await page.locator('#f-name').fill('Studio <img src=x onerror=alert(1)> & Co.');
 await page.locator('[data-step="1"]').click();await page.locator('#colorsConfirmed').check();await page.locator('#fontConsent').check();await page.locator('[data-step="2"]').click();await page.locator('#memoryConsent').check();await page.locator('#feedbackConsent').check();await page.locator('#previewJson').click();
 const candidate=await page.locator('#jsonOutput').inputValue();check('candidate remains unapproved with zero authorized generation budget',JSON.parse(candidate).approval===undefined&&JSON.parse(candidate).defaults.budget.max_generation_calls===0);
 await page.locator('[data-agent-target="cursor"]').click();await page.locator('[data-install="chat"]').click();await page.locator('[data-deck-pick="bold-04"]').click();await page.evaluate(()=>history.replaceState(history.state,'',location.pathname+'#onboarding'));
 const state=await snapshot(page);await change(page,'en-US');
 check('language switch preserves every form value, four consents, JSON bytes, panel, agent, mode and hero',JSON.stringify(await snapshot(page))===JSON.stringify(state));
 check('brand language is independent of UI language',await page.locator('#f-language').inputValue()==='en');
 check('user HTML-like text remains literal after translation',await page.locator('#proofName').textContent()==='Studio <img src=x onerror=alert(1)> & Co.'&&await page.locator('#proofName img').count()===0);
 check('English switch uses actual root path and preserves fragment',page.url()===BASE+'#onboarding');
 check('locale status announcement is localized',await page.locator('#localeStatus').textContent()===t('en-US','language.changed'));
 await page.goBack();await page.waitForFunction(()=>SBSLocale.locale==='id-ID');check('Back restores Indonesian without losing candidate bytes',await page.locator('#jsonOutput').inputValue()===candidate);
 await page.goForward();await page.waitForFunction(()=>SBSLocale.locale==='en-US');check('Forward restores English without losing candidate bytes',await page.locator('#jsonOutput').inputValue()===candidate);
 // The gallery exposes its own language switch inside native modality.
 await page.locator('[data-zoom="warm-03"]').click();const galleryState=await snapshot(page);await change(page,'id-ID','#artDialog');
 check('gallery locale switch preserves the exact artwork and native open state',JSON.stringify(await snapshot(page))===JSON.stringify(galleryState));
 check('gallery title and image alt really translate',await page.locator('#dialogPosterTitle').textContent()===catalogs['id-ID'].artworks['warm-03'].title&&await page.locator('#dialogImage').getAttribute('alt')===catalogs['id-ID'].artworks['warm-03'].alt);
 check('localized gallery still labels the artwork unapproved',/BELUM DISETUJUI/.test(await page.locator('#dialogStatus').textContent()));
 await page.locator('#closeDialog').click();check('gallery still returns focus to its real opener',await page.evaluate(()=>document.activeElement.dataset.zoom)==='warm-03');
 // A pending clipboard response must not overwrite the newly selected language/mode.
 await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>new Promise(resolve=>window.__resolveCopy=resolve)}}));
 await page.locator('#copyInstall').click();await change(page,'en-US');await page.evaluate(()=>window.__resolveCopy());
 check('late clipboard completion cannot restore stale language',await page.locator('#copyInstall [data-copy-label]').textContent()===t('en-US','install.copy.chat'));
 check('unsupported locale is rejected without mutation',await page.evaluate(()=>SBSLocale.set('fr-FR')===false&&SBSLocale.locale==='en-US'));
 // Desktop, tablet, phone, and both edges of the compact breakpoint, in BOTH languages.
 for(const width of [320,360,390,600,768,850,1024,1100,1101,1280,1440,1920,2560])for(const locale of locales){
  await page.setViewportSize({width,height:900});await page.goto(BASE+(locale==='id-ID'?'id/':''));await ready(page);await fit(page,locale+'/'+width);
  for(const step of [0,1,2]){await page.locator('[data-step="'+step+'"]').evaluate(e=>e.click());check(locale+'/'+width+' brand panel '+step+' fits',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));}
  for(const mode of ['local','doctor','chat']){await page.locator('[data-install="'+mode+'"]').evaluate(e=>e.click());check(locale+'/'+width+' dispatch '+mode+' fits',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));}
  await page.locator('.q-group').evaluateAll(es=>es.forEach(e=>e.open=true));check(locale+'/'+width+' all 26 question rows fit',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  if([320,768,1440].includes(width)){
   await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));await page.screenshot({path:path.join(OUT,'public-hero-'+width+'-'+locale+'.png')});
   await page.locator('[data-zoom="warm-03"]').click();check(locale+'/'+width+' modal header language controls do not overflow',await page.locator('#artDialog').evaluate(e=>e.scrollWidth<=e.clientWidth+1));
   await page.locator('#dialogImage').evaluate(i=>i.decode());await page.locator('#artDialog').screenshot({path:path.join(OUT,'public-study-'+width+'-'+locale+'.png')});await page.keyboard.press('Escape');
  }
  if(width<=1100){
   await page.locator('#menuButton').click();const next=locale==='en-US'?'id-ID':'en-US';await change(page,next,'#navigationDialog');
   check(locale+'/'+width+' menu can change language without closing or unlocking',await page.locator('#navigationDialog').evaluate(e=>e.open)&&await page.evaluate(()=>document.body.style.overflow==='hidden'));
   check(locale+'/'+width+' menu has no horizontal overflow',await page.locator('#navigationDialog').evaluate(e=>e.scrollWidth<=e.clientWidth+1));
   await page.keyboard.press('Escape');check(locale+'/'+width+' menu Escape still restores focus',await page.evaluate(()=>document.activeElement.id)==='menuButton');
  }
  viewports.push({width,locale,height:900,noOverflow:true});
 }
 // Genuine static, indexable content with JavaScript disabled; no locale redirect.
 const staticContext=await browser.newContext({javaScriptEnabled:false,locale:'id-ID',viewport:{width:1440,height:1000}}),staticPage=await staticContext.newPage();watch(staticPage);
 for(const locale of locales){await staticPage.goto(BASE+(locale==='id-ID'?'id/':''));check(locale+' works as translated static content with JavaScript disabled',(await staticPage.locator('h1').textContent()).includes(locale==='en-US'?'BRAND FIRST.':'BRAND DULU.')&&await staticPage.locator('html').getAttribute('lang')===locale);}
 await staticContext.close();
 // Portable cold-start query and opaque-origin viewer switch use the same embedded catalogs.
 const portable=await context.newPage();watch(portable);await portable.goto(pathToFileURL(path.join(ROOT,'MULAI-DI-SINI.html')).href+'?lang=en-US');await ready(portable);
 check('offline explicit URL can cold-start in English',await portable.locator('html').getAttribute('lang')==='en-US');
 const host=await context.newPage();watch(host);await host.setViewportSize({width:390,height:844});await host.setContent('<style>body{margin:0}iframe{width:100vw;height:100vh;border:0}</style><iframe sandbox="allow-scripts"></iframe>');await host.locator('iframe').evaluate((e,source)=>e.srcdoc=source,fs.readFileSync(path.join(ROOT,'MULAI-DI-SINI.html'),'utf8'));
 const frame=await (await host.locator('iframe').elementHandle()).contentFrame();await frame.waitForSelector('#hero-title');await frame.locator('#f-name').fill('Sandbox Brand');await frame.locator('.studio-header-actions [data-set-locale="en-US"]').click();
 check('opaque-origin sandbox switches language without losing input',await frame.locator('html').getAttribute('lang')==='en-US'&&await frame.locator('#f-name').inputValue()==='Sandbox Brand');
 await frame.locator('#menuButton').click();check('translated sandbox navigation remains usable',await frame.locator('#navigationDialog').isVisible());await host.keyboard.press('Escape');
 // Reduced motion and missing canvas labels also follow the active locale.
 await page.emulateMedia({reducedMotion:'reduce'});await page.evaluate(()=>SBSLocale.set('id-ID'));await page.waitForFunction(()=>document.getElementById('particleWord').dataset.particleState==='static');
 check('reduced-motion hint is Indonesian',await page.locator('#particleHint').textContent().then(s=>s.includes(t('id-ID','particle.reduced'))));await page.evaluate(()=>SBSLocale.set('en-US'));
 check('existing reduced-motion fallback translates without enabling animation',await page.locator('#particleWord').getAttribute('aria-label')===t('en-US','particle.static.aria')&&await page.locator('#particleWord').getAttribute('aria-disabled')==='true');
 // The development preview serves only generated public files, never source/private paths.
 for(const route of ['../README.md','site/publication.json','brand-vault/brand.json','%2e%2e/.git/config','assets/../../README.md']){const response=await context.request.get(BASE+route);check('protected preview rejects '+route,response.status()===404);}
 const foreign=requests.filter(u=>!u.startsWith(BASE));check('all automatic website requests stay on its own origin and base path',foreign.length===0);check('all bilingual browser cases have zero page errors',errors.length===0);
 const report={landingVersion:'2.4.0',engine:'Playwright Chromium',scope:'Bilingual public/static/offline publication',assertionCount:checks.length,assertions:checks,viewports,staticWithoutJavaScript:true,noBrowserLanguageRedirect:true,historyState:true,candidateBytesPreserved:true,consentPreserved:true,opaqueOrigin:true,externalRequests:foreign,pageErrors:errors,notVisualApproval:true};fs.writeFileSync(path.join(ROOT,'.test-artifacts/publication-report.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
}finally{if(browser)await browser.close();if(server)server.kill();}})().catch(e=>{console.error(e);process.exit(1)});
