"""
Dashboard View - Per-Skill Chart + Auto Search Operator
"""
import tkinter as tk
from tkinter import ttk, messagebox
import os
import datetime
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageTk


class DashboardView(tk.Frame):
    SKILL_SCALE = [0, 25, 50, 75, 100]

    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db         = db
        self.theme      = theme
        self._photo_ref = None
        self._canvas_refs = []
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
            h, text="🏠  Dashboard",
            font=("Segoe UI", 18, "bold"),
            bg=c["header"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=25, pady=15)

        now = datetime.datetime.now().strftime("%d %b %Y  %H:%M")
        tk.Label(
            h, text=f"🕐  {now}",
            font=("Segoe UI", 10),
            bg=c["header"], fg=c["text_dim"]
        ).pack(side=tk.RIGHT, padx=25)

    def _build_body(self):
        c    = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left panel (Selection)
        left = tk.Frame(body, bg=c["bg"], width=250)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left.pack_propagate(False)
        self._build_select_card(left)

        # Middle panel (Information)
        middle = tk.Frame(body, bg=c["bg"], width=300)
        middle.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        middle.pack_propagate(False)
        self._build_info_card(middle)

        # Right panel (Charts)
        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_charts_container(right)

    def _build_select_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)
        self._card_title(card, "🔍  Select Machine")

        inner = tk.Frame(card, bg=c["card"])
        inner.pack(fill=tk.X, padx=15, pady=10)

        # Machine Name dropdown
        tk.Label(
            inner, text="Machine Name",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 3))

        self._mach_name_var = tk.StringVar()
        self._mach_name_combo = self._combo(inner, self._mach_name_var)
        self._mach_name_combo.pack(fill=tk.X, pady=(0, 10))
        self._mach_name_combo.bind("<<ComboboxSelected>>", self._on_mach_name_change)

        # Process Name dropdown
        tk.Label(
            inner, text="Process Name",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 3))

        self._proc_name_var = tk.StringVar()
        self._proc_name_combo = self._combo(inner, self._proc_name_var)
        self._proc_name_combo.pack(fill=tk.X, pady=(0, 10))
        self._proc_name_combo.bind("<<ComboboxSelected>>", self._on_proc_name_change)

        # Operator ID Entry
        tk.Label(
            inner, text="Input ID Operator",
            font=("Segoe UI", 10),
            bg=c["card"], fg=c["text_dim"]
        ).pack(anchor="w", pady=(0, 3))

        entry_frame = tk.Frame(
            inner,
            bg=c["entry_bg"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )
        entry_frame.pack(fill=tk.X, pady=(0, 8))

        self._op_id_entry = tk.Entry(
            entry_frame, font=("Segoe UI", 11),
            bg=c["entry_bg"], fg=c["text"],
            insertbackground=c["text"], relief=tk.FLAT, bd=7
        )
        self._op_id_entry.pack(fill=tk.X)
        self._op_id_entry.bind("<Return>", lambda e: self._load_data())

        # Buttons
        bf = tk.Frame(inner, bg=c["card"])
        bf.pack(fill=tk.X)

        self._btn(
            bf, "🔍  Load", c["accent"], self._load_data
        ).pack(side=tk.LEFT, padx=(0, 6))

        self._btn(
            bf, "↺  Refresh", c["card2"], self._refresh_combos,
            fg=c["text_dim"]
        ).pack(side=tk.LEFT)

        self._status_lbl = tk.Label(
            inner, text="",
            font=("Segoe UI", 9), bg=c["card"], fg=c["text_dim"]
        )
        self._status_lbl.pack(anchor="w", pady=4)

        self._refresh_combos()

    def _refresh_combos(self):
        self._all_machines = self.db.get_all_machines()
        unique_mach_names = sorted(list({m["name"] for m in self._all_machines}))
        self._mach_name_combo["values"] = unique_mach_names
        
        if unique_mach_names:
            self._mach_name_combo.current(0)
            self._on_mach_name_change()

    def _on_mach_name_change(self, event=None):
        sel_mach = self._mach_name_var.get()
        procs = [m for m in self._all_machines if m["name"] == sel_mach]
        
        self._current_procs_map = {p.get("process_name", ""): p["machine_id"] for p in procs}
        self._proc_name_combo["values"] = list(self._current_procs_map.keys())
        
        if procs:
            self._proc_name_combo.current(0)
            self._on_proc_name_change()
        else:
            self._proc_name_combo.set("")
            self._charts_title.configure(text="📊  Process Active")

    def _on_proc_name_change(self, event=None):
        m_sel = self._mach_name_var.get()
        p_sel = self._proc_name_var.get()
        if hasattr(self, '_charts_title'):
            if m_sel and p_sel:
                self._charts_title.configure(text=f"📊  Process Active - {m_sel}")
            else:
                self._charts_title.configure(text="📊  Process Active")

    def _build_info_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)
        self._card_title(card, "📋  Information")

        pf = tk.Frame(card, bg=c["card"])
        pf.pack(pady=12)
        border = tk.Frame(pf, bg=c["accent"], padx=3, pady=3)
        border.pack()
        self._photo_lbl = tk.Label(
            border, bg=c["card2"],
            width=160, height=160,
            text="📷", font=("Segoe UI", 32), fg=c["text_dim"]
        )
        self._photo_lbl.pack()

        rf = tk.Frame(card, bg=c["card"])
        rf.pack(fill=tk.X, padx=15, pady=(0, 15))

        for label, attr in [
            ("Name",       "_lbl_op"),
            ("ID Number",  "_lbl_opid"),
            ("Year Join",  "_lbl_join"),
            ("Working",    "_lbl_tenure"),
            ("Status",     "_lbl_status"),
        ]:
            self._info_row(rf, label, attr)

    def _info_row(self, parent, label, attr):
        c   = self.theme.c
        row = tk.Frame(parent, bg=c["card"])
        row.pack(fill=tk.X, pady=3)
        tk.Label(
            row, text=f"{label}:",
            font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"],
            width=9, anchor="w"
        ).pack(side=tk.LEFT)
        lbl = tk.Label(
            row, text="—",
            font=("Segoe UI", 10, "bold"),
            bg=c["card"], fg=c["text"], anchor="w", wraplength=170
        )
        lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        setattr(self, attr, lbl)

    def _build_charts_container(self, parent):
        """Container for individual skill charts"""
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        hb = tk.Frame(card, bg=c["card2"])
        hb.pack(fill=tk.X)

        self._charts_title = tk.Label(
            hb, text="📊  Process Active",
            font=("Segoe UI", 13, "bold"),
            bg=c["card2"], fg=c["text"]
        )
        self._charts_title.pack(side=tk.LEFT, padx=15, pady=12)

        tk.Label(
            hb, text="Scale: 0% | 25% | 50% | 75% | 100%",
            font=("Segoe UI", 9),
            bg=c["card2"], fg=c["accent2"]
        ).pack(side=tk.RIGHT, padx=15)

        self._charts_frame = tk.Frame(card, bg=c["card"])
        self._charts_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._empty_charts()

    def _empty_charts(self, msg="⚙\n\nSelect Machine & Operator\nto view Process Active"):
        c = self.theme.c
        for w in self._charts_frame.winfo_children():
            w.destroy()
        tk.Label(
            self._charts_frame,
            text=msg,
            font=("Segoe UI", 14),
            bg=c["card"], fg=c["text_dim"], justify=tk.CENTER
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _load_data(self):
        m_sel = self._proc_name_var.get()
        o_sel = self._op_id_entry.get().strip()

        if not m_sel or not o_sel:
            messagebox.showwarning("Selection Required", "Please select Machine/Process and input Operator ID.")
            return

        mid = self._current_procs_map.get(m_sel, "") if hasattr(self, "_current_procs_map") else ""
        oid = o_sel

        machine = self.db.get_machine(mid)
        operator = self.db.get_operator(oid)
        
        if not operator:
            operator_search = self.db.search_operator(oid)
            if operator_search:
                operator = operator_search[0]
                oid = operator['operator_id']

        if not machine or not operator:
            messagebox.showerror("Not Found", "Machine or Operator not found.")
            return

        skills = self.db.get_operator_skills_by_machine(oid, mid)

        self._lbl_op.configure(text=operator.get("name", "—"))
        self._lbl_opid.configure(text=oid)

        import re
        digits = "".join(filter(str.isdigit, oid))
        year_of_join = "Unknown"
        tenure = "Unknown"
        
        if digits:
            match = re.search(r'\d+', oid)
            if match:
                num_str = match.group()
                y_full = None
                
                # Check 3-digit patterns first
                if len(num_str) >= 3:
                    if num_str.startswith('2'):
                        # e.g., 216 -> 2016, 226 -> 2026
                        y_full = 2000 + int(num_str[1:3])
                    elif num_str.startswith('0'):
                        # e.g., 099 -> 1999
                        y_full = 1900 + int(num_str[1:3])
                        
                # Fallback to 2-digit patterns
                if y_full is None and len(num_str) >= 2:
                    yy = int(num_str[:2])
                    if yy > 50:
                        y_full = 1900 + yy
                    else:
                        y_full = 2000 + yy
                        
                if y_full is not None:
                    year_of_join = str(y_full)
                    current_year = datetime.datetime.now().year
                    tenure = f"{current_year - y_full} Years"
        
        self._lbl_join.configure(text=year_of_join)
        self._lbl_tenure.configure(text=tenure)

        if skills:
            self._lbl_status.configure(text=f"Registered to {machine.get('process_name', machine.get('name', 'this process'))}", fg=self.theme.c["success"])
            self._charts_title.configure(text=f"📊  Process Active - {machine.get('name', '')}")
        else:
            self._lbl_status.configure(text="Not Registered to this process", fg=self.theme.c["danger"])
            self._charts_title.configure(text="📊  Process Active")

        self._load_photo(operator.get("photo_path", ""))

        if skills:
            self._draw_individual_charts(skills, operator.get("name", oid), machine.get("name", mid), machine.get("process_name", ""))
        else:
            self._empty_charts("Operator not registered to this process.")

    def _load_photo(self, path):
        c = self.theme.c
        try:
            if path and os.path.exists(path):
                img = Image.open(path).resize((160, 160), Image.LANCZOS)
                self._photo_ref = ImageTk.PhotoImage(img)
                self._photo_lbl.configure(image=self._photo_ref, text="", width=160, height=160)
                return
        except Exception:
            pass
        self._photo_ref = None
        self._photo_lbl.configure(
            image="", text="📷",
            font=("Segoe UI", 32), fg=c["text_dim"],
            width=160, height=160
        )

    def _draw_individual_charts(self, skills: dict, op_name: str, mach_name: str, proc_name: str = ""):
        """Draw separate pie chart for EACH skill category"""
        c = self.theme.c
        for w in self._charts_frame.winfo_children():
            w.destroy()
        self._canvas_refs = []

        if not skills:
            self._empty_charts("Operator not registered to this process.")
            return

        labels = list(skills.keys())
        values = [float(v) for v in skills.values()]
        colors = c["chart_colors"][:len(labels)]

        # Create scrollable canvas for multiple charts
        canvas = tk.Canvas(self._charts_frame, bg=c["card"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self._charts_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=c["card"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        row_idx = 0
        col_idx = 0
        max_cols = 3  # Adjust based on right panel width
        
        for i, (label, value) in enumerate(skills.items()):
            fig = Figure(figsize=(2.5, 2.5), facecolor=c["card"], tight_layout=True)
            ax = fig.add_subplot(111)
            
            grid_c = c["chart_grid"]
            if value >= 100:
                colors_pie = ["#2ECC71", "#2ECC71", "#2ECC71", "#2ECC71"]
            elif value >= 75:
                colors_pie = ["#3498DB", "#3498DB", "#3498DB", grid_c]
            elif value >= 50:
                colors_pie = ["#F39C12", "#F39C12", grid_c, grid_c]
            elif value >= 25:
                colors_pie = ["#E74C3C", grid_c, grid_c, grid_c]
            else:
                colors_pie = [grid_c, grid_c, grid_c, grid_c]
                
            wedges, texts = ax.pie(
                [25, 25, 25, 25], 
                colors=colors_pie,
                startangle=90,
                counterclock=False,
                wedgeprops=dict(width=1.0, edgecolor=c["card"], linewidth=2)
            )
            
            chart_title = proc_name if proc_name and label.lower() == "process" else label
            ax.set_title(chart_title, color=c["text"], fontsize=10, pad=10)
            
            canvas2 = FigureCanvasTkAgg(fig, master=scrollable_frame)
            canvas2.draw()
            
            widget = canvas2.get_tk_widget()
            widget.grid(row=row_idx, column=col_idx, padx=10, pady=10)
            
            self._canvas_refs.append(canvas2)
            import matplotlib.pyplot as plt
            plt.close(fig)
            
            col_idx += 1
            if col_idx >= max_cols:
                col_idx = 0
                row_idx += 1

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(
            parent, bg=c["card"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )

    def _card_title(self, card, text: str):
        c = self.theme.c
        tk.Label(
            card, text=text,
            font=("Segoe UI", 12, "bold"), bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

    def _combo(self, parent, var):
        c     = self.theme.c
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "D.TCombobox", fieldbackground=c["card2"], background=c["accent"],
            foreground=c["text"], arrowcolor=c["text"],
            selectbackground=c["accent"], selectforeground="#FFFFFF"
        )
        return ttk.Combobox(
            parent, textvariable=var,
            font=("Segoe UI", 10), state="readonly", style="D.TCombobox"
        )

    def _btn(self, parent, text, bg, cmd, fg="#FFFFFF"):
        c = self.theme.c
        return tk.Button(
            parent, text=text,
            font=("Segoe UI", 10, "bold"), bg=bg, fg=fg,
            activebackground=c["border"], relief=tk.FLAT,
            padx=12, pady=7, cursor="hand2", bd=0, command=cmd
        )