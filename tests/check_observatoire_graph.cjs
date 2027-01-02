const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const dir=process.argv[2];const graph=fs.readFileSync(path.join(dir,'graphe-observatoire-index.js'),'utf8'), ui=fs.readFileSync(path.join(dir,'graphe-observatoire.lecture.js'),'utf8');
const env={URL,URLSearchParams,console};env.window=env;vm.createContext(env);vm.runInContext(graph,env);vm.runInContext(ui,env);
const d=env.grapheObservatoireIndex, L=env.GrapheObservatoireLecture,m=L.prepare(d);let scenes=0;
for(const n of m.nodes)for(const mobile of [false,true]){
 const scene=L.scene(n,mobile), seen=new Set;
 for(const p of scene.points){assert(Number.isFinite(p.x)&&Number.isFinite(p.y));assert(p.x>=0&&p.x<=100&&p.y>=0&&p.y<=100);assert(!seen.has(p.n.id));seen.add(p.n.id)}
 for(const l of scene.lines){assert(l.from.n.edges.some(e=>e.other.id===l.to.n.id));assert(seen.has(l.from.n.id)&&seen.has(l.to.n.id))}
 for(const en of [false,true]){const html=L.ui(m,en).drawing(scene);assert(!html.includes('undefined'));assert(html.includes('viewBox="0 0 100 100"'))}
 scenes++;
}
for(const [gid,r] of Object.entries(d.observatoireRouteEvents)){
 const n=L.select(m,new URLSearchParams('node='+gid)).node;
 assert(n.id===gid);assert(n.observatoire.event_id===r.event_id);
 for(const en of [true,false]){
  const html=L.ui(m,en).detail(n);
  assert(html.includes('observatoire-recherche.html#'+encodeURIComponent(r.event_id)));
  if(r.date)assert(html.includes(r.date));if(r.date_end)assert(html.includes(r.date_end));
  assert(html.includes(en?'Catalogue event':'Événement du catalogue'));
  assert(!html.includes('undefined'));
 }
}
for(const [gid,r] of Object.entries(d.candidate_node_map)){
 const n=L.select(m,new URLSearchParams('node='+gid)).node;
 for(const en of [true,false]){
  const html=L.ui(m,en).detail(n);
  assert(html.includes(en?'Candidate node outside counts':'Nœud candidat hors comptage'));assert(!html.includes('observatoire-recherche.html#'));
 }
}
for(const [anchor,gid,source] of d.anchors){const s=L.select(m,new URLSearchParams('anchor='+anchor));assert(s.node.id===gid&&s.source.id===source)}
for(const [gid,r] of Object.entries(d.observatoireRouteEvents))assert(L.search(m,r.event_id).some(n=>n.id===gid));
console.log(JSON.stringify({scenes,routes:Object.keys(d.observatoireRouteEvents).length,extras:Object.keys(d.candidate_node_map).length,anchors:d.anchors.length}));
