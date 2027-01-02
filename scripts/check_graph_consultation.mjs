// Test the actual generated consultation asset and the inherited V2 geometry.
// The graph is public output (not a claim that the source repo is private).
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { Script } from 'node:vm';
import { performance } from 'node:perf_hooks';
const dir = process.argv[2];
if (!dir) throw Error('usage: node scripts/check_graph_consultation.mjs BUILT_DIRECTORY');
const read = p => readFileSync(join(dir,p),'utf8');
globalThis.window = {};
const start = performance.now();
new Script(read('graphe.lecture.js'),{filename:'packaged-graphe.lecture.js'}).runInThisContext();
const {prepare, search, scene, select, ui, notes, picks} = window.GrapheLecture;
const packed = JSON.parse(read('graphe-index.js').match(/^window\.grapheIndex = (.*);\s*$/s)[1]);
const model = prepare(packed);
const initMS = performance.now() - start;
assert.equal(model.nodes.length,657);
assert.equal(packed.links.length,2775);
assert.equal(model.anchors.size,23);
assert.equal(model.nodes.filter(n=>n.kind==='SourceQuote').length,120);
assert.equal(packed.reviewOmitted,42);
assert.equal(packed.supplementOmitted,511);
assert.equal(packed.policyOmitted,1518);
assert.equal(packed.collapsedRelations,29);
assert.equal(packed.projectionFormat,'consultation-projection-v2');
const first = select(model,new URLSearchParams()).node;
const routes=['923f4b0f','6baa8059','de6da7fa','a444085b','a078b1b2'];
const expectedOpening={'923f4b0f':[6,0], '6baa8059':[3,1], de6da7fa:[1,4], a444085b:[3,3], a078b1b2:[5,0]};
let openingLines=0,openingShortcuts=0;
for (const key of routes) {
  const n = model.byKey.get(key);
  assert.ok(n,key);
  for(const mobile of [false,true]){
    const view=scene(n,mobile);
    assert.ok(view.lines.every(l=>l.reviewed),key);
    assert.ok(view.points.filter(p=>p.shortcut).every(p=>!view.lines.some(l=>l.to===p||l.from===p)),key);
    if(!mobile){
      const shortcuts=view.points.filter(p=>p.shortcut).length;
      assert.deepEqual([view.lines.length,shortcuts],expectedOpening[key],key);
      openingLines+=view.lines.length;openingShortcuts+=shortcuts;
      if(shortcuts){
        assert.match(ui(model,false).detail(n),/raccourcis de lecture sans relation affirmée/);
        assert.match(ui(model,true).drawing(view),/reading shortcut, no claimed relation/);
      }
    }
  }
  assert.match(ui(model,false).detail(n),/Thèse · p\. \d+/);
  assert.match(ui(model,true).detail(n),/Thesis · p\. \d+/);
}
assert.equal(openingLines,18);
assert.equal(openingShortcuts,8);
assert.ok(scene(first,true).lines.length>=2);
assert.ok(scene(first,false).lines.length>=2);
assert.equal(search(model,'monetisation')[0].key,'de6da7fa');
assert.equal(search(model,'CVE-2018-17144')[0].key,'db9a125c');
assert.equal(search(model,'THE DAO')[0].key,'ed7b68ee');
assert.deepEqual(search(model,'<no-result-000000>'),[]);
assert.equal(search(model,'Awemany')[0].name,'Awemany');
assert.equal(search(model,'Ostrom 1990')[0].name,'Ostrom 1990');
assert.equal(packed.reviewedLinks.length,338);
const awemany=search(model,'Awemany')[0];
assert.match(ui(model,false).detail(awemany),/Contexte dans le PDF · p\. 224/);
assert.match(ui(model,false).relations(awemany),/Relation relue dans le contexte historique/);
assert.doesNotMatch(ui(model,false).relations(awemany),/créé|caused crisis/);
const ref=search(model,'Ostrom 1990')[0];
assert.equal(ref.edges.length,0);
assert.match(ui(model,false).detail(ref),/ni édition ni attribution vérifiées/);
assert.match(ui(model,false).catalogue(),/Mentions auteur–année/);
assert.match(ui(model,false).detail(model.byKey.get('db9a125c')),/Suivre le processus et les acteurs/);
assert.ok(select(model,new URLSearchParams({node:'unknown'})).missing);
assert.ok(select(model,new URLSearchParams({anchor:'missing'})).missing);
for (const [id,marker] of model.anchors) {
  const selected = select(model,new URLSearchParams({anchor:id}));
  assert.equal(selected.node,marker.node);
  assert.equal(selected.source,marker.source);
  assert.ok(marker.source.page);
}
for (const key of Object.keys(notes)) assert.ok(model.byKey.has(key));
const render = ui(model,false);
assert.match(ui(model,true).tabs(first),/lang=en/);
const missingPicks=[];
for (const [key,expected] of Object.entries(picks)) {
  const shown=scene(model.byKey.get(key),false).points.map(p=>p.n.key);
  for(const nodeKey of expected) if(!shown.includes(nodeKey)) missingPicks.push([key,nodeKey]);
}
const buckets={};
const startedRendering=performance.now();
for (const n of model.nodes) {
  assert.equal(select(model,new URLSearchParams({node:n.id})).node,n);
  const body = render.detail(n), rows=render.relations(n);
  assert.match(body,/id="name"/);
  assert.equal((rows.match(/data-node=/g)||[]).length,n.edges.length);
  assert.doesNotMatch(body,/blockquote/);
  if (n.kind==='SourceQuote') {
    assert.match(body,/Aucune transcription/);
    assert.ok(body.includes('assets/pdf/ROLLAND_Mael_These_Complete.pdf#page='+ (n.page+1)));
  }
  assert.ok(!['PrimarySource','Corpus'].includes(n.kind));
  if(n.kind==='Person') assert.ok(n.edges.every(e=>e.pages));
  if(n.kind==='Reference') assert.equal(n.edges.length,0);
  for (const e of n.edges.filter(e=>e.out)) buckets[e.group]=(buckets[e.group]||0)+1;
  for (const href of (body+rows).matchAll(/href="([^"]+)"/g)) {
    const url=new URL(href[1].replace(/&amp;/g,'&'),'https://preview.invalid/');
    if(url.pathname.startsWith('/')) assert.ok(existsSync(join(dir,url.pathname.slice(1))),url.pathname);
    if(url.searchParams.has('node')) assert.ok(model.byId.has(url.searchParams.get('node')));
  }
  for (const small of [true,false]) {
    const view=scene(n,small);
    assert.equal(view.points.length,view.lines.length+1+view.points.filter(p=>p.shortcut).length);
    assert.equal(new Set(view.points.map(p=>p.n.id)).size,view.points.length,n.id);
    for(const {from,to} of view.lines) assert.ok(from.n.edges.some(e=>e.other===to.n));
    const html=render.drawing(view);
    assert.equal((html.match(/data-node=/g)||[]).length,view.points.length-1);
    assert.doesNotMatch(html,/undefined|NaN/);
    const minHeight=small?362:350;
    const boxes=view.points.map(p=>{
      const centre=p.style==='core',hub=p.style.includes('hub');
      const width=small?centre?70:hub?60:43:centre?31:27;
      const height=small?hub?51:66:hub?98:90;
      return {x:p.x,y:p.y*minHeight/100,w:width,h:height};
    });
    for(const [i,a] of boxes.entries()) for(const b of boxes.slice(i+1))
      assert.ok(Math.abs(a.x-b.x)*2>=a.w+b.w || Math.abs(a.y-b.y)*2>=a.h+b.h,n.id);
  }
}
const page = read('graphe.html');
assert.equal((page.match(/id="drawing"/g)||[]).length,1);
assert.match(page,/src="graphe-index\.js"/);
assert.doesNotMatch(read('graphe.lecture.js'), /grc20-these-mael-rolland-v\d+\.json|narrative-anchors\.json/);
const owner=existsSync(join(dir,'graphe-atelier.html'));
if (owner) {
  assert.match(page,/id="advanced" href="graphe-atelier.html"/);
  const atelier=read('graphe-atelier.html');
  for (const [,code] of atelier.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Script(code);
  assert.match(atelier,/option value="monetisation"/);
  assert.match(atelier,/function resetExploration/);
} else {
  assert.doesNotMatch(page,/href="graphe-atelier.html"/);
}
console.log('Verified',model.nodes.length,'entries in 2 geometries,',packed.links.length,'links,',model.anchors.size,'markers; routes all pass; missing editorial pick pairs:',JSON.stringify(missingPicks));
console.log('Node parse/prepare',Math.round(initMS),'ms; render-all',Math.round(performance.now()-startedRendering),'ms; link buckets',buckets,'index bytes',Buffer.byteLength(read('graphe-index.js')));
