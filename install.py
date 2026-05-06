import os

BASE = os.path.dirname(os.path.abspath(__file__))

# ── Buat semua folder ─────────────────────────────────────────────────────────
for folder in ["views", "database", "assets"]:
    os.makedirs(os.path.join(BASE, folder), exist_ok=True)

# ── Helper tulis file ─────────────────────────────────────────────────────────
def write(path, content):
    full = os.path.join(BASE, path)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Created: {path}")

# =============================================================================
# __init__.py files
# =============================================================================
write("views/__init__.py", "")
write("database/__init__.py", "")

# =============================================================================
# views/theme_manager.py
# =============================================================================
write("views/theme_manager.py", '''"""
Theme Manager - Dark & Light mode handler
"""
import tkinter as tk


class ThemeManager:
    """Centralized theme management for Dark/Light mode"""

    DARK = {
        "bg"          : "#1E1E2E",
        "bg2"         : "#13131F",
        "card"        : "#2A2A3E",
        "card2"       : "#252538",
        "accent"      : "#7C6AF7",
        "accent2"     : "#56CFE1",
        "success"     : "#50FA7B",
        "warning"     : "#FFB86C",
        "danger"      : "#FF5555",
        "text"        : "#FFFFFF",
        "text_dim"    : "#AAAACC",
        "border"      : "#3A3A5E",
        "entry_bg"    : "#1A1A2E",
        "sidebar"     : "#13131F",
        "header"      : "#13131F",
        "toggle_bg"   : "#2A2A3E",
        "toggle_fg"   : "#AAAACC",
        "sep"         : "#3A3A5E",
        "tree_bg"     : "#252538",
        "tree_head"   : "#1E1E2E",
        "tree_sel"    : "#7C6AF7",
        "chart_bg"    : "#2A2A3E",
        "chart_ax"    : "#3A3A5E",
        "chart_text"  : "#FFFFFF",
        "chart_dim"   : "#AAAACC",
        "chart_grid"  : "#3A3A5E",
        "chart_colors": [
            "#FF6B6B","#FFA500","#7C6AF7",
            "#56CFE1","#50FA7B","#FFB86C",
            "#FF79C6","#8BE9FD"
        ],
    }

    LIGHT = {
        "bg"          : "#F0F2F8",
        "bg2"         : "#E4E7F0",
        "card"        : "#FFFFFF",
        "card2"       : "#F5F7FC",
        "accent"      : "#6A58E0",
        "accent2"     : "#00B4CC",
        "success"     : "#2ECC71",
        "warning"     : "#F39C12",
        "danger"      : "#E74C3C",
        "text"        : "#1A1A2E",
        "text_dim"    : "#5A5A7A",
        "border"      : "#D0D4E8",
        "entry_bg"    : "#FFFFFF",
        "sidebar"     : "#2A2A3E",
        "header"      : "#FFFFFF",
        "toggle_bg"   : "#E4E7F0",
        "toggle_fg"   : "#5A5A7A",
        "sep"         : "#D0D4E8",
        "tree_bg"     : "#FFFFFF",
        "tree_head"   : "#F0F2F8",
        "tree_sel"    : "#6A58E0",
        "chart_bg"    : "#FFFFFF",
        "chart_ax"    : "#D0D4E8",
        "chart_text"  : "#1A1A2E",
        "chart_dim"   : "#5A5A7A",
        "chart_grid"  : "#D0D4E8",
        "chart_colors": [
            "#E74C3C","#E67E22","#6A58E0",
            "#00B4CC","#2ECC71","#F39C12",
            "#9B59B6","#1ABC9C"
        ],
    }

    def __init__(self):
        self._mode      = "dark"
        self._callbacks = []

    @property
    def is_dark(self):
        return self._mode == "dark"

    @property
    def c(self):
        return self.DARK if self.is_dark else self.LIGHT

    def toggle(self):
        self._mode = "light" if self.is_dark else "dark"
        self._notify()

    def register_callback(self, fn):
        self._callbacks.append(fn)

    def _notify(self):
        for fn in self._callbacks:
            try:
                fn()
            except Exception:
                pass
''')

# =============================================================================
# database/db_manager.py
# =============================================================================
write("database/db_manager.py", '''"""
Database Manager
"""
import sqlite3
import os
import json


class DatabaseManager:
    DB_PATH = os.path.join(os.path.dirname(__file__), "machines.db")

    def __init__(self):
        self._init_database()

    def _get_connection(self):
        conn = sqlite3.connect(self.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS machines (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    machine_id  TEXT    UNIQUE NOT NULL,
                    name        TEXT    NOT NULL,
                    photo_path  TEXT    DEFAULT \\'\\',
                    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS operators (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    operator_id  TEXT    UNIQUE NOT NULL,
                    name         TEXT    NOT NULL,
                    photo_path   TEXT    DEFAULT \\'\\',
                    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS operator_skills (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    operator_id  TEXT    NOT NULL,
                    machine_id   TEXT    NOT NULL,
                    skills       TEXT    DEFAULT \\'{}\\',
                    updated_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(operator_id, machine_id),
                    FOREIGN KEY(operator_id) REFERENCES operators(operator_id),
                    FOREIGN KEY(machine_id)  REFERENCES machines(machine_id)
                )
            """)
            conn.commit()

    # ── MACHINE ───────────────────────────────────────────────────────────────

    def register_machine(self, machine_id, name, photo_path):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO machines (machine_id, name, photo_path) VALUES (?,?,?)",
                    (machine_id, name, photo_path)
                )
                conn.commit()
            return True, "Machine registered successfully!"
        except sqlite3.IntegrityError:
            return False, f"Machine ID \\'{machine_id}\\' already exists!"
        except Exception as e:
            return False, str(e)

    def update_machine(self, machine_id, name, photo_path):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE machines SET name=?, photo_path=? WHERE machine_id=?",
                    (name, photo_path, machine_id)
                )
                conn.commit()
            return True, "Machine updated successfully!"
        except Exception as e:
            return False, str(e)

    def delete_machine(self, machine_id):
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM operator_skills WHERE machine_id=?", (machine_id,))
                conn.execute("DELETE FROM machines WHERE machine_id=?", (machine_id,))
                conn.commit()
            return True, "Machine deleted successfully!"
        except Exception as e:
            return False, str(e)

    def get_machine(self, machine_id):
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM machines WHERE machine_id=?", (machine_id,)
            ).fetchone()
        return dict(row) if row else None

    def get_all_machines(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM machines ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_all_machine_ids(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT machine_id FROM machines ORDER BY machine_id"
            ).fetchall()
        return [r["machine_id"] for r in rows]

    def machine_exists(self, machine_id):
        with self._get_connection() as conn:
            r = conn.execute(
                "SELECT 1 FROM machines WHERE machine_id=?", (machine_id,)
            ).fetchone()
        return r is not None

    # ── OPERATOR ──────────────────────────────────────────────────────────────

    def register_operator(self, operator_id, name, photo_path):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO operators (operator_id, name, photo_path) VALUES (?,?,?)",
                    (operator_id, name, photo_path)
                )
                conn.commit()
            return True, "Operator registered successfully!"
        except sqlite3.IntegrityError:
            return False, f"Operator ID \\'{operator_id}\\' already exists!"
        except Exception as e:
            return False, str(e)

    def update_operator(self, operator_id, name, photo_path):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE operators SET name=?, photo_path=? WHERE operator_id=?",
                    (name, photo_path, operator_id)
                )
                conn.commit()
            return True, "Operator updated successfully!"
        except Exception as e:
            return False, str(e)

    def delete_operator(self, operator_id):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "DELETE FROM operator_skills WHERE operator_id=?", (operator_id,)
                )
                conn.execute(
                    "DELETE FROM operators WHERE operator_id=?", (operator_id,)
                )
                conn.commit()
            return True, "Operator deleted successfully!"
        except Exception as e:
            return False, str(e)

    def get_operator(self, operator_id):
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id=?", (operator_id,)
            ).fetchone()
        return dict(row) if row else None

    def get_all_operators(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM operators ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_all_operator_ids(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT operator_id FROM operators ORDER BY operator_id"
            ).fetchall()
        return [r["operator_id"] for r in rows]

    def operator_exists(self, operator_id):
        with self._get_connection() as conn:
            r = conn.execute(
                "SELECT 1 FROM operators WHERE operator_id=?", (operator_id,)
            ).fetchone()
        return r is not None

    # ── OPERATOR SKILLS ───────────────────────────────────────────────────────

    def save_operator_skill(self, operator_id, machine_id, skills):
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO operator_skills (operator_id, machine_id, skills, updated_at)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(operator_id, machine_id)
                    DO UPDATE SET skills=excluded.skills,
                                  updated_at=CURRENT_TIMESTAMP
                """, (operator_id, machine_id, json.dumps(skills)))
                conn.commit()
            return True, "Skill matrix saved successfully!"
        except Exception as e:
            return False, str(e)

    def get_operator_skill(self, operator_id, machine_id):
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT skills FROM operator_skills WHERE operator_id=? AND machine_id=?",
                (operator_id, machine_id)
            ).fetchone()
        if row:
            try:
                return json.loads(row["skills"])
            except Exception:
                return {}
        return {}

    def get_operator_all_machines(self, operator_id):
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT os.machine_id, m.name AS machine_name,
                       os.skills, os.updated_at
                FROM   operator_skills os
                JOIN   machines m ON m.machine_id = os.machine_id
                WHERE  os.operator_id = ?
                ORDER  BY os.updated_at DESC
            """, (operator_id,)).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            try:
                d["skills"] = json.loads(d["skills"])
            except Exception:
                d["skills"] = {}
            result.append(d)
        return result

    def get_machine_all_operators(self, machine_id):
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT os.operator_id, op.name AS operator_name,
                       op.photo_path, os.skills, os.updated_at
                FROM   operator_skills os
                JOIN   operators op ON op.operator_id = os.operator_id
                WHERE  os.machine_id = ?
                ORDER  BY op.name
            """, (machine_id,)).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            try:
                d["skills"] = json.loads(d["skills"])
            except Exception:
                d["skills"] = {}
            result.append(d)
        return result

    def delete_operator_skill(self, operator_id, machine_id):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "DELETE FROM operator_skills WHERE operator_id=? AND machine_id=?",
                    (operator_id, machine_id)
                )
                conn.commit()
            return True, "Assignment removed!"
        except Exception as e:
            return False, str(e)
''')

# =============================================================================
# main.py
# =============================================================================
write("main.py", '''"""
Machine Dashboard System - Main Entry Point
"""
import tkinter as tk
from tkinter import ttk
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from database.db_manager          import DatabaseManager
from views.theme_manager          import ThemeManager
from views.dashboard_view         import DashboardView
from views.register_machine_view  import RegisterMachineView
from views.register_operator_view import RegisterOperatorView


class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Machine Dashboard System")
        self.geometry("1280x750")
        self.minsize(1100, 650)
        self._center_window(1280, 750)

        self.db    = DatabaseManager()
        self.theme = ThemeManager()
        self.theme.register_callback(self._on_theme_change)

        self._setup_ui()
        self._apply_theme()

    def _center_window(self, w, h):
        x = (self.winfo_screenwidth()  // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _setup_ui(self):
        c = self.theme.c
        self.sidebar = tk.Frame(self, bg=c["sidebar"], width=210)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        self._build_sidebar()
        self.content = tk.Frame(self, bg=c["bg"])
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.show_dashboard()

    def _build_sidebar(self):
        c = self.theme.c
        for w in self.sidebar.winfo_children():
            w.destroy()

        logo = tk.Frame(self.sidebar, bg=c["sidebar"], pady=18)
        logo.pack(fill=tk.X)
        tk.Label(logo, text="⚙", font=("Segoe UI", 30),
                 bg=c["sidebar"], fg=c["accent"]).pack()
        tk.Label(logo, text="Machine\\nDashboard",
                 font=("Segoe UI", 12, "bold"),
                 bg=c["sidebar"], fg="#FFFFFF").pack()
        tk.Frame(self.sidebar, bg=c["border"], height=1).pack(
            fill=tk.X, padx=15, pady=5)

        nav = [
            ("🏠", "Dashboard",         self.show_dashboard),
            ("🏭", "Register Machine",  self.show_reg_machine),
            ("👷", "Register Operator", self.show_reg_operator),
        ]
        self.nav_btns = []
        for icon, label, cmd in nav:
            btn = tk.Button(
                self.sidebar,
                text=f"  {icon}  {label}",
                font=("Segoe UI", 11),
                bg=c["sidebar"], fg="#AAAACC",
                activebackground=c["card"],
                activeforeground="#FFFFFF",
                relief=tk.FLAT, anchor="w",
                padx=15, pady=11,
                cursor="hand2", command=cmd, bd=0
            )
            btn.pack(fill=tk.X, pady=1)
            self.nav_btns.append(btn)

        tk.Frame(self.sidebar, bg=c["sidebar"]).pack(fill=tk.BOTH, expand=True)

        tf = tk.Frame(self.sidebar, bg=c["sidebar"], pady=15)
        tf.pack(fill=tk.X)
        tk.Label(tf, text="🎨  Appearance",
                 font=("Segoe UI", 9),
                 bg=c["sidebar"], fg="#888899").pack(padx=15, anchor="w")
        tk.Button(
            tf,
            text="☀  Light Mode" if self.theme.is_dark else "🌙  Dark Mode",
            font=("Segoe UI", 10, "bold"),
            bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0",
            relief=tk.FLAT, padx=10, pady=8,
            cursor="hand2", command=self._toggle_theme, bd=0
        ).pack(fill=tk.X, padx=12, pady=(5, 0))

        tk.Label(self.sidebar, text="v2.0.0",
                 font=("Segoe UI", 8),
                 bg=c["sidebar"], fg="#444466").pack(pady=(5, 10))

    def _highlight(self, idx):
        c = self.theme.c
        for i, btn in enumerate(self.nav_btns):
            btn.configure(
                bg=c["card"] if i == idx else c["sidebar"],
                fg="#FFFFFF" if i == idx else "#AAAACC"
            )

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_dashboard(self):
        self._clear_content()
        self._highlight(0)
        DashboardView(self.content, self.db, self.theme)

    def show_reg_machine(self):
        self._clear_content()
        self._highlight(1)
        RegisterMachineView(self.content, self.db, self.theme)

    def show_reg_operator(self):
        self._clear_content()
        self._highlight(2)
        RegisterOperatorView(self.content, self.db, self.theme)

    def _toggle_theme(self):
        self.theme.toggle()

    def _on_theme_change(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        self.sidebar.configure(bg=c["sidebar"])
        self.content.configure(bg=c["bg"])
        self._build_sidebar()
        self.show_dashboard()

    def _apply_theme(self):
        self.configure(bg=self.theme.c["bg"])


if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
''')

# =============================================================================
# views/dashboard_view.py
# =============================================================================
write("views/dashboard_view.py", '''"""
Dashboard View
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
        self.db   = db
        self.theme = theme
        self.pack(fill=tk.BOTH, expand=True)
        self._photo_ref  = None
        self._canvas_ref = None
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
        tk.Label(h, text="🏠  Dashboard",
                 font=("Segoe UI", 18, "bold"),
                 bg=c["header"], fg=c["text"]).pack(side=tk.LEFT, padx=25, pady=15)
        now = datetime.datetime.now().strftime("%d %b %Y  %H:%M")
        tk.Label(h, text=f"🕐  {now}",
                 font=("Segoe UI", 10),
                 bg=c["header"], fg=c["text_dim"]).pack(side=tk.RIGHT, padx=25)

    def _build_body(self):
        c = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        left = tk.Frame(body, bg=c["bg"], width=330)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left.pack_propagate(False)
        self._build_select_card(left)
        self._build_info_card(left)

        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_chart_card(right)

    def _build_select_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, pady=(0, 15))
        self._card_title(card, "🔍  Select Machine & Operator")

        inner = tk.Frame(card, bg=c["card"])
        inner.pack(fill=tk.X, padx=15, pady=10)

        tk.Label(inner, text="Machine ID",
                 font=("Segoe UI", 10),
                 bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(0, 3))
        self._machine_var   = tk.StringVar()
        self._machine_combo = self._combo(inner, self._machine_var)
        self._machine_combo.pack(fill=tk.X, pady=(0, 10))
        self._machine_combo.bind("<<ComboboxSelected>>", self._on_machine_select)

        tk.Label(inner, text="Operator",
                 font=("Segoe UI", 10),
                 bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(0, 3))
        self._op_var   = tk.StringVar()
        self._op_combo = self._combo(inner, self._op_var)
        self._op_combo.pack(fill=tk.X, pady=(0, 10))
        self._op_combo.bind("<<ComboboxSelected>>", self._on_op_select)

        bf = tk.Frame(inner, bg=c["card"])
        bf.pack(fill=tk.X)
        self._btn(bf, "🔍  Load",    c["accent"], self._load_data).pack(side=tk.LEFT, padx=(0, 6))
        self._btn(bf, "↺  Refresh", c["card2"],  self._refresh_combos,
                  fg=c["text_dim"]).pack(side=tk.LEFT)

        self._refresh_combos()

    def _on_machine_select(self, _=None):
        mid       = self._machine_var.get().split(" | ")[0].strip()
        operators = self.db.get_machine_all_operators(mid)
        op_list   = [f"{o[\\'operator_id\\']} | {o[\\'operator_name\\']}" for o in operators]
        self._op_combo["values"] = op_list
        if op_list:
            self._op_combo.current(0)

    def _on_op_select(self, _=None):
        self._load_data()

    def _refresh_combos(self):
        machines = self.db.get_all_machines()
        m_list   = [f"{m[\\'machine_id\\']} | {m[\\'name\\']}" for m in machines]
        self._machine_combo["values"] = m_list
        if m_list:
            self._machine_combo.current(0)
            self._on_machine_select()

    def _build_info_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)
        self._card_title(card, "📋  Information")

        pf     = tk.Frame(card, bg=c["card"])
        pf.pack(pady=12)
        border = tk.Frame(pf, bg=c["accent"], padx=3, pady=3)
        border.pack()
        self._photo_lbl = tk.Label(
            border, bg=c["card2"],
            width=110, height=110,
            text="📷", font=("Segoe UI", 22), fg=c["text_dim"]
        )
        self._photo_lbl.pack()

        rf = tk.Frame(card, bg=c["card"])
        rf.pack(fill=tk.X, padx=15, pady=(0, 15))
        for label, attr in [
            ("Operator", "_lbl_op"),
            ("Op. ID",   "_lbl_opid"),
            ("Machine",  "_lbl_mach"),
            ("Mach. ID", "_lbl_machid"),
            ("Skills",   "_lbl_skills"),
            ("Updated",  "_lbl_updated"),
        ]:
            self._info_row(rf, label, attr)

    def _info_row(self, parent, label, attr):
        c   = self.theme.c
        row = tk.Frame(parent, bg=c["card"])
        row.pack(fill=tk.X, pady=3)
        tk.Label(row, text=f"{label}:",
                 font=("Segoe UI", 10),
                 bg=c["card"], fg=c["text_dim"],
                 width=9, anchor="w").pack(side=tk.LEFT)
        lbl = tk.Label(row, text="—",
                       font=("Segoe UI", 10, "bold"),
                       bg=c["card"], fg=c["text"],
                       anchor="w", wraplength=170)
        lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        setattr(self, attr, lbl)

    def _build_chart_card(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)
        hbar = tk.Frame(card, bg=c["card2"])
        hbar.pack(fill=tk.X)
        tk.Label(hbar, text="📊  Skill Matrix",
                 font=("Segoe UI", 13, "bold"),
                 bg=c["card2"], fg=c["text"]).pack(side=tk.LEFT, padx=15, pady=12)
        tk.Label(hbar, text="Scale: 0% | 25% | 50% | 75% | 100%",
                 font=("Segoe UI", 9),
                 bg=c["card2"], fg=c["accent2"]).pack(side=tk.RIGHT, padx=15)
        self._chart_frame = tk.Frame(card, bg=c["card"])
        self._chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._empty_chart()

    def _empty_chart(self):
        c = self.theme.c
        for w in self._chart_frame.winfo_children():
            w.destroy()
        tk.Label(self._chart_frame,
                 text="⚙\\n\\nSelect Machine & Operator\\nto view Skill Matrix",
                 font=("Segoe UI", 14),
                 bg=c["card"], fg=c["text_dim"],
                 justify=tk.CENTER
                 ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _load_data(self):
        m_sel = self._machine_var.get()
        o_sel = self._op_var.get()
        if not m_sel or not o_sel:
            messagebox.showwarning("Selection Required",
                                   "Please select both Machine and Operator.")
            return
        mid      = m_sel.split(" | ")[0].strip()
        oid      = o_sel.split(" | ")[0].strip()
        machine  = self.db.get_machine(mid)
        operator = self.db.get_operator(oid)
        skills   = self.db.get_operator_skill(oid, mid)
        if not machine or not operator:
            messagebox.showerror("Not Found", "Machine or Operator not found.")
            return
        self._lbl_op.configure(     text=operator.get("name", "—"))
        self._lbl_opid.configure(   text=oid)
        self._lbl_mach.configure(   text=machine.get("name", "—"))
        self._lbl_machid.configure( text=mid)
        self._lbl_skills.configure( text=f"{len(skills)} categories")
        raw = operator.get("created_at", "—")
        try:
            dt  = datetime.datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
            raw = dt.strftime("%d %b %Y")
        except Exception:
            pass
        self._lbl_updated.configure(text=raw)
        self._load_photo(operator.get("photo_path", ""))
        if skills:
            self._draw_chart(skills, operator.get("name", oid), machine.get("name", mid))
        else:
            self._empty_chart()
            messagebox.showinfo("No Skills",
                                f"No skill matrix found for\\n"
                                f"Operator \\'{oid}\\' on Machine \\'{mid}\\'.")

    def _load_photo(self, path):
        c = self.theme.c
        try:
            if path and os.path.exists(path):
                img = Image.open(path).resize((110, 110), Image.LANCZOS)
                self._photo_ref = ImageTk.PhotoImage(img)
                self._photo_lbl.configure(image=self._photo_ref, text="",
                                          width=110, height=110)
                return
        except Exception:
            pass
        self._photo_ref = None
        self._photo_lbl.configure(image="", text="📷",
                                  font=("Segoe UI", 22),
                                  fg=c["text_dim"], width=110, height=110)

    def _draw_chart(self, skills, op_name, mach_name):
        c = self.theme.c
        for w in self._chart_frame.winfo_children():
            w.destroy()
        labels = list(skills.keys())
        values = [float(v) for v in skills.values()]
        colors = c["chart_colors"][:len(labels)]
        fig    = Figure(figsize=(9, 5), facecolor=c["chart_bg"], tight_layout=True)

        ax1 = fig.add_subplot(121)
        ax1.set_facecolor(c["chart_bg"])
        explode = [0.06 if v == max(values) else 0 for v in values]
        _, _, autotexts = ax1.pie(
            values, colors=colors, explode=explode,
            autopct=lambda p: f"{p:.1f}%" if p > 3 else "",
            startangle=140, pctdistance=0.75,
            wedgeprops={"linewidth": 2, "edgecolor": c["chart_bg"]}
        )
        for at in autotexts:
            at.set_color("white"); at.set_fontsize(9); at.set_fontweight("bold")
        ax1.set_title(f"{op_name}\\n@ {mach_name}",
                      color=c["chart_text"], fontsize=11, fontweight="bold", pad=8)

        ax2 = fig.add_subplot(122)
        ax2.set_facecolor(c["chart_bg"])
        for scale in self.SKILL_SCALE:
            ax2.axhline(y=scale, color=c["chart_grid"],
                        linestyle="--", linewidth=0.8, alpha=0.7)
        bars = ax2.bar(range(len(labels)), values,
                       color=colors, edgecolor=c["chart_bg"],
                       linewidth=1.5, width=0.6, zorder=3)
        for bar, val in zip(bars, values):
            ax2.text(bar.get_x() + bar.get_width() / 2,
                     bar.get_height() + 1.5, f"{int(val)}%",
                     ha="center", va="bottom",
                     color=c["chart_text"], fontsize=9, fontweight="bold")
        ax2.set_xticks(range(len(labels)))
        ax2.set_xticklabels(labels, rotation=20, ha="right",
                            color=c["chart_text"], fontsize=9)
        ax2.set_yticks(self.SKILL_SCALE)
        ax2.set_yticklabels([f"{s}%" for s in self.SKILL_SCALE],
                            color=c["chart_dim"], fontsize=9)
        ax2.set_ylim(0, 115)
        ax2.set_title("Skill Level per Category",
                      color=c["chart_text"], fontsize=11, fontweight="bold")
        for sp in ["top", "right"]:
            ax2.spines[sp].set_visible(False)
        for sp in ["bottom", "left"]:
            ax2.spines[sp].set_color(c["chart_ax"])
        ax2.tick_params(colors=c["chart_dim"])

        patches = [
            mpatches.Patch(color=colors[i], label=f"{labels[i]} ({int(values[i])}%)")
            for i in range(len(labels))
        ]
        fig.legend(handles=patches, loc="lower center",
                   ncol=min(len(labels), 4),
                   facecolor=c["card2"], edgecolor=c["border"],
                   labelcolor=c["chart_text"], fontsize=9, framealpha=0.9)

        canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
        canvas.draw()
        canvas.get_tk_widget().configure(bg=c["chart_bg"])
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self._canvas_ref = canvas
        import matplotlib.pyplot as plt
        plt.close(fig)

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(parent, bg=c["card"],
                        highlightthickness=1,
                        highlightbackground=c["border"])

    def _card_title(self, card, text):
        c = self.theme.c
        tk.Label(card, text=text, font=("Segoe UI", 12, "bold"),
                 bg=c["card"], fg=c["text"]).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

    def _combo(self, parent, var):
        c     = self.theme.c
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("D.TCombobox",
                        fieldbackground=c["card2"], background=c["accent"],
                        foreground=c["text"], arrowcolor=c["text"],
                        selectbackground=c["accent"], selectforeground="#FFFFFF")
        return ttk.Combobox(parent, textvariable=var,
                            font=("Segoe UI", 10),
                            state="readonly", style="D.TCombobox")

    def _btn(self, parent, text, bg, cmd, fg="#FFFFFF"):
        c = self.theme.c
        return tk.Button(parent, text=text, font=("Segoe UI", 10, "bold"),
                         bg=bg, fg=fg, activebackground=c["border"],
                         relief=tk.FLAT, padx=12, pady=7,
                         cursor="hand2", bd=0, command=cmd)
''')

# =============================================================================
# views/register_machine_view.py
# =============================================================================
write("views/register_machine_view.py", '''"""
Register Machine View
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, shutil, datetime
from PIL import Image, ImageTk


class RegisterMachineView(tk.Frame):
    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db    = db
        self.theme = theme
        self.pack(fill=tk.BOTH, expand=True)
        self._photo_ref  = None
        self._photo_path = tk.StringVar()
        self._edit_mode  = False
        self._edit_id    = None
        self._build()
        self.theme.register_callback(self._on_theme)

    def _build(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        for w in self.winfo_children():
            w.destroy()
        self._build_header()
        self._build_body()

    def _on_theme(self): self._build()

    def _build_header(self):
        c = self.theme.c
        h = tk.Frame(self, bg=c["header"], height=60)
        h.pack(fill=tk.X); h.pack_propagate(False)
        tk.Label(h, text="🏭  Register Machine / Process",
                 font=("Segoe UI", 18, "bold"),
                 bg=c["header"], fg=c["text"]).pack(side=tk.LEFT, padx=25, pady=15)
        cnt = len(self.db.get_all_machines())
        tk.Label(h, text=f"Total: {cnt} machines",
                 font=("Segoe UI", 10),
                 bg=c["header"], fg=c["text_dim"]).pack(side=tk.RIGHT, padx=25)

    def _build_body(self):
        c = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        left = tk.Frame(body, bg=c["bg"], width=360)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left.pack_propagate(False)
        self._build_form(left)
        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_list(right)

    def _build_form(self, parent):
        c    = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.BOTH, expand=True)
        self._form_title = tk.Label(card, text="➕  New Machine / Process",
                                    font=("Segoe UI", 13, "bold"),
                                    bg=c["card"], fg=c["text"])
        self._form_title.pack(anchor="w", padx=15, pady=(15, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        pf = tk.Frame(card, bg=c["card"]); pf.pack(pady=12)
        border = tk.Frame(pf, bg=c["accent"], padx=3, pady=3); border.pack()
        self._prev_lbl = tk.Label(border, bg=c["card2"],
                                  width=115, height=115,
                                  text="📷\\nClick to upload",
                                  font=("Segoe UI", 9),
                                  fg=c["text_dim"], cursor="hand2")
        self._prev_lbl.pack()
        self._prev_lbl.bind("<Button-1>", lambda e: self._browse())
        tk.Button(pf, text="📁  Browse Photo",
                  font=("Segoe UI", 9), bg=c["card2"], fg=c["text_dim"],
                  activebackground=c["border"], relief=tk.FLAT,
                  padx=10, pady=5, cursor="hand2", bd=0,
                  command=self._browse).pack(pady=(6, 0))

        ff = tk.Frame(card, bg=c["card"]); ff.pack(fill=tk.X, padx=15)
        self._fld_id   = self._field(ff, "Machine / Process ID  *")
        self._fld_name = self._field(ff, "Machine / Process Name  *")

        bf = tk.Frame(card, bg=c["card"]); bf.pack(fill=tk.X, padx=15, pady=15)
        self._submit_btn = tk.Button(bf, text="✅  Register",
                                     font=("Segoe UI", 10, "bold"),
                                     bg=c["accent"], fg="#FFFFFF",
                                     activebackground="#5A48D0",
                                     relief=tk.FLAT, padx=14, pady=8,
                                     cursor="hand2", bd=0, command=self._submit)
        self._submit_btn.pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(bf, text="🗑  Clear",
                  font=("Segoe UI", 10), bg=c["card2"], fg=c["text_dim"],
                  activebackground=c["border"], relief=tk.FLAT,
                  padx=14, pady=8, cursor="hand2", bd=0,
                  command=self._clear).pack(side=tk.LEFT)

    def _build_list(self, parent):
        c    = self.theme.c
        card = self._card(parent); card.pack(fill=tk.BOTH, expand=True)
        hb = tk.Frame(card, bg=c["card2"]); hb.pack(fill=tk.X)
        tk.Label(hb, text="📁  Registered Machines",
                 font=("Segoe UI", 13, "bold"),
                 bg=c["card2"], fg=c["text"]).pack(side=tk.LEFT, padx=15, pady=12)
        tk.Button(hb, text="↺  Refresh",
                  font=("Segoe UI", 9), bg=c["accent"], fg="#FFFFFF",
                  activebackground="#5A48D0", relief=tk.FLAT,
                  padx=10, pady=5, cursor="hand2", bd=0,
                  command=self._load_list).pack(side=tk.RIGHT, padx=15, pady=10)

        tf = tk.Frame(card, bg=c["card"]); tf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._tree = self._treeview(tf,
                                    columns=["machine_id","name","registered"],
                                    headings=["Machine ID","Name","Registered"],
                                    widths=[150, 250, 130])
        self._tree.bind("<Double-1>", lambda e: self._edit_selected())

        af = tk.Frame(card, bg=c["card"]); af.pack(fill=tk.X, padx=10, pady=(0,10))
        tk.Button(af, text="✏  Edit",
                  font=("Segoe UI", 10), bg=c["warning"], fg="#1A1A2E",
                  activebackground="#C8901A", relief=tk.FLAT,
                  padx=12, pady=7, cursor="hand2", bd=0,
                  command=self._edit_selected).pack(side=tk.LEFT, padx=(0,8))
        tk.Button(af, text="🗑  Delete",
                  font=("Segoe UI", 10), bg=c["danger"], fg="#FFFFFF",
                  activebackground="#BB2222", relief=tk.FLAT,
                  padx=12, pady=7, cursor="hand2", bd=0,
                  command=self._delete_selected).pack(side=tk.LEFT)
        self._load_list()

    def _load_list(self):
        for r in self._tree.get_children(): self._tree.delete(r)
        for m in self.db.get_all_machines():
            raw = m.get("created_at","")
            try:
                dt = datetime.datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
                raw = dt.strftime("%d %b %Y")
            except Exception: pass
            self._tree.insert("", tk.END, values=(m["machine_id"], m["name"], raw))

    def _submit(self):
        mid  = self._fld_id.get().strip()
        name = self._fld_name.get().strip()
        path = self._photo_path.get()
        if not mid:  messagebox.showerror("Validation","Machine ID is required!"); return
        if not name: messagebox.showerror("Validation","Machine Name is required!"); return
        saved = self._save_photo(path, mid)
        if self._edit_mode:
            ok, msg = self.db.update_machine(self._edit_id, name, saved)
        else:
            ok, msg = self.db.register_machine(mid, name, saved)
        if ok:
            messagebox.showinfo("Success", msg)
            self._clear(); self._load_list()
        else:
            messagebox.showerror("Error", msg)

    def _edit_selected(self):
        sel = self._tree.selection()
        if not sel: messagebox.showwarning("Select","Please select a machine."); return
        mid  = self._tree.item(sel[0])["values"][0]
        mach = self.db.get_machine(str(mid))
        if not mach: return
        self._clear()
        self._fld_id.insert(0, mach["machine_id"])
        self._fld_id.configure(state="disabled")
        self._fld_name.insert(0, mach["name"])
        if mach.get("photo_path") and os.path.exists(mach["photo_path"]):
            self._photo_path.set(mach["photo_path"])
            self._preview(mach["photo_path"])
        self._edit_mode = True; self._edit_id = mach["machine_id"]
        self._form_title.configure(text=f"✏  Editing: {mach[\\'machine_id\\']}")
        self._submit_btn.configure(text="💾  Update")

    def _delete_selected(self):
        sel = self._tree.selection()
        if not sel: messagebox.showwarning("Select","Please select a machine."); return
        mid = self._tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Delete machine \\'{mid}\\'?"):
            ok, msg = self.db.delete_machine(str(mid))
            if ok:
                messagebox.showinfo("Deleted", msg)
                self._load_list(); self._clear()
            else: messagebox.showerror("Error", msg)

    def _clear(self):
        c = self.theme.c
        self._fld_id.configure(state="normal")
        self._fld_id.delete(0, tk.END)
        self._fld_name.delete(0, tk.END)
        self._photo_path.set("")
        self._photo_ref = None
        self._prev_lbl.configure(image="", text="📷\\nClick to upload", width=115, height=115)
        self._edit_mode = False; self._edit_id = None
        self._form_title.configure(text="➕  New Machine / Process")
        self._submit_btn.configure(text="✅  Register")

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Select Photo",
            filetypes=[("Images","*.png *.jpg *.jpeg *.bmp *.gif"),("All","*.*")])
        if path: self._photo_path.set(path); self._preview(path)

    def _preview(self, path):
        try:
            img = Image.open(path).resize((115,115), Image.LANCZOS)
            self._photo_ref = ImageTk.PhotoImage(img)
            self._prev_lbl.configure(image=self._photo_ref, text="", width=115, height=115)
        except Exception as e: messagebox.showwarning("Image Error", str(e))

    def _save_photo(self, src, mid):
        if not src or not os.path.exists(src): return ""
        assets = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        os.makedirs(assets, exist_ok=True)
        ext  = os.path.splitext(src)[1]
        dest = os.path.join(assets, f"machine_{mid}{ext}")
        try: shutil.copy2(src, dest); return dest
        except Exception: return src

    def _field(self, parent, label):
        c = self.theme.c
        tk.Label(parent, text=label, font=("Segoe UI",10),
                 bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(10,3))
        ef = tk.Frame(parent, bg=c["entry_bg"],
                      highlightthickness=1, highlightbackground=c["border"])
        ef.pack(fill=tk.X)
        e = tk.Entry(ef, font=("Segoe UI",11),
                     bg=c["entry_bg"], fg=c["text"],
                     insertbackground=c["text"], relief=tk.FLAT, bd=7)
        e.pack(fill=tk.X)
        return e

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(parent, bg=c["card"],
                        highlightthickness=1, highlightbackground=c["border"])

    def _treeview(self, parent, columns, headings, widths):
        c     = self.theme.c
        style = ttk.Style(); style.theme_use("clam")
        style.configure("M.Treeview",
                        background=c["tree_bg"], foreground=c["text"],
                        fieldbackground=c["tree_bg"], rowheight=28,
                        font=("Segoe UI",10))
        style.configure("M.Treeview.Heading",
                        background=c["tree_head"], foreground=c["accent"],
                        font=("Segoe UI",10,"bold"), relief="flat")
        style.map("M.Treeview", background=[("selected", c["tree_sel"])])
        tree = ttk.Treeview(parent, columns=columns, show="headings", style="M.Treeview")
        for col, head, w in zip(columns, headings, widths):
            tree.heading(col, text=head); tree.column(col, width=w, minwidth=60)
        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        return tree
''')

# =============================================================================
# views/register_operator_view.py
# =============================================================================
write("views/register_operator_view.py", '''"""
Register Operator View
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os, shutil, datetime
from PIL import Image, ImageTk


class RegisterOperatorView(tk.Frame):
    SKILLS = ["Cutting","Welding","Assembly",
              "Quality Check","Maintenance","Programming"]
    SCALE  = [0, 25, 50, 75, 100]

    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db    = db
        self.theme = theme
        self.pack(fill=tk.BOTH, expand=True)
        self._photo_ref  = None
        self._photo_path = tk.StringVar()
        self._skill_vars = {}
        self._op_locked  = False
        self._build()
        self.theme.register_callback(self._on_theme)

    def _build(self):
        c = self.theme.c
        self.configure(bg=c["bg"])
        for w in self.winfo_children(): w.destroy()
        self._skill_vars = {}
        self._build_header()
        self._build_body()

    def _on_theme(self): self._build()

    def _build_header(self):
        c = self.theme.c
        h = tk.Frame(self, bg=c["header"], height=60)
        h.pack(fill=tk.X); h.pack_propagate(False)
        tk.Label(h, text="👷  Register Operator",
                 font=("Segoe UI", 18, "bold"),
                 bg=c["header"], fg=c["text"]).pack(side=tk.LEFT, padx=25, pady=15)
        cnt = len(self.db.get_all_operators())
        tk.Label(h, text=f"Total: {cnt} operators",
                 font=("Segoe UI", 10),
                 bg=c["header"], fg=c["text_dim"]).pack(side=tk.RIGHT, padx=25)

    def _build_body(self):
        c = self.theme.c
        body = tk.Frame(self, bg=c["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        left = tk.Frame(body, bg=c["bg"], width=390)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0,15))
        left.pack_propagate(False)
        self._build_op_form(left)
        self._build_machine_selector(left)

        right = tk.Frame(body, bg=c["bg"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_skill_card(right)
        self._build_assignment_list(right)

    def _build_op_form(self, parent):
        c    = self.theme.c
        card = self._card(parent); card.pack(fill=tk.X, pady=(0,12))
        self._op_form_title = tk.Label(card, text="👤  Operator Information",
                                       font=("Segoe UI",12,"bold"),
                                       bg=c["card"], fg=c["text"])
        self._op_form_title.pack(anchor="w", padx=15, pady=(14,5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        content = tk.Frame(card, bg=c["card"]); content.pack(fill=tk.X, padx=15, pady=10)
        left_col = tk.Frame(content, bg=c["card"]); left_col.pack(side=tk.LEFT, padx=(0,12))
        border = tk.Frame(left_col, bg=c["accent"], padx=2, pady=2); border.pack()
        self._prev_lbl = tk.Label(border, bg=c["card2"],
                                  width=90, height=90,
                                  text="📷", font=("Segoe UI",18),
                                  fg=c["text_dim"], cursor="hand2")
        self._prev_lbl.pack()
        self._prev_lbl.bind("<Button-1>", lambda e: self._browse())
        tk.Button(left_col, text="📁 Browse",
                  font=("Segoe UI",8), bg=c["card2"], fg=c["text_dim"],
                  activebackground=c["border"], relief=tk.FLAT,
                  padx=5, pady=3, cursor="hand2", bd=0,
                  command=self._browse).pack(pady=(4,0))

        right_col = tk.Frame(content, bg=c["card"]); right_col.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(right_col, text="Operator ID  *",
                 font=("Segoe UI",10), bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(0,3))
        id_row = tk.Frame(right_col, bg=c["card"]); id_row.pack(fill=tk.X, pady=(0,4))
        ef = tk.Frame(id_row, bg=c["entry_bg"],
                      highlightthickness=1, highlightbackground=c["border"])
        ef.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        self._fld_op_id = tk.Entry(ef, font=("Segoe UI",11),
                                   bg=c["entry_bg"], fg=c["text"],
                                   insertbackground=c["text"], relief=tk.FLAT, bd=7)
        self._fld_op_id.pack(fill=tk.X)
        self._fld_op_id.bind("<Return>", lambda e: self._check_operator())
        tk.Button(id_row, text="Check",
                  font=("Segoe UI",9,"bold"), bg=c["accent2"], fg="#1A1A2E",
                  activebackground="#00A0B8", relief=tk.FLAT,
                  padx=8, pady=6, cursor="hand2", bd=0,
                  command=self._check_operator).pack(side=tk.LEFT)

        self._op_status_lbl = tk.Label(right_col, text="",
                                       font=("Segoe UI",9,"italic"),
                                       bg=c["card"], fg=c["text_dim"])
        self._op_status_lbl.pack(anchor="w", pady=(0,4))
        self._fld_op_name = self._field(right_col, "Operator Name  *")

        bf = tk.Frame(card, bg=c["card"]); bf.pack(fill=tk.X, padx=15, pady=10)
        self._op_submit_btn = tk.Button(bf, text="✅  Save Operator",
                                        font=("Segoe UI",10,"bold"),
                                        bg=c["accent"], fg="#FFFFFF",
                                        activebackground="#5A48D0",
                                        relief=tk.FLAT, padx=12, pady=7,
                                        cursor="hand2", bd=0,
                                        command=self._save_operator)
        self._op_submit_btn.pack(side=tk.LEFT, padx=(0,8))
        tk.Button(bf, text="🗑  Clear",
                  font=("Segoe UI",10), bg=c["card2"], fg=c["text_dim"],
                  activebackground=c["border"], relief=tk.FLAT,
                  padx=12, pady=7, cursor="hand2", bd=0,
                  command=self._clear_op).pack(side=tk.LEFT)

    def _build_machine_selector(self, parent):
        c    = self.theme.c
        card = self._card(parent); card.pack(fill=tk.X)
        tk.Label(card, text="🏭  Select Machine / Process",
                 font=("Segoe UI",12,"bold"),
                 bg=c["card"], fg=c["text"]).pack(anchor="w", padx=15, pady=(14,5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)
        inner = tk.Frame(card, bg=c["card"]); inner.pack(fill=tk.X, padx=15, pady=12)
        tk.Label(inner, text="Machine / Process",
                 font=("Segoe UI",10), bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(0,4))
        self._mach_var   = tk.StringVar()
        self._mach_combo = self._combo(inner, self._mach_var)
        self._mach_combo.pack(fill=tk.X, pady=(0,8))
        self._mach_combo.bind("<<ComboboxSelected>>", self._on_machine_change)
        self._load_machine_combo()
        self._mach_info_lbl = tk.Label(inner, text="",
                                       font=("Segoe UI",9,"italic"),
                                       bg=c["card"], fg=c["accent2"])
        self._mach_info_lbl.pack(anchor="w")

    def _load_machine_combo(self):
        machines = self.db.get_all_machines()
        self._mach_combo["values"] = [f"{m[\\'machine_id\\']} | {m[\\'name\\']}" for m in machines]
        if machines: self._mach_combo.current(0)

    def _on_machine_change(self, _=None):
        self._check_existing_skill_assignment()

    def _check_existing_skill_assignment(self):
        op_id = self._fld_op_id.get().strip()
        mid   = self._get_selected_machine_id()
        if not op_id or not mid: return
        existing = self.db.get_operator_skill(op_id, mid)
        if existing:
            self._mach_info_lbl.configure(
                text="⚠  Skill matrix exists — editing will overwrite",
                fg=self.theme.c["warning"])
            self._load_skills_to_form(existing)
        else:
            self._mach_info_lbl.configure(
                text="✔  No skills yet for this machine",
                fg=self.theme.c["success"])

    def _get_selected_machine_id(self):
        val = self._mach_var.get()
        return val.split(" | ")[0].strip() if " | " in val else val.strip()

    def _build_skill_card(self, parent):
        c    = self.theme.c
        card = self._card(parent); card.pack(fill=tk.X, pady=(0,12))
        hb   = tk.Frame(card, bg=c["card2"]); hb.pack(fill=tk.X)
        tk.Label(hb, text="⚡  Skill Matrix  —  per Machine",
                 font=("Segoe UI",12,"bold"),
                 bg=c["card2"], fg=c["text"]).pack(side=tk.LEFT, padx=15, pady=11)
        tk.Label(hb, text="Scale: 0% | 25% | 50% | 75% | 100%",
                 font=("Segoe UI",9),
                 bg=c["card2"], fg=c["accent2"]).pack(side=tk.RIGHT, padx=15)
        tk.Label(card,
                 text="ℹ  Same operator can have DIFFERENT skill levels on different machines.",
                 font=("Segoe UI",9,"italic"),
                 bg=c["card"], fg=c["text_dim"]).pack(anchor="w", padx=15, pady=(8,4))

        grid = tk.Frame(card, bg=c["card"]); grid.pack(fill=tk.X, padx=15, pady=(4,12))
        for idx, skill in enumerate(self.SKILLS):
            self._skill_row(grid, skill, idx)

        bf = tk.Frame(card, bg=c["card"]); bf.pack(fill=tk.X, padx=15, pady=(0,12))
        tk.Button(bf, text="💾  Save Skill Matrix",
                  font=("Segoe UI",10,"bold"), bg=c["success"], fg="#1A1A2E",
                  activebackground="#30C060", relief=tk.FLAT,
                  padx=14, pady=8, cursor="hand2", bd=0,
                  command=self._save_skills).pack(side=tk.LEFT, padx=(0,8))
        tk.Button(bf, text="↺  Reset Skills",
                  font=("Segoe UI",10), bg=c["card2"], fg=c["text_dim"],
                  activebackground=c["border"], relief=tk.FLAT,
                  padx=14, pady=8, cursor="hand2", bd=0,
                  command=self._reset_skills).pack(side=tk.LEFT)

    def _skill_row(self, parent, skill, idx):
        c   = self.theme.c
        row = idx // 2; col = idx % 2
        frame = tk.Frame(parent, bg=c["card"])
        frame.grid(row=row, column=col, padx=6, pady=5, sticky="ew")
        parent.columnconfigure(col, weight=1)
        var = tk.IntVar(value=0)
        self._skill_vars[skill] = var
        tk.Label(frame, text=skill, font=("Segoe UI",10,"bold"),
                 bg=c["card"], fg=c["text"], width=14, anchor="w").pack(side=tk.LEFT)
        btn_grp = tk.Frame(frame, bg=c["card"]); btn_grp.pack(side=tk.LEFT)
        for val in self.SCALE:
            def _cmd(v=val, sv=var, bg=btn_grp):
                sv.set(v); self._highlight_skill_btns(bg, v)
            tk.Button(btn_grp, text=f"{val}%",
                      font=("Segoe UI",9), bg=c["card2"], fg=c["text_dim"],
                      activebackground=c["accent"], activeforeground="#FFFFFF",
                      relief=tk.FLAT, padx=7, pady=3,
                      cursor="hand2", bd=0, command=_cmd).pack(side=tk.LEFT, padx=1)
        tk.Label(frame, textvariable=var, font=("Segoe UI",10,"bold"),
                 bg=c["card"], fg=c["accent"], width=3).pack(side=tk.LEFT, padx=(6,0))
        tk.Label(frame, text="%", font=("Segoe UI",10),
                 bg=c["card"], fg=c["text_dim"]).pack(side=tk.LEFT)

    def _highlight_skill_btns(self, btn_grp, active_val):
        c = self.theme.c
        for b in btn_grp.winfo_children():
            bv = int(b.cget("text").replace("%",""))
            b.configure(bg=c["accent"] if bv==active_val else c["card2"],
                        fg="#FFFFFF" if bv==active_val else c["text_dim"])

    def _load_skills_to_form(self, skills):
        for skill, var in self._skill_vars.items():
            var.set(skills.get(skill, 0))

    def _reset_skills(self):
        for var in self._skill_vars.values(): var.set(0)

    def _build_assignment_list(self, parent):
        c    = self.theme.c
        card = self._card(parent); card.pack(fill=tk.BOTH, expand=True)
        hb   = tk.Frame(card, bg=c["card2"]); hb.pack(fill=tk.X)
        tk.Label(hb, text="📋  Operator Assignments",
                 font=("Segoe UI",12,"bold"),
                 bg=c["card2"], fg=c["text"]).pack(side=tk.LEFT, padx=15, pady=11)
        tk.Button(hb, text="↺  Refresh",
                  font=("Segoe UI",9), bg=c["accent"], fg="#FFFFFF",
                  activebackground="#5A48D0", relief=tk.FLAT,
                  padx=10, pady=5, cursor="hand2", bd=0,
                  command=self._load_assignment_list).pack(side=tk.RIGHT, padx=15, pady=10)

        tf = tk.Frame(card, bg=c["card"]); tf.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._ass_tree = self._treeview(tf,
            columns =["op_id","op_name","machine_id","machine_name","skills","updated"],
            headings=["Op. ID","Operator","Mach. ID","Machine","Skills","Updated"],
            widths  =[90,140,90,140,80,100])
        self._ass_tree.bind("<Double-1>", lambda e: self._load_assignment_to_form())

        af = tk.Frame(card, bg=c["card"]); af.pack(fill=tk.X, padx=10, pady=(0,10))
        tk.Button(af, text="✏  Load to Form",
                  font=("Segoe UI",10), bg=c["warning"], fg="#1A1A2E",
                  activebackground="#C8901A", relief=tk.FLAT,
                  padx=12, pady=7, cursor="hand2", bd=0,
                  command=self._load_assignment_to_form).pack(side=tk.LEFT, padx=(0,8))
        tk.Button(af, text="🗑  Remove Assignment",
                  font=("Segoe UI",10), bg=c["danger"], fg="#FFFFFF",
                  activebackground="#BB2222", relief=tk.FLAT,
                  padx=12, pady=7, cursor="hand2", bd=0,
                  command=self._delete_assignment).pack(side=tk.LEFT)
        self._load_assignment_list()

    def _load_assignment_list(self):
        for r in self._ass_tree.get_children(): self._ass_tree.delete(r)
        for op in self.db.get_all_operators():
            for a in self.db.get_operator_all_machines(op["operator_id"]):
                raw = a.get("updated_at","")
                try:
                    dt = datetime.datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")
                    raw = dt.strftime("%d %b %Y")
                except Exception: pass
                self._ass_tree.insert("", tk.END, values=(
                    op["operator_id"], op["name"],
                    a["machine_id"], a["machine_name"],
                    f"{len(a[\\'skills\\'])} skills", raw))

    def _load_assignment_to_form(self):
        sel = self._ass_tree.selection()
        if not sel: messagebox.showwarning("Select","Please select an assignment row."); return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0]); mid = str(vals[2])
        operator = self.db.get_operator(op_id)
        if not operator: return
        self._clear_op()
        self._fld_op_id.insert(0, op_id)
        self._fld_op_id.configure(state="disabled")
        self._fld_op_name.insert(0, operator["name"])
        self._op_locked = True
        self._op_status_lbl.configure(
            text="✔  Existing operator — editing skills only",
            fg=self.theme.c["success"])
        self._op_submit_btn.configure(text="✅  Operator Saved", state="disabled")
        if operator.get("photo_path") and os.path.exists(operator["photo_path"]):
            self._photo_path.set(operator["photo_path"])
            self._preview(operator["photo_path"])
        machines = self.db.get_all_machines()
        for i, m in enumerate(machines):
            if m["machine_id"] == mid:
                self._mach_combo.current(i); break
        skills = self.db.get_operator_skill(op_id, mid)
        self._load_skills_to_form(skills)
        self._mach_info_lbl.configure(
            text="⚠  Editing existing skill matrix",
            fg=self.theme.c["warning"])

    def _delete_assignment(self):
        sel = self._ass_tree.selection()
        if not sel: messagebox.showwarning("Select","Please select an assignment."); return
        vals = self._ass_tree.item(sel[0])["values"]
        op_id = str(vals[0]); mid = str(vals[2])
        if messagebox.askyesno("Confirm", f"Remove assignment:\\nOperator \\'{op_id}\\' → Machine \\'{mid}\\'?"):
            ok, msg = self.db.delete_operator_skill(op_id, mid)
            if ok: messagebox.showinfo("Done", msg); self._load_assignment_list()
            else:  messagebox.showerror("Error", msg)

    def _check_operator(self):
        op_id    = self._fld_op_id.get().strip()
        if not op_id: messagebox.showwarning("Input","Please enter an Operator ID first."); return
        operator = self.db.get_operator(op_id)
        c        = self.theme.c
        if operator:
            self._fld_op_name.delete(0, tk.END)
            self._fld_op_name.insert(0, operator["name"])
            self._fld_op_name.configure(state="disabled")
            self._fld_op_id.configure(state="disabled")
            if operator.get("photo_path") and os.path.exists(operator["photo_path"]):
                self._photo_path.set(operator["photo_path"])
                self._preview(operator["photo_path"])
            self._op_locked = True
            self._op_status_lbl.configure(
                text=f"✔  Found: \\'{operator[\\'name\\']}\\' — assign skills below",
                fg=c["success"])
            self._op_submit_btn.configure(text="✅  Operator Exists", state="disabled")
            self._check_existing_skill_assignment()
        else:
            self._fld_op_name.configure(state="normal")
            self._op_locked = False
            self._op_status_lbl.configure(
                text="✦  New operator — fill in details below",
                fg=c["accent2"])
            self._op_submit_btn.configure(text="✅  Save Operator", state="normal")

    def _save_operator(self):
        op_id = self._fld_op_id.get().strip()
        name  = self._fld_op_name.get().strip()
        path  = self._photo_path.get()
        if not op_id: messagebox.showerror("Validation","Operator ID is required!"); return
        if not name:  messagebox.showerror("Validation","Operator Name is required!"); return
        saved = self._save_photo(path, op_id)
        if self._op_locked:
            ok, msg = self.db.update_operator(op_id, name, saved)
        else:
            ok, msg = self.db.register_operator(op_id, name, saved)
        if ok: messagebox.showinfo("Success", msg); self._load_assignment_list()
        else:  messagebox.showerror("Error", msg)

    def _save_skills(self):
        op_id = self._fld_op_id.get().strip()
        mid   = self._get_selected_machine_id()
        if not op_id:
            messagebox.showerror("Validation","Please enter an Operator ID first."); return
        if not mid:
            messagebox.showerror("Validation","Please select a Machine."); return
        if not self.db.operator_exists(op_id):
            messagebox.showerror("Operator Not Found",
                                 f"Operator \\'{op_id}\\' is not registered yet.\\nPlease save the operator first.")
            return
        skills = {skill: var.get() for skill, var in self._skill_vars.items()}
        ok, msg = self.db.save_operator_skill(op_id, mid, skills)
        if ok:
            messagebox.showinfo("Saved", msg)
            self._load_assignment_list()
            self._check_existing_skill_assignment()
        else: messagebox.showerror("Error", msg)

    def _clear_op(self):
        c = self.theme.c
        self._fld_op_id.configure(state="normal"); self._fld_op_id.delete(0, tk.END)
        self._fld_op_name.configure(state="normal"); self._fld_op_name.delete(0, tk.END)
        self._photo_path.set(""); self._photo_ref = None
        self._prev_lbl.configure(image="", text="📷",
                                 font=("Segoe UI",18), fg=c["text_dim"],
                                 width=90, height=90)
        self._op_locked = False
        self._op_status_lbl.configure(text="")
        self._op_submit_btn.configure(text="✅  Save Operator", state="normal")
        self._mach_info_lbl.configure(text="")
        self._reset_skills()

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Select Operator Photo",
            filetypes=[("Images","*.png *.jpg *.jpeg *.bmp"),("All","*.*")])
        if path: self._photo_path.set(path); self._preview(path)

    def _preview(self, path):
        try:
            img = Image.open(path).resize((90,90), Image.LANCZOS)
            self._photo_ref = ImageTk.PhotoImage(img)
            self._prev_lbl.configure(image=self._photo_ref, text="", width=90, height=90)
        except Exception as e: messagebox.showwarning("Image Error", str(e))

    def _save_photo(self, src, op_id):
        if not src or not os.path.exists(src): return ""
        assets = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        os.makedirs(assets, exist_ok=True)
        ext  = os.path.splitext(src)[1]
        dest = os.path.join(assets, f"operator_{op_id}{ext}")
        try: shutil.copy2(src, dest); return dest
        except Exception: return src

    def _field(self, parent, label):
        c = self.theme.c
        tk.Label(parent, text=label, font=("Segoe UI",10),
                 bg=c["card"], fg=c["text_dim"]).pack(anchor="w", pady=(8,3))
        ef = tk.Frame(parent, bg=c["entry_bg"],
                      highlightthickness=1, highlightbackground=c["border"])
        ef.pack(fill=tk.X)
        e = tk.Entry(ef, font=("Segoe UI",11),
                     bg=c["entry_bg"], fg=c["text"],
                     insertbackground=c["text"], relief=tk.FLAT, bd=7)
        e.pack(fill=tk.X)
        return e

    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(parent, bg=c["card"],
                        highlightthickness=1, highlightbackground=c["border"])

    def _combo(self, parent, var):
        c = self.theme.c
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Op.TCombobox",
                        fieldbackground=c["card2"], background=c["accent"],
                        foreground=c["text"], arrowcolor=c["text"],
                        selectbackground=c["accent"], selectforeground="#FFFFFF")
        return ttk.Combobox(parent, textvariable=var,
                            font=("Segoe UI",10), state="readonly", style="Op.TCombobox")

    def _treeview(self, parent, columns, headings, widths):
        c = self.theme.c
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Op.Treeview",
                        background=c["tree_bg"], foreground=c["text"],
                        fieldbackground=c["tree_bg"], rowheight=27,
                        font=("Segoe UI",10))
        style.configure("Op.Treeview.Heading",
                        background=c["tree_head"], foreground=c["accent"],
                        font=("Segoe UI",10,"bold"), relief="flat")
        style.map("Op.Treeview", background=[("selected", c["tree_sel"])])
        tree = ttk.Treeview(parent, columns=columns, show="headings", style="Op.Treeview")
        for col, head, w in zip(columns, headings, widths):
            tree.heading(col, text=head); tree.column(col, width=w, minwidth=50)
        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        return tree
''')

print("\n" + "="*55)
print("✅  ALL FILES CREATED SUCCESSFULLY!")
print("="*55)
print("\nRun the app:")
print("  python main.py")