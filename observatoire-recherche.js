/* Observatoire V21: eight historical domains, unique event–domain memberships.
 * No raw research journal, no fabricated links and no network request until user navigation. */
(function(){
"use strict";
const DOMAINS=Object.freeze({
  i:{label:"Sphère d’usage réelle et financière",colour:"vert",hex:"#b9eea1"},
  ii:{label:"Traitement des transactions",colour:"jaune",hex:"#f6ed78"},
  iii:{label:"Portefeuilles et paiements",colour:"orange",hex:"#f9d98e"},
  iv:{label:"Information et connaissance",colour:"bleu foncé",hex:"#9ab7fa"},
  v:{label:"Conformité aux réglementations nationales",colour:"bleu clair",hex:"#9be6ef"},
  vi:{label:"Protocole Bitcoin",colour:"rouge",hex:"#f4a6a4"},
  vii:{label:"Altcoins",colour:"rose",hex:"#ed689d"},
  viii:{label:"Autres événements non couverts par les domaines précédents",colour:"violet",hex:"#e5a9ee"}
});
const DOMAIN_KEYS=Object.keys(DOMAINS), MISSING="__missing__", PAGE=30;
const LABELS={
  system:{bitcoin:"Bitcoin",ethereum:"Ethereum",altcoin:"Altcoins",transversal:"Transversal"},
  phase:{poc:"Proof of concept",peche:"Période de péché",maturation:"Maturation"},
  nature:{acte:"Acte",seuil:"Seuil",processus:"Processus",repere_statistique:"Repère statistique"},
  domain:Object.fromEntries(DOMAIN_KEYS.map(k=>[k,k.toUpperCase()+" · "+DOMAINS[k].label])),
  arena:{marches_plateformes:"Marchés / plateformes",on_chain:"On-chain",depots_de_code:"Dépôts de code",entreprises_services:"Entreprises / services",listes_forums:"Listes / forums",presse_medias:"Presse / médias",instances_publiques:"Instances publiques",evenements_conferences:"Événements / conférences"},
  act:{incident:"Incident",innovation_protocolaire:"Innovation protocolaire",innovation_infrastructurelle:"Innovation infrastructurelle",financiarisation:"Financiarisation",adoption:"Adoption",qualification_publique:"Qualification publique",regulation:"Régulation",denomination:"Dénomination"},
};
const AXES={year:"Année",system:"Réseau",domain:"Domaine",arena:"Arène",nature:"Nature",phase:"Phase",act:"Type d’acte"};
const FIELDS=["system","year","domain","arena","nature","act","phase"];
const number=n=>new Intl.NumberFormat("fr-FR").format(n);
const norm=s=>String(s??"").normalize("NFD").replace(/\p{Diacritic}/gu,"").toLowerCase();
const validKey=id=>typeof id==="string"&&/^[A-Za-z0-9._:-]{1,128}$/.test(id);
function validDate(s){
  if(typeof s!=="string"||!/^\d{4}(?:-\d{2}(?:-\d{2})?)?$/.test(s))return null;
  const [y,m,d]=s.split("-").map(Number);
  if(!y||m===0||m>12||d===0||(d&&(!m||d>new Date(Date.UTC(y,m,0)).getUTCDate())))return null;
  return s;
}
function dateText(date){
  const valid=validDate(date);if(!valid)return "Sans date";
  if(valid.length===4)return valid;
  const [year,month,day]=valid.split("-");
  const months=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"];
  return (day?Number(day)+(Number(day)===1?"er":"")+" ":"")+months[Number(month)-1]+" "+year;
}
function dateRange(row){return row.date_end&&row.date_end!==row.date_start?"Du "+dateText(row.date_start)+" au "+dateText(row.date_end):dateText(row.date_start);}
function cleanDomains(raw){
  const x=Array.isArray(raw.domains)?raw.domains:[raw.domain];
  return DOMAIN_KEYS.filter(k=>x.some(v=>String(v??"").toLowerCase().replace(/\*$/,"")===k));
}
const readerRanges={intro:[15,51],ch1:[52,141],ch2:[142,219],ch3:[220,331],ccl:[332,340],glossaire:[384,391]};
function validPage(p){
  if(!p||!Number.isInteger(p.pdf)||p.pdf<1||p.pdf>455)return null;
  const printed=String(p.printed??"");
  if(!/^(?:[1-9]\d{0,2}|[IVXLCDM]{1,9})$/.test(printed))return null;
  const n=Number(printed),bounds=readerRanges[p.chapter];
  const chapter=Number.isInteger(n)&&bounds&&n>=bounds[0]&&n<=bounds[1]&&n+1===p.pdf?p.chapter:null;
  return {printed,pdf:p.pdf,chapter};
}
function cleanPages(pages){
  const found=new Map();for(const raw of Array.isArray(pages)?pages:[]){const p=validPage(raw);if(!p)continue;
    if(!found.has(p.pdf)||(!found.get(p.pdf).chapter&&p.chapter))found.set(p.pdf,p);}
  return [...found.values()].sort((a,b)=>a.pdf-b.pdf);
}
// Explicit PDF-view references can promote a matching annex page without guessing a reader anchor.
function referencePlan(row){
  const pages=[...row.pages], sources=[...row.sources];
  const promoted=new Set();
  const remaining=sources.filter(raw=>{
    const m=raw.match(/^PDF vue\s*(\d+)\s*\(annexe\s+([IVXLCDM]+)\)$/i);
    if(!m)return true;
    const page=pages.find(p=>p.pdf===Number(m[1])&&p.printed===m[2].toUpperCase()&&!p.chapter);
    if(!page)return true;
    promoted.add(page.pdf);return false;
  });
  pages.sort((a,b)=>Number(promoted.has(b.pdf))-Number(promoted.has(a.pdf))||a.pdf-b.pdf);
  return {pages,sources:remaining,promoted,visibleCount:row.date_end&&row.date_end!==row.date_start?Math.min(pages.length,3):Math.min(pages.length,1)};
}
function pdfPageHref(p){return "assets/pdf/ROLLAND_Mael_These_Complete.pdf#page="+p.pdf;}
function graphRoute(route,node){
  if(typeof route!=="string")return null;
  const x=route.match(/^(graphe(?:-observatoire)?\.html)\?node=([A-Za-z0-9._:-]{1,128})$/);
  if(!x||(node!==null&&node!==undefined&&x[2]!==node))return null;
  return route;
}
function safeExternal(raw){
  if(typeof raw!=="string"||/\s/.test(raw.trim()))return null;
  try{const u=new URL(raw);return (u.protocol==="https:"||u.protocol==="http:")&&!u.username&&!u.password?u:null;}catch{return null;}
}
function sourceText(raw){
  if(typeof raw==="string")return raw.length<=4096?raw.trim():"";
  if(raw&&typeof raw.url==="string")return raw.url.length<=4096?raw.url.trim():"";
  if(raw&&typeof raw.label==="string")return raw.label.length<=4096?raw.label.trim():"";
  return "";
}
function normalizeData(data){
  if(!data||!Array.isArray(data.rows)||!data.rows.length)throw Error("Projection absente.");
  if(Array.isArray(data.domains)){
    const k=data.domains.map(x=>String(x.index??"").toLowerCase());
    if(k.length!==8||new Set(k).size!==8||!DOMAIN_KEYS.every(d=>k.includes(d)))throw Error("Nomenclature des huit domaines incomplète.");
  }
  const seen=new Set(),rows=[];
  for(const raw of data.rows){
    if(!raw||typeof raw!=="object")throw Error("Fiche absente.");
    // Common projection already removes explicit aliases. Do not invent further joins by title/date.
    const id=raw.event_key??raw.id;
    if(!validKey(id)||seen.has(id))throw Error("Clé d’événement non unique ou invalide.");
    seen.add(id);
    const modern=Object.hasOwn(raw,"event_key")||Object.hasOwn(raw,"date_start");
    let start=validDate(modern?raw.date_start:raw.safe&&raw.date?raw.date:raw.catalogue_date);
    let end=validDate(modern?raw.date_end:null);if(!start||end&&end<start)end=null;
    const label=String(modern?(raw.label||"Repère à documenter"):(raw.safe?raw.title:raw.catalogue_label)||"Repère à documenter").slice(0,500);
    const pages=cleanPages(modern?raw.pages:raw.safe?raw.pages:raw.candidate_pages);
    const route=modern?(validKey(raw.graph_node_id)?graphRoute(raw.graph_route,raw.graph_node_id):null):raw.safe?(graphRoute(raw.graph?.url,raw.graph?.node_id)||graphRoute(raw.experimental_graph?.url,raw.experimental_graph?.node_id)):null;
    const sources=[...new Set((Array.isArray(raw.sources)?raw.sources:[]).map(sourceText).filter(Boolean))];
    rows.push({id,label,date_start:start,date_end:end,date_role:modern?raw.date_role:null,
      domains:cleanDomains(raw), system:raw.system||null, phase:raw.phase||null,nature:raw.nature||null,arena:raw.arena||null,act:raw.act||null,crisis:raw.crisis||null,
      pages,sources,graph_route:route,
      matrix_eligible:Object.hasOwn(raw,"matrix_eligible")?raw.matrix_eligible===true:modern?false:!!raw.safe&&!!start,
      inventory_eligible:Object.hasOwn(raw,"event_inventory_eligible")?raw.event_inventory_eligible===true:modern?raw.matrix_eligible===true:true, order:rows.length,
      outside:!!start&&(Number(start.slice(0,4))<2008||Number(start.slice(0,4))>2020)});
  }
  return rows;
}
function category(r,k){
  if(k==="year")return r.date_start?.slice(0,4)||MISSING;
  if(k==="domain")return r.domains.length?r.domains[0]:MISSING;
  return r[k]||MISSING;
}
function categoryValues(r,k){return k==="domain"?(r.domains.length?r.domains:[MISSING]):[category(r,k)];}
function L(k,v){if(v===MISSING)return k==="year"?"Sans date":k==="domain"?"Non renseigné": "Non renseigné";return LABELS[k]?.[v]??String(v);}
function values(rows,k){
  if(k==="domain")return [...DOMAIN_KEYS,MISSING];
  const found=[...new Set(rows.flatMap(r=>categoryValues(r,k)))].filter(v=>v!==MISSING),known=Object.keys(LABELS[k]||{});
  found.sort((a,b)=>{if(k==="year")return a.localeCompare(b);const ai=known.indexOf(a),bi=known.indexOf(b);return ai>=0&&bi>=0?ai-bi:L(k,a).localeCompare(L(k,b),"fr");});
  return [...found,...(rows.some(r=>categoryValues(r,k).includes(MISSING))?[MISSING]:[])];
}
function matches(r,k,v){return categoryValues(r,k).includes(v);}
function selected(rows,state={}){
  const q=norm(state.search).trim();
  return rows.filter(r=>{
    if(!state.outside&&r.outside)return false;
    if(state.event&&r.id!==state.event)return false;
    if(state.matrixOnly&&!r.matrix_eligible)return false;
    for(const [k,v] of Object.entries(state.filters||{}))if(v&&!matches(r,k,v))return false;
    // A matrix cell must return the same eligible unique keys used for the count.
    if(state.cell&&(!r.inventory_eligible||Object.entries(state.cell).some(([k,v])=>!matches(r,k,v))))return false;
    if(!q)return true;
    const strings=[r.id,r.label,r.date_start,r.date_end,...r.pages.map(p=>p.printed),...FIELDS.flatMap(k=>categoryValues(r,k).map(v=>L(k,v))),...r.sources];
    return strings.some(s=>norm(s).includes(q));
  });
}
function matrix(rows,a="year",b="domain",mode="inventory"){
  const eligible=mode==="all"?rows:mode==="documented"?rows.filter(r=>r.matrix_eligible):rows.filter(r=>r.inventory_eligible);
  const x=values(eligible,a),y=values(eligible,b),cells=new Map(),rowKeys=new Map(),colKeys=new Map();
  const add=(m,key,id)=>{if(!m.has(key))m.set(key,new Set());m.get(key).add(id);};
  for(const r of eligible){
    for(const l of categoryValues(r,a))for(const c of categoryValues(r,b)){
      const k=JSON.stringify([l,c]);add(cells,k,r.id);add(rowKeys,l,r.id);add(colKeys,c,r.id);
    }
  }
  const cellStats=new Map([...cells].map(([k,v])=>[k,{n:v.size,eventKeys:[...v].sort()}]));
  const rowTotals=new Map([...rowKeys].map(([k,v])=>[k,v.size])),colTotals=new Map([...colKeys].map(([k,v])=>[k,v.size]));
  return {x,y,cells:cellStats,rowTotals,colTotals,distinct:new Set(eligible.map(r=>r.id)).size,
    memberships:eligible.reduce((n,r)=>n+r.domains.length,0),withoutDomain:eligible.filter(r=>!r.domains.length).length,
    multi:eligible.filter(r=>r.domains.length>1).length,
    dated:eligible.filter(r=>r.date_start).length,undated:eligible.filter(r=>!r.date_start).length,
    excluded:rows.length-eligible.length,max:Math.max(1,...[...cellStats.values()].map(v=>v.n))};
}
function totalsForYear(rows){const m=matrix(rows,"year","domain");return m;}
const core={DOMAINS,DOMAIN_KEYS,LABELS,AXES,MISSING,normalizeData,category,categoryValues,values,matches,selected,matrix,dateText,dateRange,validDate,validPage,referencePlan,pdfPageHref,graphRoute,safeExternal,totalsForYear};
if(typeof module!=="undefined"&&module.exports){module.exports=core;return;}
const $=id=>document.getElementById(id);
const el=(tag,cls,content)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(content!==undefined)e.textContent=content;return e;};
const put=(element,...children)=>{element.replaceChildren(...children);return element;};
const link=(text,url,cls)=>{let a=el("a",cls,text);a.href=url;return a;};
const bt=(text,cls,fn)=>{let b=el("button",cls,text);b.type="button";b.addEventListener("click",fn);return b;};
const setText=(id,text)=>{$(id).textContent=text;};
let rows;
try{rows=normalizeData(window.OBS_DATA);}catch(e){setText("selection-count","Projection indisponible : "+e.message);return;}
const state={outside:false,search:"",filters:{},cell:null,event:null,view:"matrices",group:"year",page:1,order:"asc"};
let setTheme=dark=>{document.body.dataset.theme=dark?"dark":"light";$("theme").textContent=dark?"Thème bordeaux":"Thème sombre";$("theme").setAttribute("aria-pressed",String(dark));};
let initial=false;try{initial=localStorage.getItem("theme")==="dark"}catch(_){}setTheme(initial);
$("theme").addEventListener("click",()=>{const dark=document.body.dataset.theme!=="dark";setTheme(dark);try{localStorage.setItem("theme",dark?"dark":"light")}catch(_){}});
function opts(select,options){select.replaceChildren(new Option("Tous / toutes",""));for(const [v,label] of options)select.append(new Option(label,v));}
function clearEvent(){if(!state.event)return;state.event=null;try{const u=new URL(location.href);u.searchParams.delete("event");u.hash="";history.replaceState(null,"",u.href);}catch(_){}}
FIELDS.forEach(k=>{
  opts($(k),values(rows,k).map(v=>[v,L(k,v)]));
  $(k).addEventListener("change",()=>{clearEvent();state.filters[k]=$(k).value;state.page=1;state.cell=null;render()});
});
$("outside").addEventListener("change",()=>{clearEvent();state.outside=$("outside").checked;state.page=1;state.cell=null;render()});
$("search").addEventListener("input",()=>{clearEvent();state.search=$("search").value;state.page=1;state.cell=null;render()});
$("order").addEventListener("change",()=>{state.order=$("order").value;state.page=1;render()});
$("group-by").addEventListener("change",()=>{state.group=$("group-by").value;state.cell=null;state.page=1;render()});
$("reset").addEventListener("click",()=>{clearEvent();state.filters={};FIELDS.forEach(k=>$(k).value="");state.search="";$("search").value="";state.outside=false;$("outside").checked=false;state.cell=null;state.page=1;render()});
$("clear-cell").addEventListener("click",()=>{clearEvent();state.cell=null;state.page=1;render()});
const tabs=[...document.querySelectorAll("[data-view]")];
function changeView(view){state.view=view;tabs.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.view===view)));["timeline","matrices"].forEach(v=>$(v).hidden=v!==view);}
tabs.forEach(b=>b.addEventListener("click",()=>{if(b.dataset.view==="matrices"){clearEvent();if(state.cell){state.cell=null;state.page=1;}}changeView(b.dataset.view);render();}));
function setYear(year){clearEvent();state.cell=null;state.filters.year=year;$("year").value=year;state.page=1;render();}
function openChrono(){changeView("timeline");render();$("titre-chrono").scrollIntoView({block:"start"});}
function histogram(sel){
  const h=$("histogram");h.replaceChildren();
  if(!sel.length){h.append(el("p","empty","Aucune fiche."));return;}
  const years=values(sel,"year");const max=Math.max(...years.map(y=>sel.filter(r=>category(r,"year")===y).length),1);
  for(const y of years){const rs=sel.filter(r=>category(r,"year")===y),b=bt("","histogram-btn",()=>setYear(y));b.setAttribute("aria-label",L("year",y)+", "+rs.length+" fiches. Filtrer.");
    const bar=el("span","histbar"),s=el("span","h-single");s.style.height=(100*rs.length/max)+"%";bar.append(s);
    b.append(el("span","count",number(rs.length)),bar,el("span","",y===MISSING?"ND":y));h.append(b);}
}
function domainBadge(k){const b=el("span","badge domain-badge sector-"+k);b.append(el("i","",k.toUpperCase()),document.createTextNode(DOMAINS[k].label));return b;}
function graphButton(r){return r.graph_route?link("Dans le graphe ↗",r.graph_route,"graph-link"):null;}
function pagesLinks(p,annex=false){
  const box=el("span","page-pair");
  box.append(link("PDF · "+(annex?"annexe ":"p. ")+p.printed+" ↗",pdfPageHref(p),"source-link"));
  if(p.chapter)box.append(link("Lecteur · p. "+p.printed+" ↗","lecteur.html?lang=fr&chapter="+p.chapter+"#page-"+p.printed,"source-link"));
  return box;
}
function externalLink(raw){
  const u=safeExternal(raw);if(!u)return el("span","reference-note",raw);
  const a=link("Source · "+u.hostname.replace(/^www\./,"")+" ↗",raw,"source-link");a.title=raw;a.target="_blank";a.rel="noopener noreferrer";return a;
}
function appendMore(parent,elements,label){if(!elements.length)return;const d=el("details","more-sources");d.append(el("summary","",label+" ("+elements.length+")"));const c=el("div","event-links");c.append(...elements);d.append(c);parent.append(d);}
const dateRoles={"activation":"Activation","publication":"Publication","publication logicielle":"Publication logicielle","mise à disposition logiciel":"Mise à disposition","annonce publique d’existence":"Annonce publique","divulgation complète":"Divulgation","mois de publication":"Mois de publication","tag logiciel":"Tag logiciel","jalon de déploiement":"Déploiement","incident":"Incident","activation, bloc 210000":"Activation · bloc 210 000","déclenchement / premier rapport":"Premier rapport","attribution/publication CVE":"Publication CVE"};
function eventCard(r){
  const article=el("article","event");article.id=r.id;article.dataset.eventKey=r.id;
  const dc=el("div","date-col"),d=el("time","",dateRange(r));if(r.date_start)d.dateTime=r.date_start;
  dc.append(d);
  if(dateRoles[r.date_role])dc.append(el("span","date-role",dateRoles[r.date_role]));
  if(r.outside)dc.append(el("span","date-role","Hors 2008–2020"));
  const c=el("div","event-content");c.append(el("h3","event-title",r.label));
  const badges=el("div","badge-row");if(r.system)badges.append(el("span","badge",L("system",r.system)));if(r.nature==="seuil"||r.nature==="repere_statistique")badges.append(el("span","badge",L("nature",r.nature)));
  for(const k of r.domains)badges.append(domainBadge(k));
  if(badges.children.length)c.append(badges);
  const links=el("div","event-links"), plan=referencePlan(r);const ref=plan.pages.map(p=>pagesLinks(p,plan.promoted.has(p.pdf))),sources=plan.sources.map(externalLink);
  links.append(...ref.slice(0,plan.visibleCount));const g=graphButton(r);if(g)links.append(g);if(sources.length)links.append(sources[0]);
  if(links.children.length)c.append(links);else c.append(el("p","source-unavailable","Pas de référence navigable dans cette fiche."));
  appendMore(c,[...ref.slice(plan.visibleCount),...sources.slice(1)],"Autres références");
  if(r.arena||r.act||r.phase){const fields=[["arena",r.arena],["act",r.act],["phase",r.phase]].filter(x=>x[1]).map(([k,v])=>L(k,v));c.append(el("p","event-meta",fields.join(" · ")));}
  
  article.append(dc,c);return article;
}
function timeline(sel){
  histogram(sel);
  const sorted=[...sel].sort((a,b)=>{
    const x=a.date_start,y=b.date_start;
    if(x===null&&y!==null)return 1;if(y===null&&x!==null)return -1;
    return(state.order==="asc"?1:-1)*String(x??"").localeCompare(String(y??""))||a.order-b.order;});
  const count=sorted.length,pages=Math.max(1,Math.ceil(count/PAGE));state.page=Math.max(1,Math.min(state.page,pages));
  const page=sorted.slice((state.page-1)*PAGE,state.page*PAGE),events=$("events");events.replaceChildren();
  if(!page.length){events.append(el("p","empty","Aucune fiche dans cette sélection. Élargissez vos critères."));$("pager").replaceChildren();return;}
  let yr=null;for(const r of page){const y=category(r,"year");if(y!==yr){yr=y;events.append(el("h3","year-group",y===MISSING?"Sans date":y));}events.append(eventCard(r));}
  const prev=bt("Précédent","",()=>{state.page--;render();$("titre-chrono").scrollIntoView({block:"start"});});prev.disabled=state.page===1;
  const next=bt("Suivant","",()=>{state.page++;render();$("titre-chrono").scrollIntoView({block:"start"});});next.disabled=state.page===pages;
  put($("pager"),prev,el("span","",number((state.page-1)*PAGE+1)+"–"+number(Math.min(state.page*PAGE,count))+" sur "+number(count)),next);
}
function domainLegend(){
  const legend=$("domain-legend"),grid=el("div","domain-key");
  for(const k of DOMAIN_KEYS){const span=el("span","");span.append(el("b","domain-chip sector-"+k,k.toUpperCase()),document.createTextNode(DOMAINS[k].label));grid.append(span);}
  put(legend,grid,el("p","note matrix-key","∅ : domaine non renseigné · Σ : fiches distinctes · ND : sans date."));
}
function matrixRender(sel){
  const a=state.group,b="domain",m=matrix(sel,a,b),compact=a==="year",columns=[...DOMAIN_KEYS,MISSING],t=$("matrix");
  const eligible=sel.filter(r=>r.inventory_eligible), doc=matrix(sel,a,b,"documented"), groups=m.x, undated=m.undated;
  $("titre-matrice").textContent=compact?"Années et domaines":AXES[a]+" et domaines";
  $("matrix-wrap").classList.toggle("compact-wrap",compact);t.classList.toggle("compact-matrix",compact);t.replaceChildren();
  const datedEligible=eligible.filter(r=>r.date_start);
  setText("matrix-coverage",number(m.distinct)+" fiches événementielles · "+number(m.memberships)+" appartenances · "+number(m.withoutDomain)+" sans domaine"+(m.undated?" · "+number(m.undated)+" sans date":"")+(m.multi?" · "+number(m.multi)+" multidomaine"+(m.multi>1?"s":""):""));
  setText("matrix-note","Σ compte chaque fiche une seule fois (y compris les repères statistiques), même si elle relève de plusieurs domaines. Le cadre repère les domaines les plus représentés dans le corpus, non leur poids dans l’histoire."+ (compact?" Un intervalle est rattaché à son année de début.":""));
  domainLegend();const hold=$("matrix-hold");hold.hidden=false;
  put(hold,document.createTextNode(number(sel.length)+" fiches dans cette sélection, dont "+number(doc.dated)+" repères documentaires datés. "+(m.excluded?number(m.excluded)+" hors matrice. ":"")+"Le décompte est celui du sous-ensemble documentaire, non une mesure de fréquence. "),...(m.excluded?[bt("Voir la chronologie","inline-button",openChrono)]:[]));
  t.append(el("caption","",AXES[a]+" × domaines · "+number(m.distinct)+" fiches distinctes"));
  const head=el("thead"),tr=el("tr"),title=el("th","",AXES[a]);title.scope="col";tr.append(title);
  for(const c of columns){const th=el("th",c===MISSING?"": "sector-"+c,c===MISSING?"∅":c.toUpperCase());th.scope="col";th.title=L("domain",c);th.setAttribute("aria-label",L("domain",c));tr.append(th);}
  const totalH=el("th","","Σ");totalH.scope="col";totalH.title="Total des fiches distinctes";totalH.setAttribute("aria-label","Total des fiches distinctes");tr.append(totalH);head.append(tr);t.append(head);
  const body=el("tbody"),max=Math.max(1,...groups.filter(y=>!compact||y!==MISSING).flatMap(y=>DOMAIN_KEYS.map(c=>m.cells.get(JSON.stringify([y,c]))?.n||0)));
  const rowStat=(group,dom)=>m.cells.get(JSON.stringify([group,dom]))||{n:0,eventKeys:[]};
  const subtotal=(label,rs,cls)=>{
    const mm=matrix(rs,a,b),sr=el("tr",cls),th=el("th","",label);th.scope="row";th.title="Fiches datées";sr.append(th);for(const d of columns)sr.append(el("td","total",number(mm.colTotals.get(d)||0)));sr.append(el("td","total",number(mm.distinct)));body.append(sr);
  };
  if(!eligible.length){const rr=el("tr",""),td=el("td","empty","Aucune fiche à comparer.");td.colSpan=11;rr.append(td);body.append(rr);}
  for(const gr of groups){
    if(compact&&gr===MISSING&&datedEligible.length)subtotal("Σ dat.",datedEligible,"dated-subtotal");
    const tr=el("tr",gr===MISSING?"undated-row":""),th=el("th","",compact&&gr===MISSING?"ND":L(a,gr));th.scope="row";th.title=L(a,gr);tr.dataset.group=gr;tr.append(th);
    const rowN=m.rowTotals.get(gr)||0,rowMax=Math.max(0,...DOMAIN_KEYS.map(c=>rowStat(gr,c).n));
    for(const c of columns){const v=rowStat(gr,c),missing=c===MISSING||gr===MISSING,
      dominant=!missing&&v.n>0&&v.n===rowMax,td=el("td","mx "+(c===MISSING?"unclassified": "sector-"+c)+" "+(v.n?"has-value":"zero")+(dominant?" dominant":""));
      td.dataset.domain=c;td.dataset.count=String(v.n);td.dataset.keys=v.eventKeys.join(",");
      if(v.n&&c!==MISSING)td.style.setProperty("--heat",String(Math.min(100,Math.max(25,Math.ceil(25+75*v.n/max))))+"%");
      if(v.n){const button=bt(number(v.n),"",()=>{clearEvent();state.cell={[a]:gr,domain:c};state.page=1;openChrono();});
        const label=L(a,gr)+" × "+L("domain",c)+" : "+number(v.n)+" sur "+number(rowN)+" fiches distinctes"+(dominant?", domaine le plus représenté dans cette ligne du corpus":"")+". Afficher.";
        button.setAttribute("aria-label",label);button.title=label;td.append(button);}
      else td.append(document.createTextNode("0"));
      tr.append(td);}
    const total=el("td","total",number(rowN));total.dataset.distinct=String(rowN);total.title="Fiches distinctes de la ligne";tr.append(total);body.append(tr);
  }
  t.append(body);const foot=el("tfoot"),ftr=el("tr"),fth=el("th","",compact&&undated?"Σ tout":"Σ");fth.scope="row";ftr.append(fth);
  for(const c of columns){const td=el("td","total",number(m.colTotals.get(c)||0));td.dataset.domain=c;ftr.append(td);}
  const total=el("td","total",number(m.distinct));total.dataset.distinct=String(m.distinct);ftr.append(total);foot.append(ftr);t.append(foot);
}
function render(){
  const sel=selected(rows,state),base=selected(rows,{outside:state.outside});
  const n=state.view==="matrices"?sel.filter(r=>r.inventory_eligible).length:sel.length,den=state.view==="matrices"?base.filter(r=>r.inventory_eligible).length:base.length;
  put($("selection-count"),el("strong","",number(n)+" / "+number(den)+(state.view==="matrices"?" fiches événementielles":" fiches")),document.createTextNode(" · "+(state.outside?"Périmètre étendu":"2008–2020")));
  $("active-cell").hidden=!state.cell&&!state.event;
  if(state.cell)setText("active-cell-label",Object.entries(state.cell).map(([k,v])=>AXES[k]+" : "+L(k,v)).join(" · "));
  else if(state.event)setText("active-cell-label","Fiche : "+state.event);
  if(state.view==="timeline")timeline(sel);else matrixRender(sel);
}
// Reciprocal graph link. Only exact canonical event key from this projection resolves.
try{
  const u=new URL(location.href),key=u.searchParams.get("event")||u.hash.replace(/^#/,"");
  const target=validKey(key)&&rows.find(r=>r.id===key);
  if(target){state.event=target.id;state.outside=target.outside;$("outside").checked=state.outside;changeView("timeline");}
}catch(_){}
changeView(state.view);render();
})();
