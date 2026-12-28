//! Local cancellable desktop click engine. No OS input is performed by this crate.
use std::{sync::{Arc,Mutex,Condvar,MutexGuard,atomic::{AtomicBool,Ordering}},thread,time::{Duration,Instant}};
#[cfg(windows)]
#[path = "highres.rs"]
mod highres;
pub type ClickFn=Arc<dyn Fn(&Config,&Cancellation)->Result<(),String>+Send+Sync>;
#[derive(Clone,Default)]
pub struct Cancellation(Arc<(AtomicBool,Mutex<()>,Condvar)>,Option<Instant>);
impl Cancellation {
    fn until(deadline:Instant)->Self{Self(Arc::default(),Some(deadline))}
    pub fn cancelled(&self)->bool{self.0.0.load(Ordering::SeqCst)||self.1.is_some_and(|d|Instant::now()>=d)}
    fn cancel(&self){let _guard=self.0.1.lock().unwrap_or_else(|e|e.into_inner());self.0.0.store(true,Ordering::SeqCst);self.0.2.notify_all();}
    /// Returns false when interrupted; adapters must release any pressed button.
    pub fn wait(&self,d:Duration)->bool{
        let d=d.min(self.1.map(|t|t.saturating_duration_since(Instant::now())).unwrap_or(d));
        let g=self.0.1.lock().unwrap_or_else(|e|e.into_inner());
        let _=self.0.2.wait_timeout_while(g,d,|_|!self.cancelled()).unwrap_or_else(|e|e.into_inner());!self.cancelled()
    }
}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(rename_all="lowercase"))]
pub enum Button{Left,Right,Middle}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(rename_all="lowercase"))]
pub enum Kind{Single,Double,Long}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(rename_all="lowercase"))]
pub enum Position{Cursor,Fixed,Sequence}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(rename_all="lowercase"))]
pub enum Mode{Count,Duration,Continuous}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize))]
pub struct Point{pub x:i32,pub y:i32}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(default))]
pub struct StepOptions{pub kind:Option<Kind>,pub interval_ms:Option<u64>,pub repeats:u32}
impl Default for StepOptions{fn default()->Self{Self{kind:None,interval_ms:None,repeats:1}}}
#[derive(Debug,Clone,Copy,PartialEq,Eq,PartialOrd,Ord)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize))]
pub struct DisplayRect{pub left:i32,pub top:i32,pub right:i32,pub bottom:i32,pub dpi:u32}
pub fn point_on_layout(p:Point,layout:&[DisplayRect])->bool{
    layout.iter().any(|r|p.x>=r.left&&p.x<r.right&&p.y>=r.top&&p.y<r.bottom)
}

#[derive(Debug,Clone,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize))]
pub struct Target{pub handle:u64,pub pid:u32,pub title:String}
#[derive(Debug,Clone,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(default))]
pub struct Config{
    pub button:Button,pub kind:Kind,pub interval_ms:u64,pub position:Position,pub x:i32,pub y:i32,
    pub mode:Mode,pub count:u64,pub duration_s:u64,pub delay_s:u64,
    pub hold_ms:u64,pub double_gap_ms:u64,pub points:Vec<Point>,pub sequence_steps:Vec<StepOptions>,pub target:Option<Target>,
    pub test_mode:bool,pub display_layout:Vec<DisplayRect>,
}
impl Default for Config{
    fn default()->Self{Self{button:Button::Left,kind:Kind::Single,interval_ms:100,position:Position::Cursor,x:0,y:0,mode:Mode::Count,count:20,duration_s:60,delay_s:3,hold_ms:250,double_gap_ms:40,points:vec![],sequence_steps:vec![],target:None,test_mode:false,display_layout:vec![]}}
}
impl Config{
    pub fn validate(&self)->Result<(),String>{
        if !(10..=600_000).contains(&self.interval_ms)||!(1..=1_000_000).contains(&self.count)||!(1..=3600).contains(&self.duration_s)||!(1..=10).contains(&self.delay_s)||!(10..=5000).contains(&self.hold_ms)||!(10..=500).contains(&self.double_gap_ms){return Err("invalid".into());}
        if self.kind==Kind::Long&&self.hold_ms>=self.interval_ms || self.kind==Kind::Double&&self.double_gap_ms>=self.interval_ms{return Err("gestureTiming".into());}
        if self.position==Position::Sequence&&(self.points.is_empty()||self.points.len()>20){return Err("invalidPoints".into());}
        if !self.sequence_steps.is_empty(){if self.position!=Position::Sequence||self.sequence_steps.len()!=self.points.len(){return Err("invalidPoints".into());}for step in &self.sequence_steps{let interval=step.interval_ms.unwrap_or(self.interval_ms);let kind=step.kind.unwrap_or(self.kind);if !(1..=100).contains(&step.repeats)||!(10..=600_000).contains(&interval){return Err("invalidPoints".into());}if kind==Kind::Long&&self.hold_ms>=interval||kind==Kind::Double&&self.double_gap_ms>=interval{return Err("gestureTiming".into());}}}
        if self.target.as_ref().is_some_and(|t|t.handle==0||t.pid==0||t.title.len()>512){return Err("invalidTarget".into());}
        if !self.test_mode&&!self.display_layout.is_empty(){
            let valid=match self.position{Position::Cursor=>true,Position::Fixed=>point_on_layout(Point{x:self.x,y:self.y},&self.display_layout),Position::Sequence=>self.points.iter().all(|p|point_on_layout(*p,&self.display_layout))};
            if !valid{return Err("bounds".into());}
        }
        if self.test_mode&&(self.mode!=Mode::Count||self.count>100){return Err("testLimit".into());}
        Ok(())
    }
}
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize),serde(rename_all="lowercase"))]
pub enum Phase{Idle,Countdown,Running,Paused,Stopping,Failed}
#[derive(Debug,Clone)]
#[cfg_attr(feature="serde",derive(serde::Serialize,serde::Deserialize))]
pub struct Status{
    pub phase:Phase,pub actions:u64,pub physical_clicks:u64,pub elapsed_ms:u64,pub remaining_ms:u64,
    pub remaining_actions:Option<u64>,pub reason:String,pub safety:bool,pub armed:bool,pub revision:u64,
    pub session_id:u64,pub session_config:Option<Config>,pub in_action:bool,pub selecting:bool,
}
struct Inner{
    config:Config,phase:Phase,safety:bool,armed:bool,revision:u64,session_id:u64,actions:u64,physical_clicks:u64,
    session_config:Option<Config>,active_started:Option<Instant>,elapsed:Duration,deadline:Option<Instant>,next_due:Option<Instant>,
    paused_from:Phase,paused_remaining:Duration,paused_due:Duration,reason:String,pending_reason:String,pending_fail:bool,
    worker_alive:bool,action:Option<Cancellation>,heartbeat:Instant,selecting:bool,
}
impl Inner{
    fn active(&self)->bool{self.worker_alive}
    fn elapsed(&self)->Duration{self.elapsed+self.active_started.map(|t|t.elapsed()).unwrap_or_default()}
    fn freeze(&mut self){self.elapsed=self.elapsed();self.active_started=None;}
    fn request_stop(&mut self,reason:&str,fail:bool){
        if !self.worker_alive{return;}
        self.freeze();self.phase=Phase::Stopping;self.pending_reason=reason.into();self.pending_fail=fail;
        if let Some(c)=&self.action{c.cancel();}
    }
    fn finish(&mut self,phase:Phase,reason:&str){
        self.freeze();self.deadline=None;self.next_due=None;self.phase=phase;self.reason=reason.into();self.worker_alive=false;self.action=None;
    }
}
struct Shared{
    state:Mutex<Inner>,wake:Condvar,sink:ClickFn,lease:Option<Duration>,
    #[cfg(windows)]
    fast_wait:Option<highres::FastWait>,
}
impl Shared {
    // All notifications happen while holding state; the private wake event extends
    // (does not replace) the Condvar used by stop, pause, countdown and long waits.
    fn notify_locked(&self) {
        self.wake.notify_all();
        #[cfg(windows)]
        if let Some(wait)=&self.fast_wait {wait.notify();}
    }
    fn wait_running<'a>(&'a self,s:MutexGuard<'a,Inner>,remaining:Duration)->MutexGuard<'a,Inner>{
        #[cfg(windows)]
        if remaining<=Duration::from_millis(30) {
            if let Some(wait)=&self.fast_wait {
                if wait.prepare(remaining) {
                    drop(s);
                    wait.wait();
                    return self.state.lock().unwrap_or_else(|e|e.into_inner());
                }
            }
        }
        self.wake.wait_timeout(s,remaining).unwrap_or_else(|e|e.into_inner()).0
    }
}
#[derive(Clone)]
pub struct Engine(Arc<Shared>);
impl Engine{
    pub fn new(sink:ClickFn)->Self{Self::make(sink,None)}
    pub fn with_lease(sink:ClickFn,lease:Duration)->Self{Self::make(sink,Some(lease))}
    fn make(sink:ClickFn,lease:Option<Duration>)->Self{
        let e=Self(Arc::new(Shared{state:Mutex::new(Inner{
            config:Config::default(),phase:Phase::Idle,safety:false,armed:false,revision:0,session_id:0,actions:0,physical_clicks:0,
            session_config:None,active_started:None,elapsed:Duration::ZERO,deadline:None,next_due:None,paused_from:Phase::Idle,
            paused_remaining:Duration::ZERO,paused_due:Duration::ZERO,reason:String::new(),pending_reason:String::new(),pending_fail:false,
            worker_alive:false,action:None,heartbeat:Instant::now(),selecting:false
        }),wake:Condvar::new(),sink,lease,
            #[cfg(windows)]
            fast_wait:highres::FastWait::new(),
        }));
        if let Some(lease)=lease{
            let weak=Arc::downgrade(&e.0);let tick=(lease/4).max(Duration::from_millis(10)).min(Duration::from_millis(150));
            thread::spawn(move||loop{
                thread::sleep(tick);let Some(shared)=weak.upgrade()else{break;};
                let mut s=shared.state.lock().unwrap_or_else(|e|e.into_inner());
                if s.heartbeat.elapsed()>lease&&s.phase!=Phase::Stopping{
                    s.armed=false;s.request_stop("connectionLost",true);shared.notify_locked();
                }
            });
        }
        e
    }
    fn state(&self)->MutexGuard<'_,Inner>{self.0.state.lock().unwrap_or_else(|e|e.into_inner())}
    pub fn heartbeat(&self){self.state().heartbeat=Instant::now();}
    pub fn apply(&self,revision:u64,config:Option<Config>)->Result<(),String>{
        let mut s=self.state();
        if s.selecting{return Err("selecting".into());}
        if revision<s.revision{return Err("stale".into());}
        if revision==s.revision&&s.armed{
            // Same revision may only acknowledge identical settings, never replace them.
            return if config.as_ref()==Some(&s.config){Ok(())}else{Err("stale".into())};
        }
        if s.active(){return Err("busy".into());}
        s.revision=revision;s.armed=false;
        if let Some(config)=config{config.validate()?;s.config=config;s.armed=true;}
        Ok(())
    }
    pub fn begin_selection(&self)->Result<(),String>{
        let mut s=self.state();
        if s.active()||s.selecting{return Err("busy".into());}
        s.selecting=true;s.armed=false;s.revision=s.revision.wrapping_add(1);Ok(())
    }
    pub fn end_selection(&self){
        let mut s=self.state();if s.selecting{s.selecting=false;s.armed=false;s.revision=s.revision.wrapping_add(1);}
    }
    pub fn armed_config(&self)->Result<Config,String>{
        let s=self.state();if s.selecting{return Err("selecting".into());}if !s.armed{return Err("invalid".into());}Ok(s.config.clone())
    }
    pub fn reject_start(&self,reason:&str){
        let mut s=self.state();if !s.active()&&!s.selecting{s.armed=false;s.phase=Phase::Failed;s.reason=reason.into();s.session_config=None;s.actions=0;s.physical_clicks=0;s.elapsed=Duration::ZERO;}
    }
    pub fn configure(&self,config:Config)->Result<(),String>{let r=self.state().revision+1;self.apply(r,Some(config))}
    pub fn set_safety(&self,safety:bool){
        let mut s=self.state();s.safety=safety;
        if !safety{s.armed=false;s.request_stop("safety",true);self.0.notify_locked();}
    }
    pub fn start_revision(&self,revision:u64)->Result<(),String>{self.start_inner(Some(revision))}
    pub fn start(&self)->Result<(),String>{self.start_inner(None)}
    fn start_inner(&self,revision:Option<u64>)->Result<(),String>{
        let mut s=self.state();
        if !s.safety{return Err("safety".into());}
        if s.selecting{return Err("selecting".into());}
        if s.active(){return Err("busy".into());}
        if !s.armed||revision.is_some_and(|r|r!=s.revision){return Err("invalid".into());}
        if self.0.lease.is_some_and(|l|s.heartbeat.elapsed()>l){return Err("connectionLost".into());}
        s.config.validate()?;
        s.session_id=s.session_id.wrapping_add(1);let id=s.session_id;
        let config=s.config.clone();s.session_config=Some(config.clone());s.actions=0;s.physical_clicks=0;s.elapsed=Duration::ZERO;s.active_started=None;
        s.phase=Phase::Countdown;s.deadline=Some(Instant::now()+Duration::from_secs(config.delay_s));s.next_due=None;s.reason.clear();s.worker_alive=true;
        let engine=self.clone();
        if thread::Builder::new().name("clickglass-worker".into()).spawn(move||engine.run(id,config)).is_err(){s.finish(Phase::Failed,"unknown");return Err("unknown".into());}
        Ok(())
    }
    pub fn stop(&self){
        let mut s=self.state();s.request_stop("userStop",false);self.0.notify_locked();
        let (_guard,_)=self.0.wake.wait_timeout_while(s,Duration::from_millis(500),|s|s.worker_alive).unwrap_or_else(|e|e.into_inner());
    }
    pub fn pause(&self)->Result<(),String>{
        let mut s=self.state();if !matches!(s.phase,Phase::Countdown|Phase::Running){return Err("busy".into());}
        let now=Instant::now();s.paused_from=s.phase;s.paused_remaining=s.deadline.map(|d|d.saturating_duration_since(now)).unwrap_or_default();
        s.paused_due=s.next_due.map(|d|d.saturating_duration_since(now)).unwrap_or_default();
        s.freeze();s.phase=Phase::Paused;
        if let Some(c)=&s.action{c.cancel();}self.0.notify_locked();
        let (s,_)=self.0.wake.wait_timeout_while(s,Duration::from_millis(500),|s|s.action.is_some()).unwrap_or_else(|e|e.into_inner());
        if s.action.is_some(){return Err("busy".into());}Ok(())
    }
    pub fn resume(&self)->Result<(),String>{
        let mut s=self.state();if s.phase!=Phase::Paused||s.action.is_some()||!s.safety{return Err("busy".into());}
        let now=Instant::now();s.phase=s.paused_from;s.deadline=Some(now+s.paused_remaining);
        if s.phase==Phase::Running{s.active_started=Some(now);s.next_due=Some(now+s.paused_due.max(Duration::from_millis(10)));}
        self.0.notify_locked();Ok(())
    }
    pub fn reset(&self)->Result<(),String>{
        let mut s=self.state();if s.active(){return Err("busy".into());}
        s.actions=0;s.physical_clicks=0;s.elapsed=Duration::ZERO;s.reason.clear();s.phase=Phase::Idle;s.session_config=None;Ok(())
    }
    pub fn status(&self)->Status{
        let s=self.state();
        let remaining=if s.phase==Phase::Paused{s.paused_remaining}else{s.deadline.map(|d|d.saturating_duration_since(Instant::now())).unwrap_or_default()};
        Status{phase:s.phase,actions:s.actions,physical_clicks:s.physical_clicks,elapsed_ms:s.elapsed().as_millis() as u64,
            remaining_ms:remaining.as_millis() as u64,remaining_actions:s.session_config.as_ref().filter(|c|c.mode==Mode::Count).map(|c|c.count.saturating_sub(s.actions)),
            reason:s.reason.clone(),safety:s.safety,armed:s.armed,revision:s.revision,session_id:s.session_id,session_config:s.session_config.clone(),in_action:s.action.is_some(),selecting:s.selecting}
    }
    fn run(&self,id:u64,config:Config){
        let mut s=self.state();
        loop{
            if s.session_id!=id||!s.worker_alive{return;}
            match s.phase{
                Phase::Stopping=>{let reason=s.pending_reason.clone();let phase=if s.pending_fail{Phase::Failed}else{Phase::Idle};s.finish(phase,&reason);self.0.notify_locked();return;},
                Phase::Paused=>{s=self.0.wake.wait(s).unwrap_or_else(|e|e.into_inner());},
                Phase::Countdown=>{
                    let until=s.deadline.unwrap();let remaining=until.saturating_duration_since(Instant::now());
                    if !remaining.is_zero(){s=self.0.wake.wait_timeout(s,remaining).unwrap_or_else(|e|e.into_inner()).0;continue;}
                    let now=Instant::now();s.phase=Phase::Running;s.active_started=Some(now);s.deadline=Some(now+Duration::from_secs(if config.mode==Mode::Duration{config.duration_s}else{3600}));s.next_due=Some(now);
                },
                Phase::Running=>{
                    let now=Instant::now();let deadline=s.deadline.unwrap();let due=s.next_due.unwrap();
                    if now>=deadline{let reason=if config.mode==Mode::Duration{"complete"}else{"timeout"};s.finish(Phase::Idle,reason);self.0.notify_locked();return;}
                    let remaining=due.min(deadline).saturating_duration_since(now);
                    if !remaining.is_zero(){s=self.0.wait_running(s,remaining);continue;}
                    let c=Cancellation::until(deadline);s.action=Some(c.clone());let mut action_cfg=config.clone();
                    if config.position==Position::Sequence{
                        let (idx,options)=if config.sequence_steps.is_empty(){((s.actions as usize)%config.points.len(),StepOptions::default())}else{
                            let cycle:u64=config.sequence_steps.iter().map(|o|u64::from(o.repeats)).sum();let mut rem=s.actions%cycle;
                            let mut found=(0,config.sequence_steps[0]);for (idx,step) in config.sequence_steps.iter().enumerate(){found=(idx,*step);if rem<u64::from(step.repeats){break;}rem-=u64::from(step.repeats);}found
                        };
                        let pt=config.points[idx];action_cfg.position=Position::Fixed;action_cfg.x=pt.x;action_cfg.y=pt.y;
                        action_cfg.kind=options.kind.unwrap_or(config.kind);action_cfg.interval_ms=options.interval_ms.unwrap_or(config.interval_ms);action_cfg.sequence_steps.clear();
                    }
                    drop(s);
                    let result=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||(self.0.sink)(&action_cfg,&c)));
                    s=self.state();s.action=None;self.0.notify_locked();
                    match result{
                        Ok(Ok(()))=>{s.actions+=1;s.physical_clicks+=if action_cfg.kind==Kind::Double{2}else{1};},
                        Ok(Err(reason)) if reason=="cancelled"&&matches!(s.phase,Phase::Paused|Phase::Stopping)=>{},
                        Ok(Err(reason)) if reason=="cancelled"&&Instant::now()>=deadline=>{let reason=if config.mode==Mode::Duration{"complete"}else{"timeout"};s.finish(Phase::Idle,reason);self.0.notify_locked();return;},
                        Ok(Err(reason))=>{s.finish(Phase::Failed,&reason);self.0.notify_locked();return;},
                        Err(_)=>{s.finish(Phase::Failed,"unknown");self.0.notify_locked();return;}
                    }
                    if s.phase==Phase::Stopping{continue;}
                    if config.mode==Mode::Count&&s.actions>=config.count{s.finish(Phase::Idle,"complete");self.0.notify_locked();return;}
                    if s.phase==Phase::Running{
                        let step=Duration::from_millis(action_cfg.interval_ms);let initial_due=due+step;let now=Instant::now();s.next_due=Some(if initial_due>now{initial_due}else{now+step});
                    }
                },
                _=>{s.finish(Phase::Failed,"unknown");self.0.notify_locked();return;}
            }
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    use std::{sync::atomic::{AtomicUsize,Ordering},thread,time::{Duration,Instant}};
    fn setup() -> (Engine,Arc<AtomicUsize>) {
        let calls=Arc::new(AtomicUsize::new(0)); let c=calls.clone();
        let e=Engine::new(Arc::new(move |_,_|{c.fetch_add(1,Ordering::SeqCst);Ok(())}));
        e.set_safety(true); (e,calls)
    }
    fn wait_until(e:&Engine,predicate:impl Fn(&Status)->bool) {
        let end=Instant::now()+Duration::from_secs(4);
        loop{let s=e.status();if predicate(&s){return;}assert!(Instant::now()<end,"timeout: {:?}",s);thread::sleep(Duration::from_millis(5));}
    }
    fn cfg()->Config{Config{interval_ms:20,count:3,delay_s:1,..Config::default()}}
    #[test] fn rejects_invalid_bounds(){
        for c in [Config{interval_ms:0,..cfg()},Config{interval_ms:9,..cfg()},Config{interval_ms:600001,..cfg()},Config{count:0,..cfg()},Config{count:1000001,..cfg()},Config{duration_s:0,..cfg()},Config{duration_s:3601,..cfg()},Config{delay_s:0,..cfg()},Config{delay_s:11,..cfg()}]{assert!(c.validate().is_err());}
    }
    #[test] fn requires_stop_hotkey(){let e=Engine::new(Arc::new(|_,_|Ok(())));assert!(e.start().is_err());}
    #[test] fn count_run_has_exact_actions(){let(e,c)=setup();e.configure(cfg()).unwrap();e.start().unwrap();wait_until(&e,|s|s.reason=="complete");assert_eq!(c.load(Ordering::SeqCst),3);assert_eq!(e.status().actions,3);}
    #[test] fn refuses_second_start_and_edit_while_active(){let(e,_)=setup();e.configure(cfg()).unwrap();e.start().unwrap();assert!(e.start().is_err());assert!(e.configure(cfg()).is_err());e.stop();}
    #[test] fn stop_cancels_countdown_and_restart(){let(e,c)=setup();e.configure(cfg()).unwrap();e.start().unwrap();e.stop();thread::sleep(Duration::from_millis(1100));assert_eq!(c.load(Ordering::SeqCst),0);e.start().unwrap();wait_until(&e,|s|s.reason=="complete");assert_eq!(c.load(Ordering::SeqCst),3);}
    #[test] fn stop_interrupts_long_wait(){let(e,c)=setup();e.configure(Config{interval_ms:600000,mode:Mode::Continuous,..cfg()}).unwrap();e.start().unwrap();wait_until(&e,|s|s.actions==1);let t=Instant::now();e.stop();assert!(t.elapsed()<Duration::from_millis(200));assert_eq!(e.status().phase,Phase::Idle);thread::sleep(Duration::from_millis(40));assert_eq!(c.load(Ordering::SeqCst),1);}
    #[test] fn duration_does_not_send_after_deadline(){let(e,c)=setup();e.configure(Config{interval_ms:600000,mode:Mode::Duration,duration_s:1,..cfg()}).unwrap();e.start().unwrap();wait_until(&e,|s|s.reason=="complete");assert_eq!(c.load(Ordering::SeqCst),1);}
    #[test] fn input_error_stops_without_phantom_count(){let e=Engine::new(Arc::new(|_,_|Err("input".into())));e.set_safety(true);e.configure(cfg()).unwrap();e.start().unwrap();wait_until(&e,|s|s.phase==Phase::Failed);assert_eq!(e.status().actions,0);assert_eq!(e.status().reason,"input");}
    #[test] fn loss_of_safety_cancels(){let(e,c)=setup();e.configure(cfg()).unwrap();e.start().unwrap();e.set_safety(false);thread::sleep(Duration::from_millis(1100));assert_eq!(c.load(Ordering::SeqCst),0);assert!(e.start().is_err());}

    #[test] fn stale_revision_cannot_rearm(){
        let(e,_)=setup();
        e.apply(2,Some(cfg())).unwrap();
        e.apply(3,None).unwrap();
        assert!(e.apply(2,Some(cfg())).is_err());
        assert!(e.start().is_err());
        e.apply(4,Some(cfg())).unwrap();
        assert!(e.start_revision(3).is_err());
        assert!(e.start_revision(4).is_ok());e.stop();
    }
    #[test] fn pause_resume_retains_count(){
        let(e,c)=setup();
        e.configure(Config{interval_ms:200,count:4,..cfg()}).unwrap();e.start().unwrap();
        wait_until(&e,|s|s.actions==1);e.pause().unwrap();let n=c.load(Ordering::SeqCst);
        thread::sleep(Duration::from_millis(350));assert_eq!(c.load(Ordering::SeqCst),n);
        assert_eq!(e.status().phase,Phase::Paused);e.resume().unwrap();
        wait_until(&e,|s|s.reason=="complete");assert_eq!(c.load(Ordering::SeqCst),4);
    }
    #[test] fn reset_clears_session_only_when_idle(){
        let(e,_)=setup();e.configure(cfg()).unwrap();e.start().unwrap();assert!(e.reset().is_err());
        wait_until(&e,|s|s.reason=="complete");e.reset().unwrap();assert_eq!(e.status().actions,0);assert!(e.status().reason.is_empty());
    }
    #[test] fn heartbeat_timeout_prevents_further_input(){
        let calls=Arc::new(AtomicUsize::new(0));let out=calls.clone();
        let e=Engine::with_lease(Arc::new(move |_,_|{out.fetch_add(1,Ordering::SeqCst);Ok(())}),Duration::from_millis(120));
        e.set_safety(true);e.configure(cfg()).unwrap();e.heartbeat();e.start().unwrap();
        wait_until(&e,|s|s.reason=="connectionLost");assert_eq!(calls.load(Ordering::SeqCst),0);assert!(e.start().is_err());
    }

    #[test] fn held_input_is_released_by_stop(){
        let held=Arc::new(AtomicUsize::new(0));let h=held.clone();
        let e=Engine::new(Arc::new(move|_,c|{h.store(1,Ordering::SeqCst);let done=c.wait(Duration::from_secs(5));h.store(0,Ordering::SeqCst);if done{Ok(())}else{Err("cancelled".into())}}));
        e.set_safety(true);e.configure(cfg()).unwrap();e.start().unwrap();wait_until(&e,|s|s.in_action);e.stop();
        assert_eq!(held.load(Ordering::SeqCst),0);assert_eq!(e.status().phase,Phase::Idle);
    }
    #[test] fn duration_interrupts_a_long_gesture(){
        let e=Engine::new(Arc::new(|_,c|if c.wait(Duration::from_secs(5)){Ok(())}else{Err("cancelled".into())}));
        e.set_safety(true);e.configure(Config{mode:Mode::Duration,duration_s:1,..cfg()}).unwrap();e.start().unwrap();
        wait_until(&e,|s|s.reason=="complete");assert_eq!(e.status().phase,Phase::Idle);
        assert!(e.status().elapsed_ms<1300);
    }

    #[test] fn sequence_cycles_points_in_order(){
        let points=Arc::new(Mutex::new(Vec::new()));let out=points.clone();
        let e=Engine::new(Arc::new(move|c,_|{out.lock().unwrap().push((c.x,c.y));Ok(())}));
        e.set_safety(true);e.configure(Config{position:Position::Sequence,points:vec![Point{x:1,y:2},Point{x:3,y:4}],count:3,..cfg()}).unwrap();
        e.start().unwrap();wait_until(&e,|s|s.reason=="complete");
        assert_eq!(*points.lock().unwrap(),vec![(1,2),(3,4),(1,2)]);
    }
    #[test] fn pause_during_countdown_does_not_click(){
        let(e,c)=setup();e.configure(cfg()).unwrap();e.start().unwrap();e.pause().unwrap();
        thread::sleep(Duration::from_millis(1100));assert_eq!(c.load(Ordering::SeqCst),0);
        e.resume().unwrap();wait_until(&e,|s|s.reason=="complete");assert_eq!(c.load(Ordering::SeqCst),3);
    }
    #[test] fn invalid_gestures_and_window_handles_are_rejected(){
        for c in [Config{kind:Kind::Long,hold_ms:100,..cfg()},Config{kind:Kind::Double,double_gap_ms:100,..cfg()},Config{position:Position::Sequence,..cfg()},Config{target:Some(Target{handle:0,pid:1,title:"X".into()}),..cfg()},Config{test_mode:true,count:101,..cfg()}]{assert!(c.validate().is_err());}
    }
}


#[cfg(test)]
mod selection_regression {
 use super::*;
 #[test]
 fn selection_disarms_and_blocks_start_until_new_settings(){
  let e=Engine::new(Arc::new(|_,_|Ok(())));e.set_safety(true);e.configure(Config::default()).unwrap();
  e.begin_selection().unwrap();
  assert!(e.start().is_err());assert!(e.configure(Config::default()).is_err());assert!(!e.status().armed);
  e.end_selection();assert!(e.start().is_err());
  e.configure(Config::default()).unwrap();assert!(e.status().armed);
 }
 #[test]
 fn capture_cannot_begin_while_countdown_active(){
  let e=Engine::new(Arc::new(|_,_|Ok(())));e.set_safety(true);e.configure(Config::default()).unwrap();e.start().unwrap();
  assert!(e.begin_selection().is_err());e.stop();assert!(e.begin_selection().is_ok());e.end_selection();
 }
 #[test]
 fn negative_monitor_coordinates_and_gaps_are_validated(){
  let monitors=vec![DisplayRect{left:-1920,top:0,right:0,bottom:1080,dpi:96},DisplayRect{left:0,top:100,right:2560,bottom:1540,dpi:144}];
  assert!(point_on_layout(Point{x:-1,y:10},&monitors));
  assert!(!point_on_layout(Point{x:100,y:0},&monitors));
  assert!(point_on_layout(Point{x:0,y:100},&monitors));
  assert!(!point_on_layout(Point{x:2560,y:100},&monitors));
 }
}

#[cfg(test)]
mod sequence_options_tests {
 use super::*;
 #[test]
 fn options_apply_each_repeat_and_physical_count(){
  let observed=Arc::new(Mutex::new(Vec::new()));let out=observed.clone();
  let e=Engine::new(Arc::new(move|c,_|{out.lock().unwrap().push((c.x,c.kind,c.interval_ms));Ok(())}));
  e.set_safety(true);
  let config=Config{position:Position::Sequence,points:vec![Point{x:1,y:2},Point{x:3,y:4}],sequence_steps:vec![StepOptions{kind:Some(Kind::Double),interval_ms:Some(60),repeats:2},StepOptions{kind:Some(Kind::Single),interval_ms:Some(15),repeats:1}],count:4,delay_s:1,..Config::default()};
  e.configure(config).unwrap();e.start().unwrap();
  let until=Instant::now()+Duration::from_secs(4);while e.status().reason!="complete"{assert!(Instant::now()<until);thread::sleep(Duration::from_millis(5));}
  assert_eq!(*observed.lock().unwrap(),vec![(1,Kind::Double,60),(1,Kind::Double,60),(3,Kind::Single,15),(1,Kind::Double,60)]);
  assert_eq!(e.status().physical_clicks,7);
 }
 #[test] fn rejects_invalid_sequence_options(){
  let c=Config{position:Position::Sequence,points:vec![Point{x:1,y:2}],sequence_steps:vec![StepOptions{kind:Some(Kind::Long),interval_ms:Some(10),repeats:1}],..Config::default()};
  assert!(c.validate().is_err());
 }
}

#[cfg(all(test,windows))]
mod high_rate_tests {
    use super::*;
    #[test]
    #[ignore = "timing regression: run in quiet Windows environment with high-resolution timer support"]
    fn high_rate_10ms_target() {
        let instants=Arc::new(Mutex::new(Vec::new()));
        let out=instants.clone();
        let e=Engine::new(Arc::new(move|_,_|{out.lock().unwrap().push(Instant::now());Ok(())}));
        e.set_safety(true);
        e.configure(Config{interval_ms:10,mode:Mode::Duration,duration_s:3,delay_s:1,..Config::default()}).unwrap();
        e.start().unwrap();
        let max=Instant::now()+Duration::from_secs(7);
        while e.status().reason!="complete" {assert!(Instant::now()<max);thread::sleep(Duration::from_millis(10));}
        let status=e.status();
        let cps=status.actions as f64*1000./status.elapsed_ms as f64;
        println!("target 100 CPS, achieved {:.2} CPS, {} actions",cps,status.actions);
        assert!(cps>=85.0,"coarse timing regression: achieved {cps:.2} CPS");
        assert!(cps<=101.0,"rate exceeds configured target: {cps:.2} CPS");
    }

    fn wait_for(e:&Engine,pred:impl Fn(&Status)->bool){
        let deadline=Instant::now()+Duration::from_secs(5);
        while !pred(&e.status()) {assert!(Instant::now()<deadline,"waiting for status");thread::sleep(Duration::from_millis(2));}
    }
    fn running_engine(interval_ms:u64)->(Engine,Arc<std::sync::atomic::AtomicU64>){
        use std::sync::atomic::AtomicU64;
        let calls=Arc::new(AtomicU64::new(0));
        let out=calls.clone();
        let e=Engine::new(Arc::new(move|_,_|{out.fetch_add(1,Ordering::SeqCst);Ok(())}));
        e.set_safety(true);
        e.configure(Config{interval_ms,mode:Mode::Continuous,delay_s:1,..Config::default()}).unwrap();
        (e,calls)
    }
    #[test]
    fn high_rate_pause_resume_and_stop_preserve_action_boundary(){
        let (e,calls)=running_engine(10);
        e.start().unwrap();
        for _ in 0..8 {
            let n=calls.load(Ordering::SeqCst);
            wait_for(&e,|s|s.actions>n);
            e.pause().unwrap();
            let n=calls.load(Ordering::SeqCst);
            thread::sleep(Duration::from_millis(45));
            assert_eq!(calls.load(Ordering::SeqCst),n,"click during pause");
            assert_eq!(e.status().phase,Phase::Paused);
            e.resume().unwrap();
        }
        let t=Instant::now();e.stop();
        assert!(t.elapsed()<Duration::from_millis(200));
        assert_eq!(e.status().phase,Phase::Idle);
        let n=calls.load(Ordering::SeqCst);
        thread::sleep(Duration::from_millis(55));
        assert_eq!(calls.load(Ordering::SeqCst),n,"click after stop");
    }
    #[test]
    fn high_rate_lease_loss_cancels_active_worker(){
        use std::sync::atomic::AtomicU64;
        let calls=Arc::new(AtomicU64::new(0));let out=calls.clone();
        let e=Engine::with_lease(Arc::new(move|_,_|{out.fetch_add(1,Ordering::SeqCst);Ok(())}),Duration::from_millis(250));
        e.set_safety(true);
        e.configure(Config{interval_ms:10,mode:Mode::Continuous,delay_s:1,..Config::default()}).unwrap();
        e.start().unwrap();
        let deadline=Instant::now()+Duration::from_secs(4);
        while e.status().actions<5 {assert!(Instant::now()<deadline);e.heartbeat();thread::sleep(Duration::from_millis(20));}
        wait_for(&e,|s|s.phase==Phase::Failed);
        assert_eq!(e.status().reason,"connectionLost");
        let n=calls.load(Ordering::SeqCst);thread::sleep(Duration::from_millis(50));
        assert_eq!(calls.load(Ordering::SeqCst),n);
        assert!(e.start().is_err());
    }
    #[test]
    fn high_rate_unavailable_timer_falls_back_to_condvar(){
        let (mut e,calls)=running_engine(10);
        Arc::get_mut(&mut e.0).unwrap().fast_wait=None;
        e.start().unwrap();
        wait_for(&e,|s|s.actions>=3);
        e.stop();assert_eq!(e.status().phase,Phase::Idle);
        let n=calls.load(Ordering::SeqCst);thread::sleep(Duration::from_millis(50));
        assert_eq!(calls.load(Ordering::SeqCst),n);
    }
    #[test]
    fn late_sink_does_not_trigger_catch_up_burst(){
        let times=Arc::new(Mutex::new(Vec::new()));let o=times.clone();
        let e=Engine::new(Arc::new(move|_,_|{o.lock().unwrap().push(Instant::now());thread::sleep(Duration::from_millis(35));Ok(())}));
        e.set_safety(true);
        e.configure(Config{interval_ms:10,count:5,delay_s:1,..Config::default()}).unwrap();
        e.start().unwrap();wait_for(&e,|s|s.reason=="complete");
        assert!(times.lock().unwrap().windows(2).all(|w|w[1].duration_since(w[0])>=Duration::from_millis(35)));
    }
}
