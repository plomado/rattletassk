// Count actual JSON lines as transmitted, including their LF delimiters.
const fs = require('node:fs');
const path = require('node:path');
const enc = require('js-tiktoken').getEncoding('o200k_base');
const count = s => enc.encode(s, [], []).length;
const src = JSON.parse(fs.readFileSync(path.join(process.argv[2],'native.json')));
const base = JSON.parse(fs.readFileSync(process.argv[3]));
function measure(packet) {
  const rows = packet.turns.map(x => [x.op,count(x.command),count(x.response)]);
  function sum(rows) {
    const command = rows.reduce((a,r) => a + r[1],0);
    const reply = rows.reduce((a,r) => a + r[2],0);
    return {calls:rows.length,command,reply,total:command+reply};
  }
  return {
    bytes:packet.bytes,expandedBytes:packet.expandedBytes,
    writes:sum(rows.filter(([op]) => !['list','detail'].includes(op))),
    chronology:sum(rows.filter(([op]) => op==='list')),
    history:sum(rows.filter(([op]) => op==='detail')),
    total:sum(rows)
  };
}
console.log(JSON.stringify({
  encoding:base.encoding, fixture:base.fixture, binary:src.sha256,
  v1:measure(src.v1),compact:measure(src.compact),
  standard:base.rattletassk.writes,backlog:base.backlog.writes,
},null,2));
