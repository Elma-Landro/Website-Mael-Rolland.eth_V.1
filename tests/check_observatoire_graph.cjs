const fs=require('fs'), vm=require('vm'), assert=require('assert'), path=require('path');
const dir=process.argv[2];
const graph=fs.readFileSync(path.join(dir,'graphe-observatoire-index.js'),'utf8');
const ui=fs.readFileSync(path.join(dir,'graphe-observatoire.lecture.js'),'utf8');

// Dependency-free DOM contract for the rendering and entry-path tests. The
// markup setters intentionally fail: no renderer may parse arbitrary HTML.
class Node {
 constructor(tag,ns=null,value=''){
  this.tagName=tag;this.namespaceURI=ns;this.valueText=value;this.children=[];
  this.attrs={};this.hidden=false;this.dataset={};
  this.style={setProperty:(name,value)=>{this.style[name]=String(value)}};
 }
 set innerHTML(_) {throw Error('Unsafe HTML assignment')}
 set outerHTML(_) {throw Error('Unsafe HTML assignment')}
 set textContent(value){this.valueText=String(value??'');this.children=[]}
 get textContent(){return this.valueText+this.children.map(n=>n.textContent).join('')}
 setAttribute(name,value){this.attrs[name]=String(value)}
 getAttribute(name){return this.attrs[name]??null}
 set href(value){this.setAttribute('href',value)}
 get href(){return this.getAttribute('href')}
 append(...items){
  for(const item of items){
   if(item instanceof Node && item.tagName==='#fragment')this.append(...item.children);
   else this.children.push(item instanceof Node?item:new Node('#text',null,String(item)));
  }
 }
 replaceChildren(...items){this.textContent='';this.append(...items)}
 all(){return [this,...this.children.flatMap(n=>n.all())]}
 querySelectorAll(selector){return this.all().filter(n=>n.tagName===selector)}
 querySelector(selector){return this.querySelectorAll(selector)[0]??null}
 contains(n){return this.all().includes(n)}
 focus(){}
 scrollIntoView(){}
}
function makeDocument(){
 const root=new Node('html'),nodes={};
 const html=fs.readFileSync(path.join(dir,'graphe-observatoire.html'),'utf8');
 assert(html.includes('graphe-observatoire-index.js')&&html.includes('graphe-observatoire.lecture.js'));
 for(const match of html.matchAll(/<([a-z0-9]+)\b[^>]*\bid="([^"]+)"[^>]*>/gi)){
  nodes[match[2]]=new Node(match[1]);nodes[match[2]].setAttribute('id',match[2]);
  if(/\bhidden\b/.test(match[0]))nodes[match[2]].hidden=true;
  root.append(nodes[match[2]]);
 }
 const h1=new Node('h1'),form=new Node('form');form.hidden=true;form.append(nodes.query,nodes.matches);nodes.query.form=form;
 root.append(h1,form);
 return {
  createElement:tag=>new Node(tag),
  createElementNS:(ns,tag)=>new Node(tag,ns),
  createDocumentFragment:()=>new Node('#fragment'),
  documentElement:root,
  getElementById:id=>nodes[id]??root.all().find(n=>n.getAttribute('id')===id)??null,
  querySelector:s=>root.querySelector(s),addEventListener(){},nodes
 };
}
const doc=makeDocument();
const env={URL,URLSearchParams,console};env.window=env;vm.createContext(env);
vm.runInContext(graph,env);vm.runInContext(ui,env);
const d=env.grapheObservatoireIndex,L=env.GrapheObservatoireLecture,m=L.prepare(d);let scenes=0;
assert.equal(d.version,'v117');assert.equal(d.supplementOmitted,92);
assert.equal(L.prepare({...d,supplementOmitted:563}).nodes.length,m.nodes.length,'counts describe separate projections');
assert.throws(()=>L.prepare({...d,supplementOmitted:-1}),/incompatible/);
assert.throws(()=>L.prepare({...d,version:'v115'}),/incompatible/);
assert.throws(()=>L.prepare({...d,nodes:[]}),/périmètre|incomplet/);
for(const n of m.nodes)for(const mobile of [false,true]){
 const scene=L.scene(n,mobile), seen=new Set;
 for(const p of scene.points){assert(Number.isFinite(p.x)&&Number.isFinite(p.y));assert(p.x>=0&&p.x<=100&&p.y>=0&&p.y<=100);assert(!seen.has(p.n.id));seen.add(p.n.id)}
 for(const l of scene.lines){assert(l.from.n.edges.some(e=>e.other.id===l.to.n.id));assert(seen.has(l.from.n.id)&&seen.has(l.to.n.id))}
 for(const en of [false,true]){
  const drawn=L.ui(m,en,doc).drawing(scene),svg=drawn.querySelector('svg');
  assert(!drawn.textContent.includes('undefined'));assert.equal(svg.getAttribute('viewBox'),'0 0 100 100');
  assert.equal(svg.namespaceURI,'http://www.w3.org/2000/svg');
  assert.equal(svg.querySelectorAll('path').length,scene.lines.length);
 }
 scenes++;
}
for(const [gid,r] of Object.entries(d.observatoireRouteEvents)){
 const n=L.select(m,new URLSearchParams('node='+gid)).node;
 assert(n.id===gid);assert(n.observatoire.event_id===r.event_id);
 for(const en of [true,false]){
  const detail=L.ui(m,en,doc).detail(n);
  assert(detail.querySelectorAll('a').some(a=>a.href==='observatoire-recherche.html#'+encodeURIComponent(r.event_id)));
  if(r.date)assert(detail.textContent.includes(r.date));if(r.date_end)assert(detail.textContent.includes(r.date_end));
  assert(detail.textContent.includes(en?'Catalogue event':'Événement du catalogue'));
  assert(!detail.textContent.includes('undefined'));
 }
}
for(const [gid,r] of Object.entries(d.candidate_node_map)){
 const n=L.select(m,new URLSearchParams('node='+gid)).node;
 for(const en of [true,false]){
  const detail=L.ui(m,en,doc).detail(n);
  assert(detail.textContent.includes(en?'Candidate node outside counts':'Nœud candidat hors comptage'));assert(!detail.querySelectorAll('a').some(a=>a.href.startsWith('observatoire-recherche.html#')));
 }
}
for(const [anchor,gid,source] of d.anchors){const s=L.select(m,new URLSearchParams('anchor='+anchor));assert(s.node.id===gid&&s.source.id===source)}
for(const [gid,r] of Object.entries(d.observatoireRouteEvents))assert(L.search(m,r.event_id).some(n=>n.id===gid));

// Inject harmless literal markup and invalid URL values into a copied dataset.
// The resulting DOM must preserve the text without creating any markup tags,
// unsafe links, or invalid PDF anchors.
const [gid,route]=Object.entries(d.observatoireRouteEvents).find(([id])=>m.byId.get(id).edges.some(e=>e.pages));
const synthetic=JSON.parse(JSON.stringify(d));
const marker='<mark data-marker="literal">literal test</mark>';
synthetic.nodes.find(n=>n[0]===gid)[2]=marker;
const invalid=['javascript:example','data:text/plain,test','https://','https://user@example.com','//example.org'];
synthetic.observatoireRouteEvents[gid].sources=[...invalid,'https://example.org/ref?q=1&x=2'];
synthetic.observatoireRouteEvents[gid].pages.push({leaf:'1" invalid=',label:marker});
const copy=L.prepare(synthetic),n=copy.byId.get(gid),render=L.ui(copy,false,doc);
for(const rendered of [render.detail(n),render.drawing(L.scene(n,false)),render.results([n]),render.catalogue()]){
 assert(rendered.textContent.includes(marker));
 assert.equal(rendered.querySelectorAll('mark').length,0);
 assert(!rendered.querySelectorAll('a').some(a=>invalid.includes(a.href)));
 assert(!rendered.querySelectorAll('a').some(a=>a.href.includes('invalid=')));
}
assert(render.detail(n).querySelectorAll('a').some(a=>a.href==='https://example.org/ref?q=1&x=2'));
const edge=n.edges.find(e=>e.pages);
assert(edge,'selected documentary node should have evidence-bearing relation');
edge.evidence=[...invalid,'https://example.org/evidence'];
const relations=render.relations(n);
assert(!relations.querySelectorAll('a').some(a=>invalid.includes(a.href)));
assert(relations.querySelectorAll('a').some(a=>a.href==='https://example.org/evidence'));

// Exercise the scripts exactly as the HTML loads them, rather than only
// testing exported helpers. A subsequent search uses the rendered controls.
async function boot(data,query=''){
 const document=makeDocument(),location={protocol:'https:',search:query,hash:'',reload(){}};
 const browser={URL,URLSearchParams,document,location,console:{error(){}},localStorage:{getItem(){return 'light'},setItem(){}},
  history:{state:null},matchMedia:()=>({matches:false,addEventListener(){}}),addEventListener(){}};
 browser.window=browser;vm.createContext(browser);
 if(data===d)vm.runInContext(graph,browser);
 else browser.grapheObservatoireIndex=data;
 vm.runInContext(ui,browser);
 await new Promise(resolve=>setImmediate(resolve));
 return document;
}
(async()=>{
 for(const data of [d,{...d,supplementOmitted:563}]){
  const doc=await boot(data,'?node='+gid+'&lang=en');
  assert.equal(doc.nodes.loading.hidden,true,'entry-path loader should finish');
  assert.equal(doc.nodes.explore.hidden,false,'graph should become visible');
  assert(doc.nodes.detail.textContent.includes('Catalogue event '+route.event_id));
  assert(doc.nodes.drawing.querySelector('svg'));
  doc.nodes.query.value=route.event_id;doc.nodes.query.oninput();
  assert(doc.nodes.matches.querySelector('a'),'interactive search should render result');
  const links=doc.nodes.matches.querySelectorAll('a');
  assert(links.some(a=>a.href.includes(gid)&&a.href.includes('&lang=en')));
 }
 const bad=await boot({...d,version:'v115'});
 assert.equal(bad.nodes.explore.hidden,true);
 assert(bad.nodes.loading.textContent.includes('indisponible'));
 assert(bad.nodes.loading.querySelector('button').onclick);
 console.log(JSON.stringify({scenes,routes:Object.keys(d.observatoireRouteEvents).length,extras:Object.keys(d.candidate_node_map).length,anchors:d.anchors.length,entryPaths:3,unsafeMarkup:'blocked',unsafeLinks:'blocked'}));
})().catch(err=>{console.error(err);process.exitCode=1});
