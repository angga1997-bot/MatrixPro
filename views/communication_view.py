import tkinter as tk
from tkinter import ttk, messagebox
import os
import serial.tools.list_ports

class CommunicationView(tk.Frame):
    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db = db
        self.theme = theme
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
            h, text="📡  Communication Settings",
            font=("Segoe UI", 18, "bold"),
            bg=c["header"], fg=c["text"]
        ).pack(side=tk.LEFT, padx=25, pady=15)

    def _build_body(self):
        c = self.theme.c
        
        self.canvas = tk.Canvas(self, bg=c["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=c["bg"])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self._canvas_win = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self._build_arduino_section(self.scrollable_frame)
        self._build_plc_section(self.scrollable_frame)
        
    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self._canvas_win, width=event.width)

    def _on_mousewheel(self, event):
        """Enable mouse wheel scrolling"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def _card(self, parent):
        c = self.theme.c
        return tk.Frame(
            parent, bg=c["card"],
            highlightthickness=1,
            highlightbackground=c["border"]
        )

    def _build_arduino_section(self, parent):
        c = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, padx=20, pady=(20, 10))

        tk.Label(
            card, text="🔌  Arduino Communication",
            font=("Segoe UI", 12, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        inner = tk.Frame(card, bg=c["card"])
        inner.pack(fill=tk.X, padx=15, pady=12)

        # COM Port
        tk.Label(inner, text="COM Port", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=0, column=0, sticky="w", pady=5)
        
        com_frame = tk.Frame(inner, bg=c["card"])
        com_frame.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("D.TCombobox", fieldbackground=c["card2"], background=c["accent"], foreground=c["text"], arrowcolor=c["text"], selectbackground=c["accent"], selectforeground="#FFFFFF")
        
        self._com_var = tk.StringVar()
        self._fld_com = ttk.Combobox(com_frame, textvariable=self._com_var, font=("Segoe UI", 11), style="D.TCombobox")
        self._fld_com.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Button(
            com_frame, text="↻ Detect", font=("Segoe UI", 8), bg=c["accent2"], fg="#1A1A2E",
            activebackground="#00A0B8", relief=tk.FLAT, padx=5, pady=2, cursor="hand2", bd=0, command=self._detect_com_ports
        ).pack(side=tk.LEFT, padx=(5, 0))
        self._detect_com_ports()

        # Contact Pin (Registered)
        tk.Label(inner, text="Pin (Registered)", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=1, column=0, sticky="w", pady=5)
        self._fld_pin_reg = self._entry(inner)
        self._fld_pin_reg.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        # Contact Pin (Not Registered)
        tk.Label(inner, text="Pin (Not Registered)", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=2, column=0, sticky="w", pady=5)
        self._fld_pin_noreg = self._entry(inner)
        self._fld_pin_noreg.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        inner.columnconfigure(1, weight=1)

        tk.Button(
            card, text="💾 Save Arduino Config",
            font=("Segoe UI", 10, "bold"), bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0, command=self._save_arduino
        ).pack(anchor="w", padx=15, pady=(0, 15))

    def _build_plc_section(self, parent):
        c = self.theme.c
        card = self._card(parent)
        card.pack(fill=tk.X, padx=20, pady=(10, 20))

        tk.Label(
            card, text="🏭  PLC Ethernet Communication",
            font=("Segoe UI", 12, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(14, 5))
        tk.Frame(card, bg=c["border"], height=1).pack(fill=tk.X, padx=15)

        inner = tk.Frame(card, bg=c["card"])
        inner.pack(fill=tk.X, padx=15, pady=12)

        # IP Address
        tk.Label(inner, text="PLC IP Address", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=0, column=0, sticky="w", pady=5)
        
        ip_frame = tk.Frame(inner, bg=c["card"])
        ip_frame.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        self._fld_ip = self._entry(ip_frame)
        self._fld_ip.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(
            ip_frame, text="⚡ Auto Detect", font=("Segoe UI", 8), bg=c["accent2"], fg="#1A1A2E",
            activebackground="#00A0B8", relief=tk.FLAT, padx=5, pady=2, cursor="hand2", bd=0, command=self._auto_detect_plc
        ).pack(side=tk.LEFT, padx=(5, 0))

        # Port
        tk.Label(inner, text="FINS Port", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=1, column=0, sticky="w", pady=5)
        self._fld_port = self._entry(inner)
        self._fld_port.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        self._fld_port.insert(0, "9600")

        # Node Address
        tk.Label(inner, text="FINS Node", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).grid(row=2, column=0, sticky="w", pady=5)
        self._fld_node = self._entry(inner)
        self._fld_node.grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        inner.columnconfigure(1, weight=1)

        # Contacts Area
        tk.Label(
            card, text="Multiple Contacts:",
            font=("Segoe UI", 10, "bold"),
            bg=c["card"], fg=c["text"]
        ).pack(anchor="w", padx=15, pady=(5, 0))

        self._contacts_frame = tk.Frame(card, bg=c["card"])
        self._contacts_frame.pack(fill=tk.X, padx=15, pady=5)
        self._contacts_entries = []

        tk.Button(
            card, text="➕ Add Contact",
            font=("Segoe UI", 9, "bold"), bg=c["success"], fg="#1A1A2E",
            activebackground="#30C060", relief=tk.FLAT,
            padx=10, pady=5, cursor="hand2", bd=0, command=self._add_contact_row
        ).pack(anchor="w", padx=15, pady=(0, 10))
        
        self._add_contact_row() # add one default

        tk.Button(
            card, text="💾 Save PLC Config",
            font=("Segoe UI", 10, "bold"), bg=c["accent"], fg="#FFFFFF",
            activebackground="#5A48D0", relief=tk.FLAT,
            padx=14, pady=8, cursor="hand2", bd=0, command=self._save_plc
        ).pack(anchor="w", padx=15, pady=(0, 15))

    def _entry(self, parent):
        c = self.theme.c
        ef = tk.Frame(parent, bg=c["entry_bg"], highlightthickness=1, highlightbackground=c["border"])
        e = tk.Entry(ef, font=("Segoe UI", 11), bg=c["entry_bg"], fg=c["text"], insertbackground=c["text"], relief=tk.FLAT, bd=4)
        e.pack(fill=tk.X, padx=5, pady=2)
        return e

    def _detect_com_ports(self):
        ports = serial.tools.list_ports.comports()
        port_list = [port.device for port in ports]
        if not port_list:
            port_list = ["No COM ports found"]
        self._fld_com["values"] = port_list
        if port_list:
            self._fld_com.current(0)

    def _auto_detect_plc(self):
        ip = self._fld_ip.get().strip()
        if not ip:
            messagebox.showwarning("Auto Detect", "Please enter an IP address first.")
            return
        parts = ip.split(".")
        if len(parts) == 4 and parts[3].isdigit():
            self._fld_node.delete(0, tk.END)
            self._fld_node.insert(0, parts[3])
            messagebox.showinfo("Auto Detect", f"Auto-detected FINS Node: {parts[3]} based on IP {ip}\nPort set to default 9600.")
            self._fld_port.delete(0, tk.END)
            self._fld_port.insert(0, "9600")
        else:
            messagebox.showerror("Error", "Invalid IP Address format for auto-detection.")

    def _add_contact_row(self):
        c = self.theme.c
        row = tk.Frame(self._contacts_frame, bg=c["card"])
        row.pack(fill=tk.X, pady=4)

        # Type Dropdown
        type_var = tk.StringVar(value="D")
        combo = ttk.Combobox(row, textvariable=type_var, values=["D", "W", "M", "CIO"], state="readonly", font=("Segoe UI", 10), width=5, style="D.TCombobox")
        combo.pack(side=tk.LEFT, padx=(0, 5))

        # Address Entry
        tk.Label(row, text="Addr:", font=("Segoe UI", 10), bg=c["card"], fg=c["text_dim"]).pack(side=tk.LEFT)
        ef = tk.Frame(row, bg=c["entry_bg"], highlightthickness=1, highlightbackground=c["border"])
        e = tk.Entry(ef, font=("Segoe UI", 11), bg=c["entry_bg"], fg=c["text"], insertbackground=c["text"], relief=tk.FLAT, bd=4, width=8)
        e.pack(fill=tk.X, padx=2, pady=2)
        ef.pack(side=tk.LEFT, padx=(2, 10))

        # Condition Dropdown
        cond_var = tk.StringVar(value="Registered")
        combo_cond = ttk.Combobox(row, textvariable=cond_var, values=["Registered", "Not Registered"], state="readonly", font=("Segoe UI", 10), width=15, style="D.TCombobox")
        combo_cond.pack(side=tk.LEFT, padx=(0, 10))

        btn = tk.Button(
            row, text="🗑", font=("Segoe UI", 10),
            bg=c["card2"], fg=c["danger"], activebackground=c["danger"],
            activeforeground="#FFFFFF", relief=tk.FLAT, padx=5, pady=2, cursor="hand2", bd=0
        )
        btn.pack(side=tk.LEFT)
        
        entry_data = {"row": row, "type": type_var, "address": e, "condition": cond_var}
        btn.configure(command=lambda r=row, d=entry_data: self._remove_contact_row(r, d))
        
        self._contacts_entries.append(entry_data)

    def _remove_contact_row(self, row, entry_data):
        if entry_data in self._contacts_entries:
            self._contacts_entries.remove(entry_data)
        row.destroy()

    def _save_arduino(self):
        com = self._com_var.get().strip()
        pin_reg = self._fld_pin_reg.get().strip()
        pin_noreg = self._fld_pin_noreg.get().strip()
        messagebox.showinfo("Saved", f"Arduino Config Saved:\nCOM: {com}\nPin (Registered): {pin_reg}\nPin (Not Registered): {pin_noreg}")

    def _save_plc(self):
        ip = self._fld_ip.get().strip()
        port = self._fld_port.get().strip()
        node = self._fld_node.get().strip()
        
        contacts = []
        for data in self._contacts_entries:
            ctype = data["type"].get()
            caddr = data["address"].get().strip()
            ccond = data["condition"].get()
            if caddr:
                contacts.append(f"[{ccond}] {ctype}{caddr}")
                
        messagebox.showinfo("Saved", f"PLC Config Saved:\nIP: {ip}\nPort: {port}\nNode: {node}\nContacts:\n" + "\n".join(contacts))
