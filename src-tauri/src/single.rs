// The local mutex prevents two ClickGlass next-generation processes from registering the same input shortcuts.
#[cfg(windows)]
pub struct Instance(*mut std::ffi::c_void);
#[cfg(windows)]
impl Instance{
    pub fn acquire()->Option<Self>{
        use std::ffi::c_void;
        #[link(name="kernel32")]extern "system"{fn CreateMutexW(attrs:*mut c_void,owner:i32,name:*const u16)->*mut c_void;fn GetLastError()->u32;fn CloseHandle(h:*mut c_void)->i32;}
        let name:Vec<u16>="Local\\ClickGlass.Desktop.Singleton".encode_utf16().chain(Some(0)).collect();
        unsafe{let h=CreateMutexW(std::ptr::null_mut(),0,name.as_ptr());if h.is_null(){return None;}if GetLastError()==183{CloseHandle(h);return None;}Some(Self(h))}
    }
}
#[cfg(windows)]impl Drop for Instance{fn drop(&mut self){#[link(name="kernel32")]extern "system"{fn CloseHandle(h:*mut std::ffi::c_void)->i32;}unsafe{CloseHandle(self.0);}}}
#[cfg(not(windows))]pub struct Instance;
#[cfg(not(windows))]impl Instance{pub fn acquire()->Option<Self>{Some(Self)}}
