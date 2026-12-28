//! Optional Windows worker wait: a private high-resolution timer and wake event.
//! No change to the process/system timer resolution or thread priority.
use std::{
    ffi::c_void,
    os::windows::io::{AsRawHandle, FromRawHandle, OwnedHandle, RawHandle},
    ptr,
    sync::atomic::{AtomicBool, Ordering},
    time::Duration,
};
#[link(name = "kernel32")]
extern "system" {
    fn CreateWaitableTimerExW(attr: *mut c_void, name: *const u16, flags: u32, access: u32) -> RawHandle;
    fn CreateEventW(attr: *mut c_void, manual: i32, initial: i32, name: *const u16) -> RawHandle;
    fn ResetEvent(event: RawHandle) -> i32;
    fn SetEvent(event: RawHandle) -> i32;
    fn SetWaitableTimer(timer: RawHandle, due: *const i64, period: i32, completion: *mut c_void, arg: *mut c_void, resume: i32) -> i32;
    fn WaitForMultipleObjects(count: u32, handles: *const RawHandle, wait_all: i32, timeout: u32) -> u32;
    fn CancelWaitableTimer(timer: RawHandle) -> i32;
}
pub(super) struct FastWait {
    timer: OwnedHandle,
    event: OwnedHandle,
    disabled: AtomicBool,
}
impl FastWait {
    pub(super) fn new() -> Option<Self> {
        // SAFETY: unnamed, non-inheritable auto-reset objects; null indicates failure.
        // OwnedHandle owns each successful handle and closes it exactly once on drop.
        unsafe {
            const CREATE_WAITABLE_TIMER_HIGH_RESOLUTION: u32 = 2;
            const TIMER_MODIFY_STATE_AND_SYNCHRONIZE: u32 = 0x0010_0002;
            let timer = CreateWaitableTimerExW(ptr::null_mut(), ptr::null(), CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_MODIFY_STATE_AND_SYNCHRONIZE);
            if timer.is_null() { return None; }
            let timer = OwnedHandle::from_raw_handle(timer);
            let event = CreateEventW(ptr::null_mut(), 0, 0, ptr::null());
            if event.is_null() { return None; }
            Some(Self { timer, event: OwnedHandle::from_raw_handle(event), disabled: AtomicBool::new(false) })
        }
    }
    // Only the worker calls prepare; caller must hold the engine state lock.
    // Reset occurs BEFORE releasing that lock, so a subsequent notifier cannot be erased.
    pub(super) fn prepare(&self, duration: Duration) -> bool {
        if self.disabled.load(Ordering::Relaxed) { return false; }
        // Relative, negative 100ns count; round up so we never intentionally wake early.
        let due = -(duration.as_nanos().div_ceil(100).max(1) as i64);
        // SAFETY: live handles, duration is bounded by the caller (<=30ms);
        // due points to a valid i64 for the duration of the call. No APC callback.
        let ok = unsafe {
            ResetEvent(self.event.as_raw_handle()) != 0 &&
            SetWaitableTimer(self.timer.as_raw_handle(), &due, 0, ptr::null_mut(), ptr::null_mut(), 0) != 0
        };
        if !ok { self.disabled.store(true, Ordering::Relaxed); }
        ok
    }
    // Caller must hold the same state lock as prepare.
    pub(super) fn notify(&self) {
        // SAFETY: event is a live, exclusively owned Windows synchronization handle.
        if unsafe { SetEvent(self.event.as_raw_handle()) } == 0 {
            self.disabled.store(true, Ordering::Relaxed);
        }
    }
    pub(super) fn wait(&self) {
        let handles = [self.event.as_raw_handle(), self.timer.as_raw_handle()];
        // SAFETY: both handles remain owned for the entire call. The timeout also
        // bounds recovery if a Windows API call unexpectedly fails; never busy-spin.
        let result = unsafe { WaitForMultipleObjects(2, handles.as_ptr(), 0, 100) };
        // A wake event may win ahead of the timer. Disarm it before reusing the handle.
        unsafe { CancelWaitableTimer(self.timer.as_raw_handle()); }
        if result != 0 && result != 1 {
            self.disabled.store(true, Ordering::Relaxed);
        }
    }
}
