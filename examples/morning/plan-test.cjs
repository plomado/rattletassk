const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
const html = fs.readFileSync("index.html","utf8"), base = fs.readFileSync("baseline.html","utf8")
const source = h=>h.match(/<script>([\s\S]*?)<\/script>/)[1];
assert.equal(source(html).split('\n')[1],source(base).split('\n')[1])
assert.equal(html.match(/@media print.*/)[0],base.match(/@media print.*/)[0])
let storage
function load(h) {
 const elements={}, get=id=>elements[id]??={value:"",add(){},focus(){},scrollIntoView(){},addEventListener(){},querySelector:get,setAttribute(){},showModal(){this.open=true},close(){this.open=false}}
 let click
 const env=vm.createContext({location:{hash:''}, document:{getElementById:get,querySelector:get,addEventListener(t,f){if(t==='click')click=f}},window:{addEventListener(){}},localStorage:{getItem(){return storage},setItem(k,v){storage=v}},Option:function(){}})
 const run=s=>vm.runInContext(s,env)
 run(source(h))
 return {run,get,btn:(id,dataset={})=>click({target:{closest:t=>t==='button'?{id,dataset,classList:{contains(){return false}}}:null}})}
}
let {run,get,btn}=load(html)
assert.equal(get('grid').innerHTML,load(base).get('grid').innerHTML)
get('query').value='lighthouse';btn('',{day:'2'})
assert.match(get('grid').innerHTML,/href="#show-1-1"/)
assert.doesNotMatch(get('grid').innerHTML,/#show-1-0/)
run("location.hash='#show-1-0';detail()")
const dialog=get('body').innerHTML
assert.match(dialog,/Fri 14 · 8:00 pm.*Sold out.*Sat 15 · 10:15 pm · The Annex.*Ends 11:22 pm · Fort Worth time/)
assert.deepEqual(dialog.match(/data-save=".*?"/g),['data-save="1-1"'])
btn('',{save:'1-1'})
assert.equal(storage,'["1-1"]')
;({run,get,btn}=load(html))
btn('saved')
assert.match(get('grid').innerHTML,/Sat 15 · 10:15 pm · The Annex<br>Ends 11:22 pm · Fort Worth time/)
assert.match(get('message').innerHTML,/No ticket has been reserved/)
for(const name of ['Crowd Control','Lost Chord Club'])btn('',{save:run('all.find(x=>x.f.title==='+JSON.stringify(name)+').id')})
assert.equal(get('saved').querySelector('span').textContent,3)
assert.equal(get('message').innerHTML.match(/overlap on Thu 13/g).length,1)
assert.equal(get('grid').innerHTML.match(/Ends /g).length,3)
console.log('PASS program unchanged, Saturday filter, Friday link, save, simulated reload, reminder and three picks with one Thursday conflict')
const all=run('all');let count=0
for (const {id,f,s} of all){
 run('location.hash="#show-'+id+'";detail()')
 let finish=new Date((s[1]+f.duration)*60000).toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit',timeZone:'UTC'}).toLowerCase()
 assert(get('body').innerHTML.split('class="ticket"')[1].includes('Ends '+finish+' · Fort Worth time'))
 if(s[3]==='Open'){
  run('chosen=new Set(["'+id+'"]);draw()')
  assert(get('grid').innerHTML.includes('Ends '+finish+' · Fort Worth time'))
  count++
 }
}
console.log('PASS '+all.length+' detail and '+count+' open plan finish times checked against independent UTC minute formatting. Fixture and print CSS unchanged.')
