const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
let Panel;
global.HTMLElement = class {};
global.customElements = {get:()=>undefined,define:(name,cls)=>{Panel=cls}};
vm.runInThisContext(fs.readFileSync(path.join(__dirname,'../custom_components/cbbo_waste_collection/frontend/cbbo-panel.js'),'utf8'));
const p = Object.create(Panel.prototype);
p.t=(key,args)=>key+(args?' '+args.time:'');
p.fmtDate=(value)=>value;
const center={
    closures:['2026-12-25','2026-12-26','2027-01-01','2027-01-06'],
    periods:[{start:'11-01',end:'03-31',schedule:{
        '0':['14:00-17:00'],'1':['09:00-12:00'],'2':['14:00-17:00'],
        '3':['09:00-12:00'],'4':['14:00-17:00'],'5':['09:00-12:00','14:00-17:00'],'6':[]
    }}]
};
assert.equal(p.centerStatus(center,new Date(2026,11,24,10)).open,true);
for(const day of [25,26]){
    const s=p.centerStatus(center,new Date(2026,11,day,15));
    assert.equal(s.open,false);
    assert.deepEqual(s.slots,[]);
    assert.equal(s.label,'2026-12-28 · 14:00');
}
assert.equal(p.centerStatus(center,new Date(2026,11,24,13)).label,'2026-12-28 · 14:00');
assert.equal(p.centerStatus(center,new Date(2027,0,1,15)).open,false);
assert.equal(p.centerStatus(center,new Date(2027,0,6,15)).open,false);
assert.equal(p.centerStatus(center,new Date(2026,11,28,15)).open,true);
console.log('Center status regression checks passed');
const visano={closures:[],periods:[
  {start:'01-01',end:'12-31',effective_until:'2026-12-31',schedule:{'1':['10:00-13:00']}},
  {start:'01-01',end:'12-31',effective_from:'2027-01-01',schedule:{'3':['09:00-13:00']}}
]};
assert.deepEqual(p.centerSlots(visano,new Date(2026,11,29)),['10:00-13:00']);
assert.deepEqual(p.centerSlots(visano,new Date(2027,0,5)),[]);
assert.deepEqual(p.centerSlots(visano,new Date(2027,0,7)),['09:00-13:00']);
