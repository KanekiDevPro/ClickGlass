import test from 'node:test';import assert from 'node:assert/strict';
import {defaults,toConfig,normalizeProfile} from '../frontend/model.js';
test('inactive count cannot block duration',()=>assert.equal(toConfig({...defaults,count:0,mode:'duration'}).count,defaults.count));
test('inactive hold cannot block single',()=>assert.equal(toConfig({...defaults,hold:0,kind:'single'}).hold_ms,defaults.hold));
test('inactive gap, coordinates, duration do not block a cursor count',()=>{const c=toConfig({...defaults,gap:0,x:'',y:'',duration:0});assert.equal(c.x,0);assert.equal(c.duration_s,defaults.duration);});
test('lock intention persists but target handle never persists',()=>{const p=normalizeProfile({name:'Protected',values:{...defaults,target:{handle:7,pid:8,title:'Transient'},lockWindow:true}});assert.equal(p.values.lockWindow,true);assert.equal(p.values.target,null);assert.throws(()=>toConfig(p.values),/invalidTarget/);});
test('fixed and sequence topology signatures persist separately',()=>{const p=normalizeProfile({name:'Topology',values:{...defaults,position:'fixed',pointConfirmed:true,fixedLayout:'[{"left":0,"top":0,"right":1000,"bottom":900,"dpi":96}]',sequenceLayout:'[{"left":0,"top":0,"right":1000,"bottom":900,"dpi":120}]'}});assert.notEqual(p.values.fixedLayout,p.values.sequenceLayout);assert.ok(p.values.fixedLayout);});
