// Run on generated public pages. No live navigation or external resource fetches.
const {chromium}=require('playwright-core');
const path=require('path');
const {pathToFileURL}=require('url');
const {readFileSync}=require('fs');
const {JSDOM}=require('jsdom');
const {virtual}=require('@guidepup/virtual-screen-reader');
const root=path.resolve(process.argv[2]);
const slugs=['','commands','agents','sessions','review','handoff','benchmarks'];
const source=slug=>path.join(root,slug,'index.html');
(async()=>{
 let errors=0, smallest=Infinity, links=0;
 const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--force-renderer-accessibility']});
 for(const [width,scale] of [[320,1],[1280,2],[640,2],[320,2]]){
  const page=await browser.newPage({viewport:{width,height:720}});
  for(const slug of slugs){
   await page.goto(pathToFileURL(source(slug)).href);
   const [w,clips,low,min]=await page.evaluate(scale=>{
    const all=[...document.querySelectorAll('body *:not(script,style,svg)')];
    const sizes=all.map(x=>parseFloat(getComputedStyle(x).fontSize));
    if(scale>1)all.forEach((x,i)=>x.style.setProperty('font-size',sizes[i]*scale+'px','important'));
    const clips=all.filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2&&(e.tagName==='PRE'||getComputedStyle(e).overflowX!='auto')).map(x=>x.tagName);
    function L(color){
     const [r,g,b]=color.match(/[0-9]+/g).slice(0,3).map(k=>k/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4);
     return 0.2126*r+0.7152*g+0.0722*b;
    }
    let low=[],min=100;
    for(const el of all){
     if(!el.getClientRects().length||![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
     const s=getComputedStyle(el);
     let p=el;
     while(p&&getComputedStyle(p).backgroundColor==='rgba(0, 0, 0, 0)')p=p.parentElement;
     const a=L(s.color),b=L(p?getComputedStyle(p).backgroundColor:'rgb(255,255,255)');
     const ratio=(Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);
     const limit=parseFloat(s.fontSize)>=(Number(s.fontWeight)>=700?18.667:24)?3:4.5;
     min=Math.min(min,ratio);
     if(ratio<limit)low.push(el.tagName+' '+s.color+' '+ratio.toFixed(2));
    }
    return [document.documentElement.scrollWidth,clips.slice(0,3),low.slice(0,3),min];
   },scale);
   smallest=Math.min(smallest,min);
   if(w>width+1||clips.length||low.length){errors++;console.log(width,scale,slug,w,clips,low);}
   if(width===320&&scale===1){
    const ax=await page.context().newCDPSession(page);
    const tree=(await ax.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored);
    const names=tree.filter(n=>n.role.value==='link').map(n=>n.name.value);
    if(!names.length||names.some(n=>!n.trim())||!tree.some(n=>n.role.value==='main')){errors++;console.log('AX',slug,names.length,tree.filter(n=>n.role.value==='link'&&!n.name.value).length,tree.map(n=>n.role.value).slice(0,9));}
    links+=names.filter(n=>n.trim()).length;
    await ax.detach();
    const skip=page.locator('a[href="#content"]');
    if(await skip.count()){
     await page.keyboard.press('Tab');
     if(!await skip.evaluate(e=>e===document.activeElement))throw Error('skip link is not first');
     await page.keyboard.press('Enter');
     await page.waitForFunction(()=>document.activeElement===document.querySelector('main'),null,{timeout:1500});
    }else errors++;
   }
  }
  await page.close();
 }
 console.log(browser.version(), '28 layouts, issues',errors,'minimum contrast',smallest.toFixed(2),'named links',links);
 const page=await browser.newPage();
 await page.goto(pathToFileURL(path.join(root,'operations.svg')).href);
 await page.evaluate(()=>document.documentElement.style.filter='grayscale(1)');
 await page.screenshot({path:'screen.png'});
 await page.pdf({path:'print.pdf',landscape:true,printBackground:true});
 await browser.close();
 for(const slug of ['','commands','sessions','benchmarks']){
  const dom=new JSDOM(readFileSync(source(slug),'utf8'));
  global.window=dom.window;
  for(const k of ['document','Element','HTMLElement','Node','NodeFilter','MutationObserver','getComputedStyle'])global[k]=window[k];
  await virtual.start({container:document.body});
  for(let i=0;i<4000&&await virtual.lastSpokenPhrase()!=='end of document';i++)await virtual.next();
  const speech=await virtual.spokenPhraseLog();
  await virtual.stop();
  console.log(slug||'home',speech.length,speech.filter(x=>/fix a refused command|text limit|3,?236.56|54,?884.88/i.test(x)).slice(0,7));
  if(speech.at(-1)!=='end of document')throw Error('speech truncated');
  const spoken=speech.join(' ');
  const required={
   '':[/fix a refused command/i,/text limit/i,/recover a missing receipt/i],
   commands:[/text limit/i,/65,536/,/Only the current owner/i],
   sessions:[/festival\.repeat/,/Unexpected receipt/],
   benchmarks:[/Rattletassk ms/i,/Backlog\.md ms/i,/total.*993.*3236\.56.*54884\.88/is]
  };
  for(const pattern of required[slug])if(!pattern.test(spoken)){console.error('missing speech',slug,pattern);errors++;}

  dom.window.close();
 }
 if(errors)process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1)});
