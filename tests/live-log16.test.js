import test from 'node:test';
import assert from 'node:assert/strict';
const create = async options => (await import('../frontend/live-log.js')).createLiveLog(options);
function memory(initial={}) {
 const values = new Map(Object.entries(initial));
 return {getItem:k=>values.get(k)??null, setItem:(k,v)=>values.set(k,v), removeItem:k=>values.delete(k),values};
}
const key='clickglass.live-log.v1';
test('bounded chronological entries are persisted and isolated from app vault',async()=>{
 let time=Date.UTC(2026,11,28);
 const storage=memory({'clickglass.vault.v2':'unchanged'});
 const log=await create({storage,now:()=>time,limit:3});
 for(const name of ['ready','running','paused','complete']) {time += 6000;log.add(name);}
 assert.deepEqual(log.list().map(e=>e.key),['complete','paused','running']);
 assert.equal(log.list()[0].at,new Date(time).toISOString());
 assert.equal(storage.getItem('clickglass.vault.v2'),'unchanged');
 assert.deepEqual((await create({storage,limit:3})).list(),log.list());
});
test('raw values are never stored or copied, including unknown reasons',async()=>{
 const storage=memory();
 const log=await create({storage,now:()=>Date.UTC(2026,11,28)});
 const secret='C:/Users/Private/secret.txt window title: location 440,100';
 log.add(secret,'error');log.add({title:secret,coords:[440,100]},'warn');
 const result=JSON.stringify(log.list())+storage.getItem(key)+log.format();
 assert.doesNotMatch(result,/Private|secret|title|440|coords/);
 assert.ok(log.list().every(e=>e.key==='unknown'));
});
test('repeat reports coalesce, distinct transitions and severity filter remain',async()=>{
 const storage=memory();let time=1000000000000;
 const log=await create({storage,now:()=>time});
 log.add('bounds');time+=200;log.add('bounds');time+=1000;log.add('bounds');
 assert.equal(log.list().length,1);
 assert.equal(log.list()[0].count,3);
 assert.equal(log.list()[0].lastAt,new Date(time).toISOString());
 log.add('running');log.add('bounds');
 assert.equal(log.list('error').length,2);
 assert.equal(log.list('info').length,1);
 assert.match(log.format('error',k=>k==='bounds'?'Outside display':k),/Outside display/);
 assert.doesNotMatch(log.format('error'),/running/);
});
test('observer reports actual state transitions including silent failed sessions; polls do not duplicate',async()=>{
 const log=await create({storage:memory(),now:()=>Date.UTC(2026,11,28)});
 const state={phase:'idle',safety:true,selecting:false,session_id:0,reason:''};
 assert.equal(log.observe(state,false,false),false);
 assert.equal(log.list().length,0);
 assert.equal(log.observe(state,true,true),true);
 assert.equal(log.observe({...state,actions:5},true,true),false);
 log.observe({...state,phase:'running',session_id:1},true,true);
 log.observe({...state,phase:'failed',session_id:1,reason:'targetLost'},true,true);
 assert.equal(log.observe({...state,phase:'failed',session_id:1,reason:'targetLost',actions:3},true,true),false);
 assert.deepEqual(log.list('error').map(e=>e.key),['targetLost']);
 assert.equal(log.observe(state,false,true),true);
 assert.equal(log.observe(state,false,true),false);
 assert.ok(log.list('error').some(e=>e.key==='unknownStop'));
});
test('malformed storage, extra fields, quota failure, and clear are safe',async()=>{
 const at='2026-12-28T14:00:00.000Z';
 const storage=memory({[key]:JSON.stringify([{key:'bounds',level:'error',at,lastAt:at,count:1,secret:'secret-data'},{key:'path/private',level:'error',at,lastAt:at,count:1},{key:'input',level:'error',at:'secret',lastAt:at,count:1}])});
 const log=await create({storage});
 assert.deepEqual(log.list(),[{key:'bounds',level:'error',at,lastAt:at,count:1}]);
 log.add('running');assert.doesNotMatch(storage.getItem(key),/secret|private/);
 log.clear();assert.deepEqual((await create({storage})).list(),[]);
 const broken={getItem(){throw Error('denied')},setItem(){throw Error('quota')},removeItem(){throw Error('denied')}};
 const transient=await create({storage:broken});
 assert.equal(transient.add('input'),true);assert.equal(transient.list().length,1);transient.clear();assert.deepEqual(transient.list(),[]);
 const malformed=await create({storage:memory({[key]:'invalid JSON'})});assert.deepEqual(malformed.list(),[]);
});
test('returns detached entries, filters warnings, and does not fabricate a preview engine connection',async()=>{
 const log=await create({storage:memory()});
 log.add('displayChanged');const row=log.list()[0];row.key='modified';
 assert.equal(log.list('warn')[0].key,'displayChanged');
 log.observe({phase:'running'},true,false);assert.equal(log.list().length,1);
});
