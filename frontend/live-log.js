const storageKey='clickglass.live-log.v1';
const severities={
 info:new Set('ready countdown running paused stopping completed stopped connected safe preview selecting previewing captureDone captureCancelled pointEdited shortcutSet settingsSaved saved loaded deleted restored backupReady imported profileImported historyCleared complete userStop noticeRun noticeStop shortcutRecording presetLoaded diagnosticCopied backgroundSaved backgroundLoaded backgroundCleared backgroundRemoved appearanceReset appearanceRestored logCleared logCopied pinEnabled pinDisabled'.split(' ')),
 warn:new Set('displayChanged layoutConfirm pointUnconfirmedError captureUnavailable captureTimeout duplicate profileEmpty profileLimit timeout stale busy noStart diagnosticManual invalidPoints rateError holdError gapError coordError countError durationError delayError gestureTiming invalidTarget invalid backgroundTooLarge backgroundSize backgroundType backgroundDimensions backgroundChooseHint'.split(' ')),
 error:new Set('failed unknownState unknownStop connectionLost offline unknown storageError backupError safety hotkey input own bounds targetLost displayUnavailable previewUnavailable screenPickerUnavailable testLimit unsupported backgroundError backgroundDecode backgroundStorage backgroundEncode backgroundInvalid shortcutFailed'.split(' '))
};
const trusted=new Map(Object.entries(severities).flatMap(([level,keys])=>[...keys].map(key=>[key,level])));
const levels=new Set(['info','warn','error']);
function safeEvent(key){
 if(key==='targetFocus')return 'targetLost';
 if(key==='cancelled')return 'captureCancelled';
 return typeof key==='string'&&trusted.has(key)?key:'unknown';
}
function defaultStorage(){try{return globalThis.localStorage;}catch{return null;}}
function iso(value){
 if(typeof value!=='string'||value.length!==24)return false;
 try{return new Date(value).toISOString()===value;}catch{return false;}
}
function cleanEntry(value){
 if(!value||!trusted.has(value.key)||!levels.has(value.level)||!iso(value.at)||!iso(value.lastAt)||value.lastAt<value.at||!Number.isSafeInteger(value.count)||value.count<1||value.count>1000000)return null;
 return {key:value.key,level:value.level,at:value.at,lastAt:value.lastAt,count:value.count};
}
export function createLiveLog({storage=defaultStorage(),now=Date.now,limit=200}={}){
 const cap=Number.isSafeInteger(limit)?Math.max(1,Math.min(200,limit)):200;
 let entries=[];
 try{
  const raw=storage?.getItem(storageKey);
  const parsed=raw&&raw.length<=256000?JSON.parse(raw):[];
  if(Array.isArray(parsed))entries=parsed.map(cleanEntry).filter(Boolean).sort((a,b)=>b.lastAt.localeCompare(a.lastAt)).slice(0,cap);
 }catch{}
 let lastConnection=null,lastSafety=null,lastPhase=null,lastSession=null;
 function persist(){try{storage?.setItem(storageKey,JSON.stringify(entries));}catch{}}
 function date(){
  try{return new Date(now()).toISOString();}catch{return new Date().toISOString();}
 }
 function add(event,level){
  const key=safeEvent(event);
  const severity=levels.has(level)?level:trusted.get(key);
  const at=date(),previous=entries[0];
  const gap=previous?Date.parse(at)-Date.parse(previous.lastAt):Infinity;
  // Coalesce successive reports of the same event (including poll + toast).
  if(previous?.key===key&&previous.level===severity&&gap>=0&&gap<=5000){
   previous.lastAt=at;
   previous.count=Math.min(1000000,previous.count+1);
  }else entries=[{key,level:severity,at,lastAt:at,count:1},...entries].slice(0,cap);
  persist();return true;
 }
 function observe(state,connected,native=true){
  if(!native)return false;
  let changed=false;
  if(!connected){
   if(lastConnection===true)changed=add('unknownStop','error');
   lastConnection=false;lastPhase=null;lastSafety=null;lastSession=null;
   return changed;
  }
  if(lastConnection!==true)changed=add('connected');
  lastConnection=true;
  if(!state||typeof state!=='object')return changed;
  if(typeof state.safety==='boolean'&&lastSafety!==state.safety){
   if(!state.safety)changed=add('safety','error');
   else if(lastSafety===false)changed=add('safe');
   lastSafety=state.safety;
  }
  let key;
  if(state.selecting===true)key='selecting';
  else if(state.phase==='failed')key=safeEvent(state.reason||'failed');
  else if(state.phase==='idle')key=state.reason?safeEvent(state.reason):'ready';
  else if(['countdown','running','paused','stopping'].includes(state.phase))key=state.phase;
  else return changed;
  const phase=state.phase,session=Number.isSafeInteger(state.session_id)?state.session_id:null;
  const current=phase+':'+key;
  if(current!==lastPhase||session!==lastSession){
   if(key!=='ready'||state.safety!==false)changed=add(key,phase==='failed'?'error':undefined);
   lastPhase=current;lastSession=session;
  }
  return changed;
 }
 function list(filter='all'){return entries.filter(e=>filter==='all'||e.level===filter).map(e=>({...e}));}
 function format(filter='all',translate=k=>k){
  return list(filter).map(e=>{
   const message=String(translate(e.key)??e.key);
   const repeated=e.count>1?' x'+e.count+' (last '+e.lastAt+')':'';
   return '['+e.at+'] '+e.level.toUpperCase()+' '+e.key+(message===e.key?'':': '+message)+repeated;
  }).join('\n');
 }
 function clear(){entries=[];persist();}
 return Object.freeze({add,observe,list,format,clear});
}
