// Count literal shell commands and returned text. No model or token billing API.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const enc = require('js-tiktoken').getEncoding('o200k_base');
const count = s => enc.encode(s, [], []).length;
const sum = a => a.reduce((x, y) => x + y, 0);
const read = name => JSON.parse(fs.readFileSync(path.join(process.argv[2], name + '.json'), 'utf8'));
const source = read('source');
const rt = read('rattletassk');
const backlog = read('backlog');
const lines = text => text.trimEnd().split('\n').map(x => JSON.parse(x));
const size = s => ({bytes: Buffer.byteLength(s), tokens: count(s)});

// In-memory size experiment only. Keep explicit links and all original ID bytes.
// Always expand back to the original v1 representation before checking identity.
function transform(text, fields, back) {
  return lines(text).map(row => {
    for (const key of fields) {
      const id = row[key];
      if (!id || id === 'root') continue;
      const raw = Buffer.from(id, back ? 'base64url' : 'hex');
      assert.equal(raw.length, key === 'task' ? 16 : 32);
      row[key] = raw.toString(back ? 'hex' : 'base64url');
    }
    return JSON.stringify(row) + '\n';
  }).join('');
}

function formats(text) {
  const result = {v1:size(text)};
  for (const [name, fields] of Object.entries({
    eventIds:['id','prev'], allIds:['id','prev','task']
  })) {
    const packed = transform(text, fields, false);
    assert.equal(transform(packed, fields, true), text);
    result[name] = size(packed);
  }
  return result;
}

function turnTotals(calls) {
  const command = sum(calls.map(x => x.command));
  const stdout = sum(calls.map(x => x.out));
  const stderr = sum(calls.map(x => x.err));
  return {calls:calls.length, command, stdout, stderr, total:command + stdout + stderr};
}

function measure(packet, isRT) {
  const calls = packet.calls.map(x => ({
    op:x.op, n:x.n, command:count(x.command), out:count(x.out), err:count(x.err)
  }));
  const writes = calls.filter(x => !['list','detail'].includes(x.op));
  const byOperation = {};
  for (const op of new Set(calls.map(x => x.op))) {
    byOperation[op] = turnTotals(calls.filter(x => x.op === op));
  }
  assert.equal(writes.length, 974);
  const filtered = count(packet.filtered);
  const openDetails = sum(packet.open_files.map(count));
  const raw = sum(packet.raw.map(count));
  const result = {
    raw, queue:count(packet.queue), filtered, openDetails,
    all:turnTotals(calls), writes:turnTotals(writes), byOperation,
    example:turnTotals(writes.filter(x => x.n === source.activetest))
  };
  if (isRT) {
    result.sessionLabels = turnTotals(read('session').map(x => ({
      command:count(x.command), out:count(x.out), err:count(x.err)
    })));
    assert.equal(result.sessionLabels.calls, writes.length);
    result.story = count(packet.story);
    result.storage = formats(packet.raw[0]);
    assert.equal(result.storage.v1.tokens, raw);
    const head = JSON.parse(packet.calls.at(-1).out).head;
    assert(packet.verified.includes(head));
    assert.equal(packet.filtered.trimEnd().split('\n').length, 3);
    result.handoff = count('head ' + head + '\n' + packet.filtered);
    // Hypothetical adapter. Forward the complete coaching object, including
    // the exact guarded head, and keep the new task ID on create.
    result.withoutEcho = sum(packet.calls.map(x => {
      if (x.op === 'list' || x.op === 'detail') return 0;
      const receipt = JSON.parse(x.out);
      const coaching = JSON.parse(x.err);
      assert.equal(coaching.code, 'accepted');
      assert.equal(coaching.head, receipt.id);
      return count(x.err) + (x.op === 'create' ? count('task ' + receipt.task + '\n') : 0);
    }));
  } else {
    result.handoff = filtered + openDetails;
    result.rawWithDoc = raw + count(packet.doc);
    result.openViews = sum(packet.open_views.map(count));
  }
  return result;
}

const events = lines(source.raw);
assert.equal(events.length, 999);
assert.equal(source.tasks.length, 317);
assert.equal(events.filter(x => !x.task).length, 23);
const report = {
  encoding:'o200k_base', fixture:source.hash, example:source.activetest,
  original:{events:events.length, story:count(source.story), storage:formats(source.raw)},
  rattletassk:measure(rt,true), backlog:measure(backlog,false)
};
console.log(JSON.stringify(report,null,2));
