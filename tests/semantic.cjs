// Run on a generated manual with Playwright and axe-core. No external requests.
const { chromium } = require('playwright-core');
const { resolve } = require('path');
const { pathToFileURL } = require('url');
const assert = require('node:assert/strict');
(async () => {
 const site = resolve(process.argv[2]);
 const browser = await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--force-renderer-accessibility']});
 const page = await browser.newPage();
 await page.route(/^https?:/,route=>route.abort());
 const cdp = await page.context().newCDPSession(page);
 let violations=0;
 for(const width of [1280,320]) for(const slug of ['','commands','agents','sessions','review','handoff','benchmarks']){
  await page.setViewportSize({width,height:720});
  await page.goto(pathToFileURL(resolve(site,slug,'index.html')).href);
  await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
  const report=await page.evaluate(async()=>{
   const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
   return [r.passes.length,r.incomplete.map(x=>x.id),r.violations.map(v=>[v.id,v.nodes.length,v.nodes[0].target])];
  });
  violations+=report[2].length;

  const nodes=(await cdp.send('Accessibility.getFullAXTree')).nodes.filter(n=>!n.ignored);
  const role=r=>nodes.filter(n=>n.role.value===r);
  const names=r=>role(r).map(n=>n.name.value);
  const levels=role('heading').map(n=>n.properties.find(p=>p.name==='level').value.value);
  console.log(width,slug||'home',JSON.stringify(report),levels.join(','),names('navigation'));
  assert.equal(role('main').length,1);
  assert.deepEqual(names('navigation'),['Manual']);
  assert.equal(await page.locator('nav a[aria-current=page]').count(),1);
  assert.ok(names('link').every(n=>n.trim()));
  assert.equal(levels.filter(n=>n===1).length,1);
  assert.equal(levels[0],1);
  assert.ok(levels.every((n,i)=>i===0||n<=levels[i-1]+1));
  const current=page.locator('nav a[aria-current=page]');
  const expected={'':'Start here',commands:'CLI reference',agents:'Agent workflow',sessions:'Sessions',review:'Adversarial review',handoff:'Afterlight',benchmarks:'Benchmarks'};
  assert.equal(await current.innerText(),expected[slug]);
  assert.ok(names('link').includes(expected[slug]));
  assert.equal(await page.locator('pre').evaluateAll(elements=>elements.filter(e=>e.scrollWidth>e.clientWidth+1).length),0);
  if(slug==='sessions'){
   const example=await page.locator('pre').first().textContent();
   const source=require('fs').readFileSync(resolve(__dirname,'../docs/session.md'),'utf8');
   assert.equal(example,source.split('```jsonl\n')[1].split('```')[0]);
   assert.equal(await page.locator('pre').nth(1).textContent(),source.split('```python\n')[1].split('```')[0]);
   assert.equal(await page.locator('#__codelineno-0-2').count(),1);
   const frames=example.trim().split('\n').map(line=>JSON.parse(line));
   assert.deepEqual(frames[1].slice(0,5),['write','lead','H1','festival.repeat','create']);
   assert.equal(frames.length,7);
   assert.match(await page.locator('pre').nth(1).textContent(),/def decode\(reply, ack\)/);
  }
  if(slug==='benchmarks'){

   assert.deepEqual(names('columnheader').slice(0,4),['Operation','Calls','Rattletassk ms','Backlog.md ms']);
   const map=new Map(nodes.map(n=>[n.nodeId,n]));
   const totals=role('row').map(row=>row.childIds.map(id=>map.get(id).name.value)).find(cells=>cells[0]==='total');
   assert.deepEqual(totals.slice(0,4),['total','993','3236.56','54884.88']);
   const table=page.locator('table').first();
   for(let i=0;i<60 && !await table.evaluate(t=>document.activeElement===t);i++)await page.keyboard.press('Tab');
   assert.ok(await table.evaluate(t=>document.activeElement===t));
   if(await table.evaluate(t=>t.scrollWidth>t.clientWidth)){
    await page.keyboard.press('ArrowRight');
    await page.waitForFunction(()=>document.querySelector('table').scrollLeft>0,null,{timeout:2000});
   }
   // A keyboard user must reach the last column and be able to leave and return.
   for(let i=0;i<60;i++){
    if(await table.evaluate(t=>t.scrollLeft+t.clientWidth>=t.scrollWidth-1))break;
    await page.keyboard.press('ArrowRight');
    await page.waitForTimeout(60);
   }
   assert.ok(await table.evaluate(t=>t.scrollLeft+t.clientWidth>=t.scrollWidth-1));
   await page.keyboard.press('Tab');
   assert.ok(await page.evaluate(()=>document.activeElement.tagName==='A'));
   await page.keyboard.press('Shift+Tab');
   assert.ok(await table.evaluate(t=>document.activeElement===t && t.matches(':focus-visible') &&
      getComputedStyle(t).outlineStyle!=='none' && parseFloat(getComputedStyle(t).outlineWidth)>=2));
   assert.ok(names('image').includes('Elapsed time by operation'));
  }
 }
 // Serve only the generated pages for a keyboard round trip, offline.
 await page.route('https://manual.invalid/**',route=>{
  const key=new URL(route.request().url()).pathname;
  if(key==='/manual.css')return route.fulfill({path:resolve(site,'manual.css')});
  if(key==='/'||key==='/commands/')return route.fulfill({path:resolve(site,'.'+key,'index.html')});
  return route.abort();
 });
 await page.goto('https://manual.invalid/');
 async function follow(name,slug){
  const link=page.getByRole('navigation').getByRole('link',{name,exact:true});
  for(let i=0;i<25&&!await link.evaluate(e=>document.activeElement===e);i++)await page.keyboard.press('Tab');
  assert.ok(await link.evaluate(e=>document.activeElement===e));
  await Promise.all([page.waitForURL('https://manual.invalid/'+slug,{timeout:3000}),page.keyboard.press('Enter')]);
  assert.equal(await page.locator('nav a[aria-current=page]').innerText(),name);
 }
 await follow('CLI reference','commands/');
 await follow('Start here','');
 await browser.close();
 assert.equal(violations,0);
})().catch(e=>{console.error(e);process.exit(1)});
