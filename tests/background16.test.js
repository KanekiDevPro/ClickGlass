import test from 'node:test';
import assert from 'node:assert/strict';
import {inspectBackground, prepareBackground, loadBackground, saveBackground, clearBackground, BACKGROUND_LIMITS} from '../frontend/background.js';

const pngHeader = (width, height) => {
  const b = Buffer.alloc(45);
  b.set([137,80,78,71,13,10,26,10]);
  b.writeUInt32BE(13,8); b.write('IHDR',12);
  b.writeUInt32BE(width,16); b.writeUInt32BE(height,20);
  b.set([8,2,0,0,0],24);
  b.writeUInt32BE(0,33); b.write('IDAT',37);
  return b;
};
const jpegHeader = (width,height) => {
  const b=Buffer.from([0xff,0xd8,0xff,0xe0,0,4,0,0,0xff,0xc0,0,11,8,0,0,0,0,1,1,0x11,0,0xff,0xd9]);
  b.writeUInt16BE(height,13); b.writeUInt16BE(width,15); return b;
};
const webpHeader = (width,height,flags=0) => {
  const b=Buffer.alloc(30); b.write('RIFF');b.writeUInt32LE(22,4);b.write('WEBP',8);b.write('VP8X',12);b.writeUInt32LE(10,16);b[20]=flags;
  b.writeUIntLE(width-1,24,3);b.writeUIntLE(height-1,27,3);
  return b;
};
const memoryStorage=()=>{const map=new Map();return {setItem:(k,v)=>map.set(k,v),getItem:k=>map.get(k)??null,removeItem:k=>map.delete(k),map};};
const storedJPEG=()=>({dataUrl:'data:image/jpeg;base64,'+jpegHeader(640,480).toString('base64'),width:640,height:480});
test('background input is identified by bytes, not caller MIME type', () => {
  assert.deepEqual(inspectBackground(pngHeader(1200,800)), {type:'image/png',width:1200,height:800});
  assert.deepEqual(inspectBackground(jpegHeader(900,700)), {type:'image/jpeg',width:900,height:700});
  assert.deepEqual(inspectBackground(webpHeader(1024,768)), {type:'image/webp',width:1024,height:768});
});
test('untrusted image input is bounded before decoding', () => {
  assert.equal(BACKGROUND_LIMITS.inputBytes,5*1024*1024);
  assert.throws(()=>inspectBackground(new Uint8Array(BACKGROUND_LIMITS.inputBytes+1)),/backgroundSize/);
  for(const pair of [[0,100],[8193,100],[5000,5000]]) assert.throws(()=>inspectBackground(pngHeader(...pair)),/backgroundDimensions/);
  assert.throws(()=>inspectBackground(jpegHeader(9000,100)),/backgroundDimensions/);
  assert.throws(()=>inspectBackground(webpHeader(6000,5000)),/backgroundDimensions/);
});
test('untrusted SVG, HTML, remote URLs, and corrupt or animated images are rejected',async()=>{
  for(const b of [Buffer.from('<svg xmlns="http://www.w3.org/2000/svg"/>'),Buffer.from('https://example.com/x.png'),Buffer.from([137,80,78,71,13,10,26,10]),webpHeader(640,480,2)]) assert.throws(()=>inspectBackground(b),/background(?:Type|Decode)/);
  await assert.rejects(()=>prepareBackground('https://example.com/a.png'),/backgroundType/);
  await assert.rejects(()=>prepareBackground([1,256,3]),/backgroundType/);
  const sparse=Array.from(pngHeader(1,1));delete sparse[29];
  await assert.rejects(()=>prepareBackground(sparse),/backgroundType/);
  await assert.rejects(()=>prepareBackground(new Blob(['<svg/>'],{type:'image/png'})),/backgroundType/);
});
test('background persistence is separate; unsafe records never replace the previous value', () => {
  const store=memoryStorage(), good=storedJPEG();
  store.setItem('clickglass.vault.v2','untouched');
  assert.equal(loadBackground(store),null);
  saveBackground(good,store);
  assert.deepEqual(loadBackground(store),good);
  for(const x of [
    {dataUrl:'https://example.com/picture.jpg',width:640,height:480},
    {dataUrl:'data:image/svg+xml;base64,PHN2Zy8+',width:640,height:480},
    {...good,width:999},
    {...good,dataUrl:'data:image/jpeg;base64,'+'A'.repeat(BACKGROUND_LIMITS.outputChars)}
  ]) assert.throws(()=>saveBackground(x,store),/backgroundInvalid/);
  assert.deepEqual(loadBackground(store),good);
  clearBackground(store);
  assert.equal(loadBackground(store),null);
  assert.equal(store.getItem('clickglass.vault.v2'),'untouched');
});
test('invalid or unavailable background storage is handled explicitly', () => {
  const store=memoryStorage();
  saveBackground(storedJPEG(),store);
  for(const k of store.map.keys())store.map.set(k,'{"dataUrl":"https://example.com"}');
  assert.equal(loadBackground(store),null);
  const noStorage={getItem:()=>{throw Error('test')},setItem:()=>{throw Error('test')},removeItem:()=>{throw Error('test')}};
  assert.equal(loadBackground(noStorage),null);
  assert.throws(()=>saveBackground(storedJPEG(),noStorage),/backgroundStorage/);
  assert.throws(()=>clearBackground(noStorage),/backgroundStorage/);
});
