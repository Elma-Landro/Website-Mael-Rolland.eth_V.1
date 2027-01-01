const assert = require("node:assert/strict");
let mounts = 0, clearCalls = 0;
const observers = new Map(), windowEvents = {};
function element() {
  return {
    hidden: false, handlers: {}, isConnected: true,
    focus() {}, addEventListener(n, fn) { this.handlers[n] = fn; },
    click() { this.handlers.click?.(); }
  };
}
function mediaBox() {
  const load = element(), decline = element(), stop = element(), heading = element();
  stop.hidden = true;
  const mounted = {
    children: [], replaceChildren(...args) {
      this.children = args;
      if (args.length) mounts++; else clearCalls++;
    }
  };
  const template = {content: {cloneNode() { return {frame:true}; }}};
  const box = {
    open:false, dataset:{}, firstElementChild:heading, handlers:{},
    querySelector(s) {
      return {"[data-media-load]":load,"[data-media-decline]":decline,
              "[data-media-stop]":stop,".vitrine-media-mounted":mounted,template}[s];
    },
    addEventListener(n,fn) { this.handlers[n] = fn; }
  };
  // Chromium records even same-value writes to the boolean open attribute.
  // Count such writes so loading an already-open player can never regress.
  let open = box.open, openWrites = 0;
  Object.defineProperty(box,'open',{get(){return open;},set(value){openWrites++;open=value;}});
  return {box, load, decline, stop, heading, mounted, openWrites:()=>openWrites};
}
const one = mediaBox(), two = mediaBox();
const manage = element(), withdraw = element(), allow = element(), reject = element(), close = element();
const panel = {
  ...element(), dataset:{autoPrompt:'true'}, open:false,
  querySelector(s) {
    return {"[data-media-global-allow]":allow,"[data-media-global-decline]":reject,
            "[data-media-dialog-close]":close}[s];
  },
  showModal() { this.open = true; }, close() { this.open = false; }
};
function storage() {
  const values = new Map();
  return {getItem(k){return values.get(k)??null;},setItem(k,v){values.set(k,v);},removeItem(k){values.delete(k);}};
}
global.document = {
  body:{}, activeElement:{},
  querySelector(s){return s==="#vitrine-media-dialog"?panel:null;},
  querySelectorAll(s) {
    return {"[data-vitrine-consent]":[one.box,two.box],"[data-media-manage]":[manage],
            "[data-media-withdraw]":[withdraw]}[s]||[];
  }
};
global.location = {pathname:'/ipfs/test/index.html'};
global.localStorage = storage(); global.sessionStorage = storage();
global.window = {localStorage,sessionStorage,addEventListener(n,fn){windowEvents[n]=fn;}};
global.MutationObserver=class{constructor(fn){this.fn=fn;}observe(box){observers.set(box,this.fn);}};
const fs=require("node:fs");
const source=fs.readFileSync(process.argv[2]||"scripts/vitrine_legal.py","utf8");
const script=source.split('JS = """<script>')[1].split('</script>"""')[0];
eval(script);

assert.equal(mounts,0); assert.equal(panel.open,true);
reject.click(); assert.equal(panel.open,false); assert.equal(mounts,0);
one.box.open=true; one.box.handlers.toggle(); assert.equal(mounts,0);
one.decline.click(); assert.equal(mounts,0);
one.box.open=true; let before=one.openWrites(); one.load.click(); assert.equal(mounts,1);
assert.equal(one.openWrites(),before,'mount must not reassign an already-open details');
one.stop.click(); assert.equal(one.mounted.children.length,0);
one.load.click(); one.heading.click(); assert.equal(one.mounted.children.length,0);
one.load.click(); one.box.open=false; one.box.open=true;
observers.get(one.box)([{oldValue:""},{oldValue:null}]);
assert.equal(one.mounted.children.length,0); assert.equal(one.load.hidden,false);
manage.click(); allow.click();
assert.equal(panel.open,false); assert.equal(one.mounted.children.length,1); assert.equal(two.mounted.children.length,1);
assert.equal(withdraw.hidden,false);
withdraw.click(); assert.equal(one.mounted.children.length,0); assert.equal(two.mounted.children.length,0);
assert.equal(withdraw.hidden,true);
const key='mael-rolland:vitrine-media:v1:/ipfs/test/';
assert.equal(JSON.parse(localStorage.getItem(key)).mode,'decline');
manage.click(); allow.click();
localStorage.setItem(key,JSON.stringify({mode:'decline',until:Date.now()+10000}));
windowEvents.storage({key,storageArea:localStorage});
assert.equal(one.mounted.children.length,0); assert.equal(two.mounted.children.length,0);
console.log("PASS runtime consent: no mount before click, global/per-player decline and load, revoke, immediate close/reopen, cross-tab withdrawal");

// Recreate the page runtime with the same storage, as on FR/EN navigation.
function enterPage(name, players, prompt) {
  global.location.pathname='/ipfs/test/'+name;
  panel.open=false;
  panel.dataset.autoPrompt=prompt;
  const freshBoxes=Array.from({length:players},mediaBox);
  document.querySelectorAll = s => ({
    "[data-vitrine-consent]":freshBoxes.map(x=>x.box),
    "[data-media-manage]":[manage],
    "[data-media-withdraw]":[withdraw]
  })[s]||[];
  eval(script);
  return freshBoxes;
}
localStorage.removeItem(key);
enterPage('index-fr.html',0,'false');
assert.equal(panel.open,false,'home must not interrupt first visit');
assert.equal(localStorage.getItem(key),null,'home must not record a decision');
enterPage('cv-fr.html',0,'true');
assert.equal(panel.open,false,'runtime must reject auto-prompt without actual players');
let initial = enterPage('talks-fr.html',2,'true');
assert.equal(panel.open,true,'first page with players prompts');
assert.equal(initial.every(x=>x.mounted.children.length===0),true);
close.click();
assert.equal(panel.open,false);
assert.equal(JSON.parse(localStorage.getItem(key)).mode,'decline');
let afterRefusal=enterPage('these.html',1,'true');
assert.equal(panel.open,false,'choice persists across languages');
assert.equal(afterRefusal[0].mounted.children.length,0);
manage.click(); allow.click();
assert.equal(afterRefusal[0].mounted.children.length,1);
enterPage('index.html',0,'false');
assert.equal(panel.open,false,'home remains unobstructed with stored consent');
let afterAllow=enterPage('talks.html',2,'true');
assert.equal(panel.open,false);
assert.equal(afterAllow.every(x=>x.mounted.children.length===1),true);
withdraw.click();
assert.equal(afterAllow.every(x=>x.mounted.children.length===0),true);
assert.equal(JSON.parse(localStorage.getItem(key)).mode,'decline');
console.log("PASS contextual prompt runtime: plain pages, first media page, dismissal, bilingual persistence, explicit settings and withdrawal");
