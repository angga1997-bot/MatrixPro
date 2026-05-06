"""
Skill Matrix Pro System - Main Entry Point
"""
import tkinter as tk
from tkinter import ttk
import sys
import os
from PIL import Image, ImageTk

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from database.db_manager          import DatabaseManager
from views.theme_manager          import ThemeManager
from views.dashboard_view         import DashboardView
from views.register_machine_view  import RegisterMachineView
from views.register_operator_view import RegisterOperatorView
from views.communication_view     import CommunicationView

class MainApplication(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Skill Matrix Pro System")
        self.geometry("1280x750")
        self.minsize(1100, 650)
        self._center_window(1280, 750)

        try:
            icon_path = os.path.join(ROOT, "MatrixPro-2.png")
            if os.path.exists(icon_path):
                img = Image.open(icon_path)
                self._icon_img = ImageTk.PhotoImage(img)
                self.iconphoto(True, self._icon_img)
        except Exception as e:
            print(f"Failed to load icon: {e}")

        self.db    = DatabaseManager()
        self.theme = ThemeManager()
        self.theme.register_callback(self._on_theme_change)

        self._setup_ui()
        self._apply_theme()

        # Close splash screen if running as PyInstaller executable
        try:
            import pyi_splash
            pyi_splash.close()
        except ImportError:
            pass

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
        self._reg_operator_view = None   # cache for refresh_machines
        self.show_dashboard()

    def _build_sidebar(self):
        c = self.theme.c
        for w in self.sidebar.winfo_children():
            w.destroy()

        logo = tk.Frame(self.sidebar, bg=c["sidebar"], pady=18)
        logo.pack(fill=tk.X)
        try:
            logo_path = os.path.join(ROOT, "MatrixPro-1.png")
            if os.path.exists(logo_path):
                img = Image.open(logo_path)
                img = img.resize((160, int(160 * img.height / img.width)), Image.LANCZOS)
                self._sidebar_logo = ImageTk.PhotoImage(img)
                tk.Label(logo, image=self._sidebar_logo, bg=c["sidebar"]).pack(pady=10)
            else:
                tk.Label(logo, text="⚙", font=("Segoe UI", 30), bg=c["sidebar"], fg=c["accent"]).pack()
                tk.Label(logo, text="Machine\nDashboard", font=("Segoe UI", 12, "bold"), bg=c["sidebar"], fg="#FFFFFF").pack()
        except Exception as e:
            print(f"Failed to load logo: {e}")
            tk.Label(logo, text="⚙", font=("Segoe UI", 30), bg=c["sidebar"], fg=c["accent"]).pack()
            tk.Label(logo, text="Machine\nDashboard", font=("Segoe UI", 12, "bold"), bg=c["sidebar"], fg="#FFFFFF").pack()
        tk.Frame(self.sidebar, bg=c["border"], height=1).pack(
            fill=tk.X, padx=15, pady=5)

        nav = [
            ("🏠", "Dashboard",         self.show_dashboard),
            ("🏭", "Register Machine",  self.show_reg_machine),
            ("👷", "Register Operator", self.show_reg_operator),
            ("📡", "Communication",     self.show_communication),
        ]
        self.nav_btns = []
        for icon, label, cmd in nav:
            btn = tk.Button(
                self.sidebar,
                text=f"  {icon}  {label}",
                font=("Segoe UI", 11),
                bg=c["sidebar"], fg="#FFFFFF",
                activebackground=c["card"],
                activeforeground="#F30F0F",
                relief=tk.FLAT, anchor="w",
                padx=15, pady=11,
                cursor="hand2", command=cmd, bd=0
            )
            btn.pack(fill=tk.X, pady=1)
            self.nav_btns.append(btn)

        tk.Frame(self.sidebar, bg=c["sidebar"]).pack(fill=tk.BOTH, expand=True)

        tf = tk.Frame(self.sidebar, bg=c["sidebar"], pady=15)
        tf.pack(fill=tk.X)
        tk.Label(tf, text="MODE",
                 font=("Segoe UI", 9),
                 bg=c["sidebar"], fg="#FFFFFF").pack(padx=15, anchor="w")
        tk.Button(
            tf,
            text="☀  Light Mode" if self.theme.is_dark else "🌙  Dark Mode",
            font=("Segoe UI", 10, "bold"),
            bg=c["accent"], fg="#FFFFFF",
            activebackground="#FFFFFF",
            relief=tk.FLAT, padx=10, pady=8,
            cursor="hand2", command=self._toggle_theme, bd=0
        ).pack(fill=tk.X, padx=12, pady=(5, 0))

        tk.Label(self.sidebar, text="v2.0.0",
                 font=("Segoe UI", 8),
                 bg=c["sidebar"], fg="#FFFFFF").pack(pady=(5, 10))

    def _highlight(self, idx):
        c = self.theme.c
        for i, btn in enumerate(self.nav_btns):
            btn.configure(
                bg=c["card"] if i == idx else c["sidebar"],
                fg="#099B87" if i == idx else "#FFFFFF"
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
        view = RegisterOperatorView(self.content, self.db, self.theme)
        self._reg_operator_view = view
        view.refresh_machines()   # always refresh process list when page opens

    def show_communication(self):
        self._clear_content()
        self._highlight(3)
        CommunicationView(self.content, self.db, self.theme)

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
