#[derive(Default)]
pub struct PreviewBuild {
    serial: Option<u64>,
    cancelled: bool,
}
#[derive(Debug,PartialEq,Eq)]
pub enum BuildResult { Ready, Cancelled, Stale }
impl PreviewBuild {
    pub fn begin(&mut self, serial:u64){self.serial=Some(serial);self.cancelled=false;}
    pub fn defer_cleanup(&mut self, serial:u64)->bool{
        if self.serial!=Some(serial){return false;}
        self.cancelled=true;true
    }
    pub fn finish(&mut self,serial:u64)->BuildResult{
        if self.serial!=Some(serial){return BuildResult::Stale;}
        let result=if self.cancelled{BuildResult::Cancelled}else{BuildResult::Ready};
        *self=Self::default();result
    }
}

pub fn marker_label(serial:u64)->String{format!("point-marker-{serial}")}

#[cfg(test)]
mod race_tests{
    use super::*;
    #[test]
    fn cancel_during_build_defers_cleanup_to_builder(){
        let mut state=PreviewBuild::default();
        state.begin(41);
        assert!(state.defer_cleanup(41),"cancel cannot release selection before pending window creation returns");
        assert_eq!(state.finish(41),BuildResult::Cancelled);
        assert_eq!(state.finish(41),BuildResult::Stale);
    }
    #[test]
    fn marker_names_are_unique_to_selection_serial(){
        assert_ne!(marker_label(41),marker_label(42));
        assert_eq!(marker_label(41),"point-marker-41");
    }
    #[test]
    fn success_hands_cleanup_to_normal_timeout_or_cancel(){
        let mut state=PreviewBuild::default();
        state.begin(41);
        assert_eq!(state.finish(41),BuildResult::Ready);
        assert!(!state.defer_cleanup(41));
    }
    #[test]
    fn stale_cancel_and_completion_do_not_touch_current_build(){
        let mut state=PreviewBuild::default();
        state.begin(42);
        assert!(!state.defer_cleanup(41));
        assert_eq!(state.finish(41),BuildResult::Stale);
        assert!(state.defer_cleanup(42));
        assert_eq!(state.finish(42),BuildResult::Cancelled);
    }
}


#[cfg(test)]
mod tests {
    #[test]
    fn startup_has_no_hidden_point_marker_webview() {
        let source=include_str!("main.rs");
        let setup=source.split(".setup(|app|").nth(1).expect("startup setup");
        let setup=setup.split(".on_window_event").next().unwrap();
        assert!(!setup.contains("marker.html"),"startup eagerly creates the hidden marker WebView");
    }
}

