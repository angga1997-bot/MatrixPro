"""
Alarm View - Skill threshold alerts & notifications
"""
import tkinter as tk
from tkinter import ttk, messagebox
import datetime


class AlarmView(tk.Frame):
    """
    Alarm system:
    - Set minimum skill threshold per machine
    - Auto-detect operators below threshold
    - Show active alarms with severity level
    - Mark alarm as resolved
    """

    SEVERITY_COLORS = {
        "CRITICAL": "#FF5555",
        "WARNING": "#FFB86C",
        "OK": "#50FA7B",
    }

    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db         = db
        self.theme      = theme
        self._alarms    = []          # list of alarm dicts
        self._resolved  = set()       # set of resolved alarm keys
        self._threshold_vars = {}     # machine_id → IntVar
        self.pack(fill=tk.BOTH, expand=True)

        self._build()
        self.theme.register_callback(self._on_theme)

    # ── Build ─────────────────────────────────────────────────────────────────

    def _build(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        for w in self.winfo_children():
            w.destroy()
        self._build_header()
        self._build_body()
        self._scan_alarms()

    def _on_theme(self):
        self._build()

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self):
        c = self.theme.c
        h = tk.Frame(self, bg=c["header"], height=60)
        h.pack(fill=tk.X)
        h.pack_propagate(False)

        tk.Label(
            h, text="🔔  Alarm & Notifications",
            font=("Segoe UI", 18, "bold"),
            bg=c["header"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=25, pady=15)

        # Alarm count badge
        self._badge_var = tk.StringVar(value="...")
        badge_frame = tk.Frame(h, bg=c["danger"], padx=10, pady=4)
        badge_frame.pack(side=tk.RIGHT, padx=25, pady=15)
        tk.Label(
            badge_frame,
            textvariable=self._badge_var,
            font=("Segoe UI", 10, "bold"),
            bg=c["danger"], fg="#FFFFFF"
        ).pack()

    # ── Body ──────────────────────────────────────────────────────────────────

    def _build_body(self):
        c    = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left: threshold settings
        left = tk.Frame(body, bg=c["bg"], width=340)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left.pack_propagate(False)
        self._build_threshold_card(left)
        self._build_summary_card(left)

        # Right: alarm list
        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_alarm_list(right)

    # ── Threshold Card ────────────────────────────────────────────────────────

    def _build_threshold_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, pady=(0, 15))

        self._card_title(card, "⚙  Skill Threshold Settings")

        hint = tk.Label(
            card,
            text="Set minimum skill % required per machine.\nOperators below threshold will trigger alarms.",
            font=("Segoe UI", 9),
            bg=c["card"], fg=c["text_dim"],
            justify=tk.LEFT
        )
        hint.pack(anchor="w", padx=15, pady=(8, 5))

        # Scrollable frame for machines
        container = tk.Frame(card, bg=c["card"])
        container.pack(fill=tk.X, padx=15, pady=(0, 5))

        machines = self.db.get_all_machines()

        if not machines:
            tk.Label(
                container,
                text="No machines registered yet.",
                font=("Segoe UI", 10),
                bg=c["card"], fg=c["text_dim"]
            ).pack(pady=10)
        else:
            for m in machines:
                self._threshold_row(container, m)

        # Buttons
        bf = tk.Frame(card, bg=c["card"])
        bf.pack(fill=tk.X, padx=15, pady=12)

        tk.Button(
            bf, text="🔍  Scan Alarms",
            font=("Segoe UI", 10, "bold"),
            bg=c["danger"], fg="#FFFFFF",
            activebackground="#CC2222",
            relief=tk.FLAT, padx=14, pady=8,
            cursor="hand2", bd=0,
            command=self._scan_alarms
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            bf, text="✅  Clear Resolved",
            font=("Segoe UI", 10),
            bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060",
            relief=tk.FLAT, padx=14, pady=8,
            cursor="hand2", bd=0,
            command=self._clear_resolved
        ).pack(side=tk.LEFT)

    def _threshold_row(self, parent, machine: dict):
        c     = self.theme.c
        mid   = machine["machine_id"]
        mname = machine["name"]

        row = tk.Frame(parent, bg=c["card"])
        row.pack(fill=tk.X, pady=5)

        tk.Label(
            row,
            text=f"{mname}\n({mid})",
            font=("Segoe UI", 9),
            bg=c["card"], fg=c["text"],
            width=14, anchor="w",
            justify=tk.LEFT
        ).pack(side=tk.LEFT)

        # Scale buttons 0/25/50/75/100
        var = tk.IntVar(value=50)  # default threshold = 50%
        self._threshold_vars[mid] = var

        btn_frame = tk.Frame(row, bg=c["card"])
        btn_frame.pack(side=tk.LEFT)

        for val in [0, 25, 50, 75, 100]:
            def _cmd(v=val, sv=var, bf=btn_frame):
                sv.set(v)
                self._highlight_threshold_btns(bf, v)

            b = tk.Button(
                btn_frame, text=f"{val}%",
                font=("Segoe UI", 8),
                bg=c["accent"] if val == 50 else c["card2"],
                fg="#FFFFFF" if val == 50 else c["text_dim"],
                activebackground=c["accent"],
                activeforeground="#FFFFFF",
                relief=tk.FLAT, padx=5, pady=3,
                cursor="hand2", bd=0,
                command=_cmd
            )
            b.pack(side=tk.LEFT, padx=1)

        tk.Label(
            row,
            textvariable=var,
            font=("Segoe UI", 9, "bold"),
            bg=c["card"], fg=c["accent"]
        ).pack(side=tk.LEFT, padx=(5, 0))
        tk.Label(
            row, text="%",
            font=("Segoe UI", 9),
            bg=c["card"], fg=c["text_dim"]
        ).pack(side=tk.LEFT)

    def _highlight_threshold_btns(self, btn_frame, active_val):
        c = self.theme.c
        for b in btn_frame.winfo_children():
            bv = int(b.cget("text").replace("%", ""))
            b.configure(
                bg=c["accent"] if bv == active_val else c["card2"],
                fg="#FFFFFF" if bv == active_val else c["text_dim"]
            )

    # ── Summary Card ──────────────────────────────────────────────────────────

    def _build_summary_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        self._card_title(card, "📊  Alarm Summary")

        sf = tk.Frame(card, bg=c["card"])
        sf.pack(fill=tk.X, padx=15, pady=15)

        for label, attr, color in [
            ("🔴  Critical", "_sum_critical", c["danger"]),
            ("🟡  Warning", "_sum_warning", c["warning"]),
            ("🟢  OK", "_sum_ok", c["success"]),
            ("📋  Total Ops", "_sum_total", c["accent"]),
        ]:
            row = tk.Frame(sf, bg=c["card"])
            row.pack(fill=tk.X, pady=4)

            tk.Label(
                row, text=label,
                font=("Segoe UI", 10),
                bg=c["card"], fg=c["text_dim"],
                width=14, anchor="w"
            ).pack(side=tk.LEFT)

            lbl = tk.Label(
                row, text="0",
                font=("Segoe UI", 12, "bold"),
                bg=c["card"], fg=color
            )
            lbl.pack(side=tk.LEFT)
            setattr(self, attr, lbl)

        # Last scan time
        self._last_scan_lbl = tk.Label(
            card,
            text="Last scan: —",
            font=("Segoe UI", 8),
            bg=c["card"], fg=c["text_dim"]
        )
        self._last_scan_lbl.pack(anchor="w", padx=15, pady=(0, 10))

    # ── Alarm List ────────────────────────────────────────────────────────────

    def _build_alarm_list(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)

        # Header
        hb = tk.Frame(card, bg=c["card2"])
        hb.pack(fill=tk.X)

        tk.Label(
            hb, text="🚨  Active Alarms",
            font=("Segoe UI", 13, "bold"),
            bg=c["card2"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=15, pady=12)

        # Filter buttons
        filter_frame = tk.Frame(hb, bg=c["card2"])
        filter_frame.pack(side=tk.RIGHT, padx=15, pady=10)

        self._filter_var = tk.StringVar(value="ALL")

        for label, val in [("All", "ALL"), ("Critical", "CRITICAL"),
                           ("Warning", "WARNING"), ("OK", "OK")]:
            tk.Radiobutton(
                filter_frame, text=label,
                variable=self._filter_var, value=val,
                font=("Segoe UI", 9),
                bg=c["card2"], fg=c["text"],
                selectcolor=c["accent"],
                activebackground=c["card2"],
                cursor="hand2",
                command=self._apply_filter
            ).pack(side=tk.LEFT, padx=4)

        # Treeview
        tf = tk.Frame(card, bg=c["card"])
        tf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Alarm.Treeview",
            background=c["tree_bg"],
            foreground=c["text"],
            fieldbackground=c["tree_bg"],
            rowheight=30,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Alarm.Treeview.Heading",
            background=c["tree_head"],
            foreground=c["accent"],
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        style.map(
            "Alarm.Treeview",
            background=[("selected", c["tree_sel"])]
        )

        columns = ["severity", "operator", "machine", "skill", "value", "threshold", "gap", "status"]
        headings = ["Severity", "Operator", "Machine", "Skill", "Value", "Threshold", "Gap", "Status"]
        widths = [80, 130, 130, 110, 65, 80, 60, 80]

        self._alarm_tree = ttk.Treeview(
            tf, columns=columns,
            show="headings", style="Alarm.Treeview"
        )
        for col, head, w in zip(columns, headings, widths):
            self._alarm_tree.heading(col, text=head)
            self._alarm_tree.column(col, width=w, minwidth=50)

        # Tag colors
        self._alarm_tree.tag_configure("CRITICAL", foreground=c["danger"])
        self._alarm_tree.tag_configure("WARNING", foreground=c["warning"])
        self._alarm_tree.tag_configure("OK", foreground=c["success"])
        self._alarm_tree.tag_configure("RESOLVED", foreground=c["text_dim"])

        sb = ttk.Scrollbar(tf, orient="vertical", command=self._alarm_tree.yview)
        self._alarm_tree.configure(yscrollcommand=sb.set)
        self._alarm_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Action bar
        af = tk.Frame(card, bg=c["card"])
        af.pack(fill=tk.X, padx=10, pady=(0, 10))

        tk.Button(
            af, text="✅  Mark as Resolved",
            font=("Segoe UI", 10, "bold"),
            bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060",
            relief=tk.FLAT, padx=12, pady=7,
            cursor="hand2", bd=0,
            command=self._mark_resolved
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            af, text="📋  Export Report",
            font=("Segoe UI", 10),
            bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0",
            relief=tk.FLAT, padx=12, pady=7,
            cursor="hand2", bd=0,
            command=self._export_report
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            af, text="🔄  Refresh",
            font=("Segoe UI", 10),
            bg=c["card2"], fg=c["text_dim"],
            activebackground=c["border"],
            relief=tk.FLAT, padx=12, pady=7,
            cursor="hand2", bd=0,
            command=self._scan_alarms
        ).pack(side=tk.LEFT)

    # ── Alarm Logic ───────────────────────────────────────────────────────────

    def _scan_alarms(self):
        """
        Scan all operator-machine assignments.
        Compare each skill value against threshold.
        Generate alarm entries.
        """
        self._alarms = []

        machines = self.db.get_all_machines()
        operators = self.db.get_all_operators()

        for machine in machines:
            mid = machine["machine_id"]
            mname = machine["name"]
            threshold = self._threshold_vars.get(mid, None)
            thresh = threshold.get() if threshold else 50

            for operator in operators:
                oid = operator["operator_id"]
                oname = operator["name"]

                skills = self.db.get_operator_skill(oid, mid)
                if not skills:
                    continue  # No assignment, skip

                for skill_name, skill_val in skills.items():
                    val = int(skill_val)
                    gap = val - thresh

                    # Determine severity
                    if gap < 0 and abs(gap) >= 50:
                        severity = "CRITICAL"
                    elif gap < 0:
                        severity = "WARNING"
                    else:
                        severity = "OK"

                    alarm_key = f"{oid}_{mid}_{skill_name}"

                    self._alarms.append({
                        "key": alarm_key,
                        "severity": severity,
                        "operator": oname,
                        "op_id": oid,
                        "machine": mname,
                        "machine_id": mid,
                        "skill": skill_name,
                        "value": val,
                        "threshold": thresh,
                        "gap": gap,
                        "status": "RESOLVED" if alarm_key in self._resolved else severity,
                    })

        self._apply_filter()
        self._update_summary()

        now = datetime.datetime.now().strftime("%d %b %Y  %H:%M:%S")
        self._last_scan_lbl.configure(text=f"Last scan: {now}")

    def _apply_filter(self):
        """Filter alarm list by severity"""
        for row in self._alarm_tree.get_children():
            self._alarm_tree.delete(row)

        f = self._filter_var.get()

        for alarm in self._alarms:
            sev = alarm["severity"]
            status = alarm["status"]

            if f != "ALL" and sev != f:
                continue

            tag = "RESOLVED" if alarm["key"] in self._resolved else sev

            gap_str = f"+{alarm['gap']}%" if alarm["gap"] >= 0 else f"{alarm['gap']}%"

            self._alarm_tree.insert("", tk.END, tags=(tag,), values=(
                f"{'🔴' if sev=='CRITICAL' else '🟡' if sev=='WARNING' else '🟢'}  {sev}",
                f"{alarm['operator']} ({alarm['op_id']})",
                f"{alarm['machine']} ({alarm['machine_id']})",
                alarm["skill"],
                f"{alarm['value']}%",
                f"{alarm['threshold']}%",
                gap_str,
                "✅ Resolved" if alarm["key"] in self._resolved else "🔔 Active",
            ))

    def _update_summary(self):
        """Update summary counters"""
        critical = sum(1 for a in self._alarms if a["severity"] == "CRITICAL"
                       and a["key"] not in self._resolved)
        warning = sum(1 for a in self._alarms if a["severity"] == "WARNING"
                      and a["key"] not in self._resolved)
        ok = sum(1 for a in self._alarms if a["severity"] == "OK")

        self._sum_critical.configure(text=str(critical))
        self._sum_warning.configure(text=str(warning))
        self._sum_ok.configure(text=str(ok))
        self._sum_total.configure(text=str(len(self._alarms)))

        active = critical + warning
        self._badge_var.set(
            f"🔔 {active} Active Alarm{'s' if active != 1 else ''}"
        )

    def _mark_resolved(self):
        """Mark selected alarm as resolved"""
        sel = self._alarm_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Please select an alarm to resolve.")
            return

        item = self._alarm_tree.item(sel[0])
        values = item["values"]

        # Extract op_id and machine_id from values
        op_part = str(values[1])   # "Name (op_id)"
        mach_part = str(values[2])  # "Name (machine_id)"
        skill = str(values[3])

        try:
            op_id = op_part.split("(")[1].replace(")", "").strip()
            mid = mach_part.split("(")[1].replace(")", "").strip()
        except IndexError:
            messagebox.showerror("Error", "Could not parse selection.")
            return

        alarm_key = f"{op_id}_{mid}_{skill}"
        self._resolved.add(alarm_key)

        messagebox.showinfo(
            "Resolved",
            f"Alarm marked as resolved:\n"
            f"Operator: {op_id}\nMachine: {mid}\nSkill: {skill}"
        )
        self._apply_filter()
        self._update_summary()

    def _clear_resolved(self):
        """Remove all resolved alarms from view"""
        count = len(self._resolved)
        if count == 0:
            messagebox.showinfo("Info", "No resolved alarms to clear.")
            return
        if messagebox.askyesno("Confirm", f"Clear {count} resolved alarm(s)?"):
            self._resolved.clear()
            self._scan_alarms()
            messagebox.showinfo("Done", "Resolved alarms cleared.")

    def _export_report(self):
        """Export alarm report to text file"""
        from tkinter import filedialog
        import os

        path = filedialog.asksaveasfilename(
            title="Save Alarm Report",
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("All Files", "*.*")],
            initialfile=f"alarm_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )
        if not path:
            return

        try:
            now = datetime.datetime.now().strftime("%d %b %Y  %H:%M:%S")
            lines = [
                "=" * 65,
                "        MACHINE DASHBOARD — ALARM REPORT",
                f"        Generated: {now}",
                "=" * 65,
                "",
                f"  Total Alarms  : {len(self._alarms)}",
                f"  Critical      : {sum(1 for a in self._alarms if a['severity']=='CRITICAL')}",
                f"  Warning       : {sum(1 for a in self._alarms if a['severity']=='WARNING')}",
                f"  OK            : {sum(1 for a in self._alarms if a['severity']=='OK')}",
                "",
                "-" * 65,
                f"  {'SEV':<10} {'OPERATOR':<20} {'MACHINE':<18} {'SKILL':<16} {'VAL':>5} {'THR':>6} {'GAP':>6}",
                "-" * 65,
            ]

            for a in self._alarms:
                gap_str = f"+{a['gap']}%" if a["gap"] >= 0 else f"{a['gap']}%"
                status = "RESOLVED" if a["key"] in self._resolved else a["severity"]
                lines.append(
                    f"  {status:<10} "
                    f"{a['operator']:<20} "
                    f"{a['machine']:<18} "
                    f"{a['skill']:<16} "
                    f"{a['value']:>4}% "
                    f"{a['threshold']:>4}% "
                    f"{gap_str:>6}"
                )

            lines += ["", "=" * 65, "  END OF REPORT", "=" * 65]

            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            messagebox.showinfo("Exported", f"Report saved to:\n{path}")

        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _card(self, parent) -> tk.Frame:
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
            font=("Segoe UI", 12, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)