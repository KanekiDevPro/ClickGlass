#![cfg_attr(not(debug_assertions), windows_subsystem="windows")]
mod input;mod single;mod marker_lifecycle;
use marker_lifecycle::{BuildResult,PreviewBuild,marker_label};
const PREVIEW_VISIBLE:Duration=Duration::from_millis(1600);
const PREVIEW_BUILD_TIMEOUT:Duration=Duration::from_secs(30);
use clickglass_engine::{Config,DisplayRect,Engine,Phase,Point,Status,point_on_layout};
use std::{str::FromStr,sync::{Arc,Mutex,atomic::{AtomicBool,Ordering}},time::{Duration,Instant}};
use tauri::{Manager,State,AppHandle,WindowEvent,WebviewUrl,WebviewWindowBuilder,PhysicalPosition,PhysicalSize,WebviewWindow};
use tauri_plugin_global_shortcut::{GlobalShortcutExt,Shortcut,ShortcutState};
#[derive(Clone,serde::Serialize)]
struct CaptureEvent{serial:u64,active:bool,purpose:String,value:Option<input::Capture>,error:Option<String>,remaining_ms:u64,live:Option<Point>}
struct Picker{event:CaptureEvent,deadline:Option<Instant>,escape_registered:bool,screen_layout:Vec<DisplayRect>,screen_ready:bool,marker_build:PreviewBuild}
impl Default for Picker{fn default()->Self{Self{event:CaptureEvent{serial:0,active:false,purpose:String::new(),value:None,error:None,remaining_ms:0,live:None},deadline:None,escape_registered:false,screen_layout:vec![],screen_ready:false,marker_build:PreviewBuild::default()}}}
struct Hotkeys{current:Mutex<Option<String>>,held:AtomicBool,capture:Mutex<Picker>,capture_registered:AtomicBool}
impl Default for Hotkeys{fn default()->Self{Self{current:Mutex::new(None),held:AtomicBool::new(false),capture:Mutex::new(Picker::default()),capture_registered:AtomicBool::new(false)}}}

fn close_marker(app:&AppHandle,serial:u64){
    if let Some(w)=app.get_webview_window(&marker_label(serial)){let _=w.hide();let _=w.destroy();}
}
fn finish_selection(app:&AppHandle,expected:Option<u64>,result:Result<Option<input::Capture>,String>){
    let keys=app.state::<Hotkeys>();
    let (was_escape,preview,screen,shortcut,serial,deferred)={
        let mut p=keys.capture.lock().unwrap();if !p.event.active||expected.is_some_and(|id|id!=p.event.serial){return;}
        let preview=p.event.purpose=="preview";let screen=p.event.purpose=="screen";let shortcut=p.event.purpose=="shortcut";let serial=p.event.serial;let esc=p.escape_registered;let deferred=preview&&p.marker_build.defer_cleanup(serial);
        p.event.active=false;p.event.remaining_ms=0;p.event.live=None;p.deadline=None;p.escape_registered=false;p.screen_ready=false;p.screen_layout.clear();
        match result{Ok(value)=>{p.event.value=value;p.event.error=None;},Err(error)=>{p.event.value=None;p.event.error=Some(error);}}
        (esc,preview,screen,shortcut,serial,deferred)
    };
    // The builder owns cleanup until it returns; releasing sooner can leave a late marker.
    if deferred{return;}
    if shortcut{app.state::<Engine>().end_selection();return;}
    // Do not unregister a shortcut from inside its own callback. The selection
    // interlock remains engaged until the marker and temporary binding are gone.
    let handle=app.clone();
    std::thread::spawn(move||{
        if preview{close_marker(&handle,serial);}
        if screen{
            let prefix=format!("screen-pick-{serial}-");
            for (label,w) in handle.webview_windows(){if label.starts_with(&prefix){let _=w.hide();let _=w.destroy();}}
        }
        if was_escape{if let Ok(sc)=Shortcut::from_str("Escape"){let _=handle.global_shortcut().unregister(sc);}}
        handle.state::<Engine>().end_selection();
    });
}
fn complete_capture(app:&AppHandle,id:u64){
    let screen={let keys=app.state::<Hotkeys>();let p=keys.capture.lock().unwrap();
        if !p.event.active||p.event.serial!=id{return;}
        if p.event.purpose=="screen"{if !p.screen_ready{return;}Some(p.screen_layout.clone())}else{None}};
    let result=if let Some(expected)=screen{input::point().and_then(|pt|screen_capture(pt,&expected)).map(Some)}else{input::capture().map(Some)};
    finish_selection(app,Some(id),result);
}
fn begin_picker(app:&AppHandle,purpose:&str,timed:bool,length:Duration,escape:bool)->Result<u64,String>{
    let engine=app.state::<Engine>();let keys=app.state::<Hotkeys>();
    let serial={let mut p=keys.capture.lock().unwrap();engine.begin_selection()?;p.event.serial=p.event.serial.wrapping_add(1);p.event.active=true;p.event.purpose=purpose.into();p.event.value=None;p.event.error=None;p.event.remaining_ms=length.as_millis() as u64;p.event.live=None;p.deadline=Some(Instant::now()+length);p.escape_registered=false;p.screen_layout.clear();p.screen_ready=false;
        let serial=p.event.serial;if purpose=="preview"{p.marker_build.begin(serial);}serial};
    if escape{
        let registered=Shortcut::from_str("Escape").ok().is_some_and(|sc|app.global_shortcut().register(sc).is_ok());
        if !registered{finish_selection(app,Some(serial),Err("captureUnavailable".into()));return Err("captureUnavailable".into());}
        let keep={let mut p=keys.capture.lock().unwrap();if p.event.active&&p.event.serial==serial{p.escape_registered=true;true}else{false}};
        if !keep{if let Ok(sc)=Shortcut::from_str("Escape"){let _=app.global_shortcut().unregister(sc);}return Err("captureCancelled".into());}
    }
    // Preview has its own build watchdog and starts the visible timeout only after showing.
    if purpose=="preview"{return Ok(serial);}
    let handle=app.clone();
    std::thread::spawn(move||{
        std::thread::sleep(length);
        if timed{let active={let keys=handle.state::<Hotkeys>();let p=keys.capture.lock().unwrap();p.event.active&&p.event.serial==serial};if active{complete_capture(&handle,serial);}}
        else{finish_selection(&handle,Some(serial),Err("captureTimeout".into()));}
    });
    Ok(serial)
}
#[tauri::command]fn begin_shortcut_record(app:AppHandle,window:WebviewWindow)->Result<u64,String>{main_window(&window)?;begin_picker(&app,"shortcut",false,Duration::from_secs(30),false)}
#[tauri::command]fn finish_shortcut_record(app:AppHandle,window:WebviewWindow)->Result<(),String>{main_window(&window)?;let id={let keys=app.state::<Hotkeys>();let p=keys.capture.lock().unwrap();if p.event.active&&p.event.purpose=="shortcut"{Some(p.event.serial)}else{None}};if let Some(id)=id{finish_selection(&app,Some(id),Ok(None));}Ok(())}
#[tauri::command]async fn begin_capture(app:AppHandle,window:WebviewWindow,keys:State<'_,Hotkeys>,purpose:String,timed:bool)->Result<u64,String>{
    main_window(&window)?;if !matches!(purpose.as_str(),"point"|"window"){return Err("invalid".into());}
    if !timed&&!keys.capture_registered.load(Ordering::SeqCst){return Err("captureUnavailable".into());}
    begin_picker(&app,&purpose,timed,if timed{Duration::from_secs(3)}else{Duration::from_secs(30)},!timed)
}
// The screen-selection WebViews consume physical clicks. They are never used to inject input.
fn screen_capture(pt:Point,expected:&[DisplayRect])->Result<input::Capture,String>{
    if expected.is_empty()||input::layout()?.as_slice()!=expected{return Err("displayChanged".into());}
    if !point_on_layout(pt,expected){return Err("bounds".into());}
    Ok(input::Capture{x:pt.x,y:pt.y,target:None})
}
fn main_window(w:&WebviewWindow)->Result<(),String>{if w.label()=="main"{Ok(())}else{Err("invalid".into())}}
#[tauri::command]async fn begin_screen_pick(app:AppHandle,window:WebviewWindow,language:String)->Result<u64,String>{
    main_window(&window)?;
    let rects=input::layout()?;
    let id=begin_picker(&app,"screen",false,Duration::from_secs(30),true)?;
    let prepare=(||->Result<(),String>{
        for (i,r) in rects.iter().enumerate(){
            let label=format!("screen-pick-{id}-{i}");
            let url=if language=="fa"{"picker-fa.html"}else{"picker-en.html"};
            let w=WebviewWindowBuilder::new(&app,label,WebviewUrl::App(url.into()))
                .title("ClickGlass point selection").inner_size(200.0,200.0)
                .decorations(false).transparent(true).shadow(false).always_on_top(true)
                .skip_taskbar(true).visible(false).resizable(false).build().map_err(|_|"screenPickerUnavailable".to_string())?;
            let ready=w.set_position(PhysicalPosition::new(r.left,r.top))
                .and_then(|_|w.set_size(PhysicalSize::new((r.right-r.left) as u32,(r.bottom-r.top) as u32)))
                .and_then(|_|w.set_ignore_cursor_events(false)).and_then(|_|w.show());
            let active={let keys=app.state::<Hotkeys>();let p=keys.capture.lock().unwrap();p.event.active&&p.event.serial==id};
            if ready.is_err()||!active{let _=w.hide();let _=w.destroy();return Err("screenPickerUnavailable".into());}
        }
        let keys=app.state::<Hotkeys>();let mut p=keys.capture.lock().unwrap();
        if !p.event.active||p.event.serial!=id{return Err("captureCancelled".into());}
        p.screen_layout=rects;p.screen_ready=true;
        Ok(())
    })();
    if let Err(e)=prepare{finish_selection(&app,Some(id),Err(e.clone()));return Err(e);}
    Ok(id)
}
#[tauri::command]fn finish_screen_pick(app:AppHandle,window:WebviewWindow,x:f64,y:f64)->Result<(),String>{
    let mut parts=window.label().strip_prefix("screen-pick-").ok_or("invalid".to_string())?.split('-');
    let id=parts.next().and_then(|s|s.parse::<u64>().ok()).ok_or("invalid".to_string())?;
    let idx=parts.next().and_then(|s|s.parse::<usize>().ok()).ok_or("invalid".to_string())?;
    if parts.next().is_some()||!x.is_finite()||!y.is_finite()||x<0.0||y<0.0{return Err("invalid".into());}
    let expected={let keys=app.state::<Hotkeys>();let p=keys.capture.lock().unwrap();
        if !p.event.active||p.event.serial!=id||p.event.purpose!="screen"||!p.screen_ready||idx>=p.screen_layout.len(){return Err("stale".into());}p.screen_layout.clone()};
    let scale=window.scale_factor().map_err(|_|"screenPickerUnavailable".to_string())?;
    let origin=window.inner_position().map_err(|_|"screenPickerUnavailable".to_string())?;
    let size=window.inner_size().map_err(|_|"screenPickerUnavailable".to_string())?;
    let (px,py)=((x*scale).floor(),(y*scale).floor());
    if px>=size.width as f64||py>=size.height as f64{return Err("bounds".into());}
    let pt=Point{x:origin.x.saturating_add(px as i32),y:origin.y.saturating_add(py as i32)};
    let r=expected[idx];if !point_on_layout(pt,&[r]){return Err("bounds".into());}
    let result=screen_capture(pt,&expected).map(Some);
    finish_selection(&app,Some(id),result);Ok(())
}
#[tauri::command]fn cancel_capture(app:AppHandle,window:WebviewWindow)->Result<(),String>{
    if window.label()=="main"{finish_selection(&app,None,Err("captureCancelled".into()));return Ok(());}
    let id=window.label().strip_prefix("screen-pick-").and_then(|label|label.split('-').next()).and_then(|id|id.parse::<u64>().ok()).ok_or("invalid".to_string())?;
    finish_selection(&app,Some(id),Err("captureCancelled".into()));Ok(())
}
#[tauri::command]fn latest_capture(window:WebviewWindow,keys:State<'_,Hotkeys>)->Result<CaptureEvent,String>{main_window(&window)?;
    let p=keys.capture.lock().unwrap();let mut e=p.event.clone();
    if e.active{e.remaining_ms=p.deadline.map(|d|d.saturating_duration_since(Instant::now()).as_millis() as u64).unwrap_or(0);
        if !matches!(e.purpose.as_str(),"preview"|"shortcut"){e.live=input::point().ok();}
    }Ok(e)
}
#[tauri::command]fn screen_layout(window:WebviewWindow)->Result<Vec<DisplayRect>,String>{main_window(&window)?;input::layout()}
#[tauri::command]async fn show_point(app:AppHandle,window:WebviewWindow,x:i32,y:i32)->Result<u64,String>{
    main_window(&window)?;if !point_on_layout(Point{x,y},&input::layout()?){return Err("bounds".into());}
    let serial=begin_picker(&app,"preview",false,PREVIEW_BUILD_TIMEOUT,false)?;
    let (ready_tx,ready_rx)=std::sync::mpsc::channel::<()>();
    let handle=app.clone();
    std::thread::spawn(move||match ready_rx.recv_timeout(PREVIEW_BUILD_TIMEOUT){
        Ok(())=>{std::thread::sleep(PREVIEW_VISIBLE);finish_selection(&handle,Some(serial),Ok(None));}
        Err(std::sync::mpsc::RecvTimeoutError::Timeout)=>finish_selection(&handle,Some(serial),Err("previewUnavailable".into())),
        Err(std::sync::mpsc::RecvTimeoutError::Disconnected)=>{}
    });
    let active=||{let keys=app.state::<Hotkeys>();let p=keys.capture.lock().unwrap();p.event.active&&p.event.serial==serial};
    let prepared=(||->Result<(),String>{
        if !active(){return Err("captureCancelled".into());}
        let w=WebviewWindowBuilder::new(&app,marker_label(serial),WebviewUrl::App("marker.html".into()))
            .title("ClickGlass point preview").inner_size(80.0,80.0).decorations(false).transparent(true).shadow(false)
            .always_on_top(true).skip_taskbar(true).focusable(false).focused(false).visible(false).resizable(false)
            .build().map_err(|_|"previewUnavailable".to_string())?;
        w.set_ignore_cursor_events(true).and_then(|_|w.set_size(PhysicalSize::new(80,80)))
            .and_then(|_|w.set_position(PhysicalPosition::new(x.saturating_sub(40),y.saturating_sub(40))))
            .map_err(|_|"previewUnavailable".to_string())?;
        if !active(){return Err("captureCancelled".into());}
        w.show().map_err(|_|"previewUnavailable".to_string())
    })();
    let outcome={
        let keys=app.state::<Hotkeys>();let mut p=keys.capture.lock().unwrap();
        let outcome=p.marker_build.finish(serial);
        if outcome==BuildResult::Ready&&prepared.is_ok(){
            p.event.remaining_ms=PREVIEW_VISIBLE.as_millis() as u64;p.deadline=Some(Instant::now()+PREVIEW_VISIBLE);
        }
        outcome
    };
    match outcome{
        BuildResult::Cancelled=>{close_marker(&app,serial);app.state::<Engine>().end_selection();return Err("captureCancelled".into());}
        BuildResult::Stale=>{close_marker(&app,serial);return Err("captureCancelled".into());}
        BuildResult::Ready=>{}
    }
    if let Err(error)=prepared{finish_selection(&app,Some(serial),Err(error.clone()));return Err(error);}
    if ready_tx.send(()).is_err(){
        finish_selection(&app,Some(serial),Err("previewUnavailable".into()));return Err("previewUnavailable".into());
    }
    Ok(serial)
}
fn checked_start(engine:&Engine,revision:Option<u64>)->Result<(),String>{
    let expected=revision.unwrap_or_else(||engine.status().revision);
    let c=engine.armed_config()?;
    if let Err(e)=input::preflight(&c){engine.reject_start(&e);return Err(e);}
    engine.start_revision(expected)
}
fn allowed(key:&str)->bool{
    let parts:Vec<_>=key.split('+').collect();if parts.is_empty()||parts.len()>4{return false;}
    let last=parts.last().unwrap();
    let reserved=matches!(*last,"F7"|"F8"|"F12");
    if reserved{return false;}
    let modifiers=&parts[..parts.len()-1];
    if modifiers.iter().any(|x|!matches!(*x,"Ctrl"|"Alt"|"Shift")){return false;}
    if modifiers.iter().enumerate().any(|(i,m)|modifiers[..i].contains(m)){return false;}
    let fkey=last.strip_prefix('F').and_then(|x|x.parse::<u8>().ok()).is_some_and(|n|(1..=11).contains(&n));
    let letter=last.len()==1&&last.as_bytes()[0].is_ascii_uppercase();
    let digit=last.len()==1&&last.as_bytes()[0].is_ascii_digit();
    if !fkey&&!(letter||digit){return false;}
    fkey||modifiers.contains(&"Ctrl")||modifiers.contains(&"Alt")
}
#[tauri::command]fn apply_config(window:WebviewWindow,engine:State<'_,Engine>,revision:u64,mut config:Option<Config>)->Result<(),String>{
    main_window(&window)?;if let Some(c)=config.as_mut(){if let Err(e)=input::prepare(c){let _=engine.apply(revision,None);return Err(e);}}
    engine.apply(revision,config)
}
#[tauri::command]fn start(window:WebviewWindow,engine:State<'_,Engine>,revision:u64)->Result<(),String>{main_window(&window)?;checked_start(&engine,Some(revision))}
#[tauri::command]fn stop(app:AppHandle,window:WebviewWindow,engine:State<'_,Engine>)->Result<(),String>{main_window(&window)?;finish_selection(&app,None,Err("captureCancelled".into()));engine.stop();Ok(())}
#[tauri::command]fn pause(window:WebviewWindow,engine:State<'_,Engine>)->Result<(),String>{main_window(&window)?;engine.pause()}
#[tauri::command]fn resume(window:WebviewWindow,engine:State<'_,Engine>)->Result<(),String>{main_window(&window)?;engine.resume()}
#[tauri::command]fn reset(window:WebviewWindow,engine:State<'_,Engine>)->Result<(),String>{main_window(&window)?;engine.reset()}
#[tauri::command]fn status(window:WebviewWindow,engine:State<'_,Engine>)->Result<Status,String>{main_window(&window)?;engine.heartbeat();Ok(engine.status())}
#[tauri::command]fn capture_available(window:WebviewWindow,keys:State<'_,Hotkeys>)->Result<bool,String>{main_window(&window)?;Ok(keys.capture_registered.load(Ordering::SeqCst))}
#[tauri::command]fn hotkey(app:AppHandle,window:WebviewWindow,engine:State<'_,Engine>,keys:State<'_,Hotkeys>,key:String)->Result<String,String>{
    main_window(&window)?;let recording={let p=keys.capture.lock().unwrap();p.event.active&&p.event.purpose=="shortcut"};if (engine.status().selecting&&!recording)||matches!(engine.status().phase,Phase::Running|Phase::Countdown|Phase::Paused|Phase::Stopping){return Err("busy".into());}
    if !allowed(&key){return Err("hotkey".into());}
    let prior=keys.current.lock().unwrap().clone();if prior.as_deref()==Some(key.as_str()){return Ok(key);}
    let sc=Shortcut::from_str(&key).map_err(|_|"hotkey".to_string())?;
    app.global_shortcut().register(sc).map_err(|_|"hotkey".to_string())?;
    if let Some(old)=prior{
        if let Ok(previous)=Shortcut::from_str(&old){
            if app.global_shortcut().unregister(previous).is_err(){let _=app.global_shortcut().unregister(Shortcut::from_str(&key).unwrap());return Err("hotkey".into());}
        }
    }
    *keys.current.lock().unwrap()=Some(key.clone());keys.held.store(false,Ordering::SeqCst);Ok(key)
}
#[tauri::command]fn get_hotkey(window:WebviewWindow,keys:State<'_,Hotkeys>)->Result<Option<String>,String>{main_window(&window)?;Ok(keys.current.lock().unwrap().clone())}
#[tauri::command]fn set_topmost(app:AppHandle,window:WebviewWindow,enabled:bool)->Result<(),String>{
    main_window(&window)?;app.get_webview_window("main").ok_or("unknown".to_string())?.set_always_on_top(enabled).map_err(|_|"unknown".into())
}
#[tauri::command]fn set_tray(app:AppHandle,window:WebviewWindow,enabled:bool)->Result<(),String>{
    main_window(&window)?;app.tray_by_id("clickglass-tray").ok_or("unknown".to_string())?.set_visible(enabled).map_err(|_|"unknown".into())
}

struct FileSelection(Engine);
impl FileSelection{fn begin(engine:&Engine)->Result<Self,String>{engine.begin_selection()?;Ok(Self(engine.clone()))}}
impl Drop for FileSelection{fn drop(&mut self){self.0.end_selection();}}
#[tauri::command]
async fn export_backup(app:AppHandle,window:WebviewWindow,engine:State<'_,Engine>,payload:String)->Result<bool,String>{
    use tauri_plugin_dialog::DialogExt;use std::io::Write;main_window(&window)?;
    if payload.len()>2_000_000{return Err("backupError".into());}
    let json:serde_json::Value=serde_json::from_str(&payload).map_err(|_|"backupError".to_string())?;
    let profile=json.get("version").and_then(|v|v.as_u64())==Some(1)&&json.get("kind").and_then(|v|v.as_str())==Some("clickglass-profile");
    if !profile&&json.get("version").and_then(|v|v.as_u64())!=Some(2){return Err("backupError".into());}
    let _guard=FileSelection::begin(&engine)?;
    let Some(file)=app.dialog().file().add_filter("ClickGlass JSON",&["json"]).set_file_name(if profile{"ClickGlass-Profile.json"}else{"ClickGlass-Backup.json"}).blocking_save_file()else{return Ok(false);};
    let path=file.into_path().map_err(|_|"backupError".to_string())?;
    if !path.extension().and_then(|x|x.to_str()).is_some_and(|x|x.eq_ignore_ascii_case("json")){return Err("backupError".into());}
    let mut f=std::fs::OpenOptions::new().write(true).create_new(true).open(&path).map_err(|_|"storageError".to_string())?;
    f.write_all(payload.as_bytes()).and_then(|_|f.sync_all()).map_err(|_|"storageError".to_string())?;Ok(true)
}
#[tauri::command]
async fn import_backup(app:AppHandle,window:WebviewWindow,engine:State<'_,Engine>)->Result<Option<String>,String>{
    use tauri_plugin_dialog::DialogExt;use std::io::Read;main_window(&window)?;let _guard=FileSelection::begin(&engine)?;
    let Some(file)=app.dialog().file().add_filter("ClickGlass JSON",&["json"]).blocking_pick_file()else{return Ok(None);};
    let path=file.into_path().map_err(|_|"backupError".to_string())?;
    if !path.extension().and_then(|x|x.to_str()).is_some_and(|x|x.eq_ignore_ascii_case("json")){return Err("backupError".into());}
    let mut f=std::fs::File::open(&path).map_err(|_|"backupError".to_string())?;
    let mut data=Vec::new();f.by_ref().take(2_000_001).read_to_end(&mut data).map_err(|_|"backupError".to_string())?;
    if data.len()>2_000_000{return Err("backupError".into());}
    let text=String::from_utf8(data).map_err(|_|"backupError".to_string())?;
    Ok(Some(text))
}
#[tauri::command]
async fn pick_background(app:AppHandle,window:WebviewWindow,engine:State<'_,Engine>)->Result<Option<Vec<u8>>,String>{
    use tauri_plugin_dialog::DialogExt;use std::io::Read;main_window(&window)?;
    let _guard=FileSelection::begin(&engine)?;
    let Some(file)=app.dialog().file().add_filter("Image",&["png","jpg","jpeg","webp"]).blocking_pick_file()else{return Ok(None);};
    let path=file.into_path().map_err(|_|"backgroundInvalid".to_string())?;
    if !path.extension().and_then(|x|x.to_str()).is_some_and(|x|matches!(x.to_ascii_lowercase().as_str(),"png"|"jpg"|"jpeg"|"webp")){return Err("backgroundType".into());}
    let f=std::fs::File::open(&path).map_err(|_|"backgroundDecode".to_string())?;
    const LIMIT:u64=5*1024*1024;let mut bytes=Vec::new();f.take(LIMIT+1).read_to_end(&mut bytes).map_err(|_|"backgroundDecode".to_string())?;
    if bytes.len() as u64>LIMIT{return Err("backgroundSize".into());}
    if bytes.is_empty(){return Err("backgroundInvalid".into());}Ok(Some(bytes))
}
// Lock both native resize styles and the exact physical size. Only a change of
// monitor work area/DPI may recalculate the size; normal dragging moves the window.
#[derive(Default)]
struct FixedWindow{size:Mutex<Option<PhysicalSize<u32>>>}
fn fit_size(width:u32,height:u32,scale:f64)->PhysicalSize<u32>{
    let width=((1360.0*scale) as u32).min(width.saturating_sub(24)).max(1);
    let height=((1020.0*scale) as u32).min(height.saturating_sub(72)).max(1);
    PhysicalSize::new(width,height)
}
fn lock_window(w:&WebviewWindow,center:bool)->tauri::Result<()>{
    if w.is_minimized().unwrap_or(false){return Ok(());}
    let Some(m)=w.current_monitor()?.or_else(||w.primary_monitor().ok().flatten())else{return Ok(());};
    let area=m.work_area();let size=fit_size(area.size.width,area.size.height,m.scale_factor());
    let lock=w.state::<FixedWindow>();
    let changed={let mut target=lock.size.lock().unwrap();let changed=*target!=Some(size);*target=Some(size);changed};
    if !changed&&!center{return Ok(());}
    // Release old min/max before adapting to another monitor, then lock both.
    w.set_min_size(None::<PhysicalSize<u32>>)?;
    w.set_max_size(None::<PhysicalSize<u32>>)?;
    w.set_resizable(false)?;
    w.set_maximizable(false)?;
    w.set_size(size)?;
    w.set_min_size(Some(size))?;
    w.set_max_size(Some(size))?;
    if center{
        w.set_position(PhysicalPosition::new(area.position.x+(area.size.width.saturating_sub(size.width)/2) as i32,area.position.y+(area.size.height.saturating_sub(size.height)/2) as i32))?;
    }
    Ok(())
}
#[cfg(test)]
mod window_size_tests{
    use super::*;
    #[test]fn fixed_size_fits_desktop(){assert_eq!(fit_size(3440,1400,1.0),PhysicalSize::new(1360,1020));}
    #[test]fn fixed_size_fits_portrait(){assert_eq!(fit_size(1080,1880,1.0),PhysicalSize::new(1056,1020));}
    #[test]fn fixed_size_fits_high_dpi(){assert_eq!(fit_size(1920,1040,1.5),PhysicalSize::new(1896,968));}
}
fn main(){
    let Some(_instance)=single::Instance::acquire()else{return;};
    let emergency=Shortcut::from_str("F8").expect("valid emergency shortcut");
    let capture_key=Shortcut::from_str("F7").expect("valid capture shortcut");
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .manage(Engine::with_lease(Arc::new(input::click),Duration::from_secs(4)))
        .manage(Hotkeys::default())
        .manage(FixedWindow::default())
        .plugin(tauri_plugin_global_shortcut::Builder::new().with_handler(move|app,shortcut,event|{
            let engine=app.state::<Engine>();let keys=app.state::<Hotkeys>();
            if shortcut==&emergency{if event.state()==ShortcutState::Pressed{finish_selection(app,None,Err("captureCancelled".into()));engine.stop();}return;}
            if Shortcut::from_str("Escape").ok().as_ref()==Some(shortcut){if event.state()==ShortcutState::Pressed{finish_selection(app,None,Err("captureCancelled".into()));}return;}
            if shortcut==&capture_key{
                if event.state()==ShortcutState::Pressed{
                    let id={let p=keys.capture.lock().unwrap();if p.event.active&&!matches!(p.event.purpose.as_str(),"preview"|"shortcut"){Some(p.event.serial)}else{None}};
                    if let Some(id)=id{complete_capture(app,id);}
                }return;
            }
            let is_toggle=keys.current.lock().unwrap().as_ref().and_then(|k|Shortcut::from_str(k).ok()).is_some_and(|k|&k==shortcut);
            if is_toggle{match event.state(){
                ShortcutState::Pressed=>{if !keys.held.swap(true,Ordering::SeqCst){
                    if matches!(engine.status().phase,Phase::Running|Phase::Countdown|Phase::Paused|Phase::Stopping){engine.stop();}else{let _=checked_start(&engine,None);}
                }},
                ShortcutState::Released=>{keys.held.store(false,Ordering::SeqCst);}
            }}
        }).build())
        .setup(|app|{
            if let Some(w)=app.get_webview_window("main"){
                // Failure is surfaced rather than silently leaving a resizable window.
                lock_window(&w,true)?;
                let _=w.show();
            }
            let ok=app.global_shortcut().register(Shortcut::from_str("F8").unwrap()).is_ok();
            app.state::<Engine>().set_safety(ok&&cfg!(windows));
            app.state::<Hotkeys>().capture_registered.store(app.global_shortcut().register(Shortcut::from_str("F7").unwrap()).is_ok(),Ordering::SeqCst);
            if app.global_shortcut().register(Shortcut::from_str("F6").unwrap()).is_ok(){*app.state::<Hotkeys>().current.lock().unwrap()=Some("F6".into());}

            // Tray is explicitly optional. The stop command is always accessible, never a hidden auto-start.
            use tauri::menu::{Menu,MenuItem};
            let show=MenuItem::with_id(app,"show","Show ClickGlass",true,None::<&str>)?;
            let stop_item=MenuItem::with_id(app,"stop","Stop / F8",true,None::<&str>)?;
            let quit=MenuItem::with_id(app,"quit","Exit",true,None::<&str>)?;
            let menu=Menu::with_items(app,&[&show,&stop_item,&quit])?;
            let mut tray=tauri::tray::TrayIconBuilder::with_id("clickglass-tray").tooltip("ClickGlass").menu(&menu).on_menu_event(|app,event|match event.id().as_ref(){
                "stop"=>{finish_selection(app,None,Err("captureCancelled".into()));app.state::<Engine>().stop();},
                "show"=>{if let Some(w)=app.get_webview_window("main"){let _=w.show();let _=w.unminimize();let _=w.set_focus();}},
                "quit"=>{finish_selection(app,None,Err("captureCancelled".into()));app.state::<Engine>().stop();app.exit(0);},
                _=>{}
            });
            if let Some(icon)=app.default_window_icon(){tray=tray.icon(icon.clone());}
            let tray=tray.build(app)?;let _=tray.set_visible(false);
            Ok(())
        })
        .on_window_event(|window,event|{
            if window.label()!="main"{return;}
            match event{
                WindowEvent::CloseRequested{..}|WindowEvent::Destroyed=>{
                    finish_selection(window.app_handle(),None,Err("captureCancelled".into()));let e=window.state::<Engine>();e.set_safety(false);e.stop();window.app_handle().exit(0);
                }
                WindowEvent::ScaleFactorChanged{..}|WindowEvent::Moved(_)=>{
                    if let Some(w)=window.app_handle().get_webview_window("main"){let _=lock_window(&w,false);}
                }
                WindowEvent::Resized(actual)=>{
                    if let Some(w)=window.app_handle().get_webview_window("main"){
                        let target={*window.state::<FixedWindow>().size.lock().unwrap()};
                        if let Some(expected)=target{
                            if *actual!=expected&&!w.is_minimized().unwrap_or(true){let _=w.set_size(expected);}
                        }
                    }
                }
                _=>{}
            }
        })
        .invoke_handler(tauri::generate_handler![apply_config,start,stop,pause,resume,reset,status,begin_shortcut_record,finish_shortcut_record,begin_capture,begin_screen_pick,finish_screen_pick,cancel_capture,latest_capture,capture_available,screen_layout,show_point,hotkey,get_hotkey,set_topmost,set_tray,export_backup,import_backup,pick_background])
        .run(tauri::generate_context!()).expect("ClickGlass could not start");
}
