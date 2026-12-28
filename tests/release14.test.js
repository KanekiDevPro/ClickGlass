import test from 'node:test';
import assert from 'node:assert/strict';
import * as m from '../frontend/model.js';
test('only bundled fonts and safe legacy migration',()=>{
 assert.deepEqual(m.fonts,['estedad','vazirmatn']);
 assert.equal(m.migrateFont('pinar'),'estedad');
 assert.equal(m.migrateFont('vazir'),'vazirmatn');
 assert.equal(m.migrateFont('invalid'),'estedad');
});
test('five ready presets are bounded and validate',()=>{
 assert.equal(m.presets.length,5);
 for(const preset of m.presets){
  const v=m.presetValues(preset.id);
  const c=m.toConfig(v);
  assert.equal(c.mode,'count'); assert.ok(c.count<=100);
  assert.equal(c.target,null); assert.equal(c.position,'cursor');
  assert.equal(c.test_mode,false); assert.ok(c.delay_s>=3);
 }
 assert.throws(()=>m.presetValues('invalid'));
});
