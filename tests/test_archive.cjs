// Actual 10-work / Studio Index browser behavior. Technical evidence, NOT design approval.
const {chromium}=require('playwright');const path=require('path');const {pathToFileURL}=require('url');const fs=require('fs');const assert=require('assert');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'.test-artifacts','publication-2.4'),URL=pathToFileURL(path.join(ROOT,'MULAI-DI-SINI.html')).href;
fs.mkdirSync(OUT,{recursive:true});const checks=[],errors=[],remote=[],dimensions=[];
function check(label,value){assert(value,label);checks.push(label);}
function monitor(page){page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url());});}
async function ready(page){await page.evaluate(()=>document.fonts.ready);/* Hidden-family thumbnails are intentionally lazy; await the visible lead only. */await page.locator('[data-deck-slot="current"] img').evaluate(x=>x.decode());}
async function loopFocus(page,dialog){
 const ends=await page.locator(dialog).evaluate(d=>{const es=[...d.querySelectorAll('a[href],button:not([disabled]),select:not([disabled]),[tabindex]:not([tabindex="-1"])')].filter(e=>e.tabIndex>=0&&e.getClientRects().length);es.at(-1).focus();return {first:es[0].id||es[0].outerHTML,last:es.at(-1).id||es.at(-1).outerHTML};});
 await page.keyboard.press('Tab');const first=await page.evaluate(()=>document.activeElement.id||document.activeElement.outerHTML);assert.equal(first,ends.first,'forward focus containment');
 await page.keyboard.press('Shift+Tab');const last=await page.evaluate(()=>document.activeElement.id||document.activeElement.outerHTML);assert.equal(last,ends.last,'backward focus containment');
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});const context=await browser.newContext({viewport:{width:1440,height:1000}});const page=await context.newPage();monitor(page);await page.goto(URL);await ready(page);
 const works=JSON.parse(await page.locator('#archiveData').textContent()),images=JSON.parse(await page.locator('#artData').textContent());
 check('archive exposes exactly sixty stable, unique works',works.length===60&&new Set(works.map(w=>w.id)).size===60);
 check('families remain five each across twelve families, without approval',['bold','warm','emerald','kinetic','studio','swiss','atelier','riso','quiet','organic','y2k','bauhaus'].every(f=>works.filter(w=>w.family===f).length===5)&&works.every(w=>w.approved===false));
 for(let i=0;i<60;i++){
  const w=works[i];check('hero reaches '+w.id,(await page.locator('#workDeck').getAttribute('data-active'))===w.id);
  check('hero uses actual poster bytes '+w.id,(await page.locator('[data-deck-slot="current"] img').getAttribute('src'))===images[w.id]);
  check('rear cards stay inside '+w.family+' for '+w.id,(await page.locator('#workDeck .poster-card').evaluateAll(es=>new Set(es.map(e=>e.dataset.family)).size))===1);
  await page.locator('#deckNext').click();
 }
 check('sixty next steps wrap exactly to the first work',(await page.locator('#deckCount').innerText())==='01 / 60');
 await page.waitForTimeout(700);check('hero does not autoplay',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-01');
 await page.locator('[data-deck-slot="current"]').focus();await page.keyboard.press('End');check('hero End reaches work sixty',(await page.locator('#workDeck').getAttribute('data-active'))==='bauhaus-05');await page.keyboard.press('Home');
 check('hero Home and focused control are stable',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-01'&&(await page.evaluate(()=>document.activeElement.dataset.deckSlot))==='current');
 await page.locator('[data-deck-pick="bold-03"]').click();await page.keyboard.press('ArrowRight');
 check('hero thumbnails have real roving arrow navigation',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-04'&&(await page.evaluate(()=>document.activeElement.dataset.deckPick))==='bold-04');
 await page.locator('[data-deck-family="warm"]').click();await page.locator('[data-deck-family="bold"]').click();
 check('hero remembers the current work per visual family',(await page.locator('#workDeck').getAttribute('data-active'))==='bold-04');
 await page.locator('[data-deck-slot="current"]').click();check('hero front print opens the exact enlarged work',(await page.locator('#artDialog').getAttribute('data-work'))==='bold-04');await page.locator('#closeDialog').click();
 check('hero enlargement restores focus to its print',(await page.evaluate(()=>document.activeElement.dataset.deckSlot))==='current');
 // Every print in section 01 directly opens its own unfiltered poster.
 for(const w of works){
  await page.locator('[data-zoom="'+w.id+'"]').click();await page.locator('#dialogImage').evaluate(e=>e.decode());
  check('register opens '+w.id,(await page.locator('#artDialog').getAttribute('data-work'))===w.id&&(await page.locator('#dialogImage').getAttribute('src'))===images[w.id]);
  check('popup metadata and palette follow '+w.id,(await page.locator('#artDialog').getAttribute('data-family'))===w.family&&(await page.locator('#dialogPosterTitle').textContent())===w.title&&(await page.locator('#dialogPalette li').count())===5&&/BELUM DISETUJUI/.test(await page.locator('#dialogStatus').innerText()));
  check('popup never filters or stretches '+w.id,await page.locator('#dialogImage').evaluate(e=>getComputedStyle(e).filter==='none'&&e.naturalWidth===1080&&e.naturalHeight===1440));
  await page.screenshot({path:path.join(OUT,'study-'+w.id+'.png')});
  await page.locator('#closeDialog').click();check('popup returns focus to register '+w.id,(await page.evaluate(()=>document.activeElement.dataset.zoom))===w.id);
 }
 await page.locator('[data-zoom="bold-01"]').click();
 for(let i=0;i<60;i++){
  check('popup manual sequence reaches '+works[i].id,(await page.locator('#artDialog').getAttribute('data-work'))===works[i].id);
  await page.locator('#dialogNext').click();check('next keeps its focused control '+i,(await page.evaluate(()=>document.activeElement.id))==='dialogNext');
 }
 await loopFocus(page,'#artDialog');check('popup contains forward and reverse keyboard focus',true);
 await page.locator('#dialogFamilySelect').selectOption('warm');await page.locator('[data-dialog-pick="warm-03"]').click();await page.keyboard.press('ArrowRight');
 check('popup contact sheet has roving keyboard focus',(await page.locator('#artDialog').getAttribute('data-work'))==='warm-04'&&(await page.evaluate(()=>document.activeElement.dataset.dialogPick))==='warm-04');
 await page.keyboard.press('Escape');check('Escape closes the real popup',!(await page.locator('#artDialog').isVisible()));
 await page.locator('[data-zoom="bold"]').click();await page.mouse.click(4,4);check('backdrop click closes the popup',!(await page.locator('#artDialog').isVisible()));
 // Genuine tablet and phone menus, including the one-pixel desktop breakpoint.
 for(const width of [320,360,390,600,768,850,1024,1100,1101,1280,1440,1920,2560]){
  await page.setViewportSize({width,height:900});await page.goto(URL);await ready(page);
  const compact=width<=1100;
  check('correct indexed navigation mode at '+width,(await page.locator('#menuButton').isVisible())===compact&&(await page.locator('#primaryNav').isVisible())===!compact);
  check('no page horizontal overflow at '+width,await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  if(compact){
   await page.locator('#menuButton').click();check('native index opens at '+width,await page.locator('#navigationDialog').evaluate(e=>e.open)&&(await page.locator('#menuButton').getAttribute('aria-expanded'))==='true');
   check('index locks background scroll at '+width,(await page.evaluate(()=>document.body.style.overflow))==='hidden');
   const iconError=await page.locator('#closeNavigation,.index-button-glyph').evaluateAll(es=>Math.max(...es.map(e=>{const a=e.getBoundingClientRect(),svg=e.querySelector('svg'),b=svg.getBBox(),p=new DOMPoint(b.x+b.width/2,b.y+b.height/2).matrixTransform(svg.getScreenCTM());return Math.max(Math.abs(p.x-(a.left+a.right)/2),Math.abs(p.y-(a.top+a.bottom)/2));})));
   check('index close X and button glyph are geometrically centered at '+width,iconError<.6);
   check('all five destinations and no index overflow at '+width,(await page.locator('.index-links li a').count())===5&&await page.locator('#navigationDialog').evaluate(e=>e.scrollWidth<=e.clientWidth));
   await loopFocus(page,'#navigationDialog');check('index keyboard focus is contained at '+width,true);
   await page.screenshot({path:path.join(OUT,'index-'+width+'.png')});await page.keyboard.press('Escape');
   await page.waitForFunction(()=>document.getElementById('menuButton').getAttribute('aria-expanded')==='false');
   check('Escape unlocks and returns focus at '+width,(await page.evaluate(()=>document.activeElement.id))==='menuButton'&&(await page.evaluate(()=>document.body.style.overflow))==='');
   await page.locator('#menuButton').click();await page.locator('.index-links a[href="#notes"]').click();
   await page.waitForFunction(()=>document.activeElement.id==='notes-title');
   check('index link closes and focuses its destination at '+width,!(await page.locator('#navigationDialog').isVisible())&&(await page.evaluate(()=>document.activeElement.id))==='notes-title');
  }
  dimensions.push({width,height:900,compact,noHorizontalOverflow:true});
 }
 await page.setViewportSize({width:1024,height:900});await page.locator('#menuButton').click();await page.setViewportSize({width:1440,height:900});await page.waitForFunction(()=>!document.getElementById('navigationDialog').open);
 check('tablet-to-desktop resize never leaves a hidden modal lock',(await page.evaluate(()=>document.body.style.overflow))===''&&(await page.locator('#menuButton').getAttribute('aria-expanded'))==='false');
 await page.emulateMedia({reducedMotion:'reduce'});await page.locator('[data-deck-slot="current"]').focus();await page.keyboard.press('End');
 check('reduced-motion archive remains fully usable',(await page.locator('#workDeck').getAttribute('data-active'))==='bauhaus-05'&&await page.locator('.poster-card').first().evaluate(e=>getComputedStyle(e).transitionDuration==='0s'));
 // Real Chromium touch input, not just changing a dataset or calling click().
 const mobile=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});const phone=await mobile.newPage();monitor(phone);await phone.goto(URL);await ready(phone);
 await phone.locator('#workDeck').evaluate(e=>e.scrollIntoView({behavior:'instant',block:'center'}));const area=await phone.locator('#workDeck').boundingBox();const cdp=await mobile.newCDPSession(phone);const x=area.x+area.width*.72,y=area.y+area.height*.55;
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-70,y:y+1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 check('real touch swipe advances the artwork',(await phone.locator('#workDeck').getAttribute('data-active'))==='bold-02');
 check('swipe does not accidentally open the enlargement',!(await phone.locator('#artDialog').isVisible()));
 // A horizontal swipe must not eat the next genuine navigation tap.
 await phone.locator('#menuButton').tap();check('real touch opens the full-screen index',await phone.locator('#navigationDialog').isVisible());await phone.locator('#closeNavigation').tap();
 await phone.locator('[data-zoom="bauhaus-05"]').tap();
 const photo=await phone.locator('.dialog-image').boundingBox(),px=photo.x+photo.width*.7,py=photo.y+photo.height*.5;
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:px,y:py}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:px-75,y:py+1}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 check('real touch swipe also reaches the next poster in the popup',(await phone.locator('#artDialog').getAttribute('data-work'))==='bold-01');
 await phone.locator('#closeDialog').tap();check('popup swipe never eats its next close tap',!(await phone.locator('#artDialog').isVisible()));
 await phone.goto(URL);await ready(phone);await phone.locator('#workDeck').evaluate(e=>e.scrollIntoView({behavior:'instant',block:'center'}));
 const vertical=await phone.locator('#workDeck').boundingBox(),vx=vertical.x+vertical.width*.6,vy=vertical.y+vertical.height*.6,beforeScroll=await phone.evaluate(()=>scrollY);
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:vx,y:vy}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:vx+1,y:vy-100}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await phone.waitForFunction(y=>scrollY!==y,beforeScroll);
 check('vertical touch still scrolls the page without changing artwork',(await phone.locator('#workDeck').getAttribute('data-active'))==='bold-01');
 await mobile.close();
 // Opaque-origin viewer: both native dialogs and all sixty inline images stay local.
 const host=await context.newPage();monitor(host);await host.setViewportSize({width:768,height:900});await host.setContent('<style>body{margin:0}iframe{border:0;width:100vw;height:100vh}</style><iframe sandbox="allow-scripts"></iframe>');await host.locator('iframe').evaluate((e,html)=>e.srcdoc=html,fs.readFileSync(path.join(ROOT,'MULAI-DI-SINI.html'),'utf8'));
 const frame=await (await host.locator('iframe').elementHandle()).contentFrame();await frame.waitForSelector('#hero-title');await frame.evaluate(()=>document.fonts.ready);
 await frame.locator('#menuButton').click();check('tablet index works in opaque-origin allow-scripts viewer',await frame.locator('#navigationDialog').isVisible());await frame.locator('#closeNavigation').click();
 await frame.locator('[data-deck-slot="current"]').focus();await host.keyboard.press('End');check('all sixty works remain reachable in sandbox',(await frame.locator('#workDeck').getAttribute('data-active'))==='bauhaus-05');
 await frame.locator('[data-zoom="bauhaus-05"]').click();check('new-poster enlargement works in sandbox',(await frame.locator('#artDialog').getAttribute('data-work'))==='bauhaus-05');await frame.locator('#closeDialog').click();
 check('archive makes zero external HTTP(S) requests',remote.length===0);check('archive and index produce zero page errors',errors.length===0);
 const report={landingVersion:'2.8.0',scope:'Studio Index and sixty unapproved landing studies',engine:'Playwright Chromium',assertionCount:checks.length,assertions:checks,viewports:dimensions,realTouchSwipe:true,opaqueOriginSandbox:true,remoteRequests:remote.length,pageErrors:errors,notVisualApproval:true};fs.writeFileSync(path.join(ROOT,'.test-artifacts','archive-report.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
