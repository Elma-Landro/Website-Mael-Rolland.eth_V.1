const assert=require("node:assert/strict"); let mounts=0, clearCalls=0, observer;
function element(){return {hidden:false,handlers:{},focus(){},addEventListener(n,fn){this.handlers[n]=fn},click(){this.handlers.click?.()}}}
const load=element(), decline=element(), stop=element(), heading=element();stop.hidden=true;
const mounted={children:[],replaceChildren(...args){this.children=args;if(args.length)mounts++;else clearCalls++;}};
const template={content:{cloneNode(){return {frame:true}}}};
const box={open:false,firstElementChild:heading,handlers:{},querySelector(s){return {"[data-media-load]":load,"[data-media-decline]":decline,"[data-media-stop]":stop,".vitrine-media-mounted":mounted,template}[s]},addEventListener(n,fn){this.handlers[n]=fn}};
global.document={querySelectorAll(){return [box]}};
global.MutationObserver=class{constructor(fn){observer=fn}observe(){}};

const fs=require("node:fs");const source=fs.readFileSync(process.argv[2]||"scripts/vitrine_legal.py","utf8");const script=source.split('JS = """<script>')[1].split('</script>"""')[0];eval(script);
assert.equal(mounts,0);box.open=true;box.handlers.toggle();assert.equal(mounts,0);decline.click();assert.equal(mounts,0);box.open=true;load.click();assert.equal(mounts,1);stop.click();assert.equal(mounted.children.length,0);load.click();heading.click();assert.equal(mounted.children.length,0);load.click();box.open=false;box.open=true;observer([{oldValue:""},{oldValue:null}]);assert.equal(mounted.children.length,0);assert.equal(load.hidden,false);console.log("PASS runtime consent: no mount before click, decline, load, revoke, immediate close/reopen");