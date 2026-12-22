const { chromium }=require('playwright-core'),fs=require('fs'),assert=require('node:assert/strict')
const url=require('url').pathToFileURL(require('path').resolve(__dirname,'index.html')).href
;(async()=>{
const b=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',args:['--no-sandbox']})
try{
 const p=await b.newPage(),error=[],requests=[]
 p.on('pageerror',e=>error.push(String(e)));p.on('request',q=>{if(q.url().startsWith('http'))requests.push(q.url())})
 p.setDefaultTimeout(4000)
 await p.goto(url);console.log(b.version())
 const count=()=>p.locator('article').count()
 const click=s=>p.locator(s).first().click()
 const close=async()=>{await p.keyboard.press('Escape');await p.waitForSelector('dialog',{state:'hidden'})}
 for(const width of [1440,1024,768,390,320]){
   await p.setViewportSize({width,height:900})
   const m=await p.evaluate(()=>[document.body.scrollWidth,document.querySelector('header').offsetHeight,[...document.querySelectorAll('.art strong')].filter(s=>s.offsetHeight>s.parentElement.offsetHeight+1).map(x=>x.textContent)])
   console.log(width,await count(),m)
   if(width===1440||width===390)await p.screenshot({path:'preview'+width+'.jpg',type:'jpeg',quality:80})
   assert.deepEqual(m[2],[]);assert.equal(m[0],width);assert.equal(await count(),100)
 }
 await p.setViewportSize({width:390,height:844})
 for(let i=0;i<4;i++){
  await click('[data-day="'+i+'"]');assert.equal(await count(),i===2?26:25)
 }
 await click('#reset')
 for(let i=1;i<=10;i++){await p.selectOption('#series',{index:i});assert.equal(await count(),10)}
 await click('#reset')
 for(let i=1;i<=5;i++){await p.selectOption('#venue',{index:i});assert.equal(await count(),20)}
 await click('#reset')
 await p.fill('#query','  LiGhThOuSe  ');assert.equal(await count(),1)
 await click('[data-day="2"]');assert.equal(await count(),1)
 assert.equal(await p.locator('article a').first().getAttribute('href'),'#show-1-1')
 await click('article a');await p.waitForSelector('dialog[open]')
 assert.match(await p.locator('.ticket').first().innerText(),/Sat 15.*10:15 pm/)
 await close()
 await p.fill('#query','<b>none</b>');assert.equal(await count(),0);await click('#reset')
 await click('.feature');await p.waitForSelector('dialog[open]');console.log(await p.innerText('#body'))
 assert.match(await p.locator('.ticket').first().innerText(),/Fri 14[\s\S]*Sold out/)
 assert.equal(await p.locator('.save').count(),1);await click('[data-save="1-1"]');await close()
 await p.reload();assert.equal(await p.innerText('#saved span'),'1')
 await click('#saved');assert.equal(await count(),1);await click('article a');await p.waitForSelector('dialog[open]')
 assert.match(await p.locator('.ticket').first().innerText(),/Sat 15/);await click('.save');await close();assert.equal(await count(),0)
 await click('#back')
 for(let id of [2,29]){await click('a[href="#show-'+id+'-0"]');await p.waitForSelector('dialog[open]');await close()}
 const pair=await p.evaluate(()=>all.filter(x=>x.s[0]==0&&x.s[1]===600&&x.s[3]=='Open').slice(0,2).map(a=>a.id));console.log(pair)
 for(let id of pair){await click('a[href="#show-'+id+'"]');await p.waitForSelector('dialog[open]');await click('.save');await close()}
 await click('#saved');assert.equal(await count(),2);console.log(await p.locator('#message').innerText());assert.equal(await p.locator('.warning').count(),1)
 await p.pdf({path:'plan.pdf'});await click('#back')
 await click('a[href="#visit"]');await p.waitForSelector('dialog[open]');assert.equal(await p.locator('dialog li').count(),5);await close()
 await p.evaluate(()=>localStorage.setItem('afterlight.2027.plan','not json'));await p.reload();assert.equal(await count(),100);assert.equal(await p.locator('.warning').count(),1)
 const bad=await p.evaluate(()=>{
 let errors=[]
 for(const a of all){history.replaceState(null,'','#show-'+a.id);detail()
 if(document.querySelector('#dialogtitle').textContent!=a.f.title||!document.querySelector('#body').innerText.includes(a.f.plot)||!document.querySelector('.ticket').innerText.includes(tag(a.s)))errors.push(a.id)}
 return errors})
 // A negative control. A film-wide availability flag leaves the Friday test green.
 const broken=await b.newPage()
 const source=fs.readFileSync(require('url').fileURLToPath(url),'utf8')
 const mutant=source.replace("s[3]=='Sold out'?'<span","f.slots[0][3]=='Sold out'?'<span")
 assert.notEqual(source,mutant)
 await broken.setContent(mutant)
 await broken.evaluate(()=>{location.hash='show-1-0';detail()})
 assert.match(await broken.locator('.ticket').first().innerText(),/Sold out/)
 assert.equal(await broken.locator('.save').count(),0)
 console.log('The bad copy still marked Friday full and lost the Saturday action.')
 await broken.close()
 assert.deepEqual(bad,[]);console.log('All 101 detail routes matched.');assert.deepEqual(requests,[]);assert.deepEqual(error,[]);console.log('PASS')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
