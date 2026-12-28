"""Disposable receiver; records local mouse down/up events only."""
import tkinter as tk
import ctypes,time
try: ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception: pass
root=tk.Tk()
root.title("ClickGlass QA Receiver")
root.geometry("420x300+30+120")
root.resizable(False,False)
root.attributes("-topmost",True)
root.configure(bg="#15253d")
down=up=0
held={}
duration=0
label=tk.Label(root,text="Down: 0   Up: 0",font=("Segoe UI",20,"bold"),bg="#15253d",fg="#e9edff")
label.pack(pady=(15,6))
detail=tk.Label(root,text="Held: 0   Last hold: 0 ms",font=("Segoe UI",13),bg="#15253d",fg="#b7d7ed")
detail.pack(pady=(0,8))
target=tk.Label(root,text="SAFE CLICK TARGET",font=("Segoe UI",17,"bold"),bg="#45648c",fg="white",relief="flat")
target.pack(fill="both",expand=True,padx=22,pady=(0,12))
def update():
 label.configure(text=f"Down: {down}   Up: {up}")
 detail.configure(text=f"Held: {len(held)}   Last hold: {duration} ms")
def pressed(event):
 global down
 down+=1;held[event.num]=time.monotonic();update()
def released(event):
 global up,duration
 up+=1;stamp=held.pop(event.num,None)
 if stamp is not None:duration=int((time.monotonic()-stamp)*1000)
 update()
for n in (1,2,3):
 target.bind(f"<ButtonPress-{n}>",pressed)
 target.bind(f"<ButtonRelease-{n}>",released)
tk.Label(root,text="Disposable test window",bg="#15253d",fg="#b3bfdc").pack(pady=5)
def coordinates():
 x=target.winfo_rootx()+target.winfo_width()//2
 y=target.winfo_rooty()+target.winfo_height()//2
 target.configure(text=f"SAFE CLICK TARGET\n({x}, {y})")
 root.after(300,coordinates)
root.after(300,coordinates)
root.mainloop()
