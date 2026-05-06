"""
Register Machine View - Tanpa Foto
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import datetime
import uuid


class RegisterMachineView(tk.Frame):

    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db         = db
        self.theme      = theme
        self._edit_mode = False
        self._edit_id   = None
        self.pack(fill=tk.BOTH, expand=True)
        self._build()
        self.theme.register_callback(self._on_theme)

    def _build(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        for w in self.winfo_children():
            w.destroy()
        self._build_header()
        self._build_body()

    def _on_theme(self):
        self._build()

    def _build_header(self):
        c = self.theme.c
        h = tk.Frame(self, bg=c["header"], height=60)
        h.pack(fill=tk.X)
        h.pack_propagate(False)

        tk.Label(
            h, text="🏭  Register Machine / Process",
            font=("Segoe UI", 18, "bold"),
            bg=c["header"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=25, pady=15)

        cnt = len(self.db.get_all_machines())
        tk.Label(
            h, text=f"Total: {cnt} machines",
            font=("Segoe UI", 10),
            bg=c["header"], fg=c["text_dim"]
        ).pack(side=tk.RIGHT, padx=25)

    def _build_body(self):
        c    = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left: form
        left = tk.Frame(body, bg=c["bg"], width=360)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left.pack_propagate(False)
        self._build_form(left)

        # Right: list
        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_list(right)

    def _build_form(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        self._form_title = tk.Label(
            card, text="➕  New Machine / Process",
            font=("Segoe UI", 13, "bold"),
            bg=c["card"], fg=c["text"]
        )
        self._form_title.pack(anchor="w", padx=15, pady=(15, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        # Input fields (TANPA FOTO)
        ff = tk.Frame(card, bg=c["card"])
        ff.pack(fill=tk.X, padx=15, pady=20)

        self._fld_name = self._autocomplete_field(ff, "Machine Name  *")
        self._fld_process = self._field(ff, "Process Name  *")

        # Buttons
        bf = tk.Frame(card, bg=c["card"])
        bf.pack(fill=tk.X, padx=15, pady=15)

        self._submit_btn = tk.Button(
            bf, text="✅  Register",
            font=("Segoe UI", 10, "bold"),
            bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0, command=self._submit
        )
        self._submit_btn.pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            bf, text="🗑  Clear",
            font=("Segoe UI", 10), bg=c["card2"], fg=c["text_dim"],
            activebackground=c["border"], relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0, command=self._clear
        ).pack(side=tk.LEFT)

    def _field(self, parent, label):
        c = self.theme.c
        tk.Label(
            parent, text=label,
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(10, 3))

        ef = tk.Frame(
            parent,
            bg=c["entry_bg"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )
        ef.pack(fill=tk.X)

        e = tk.Entry(
            ef, font=("Segoe UI", 11),
            bg=c["entry_bg"], fg=c["text"],
            insertbackground=c["text"], relief=tk.FLAT, bd=7
        )
        e.pack(fill=tk.X)
        return e

    def _autocomplete_field(self, parent, label):
        c = self.theme.c
        tk.Label(
            parent, text=label,
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(10, 3))

        ef = tk.Frame(parent, bg=c["entry_bg"], highlightthickness=1, highlightbackground=c["border"])
        ef.pack(fill=tk.X)

        combo = ttk.Combobox(ef, font=("Segoe UI", 11))
        combo.pack(fill=tk.X, padx=1, pady=1)

        def on_keyrelease(event):
            # Ignore navigation keys
            if event.keysym in ("BackSpace", "Left", "Right", "Up", "Down", "Return", "Tab", "Shift_L", "Shift_R"):
                return
                
            val = combo.get().lower()
            all_machines = sorted(list({m["name"] for m in self.db.get_all_machines()}))
            if val == "":
                combo["values"] = all_machines
            else:
                filtered = [m for m in all_machines if val in m.lower()]
                combo["values"] = filtered
                
                if filtered:
                    try:
                        combo.tk.call('ttk::combobox::Post', combo._w)
                    except Exception:
                        pass
                        
        def on_click(event):
            combo["values"] = sorted(list({m["name"] for m in self.db.get_all_machines()}))
            try:
                combo.tk.call('ttk::combobox::Post', combo._w)
            except Exception:
                pass
                
        combo.bind("<KeyRelease>", on_keyrelease)
        combo.bind("<Button-1>", on_click)
        combo["values"] = sorted(list({m["name"] for m in self.db.get_all_machines()}))
        
        return combo

    def _build_list(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        hb = tk.Frame(card, bg=c["card2"])
        hb.pack(fill=tk.X)

        tk.Label(
            hb, text="📁  Registered Machines",
            font=("Segoe UI", 13, "bold"),
            bg=c["card2"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=15, pady=12)

        tk.Button(
            hb, text="↺  Refresh",
            font=("Segoe UI", 9), bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0, command=self._load_list
        ).pack(side=tk.RIGHT, padx=15, pady=10)

        # Search bar
        search_f = tk.Frame(card, bg=c["card"])
        search_f.pack(fill=tk.X, padx=15, pady=(10, 0))
        tk.Label(search_f, text="🔍 Search:", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).pack(side=tk.LEFT)
        self._search_var = tk.StringVar()
        self._search_var.trace("w", lambda *args: self._load_list())
        search_ef = tk.Frame(search_f, bg=c["entry_bg"], highlightthickness=1, highlightbackground=c["border"])
        search_ef.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        tk.Entry(
            search_ef, textvariable=self._search_var, font=("Segoe UI", 10),
            bg=c["entry_bg"], fg=c["text"], insertbackground=c["text"], relief=tk.FLAT, bd=4
        ).pack(fill=tk.X)

        tf = tk.Frame(card, bg=c["card"])
        tf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "M.Treeview", background=c["tree_bg"], foreground=c["text"],
            fieldbackground=c["tree_bg"], rowheight=28, font=("Segoe UI", 10)
        )
        style.configure(
            "M.Treeview.Heading", background="#D3D3D3",
            foreground="#000000", font=("Segoe UI", 10, "bold"), relief="flat"
        )
        style.map("M.Treeview", background=[("selected", c["tree_sel"])])

        self._tree = ttk.Treeview(
            tf, columns=["total", "process_name", "machine_id"],
            show="tree headings", style="M.Treeview", displaycolumns=["total", "process_name"]
        )
        self._tree.heading("#0", text="Machine Name")
        self._tree.column("#0", width=200, anchor="w")

        for col, head, w in [("total", "Total Process", 150),
                             ("process_name", "Process Name", 250)]:
            self._tree.heading(col, text=head)
            self._tree.column(col, width=w, minwidth=60)

        sb = ttk.Scrollbar(tf, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self._tree.bind("<Double-1>", lambda e: self._edit_selected())

        af = tk.Frame(card, bg=c["card"])
        af.pack(fill=tk.X, padx=10, pady=(0, 10))

        tk.Button(
            af, text="✏  Edit", font=("Segoe UI", 10),
            bg=c["warning"], fg="#1A1A2E", activebackground="#C8901A",
            relief=tk.FLAT, padx=12, pady=7, cursor="hand2", bd=0,
            command=self._edit_selected
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            af, text="🗑  Delete", font=("Segoe UI", 10),
            bg=c["danger"], fg="#FFFFFF", activebackground="#BB2222",
            relief=tk.FLAT, padx=12, pady=7, cursor="hand2", bd=0,
            command=self._delete_selected
        ).pack(side=tk.LEFT)

        self._load_list()

    def _load_list(self):
        for r in self._tree.get_children():
            self._tree.delete(r)
            
        machines = self.db.get_all_machines()
        search_q = ""
        if hasattr(self, "_search_var"):
            search_q = self._search_var.get().strip().lower()
            
        groups = {}
        for m in machines:
            m_name = m["name"].lower()
            p_name = m.get("process_name", "").lower()
            if search_q and search_q not in m_name and search_q not in p_name:
                continue
            groups.setdefault(m["name"], []).append(m)
            
        for m_name, procs in groups.items():
            parent = self._tree.insert("", tk.END, text=f"🏭 {m_name}", values=(f"{len(procs)} Processes", ""), open=False)
            for p in procs:
                self._tree.insert(parent, tk.END, text="", values=("", p.get("process_name", ""), p["machine_id"]))

    def _submit(self):
        name = self._fld_name.get().strip()
        pname = self._fld_process.get().strip()

        if not name:
            messagebox.showerror("Validation", "Machine Name is required!")
            return
        if not pname:
            messagebox.showerror("Validation", "Process Name is required!")
            return

        if self._edit_mode:
            ok, msg = self.db.update_machine(self._edit_id, name, pname)
        else:
            mid = f"M-{uuid.uuid4().hex[:6].upper()}"
            ok, msg = self.db.register_machine(mid, name, pname)

        if ok:
            messagebox.showinfo("Success", msg)
            self._clear()
            self._load_list()
        else:
            messagebox.showerror("Error", msg)

    def _edit_selected(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a specific process.")
            return

        item = self._tree.item(sel[0])
        vals = item["values"]
        if not vals or len(vals) < 3 or not vals[2]:
            messagebox.showwarning("Select", "Please select a specific process row to edit, not the machine group folder.")
            return

        mid = str(vals[2])
        mach = self.db.get_machine(mid)
        if not mach:
            return

        self._clear()
        self._fld_name.insert(0, mach["name"])
        self._fld_process.insert(0, mach.get("process_name", ""))

        self._edit_mode = True
        self._edit_id = mach["machine_id"]
        self._form_title.configure(text=f"✏  Editing: {mach.get('process_name', mach['name'])}")
        self._submit_btn.configure(text="💾  Update")

    def _delete_selected(self):
        sel = self._tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a specific process.")
            return
            
        item = self._tree.item(sel[0])
        vals = item["values"]
        if not vals or len(vals) < 3 or not vals[2]:
            messagebox.showwarning("Select", "Please select a specific process row to delete, not the machine group folder.")
            return
            
        mid = str(vals[2])

        if messagebox.askyesno("Confirm", f"Delete process '{mid}'?"):
            ok, msg = self.db.delete_machine(mid)
            if ok:
                messagebox.showinfo("Deleted", msg)
                self._load_list()
                self._clear()
            else:
                messagebox.showerror("Error", msg)

    def _clear(self):
        c = self.theme.c
        self._fld_name.delete(0, tk.END)
        self._fld_process.delete(0, tk.END)
        self._fld_name["values"] = sorted(list({m["name"] for m in self.db.get_all_machines()}))
        self._edit_mode = False
        self._edit_id = None
        self._form_title.configure(text="➕  New Machine / Process")
        self._submit_btn.configure(text="✅  Register")

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(
            parent, bg=c["card"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )