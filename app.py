"""Offline Security Training Lab. Only fixed built-in checks are available."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.font import Font
import queue
import threading
import json
from datetime import datetime, timezone
from dataclasses import asdict
from pathlib import Path
from runner import run_lab
from checks import ROLES, COLORS, CHECKS

BG="#101e33"; PANEL="#182942"; TEXT="#e9f2ff"; MUTED="#a9bed5"; K="Segoe UI"
GOOD="#34d399"; BAD="#fb7185"; AMBER="#fbbf24"; BLUE="#7dd3fc"
class Dashboard:
    def __init__(self,root):
        self.root=root; root.title("Offline Security Training Lab"); root.geometry("1120x760"); root.minsize(850,630); root.configure(bg=BG)
        self.results=[];self.events=queue.Queue();self.cancel=threading.Event();self.running=False; self.run_name=None; self.completed=False
        self.statusvars={role:tk.StringVar(value="Ready") for role in ROLES}
        self.profile=tk.StringVar(value="Learning baseline")
        style=ttk.Style(root);style.theme_use("clam")
        style.configure("TCombobox",fieldbackground=PANEL,foreground=TEXT,background=PANEL,selectbackground=PANEL,selectforeground=TEXT,arrowsize=16,padding=7)
        style.map("TCombobox",fieldbackground=[("readonly",PANEL)],foreground=[("readonly",TEXT)])
        style.configure("Treeview",background=PANEL,fieldbackground=PANEL,foreground=TEXT,rowheight=30,borderwidth=0,font=(K,10))
        style.configure("Treeview.Heading",background="#29415c",foreground=TEXT,font=(K,10,"bold"),padding=6)
        style.map("Treeview",background=[("selected","#355b7d")],foreground=[("selected","#ffffff")])
        style.configure("Horizontal.TProgressbar",background=GOOD,troughcolor="#29415c",bordercolor=PANEL,lightcolor=GOOD,darkcolor=GOOD)
        main=tk.Frame(root,bg=BG,padx=20,pady=16);main.pack(fill="both",expand=True)
        head=tk.Frame(main,bg=BG);head.pack(fill="x")
        tk.Label(head,text="Security Training Lab",font=(K,23,"bold"),bg=BG,fg=TEXT).pack(side="left")
        tk.Label(head,text="OFFLINE  |  FICTIONAL TARGET ONLY",font=(K,10,"bold"),bg="#1b3a48",fg="#a7f3d0",padx=12,pady=7).pack(side="right")
        tk.Label(main,text="Five independent test workers. See each security control pass or fail as it is checked.",font=(K,11),bg=BG,fg=MUTED,anchor="w").pack(fill="x",pady=(4,12))
        controls=tk.Frame(main,bg=PANEL,padx=12,pady=10);controls.pack(fill="x")
        tk.Label(controls,text="Training fixture",font=(K,10,"bold"),bg=PANEL,fg=TEXT).pack(side="left",padx=(0,9))
        self.choice=ttk.Combobox(controls,textvariable=self.profile,values=("Learning baseline","Hardened fixture"),state="readonly",width=21);self.choice.pack(side="left")
        self.start=self.button(controls,"Run live checks",self.begin,"#087f79","white");self.start.pack(side="left",padx=8)
        self.stop=self.button(controls,"Stop",self.halt,"#a43a52","white");self.stop.pack(side="left",padx=(0,8));self.stop.configure(state="disabled")
        self.export=self.button(controls,"Export report",self.save_report,"#335d9e","white");self.export.pack(side="right");self.export.configure(state="disabled")
        self.note=tk.StringVar(value="Learning baseline includes intentionally missing controls. Compare it with Hardened fixture.")
        tk.Label(main,textvariable=self.note,font=(K,10),fg=MUTED,bg=BG,anchor="w",wraplength=1000,justify="left").pack(fill="x",pady=8)
        scores=tk.Frame(main,bg=BG);scores.pack(fill="x",pady=(1,9))
        self.metrics={}
        for col,(label,color) in enumerate([("Passed",GOOD),("Failed",BAD),("Errors",AMBER),("Checked",BLUE)]):
            scores.grid_columnconfigure(col,weight=1,uniform="metric")
            f=tk.Frame(scores,bg=PANEL,padx=10,pady=6);f.grid(row=0,column=col,padx=(0 if col==0 else 4,0 if col==3 else 4),sticky="ew")
            var=tk.StringVar(value="0" if label!="Checked" else "0 / 20");self.metrics[label]=var
            tk.Label(f,text=label,bg=PANEL,fg=MUTED,font=(K,10),anchor="w").pack(fill="x")
            tk.Label(f,textvariable=var,bg=PANEL,fg=color,font=(K,21,"bold"),anchor="w").pack(fill="x")
        roles=tk.Frame(main,bg=BG);roles.pack(fill="x",pady=(0,6))
        for col,role in enumerate(ROLES):
            roles.grid_columnconfigure(col,weight=1,uniform="role")
            f=tk.Frame(roles,bg=PANEL,padx=8,pady=7);f.grid(row=0,column=col,padx=(0 if col==0 else 3,0 if col==4 else 3),sticky="nsew")
            tk.Frame(f,bg=COLORS[role],height=3).pack(fill="x",pady=(0,5))
            tk.Label(f,text=role,font=(K,10,"bold"),bg=PANEL,fg=TEXT,anchor="w").pack(fill="x")
            tk.Label(f,textvariable=self.statusvars[role],font=(K,9),bg=PANEL,fg=COLORS[role],anchor="w",wraplength=140,justify="left",height=2).pack(fill="x")
        self.bar=ttk.Progressbar(main,maximum=len(CHECKS));self.bar.pack(fill="x",pady=(1,9))
        tk.Label(main,text="Live results  |  Select a check to inspect its evidence",font=(K,12,"bold"),fg=TEXT,bg=BG,anchor="w").pack(fill="x",pady=(0,4))
        table=tk.Frame(main,bg=PANEL);table.pack(fill="both",expand=True)
        self.table=ttk.Treeview(table,columns=("role","check","state","ms"),show="headings",selectmode="browse",height=7)
        for name,title,w in (("role","Worker",138),("check","Security check",340),("state","Result",85),("ms","Time (ms)",105)):
            self.table.heading(name,text=title);self.table.column(name,width=w,minwidth=65,stretch=name=="check",anchor="w")
        sb=ttk.Scrollbar(table,orient="vertical",command=self.table.yview);self.table.configure(yscrollcommand=sb.set)
        self.table.pack(side="left",fill="both",expand=True);sb.pack(side="right",fill="y")
        self.table.tag_configure("PASS",foreground=GOOD);self.table.tag_configure("FAIL",foreground=BAD);self.table.tag_configure("ERROR",foreground=AMBER)
        self.table.bind("<<TreeviewSelect>>",self.inspect)
        self.evidence=tk.StringVar(value="Select a result to see the expected value, observed value and lesson.")
        tk.Label(main,textvariable=self.evidence,wraplength=1000,justify="left",anchor="w",font=(K,10),bg=PANEL,fg=TEXT,padx=12,pady=8).pack(fill="x",pady=(7,2))
        tk.Label(main,text="Fixed rule-based agents • No external targets, shells, models, network, or real data • Training checks, not a security certification",font=(K,9),fg=MUTED,bg=BG,anchor="w",wraplength=1000).pack(fill="x",pady=(5,0))
        root.protocol("WM_DELETE_WINDOW",self.close);root.after(75,self.poll)
    def button(self,parent,text,command,color,fg):
        return tk.Button(parent,text=text,command=command,font=(K,10,"bold"),bg=color,fg=fg,activebackground=color,activeforeground=fg,relief="flat",padx=12,pady=6,cursor="hand2",disabledforeground="#a1a1aa",takefocus=True)
    def begin(self):
        if self.running:return
        self.run_name=self.profile.get(); self.running=True;self.completed=False;self.cancel=threading.Event();self.results=[]
        for item in self.table.get_children():self.table.delete(item)
        for v in self.statusvars.values():v.set("Queued")
        self.start.configure(state="disabled");self.choice.configure(state="disabled");self.export.configure(state="disabled");self.stop.configure(state="normal")
        self.note.set("Running three workers at once. A short visual pacing delay makes each check readable.")
        self.evidence.set("Select a completed row to inspect it.");self.refresh()
        threading.Thread(target=self.work,daemon=True).start()
    def work(self):
        try:run_lab(self.run_name,self.events.put,self.cancel,pacing=0.65)
        except Exception as err:self.events.put(("fatal",type(err).__name__))
    def halt(self):
        if self.running:
            self.cancel.set();self.stop.configure(state="disabled");self.note.set("Stopping safely after active checks...")
    def poll(self):
        try:
            while True:
                e=self.events.get_nowait()
                if e[0]=="running":
                    self.statusvars[e[1]].set(e[2])
                elif e[0]=="result":
                    r=e[1];self.results.append(r)
                    key=str(len(self.results)-1)
                    self.table.insert("","end",iid=key,values=(r.role,r.check,r.status,f"{r.elapsed_ms:.3f}"),tags=(r.status,))
                    done=[x for x in self.results if x.role==r.role]
                    if len(done)==4:self.statusvars[r.role].set(f"{sum(x.status=='PASS' for x in done)}/4 passed")
                    if not self.table.selection():self.table.see(key)
                    self.refresh()
                elif e[0] in ("finished","fatal"):
                    cancelled=e[0]=="fatal" or bool(e[1])
                    self.running=False;self.completed=not cancelled and len(self.results)==len(CHECKS)
                    self.stop.configure(state="disabled");self.start.configure(state="normal");self.choice.configure(state="readonly");self.export.configure(state="normal" if self.results else "disabled")
                    for role,var in self.statusvars.items():
                        done=[r for r in self.results if r.role==role]
                        if len(done)<4:var.set(f"Stopped · {len(done)}/4 checked")
                    if e[0]=="fatal":self.note.set(f"Worker error: {e[1]}. Export partial results if needed.")
                    elif cancelled:self.note.set(f"Stopped: {len(self.results)} of {len(CHECKS)} checks completed. No unchecked item counts as a pass.")
                    else:self.note.set(f"{self.run_name}: completed {len(self.results)} checks. "+("Try the Hardened fixture for comparison." if self.run_name=="Learning baseline" else "Compare these results with the Learning baseline."))
        except queue.Empty:pass
        self.root.after(75,self.poll)
    def refresh(self):
        for label,state in (("Passed","PASS"),("Failed","FAIL"),("Errors","ERROR")):
            self.metrics[label].set(str(sum(r.status==state for r in self.results)))
        self.metrics["Checked"].set(f"{len(self.results)} / {len(CHECKS)}");self.bar["value"]=len(self.results)
    def inspect(self,event=None):
        s=self.table.selection()
        if s:
            r=self.results[int(s[0])]; self.evidence.set(f"{r.check}  |  Expected: {json.dumps(r.expected)}  •  Observed: {json.dumps(r.observed)}  •  {r.status}\n{r.lesson}")
    def save_report(self):
        if self.running or not self.results:return
        path=filedialog.asksaveasfilename(title="Save fictional lab report",defaultextension=".json",filetypes=[("JSON report","*.json")],initialfile="security-lab-report.json")
        if not path:return
        payload={"fixture":self.run_name,"complete":self.completed,"scope":"fictional in-memory target only; no network or AI model","created_utc":datetime.now(timezone.utc).isoformat(),"checks_defined":len(CHECKS),"results":[asdict(r) for r in self.results],"counts":{s:sum(r.status==s for r in self.results) for s in ("PASS","FAIL","ERROR")}}
        try:
            with open(path,"x",encoding="utf-8") as handle:json.dump(payload,handle,indent=2)
            self.note.set("Report saved. No credentials or real data included.")
        except FileExistsError:messagebox.showerror("Report not saved","Choose a new filename; the lab does not overwrite files.")
        except OSError:messagebox.showerror("Report not saved","The selected destination could not be written.")
    def close(self):
        self.cancel.set();self.root.destroy()

if __name__=="__main__":
    root=tk.Tk();Dashboard(root);root.mainloop()
