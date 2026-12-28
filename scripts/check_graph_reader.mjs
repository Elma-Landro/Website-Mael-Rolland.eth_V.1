// Test the publication and the unbuilt checkout against the same v115.
// From the repository root, run node scripts/check_graph_reader.mjs [public-directory].
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { Script } from 'node:vm';
import { createHash } from 'node:crypto';
globalThis.window = {};
await import('../graphe.citations.js');
await import('../graphe.lecture.js');
const { prepare, project, search, scene, select, ui, notes, picks } = window.GrapheLecture;
const read = path => readFileSync(path,'utf8');
const source = read('grc20-these-mael-rolland-v115.json');
assert.equal(createHash('sha256').update(source).digest('hex'),
  'eac0d62a7c0b0ced2672b20c83317335a1d0670dd9295e1dac53a88d1fd4de43');
const raw = JSON.parse(source);
const anchors = JSON.parse(read('narrative-anchors.json')).anchors;
const directory = process.argv[2];
const original = project(raw,anchors);
const packed = directory
  ? JSON.parse(read(join(directory,'graphe-index.js')).match(/^window\.grapheIndex = (.*);\s*$/s)[1])
  : JSON.parse(execFileSync('python3',['-B','-c',[
    'from scripts.build_vitrine import reading_index, GRAPH, ANCHORS',
    'import json',
    'print(json.dumps(reading_index(json.load(open(GRAPH)),json.load(open(ANCHORS)))))'
  ].join('\n')], {maxBuffer: 8*1024*1024}));
const model = prepare(packed);
const full = prepare(original);
assert.deepEqual(packed.links,original.links);
assert.deepEqual(packed.anchors,original.anchors);
assert.equal(model.nodes.length,2293);
assert.equal(packed.links.length,20210);
assert.equal(model.anchors.size,120);
assert.equal(model.nodes.filter(n => n.types.length>1).length,275);
assert.equal(model.nodes.filter(n => n.page).length,99);
assert.equal(model.nodes.filter(n => n.kind === 'SourceQuote').length,245);
let located = 0;
for (const a of anchors) {
  const match = select(model,new URLSearchParams({anchor:a.id}));
  assert.equal(match.node.id,a.primaryEntityId);
  assert.equal(match.source.id,a.sourceQuoteId);
  if (match.source.page) located++;
}
assert.equal(located,52);
assert.ok(select(model,new URLSearchParams({node:'unknown'})).missing);
assert.ok(select(model,new URLSearchParams({anchor:'missing'})).missing);
const first = select(model,new URLSearchParams()).node;
assert.equal(scene(first,true).lines.length,6);
assert.equal(scene(first,false).lines.length,6);
assert.equal(search(model,'monetisation')[0].key,'de6da7fa');
assert.equal(search(model,'CVE-2018-17144')[0].key,'db9a125c');
assert.equal(search(model,'THE DAO')[0].key,'ed7b68ee');
assert.deepEqual(search(model,'<no-result-000000>'),[]);
for (const key of Object.keys(notes)) assert.ok(model.byKey.has(key));
for (const [key,expected] of Object.entries(picks)) {
  const shown = scene(model.byKey.get(key),false).points.map(p=>p.n.key);
  for (const id of expected) assert.ok(shown.includes(id),key+' → '+id);
}
const render = ui(model,false);
assert.match(ui(model,true).tabs(first),/lang=en/);
assert.match(render.detail(model.byKey.get('2cc2e872')),/signale la faille/);
for (const e of model.byKey.get('2cc2e872').edges.filter(e=>e.other.key === 'db9a125c')) assert.ok(e.pending);
const buckets = {};
let flagged = 0;
for (const [i,n] of model.nodes.entries()) {
  const f = full.nodes[i];
  for (const k of ['id','types','name','desc','page']) assert.deepEqual(n[k],f[k],n.id+' '+k);
  assert.equal(select(model,new URLSearchParams({node:n.id})).node,n);
  if (n.kind === 'SourceQuote' && !n.page) {
    assert.equal(packed.nodes[i][3],'');
    assert.match(packed.nodes[i][2],/^Repère à vérifier/);
    assert.doesNotMatch(render.detail(n),/blockquote|#page=/);
  }
  if (n.kind === 'Person' || /^Entretien n°/.test(n.name)) assert.equal(packed.nodes[i][3],'');
  const body = render.detail(n), rows = render.relations(n);
  assert.match(body,/id="name"/);
  assert.equal((rows.match(/data-node=/g)||[]).length,n.edges.length);
  for (const e of n.edges.filter(e=>e.out)) {
    buckets[e.group] = (buckets[e.group]||0)+1;
    if (e.pending) flagged++;
  }
  for (const small of [true,false]) {
    const view = scene(n,small);
    assert.equal(view.points.length,view.lines.length+1);
    assert.equal(new Set(view.points.map(p=>p.n.id)).size,view.points.length);
    for (const {from,to} of view.lines) {
      assert.ok(from.n.edges.some(e=>!e.pending && e.other===to.n));
    }
    const html = render.drawing(view);
    assert.equal((html.match(/data-node=/g)||[]).length,view.lines.length);
    assert.doesNotMatch(html,/undefined|NaN/);
    // Conservative box sizes for the smallest mobile and desktop diagrams.
    const minHeight = small ? 362 : 350;
    const boxes = view.points.map(p => {
      const centre = p.style==='core', hub=p.style.includes('hub');
      const width = small ? centre ? 70 : hub ? 60 : 43 : centre ? 31 : 27;
      const height = small ? hub ? 51 : 66 : hub ? 98 : 90;
      return {x:p.x,y:p.y*minHeight/100,w:width,h:height};
    });
    for (const [i,a] of boxes.entries()) for (const b of boxes.slice(i+1)) {
      assert.ok(Math.abs(a.x-b.x)*2 >= a.w+b.w || Math.abs(a.y-b.y)*2 >= a.h+b.h,n.id);
    }
  }
}
assert.equal(flagged,41);
const page = read(join(directory||'.','graphe.html'));
if (directory) assert.match(page, /src="graphe-index\.js"/);
assert.equal((page.match(/id="drawing"/g)||[]).length,1);
const editor = read(join(directory||'.','graphe-atelier.html'));
for (const [,code] of editor.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Script(code);
assert.match(editor,/option value="monetisation"/);
assert.match(editor,/name === 'monetisation'\) return applyMonetisationLayout/);
assert.match(editor,/function resetExploration/);
console.log(model.nodes.length,'entries in both geometries,',packed.links.length,'links,',flagged,'labels under review,',located,'of',anchors.length,'located markers.',buckets);
