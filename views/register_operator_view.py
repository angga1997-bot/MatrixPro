"""
Register Operator View - Flexible Skill Categories + SCROLLABLE + DELETE SKILLS
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import datetime
from PIL import Image, ImageTk


class RegisterOperatorView(tk.Frame):
    SCALE_OPTIONS = [0, 25, 50, 75, 100]

    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db           = db
        self.theme        = theme
        self._photo_ref   = None
        self._photo_path  = tk.StringVar()
        self._skill_vars  = {}
        self._op_locked   = False
        self.pack(fill=tk.BOTH, expand=True)
        self._build()
        self.theme.register_callback(self._on_theme)

    def _build(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        for w in self.winfo_children():
            w.destroy()
        self._skill_vars = {}
        self._skill_matrix_frame = None  # created later in _build_skill_matrix_form
        self._categories_visible = False

        # ── HEADER ───────────────────────────────────────────────────────────
        self._build_header()

        # ── MAIN BODY: left (scrollable) + right (fixed) ─────────────────────
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True)

        # ── LEFT: scrollable canvas ───────────────────────────────────────────
        left_outer = tk.Frame(body, bg=c["bg"], width=450)
        left_outer.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 5), pady=10)
        left_outer.pack_propagate(False)

        self.canvas = tk.Canvas(left_outer, bg=c["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_outer, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=c["bg"])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self._canvas_win = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        # Make scrollable_frame fill canvas width
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self._build_op_form(self.scrollable_frame)
        self._build_machine_selector(self.scrollable_frame)
        self._build_skill_management(self.scrollable_frame)

        # ── RIGHT PANEL ───────────────────────────────────────────────
        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 10), pady=10)
        self._build_assignment_list(right)

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self._canvas_win, width=event.width)

    def _on_mousewheel(self, event):
        """Enable mouse wheel scrolling"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _on_theme(self):
        self._build()

    def _build_header(self):
        c = self.theme.c
        h = tk.Frame(self, bg=c["header"], height=60)
        h.pack(fill=tk.X)
        h.pack_propagate(False)

        tk.Label(
            h, text="👷  Register Operator",
            font=("Segoe UI", 18, "bold"),
            bg=c["header"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=25, pady=15)

        cnt = len(self.db.get_all_operators())
        self._header_count_lbl = tk.Label(
            h, text=f"Total: {cnt} operators",
            font=("Segoe UI", 10),
            bg=c["header"], fg=c["text_dim"]
        )
        self._header_count_lbl.pack(side=tk.RIGHT, padx=25)



    def _build_op_form(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            card, text="👤  Operator Information",
            font=("Segoe UI", 12, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        content = tk.Frame(card, bg=c["card"])
        content.pack(fill=tk.X, padx=15, pady=10)

        left_col = tk.Frame(content, bg=c["card"])
        left_col.pack(side=tk.LEFT, padx=(0, 12))

        border = tk.Frame(left_col, bg=c["accent"], padx=2, pady=2)
        border.pack()
        # Fixed 90x90 pixel container so height stays compact
        img_container = tk.Frame(border, bg=c["card2"], width=120, height=120)
        img_container.pack()
        img_container.pack_propagate(False)
        self._prev_lbl = tk.Label(
            img_container, bg=c["card2"],
            text="📷\nOptional",
            font=("Segoe UI", 12),
            fg=c["text_dim"], cursor="hand2"
        )
        self._prev_lbl.pack(expand=True, fill=tk.BOTH)
        self._prev_lbl.bind("<Button-1>", lambda e: self._browse())
        tk.Button(
            left_col, text="📁 Browse Photo",
            font=("Segoe UI", 8), bg=c["card2"], fg=c["text_dim"],
            activebackground=c["border"], relief=tk.FLAT,
            padx=5, pady=3, cursor="hand2", bd=0,
            command=self._browse
        ).pack(pady=(4, 0))

        right_col = tk.Frame(content, bg=c["card"])
        right_col.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            right_col, text="Operator ID  *",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 3))

        id_row = tk.Frame(right_col, bg=c["card"])
        id_row.pack(fill=tk.X, pady=(0, 4))

        ef = tk.Frame(
            id_row, bg=c["entry_bg"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )
        ef.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self._fld_op_id = tk.Entry(
            ef, font=("Segoe UI", 11),
            bg=c["entry_bg"], fg=c["text"],
            insertbackground=c["text"], relief=tk.FLAT, bd=7
        )
        self._fld_op_id.pack(fill=tk.X)
        self._fld_op_id.bind("<Return>", lambda e: self._check_operator())
        # Automatically filter the table as the user types
        self._fld_op_id.bind("<KeyRelease>", lambda e: self._search_var.set(self._fld_op_id.get()) if hasattr(self, '_search_var') else None)

        tk.Button(
            id_row, text="Check",
            font=("Segoe UI", 9, "bold"), bg=c["accent2"], fg="#1A1A2E",
            activebackground="#00A0B8", relief=tk.FLAT,
            padx=8, pady=6, cursor="hand2", bd=0,
            command=self._check_operator
        ).pack(side=tk.LEFT)

        self._op_status_lbl = tk.Label(
            right_col, text="",
            font=("Segoe UI", 9, "italic"),
            bg=c["card"], fg=c["text_dim"]
        )
        self._op_status_lbl.pack(anchor="w", pady=(0, 4))

        self._fld_op_name = self._field(right_col, "Operator Name  *")

        bf = tk.Frame(card, bg=c["card"])
        bf.pack(fill=tk.X, padx=15, pady=10)

        self._op_submit_btn = tk.Button(
            bf, text="✅  Save Operator",
            font=("Segoe UI", 10, "bold"), bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=12, pady=7, cursor="hand2", bd=0,
            command=self._save_operator
        )
        self._op_submit_btn.pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            bf, text="🗑  Clear",
            font=("Segoe UI", 10), bg=c["card2"], fg=c["text_dim"],
            activebackground=c["border"], relief=tk.FLAT,
            padx=12, pady=7, cursor="hand2", bd=0,
            command=self._clear_op
        ).pack(side=tk.LEFT)

    def _build_machine_selector(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(
            card, text="🏭  Select Machine and Process",
            font=("Segoe UI", 12, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        inner = tk.Frame(card, bg=c["card"])
        inner.pack(fill=tk.X, padx=15, pady=12)

        # Machine Name
        tk.Label(
            inner, text="Machine Name",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 4))

        self._mach_name_var = tk.StringVar()
        self._mach_name_combo = self._combo(inner, self._mach_name_var)
        self._mach_name_combo.pack(fill=tk.X, pady=(0, 8))
        self._mach_name_combo.bind("<<ComboboxSelected>>", self._on_mach_name_change)

        # Process Name
        tk.Label(
            inner, text="Process Name",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 4))

        self._proc_name_var = tk.StringVar()
        self._proc_name_combo = self._combo(inner, self._proc_name_var)
        self._proc_name_combo.pack(fill=tk.X, pady=(0, 8))
        self._proc_name_combo.bind("<<ComboboxSelected>>", self._on_machine_change)

        self._mach_info_lbl = tk.Label(
            inner, text="",
            font=("Segoe UI", 9, "italic"),
            bg=c["card"], fg=c["accent2"]
        )
        self._mach_info_lbl.pack(anchor="w")
        self._load_machine_combo()

    def _load_machine_combo(self):
        self._all_machines = self.db.get_all_machines()
        unique_mach_names = sorted(list({m["name"] for m in self._all_machines}))
        self._mach_name_combo["values"] = unique_mach_names
        
        if unique_mach_names:
            self._mach_name_combo.current(0)
            self._on_mach_name_change()
        else:
            self._proc_name_combo["values"] = []
            self._mach_info_lbl.configure(
                text="⚠ No machines registered yet — go to Register Machine first",
                fg=self.theme.c.get("warning", "#E07B00")
            )

    def _on_mach_name_change(self, event=None):
        sel_mach = self._mach_name_var.get()
        procs = [m for m in self._all_machines if m["name"] == sel_mach]
        
        self._current_procs_map = {p.get("process_name", ""): p["machine_id"] for p in procs}
        self._proc_name_combo["values"] = list(self._current_procs_map.keys())
        
        if procs:
            self._proc_name_combo.current(0)
            self._mach_info_lbl.configure(
                text=f"✔ {len(procs)} process(es) available for '{sel_mach}'",
                fg=self.theme.c["accent2"]
            )
            self._on_machine_change()
        else:
            self._proc_name_combo.set("")
            self._mach_info_lbl.configure(text="")

    def refresh_machines(self):
        """Call this when switching to this view to refresh machine list."""
        self._load_machine_combo()

    def _on_machine_change(self, event=None):
        self._check_existing_skill_assignment()

    def _check_existing_skill_assignment(self):
        op_id = self._fld_op_id.get().strip()
        mid = self._get_selected_machine_id()
        if not op_id or not mid:
            return
        existing = self.db.get_operator_skills_by_machine(op_id, mid)
        if existing:
            self._mach_info_lbl.configure(
                text="⚠  Skills exist — editing will overwrite",
                fg=self.theme.c["warning"]
            )
            self._load_skills_to_form(existing)
        else:
            self._mach_info_lbl.configure(
                text="✔ Skill Not Yest Regist",
                fg=self.theme.c["success"]
            )
            self._reset_skills()

    def _get_selected_machine_id(self):
        val = self._proc_name_var.get().strip()
        return self._current_procs_map.get(val, "") if hasattr(self, "_current_procs_map") else ""

    def _build_skill_management(self, parent):
        """Build skill category manager + skill value input"""
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, pady=(0, 12))

        # Header
        self._hb_frame = tk.Frame(card, bg=c["card2"])
        self._hb_frame.pack(fill=tk.X)
        tk.Label(
            self._hb_frame, text="⚡  Skill Management",
            font=("Segoe UI", 12, "bold"),
            bg=c["card2"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=15, pady=11)

        self._toggle_cat_btn = tk.Button(
            self._hb_frame, text="⚙ Manage Categories",
            font=("Segoe UI", 9), bg=c["card2"], fg=c["text"],
            activebackground=c["border"], relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0,
            command=self._toggle_categories
        )
        self._toggle_cat_btn.pack(side=tk.LEFT, padx=10, pady=10)

        tk.Label(
            self._hb_frame, text="Scale: 0% | 25% | 50% | 75% | 100%",
            font=("Segoe UI", 9),
            bg=c["card2"], fg=c["accent2"]
        ).pack(side=tk.RIGHT, padx=15)

        self._categories_container = tk.Frame(card, bg=c["card"])
        if self._categories_visible:
            self._categories_container.pack(fill=tk.X)

        # Skill categories container
        sc_frame = tk.Frame(self._categories_container, bg=c["card"])
        sc_frame.pack(fill=tk.X, padx=15, pady=(8, 10))

        tk.Label(
            sc_frame, text="Available Skill Categories:",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 5))

        self._skill_cat_frame = tk.Frame(sc_frame, bg=c["card"])
        self._skill_cat_frame.pack(fill=tk.X)
        self._refresh_skill_categories()

        # Add skill row
        add_frame = tk.Frame(self._categories_container, bg=c["card"])
        add_frame.pack(fill=tk.X, padx=15, pady=(0, 12))

        tk.Label(
            add_frame, text="Add / Manage Skills:",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 3))

        entry_ef = tk.Frame(add_frame, bg=c["entry_bg"],
                            highlightthickness=1, highlightbackground=c["border"])
        entry_ef.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._add_skill_entry = tk.Entry(
            entry_ef, font=("Segoe UI", 10),
            bg=c["entry_bg"], fg=c["text"],
            insertbackground=c["text"], relief=tk.FLAT, bd=7
        )
        self._add_skill_entry.pack(fill=tk.X)

        tk.Button(
            add_frame, text="➕ Add",
            font=("Segoe UI", 9, "bold"),
            bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060", relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0,
            command=self._add_skill_category
        ).pack(side=tk.LEFT, padx=(6, 0))

        tk.Button(
            add_frame, text="🔄 Reload",
            font=("Segoe UI", 9),
            bg=c["card2"], fg=c["text_dim"],
            activebackground=c["border"], relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0,
            command=self._refresh_skill_categories
        ).pack(side=tk.LEFT)

        self._skill_matrix_outer_frame = tk.Frame(card, bg=c["card"])
        self._skill_matrix_outer_frame.pack(fill=tk.X)
        # Skill Matrix Form (per machine)
        self._build_skill_matrix_form(self._skill_matrix_outer_frame)

        btn_frame = tk.Frame(card, bg=c["card"])
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 12))

        tk.Button(
            btn_frame, text="💾  Save All Skills",
            font=("Segoe UI", 10, "bold"), bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060", relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0,
            command=self._save_skills
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            btn_frame, text="🗑  Delete This Skill",
            font=("Segoe UI", 10), bg=c["danger"], fg="#FFFFFF",
            activebackground="#BB2222", relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0,
            command=self._delete_all_skills
        ).pack(side=tk.LEFT)

    def _toggle_categories(self):
        self._categories_visible = not self._categories_visible
        if self._categories_visible:
            self._categories_container.pack(fill=tk.X, before=self._skill_matrix_outer_frame)
            self._toggle_cat_btn.configure(text="▲ Hide Categories")
        else:
            self._categories_container.pack_forget()
            self._toggle_cat_btn.configure(text="⚙ Manage Categories")

    def _refresh_skill_categories(self):
        """Load skill categories and rebuild skill matrix"""
        for widget in self._skill_cat_frame.winfo_children():
            widget.destroy()

        categories = self.db.get_skill_categories()

        if not categories:
            tk.Label(
                self._skill_cat_frame,
                text="No skill categories yet.",
                font=("Segoe UI", 10),
                bg=self.theme.c["card"], fg=self.theme.c["text_dim"]
            ).pack()
        else:
            for cat in categories:
                row = tk.Frame(self._skill_cat_frame, bg=self.theme.c["card"])
                row.pack(fill=tk.X, pady=2)
                tk.Label(
                    row, text=f"• {cat}",
                    font=("Segoe UI", 10),
                    bg=self.theme.c["card"], fg=self.theme.c["text"],
                    width=20, anchor="w"
                ).pack(side=tk.LEFT)
                tk.Button(
                    row, text="🗑 Del",
                    font=("Segoe UI", 8),
                    bg=self.theme.c["card2"], fg=self.theme.c["text_dim"],
                    activebackground=self.theme.c["danger"], activeforeground="#FFFFFF",
                    relief=tk.FLAT, padx=5, pady=2, cursor="hand2", bd=0,
                    command=lambda n=cat: self._delete_skill_category(n)
                ).pack(side=tk.RIGHT)

        # Always rebuild the skill matrix to match current categories
        if self._skill_matrix_frame is not None:
            self._rebuild_skill_matrix()

    def _rebuild_skill_matrix(self):
        """Destroy and rebuild skill matrix widgets to match current categories"""
        for widget in self._skill_matrix_frame.winfo_children():
            widget.destroy()
        self._skill_vars = {}
        self._skill_btn_groups = {}
        c = self.theme.c
        categories = self.db.get_skill_categories()
        
        # Add header row
        if categories:
            hf = tk.Frame(self._skill_matrix_frame, bg=c["card"])
            hf.pack(fill=tk.X, pady=(0, 5), padx=5)
            tk.Label(hf, text="Skill Process", font=("Segoe UI", 9, "bold"), bg=c["card"], fg=c["text_dim"], width=16, anchor="w").pack(side=tk.LEFT)
            tk.Label(hf, text="Level Skill (0 - 100%)", font=("Segoe UI", 9, "bold"), bg=c["card"], fg=c["text_dim"]).pack(side=tk.LEFT, padx=5)
            tk.Frame(self._skill_matrix_frame, bg=c["border"], height=1).pack(fill=tk.X, pady=(0, 5), padx=5)

        for idx, skill in enumerate(categories):
            var = tk.IntVar(value=-1)
            self._skill_vars[skill] = var
            frame = tk.Frame(self._skill_matrix_frame, bg=c["card"])
            frame.pack(fill=tk.X, pady=3, padx=5)
            tk.Label(
                frame, text=skill,
                font=("Segoe UI", 10, "bold"),
                bg=c["card"], fg=c["text"],
                width=16, anchor="w"
            ).pack(side=tk.LEFT)
            btn_group = tk.Frame(frame, bg=c["card"])
            btn_group.pack(side=tk.LEFT)
            self._skill_btn_groups[skill] = btn_group
            for val in self.SCALE_OPTIONS:
                def make_cmd(v=val, sv=var, bf=btn_group):
                    def cmd():
                        sv.set(v)
                        self._highlight_skill_buttons(bf, v)
                    return cmd
                b = tk.Button(
                    btn_group, text=f"{val}%",
                    font=("Segoe UI", 10, "bold"),
                    bg=c["card2"], fg=c["text_dim"],
                    activebackground=c["accent"], activeforeground="#FFFFFF",
                    relief=tk.FLAT, bd=2, padx=6, pady=3, cursor="hand2",
                    command=make_cmd()
                )
                b.pack(side=tk.LEFT, padx=3)
            # Default highlight -1 (no highlight)
            self._highlight_skill_buttons(btn_group, -1)

    def _add_skill_category(self):
        """Add new skill category"""
        name = self._add_skill_entry.get().strip()
        if not name:
            messagebox.showwarning("Input", "Enter a skill name first.")
            return
        ok, msg = self.db.add_skill_category(name)
        if ok:
            self._add_skill_entry.delete(0, tk.END)
            self._refresh_skill_categories()
        else:
            messagebox.showerror("Error", msg)

    def _delete_skill_category(self, name):
        """Delete skill category"""
        if messagebox.askyesno("Confirm", f"Delete skill '{name}'?\nAll related data will be removed."):
            ok, msg = self.db.delete_skill_category(name)
            if ok:
                self._refresh_skill_categories()
            else:
                messagebox.showerror("Error", msg)

    def _build_skill_matrix_form(self, parent):
        """Create the container for the dynamic skill matrix"""
        c = self.theme.c
        tk.Label(
            parent,
            text="📊 Set skill levels for selected machine:",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", padx=15, pady=(10, 5))
        self._skill_matrix_frame = tk.Frame(parent, bg=c["card"])
        self._skill_matrix_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        self._rebuild_skill_matrix()

    def _highlight_skill_buttons(self, btn_group, active_val):
        c = self.theme.c
        for b in btn_group.winfo_children():
            bv = int(b.cget("text").replace("%", ""))
            if bv == active_val:
                b.configure(bg=c["accent"], fg="#FFFFFF", relief=tk.SOLID)
            else:
                b.configure(bg=c["card2"], fg=c["text_dim"], relief=tk.FLAT)

    def _load_skills_to_form(self, skills):
        """Populate skill values from database"""
        for skill, var in self._skill_vars.items():
            val = skills.get(skill, 0)
            var.set(val)
            if hasattr(self, "_skill_btn_groups") and skill in self._skill_btn_groups:
                self._highlight_skill_buttons(self._skill_btn_groups[skill], val)

    def _reset_skills(self):
        for skill, var in self._skill_vars.items():
            var.set(-1)
            if hasattr(self, "_skill_btn_groups") and skill in self._skill_btn_groups:
                self._highlight_skill_buttons(self._skill_btn_groups[skill], -1)

    def _build_assignment_list(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        hb = tk.Frame(card, bg=c["card2"])
        hb.pack(fill=tk.X)
        tk.Label(
            hb, text="📋  Registered Operators",
            font=("Segoe UI", 12, "bold"),
            bg=c["card2"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=15, pady=11)
        tk.Button(
            hb, text="↺  Refresh",
            font=("Segoe UI", 9), bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0,
            command=self._load_assignment_list
        ).pack(side=tk.RIGHT, padx=15, pady=10)

        # Search bar for the list
        search_frame = tk.Frame(card, bg=c["card"])
        search_frame.pack(fill=tk.X, padx=10, pady=(10, 0))
        tk.Label(
            search_frame, text="🔍 Search:", 
            font=("Segoe UI", 10), bg=c["card"], fg=c["text"]
        ).pack(side=tk.LEFT)
        
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *args: self._load_assignment_list())
        search_entry = tk.Entry(
            search_frame, textvariable=self._search_var, 
            font=("Segoe UI", 10), bg=c["entry_bg"], fg=c["text"], 
            relief=tk.FLAT, bd=4, insertbackground=c["text"]
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        list_body = tk.Frame(card, bg=c["card"])
        list_body.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        tf = tk.Frame(list_body, bg=c["card"])
        tf.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Op.Treeview", background=c["tree_bg"], foreground=c["text"],
            fieldbackground=c["tree_bg"], rowheight=45, font=("Segoe UI", 10)
        )
        style.configure(
            "Op.Treeview.Heading", background="#D3D3D3",
            foreground="#000000", font=("Segoe UI", 10, "bold"), relief="flat"
        )
        style.map("Op.Treeview", background=[("selected", c["tree_sel"])])

        self._ass_tree = ttk.Treeview(
            tf, columns=["op_id", "op_name"],
            show="tree headings", style="Op.Treeview"
        )
        self._ass_tree.heading("#0", text="Photo")
        self._ass_tree.column("#0", width=80, minwidth=80, stretch=False, anchor="center")

        for col, head, w in [
            ("op_id",        "Operator ID",  120),
            ("op_name",      "Name",         200),
        ]:
            self._ass_tree.heading(col, text=head)
            self._ass_tree.column(col, width=w, minwidth=60, stretch=True)

        # Vertical scrollbar
        vsb = ttk.Scrollbar(tf, orient="vertical", command=self._ass_tree.yview)
        # Horizontal scrollbar
        hsb = ttk.Scrollbar(tf, orient="horizontal", command=self._ass_tree.xview)
        self._ass_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self._ass_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._ass_tree.bind("<Double-1>", lambda e: self._show_popup_from_tree())

        af = tk.Frame(list_body, bg=c["card"])
        af.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        tk.Button(
            af, text="✏  Edit Data",
            font=("Segoe UI", 10, "bold"), bg=c["warning"], fg="#1A1A2E",
            activebackground="#C8901A", relief=tk.FLAT,
            padx=15, pady=10, cursor="hand2", bd=0, width=15,
            command=self._load_assignment_to_form
        ).pack(fill=tk.X, pady=(0, 10))

        tk.Button(
            af, text="🗑  Delete Op.",
            font=("Segoe UI", 10, "bold"), bg="#8B0000", fg="#FFFFFF",
            activebackground="#600000", relief=tk.FLAT,
            padx=15, pady=10, cursor="hand2", bd=0, width=15,
            command=self._delete_operator_from_list
        ).pack(fill=tk.X, pady=(0, 10))

        tk.Button(
            af, text="💾  Save",
            font=("Segoe UI", 10, "bold"), bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060", relief=tk.FLAT,
            padx=15, pady=10, cursor="hand2", bd=0, width=15,
            command=self._save_operator
        ).pack(fill=tk.X)

        self._load_assignment_list()

    def _load_assignment_list(self):
        for r in self._ass_tree.get_children():
            self._ass_tree.delete(r)
            
        if not hasattr(self, "_tree_images"):
            self._tree_images = []
        self._tree_images.clear()
        
        search_q = ""
        if hasattr(self, "_search_var"):
            search_q = self._search_var.get().strip().lower()

        for idx, op in enumerate(self.db.get_all_operators(), 1):
            op_id_str = str(op["operator_id"]).lower()
            name_str = str(op["name"]).lower()
            if search_q and search_q not in op_id_str and search_q not in name_str:
                continue

            photo_path = op.get("photo_path", "")
            img_ref = None
            if photo_path and os.path.exists(photo_path):
                try:
                    img = Image.open(photo_path).resize((35, 35), Image.LANCZOS)
                    photo_obj = ImageTk.PhotoImage(img)
                    self._tree_images.append(photo_obj)
                    img_ref = photo_obj
                except Exception:
                    pass
            
            kwargs = {}
            if img_ref:
                kwargs["image"] = img_ref

            self._ass_tree.insert("", tk.END, values=(
                op["operator_id"], op["name"]
            ), **kwargs)

    def _load_assignment_to_form(self):
        sel = self._ass_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a row.")
            return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0])

        operator = self.db.get_operator(op_id)
        if not operator:
            return

        self._clear_op()
        self._fld_op_id.insert(0, op_id)
        self._fld_op_id.configure(state="disabled")
        self._fld_op_name.insert(0, operator["name"])
        self._op_locked = True

        photo = operator.get("photo_path", "")
        if photo and os.path.exists(photo):
            self._photo_path.set(photo)
            self._preview(photo)

        self._op_status_lbl.configure(
            text="✔ Existing operator — edit skills below",
            fg=self.theme.c["success"]
        )
        self._op_submit_btn.configure(text="✅  Operator Saved", state="disabled")

    def _show_popup_from_tree(self):
        sel = self._ass_tree.selection()
        if not sel: return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0])
        operator = self.db.get_operator(op_id)
        if operator:
            self._show_operator_processes_popup(operator)

    def _show_operator_processes_popup(self, operator):
        top = tk.Toplevel(self)
        top.title(f"Operator Details - {operator['name']}")
        top.geometry("650x450")
        top.configure(bg=self.theme.c["bg"])
        
        # Header frame for Photo, ID, Name
        hf = tk.Frame(top, bg=self.theme.c["bg"])
        hf.pack(fill=tk.X, padx=20, pady=20)
        
        # Photo
        photo_path = operator.get("photo_path", "")
        if photo_path and os.path.exists(photo_path):
            try:
                img = Image.open(photo_path).resize((80, 80), Image.LANCZOS)
                p_obj = ImageTk.PhotoImage(img)
                lbl = tk.Label(hf, image=p_obj, bg=self.theme.c["bg"])
                lbl.image = p_obj # keep ref
                lbl.pack(side=tk.LEFT, padx=(0, 20))
            except Exception:
                pass
                
        # Info
        info_f = tk.Frame(hf, bg=self.theme.c["bg"])
        info_f.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(info_f, text=f"ID: {operator['operator_id']}", font=("Segoe UI", 12), bg=self.theme.c["bg"], fg=self.theme.c["text_dim"]).pack(anchor="w")
        tk.Label(info_f, text=operator['name'], font=("Segoe UI", 18, "bold"), bg=self.theme.c["bg"], fg=self.theme.c["text"]).pack(anchor="w")
        
        # Treeview
        style = ttk.Style()
        style.configure("Popup.Treeview", rowheight=30, font=("Segoe UI", 10))
        
        tree = ttk.Treeview(top, columns=["machine_name", "process_name", "skills"], show="headings", style="Popup.Treeview")
        tree.heading("machine_name", text="Machine Name")
        tree.heading("process_name", text="Process Name")
        tree.heading("skills", text="Skill")
        tree.column("machine_name", width=150)
        tree.column("process_name", width=150)
        tree.column("skills", width=300)
        tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        machines = self.db.get_operator_all_machines(operator["operator_id"])
        if machines:
            for m in machines:
                tree.insert("", tk.END, values=(m.get("machine_name", ""), m.get("process_name", ""), m.get("skills", "")))
        else:
            tree.insert("", tk.END, values=("-", "No processes assigned yet.", "-"))

    def _delete_operator_from_list(self):
        """Delete the entire operator and all their skills"""
        sel = self._ass_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an operator row.")
            return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0])
        op_name = str(vals[1])
        if messagebox.askyesno(
            "Confirm Delete Operator",
            f"Permanently DELETE operator:\n\n"
            f"  ID: {op_id}\n  Name: {op_name}\n\n"
            f"This will also remove ALL their skill assignments!"
        ):
            ok, msg = self.db.delete_operator(op_id)
            if ok:
                messagebox.showinfo("Deleted", f"Operator '{op_name}' deleted.")
                self._load_assignment_list()
                cnt = len(self.db.get_all_operators())
                self._header_count_lbl.configure(text=f"Total: {cnt} operators")
                self._clear_op()
            else:
                messagebox.showerror("Error", msg)

    def _delete_assignment(self):
        """Delete This Skill for selected operator from DB"""
        sel = self._ass_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select a row.")
            return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0])
        op_name = str(vals[1])
        
        if messagebox.askyesno(
            "Confirm",
            f"Delete This Skill for operator '{op_name}' (ID: {op_id})?"
        ):
            try:
                with self.db._get_connection() as conn:
                    conn.execute(
                        "DELETE FROM operator_skills WHERE operator_id=?",
                        (op_id,)
                    )
                    conn.commit()
                self._load_assignment_list()
                messagebox.showinfo("Deleted", "All skills removed.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _delete_all_skills(self):
        """Alternative: Delete This Skill for current selection"""
        op_id = self._fld_op_id.get().strip()
        mid = self._get_selected_machine_id()

        if not op_id or not mid:
            messagebox.showwarning("Select", "Please select Operator & Machine first.")
            return

        if messagebox.askyesno(
            "Confirm",
            f"PERMANENTLY Delete This Skill:\n\n"
            f"Operator '{op_id}' → Machine '{mid}'?"
        ):
            try:
                with self.db._get_connection() as conn:
                    conn.execute(
                        "DELETE FROM operator_skills WHERE operator_id=? AND machine_id=?",
                        (op_id, mid)
                    )
                    conn.commit()
                messagebox.showinfo("Deleted", "All skills removed!")
                self._reset_skills()
                self._mach_info_lbl.configure(
                    text="✔ Skills cleared — set new values",
                    fg=self.theme.c["success"]
                )
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _check_operator(self):
        op_id = self._fld_op_id.get().strip()
        if not op_id:
            messagebox.showwarning("Input", "Please enter an Operator ID first.")
            return
        operator = self.db.get_operator(op_id)
        c = self.theme.c

        if operator:
            self._fld_op_name.delete(0, tk.END)
            self._fld_op_name.insert(0, operator["name"])
            self._fld_op_name.configure(state="disabled")
            self._fld_op_id.configure(state="disabled")

            photo = operator.get("photo_path", "")
            if photo and os.path.exists(photo):
                self._photo_path.set(photo)
                self._preview(photo)

            self._op_locked = True
            self._op_status_lbl.configure(
                text=f"✔ Found: '{operator['name']}' — assign skills below",
                fg=c["success"]
            )
            self._op_submit_btn.configure(text="✅  Operator Exists", state="disabled")
            self._check_existing_skill_assignment()
        else:
            self._fld_op_name.configure(state="normal")
            self._op_locked = False
            self._op_status_lbl.configure(
                text="✦ New operator — fill in details below",
                fg=c["accent2"]
            )
            self._op_submit_btn.configure(text="✅  Save Operator", state="normal")

    def _save_operator(self):
        op_id = self._fld_op_id.get().strip()
        name = self._fld_op_name.get().strip()
        photo_path = self._photo_path.get().strip()

        if not op_id:
            messagebox.showerror("Validation", "Operator ID is required!")
            return
        if not name:
            messagebox.showerror("Validation", "Operator Name is required!")
            return

        if self._op_locked:
            ok, msg = self.db.update_operator(op_id, name, photo_path)
        else:
            ok, msg = self.db.register_operator(op_id, name, photo_path)

        if ok:
            messagebox.showinfo("Success", msg)
            self._load_assignment_list()
            # Refresh header count
            cnt = len(self.db.get_all_operators())
            self._header_count_lbl.configure(text=f"Total: {cnt} operators")
        else:
            messagebox.showerror("Error", msg)

    def _save_skills(self):
        op_id = self._fld_op_id.get().strip()
        mid = self._get_selected_machine_id()

        if not op_id:
            messagebox.showerror("Validation", "Please enter an Operator ID first.")
            return
        if not mid:
            messagebox.showerror("Validation", "Please select a Machine.")
            return
        if not self.db.operator_exists(op_id):
            messagebox.showerror(
                "Operator Not Found",
                f"Operator '{op_id}' is not registered yet.\nPlease save the operator first."
            )
            return

        categories = self.db.get_skill_categories()
        all_ok = True

        for category in categories:
            value = self._skill_vars.get(category, tk.IntVar()).get()
            if value != -1:
                ok, msg = self.db.save_operator_skill(op_id, mid, category, value)
                if not ok:
                    all_ok = False
                    messagebox.showerror("Error", msg)
                    break

        if all_ok:
            messagebox.showinfo("Saved", "Skill process saved successfully!")
            self._load_assignment_list()
            self._check_existing_skill_assignment()

    def _clear_op(self):
        c = self.theme.c
        self._fld_op_id.configure(state="normal")
        self._fld_op_id.delete(0, tk.END)
        self._fld_op_name.configure(state="normal")
        self._fld_op_name.delete(0, tk.END)
        self._photo_path.set("")
        self._photo_ref = None
        self._prev_lbl.configure(
            image="", text="📷\nOptional",
            font=("Segoe UI", 9), fg=c["text_dim"]
        )
        self._op_locked = False
        self._op_status_lbl.configure(text="")
        self._op_submit_btn.configure(text="✅  Save Operator", state="normal")
        self._mach_info_lbl.configure(text="")
        self._reset_skills()

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Select Operator Photo (Optional)",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp"), ("All", "*.*")]
        )
        if path:
            self._photo_path.set(path)
            self._preview(path)

    def _preview(self, path):
        try:
            img = Image.open(path).resize((120, 120), Image.LANCZOS)
            self._photo_ref = ImageTk.PhotoImage(img)
            self._prev_lbl.configure(image=self._photo_ref, text="")
        except Exception as e:
            messagebox.showwarning("Image Error", str(e))

    def _field(self, parent, label):
        c = self.theme.c
        tk.Label(
            parent, text=label,
            font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(8, 3))

        ef = tk.Frame(
            parent, bg=c["entry_bg"],
            highlightthickness=1, highlightbackground=c["border"]
        )
        ef.pack(fill=tk.X)

        e = tk.Entry(
            ef, font=("Segoe UI", 11),
            bg=c["entry_bg"], fg=c["text"],
            insertbackground=c["text"], relief=tk.FLAT, bd=7
        )
        e.pack(fill=tk.X)
        return e

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(
            parent, bg=c["card"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )

    def _combo(self, parent, var):
        c     = self.theme.c
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Op.TCombobox",
            fieldbackground=c["card2"], background=c["accent"],
            foreground=c["text"], arrowcolor=c["text"],
            selectbackground=c["accent"], selectforeground="#FFFFFF"
        )
        return ttk.Combobox(
            parent, textvariable=var,
            font=("Segoe UI", 10), state="readonly", style="Op.TCombobox"
        )