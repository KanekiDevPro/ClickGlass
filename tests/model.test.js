import test from 'node:test';import assert from 'node:assert/strict';
import {defaults,intervalFrom,toConfig,normalizeProfile,translations,measuredRate,normalizeBackup,hotkeyFromEvent,profileMutation,progressFor,phaseFor} from '../frontend/model.js';
test('unit conversion exact',()=>{assert.equal(intervalFrom('cps',20),50);assert.equal(intervalFrom('ms',500),500);assert.equal(intervalFrom('s',2.5),2500);assert.equal(intervalFrom('min',.5),30000);});
test('unsafe values rejected',()=>{for(const x of [0,101,-1,NaN,Infinity,''])assert.throws(()=>intervalFrom('cps',x));assert.throws(()=>intervalFrom('min',11));});
test('fixed points and gesture validation',()=>{for(const bad of [{count:0},{mode:'duration',duration:3601},{delay:0},{position:'fixed',x:0.2},{button:'bad'},{kind:'long',rate:100,hold:1000},{kind:'double',rate:100,gap:100},{position:'sequence',points:[]}])assert.throws(()=>toConfig({...defaults,...bad}));});
test('bounded sequence serializes all points',()=>{const c=toConfig({...defaults,position:'sequence',points:[{x:-20,y:4},{x:100,y:80}]});assert.equal(c.points.length,2);assert.equal(c.points[0].x,-20);});
test('profile does not keep ephemeral target handles or simulation flag',()=>{const p=normalizeProfile({name:'Test',values:{...defaults,target:{handle:2,pid:5,title:'target'},testMode:true,lockWindow:true}});assert.equal(p.values.target,null);assert.equal(p.values.testMode,false);assert.equal(p.values.lockWindow,true);});
test('invalid profile rejected',()=>assert.equal(normalizeProfile({name:'X',values:{...defaults,rate:0}}),null));
test('duplicate name must be confirmed',()=>{const p={name:'A',values:defaults};assert.throws(()=>profileMutation([p],p,false),/duplicate/);assert.equal(profileMutation([p],p,true).length,1);});
test('invalid backup rejected rather than silently replacing data',()=>{assert.throws(()=>normalizeBackup({version:2,profiles:[{name:'bad',values:{rate:0}}]}));assert.equal(normalizeBackup({version:2,profiles:[{name:'A',values:defaults}],settings:defaults}).profiles.length,1);});
test('keyboard shortcuts reserve F7 and F8 and require modifiers for letters',()=>{assert.equal(hotkeyFromEvent({code:'F8'}),null);assert.equal(hotkeyFromEvent({code:'KeyA'}),null);assert.equal(hotkeyFromEvent({code:'KeyA',ctrlKey:true,altKey:true}),'Ctrl+Alt+A');assert.equal(hotkeyFromEvent({code:'F6'}),'F6');});
test('translation keys match',()=>assert.deepEqual(Object.keys(translations.fa).sort(),Object.keys(translations.en).sort()));
test('measured rate avoids phantom cps',()=>{assert.equal(measuredRate(1,1),0);assert.equal(measuredRate(20,1900),10);});
test('complete is not manual stop and unconfirmed connection is unknown',()=>{assert.equal(phaseFor({phase:'idle',reason:'complete'},true),'completed');assert.equal(phaseFor({phase:'idle',reason:'userStop'},true),'stopped');assert.equal(phaseFor({phase:'running'},false),'unknownState');});
test('count progress uses immutable session config',()=>assert.equal(progressFor({session_config:{mode:'count',count:20},actions:5,phase:'running'}),25));
test('letter F cannot accidentally become a bare global shortcut',()=>assert.equal(hotkeyFromEvent({code:'KeyF'}),null));

test('appearance backup supports Liquid Glass and both bundled font choices',()=>{
 for(const font of ['estedad','vazirmatn']){
   const b=normalizeBackup({version:2,profiles:[],settings:defaults,prefs:{theme:'liquid',font,scale:110,motion:false}});
   assert.deepEqual(b.prefs,{theme:'liquid',font,scale:110,motion:false});
 }
});
test('unknown appearance values are ignored without altering valid profile data',()=>{
 const b=normalizeBackup({version:2,profiles:[],settings:defaults,prefs:{theme:'not-a-theme',font:'random',scale:999,motion:'yes'}});
 assert.deepEqual(b.prefs,{});
 assert.equal(b.settings.rate,10);
});

test('display schematic preserves negative coordinates and rejects monitor gaps',async()=>{
 const {pointOnDisplays,displayMap}=await import('../frontend/model.js');
 const monitors=[{left:-1920,top:0,right:0,bottom:1080,dpi:96},{left:0,top:100,right:2560,bottom:1540,dpi:144}];
 assert.equal(pointOnDisplays({x:-1,y:10},monitors),true);
 assert.equal(pointOnDisplays({x:100,y:0},monitors),false);
 assert.equal(pointOnDisplays({x:2560,y:100},monitors),false);
 assert.deepEqual(displayMap([{x:-1920,y:0},{x:2559,y:1539}],monitors).bounds,{left:-1920,top:0,right:2560,bottom:1540});
});
