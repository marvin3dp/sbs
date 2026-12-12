// Browser regression coverage for the self-contained SBS landing, not visual approval.
const {chromium}=require('playwright');
const path=require('path');const {pathToFileURL}=require('url');
const fs=require('fs');const assert=require('assert');const crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),ART=path.join(ROOT,'.test-artifacts'),SHOTS=path.join(ART,'publication-2.4');
fs.mkdirSync(SHOTS,{recursive:true});
const GUIDE=pathToFileURL(path.join(ROOT,'MULAI-DI-SINI.html')).href;
const COPY=JSON.parse(fs.readFileSync(path.join(ROOT,'site/locales/id-ID.json'),'utf8'));const t=k=>COPY.messages[k];
const errors=[],remote=[],centers=[],viewports=[];
const checks=[];
const check=(name,condition)=>{assert(condition,name);checks.push(name);if(process.env.SBS_TEST_PROGRESS)console.error('PASS',name);};
const digest=s=>crypto.createHash('sha256').update(s).digest('hex');
function monitor(page){page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url());});}
async function ready(page){await page.evaluate(()=>document.fonts.ready);/* Hidden-family thumbnails are intentionally lazy; await the visible lead only. */await page.locator('[data-deck-slot="current"] img').evaluate(x=>x.decode());}
async function topOf(page,selector){await page.locator(selector).evaluate(e=>e.scrollIntoView({behavior:'instant',block:'start'}));}
async function noOverflow(page,label){assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,label+' horizontal overflow');}
async function centeredIcons(page,label){
 const result=await page.locator('.icon-button,.note-star,.command-corner').evaluateAll(es=>es.filter(e=>e.getBoundingClientRect().width&&e.getBoundingClientRect().height).map(e=>{
  const icon=e.querySelector('svg');if(!icon)return null;
  const a=e.getBoundingClientRect(),b=icon.getBoundingClientRect(),box=icon.getBBox();
  const point=new DOMPoint(box.x+box.width/2,box.y+box.height/2).matrixTransform(icon.getScreenCTM());
  return {id:e.id||e.className,dx:Math.abs((a.left+a.right-b.left-b.right)/2),dy:Math.abs((a.top+a.bottom-b.top-b.bottom)/2),inkDx:Math.abs(point.x-(a.left+a.right)/2),inkDy:Math.abs(point.y-(a.top+a.bottom)/2)};
 }).filter(Boolean));
 for(const r of result){assert(r.dx<.6&&r.dy<.6&&r.inkDx<.6&&r.inkDy<.6,label+' uncentered '+JSON.stringify(r));}
 centers.push({viewport:label,count:result.length,maxError:Math.max(0,...result.flatMap(r=>[r.dx,r.dy,r.inkDx,r.inkDy]))});
}
async function headingsInsideViewport(page,label){
 const bad=await page.locator('h1,h2,h3').evaluateAll(es=>es.flatMap(e=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].filter(r=>r.width&&r.height&&(r.left<-.5||r.right>innerWidth+.5)).map(r=>({text:e.textContent,left:r.left,right:r.right}));}));
 assert.deepEqual(bad,[],label+' clipped actual heading text');
 const mastheadAligned=await page.locator('h1>span').evaluate(e=>{const r=document.createRange();r.selectNodeContents(e);const b=e.closest('.hero-copy').getBoundingClientRect();return [...r.getClientRects()].every(a=>a.left>=b.left-.5&&a.right<=b.right+.5);});
 assert(mastheadAligned,label+' hero masthead extends outside its grid column');
 const cropped=await page.locator('.study .art-button img,.study-mark').evaluateAll(es=>es.flatMap(e=>{const a=e.getBoundingClientRect(),b=e.closest('.study').getBoundingClientRect();return a.left<b.left-.5||a.right>b.right+.5?[e.className||e.alt]:[];}));
 assert.deepEqual(cropped,[],label+' crops an actual poster or study icon');
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const context=await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1});
 const page=await context.newPage();monitor(page);await page.goto(GUIDE);await ready(page);await page.mouse.move(2,2);
 check('page title retained',(await page.title())===COPY.metadata.title);
 check('26 adaptive questions',(await page.locator('.q-group li').count())===26);
 check('three real archive slots and sixty uniquely identified artworks',(await page.locator('.poster-card').count())===3&&JSON.parse(await page.locator('#archiveData').textContent()).length===60);
 check('hero note uses a centered asterisk, not the old arrow',(await page.locator('.hero-note use').getAttribute('href'))==='#i-star');
 await noOverflow(page,'desktop');await centeredIcons(page,'1440');await headingsInsideViewport(page,'1440');
 check('03/04 legacy wizard, sidebar and Mac terminal shells removed',(await page.locator('.qa-layout,.wizard,.side-panel,.terminal').count())===0);
 check('brand desk has three properly associated tab panels',(await page.locator('#brandTabs [role="tab"]').count())===3&&(await page.locator('#brandForm [role="tabpanel"]').count())===3);
 check('blank proof does not choose brand colors',(await page.locator('#proofPaletteNote').innerText()).startsWith('00 / 05')&&(await page.locator('#c-primary').inputValue())==='');
 const typed='Studio <img src=x onerror=alert(1)> & Co.';
 await page.locator('#f-name').fill(typed);await page.locator('#f-industry').fill('Independent design');
 check('live proof uses literal user text, never HTML',(await page.locator('#proofName').innerText())===typed&&(await page.locator('#proofCover img').count())===0);
 check('industry updates in the live proof',(await page.locator('#proofIndustry').innerText())==='Independent design');
 await page.locator('#brandTab0').focus();await page.keyboard.press('ArrowDown');
 check('vertical tabs support arrow keys and roving focus',(await page.locator('#brandTab1').getAttribute('aria-selected'))==='true'&&(await page.evaluate(()=>document.activeElement.id))==='brandTab1'&&(await page.locator('#brandTab0').getAttribute('tabindex'))==='-1');
 check('page index follows the actual active panel',(await page.locator('#deskPageNumber').innerText())==='02'&&await page.locator('#brandPanel1').isVisible());
 await page.keyboard.press('End');check('End selects the last form tab',(await page.locator('#brandTab2').getAttribute('aria-selected'))==='true');
 await page.keyboard.press('Home');check('Home returns to the identity tab',(await page.locator('#brandTab0').getAttribute('aria-selected'))==='true');
 await page.locator('#f-name').fill('');await page.locator('#f-industry').fill('');

 await page.screenshot({path:path.join(SHOTS,'01-hero-desktop.png')});
 const embedded=await page.locator('#artData').textContent();const images=JSON.parse(embedded);
 for(const [family,folder] of [['bold','bold-neon'],['warm','warm-editorial'],['emerald','urban-emerald'],['kinetic','kinetic-run'],['studio','studio-ad'],['swiss','swiss-system'],['atelier','atelier-plum'],['riso','riso-lilac'],['quiet','quiet-luxe'],['organic','organic-form'],['y2k','y2k-pop'],['bauhaus','bauhaus-mod']]){
  if(family==='bold'||family==='warm'){
   check(family+' shows the original pilot, unfiltered',Buffer.from(images[family+'-01'].split(',')[1],'base64').equals(fs.readFileSync(path.join(ROOT,'examples/calibration',folder,'p01.jpg'))));
  }else{
   check(family+' shows the landing study 01, unfiltered',Buffer.from(images[family+'-01'].split(',')[1],'base64').equals(fs.readFileSync(path.join(ROOT,'examples/landing-studies/posters',family+'-01.jpg'))));
  }
  const palette=JSON.parse(fs.readFileSync(path.join(ROOT,'examples/profiles',folder,'brand.json'))).visual.palette;
  const board=page.locator('[data-study="'+family+'"]');
  const rgb=await board.evaluate(e=>getComputedStyle(e).backgroundColor);
  const hex='#'+rgb.match(/\d+/g).slice(0,3).map(n=>(+n).toString(16).padStart(2,'0')).join('').toUpperCase();
  const expectedBg=(family==='warm'||family==='riso'||family==='quiet')?palette.background:((family==='emerald')?palette.secondary:((family==='kinetic'||family==='swiss'||family==='bauhaus')?palette.primary:palette.text));
  check(family+' board uses its own exact pilot background',hex===expectedBg);
  const swatches=await board.locator('.palette-chip').evaluateAll(es=>es.map(e=>e.dataset.color));
  check(family+' palette contains all five family tokens',swatches.length===5&&JSON.stringify([...swatches].sort())===JSON.stringify([palette.text,palette.background,palette.primary,palette.secondary,palette.accent].sort()));
  check(family+' poster is never recolored',(await board.locator('.art-button img').evaluate(e=>getComputedStyle(e).filter))==='none');
 }
 await page.locator('#deckNext').click();check('deck advances to the second distinct artwork',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-02');
 for(const [family,title] of [['warm','WARM / EDITORIAL'],['emerald','URBAN / EMERALD'],['kinetic','KINETIC / RUN'],['studio','STUDIO / AD'],['swiss','SWISS / SYSTEM'],['atelier','ATELIER / PLUM'],['riso','RISO / LILAC'],['quiet','QUIET / LUXE'],['organic','ORGANIC / FORM'],['y2k','Y2K / DIGITAL POP'],['bauhaus','BAUHAUS / MOD']]){
  await page.locator('[data-deck-family="'+family+'"]').click();
  check('family control switches to '+family,(await page.locator('#deckTitle').innerText())===title&&(await page.locator('#workDeck').getAttribute('data-active'))===family+'-01');
  check('carousel family pressed state tracks active '+family,(await page.locator('[data-deck-family="'+family+'"]').getAttribute('aria-pressed'))==='true');
  const btnBg=await page.waitForFunction((f)=>{const el=document.querySelector('[data-deck-family="'+f+'"]');const bg=getComputedStyle(el).backgroundColor;return(bg!=='rgb(244, 243, 236)'&&bg!=='rgba(0, 0, 0, 0)'&&bg!=='rgb(244, 241, 234)')?bg:false;},family,{timeout:1500}).then(h=>h.jsonValue());
  check('active '+family+' selector button has visible contrast against page paper',Boolean(btnBg));
 }
 await page.locator('[data-deck-family="bold"]').click();await page.locator('[data-deck-slot="current"]').focus();await page.keyboard.press('ArrowRight');
 check('keyboard left/right controls the sixty-work deck',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-03');
 for(const family of ['warm','bold','emerald','kinetic','studio','swiss','atelier','riso','quiet','organic','y2k','bauhaus']){
  await page.locator('[data-zoom="'+family+'"]').click();check(family+' preview opens',await page.locator('#artDialog').isVisible());
  check(family+' preview uses matching profile',(await page.locator('#artDialog').getAttribute('data-family'))===family);
  check(family+' preview repeats all five actual color tokens',(await page.locator('#dialogPalette li').count())===5);
  await centeredIcons(page,'1440 / '+family+' dialog');
  await page.screenshot({path:path.join(SHOTS,'03-dialog-'+family+'-desktop.png')});
  if(family==='warm'){await page.keyboard.press('Escape');}else{await page.locator('#closeDialog').click();}
  check(family+' preview closes',!(await page.locator('#artDialog').isVisible()));
 }
 await page.locator('[data-zoom="warm"]').click();await page.locator('#dialogUseRoute').click();
 await page.waitForFunction(()=>document.getElementById('f-route').value==='warm-editorial');
 check('modal CTA closes the modal and selects route',!(await page.locator('#artDialog').isVisible()));
 check('route does not select primary color',(await page.locator('#c-primary').inputValue())==='');
 check('route does not grant memory consent',!(await page.locator('#memoryConsent').isChecked()));
 check('route CTA also refreshes the live proof',(await page.locator('#proofRoute').innerText())==='Warm editorial');
 await page.locator('[data-step="0"]').click();await page.locator('#loadDemo').click();
 for(const id of ['memoryConsent','fontConsent','colorsConfirmed'])check('demo does not silently grant '+id,!(await page.locator('#'+id).isChecked()));
 await page.locator('[data-step="2"]').click();await page.locator('#previewJson').click();
 check('five color tokens require confirmation',(await page.locator('#formStatus').textContent())===t('form.colors.error'));
 await page.locator('#colorsConfirmed').check();await page.locator('#fontConsent').check();
 await page.locator('[data-step="2"]').click();await page.locator('#previewJson').click();
 check('memory requires explicit permission',(await page.locator('#formStatus').textContent())===t('form.memory.error'));
 await page.locator('#memoryConsent').check();await page.locator('#previewJson').click();
 check('candidate JSON is visible after explicit confirmations',await page.locator('#jsonBox').isVisible());
 check('dispatch truthfully reflects a ready but unimported draft',(await page.locator('#handoffDraftState').textContent())===t('form.handoff.ready'));
 const candidate=JSON.parse(await page.locator('#jsonOutput').inputValue());
 check('candidate uses proper font tokens and no approval',candidate.memory.consent&&candidate.visual.palette.primary==='#D8FF3E'&&candidate.visual.typography.display==='bundled:impact'&&candidate.visual.typography.body==='bundled:ui'&&candidate.visual.typography.license_confirmed===true&&candidate.approval===undefined);
 fs.writeFileSync(path.join(ART,'ui-candidate.json'),JSON.stringify(candidate,null,2));
 await page.locator('#copyJson').click();check('copy feedback preserves its SVG',(await page.locator('#copyJson svg').count())===1);
 await page.locator('[data-step="0"]').click();await page.locator('#f-name').fill('Nama Baru');
 check('editing invalidates stale candidate',!(await page.locator('#jsonBox').isVisible()));
 check('edit also clears stale handoff state',(await page.locator('#handoffDraftState').textContent())===t('page.080'));
 check('edited name is reflected without inventing a logo',(await page.locator('#proofName').innerText())==='Nama Baru'&&/BUKAN DESAIN LOGO/.test(await page.locator('.proof-cover-bottom').innerText()));
 await page.locator('[data-edit-field="f-route"]').click();
 check('review edit link opens and focuses the actual field',await page.locator('#brandPanel1').isVisible()&&(await page.evaluate(()=>document.activeElement.id))==='f-route');
 await page.locator('#c-primary').fill('#123456');
 check('color editing revokes prior token confirmation',!(await page.locator('#colorsConfirmed').isChecked()));
 check('primary paint follows the actual typed HEX',(await page.locator('#proofAccent').evaluate(e=>getComputedStyle(e).backgroundColor))==='rgb(18, 52, 86)');
 await page.locator('#c-background').fill('#FFFFFF');await page.locator('#c-text').fill('#FFFFFF');
 check('low-contrast proof is marked outside the color simulation',/KONTRAS DI BAWAH/.test(await page.locator('#proofPaletteNote').innerText()));
 await page.locator('#colorsConfirmed').check();await page.locator('[data-step="2"]').click();await page.locator('#previewJson').click();
 check('confirmed colors still cannot bypass contrast guard',/4.5:1/.test(await page.locator('#formStatus').innerText())&&!(await page.locator('#jsonBox').isVisible()));
 await page.locator('#c-background').fill('#F3F2E7');await page.locator('#c-text').fill('#10110F');await page.locator('[data-step="0"]').click();

 await topOf(page,'#onboarding');await page.screenshot({path:path.join(SHOTS,'05-brand-builder-desktop.png')});

 const getTargets=async()=>[...(await page.locator('#installCode').innerText()).matchAll(/(?:^|\s)-a\s+(\S+)/g)].map(x=>x[1]);
 check('default dispatch addresses all three supported targets',JSON.stringify(await getTargets())===JSON.stringify(['claude-code','codex','cursor']));
 for(const agent of ['claude-code','codex','cursor']){
  await page.locator('[data-agent-target="'+agent+'"]').click();
  check('selected '+agent+' produces only its own install flag',JSON.stringify(await getTargets())===JSON.stringify([agent]));
  check('selected '+agent+' has one pressed address',(await page.locator('[data-agent-target][aria-pressed="true"]').count())===1&&(await page.locator('[data-agent-target="'+agent+'"]').getAttribute('aria-pressed'))==='true');
 }
 await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{window.__sbsCopied=text;}}}));
 await page.locator('#copyInstall').click();
 check('copy contains the selected command, not a stale preset',(await page.evaluate(()=>window.__sbsCopied))===(await page.locator('#installCode').innerText()));
 await page.evaluate(()=>delete navigator.clipboard);
 await page.locator('[data-install="chat"]').click();await page.waitForTimeout(1800);
 check('mode switch does not restore stale copy-button wording',(await page.locator('#copyInstall [data-copy-label]').textContent())===t('install.copy.chat'));
 check('conversation is explicitly not a shell command',(await page.locator('#installHelp').textContent())===t('install.help.chat'));
 await page.locator('[data-install="local"]').click();
 check('target survives a mode change',JSON.stringify(await getTargets())===JSON.stringify(['cursor']));
 await page.locator('[data-agent-target="all"]').click();
 await page.locator('[data-install="doctor"]').click();check('doctor installation tab works',/studio\.py\s*\\?\s*--vault/.test(await page.locator('#installCode').innerText()));
 await page.locator('[data-install="chat"]').click();check('agent conversation tab preserves pilot gate',/Jangan lanjut batch/.test(await page.locator('#installCode').innerText()));
 await page.locator('[data-install="local"]').click();check('local install command works',/--copy/.test(await page.locator('#installCode').innerText()));
 await page.locator('#copyInstall').click();check('installation copy preserves its SVG',(await page.locator('#copyInstall svg').count())===1);
 await topOf(page,'#arah');await page.mouse.move(2,2);await page.screenshot({path:path.join(SHOTS,'02-gallery-desktop.png')});
 await topOf(page,'#cara-kerja');await page.screenshot({path:path.join(SHOTS,'04-process-desktop.png')});
 await topOf(page,'#install');await page.screenshot({path:path.join(SHOTS,'06-install-desktop.png')});
 // Check actual pixel changes and exact return, not just a CSS class toggle.
 await page.mouse.move(2,2);await page.locator('#particleWord').evaluate(e=>e.scrollIntoView({behavior:'instant',block:'center'}));
 await page.waitForFunction(()=>document.getElementById('particleWord').dataset.particleState==='idle');
 const count=+(await page.locator('#particleWord').getAttribute('data-particle-count'));
 check('SBS glyph is sampled into a bounded real particle set',count>1000&&count<=6200);
 const idle=await page.locator('#particleCanvas').evaluate(e=>e.toDataURL());
 await page.screenshot({path:path.join(SHOTS,'07-footer-intact.png')});
 await page.locator('#particleWord').hover();await page.waitForTimeout(650);
 const scattered=await page.locator('#particleCanvas').evaluate(e=>e.toDataURL());
 check('hover breaks the actual SBS bitmap into particles',digest(idle)!==digest(scattered)&&(await page.locator('#particleWord').getAttribute('aria-pressed'))==='true');
 await page.screenshot({path:path.join(SHOTS,'08-footer-particles.png')});
 await page.mouse.move(2,2);await page.waitForFunction(()=>document.getElementById('particleWord').dataset.particleState==='idle',null,{timeout:6000});
 const restored=await page.locator('#particleCanvas').evaluate(e=>e.toDataURL());
 check('same glyph reforms exactly, pixel for pixel',digest(restored)===digest(idle));
 check('RAF sleeps once letters reform',(await page.locator('#particleWord').getAttribute('data-animating'))==='false');
 await page.locator('#particleWord').focus();await page.keyboard.press('Enter');check('Enter activates particles',(await page.locator('#particleWord').getAttribute('aria-pressed'))==='true');
 await page.keyboard.press('Space');check('Space toggles particles off',(await page.locator('#particleWord').getAttribute('aria-pressed'))==='false');
 await page.keyboard.press('Enter');await page.keyboard.press('Escape');check('Escape reforms the word',(await page.locator('#particleWord').getAttribute('aria-pressed'))==='false');
 await page.locator('#particleWord').hover();await page.evaluate(()=>scrollTo({top:0,behavior:'instant'}));
 await page.waitForFunction(()=>document.getElementById('particleWord').dataset.animating==='false');
 check('particle animation stops outside viewport',(await page.locator('#particleWord').getAttribute('data-animating'))==='false');
 for(const width of [2560,1920,1440,1024,768,390,360,320]){
  await page.setViewportSize({width,height:900});await page.goto(GUIDE);await ready(page);await page.mouse.move(2,2);
  await noOverflow(page,'viewport '+width);await headingsInsideViewport(page,'viewport '+width);await centeredIcons(page,String(width));
  if([768,390,360,320].includes(width))await page.screenshot({path:path.join(SHOTS,'hero-'+width+'.png')});
  await page.locator('#deckNext').click();assert.equal(await page.locator('#workDeck').getAttribute('data-active'),'bold-02');
  if(width<=1100){await page.locator('#menuButton').click();assert.equal(await page.locator('#menuButton').getAttribute('aria-expanded'),'true');await page.keyboard.press('Escape');assert.equal(await page.locator('#menuButton').getAttribute('aria-expanded'),'false');}
  await page.locator('[data-zoom="warm"]').click();await centeredIcons(page,width+' / warm dialog');
  if(width===360)await page.screenshot({path:path.join(SHOTS,'dialog-mobile.png')});
  await page.keyboard.press('Escape');await page.locator('[data-step="1"]').click();check('visual form panel works at '+width,await page.locator('[data-panel="1"]').isVisible());await noOverflow(page,'visual form '+width);
  if(width===360){await topOf(page,'#arah');await page.screenshot({path:path.join(SHOTS,'gallery-mobile.png')});await page.locator('.site-footer').screenshot({path:path.join(SHOTS,'footer-mobile.png')});}

  for(const index of [0,1,2]){await page.locator('[data-step="'+index+'"]').evaluate(b=>b.click());await noOverflow(page,'all form panels '+width+'/'+index);}
  check('tab orientation follows viewport '+width,(await page.locator('#brandTabs').getAttribute('aria-orientation'))===(width<=760?'horizontal':'vertical'));
  for(const mode of ['local','doctor','chat']){await page.locator('[data-install="'+mode+'"]').evaluate(b=>b.click());await noOverflow(page,'all dispatch modes '+width+'/'+mode);}
  for(const group of await page.locator('.q-group').all()){await group.evaluate(e=>e.open=true);await noOverflow(page,'expanded question drawers '+width);}
  check('all panels, dispatch modes and open question drawers fit '+width,true);
  viewports.push({width,height:900,horizontalOverflow:false,headingClipping:false,centeredIcons:true});
 }
 await page.emulateMedia({reducedMotion:'reduce'});
 await page.waitForFunction(()=>document.getElementById('particleWord').dataset.particleState==='static');
 check('reduced motion disables particle animation',(await page.locator('#particleWord').getAttribute('aria-disabled'))==='true');
 check('reduced motion shows the readable DOM fallback',(await page.locator('.footer-monogram').evaluate(e=>getComputedStyle(e).visibility))==='visible');
 check('native sticky stack has static reduced-motion fallback',(await page.locator('.process-card').first().evaluate(e=>getComputedStyle(e).position))==='static');
 check('poster transitions disable for reduced motion',(await page.locator('.poster-card').first().evaluate(e=>getComputedStyle(e).transitionDuration))==='0s');
 await page.locator('.site-footer').screenshot({path:path.join(SHOTS,'footer-reduced-motion.png')});
 const fallbackText=await page.locator('.footer-monogram').evaluate(e=>{const r=document.createRange();r.selectNodeContents(e);const a=r.getBoundingClientRect(),b=e.parentElement.getBoundingClientRect();return a.left>=b.left-.5&&a.right<=b.right+.5;});
 check('static SBS fallback is not horizontally clipped',fallbackText);
 const touch=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});
 const phone=await touch.newPage();monitor(phone);await phone.goto(GUIDE);await ready(phone);
 await phone.locator('#particleWord').evaluate(e=>e.scrollIntoView({behavior:'instant',block:'center'}));
 await phone.waitForFunction(()=>document.getElementById('particleWord').dataset.enhanced==='true');
 await phone.locator('#particleWord').tap();check('touch tap scatters SBS',(await phone.locator('#particleWord').getAttribute('aria-pressed'))==='true');
 await phone.locator('#particleWord').tap();check('second touch tap reforms SBS',(await phone.locator('#particleWord').getAttribute('aria-pressed'))==='false');
 check('canvas DPR is capped at 2',(await phone.locator('#particleCanvas').evaluate(e=>e.width/e.getBoundingClientRect().width))<=2.01);
 await touch.close();
 const noCanvas=await browser.newContext({viewport:{width:390,height:844}});
 await noCanvas.addInitScript(()=>{HTMLCanvasElement.prototype.getContext=()=>null;});
 const fallback=await noCanvas.newPage();monitor(fallback);await fallback.goto(GUIDE);await ready(fallback);
 check('unavailable Canvas keeps SBS visible',(await fallback.locator('#particleWord').getAttribute('data-particle-state'))==='fallback'&&(await fallback.locator('.footer-monogram').evaluate(e=>getComputedStyle(e).visibility))==='visible');
 await noCanvas.close();
 const noMetrics=await browser.newContext({viewport:{width:390,height:844}});
 await noMetrics.addInitScript(()=>{CanvasRenderingContext2D.prototype.measureText=()=>({width:0,actualBoundingBoxAscent:0,actualBoundingBoxDescent:0,actualBoundingBoxLeft:0,actualBoundingBoxRight:0});});
 const legacy=await noMetrics.newPage();monitor(legacy);await legacy.goto(GUIDE);await ready(legacy);
 check('unsupported font metrics keep the static SBS fallback',(await legacy.locator('#particleWord').getAttribute('data-particle-state'))==='fallback'&&(await legacy.locator('.footer-monogram').evaluate(e=>getComputedStyle(e).visibility))==='visible');
 await noMetrics.close();
 // Exercise the same opaque-origin allow-scripts sandbox used by the file viewer.
 const sandboxPage=await context.newPage();monitor(sandboxPage);await sandboxPage.setViewportSize({width:390,height:844});
 await sandboxPage.setContent('<style>html,body{margin:0}iframe{display:block;border:0;width:100vw;height:100vh}</style><iframe sandbox="allow-scripts" title="SBS sandbox"></iframe>');
 await sandboxPage.locator('iframe').evaluate((e,html)=>{e.srcdoc=html;},fs.readFileSync(path.join(ROOT,'MULAI-DI-SINI.html'),'utf8'));
 const frame=await (await sandboxPage.locator('iframe').elementHandle()).contentFrame();await frame.waitForSelector('#hero-title');await frame.evaluate(()=>document.fonts.ready);
 await frame.locator('#deckNext').click();check('deck works inside allow-scripts sandbox',(await frame.locator('#workDeck').getAttribute('data-active'))==='bold-02');
 await frame.locator('[data-zoom="warm"]').click();check('dialog works inside sandbox',await frame.locator('#artDialog').isVisible());await frame.locator('#closeDialog').click();
 await frame.locator('#particleWord').evaluate(e=>e.scrollIntoView({behavior:'instant',block:'center'}));
 await frame.waitForFunction(()=>document.getElementById('particleWord').dataset.enhanced==='true');check('particle footer initializes inside sandbox',+(await frame.locator('#particleWord').getAttribute('data-particle-count'))>800);

 await frame.locator('#f-name').fill('Sandbox Brand');
 check('brand proof works in opaque-origin sandbox',(await frame.locator('#proofName').innerText())==='Sandbox Brand');
 await frame.locator('[data-agent-target="codex"]').click();
 check('agent address changes in opaque-origin sandbox',/ -a codex/.test(await frame.locator('#installCode').innerText())&&!/ -a cursor/.test(await frame.locator('#installCode').innerText()));
 await frame.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{configurable:true,value:undefined});document.execCommand=()=>false;});
 await frame.locator('#copyInstall').click();
 check('denied clipboard selects the actual command for manual copying',(await frame.evaluate(()=>document.activeElement.id))==='installCode'&&(await frame.evaluate(()=>getSelection().toString()))===(await frame.locator('#installCode').innerText()));
 check('failed clipboard still preserves the SVG',(await frame.locator('#copyInstall svg').count())===1);
 check('zero automatic external HTTP(S) requests',remote.length===0);check('zero page errors',errors.length===0);
 const report={landingVersion:'2.4.0',skillRuntimeVersion:'2.0.0',engine:'Playwright Chromium',viewports,iconGeometry:centers,brandDesk:{liveProof:true,realTabKeyboard:true,explicitConsent:true,contrastGuard:true,noAutosave:true,editLinks:true},dispatch:{agentTargets:4,modes:3,realCopyPayload:true,clipboardFallback:true,noAutomaticInstall:true},particles:{desktopCount:count,cap:6200,hoverChangesActualCanvas:true,pixelExactReformation:true,touch:true,keyboard:true,reducedMotion:true,canvasFallback:true,offscreenPause:true,sandbox:true},assertionCount:checks.length,assertions:checks,remoteRequests:remote.length,pageErrors:errors,notVisualApproval:true};
 fs.writeFileSync(path.join(ART,'browser-report.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
