// Run the actual reader renderer with the vendored Marked implementation.
// This is an HTML-output test, not a browser or a scholarly quote validation.
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const ROOT = path.resolve(__dirname, '..');
const root = process.argv[2] ? path.resolve(process.argv[2]) : ROOT;
const files = [
 ['intro','00_introduction',15,51], ['ch1','01_chapitre_I',52,141],
 ['ch2','02_chapitre_II',142,219], ['ch3','03_chapitre_III',220,331],
 ['ccl','04_conclusion',332,340], ['glossaire','05_glossaire_annexes',384,391],
];
const manifest=JSON.parse(fs.readFileSync(path.join(ROOT,'docs/release/fr-depot-manifest.json'),'utf8'));
const raw=fs.readFileSync(path.join(root,'lecteur.html'),'utf8');
function renderSource(reader,lang,chapter,md) {
 const container={innerHTML:'',querySelectorAll:()=>[]};
 const m={};vm.createContext(m);vm.runInContext(fs.readFileSync(path.join(root,'assets/vendor/marked.min.js'),'utf8'),m);
 const context={marked:m.marked,document:{getElementById:()=>container},state:{lang,currentChapter:chapter},THESIS_PDF:'assets/pdf/ROLLAND_Mael_These_Complete.pdf',FIGURE_PAGES:{},PDF_START:{}};
 vm.createContext(context);
 vm.runInContext(reader.slice(reader.indexOf('function renderGrid('),reader.indexOf('// ═══════════════════════════════════════════════════════\n//  DOM ENTITY HIGHLIGHTING')),context);
 context.renderMarkdown(md);return container.innerHTML;
}
let totalNotes=0,totalVisual=0,totalMarkers=0,totalTitles=0;
// The public consultation deliberately omits the canonical graph section map.
// The checked source map remains the independent expected heading manifest.
const map=JSON.parse(fs.readFileSync(path.join(ROOT,'section-headings-map.json'),'utf8')).files;
const matched=new Set();
const decode=x=>x.replace(/<[^>]*>/g,' ').replace(/&#(\d+);/g,(_,n)=>String.fromCodePoint(Number(n))).replace(/&(?:amp|lt|gt|quot|#39);/g,y=>({ '&amp;':'&','&lt;':'<','&gt;':'>','&quot;':'"','&#39;':"'"})[y]);
const norm=x=>decode(x).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9 ]/g,' ').split(/\s+/).filter(Boolean).join(' ');
for (const [chapter,stem,a,b] of files) {
 const f=stem+'_FR_depot.md', md=fs.readFileSync(path.join(root,'assets/MD',f),'utf8');
 const h=renderSource(raw,'fr',chapter,md);
 assert(raw.includes(`fileFR: '${f}'`),`${f} not used`);
 assert(!/<a href="https?:[^"]*%5C/i.test(h),`${f}: Markdown escape leaked into URL`);
 assert(!/<a href="https?:[^"]*(?:%5B|&#91;)consultation/i.test(h),`${f}: consultation label swallowed by URL`);
 const ids=[...h.matchAll(/id="page-(\d+)"/g)].map(x=>Number(x[1]));
 assert.deepEqual(ids,Array.from({length:b-a+1},(_,i)=>a+i),`${f}: markers`);totalMarkers+=ids.length;
 assert(!h.includes('href="../pdf/') && !h.includes('src="../img/'),`${f}: unresolved assets`);
 const refs=[...h.matchAll(/id="fnref-(\d+)"/g)].map(x=>Number(x[1]));
 const defs=[...h.matchAll(/id="fn-(\d+)"/g)].map(x=>Number(x[1]));
 assert.deepEqual(refs.sort((x,y)=>x-y),defs,`${f}: footnote calls/defs`);
 for (const n of defs) {assert(!matched.has(n));matched.add(n);assert(h.includes(`href="#fnref-${n}"`));}totalNotes+=defs.length;
 const im=[...h.matchAll(/<img[^>]+src="assets\/img\/these-fr\/(p\d{3}\.png)"/g)].map(x=>x[1]);
 const wanted=manifest.facsimiles.filter(x=>a<=x.printed_page&&x.printed_page<=b).map(x=>path.basename(x.file));
 assert.deepEqual(im,wanted,`${f}: images`);totalVisual+=im.length;
 for (const x of im) assert(fs.existsSync(path.join(root,'assets/img/these-fr',x)));
 assert.equal([...h.matchAll(/<details class="depot-transcription">/g)].length,im.length);
 if (chapter!=='glossaire') {
  const heading=[...h.matchAll(/<h([1-4])[^>]*>(.*?)<\/h\1>/gs)].map(x=>[Number(x[1]),norm(x[2])]);
  const entries=map[f].headings;
  assert.equal(heading.length,entries.length,`${f}: heading count`);
  for(let i=0;i<heading.length;i++)assert.deepEqual(heading[i],[entries[i].level,entries[i].text],`${f}: heading ${i}`);
  totalTitles+=heading.length;
 }
 if(process.env.READER_HTML_OUT)fs.writeFileSync(path.join(process.env.READER_HTML_OUT,f+'.html'),h);
 console.log(`${f}: ${ids.length} pages, ${defs.length} notes, ${im.length} facsimiles`);
}
assert.equal(totalNotes,486);assert.equal(totalVisual,35);assert.equal(totalMarkers,334);
assert.equal(totalTitles,162);
assert.deepEqual([...matched].sort((a,b)=>a-b),Array.from({length:486},(_,i)=>i+1));
console.log(`French reading edition: ${totalMarkers} page labels; ${totalNotes} notes; ${totalVisual} facsimiles; ${totalTitles} headings.`);

// Standalone public Markdown also uses the exact deposited source.
for (const [stem, first, last] of [['06_resume',4,5],['07_bibliographie',341,382]]) {
 const name=stem+'_FR_depot.md';
 const h=renderSource(raw,'fr','standalone',fs.readFileSync(path.join(root,'assets/MD',name),'utf8'));
 assert.deepEqual([...h.matchAll(/id="page-(\d+)"/g)].map(x=>Number(x[1])),Array.from({length:last-first+1},(_,i)=>first+i));
 assert(!/<ol start="2020"/.test(h));
 assert(!/<a href="https?:[^"]*%5C/i.test(h));
 assert(!/<a href="https?:[^"]*(?:%5B|&#91;)consultation/i.test(h));
 if(process.env.READER_HTML_OUT)fs.writeFileSync(path.join(process.env.READER_HTML_OUT,name+'.html'),h);
}
