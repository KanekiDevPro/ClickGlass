const cross=document.getElementById('cross');let busy=false;
document.addEventListener('pointermove',e=>{cross.style.left=e.clientX+'px';cross.style.top=e.clientY+'px';});
document.addEventListener('contextmenu',e=>e.preventDefault());
document.addEventListener('dblclick',async e=>{e.preventDefault();e.stopPropagation();if(busy||e.button!==0)return;busy=true;try{await window.__TAURI__.core.invoke('finish_screen_pick',{x:e.clientX,y:e.clientY});}catch{busy=false;}});
document.addEventListener('keydown',e=>{if(e.key==='Escape'||e.key==='F8'){e.preventDefault();window.__TAURI__.core.invoke('cancel_capture').catch(()=>{});}});
