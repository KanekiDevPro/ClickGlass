import {createLiveLog} from './live-log.js';
import {prepareBackground,saveBackground,loadBackground,clearBackground} from './background.js';
import {defaults,themes,fonts,migrateFont,presets,presetValues,intervalFrom,rateStep,toConfig,normalizeProfile,profileMutation,normalizeBackup,runSummary,profileEnvelope,parseProfileEnvelope,diagnosticReport,hotkeyFromEvent,measuredRate,phaseFor,progressFor,translations,pointOnDisplays,displayMap} from './model.js';
const $=id=>document.getElementById(id);
const liveLog=createLiveLog();let backdrop=loadBackground(),settingsTab='theme';
for(const card of document.querySelectorAll('.page-card')){const body=document.createElement('div');body.className='panel-body';while(card.firstChild)body.append(card.firstChild);card.append(body);}
const native=Boolean(window.__TAURI__?.core?.invoke);
const invoke=(name,args={})=>native?window.__TAURI__.core.invoke(name,args):Promise.reject('unsupported');
const loadRaw=()=>{try{return JSON.parse(localStorage.getItem('clickglass.vault.v2'))??{};}catch{return{};}};
let vault=loadRaw();
const read=(key,fallback)=>{try{return vault[key]??JSON.parse(localStorage.getItem('clickglass.'+key))??fallback;}catch{return fallback;}};
const writeMany=updates=>{try{const next={...vault,...updates};localStorage.setItem('clickglass.vault.v2',JSON.stringify(next));vault=next;return true;}catch{notify('storageError',true);return false;}};
const write=(key,v)=>writeMany({[key]:v});
const storedPrefs=read('prefs.v2',{})??{};
const appearanceMigration=storedPrefs.appearanceV2!==true;
let prefs={theme:'liquid',material:'tinted',language:'fa',font:'estedad',scale:100,backgroundMode:'theme',backgroundFit:'cover',backgroundDim:55,backgroundBlur:6,topmost:false,tray:false,notice:true,motion:true,...storedPrefs,appearanceV2:true};
delete prefs.compact;if(!['theme','mist','ocean','dusk','graphite','plain','image'].includes(prefs.backgroundMode)||prefs.backgroundMode==='image'&&!backdrop)prefs.backgroundMode='theme';if(!['cover','contain'].includes(prefs.backgroundFit))prefs.backgroundFit='cover';if(!Number.isInteger(prefs.backgroundDim)||prefs.backgroundDim<35||prefs.backgroundDim>80)prefs.backgroundDim=55;if(!Number.isInteger(prefs.backgroundBlur)||prefs.backgroundBlur<0||prefs.backgroundBlur>24)prefs.backgroundBlur=6;
if(!['clear','tinted'].includes(prefs.material))prefs.material='tinted';
if(appearanceMigration){if(prefs.theme==='obsidian')prefs.theme='liquid';}
if(!themes.includes(prefs.theme))prefs.theme='liquid';if(!['fa','en'].includes(prefs.language))prefs.language='fa';if(![90,100,110,120].includes(prefs.scale))prefs.scale=100;prefs.font=migrateFont(prefs.font);if(typeof prefs.motion!=='boolean')prefs.motion=true;
const oldProfiles=read('profiles.v2',read('profiles',[]));let profiles=(Array.isArray(oldProfiles)?oldProfiles:[]).map(normalizeProfile).filter(Boolean).slice(0,100);
let state={phase:'idle',actions:0,physical_clicks:0,elapsed_ms:0,remaining_ms:0,reason:'',safety:false,armed:false,revision:0,session_id:0,session_config:null,in_action:false,selecting:false};
let connected=false,revision=0,pending=false,capturing=false,recording=false,active=false,page='workspace',valid=false,hotkey='F6',captureSerial=0,windowTarget=null,points=[],lastTerminal=0,runNoticeId=0,undo=null,deleting=false,unit='cps',syncChain=Promise.resolve(),lastError='',toastTimer;
let displays=[],layoutKey='',fixedLayout='',sequenceLayout='',layoutStale=false,pointConfirmed=false,pickId=null,pickPurpose='',pickTimed=false,livePoint=null,captureHasHotkey=false,lastDisplayPoll=0;
let tutorialOpen=false,tutorialIndex=0,tourPlaceFrame=0,tourPriorPage="workspace";let history=read('history.v2',[]);if(!Array.isArray(history))history=[];history=history.filter(h=>h&&typeof h==='object'&&typeof h.at==='string'&&Number.isFinite(h.actions)&&Number.isFinite(h.elapsed)).slice(0,200);
let fileBusy=false;
let recordPromise=null,recordId=null,recordEnding=false;
let lastValidation='';const nativePrefBusy=new Set();
const t=k=>translations[prefs.language][k]??translations[prefs.language].unknown;
const fmt=n=>new Intl.NumberFormat(prefs.language==='fa'?'fa-IR':'en-US',{maximumFractionDigits:0}).format(n);
const fmtTime=ms=>{const s=Math.floor(Math.max(0,ms)/1000);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const radioNames=['button','kind','position','mode'];
const selected=n=>document.querySelector('input[name="'+n+'"]:checked')?.value;
function notify(key,error=false,record=true){
 if(record){liveLog.add(key,error?'error':undefined);renderLogs();}
 clearTimeout(toastTimer);$('toast').hidden=false;$('toast').dataset.key=key;$('toast').textContent=t(key);$('toast').classList.toggle('error',error);
 toastTimer=setTimeout(()=>{$('toast').hidden=true;},error?6500:3300);
}
function setPref(key,val){const next={...prefs,[key]:val};if(!write('prefs.v2',next))return false;prefs=next;applyPrefs();return true;}
const themeMeta=[
 ['liquid','themeLiquid','themeLiquidDesc','linear-gradient(143deg,#243654 4%,#6683ac 48%,#7859a2 75%,#1b2c49)','#d8edff','#e4eaff'],
 ['obsidian','themeObsidian','themeObsidianDesc','linear-gradient(130deg,#0a0b0f,#373340)','#b9a5ff','#cbc3e0'],
 ['arctic','themeArctic','themeArcticDesc','linear-gradient(130deg,#eaf2ff,#b6d1ea)','#315eab','#506d94'],
 ['aurora','themeAurora','themeAuroraDesc','linear-gradient(130deg,#0e2437,#297c78)','#89ecdf','#c8f7f3'],
 ['crimson','themeCrimson','themeCrimsonDesc','linear-gradient(130deg,#160b10,#6d2937)','#f1a4a9','#f6dddf'],
 ['oled','themeOled','themeOledDesc','linear-gradient(130deg,#000,#242424)','#eee','#ccc']
];
function applyPrefs(){const d=document.documentElement;d.lang=prefs.language;d.dir=prefs.language==='fa'?'rtl':'ltr';d.dataset.theme=prefs.theme;d.dataset.material=prefs.material;d.dataset.font=prefs.font;d.dataset.motion=String(prefs.motion);d.style.setProperty('--scale',String(prefs.scale/100));d.dataset.scale=String(prefs.scale);
 document.querySelectorAll('[data-i18n]').forEach(el=>el.textContent=t(el.dataset.i18n));
 $('lang').textContent=prefs.language==='fa'?'EN':'FA';$('languagePref').value=prefs.language;$('font').value=prefs.font;$('scale').value=prefs.scale;
 for(const k of ['topmost','tray','notice','motion'])$(k).checked=Boolean(prefs[k]);
 $('profileName').placeholder=t('profileName');$('pinToggle').title=t(prefs.topmost?'unpinWindow':'pinWindow');$('pinToggle').setAttribute('aria-label',$('pinToggle').title);$('pinToggle').setAttribute('aria-pressed',String(prefs.topmost));$('pinToggle').disabled=!native||nativePrefBusy.has('topmost');
 $('rate').setAttribute('aria-label',t('rate'));for(const [id,key] of [['rateMinus','rateDecrease'],['ratePlus','rateIncrease']]){$(id).title=t(key);$(id).setAttribute('aria-label',t(key));}$('rateMode').setAttribute('aria-label',t('interval'));$('speedSlider').setAttribute('aria-label',t('rate'));
 renderThemes();renderPresets();renderProfiles();renderHistory();renderBackground();renderLogs();if(recording)$('recordHotkey').textContent=t('shortcutCancel');updateForm();renderStatus();requestAnimationFrame(updateLens);if(tutorialOpen)renderTutorial();if(!$('toast').hidden)$('toast').textContent=t($('toast').dataset.key);
}
function renderBackground(){
 const mode=prefs.backgroundMode,layer=$('personalBackdrop'),image=mode==='image'&&backdrop;
 layer.hidden=mode==='theme'||mode==='image'&&!backdrop;layer.dataset.mode=mode;layer.style.backgroundImage=image?'url("'+backdrop.dataUrl+'")':'';layer.style.backgroundSize=prefs.backgroundFit;
 layer.style.setProperty('--photo-dim',prefs.backgroundDim+'%');layer.style.setProperty('--photo-blur',prefs.backgroundBlur+'px');
 $('backgroundChoice').value=mode;
 $('backgroundSwatches').setAttribute('aria-label',t('backgroundSelect'));
 for(const card of $('backgroundSwatches').querySelectorAll('[data-backdrop-key]')){
  const selected=card.dataset.backdropKey===mode;card.setAttribute('aria-pressed',String(selected));card.classList.toggle('selected',selected);
 }
 const preview=$('backgroundPreview');preview.hidden=!backdrop;preview.style.backgroundImage=backdrop?'url("'+backdrop.dataUrl+'")':'';preview.style.backgroundSize=prefs.backgroundFit;
 preview.style.setProperty('--photo-dim',prefs.backgroundDim+'%');preview.style.setProperty('--photo-blur',prefs.backgroundBlur+'px');
 $('useBackgroundPhoto').hidden=!backdrop||mode==='image';
 $('themeTab').classList.toggle('selected',settingsTab==='theme');$('themeTab').setAttribute('aria-pressed',String(settingsTab==='theme'));
 $('backgroundTab').classList.toggle('selected',settingsTab==='background');$('backgroundTab').setAttribute('aria-pressed',String(settingsTab==='background'));
 $('themesPane').hidden=settingsTab!=='theme';$('backgroundPane').hidden=settingsTab!=='background';
 $('backgroundFit').value=prefs.backgroundFit;$('backgroundDim').value=prefs.backgroundDim;$('backgroundBlur').value=prefs.backgroundBlur;$('dimValue').textContent=prefs.backgroundDim+'%';$('blurValue').textContent=prefs.backgroundBlur+' px';
 $('backgroundStatus').textContent=backdrop?t('backgroundReady')+' · \u2066'+backdrop.width+' × '+backdrop.height+'\u2069':t('backgroundChooseHint');
 document.querySelector('#backgroundPane .background-adjust').hidden=mode!=='image';
 for(const id of ['backgroundFit','backgroundDim','backgroundBlur'])$(id).disabled=mode!=='image';
}
$('themeTab').onclick=()=>{settingsTab='theme';renderBackground();};$('backgroundTab').onclick=()=>{settingsTab='background';renderBackground();};
function chooseBackdrop(mode){if(mode==='image'&&!backdrop){renderBackground();notify('backgroundChooseHint');$('pickBackground').focus();return;}setPref('backgroundMode',mode);}
$('backgroundChoice').onchange=()=>chooseBackdrop($('backgroundChoice').value);
$('backgroundSwatches').onclick=event=>{const choice=event.target.closest('[data-backdrop-key]');if(choice)chooseBackdrop(choice.dataset.backdropKey);};
$('useBackgroundPhoto').onclick=()=>chooseBackdrop('image');
$('liquidClear').onclick=()=>setPref('material','clear');$('liquidTinted').onclick=()=>setPref('material','tinted');
for(const k of ['backgroundFit','backgroundDim','backgroundBlur'])$(k).onchange=()=>setPref(k,k==='backgroundFit'?$(k).value:Number($(k).value));
for(const [k,out,unit,css] of [['backgroundDim','dimValue','%','--photo-dim'],['backgroundBlur','blurValue',' px','--photo-blur']])$(k).oninput=()=>{$(out).textContent=$(k).value+unit;$('personalBackdrop').style.setProperty(css,$(k).value+unit.replace(' ',''));$('backgroundPreview').style.setProperty(css,$(k).value+unit.replace(' ',''));};
async function acceptBackground(input){if(!input)return;try{const next=await prepareBackground(input);backdrop=saveBackground(next);setPref('backgroundMode','image');renderBackground();notify('backgroundSaved');updateButtons();}catch(e){notify(e.message??'backgroundInvalid',true);}}
$('pickBackground').onclick=async()=>{try{if(native){const bytes=await withFileDialog('pick_background');if(bytes)await acceptBackground(bytes);}else $('backgroundFile').click();}catch(e){notify(e.message??String(e),true);}};
$('backgroundFile').onchange=async()=>{const file=$('backgroundFile').files?.[0];$('backgroundFile').value='';await acceptBackground(file);};
$('removeBackground').onclick=()=>{try{clearBackground();backdrop=null;if(prefs.backgroundMode==='image')setPref('backgroundMode','theme');renderBackground();updateButtons();notify('backgroundRemoved');}catch(e){notify(e.message,true);}};
$('resetAppearance').onclick=async()=>{if(!await confirmDialog('appearanceResetConfirm'))return;const next={...prefs,theme:'liquid',material:'tinted',font:'estedad',scale:100,motion:true,backgroundMode:'theme',backgroundFit:'cover',backgroundDim:55,backgroundBlur:6};if(write('prefs.v2',next)){prefs=next;applyPrefs();notify('appearanceRestored');}};
function renderThemes(){
 const root=$('themes');root.replaceChildren();$('liquidMaterial').hidden=prefs.theme!=='liquid';for(const [id,key] of [['liquidClear','clear'],['liquidTinted','tinted']]){$(id).setAttribute('aria-pressed',String(prefs.material===key));$(id).classList.toggle('selected',prefs.material===key);}
 for(const [key,label,description,bg,accent,ink] of themeMeta){
  const active=prefs.theme===key,b=document.createElement('button');b.type='button';b.className='theme-choice'+(active?' selected':'');b.dataset.themeKey=key;b.setAttribute('aria-pressed',String(active));
  const sw=document.createElement('div');sw.className='swatch';sw.setAttribute('aria-hidden','true');sw.style.setProperty('--swatch',bg);sw.style.setProperty('--swaccent',accent);sw.style.setProperty('--swink',ink);
  const chrome=document.createElement('div');chrome.className='mini-chrome';chrome.append(document.createElement('i'),document.createElement('i'),document.createElement('i'));
  const panel=document.createElement('div');panel.className='mini-panel';const lines=document.createElement('div');lines.className='mini-lines';lines.append(document.createElement('i'),document.createElement('i'),document.createElement('i'));const meter=document.createElement('div');meter.className='mini-meter';panel.append(lines,meter);
  const strip=document.createElement('div');strip.className='mini-controls';strip.append(document.createElement('i'),document.createElement('i'),document.createElement('i'));
  sw.append(chrome,panel,strip);
  const info=document.createElement('div');info.className='theme-info';const line=document.createElement('div');line.className='theme-title';const n=document.createElement('strong');n.textContent=t(label);line.append(n);
  if(active){const indicator=document.createElement('span');indicator.className='theme-selected';indicator.textContent='✓ '+t('selectedTheme');line.append(indicator);}
  const desc=document.createElement('small');desc.textContent=t(description);info.append(line,desc);b.append(sw,info);
  b.onclick=()=>{if(setPref('theme',key))root.querySelector('[data-theme-key="'+key+'"]')?.focus({preventScroll:true})};root.append(b);
 }
}
function values(){const v={};for(const key of radioNames)v[key]=selected(key);for(const key of ['rate','x','y','count','duration','delay','hold','gap'])v[key]=$(key).value;return{...v,rateMode:$('rateMode').value,points:structuredClone(points),lockWindow:$('lockWindow').checked,target:windowTarget,testMode:false,pointConfirmed,fixedLayout,sequenceLayout};}
function applyValues(v){const b={...defaults,...v};for(const n of radioNames)for(const el of document.querySelectorAll('input[name="'+n+'"]'))el.checked=el.value===b[n];for(const n of ['rate','x','y','count','duration','delay','hold','gap'])$(n).value=b[n];
 $('rateMode').value=b.rateMode;unit=b.rateMode;points=Array.isArray(b.points)?structuredClone(b.points):[];windowTarget=null;pointConfirmed=!!b.pointConfirmed;fixedLayout=b.fixedLayout||'';sequenceLayout=b.sequenceLayout||'';$('lockWindow').checked=b.lockWindow===true;updateForm();}
function resetErrors(){for(const key of ['rateError','gestureError','targetError','limitError'])$(key).textContent='';}
const wideInspector=window.matchMedia('(min-width:936px) and (min-height:760px)');
function placeLocationInspector(){
 const inspector=$('locationInspector'),slot=$('locationSlot'),details=$('locationDetails');
 const useWide=wideInspector.matches,visible=selected('position')!=='cursor';
 const parent=useWide?inspector:slot;if(details.parentElement!==parent)parent.append(details);
 inspector.hidden=!useWide||!visible;slot.hidden=useWide||!visible;
}
wideInspector.addEventListener('change',()=>{placeLocationInspector();});
function updateForm(){
 placeLocationInspector();const v=values();layoutStale=native&&(v.position==='fixed'&&pointConfirmed&&(!layoutKey||fixedLayout!==layoutKey)||v.position==='sequence'&&points.length>0&&(!layoutKey||sequenceLayout!==layoutKey));$('unitLabel').textContent=({cps:'CPS',ms:'ms',s:'s',min:'min'})[v.rateMode]??'';
 $('gestureOptions').hidden=v.kind==='single';$('holdWrap').hidden=v.kind!=='long';$('gapWrap').hidden=v.kind!=='double';
 $('locationDetails').hidden=v.position==='cursor';$('followInfo').hidden=v.position!=='cursor';$('pointsBox').hidden=v.position!=='sequence';$('addPoint').hidden=v.position!=='sequence';
 $('confirmCoordinates').hidden=v.position!=='fixed';$('showPoint').hidden=v.position!=='fixed';$('confirmSequence').hidden=v.position!=='sequence'||!layoutStale;
 $('pointHeading').textContent=t(v.position==='sequence'?'pointListTitle':'pointSaved');$('captureLabel').textContent=t('keyboardPick');
 $('countWrap').hidden=v.mode!=='count';$('durationWrap').hidden=v.mode!=='duration';
 $('limitHint').textContent=v.mode==='continuous'?t('continuousHint'):v.kind==='double'?t('doubleHint'):'';
 $('selectWindow').hidden=!v.lockWindow;$('windowTimed').hidden=!v.lockWindow;$('selectWindow').textContent=t(windowTarget?'changeWindow':'chooseWindow');$('targetInfo').hidden=!v.lockWindow;$('targetInfo').textContent=v.lockWindow?(windowTarget?.title||t(windowTarget?'pointReady':'noWindow')):'';
 resetErrors();try{$('speedSlider').value=String(Math.max(1,Math.min(100,Math.round(1000/intervalFrom(v.rateMode,v.rate)))));}catch{}try{const c=toConfig(v);
 if(v.position!=='cursor'&&native&&!layoutKey)throw Error('displayUnavailable');
 if(v.position!=='cursor'&&layoutStale)throw Error(layoutWarning(v));
 if(v.position==='fixed'&&!pointConfirmed)throw Error('pointUnconfirmedError');
 if(native&&v.position==='fixed'&&!pointOnDisplays(v,displays))throw Error('bounds');
 if(native&&v.position==='sequence'&&!v.points.every(p=>pointOnDisplays(p,displays)))throw Error('bounds');
 valid=true;lastValidation='';$('speedSlider').value=String(Math.max(1,Math.min(100,Math.round(1000/c.interval_ms))));}
 catch(e){valid=false;const key=e.message;if(lastValidation!==key&&connected){liveLog.add(key);renderLogs();}lastValidation=key;const field=['rateError'].includes(key)?'rateError':['gestureTiming','holdError','gapError'].includes(key)?'gestureError':['coordError','invalidPoints','invalidTarget','pointUnconfirmedError','displayChanged','layoutConfirm','displayUnavailable','bounds'].includes(key)?'targetError':'limitError';$(field).textContent=t(key);}
 renderPoints();renderLocation();updateButtons();renderMeter();
}
function renderPoints(){
 const list=$('pointList');list.replaceChildren();
 if(!points.length){const li=document.createElement('li');li.className='hint';li.textContent=t('emptyPoints');list.append(li);return;}
 points.forEach((pt,i)=>{
  const li=document.createElement('li'),num=document.createElement('span'),info=document.createElement('div'),name=document.createElement('strong'),coords=document.createElement('small');
  num.className='point-num';num.textContent=fmt(i+1);info.className='point-info';name.textContent=t('pointName')+' '+fmt(i+1);coords.dir='ltr';coords.textContent='X: '+pt.x+' · Y: '+pt.y;const options=document.createElement('small');options.textContent=[pt.kind&&pt.kind!=='inherit'?t(pt.kind):'',pt.interval?pt.interval+' ms':'',pt.repeats>1?'x'+pt.repeats:''].filter(Boolean).join(' | ');options.hidden=!options.textContent;info.append(name,coords,options);li.append(num,info);
  for(const [glyph,label,act,disabled] of [['↑','moveUp',()=>reorder(i,-1),i===0],['↓','moveDown',()=>reorder(i,1),i===points.length-1],['...','editPoint',()=>editPoint(i),false],['×','removePoint',()=>{points.splice(i,1);if(!points.length)sequenceLayout='';sync();},false]]){
   const b=document.createElement('button');b.type='button';b.textContent=glyph;b.title=t(label);b.setAttribute('aria-label',t(label)+' '+fmt(i+1));b.classList.toggle('danger',label==='removePoint');b.disabled=disabled||active||capturing;b.onclick=act;li.append(b);
  }list.append(li);
 });
}
function layoutWarning(v=values()){return (v.position==='fixed'?fixedLayout:sequenceLayout)?'displayChanged':'layoutConfirm';}
function renderLocation(){
 const v=values(),root=$('mapPlot');root.replaceChildren();
 const fixed=v.position==='fixed',pts=fixed&&pointConfirmed?[{x:v.x,y:v.y}]:v.position==='sequence'?points:[];
 const ready=fixed?pointConfirmed&&!layoutStale&&(!native||pointOnDisplays(v,displays)):pts.length>0&&!layoutStale&&(!native||pts.every(p=>pointOnDisplays(p,displays)));
 $('pointStatus').textContent=fixed?t(ready?'pointReady':pointConfirmed?'pointInvalid':'pointUnconfirmed'):fmt(pts.length)+' '+t('pointName');
 $('pointStatus').className='location-status '+(ready?'ready':'warning');
 if(layoutStale)$('pointStatus').textContent=t(layoutWarning(v));
 const map=displayMap(livePoint&&capturing?[...pts,livePoint]:pts,displays);
 if(!map){const empty=document.createElement('span');empty.className='map-empty';empty.textContent=t('mapEmpty');root.append(empty);$('monitorText').textContent='';return;}
 root.style.aspectRatio=String(map.width/map.height);
 map.monitors.forEach((r,i)=>{const m=document.createElement('div');m.className='monitor-rect';for(const [k,val] of Object.entries({left:r.x,top:r.y,width:r.w,height:r.h}))m.style[k]=val+'%';const n=document.createElement('span');n.textContent=String(i+1);m.append(n);root.append(m);});
 if(v.position==='sequence'&&map.points.length>1){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 100 100');svg.setAttribute('preserveAspectRatio','none');svg.classList.add('map-route');
  const path=document.createElementNS('http://www.w3.org/2000/svg','polyline');path.setAttribute('points',map.points.map(p=>p.x+','+p.y).join(' '));path.setAttribute('fill','none');path.setAttribute('stroke','var(--accent)');path.setAttribute('stroke-width','.65');path.setAttribute('stroke-dasharray','2 2');svg.append(path);root.append(svg);
 }
 map.points.forEach(p=>{const node=document.createElement('span');node.className='map-point';if(livePoint&&capturing&&p.index===pts.length+1){node.classList.add('live');node.textContent='+';}else node.textContent=String(p.index);node.style.left=p.x+'%';node.style.top=p.y+'%';root.append(node);});
 const summary=$('monitorText');summary.replaceChildren();const total=document.createElement('span');total.className='monitor-total';total.textContent=fmt(displays.length)+' '+t('monitorCount');summary.append(total);
 displays.forEach((r,i)=>{const line=document.createElement('span');line.className='monitor-line';line.dir='ltr';line.textContent=String(i+1)+': '+(r.right-r.left)+'×'+(r.bottom-r.top)+(r.dpi?' · '+r.dpi+' DPI':'');summary.append(line);});
}
function reorder(i,delta){const other=i+delta;if(other<0||other>=points.length||capturing||active)return;[points[i],points[other]]=[points[other],points[i]];sync();}
function addPoint(pt){
 try{if(points.length>=20)throw Error('invalidPoints');const x=Number(pt.x),y=Number(pt.y);if(!Number.isInteger(x)||!Number.isInteger(y)||x<-2147483648||x>2147483647||y<-2147483648||y>2147483647||pt.x===''||pt.y==='')throw Error('coordError');
 if(native&&!pointOnDisplays({x,y},displays))throw Error('bounds');
 if(!points.length)sequenceLayout=layoutKey;points.push({x,y});sync();}
 catch(e){notify(e.message,true);}
}
function confirmFixed(){
 const v=values();if(native&&!pointOnDisplays(v,displays)){notify('bounds',true);return;}
 if(v.x===''||v.y===''||!Number.isInteger(Number(v.x))||!Number.isInteger(Number(v.y))){notify('coordError',true);return;}
 pointConfirmed=true;fixedLayout=layoutKey;sync();notify('captureDone');
}
function confirmPoints(){
 if(!points.length||native&&!points.every(p=>pointOnDisplays(p,displays))){notify('bounds',true);return;}
 sequenceLayout=layoutKey;sync();notify('captureDone');
}
function updateButtons(){
 const locked=active||capturing||state.selecting||recording||tutorialOpen||!!modalResolve||fileBusy; $('settingsForm').disabled=active||capturing||state.selecting||recording;
 $('start').disabled=!native||!connected||!state.safety||!valid||locked||pending||page==='test';if(!active&&!capturing&&connected)$('commandHint').textContent=recording?t('pressKey'):nextRunText();$('stop').disabled=!native;
 $('pause').disabled=!native||!connected||!['countdown','running','paused'].includes(state.phase)||state.in_action&&state.phase==='paused';
 $('pauseText').textContent=t(state.phase==='paused'?'resume':'pause');$('reset').disabled=active||!native||!connected;
 $('startTest').disabled=!native||!connected||!state.safety||locked||pending; $('capture').disabled=!native||locked||!connected||!captureHasHotkey||selected('position')==='sequence'&&points.length>=20;
 $('pickScreen').disabled=!native||locked||!connected||selected('position')==='sequence'&&points.length>=20; $('tutorialReplay').disabled=locked||pending; document.querySelectorAll('#presetList button').forEach(b=>b.disabled=locked||pending); $('captureTimed').disabled=!native||locked||!connected||selected('position')==='sequence'&&points.length>=20;
 $('selectWindow').disabled=!native||locked||!connected||!captureHasHotkey;$('windowTimed').disabled=!native||locked||!connected;
 $('showPoint').disabled=!native||locked||!connected||!pointConfirmed||layoutStale||!pointOnDisplays(values(),displays);
 $('x').disabled=locked;$('y').disabled=locked;$('addPoint').disabled=locked||points.length>=20;$('clearPoints').disabled=locked||points.length===0;$('confirmCoordinates').disabled=locked;$('confirmSequence').disabled=locked;$('cancelCapture').disabled=!capturing||pickId===null;
 document.querySelectorAll('.nav-item').forEach(b=>b.disabled=capturing||(state.selecting&&!recording));

 $('recordHotkey').disabled=!native||active||capturing||pending||recordEnding||fileBusy;$('restoreHotkey').disabled=!native||locked||pending||hotkey==='F6';$('pickBackground').disabled=active||capturing||recording||fileBusy;$('removeBackground').disabled=!backdrop||active||capturing||recording||fileBusy; $('saveProfile').disabled=active||capturing||!valid;
 $('profileName').disabled=active;$('undoProfile').disabled=active||profiles.length>=100;$('importBackup').disabled=active||fileBusy;$('exportBackup').disabled=active||fileBusy;$('importProfile').disabled=active||fileBusy;$('clearHistory').disabled=active;
 $('topmost').disabled=!native||nativePrefBusy.has('topmost');$('pinToggle').disabled=!native||nativePrefBusy.has('topmost');$('tray').disabled=!native||nativePrefBusy.has('tray');const value=$('rate').value,mode=$('rateMode').value;for(const [id,d] of [['rateMinus',-1],['ratePlus',1]])$(id).disabled=locked||value!==''&&Number(value)===rateStep(mode,value,d);
 document.querySelectorAll('#profileList button').forEach(b=>b.disabled=active||capturing||fileBusy);
}
async function switchPage(p){if(recording&&p!==page)await finishRecording();if(capturing||state.selecting)return;if(!['workspace','profiles','shortcuts','history','logs','settings','test'].includes(p))return;
 page=p;document.querySelectorAll('.page').forEach(el=>el.hidden=el.id!=='page-'+p);document.querySelectorAll('.nav-item').forEach(el=>{el.classList.toggle('selected',el.dataset.page===p);el.setAttribute('aria-current',el.dataset.page===p?'page':'false')});
 requestAnimationFrame(updateLens);const nextPage=$('page-'+p);nextPage.scrollTop=0;nextPage.querySelectorAll('.panel-body').forEach(e=>e.scrollTop=0);if(!active&&native){if(p==='test'){invalidate();}else if(state.session_config?.test_mode||!state.armed){sync();}}
 updateButtons();}
function invalidate(){const rev=++revision;pending=true;updateButtons();const call=invoke('apply_config',{revision:rev,config:null});call.catch(()=>{}).finally(()=>{if(rev===revision){pending=false;updateButtons();}});return {rev,call};}
function sync(){
 updateForm();if(active||capturing||state.selecting||recording||fileBusy)return Promise.resolve(null);if(!native){if(valid){const p=normalizeProfile({name:'settings',values:values()});if(p)write('settings.v2',p.values);}return Promise.resolve(null);}
 const raw=values(),snapshot=valid&&page!=='test'&&!tutorialOpen&&!modalResolve&&!recording?{...toConfig(raw),display_layout:displays}:null;
 const savedSettings=normalizeProfile({name:'settings',values:raw});if(savedSettings)write('settings.v2',savedSettings.values);
 const {rev,call}=invalidate();
 const task=syncChain.catch(()=>null).then(async()=>{
  try{await call;if(rev!==revision||active||capturing||state.selecting||!snapshot)return null;await invoke('apply_config',{revision:rev,config:snapshot});if(rev!==revision)return null;
   return rev;
  }catch(e){if(rev===revision&&String(e)!=='stale'&&String(e)!=='busy')notify(String(e),true);return null;}
 }).finally(()=>{if(rev===revision){pending=false;updateButtons();}});
 syncChain=task;return task;
}
async function run(test=false){
 if(active||!connected||!state.safety||capturing||state.selecting||recording||tutorialOpen||modalResolve||fileBusy)return;
 try{
  let rev;
  if(test){const snapshot=toConfig({...defaults,rate:10,mode:'count',count:20,testMode:true,delay:1});
    const x=invalidate();await x.call;if(x.rev!==revision)return;await invoke('apply_config',{revision:x.rev,config:snapshot});rev=x.rev;}
  else {rev=await sync();if(rev===null)return;}
  await invoke('start',{revision:rev});await poll();
 }catch(e){notify(String(e),true);}
}
function nextRunText(){if(page==='test'||active)return t('safeHint');if(!valid)return lastValidation?t(lastValidation):t('safeHint');try{const s=runSummary(values());const limit=s.mode==='count'?fmt(s.count)+' '+t('runActions'):s.mode==='duration'?fmt(s.duration)+' '+t('forSeconds'):t('continuous');const place=t(s.position)+(s.position==='sequence'?' ('+fmt(s.pointCount)+' '+t('eachPoint')+')':'');return [t('runPreview')+': '+(1000/s.interval).toFixed(1)+' CPS',t(s.button)+' / '+t(s.kind),place,limit,t('runStartAfter')+' '+fmt(s.delay)+' '+t('forSeconds'),s.lockWindow?t('lockWindow'):'',s.position==='sequence'&&points.some(p=>p.kind&&p.kind!=='inherit'||p.interval||p.repeats>1)?t('pointOverride'):''].filter(Boolean).join(' | ');}catch{return t('safeHint');}}
function renderMeter(){
 let target=null;try{target=active&&state.session_config?1000/state.session_config.interval_ms:1000/intervalFrom($('rateMode').value,$('rate').value);}catch{}
 $('rateDisplay').textContent=target===null?'—':target<.1?target.toFixed(3):target.toFixed(1);
 $('ringProgress').style.strokeDasharray=(target===null?0:Math.max(1,Math.min(100,target)))+' 100';
}
function renderStatus(){
 if(liveLog.observe(state,connected,native))renderLogs();
 const phase=!native?'preview':recording?'shortcutRecording':state.selecting||capturing?'selecting':phaseFor(state,connected);active=['countdown','running','paused','stopping'].includes(state.phase)&&connected;
 $('health').classList.toggle('disconnected',!connected);$('healthText').textContent=native?t(connected?'connected':'offline'):t('preview');
 $('phaseBadge').className='phase '+phase;$('phaseText').textContent=t(phase);$('commandState').textContent=t(phase);
 $('commandDot').style.background=['failed','unknownState'].includes(phase)?'var(--red)':['countdown','paused','stopping','selecting','shortcutRecording'].includes(phase)?'var(--amber)':'var(--green)';
 $('commandHint').textContent=!connected&&native?t('unknownStop'):recording?t('pressKey'):capturing?t(pickPurpose==='preview'?'previewInstructions':'captureInstructions'):nextRunText();
 $('simBadge').hidden=!state.session_config?.test_mode;$('countdown').textContent=connected&&state.phase==='countdown'?String(Math.ceil(state.remaining_ms/1000))+' s':'';
 // Previous results stay clearly separate from next-run settings.
 const isCurrent=active;const stats=isCurrent?state:{actions:0,physical_clicks:0,elapsed_ms:0};
 $('actions').textContent=String(stats.actions);$('physical').textContent=String(stats.physical_clicks??0);$('elapsed').textContent=fmtTime(stats.elapsed_ms);$('actual').textContent=measuredRate(stats.actions,stats.elapsed_ms).toFixed(1);
 const progress=isCurrent?progressFor(state):0;$('progressBar').style.width=(progress??0)+'%';$('progressText').textContent=isCurrent?(progress===null?'∞':Math.floor(progress)+'%'):'—';
 $('remaining').textContent=isCurrent?(state.remaining_actions!==null&&state.remaining_actions!==undefined?t('remaining')+': '+fmt(state.remaining_actions):t('remaining')+': '+fmtTime(state.remaining_ms)):'';
 $('previous').hidden=isCurrent||!state.session_config;$('previousText').textContent=state.actions+' / '+fmtTime(state.elapsed_ms)+' / '+measuredRate(state.actions,state.elapsed_ms).toFixed(1)+' CPS';
 const msg=!connected&&native?'unknownStop':state.reason; $('statusMessage').textContent=msg?t(msg):'';$('statusMessage').classList.toggle('error',!connected||state.phase==='failed');
 $('testCount').textContent=(state.session_config?.test_mode?state.actions:0)+' / 20';
 $('shortcutAvailability').textContent=t(recording?'pressKey':hotkey?'shortcutReady':'shortcutMissing');$('emergencyStatus').textContent=t(state.safety?'shortcutReady':'shortcutMissing');$('captureStatus').textContent=t(captureHasHotkey?'shortcutReady':'shortcutMissing');$('hotkeyText').textContent=hotkey||'—';$('startKey').textContent=hotkey||'—';renderMeter();updateButtons();
}
function recordSession(s){
 if(!s.session_id||s.session_id===lastTerminal||!s.session_config||!s.reason||!['idle','failed'].includes(s.phase))return;
 lastTerminal=s.session_id;
 const entry={at:new Date().toISOString(),actions:s.actions,physical:s.physical_clicks,elapsed:s.elapsed_ms,result:s.reason,test:!!s.session_config.test_mode};
 const next=[entry,...history].slice(0,200);if(write('history.v2',next)){history=next;renderHistory();}
 if(prefs.notice)notify(s.reason,s.phase==='failed');
}
async function refreshDisplays(){
 if(!native||Date.now()-lastDisplayPoll<900)return;
 lastDisplayPoll=Date.now();
 try{
  const next=await invoke('screen_layout'),key=JSON.stringify(next);
  if(key===layoutKey)return;
  const changed=layoutKey!==key;displays=next;layoutKey=key;
  if(changed&&((selected('position')==='fixed'&&pointConfirmed&&fixedLayout!==key)||(selected('position')==='sequence'&&points.length&&sequenceLayout!==key)))notify(layoutWarning(),true);
  if(changed&&capturing){await invoke('cancel_capture');}
  updateForm();if(changed&&!active&&!capturing&&!state.selecting)sync();
 }catch{if(displays.length){displays=[];layoutKey='';updateForm();if(!active&&!capturing&&!state.selecting)sync();} }
}
function renderCaptureBanner(event=null){
 $('captureBanner').hidden=!capturing;
 if(!capturing)return;
 $('captureState').textContent=t(pickPurpose==='preview'?'previewing':'selecting');
 $('captureHint').textContent=t(pickPurpose==='preview'?'previewInstructions':pickPurpose==='screen'?'pickScreenHelp':pickTimed?'timedInstructions':'captureInstructions');
 $('captureTime').textContent=event?.active?Math.ceil((event.remaining_ms||0)/1000)+' s':'';
}
async function poll(){
 if(!native)return;try{
  const was=connected,previous=state;state=await invoke('status');connected=true;revision=Math.max(revision,state.revision);
  if(state.session_id&&state.session_id!==runNoticeId&&['countdown','running'].includes(state.phase)){runNoticeId=state.session_id;if(prefs.notice)notify('noticeRun');}
  if(!was||JSON.stringify(previous)!==JSON.stringify(state))renderStatus();recordSession(state);await refreshDisplays();
  try{
   const event=await invoke('latest_capture');
   if(recording&&!recordEnding&&recordId!==null&&event.serial===recordId&&!event.active&&!state.selecting){clearRecording();sync();}
   if(capturing&&pickId!==null&&event.serial===pickId){
    if(event.active||state.selecting){livePoint=event.live;renderCaptureBanner(event);renderLocation();}
    else{
     const purpose=pickPurpose;capturing=false;pickId=null;livePoint=null;renderCaptureBanner();updateButtons();
     if(event.error&&event.error!=='captureCancelled')notify(event.error,true);
     if(event.value&&purpose!=='preview')handleCapture(event.value,purpose);
     else sync();
    }
   }
  }catch{}
  if(!active&&!pending&&!capturing&&!state.selecting&&(previous.session_config?.test_mode&&page!=='test'||!was&&!state.armed&&page!=='test'||previous.selecting&&!state.armed&&page!=='test'))sync();
 }catch{connected=false;renderStatus();if(lastError!=='unknownStop'){lastError='unknownStop';notify('unknownStop',true);invoke('stop').catch(()=>{});}return;}
 lastError='';
}
function handleCapture(p,purpose){
 if(purpose==='window'){
  if(!p.target){notify('invalidTarget',true);sync();return;}
  windowTarget=p.target;$('lockWindow').checked=true;
 }else{
  $('x').value=p.x;$('y').value=p.y;
  if(selected('position')==='sequence'){pointConfirmed=false;fixedLayout='';addPoint(p);notify('captureDone');return;}
  if(selected('position')==='cursor')document.querySelector('input[name=position][value=fixed]').checked=true;
  pointConfirmed=true;fixedLayout=layoutKey;
 }
 sync();notify('captureDone');
}
async function beginCapture(purpose,timed=false){
 if(active||capturing||state.selecting||recording||!native||!connected)return;
 if(['point','screen'].includes(purpose)&&selected('position')==='sequence'&&points.length>=20){notify('invalidPoints',true);return;}
 capturing=true;pickId=null;pickPurpose=purpose;pickTimed=timed;livePoint=null;renderCaptureBanner();updateButtons();
 try{
  const {call}=invalidate();await call;
  pickId=purpose==='preview'?await invoke('show_point',{x:Number($('x').value),y:Number($('y').value)}):purpose==='screen'?await invoke('begin_screen_pick',{language:prefs.language}):await invoke('begin_capture',{purpose,timed});
  updateButtons();
 }catch(e){capturing=false;pickId=null;renderCaptureBanner();notify(String(e),true);updateButtons();await poll();if(!state.selecting)sync();}
}
let modalResolve=null;
function confirmDialog(message,initial=null,pointIndex=null){return new Promise(async resolve=>{
 if(modalResolve||active||capturing||state.selecting||recording){resolve(null);return;}
 modalResolve={resolve,initial,pointIndex};updateButtons();
 if(native&&connected){try{await invalidate().call;}catch{modalResolve=null;updateButtons();notify('unknownStop',true);resolve(null);return;}}
 $('pointEditFields').hidden=pointIndex===null;$('pointEditError').textContent='';if(pointIndex!==null){const p=points[pointIndex];$('pointKind').value=p.kind||'inherit';$('pointInterval').value=p.interval??'';$('pointRepeats').value=p.repeats??1;}$('dialogText').textContent=t(message);$('dialogInput').hidden=initial===null;$('dialogInput').value=initial??'';$('dialogYes').textContent=prefs.language==='fa'?'تأیید':'Confirm';$('dialog').showModal();if(initial!==null)$('dialogInput').focus();
 });}
function closeDialog(ok){if(!modalResolve)return;const {resolve,initial,pointIndex}=modalResolve;let edited=null;if(ok&&pointIndex!==null){edited={...points[pointIndex],kind:$('pointKind').value,interval:$('pointInterval').value,repeats:$('pointRepeats').value};try{const next=points.map((p,i)=>i===pointIndex?edited:p);toConfig({...values(),points:next,lockWindow:false});edited.repeats=Number(edited.repeats);}catch(e){$('pointEditError').textContent=t(e.message);return;}}modalResolve=null;$('dialog').close();resolve(ok?(pointIndex!==null?edited:initial===null?true:$('dialogInput').value.trim()):null);setTimeout(()=>{if(!active&&!capturing&&!state.selecting&&!modalResolve)sync();},0);}
$('dialogNo').onclick=()=>closeDialog(false);$('dialogYes').onclick=()=>closeDialog(true);$('dialog').addEventListener('cancel',e=>{e.preventDefault();closeDialog(false);});
async function editPoint(i){if(active||capturing||recording)return;const edited=await confirmDialog('editPoint',null,i);if(edited){points[i]=edited;await sync();notify('pointEdited');}}
function persistProfiles(next){if(next.length>100){notify('profileLimit',true);return false;}if(new Set(next.map(p=>p.name)).size!==next.length){notify('duplicate',true);return false;}if(!write('profiles.v2',next))return false;profiles=next;renderProfiles();return true;}
function renderProfiles(){
 const root=$('profileList');root.replaceChildren();$('profileCount').textContent=String(profiles.length);$('profileEmpty').hidden=profiles.length>0;$('undoProfile').hidden=!undo;$('undoProfile').disabled=active||profiles.length>=100;
 for(const p of profiles){const row=document.createElement('div');row.className='list-item';const detail=document.createElement('div');const name=document.createElement('strong');name.textContent=p.name;const info=document.createElement('small');try{const c=toConfig({...p.values,lockWindow:false});info.textContent=(1000/c.interval_ms).toFixed(1)+' CPS · '+t(c.kind)+' · '+t(c.mode==='count'?'count':c.mode==='duration'?'duration':'continuous');}catch{}detail.append(name,info);
 const group=document.createElement('div');group.className='button-row';for(const [label,fn] of [['load',()=>{applyValues(p.values);switchPage('workspace');sync();notify('loaded');}],['rename',()=>renameProfile(p)],['copy',()=>copyProfile(p)],['exportProfile',()=>exportProfile(p)],['remove',()=>removeProfile(p)]]){const b=document.createElement('button');b.type='button';b.className='secondary'+(label==='remove'?' danger':'');b.textContent=t(label);b.onclick=fn;b.disabled=active;group.append(b);}row.append(detail,group);root.append(row);}
}
async function saveProfile(){if(active)return;const p=normalizeProfile({name:$('profileName').value,values:values()});if(!p){notify('profileEmpty',true);return;}let replace=false;if(profiles.some(x=>x.name===p.name)){if(!await confirmDialog('duplicate'))return;replace=true;}try{if(persistProfiles(profileMutation(profiles,p,replace)))notify('saved');}catch(e){notify(e.message,true);}}
async function renameProfile(p){const name=await confirmDialog('rename',p.name);if(!name||name===p.name)return;if(profiles.some(x=>x.name===name)){notify('duplicate',true);return;}const n=normalizeProfile({name,values:p.values});if(n&&persistProfiles(profiles.map(x=>x===p?n:x)))notify('saved');}
async function copyProfile(p){let i=2,name;do{name=(p.name.slice(0,43)+' '+i++);}while(profiles.some(x=>x.name===name));try{if(persistProfiles(profileMutation(profiles,{name,values:p.values},false)))notify('saved');}catch(e){notify(e.message,true);}}
async function removeProfile(p){if(deleting||!await confirmDialog('deleteConfirm'))return;deleting=true;try{const i=profiles.indexOf(p),next=profiles.filter(x=>x!==p);if(persistProfiles(next)){undo={p,i};renderProfiles();notify('deleted');}}finally{deleting=false;}}
$('undoProfile').onclick=()=>{if(!undo||profiles.some(p=>p.name===undo.p.name)){notify('duplicate',true);return;}const next=[...profiles];next.splice(undo.i,0,undo.p);if(persistProfiles(next)){undo=null;renderProfiles();notify('restored');}};
function renderLogs(){
 const root=$('logList');if(!root)return;const filter=$('logFilter').value||'all',items=liveLog.list(filter);root.replaceChildren();$('logCount').textContent=String(items.length);$('logEmpty').hidden=items.length>0;
 for(const entry of items){const row=document.createElement('div');row.className='log-row';const time=document.createElement('time');time.dateTime=entry.at;time.dir='ltr';time.textContent=new Date(entry.at).toLocaleString(prefs.language==='fa'?'fa-IR':'en-US',{hour:'2-digit',minute:'2-digit',second:'2-digit'});time.title=new Date(entry.at).toLocaleString();const level=document.createElement('span');level.className='log-level '+entry.level;level.textContent=t({info:'logInfo',warn:'logWarn',error:'logError'}[entry.level]);const msg=document.createElement('span');msg.className='log-message';const message=document.createElement('span');message.textContent=t(entry.key)+(entry.count>1?' ('+t('logRepetitions')+' '+fmt(entry.count)+')':'');const code=document.createElement('small');code.className='log-code';code.dir='ltr';code.textContent=entry.key;msg.append(message,code);row.append(time,level,msg);root.append(row);}
}
$('logFilter').onchange=renderLogs;
$('clearLog').onclick=async()=>{if(await confirmDialog('logClearConfirm')){liveLog.clear();renderLogs();notify('logCleared',false,false);}};
$('copyLog').onclick=async()=>{const preview=$('logCopyPreview');preview.value=liveLog.format($('logFilter').value,t);preview.hidden=true;try{await navigator.clipboard.writeText(preview.value);notify('logCopied',false,false);}catch{preview.hidden=false;preview.focus();preview.select();if(document.execCommand('copy'))notify('logCopied',false,false);else notify('diagnosticManual',false,false);}};
function renderHistory(){const root=$('historyList');root.replaceChildren();$('historyEmpty').hidden=history.length>0;for(const h of history){
 const row=document.createElement('div');row.className='list-item';const detail=document.createElement('div');const title=document.createElement('strong');title.textContent=t(h.result)+' · '+t(h.test?'simulated':'real');const date=document.createElement('small');date.textContent=new Date(h.at).toLocaleString(prefs.language==='fa'?'fa-IR':'en-US');detail.append(title,date);const value=document.createElement('span');value.dir='ltr';value.textContent=h.actions+' · '+fmtTime(h.elapsed);row.append(detail,value);root.append(row);}}
$('clearHistory').onclick=async()=>{if(await confirmDialog('clearConfirm')&&write('history.v2',[])){history=[];renderHistory();notify('historyCleared');}};
async function withFileDialog(name,args={}){
 if(active||capturing||recording||fileBusy||modalResolve)throw Error('busy');
 fileBusy=true;updateButtons();try{return await invoke(name,args);}finally{fileBusy=false;try{state=await invoke('status');revision=Math.max(revision,state.revision);renderStatus();}catch{connected=false;renderStatus();}if(!state.selecting)sync();}
}
async function saveJSON(payload,filename){try{if(native){if(await withFileDialog('export_backup',{payload}))notify('backupReady');}else{const url=URL.createObjectURL(new Blob([payload],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),3000);}}catch(e){notify(e.message??String(e),true);}}
async function exportProfile(p){try{await saveJSON(JSON.stringify(profileEnvelope(p),null,2),'ClickGlass-Profile.json');}catch(e){notify(e.message,true);}}
$('exportBackup').onclick=async()=>{const clean=normalizeProfile({name:'settings',values:values()});if(!clean){notify('invalid',true);return;}await saveJSON(JSON.stringify({version:2,profiles,settings:clean.values,prefs:{theme:prefs.theme,language:prefs.language,font:prefs.font,scale:prefs.scale,motion:prefs.motion}},null,2),'ClickGlass-Backup.json');};
async function acceptProfile(text){try{if(!text)return;const p=parseProfileEnvelope(text);const duplicate=profiles.some(x=>x.name===p.name);if(!await confirmDialog(duplicate?'duplicate':'importProfileConfirm'))return;if(persistProfiles(profileMutation(profiles,p,duplicate)))notify('profileImported');}catch(e){notify(e.message??'backupError',true);}}
$('importProfile').onclick=async()=>{try{if(native)await acceptProfile(await withFileDialog('import_backup'));else $('profileFile').click();}catch(e){notify(e.message??String(e),true);}};
$('profileFile').onchange=async()=>{const file=$('profileFile').files?.[0];$('profileFile').value='';if(!file)return;if(file.size>2_000_000){notify('backupError',true);return;}await acceptProfile(await file.text());};
$('copyDiagnostic').onclick=async()=>{const preview=$('diagnosticPreview');preview.value=diagnosticReport(state,prefs,displays.length);preview.hidden=false;try{await navigator.clipboard.writeText(preview.value);notify('diagnosticCopied');}catch{preview.focus();preview.select();if(document.execCommand('copy'))notify('diagnosticCopied');else notify('diagnosticManual');}};
async function acceptBackup(text){try{if(!text)return;const b=normalizeBackup(JSON.parse(text));if(!await confirmDialog('importConfirm'))return;
 const nextPrefs={...prefs,...b.prefs};if(!writeMany({'profiles.v2':b.profiles,'settings.v2':b.settings,'prefs.v2':nextPrefs}))return;
 profiles=b.profiles;prefs=nextPrefs;applyValues(b.settings);applyPrefs();sync();notify('imported');}catch{notify('backupError',true);}}
$('importBackup').onclick=async()=>{if(native){try{await acceptBackup(await withFileDialog('import_backup'));}catch(e){notify(String(e),true);}}else $('importFile').click();};
$('importFile').onchange=async()=>{const file=$('importFile').files?.[0];$('importFile').value='';if(!file)return;if(file.size>2_000_000){notify('backupError',true);return;}await acceptBackup(await file.text());};
function clearRecording(){recording=false;recordEnding=false;recordId=null;recordPromise=null;$('recordHotkey').textContent=t('record');updateButtons();}
async function finishRecording(key=null){
 if(!recording||recordEnding)return;recordEnding=true;updateButtons();
 try{await recordPromise;if(key){const result=await invoke('hotkey',{key});hotkey=result;write('hotkey.v2',hotkey);notify('shortcutSet');}}
 catch(err){notify(String(err),true);}
 finally{try{await invoke('finish_shortcut_record');state=await invoke('status');revision=Math.max(revision,state.revision);clearRecording();renderStatus();await sync();}catch{clearRecording();connected=false;renderStatus();notify('unknownStop',true);}}
}
$('recordHotkey').onclick=async()=>{if(recording){await finishRecording();return;}if(fileBusy)return;recording=true;recordEnding=false;recordId=null;$('recordHotkey').textContent=t('shortcutCancel');updateButtons();
 recordPromise=invoke('begin_shortcut_record');
 try{recordId=await recordPromise;liveLog.add('shortcutRecording');renderLogs();await poll();}catch(e){clearRecording();notify(String(e),true);await poll();sync();}
};
document.addEventListener('keydown',e=>{if(!recording)return;e.preventDefault();e.stopPropagation();if(e.key==='Escape'){finishRecording();return;}const key=hotkeyFromEvent(e);if(key)finishRecording(key);});
function handleSettingsInput(e){
 if(e.target.id==='rateMode'){try{const ms=intervalFrom(unit,$('rate').value);const next=$('rateMode').value;$('rate').value=next==='cps'?String(1000/ms):String(ms/({ms:1,s:1000,min:60000}[next]));}catch{$('rate').value=$('rateMode').value==='cps'?10:$('rateMode').value==='ms'?100:$('rateMode').value==='s'?.1:.01;}unit=$('rateMode').value;}
 if(e.target.id==='speedSlider'){const cps=Number(e.target.value),next=$('rateMode').value;$('rate').value=next==='cps'?cps:Math.round(1000/cps)/({ms:1,s:1000,min:60000}[next]);}
 if(e.target.id==='x'||e.target.id==='y'){pointConfirmed=false;fixedLayout='';}if(e.target.id==='lockWindow'&&!e.target.checked)windowTarget=null;sync();}
$('settingsForm').addEventListener('input',handleSettingsInput);
for(const [id,d] of [['rateMinus',-1],['ratePlus',1]])$(id).onclick=()=>{$('rate').value=rateStep($('rateMode').value,$('rate').value,d);$('rate').dispatchEvent(new Event('input',{bubbles:true}));};
$('locationDetails').addEventListener('input',e=>{if($('locationInspector').contains(e.target))handleSettingsInput(e);});
$('form').onsubmit=e=>e.preventDefault();
$('pickScreen').onclick=()=>beginCapture('screen');$('capture').onclick=()=>beginCapture('point');$('captureTimed').onclick=()=>beginCapture('point',true);
$('selectWindow').onclick=()=>beginCapture('window');$('windowTimed').onclick=()=>beginCapture('window',true);
$('showPoint').onclick=()=>beginCapture('preview');$('cancelCapture').onclick=()=>invoke('cancel_capture').catch(()=>notify('unknown',true));
$('confirmCoordinates').onclick=confirmFixed;$('confirmSequence').onclick=confirmPoints;
$('addPoint').onclick=()=>addPoint({x:$('x').value,y:$('y').value});$('clearPoints').onclick=()=>{points=[];sequenceLayout='';sync();};
document.addEventListener('keydown',e=>{if(capturing&&e.key==='Escape'){e.preventDefault();invoke('cancel_capture').catch(()=>{});}});

$('start').onclick=()=>run(false);$('startTest').onclick=()=>run(true);$('stop').onclick=async()=>{try{await invoke('stop');if(recording)await finishRecording();await poll();}catch{notify('unknownStop',true);}};
$('pause').onclick=async()=>{try{await invoke(state.phase==='paused'?'resume':'pause');await poll();}catch(e){notify(String(e),true);}};
$('reset').onclick=async()=>{try{await invoke('reset');await poll();}catch(e){notify(String(e),true);}};
$('saveProfile').onclick=saveProfile;
$('lang').onclick=()=>setPref('language',prefs.language==='fa'?'en':'fa');$('languagePref').onchange=()=>setPref('language',$('languagePref').value);
for(const k of ['font','scale','notice','motion'])$(k).onchange=()=>setPref(k,k==='scale'?Number($(k).value):$(k).type==='checkbox'?$(k).checked:$(k).value);
async function setNativePref(key,val){if(nativePrefBusy.has(key))return;nativePrefBusy.add(key);updateButtons();const command=key==='topmost'?'set_topmost':'set_tray';try{await invoke(command,{enabled:val});const next={...prefs,[key]:val};const saved=write('prefs.v2',next);prefs=next;applyPrefs();if(saved&&key==='topmost')notify(val?'pinEnabled':'pinDisabled');}catch(e){$(key).checked=!!prefs[key];notify(String(e),true);}finally{nativePrefBusy.delete(key);updateButtons();}}
for(const key of ['topmost','tray'])$(key).onchange=()=>setNativePref(key,$(key).checked);$('pinToggle').onclick=()=>setNativePref('topmost',!prefs.topmost);
document.querySelectorAll('.nav-item').forEach(b=>b.onclick=()=>switchPage(b.dataset.page));
const aboutCard=document.querySelector('.about-card');aboutCard.addEventListener('toggle',()=>{if(!aboutCard.open)return;const panel=aboutCard.closest('.panel-body');if(panel)panel.scrollTop+=aboutCard.getBoundingClientRect().top-panel.getBoundingClientRect().top-8;});
$('restoreHotkey').onclick=async()=>{if(!await confirmDialog('shortcutResetConfirm'))return;recording=true;recordEnding=false;recordId=null;recordPromise=invoke('begin_shortcut_record');await finishRecording('F6');};
function renderPresets(){
 const root=$('presetList');root.replaceChildren();
 for(const p of presets){
  const card=document.createElement('button');card.type='button';card.className='preset-card';card.dataset.preset=p.id;
  const title=document.createElement('strong');title.textContent=t('preset'+p.id[0].toUpperCase()+p.id.slice(1));
  const detail=document.createElement('span');detail.dir='ltr';detail.textContent=p.rate+' CPS · '+p.count+' '+(prefs.language==='fa'?'کلیک':'clicks');
  const action=document.createElement('small');action.textContent=t('presetApply');card.append(title,detail,action);
  card.onclick=async()=>{if(active||capturing||state.selecting||tutorialOpen)return;if(!await confirmDialog('presetConfirm'))return;if(active||capturing||state.selecting||tutorialOpen)return;
    applyValues(presetValues(p.id));switchPage('workspace');await sync();notify('presetLoaded');};
  root.append(card);
 }
}
function updateLens(immediate=false){
 const nav=document.querySelector('.nav'),lens=nav.querySelector('.nav-lens'),activeTab=nav.querySelector('.nav-item.selected');if(!activeTab)return;
 if(immediate===true)lens.style.transition='none';lens.style.width=activeTab.offsetWidth+'px';lens.style.height=activeTab.offsetHeight+'px';lens.style.transform='translate('+activeTab.offsetLeft+'px,'+activeTab.offsetTop+'px)';if(immediate===true){void lens.offsetWidth;lens.style.removeProperty('transition');}
}
const lensObserver=new ResizeObserver(()=>updateLens(true));lensObserver.observe(document.querySelector('.nav'));document.querySelectorAll('.nav-item').forEach(el=>lensObserver.observe(el));document.fonts.ready.then(()=>updateLens(true));
const tutorialSteps=[
 {title:'tourSpeedTitle',copy:'tourSpeedText',page:'workspace',target:'.field.speed'},
 {title:'tourGestureTitle',copy:'tourGestureText',page:'workspace',target:'.field.duo'},
 {title:'tourLocationTitle',copy:'tourLocationText',page:'workspace',target:'.location-modes'},
 {title:'tourLimitTitle',copy:'tourLimitText',page:'workspace',target:'.field:has(legend[data-i18n=runLimit])'},
 {title:'tourControlsTitle',copy:'tourControlsText',page:'workspace',target:'.command-buttons'},
 {title:'tourProfilesTitle',copy:'tourProfilesText',page:'profiles',target:'#presetList'},
 {title:'tourShortcutsTitle',copy:'tourShortcutsText',page:'shortcuts',target:'.shortcut-list'},
 {title:'tourHistoryTitle',copy:'tourHistoryText',page:'history',target:'#page-history .page-card'},
 {title:'tourLabTitle',copy:'tourLabText',page:'test',target:'.test-card'},
 {title:'tourSettingsTitle',copy:'tourSettingsText',page:'settings',target:'#page-settings .page-card'}
];
function placeTour(){
 if(!tutorialOpen||tutorialIndex===0)return;
 const step=tutorialSteps[tutorialIndex-1],target=document.querySelector(step.target),card=$('tutorialCard'),spot=$('tourSpotlight');
 if(!target||target.closest('[hidden]'))return;
 const r=target.getBoundingClientRect(),vw=window.innerWidth,vh=window.innerHeight,pad=8;
 const x=Math.max(pad,r.left-6),y=Math.max(pad,r.top-6),right=Math.min(vw-pad,r.right+6),bottom=Math.min(vh-pad,r.bottom+6);
 if(right<=x||bottom<=y){spot.hidden=true;return;}spot.hidden=false;
 Object.assign(spot.style,{left:x+'px',top:y+'px',width:(right-x)+'px',height:(bottom-y)+'px'});
 const cr=card.getBoundingClientRect(),w=cr.width,h=cr.height,gap=16;
 // Prefer beside the highlighted control. On smaller windows use available vertical space, then keep the card in view.
 const candidates=[
  {left:x-w-gap,top:y+(bottom-y-h)/2,ok:x-w-gap>=pad},
  {left:right+gap,top:y+(bottom-y-h)/2,ok:right+gap+w<=vw-pad},
  {left:x+(right-x-w)/2,top:bottom+gap,ok:bottom+gap+h<=vh-pad},
  {left:x+(right-x-w)/2,top:y-h-gap,ok:y-h-gap>=pad}
 ];
 const c=candidates.find(c=>c.ok)||{left:(vw-w)/2,top:y>vh-bottom?pad:vh-h-pad};
 card.style.left=Math.max(pad,Math.min(vw-w-pad,c.left))+'px';
 card.style.top=Math.max(pad,Math.min(vh-h-pad,c.top))+'px';
}
function requestTourPlace(){cancelAnimationFrame(tourPlaceFrame);tourPlaceFrame=requestAnimationFrame(placeTour);}
function renderTutorial(){
 const welcome=tutorialIndex===0,step=welcome?null:tutorialSteps[tutorialIndex-1],total=tutorialSteps.length;
 const dlg=$('tutorialDialog'),card=$('tutorialCard');dlg.dataset.welcome=String(welcome);dlg.dataset.target=step?.target||'';
 $('tourSpotlight').hidden=welcome;
 $('tutorialStep').textContent=welcome?t('tutorial'):(prefs.language==='fa'?'مرحله '+fmt(tutorialIndex)+' از '+fmt(total):'Step '+tutorialIndex+' of '+total);
 $('tutorialProgress').style.width=(tutorialIndex/total*100)+'%';$('tutorialTitle').textContent=t(welcome?'tutorialWelcome':step.title);$('tutorialText').textContent=t(welcome?'tutorialWelcomeText':step.copy);
 $('tutorialLanguageBox').hidden=!welcome;$('tutorialLanguage').value=prefs.language;$('tutorialBack').hidden=welcome;
 $('tutorialNext').textContent=t(welcome?'tutorialStart':tutorialIndex===total?'tutorialDone':'tutorialNext');
 if(welcome){card.style.removeProperty('left');card.style.removeProperty('top');return;}
 if(page!==step.page)switchPage(step.page);
 const target=document.querySelector(step.target);
 if(target&&!target.closest('[hidden]'))target.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
 requestTourPlace();
}
async function openTutorial(){
 if(tutorialOpen||active||capturing||state.selecting||recording||modalResolve)return;
 tutorialOpen=true;tutorialIndex=0;tourPriorPage=page;updateButtons();
 if(native&&connected){try{await invalidate().call;}catch{tutorialOpen=false;notify('unknownStop',true);updateButtons();return;}}
 renderTutorial();$('tutorialDialog').showModal();$('tutorialNext').focus({preventScroll:true});
}
function endTutorial(){
 if(!tutorialOpen)return;tutorialOpen=false;cancelAnimationFrame(tourPlaceFrame);$('tutorialDialog').close();write('onboarding.v2',true);
 switchPage(tutorialIndex===tutorialSteps.length?'workspace':tourPriorPage);sync();updateButtons();
}
$('tutorialReplay').onclick=openTutorial;$('tutorialSkip').onclick=endTutorial;
$('tutorialDialog').addEventListener('cancel',e=>{e.preventDefault();endTutorial();});
$('tutorialNext').onclick=()=>{if(tutorialIndex===tutorialSteps.length)endTutorial();else{tutorialIndex++;renderTutorial();$('tutorialNext').focus({preventScroll:true});}};
$('tutorialBack').onclick=()=>{if(tutorialIndex>0){tutorialIndex--;renderTutorial();$('tutorialNext').focus({preventScroll:true});}};
$('tutorialLanguage').onchange=()=>setPref('language',$('tutorialLanguage').value);
window.addEventListener('resize',requestTourPlace);window.addEventListener('scroll',requestTourPlace,{passive:true,capture:true});
const saved=normalizeProfile({name:'settings',values:read('settings.v2',read('settings',defaults))});applyValues(saved?.values??defaults);applyPrefs();write('prefs.v2',prefs);if(!read('onboarding.v2',false))await openTutorial();
if(native){try{hotkey=await invoke('get_hotkey')??'';const wanted=read('hotkey.v2','F6');if(wanted!==hotkey){try{hotkey=await invoke('hotkey',{key:wanted});}catch{notify('hotkey',true);}}
 captureHasHotkey=await invoke('capture_available');$('captureStatus').textContent=t(captureHasHotkey?'connected':'captureUnavailable');
 await poll();await sync();if(!state.safety)notify('safety',true);for(const [key,command] of [['topmost','set_topmost'],['tray','set_tray']])if(prefs[key])try{await invoke(command,{enabled:true})}catch(e){setPref(key,false);notify(String(e),true);}
 }catch{notify('unknownStop',true);}const tick=async()=>{await poll();setTimeout(tick,active?150:capturing?180:850);};tick();}
else{renderStatus();}
