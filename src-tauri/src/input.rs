use clickglass_engine::{Button,Cancellation,Config,DisplayRect,Kind,Point,Position,Target};
#[derive(Clone,serde::Serialize)]
pub struct Capture{pub x:i32,pub y:i32,pub target:Option<Target>}
#[cfg(windows)]
mod win{
    use super::*;use std::{ffi::c_void,time::{Duration,Instant}};
    type Hwnd=*mut c_void;
    #[repr(C)] #[derive(Clone,Copy)] struct WinPoint{x:i32,y:i32}
    #[repr(C)] struct Rect{left:i32,top:i32,right:i32,bottom:i32}
    type MonitorProc=unsafe extern "system" fn(Hwnd,Hwnd,*mut Rect,isize)->i32;
    #[link(name="shcore")] extern "system"{fn GetDpiForMonitor(monitor:Hwnd,kind:i32,x:*mut u32,y:*mut u32)->i32;}

    #[repr(C)] #[derive(Clone,Copy)] struct MouseInput{dx:i32,dy:i32,data:u32,flags:u32,time:u32,extra:usize}
    #[repr(C)] #[derive(Clone,Copy)] union InputData{mouse:MouseInput}
    #[repr(C)] #[derive(Clone,Copy)] struct Input{kind:u32,data:InputData}
    #[link(name="user32")] extern "system"{
        fn GetCursorPos(point:*mut WinPoint)->i32;fn SetCursorPos(x:i32,y:i32)->i32;
        fn EnumDisplayMonitors(dc:Hwnd,rect:*const Rect,proc:MonitorProc,data:isize)->i32;fn MonitorFromPoint(point:WinPoint,flags:u32)->Hwnd;fn WindowFromPoint(point:WinPoint)->Hwnd;
        fn GetAncestor(hwnd:Hwnd,flags:u32)->Hwnd;fn GetWindowThreadProcessId(hwnd:Hwnd,pid:*mut u32)->u32;
        fn SendInput(count:u32,inputs:*const Input,size:i32)->u32;
        fn GetForegroundWindow()->Hwnd;fn IsWindow(hwnd:Hwnd)->i32;
        fn GetWindowTextW(hwnd:Hwnd,text:*mut u16,n:i32)->i32;
    }
    #[test]fn input_abi_size(){assert_eq!(std::mem::size_of::<Input>(),if cfg!(target_pointer_width="64"){40}else{28});}
    unsafe extern "system" fn enum_monitor(m:Hwnd,_:Hwnd,rect:*mut Rect,data:isize)->i32{
        if rect.is_null()||data==0{return 0;}
        let r=&*rect;let(mut x,mut y)=(0u32,0u32);
        let dpi=if GetDpiForMonitor(m,0,&mut x,&mut y)==0{x}else{0};
        let v=&mut *(data as *mut Vec<DisplayRect>);
        if r.right>r.left&&r.bottom>r.top{v.push(DisplayRect{left:r.left,top:r.top,right:r.right,bottom:r.bottom,dpi});}1
    }
    pub fn layout()->Result<Vec<DisplayRect>,String>{
        let mut list:Vec<DisplayRect>=vec![];
        if unsafe{EnumDisplayMonitors(std::ptr::null_mut(),std::ptr::null(),enum_monitor,(&mut list as *mut Vec<DisplayRect>) as isize)}==0||list.is_empty(){return Err("displayUnavailable".into());}
        list.sort();list.dedup();Ok(list)
    }
    pub fn prepare(c:&mut Config)->Result<(),String>{
        if c.test_mode{c.display_layout.clear();return Ok(());}
        let current=layout()?;if c.position!=Position::Cursor&&(c.display_layout.is_empty()||c.display_layout!=current){return Err("displayChanged".into());}c.display_layout=current;c.validate()
    }
    pub fn preflight(c:&Config)->Result<(),String>{
        if c.test_mode{return Ok(());}
        if c.display_layout.is_empty()||layout()?!=c.display_layout{return Err("displayChanged".into());}
        if let Some(t)=&c.target{
            let hwnd=t.handle as usize as Hwnd;let mut pid=0;
            if unsafe{IsWindow(hwnd)}==0{return Err("targetLost".into());}
            unsafe{GetWindowThreadProcessId(hwnd,&mut pid);}
            if pid!=t.pid{return Err("targetLost".into());}
        }
        c.validate()
    }
    pub fn point()->Result<Point,String>{let mut p=WinPoint{x:0,y:0};if unsafe{GetCursorPos(&mut p)}==0{return Err("input".into());}Ok(Point{x:p.x,y:p.y})}
    fn window_at(p:Point)->Result<(Hwnd,u32),String>{
        let p=WinPoint{x:p.x,y:p.y};unsafe{
            if MonitorFromPoint(p,0).is_null(){return Err("bounds".into());}
            let hit=WindowFromPoint(p);if hit.is_null(){return Err("invalidTarget".into());}
            let root=GetAncestor(hit,2);let hwnd=if root.is_null(){hit}else{root};let mut pid=0;
            GetWindowThreadProcessId(hwnd,&mut pid);if pid==std::process::id(){return Err("own".into());}
            if pid==0{return Err("invalidTarget".into());}Ok((hwnd,pid))
        }
    }
    pub fn capture()->Result<Capture,String>{
        let p=point()?;let (hwnd,pid)=window_at(p)?;let target=Some({
            let mut title=[0u16;256];let n=unsafe{GetWindowTextW(hwnd,title.as_mut_ptr(),title.len() as i32)}.max(0) as usize;
            Target{handle:hwnd as usize as u64,pid,title:String::from_utf16_lossy(&title[..n]).chars().take(120).collect()}
        });Ok(Capture{x:p.x,y:p.y,target})
    }
    fn check(p:Point,lock:Option<&Target>)->Result<(),String>{
        let (hwnd,pid)=window_at(p)?;
        if let Some(t)=lock{
            let expected=t.handle as usize as Hwnd;
            // A selected window must still exist, own the point, and be foreground.
            let foreground=unsafe{GetForegroundWindow()};let root=unsafe{GetAncestor(foreground,2)};
            if hwnd!=expected||pid!=t.pid||unsafe{IsWindow(expected)}==0||(if root.is_null(){foreground}else{root})!=expected{return Err("targetLost".into());}
        }
        Ok(())
    }
    fn event(flags:u32)->Input{Input{kind:0,data:InputData{mouse:MouseInput{dx:0,dy:0,data:0,flags,time:0,extra:0}}}}
    fn send(flags:&[u32])->Result<(),String>{
        let ev:Vec<_>=flags.iter().copied().map(event).collect();let n=unsafe{SendInput(ev.len() as u32,ev.as_ptr(),std::mem::size_of::<Input>() as i32)};
        if n!=ev.len() as u32{return Err("input".into());}Ok(())
    }
    fn pair(down:u32,up:u32)->Result<(),String>{match send(&[down,up]){Ok(())=>Ok(()),Err(e)=>{let _=send(&[up]);Err(e)}}}
    fn place(c:&Config)->Result<(),String>{
        preflight(c)?;
        if c.position==Position::Fixed{
            let p=Point{x:c.x,y:c.y};check(p,c.target.as_ref())?;
            if unsafe{SetCursorPos(p.x,p.y)}==0{return Err("input".into());}
            let actual=point()?;if actual!=p{return Err("bounds".into());}
        }
        check(point()?,c.target.as_ref())
    }
    fn guarded_wait(c:&Config,cancel:&Cancellation,d:Duration)->Result<(),String>{
        let end=Instant::now()+d;
        loop{
            if cancel.cancelled(){return Err("cancelled".into());}
            preflight(c)?;
            if c.target.is_some(){check(point()?,c.target.as_ref())?;}
            let left=end.saturating_duration_since(Instant::now());
            if left.is_zero(){return Ok(());}
            if !cancel.wait(left.min(Duration::from_millis(50))){return Err("cancelled".into());}
        }
    }
    pub fn click(c:&Config,cancel:&Cancellation)->Result<(),String>{
        if cancel.cancelled(){return Err("cancelled".into());}
        if c.test_mode{
            // Explicit test mode never sends OS input; timing/cancellation still exercise the engine.
            let duration=match c.kind{Kind::Single=>0,Kind::Double=>c.double_gap_ms,Kind::Long=>c.hold_ms};
            return if cancel.wait(Duration::from_millis(duration)){Ok(())}else{Err("cancelled".into())};
        }
        place(c)?;if cancel.cancelled(){return Err("cancelled".into());}
        let(down,up)=match c.button{Button::Left=>(0x2,0x4),Button::Right=>(0x8,0x10),Button::Middle=>(0x20,0x40)};
        match c.kind{
            Kind::Single=>pair(down,up),
            Kind::Double=>{
                pair(down,up)?;
                guarded_wait(c,cancel,Duration::from_millis(c.double_gap_ms))?;
                place(c)?;if cancel.cancelled(){return Err("cancelled".into());}pair(down,up)
            },
            Kind::Long=>{
                send(&[down])?;
                // Always release, including pause, stop, and deadline. No long wait holds the engine mutex.
                let done=guarded_wait(c,cancel,Duration::from_millis(c.hold_ms));let release=send(&[up]);
                if release.is_err(){let _=send(&[up]);return Err("input".into());}
                done
            }
        }
    }
}
#[cfg(windows)]pub use win::{click,capture,point,layout,prepare,preflight};
#[cfg(not(windows))]pub fn click(_: &Config,_:&Cancellation)->Result<(),String>{Err("unsupported".into())}
#[cfg(not(windows))]pub fn capture()->Result<Capture,String>{Err("unsupported".into())}

#[cfg(not(windows))]pub fn layout()->Result<Vec<DisplayRect>,String>{Err("unsupported".into())}
#[cfg(not(windows))]pub fn point()->Result<Point,String>{Err("unsupported".into())}
#[cfg(not(windows))]pub fn prepare(_: &mut Config)->Result<(),String>{Err("unsupported".into())}
#[cfg(not(windows))]pub fn preflight(_: &Config)->Result<(),String>{Err("unsupported".into())}
