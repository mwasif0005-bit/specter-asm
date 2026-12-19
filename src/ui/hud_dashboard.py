import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import math
import random
from datetime import datetime
from db.database import ReconDatabase
from engines.pdf_generator import SecurityReportGenerator
from engines.mass_recon import MassReconQueueModal


class ExportFormatDialog(ctk.CTkToplevel):
    def __init__(self, parent, report_data):
        super().__init__(parent)
        self.report_data = report_data

        self.title("EXPORT INTEL REPORT // CHOOSE FORMAT")
        self.geometry("460x380")
        self.resizable(False, False)
        self.configure(fg_color="#020a0c")
        self.transient(parent)
        self.grab_set()

        ctk.CTkLabel(self, text="⚡ SELECT DELIVERABLE FORMAT", font=("Consolas", 14, "bold"), text_color="#00ffcc").pack(pady=(18, 5))
        ctk.CTkLabel(self, text="Choose target file type for reconnaissance findings:", font=("Consolas", 10), text_color="#5eead4").pack(pady=(0, 15))

        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(fill="both", expand=True, padx=35)

        self.create_format_option(btn_box, "📄  Executive PDF Report (*.pdf)", "Formal documentation with compliance tables & advice", self.export_as_pdf)
        self.create_format_option(btn_box, "🌐  Interactive HTML Dashboard (*.html)", "Offline responsive dark-mode web report", self.export_as_html)
        self.create_format_option(btn_box, "📊  CSV Data Sheet (*.csv)", "Clean tabular format for Excel & triage analysis", self.export_as_csv)
        self.create_format_option(btn_box, "🔧  Machine-Readable JSON (*.json)", "Raw structured objects for API & SIEM ingestion", self.export_as_json)

        ctk.CTkButton(self, text="Close / Cancel", font=("Consolas", 10), fg_color="#072227", hover_color="#0d3b42", text_color="#94a3b8", height=30, command=self.destroy).pack(pady=(10, 15))

    def create_format_option(self, parent, title, subtitle, cmd):
        card = ctk.CTkButton(
            parent, text=f"{title}\n{subtitle}", font=("Consolas", 11, "bold"),
            text_color="#00ffcc", fg_color="#041518", hover_color="#082b31",
            border_width=1, border_color="#00ffcc", anchor="w", height=46, command=cmd
        )
        card.pack(fill="x", pady=5)

    def _get_base_filename(self):
        tgt = self.report_data.get("domain") or self.report_data.get("root_domain") or self.report_data.get("target") or "scan"
        tgt_clean = str(tgt).replace(".", "_").replace("https://", "").replace("http://", "").replace("/", "_")
        return f"Specter_Recon_{tgt_clean}_{datetime.now().strftime('%Y%m%d_%H%M')}"

    def export_as_pdf(self):
        path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=f"{self._get_base_filename()}.pdf", filetypes=[("PDF Document", "*.pdf")])
        if path:
            SecurityReportGenerator.generate_pdf(self.report_data, path)
            messagebox.showinfo("Export Complete", f"PDF Report saved:\n{path}")
            self.destroy()

    def export_as_html(self):
        path = filedialog.asksaveasfilename(defaultextension=".html", initialfile=f"{self._get_base_filename()}.html", filetypes=[("HTML Webpage", "*.html")])
        if path:
            SecurityReportGenerator.generate_html(self.report_data, path)
            messagebox.showinfo("Export Complete", f"HTML Dashboard saved:\n{path}")
            self.destroy()

    def export_as_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"{self._get_base_filename()}.csv", filetypes=[("CSV Spreadsheet", "*.csv")])
        if path:
            SecurityReportGenerator.generate_csv(self.report_data, path)
            messagebox.showinfo("Export Complete", f"CSV Spreadsheet saved:\n{path}")
            self.destroy()

    def export_as_json(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", initialfile=f"{self._get_base_filename()}.json", filetypes=[("JSON Intel", "*.json")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.report_data, f, indent=4)
            messagebox.showinfo("Export Complete", f"JSON Intel file saved:\n{path}")
            self.destroy()


class MainDashboardPage(ctk.CTkFrame):
    """
    SPECTER ASM // JARVIS-STYLE CYBER-TEAL HUD COMMAND DASHBOARD v7.0:
    - 1:1 Concept HUD Replica with Micro-Icons, Concentric Card Rings & Bottom Telemetry Matrices
    - 360-Degree Tick Arc-Reactor Posture Gauge with Horizontal Wing-Brackets & Double-Ring Badges
    - Dedicated Telemetry Sparkline Column + Amber Histogram Chart on Duration Row
    - Grid-Backed RF/PKT Oscilloscope & Top/Bottom Micro-Telemetry Bars
    """
    def __init__(
        self,
        parent,
        on_trigger_scan,
        on_open_topology=None,
        on_open_brief=None,
        on_open_watchlist=None,
        on_open_copilot=None,
        on_open_lab=None,
        on_open_hunter=None,
        on_open_airspace=None
    ):
        super().__init__(parent, fg_color="#02090b")
        self.on_trigger_scan = on_trigger_scan
        self.on_open_topology = on_open_topology
        self.on_open_brief = on_open_brief
        self.on_open_watchlist = on_open_watchlist
        self.on_open_copilot = on_open_copilot
        self.on_open_lab = on_open_lab
        self.on_open_hunter = on_open_hunter
        self.on_open_airspace = on_open_airspace

        self.current_mode = "Web Tech Fingerprint"
        self.last_results = None

        # Animation states
        self.gauge_angle = 0
        self.wave_phase = 0.0
        self.current_score = 0
        self.current_grade = ""
        self.gauge_color = "#00ffcc"
        self.header_status_txt = "STANDBY"
        self.exposure_status_txt = "NOMINAL"
        self.geo_lat_txt = "39.0458° N"
        self.geo_lon_txt = "-77.4874° W"

        self.side_cards = {}
        self.spark_canvases = []

        self.build_ui()
        self._animate_hud_engine()

    def build_ui(self):
        # 1. Top Command Telemetry Bar
        nav = ctk.CTkFrame(self, height=44, fg_color="#010608", corner_radius=0, border_width=1, border_color="#08333a")
        nav.pack(fill="x", side="top")
        nav.pack_propagate(False)

        ctk.CTkLabel(nav, text="SPECTER ASM", font=("Consolas", 16, "bold"), text_color="#00ffcc").pack(side="left", padx=(18, 10))
        self.active_tool_lbl = ctk.CTkLabel(
            nav,
            text="[ ACTIVE: WEB TECH FINGERPRINT // THREAT LEVEL: NOMINAL // SECTOR 04 ]",
            font=("Consolas", 10, "bold"),
            text_color="#2dd4bf"
        )
        self.active_tool_lbl.pack(side="left", padx=6)

        self.top_hud_canvas = tk.Canvas(nav, width=180, height=26, bg="#010608", highlightthickness=0)
        self.top_hud_canvas.pack(side="right", padx=(4, 14))

        ctk.CTkLabel(
            nav,
            text="OPERATOR: WASIF  |  ENTERPRISE SUITE v5.0",
            font=("Consolas", 10, "bold"),
            text_color="#5eead4"
        ).pack(side="right", padx=8)

        # 2. Bottom Hex & Airspace Telemetry Ticker
        ticker_bar = ctk.CTkFrame(self, height=28, fg_color="#010507", corner_radius=0, border_width=1, border_color="#08333a")
        ticker_bar.pack(fill="x", side="bottom")
        ticker_bar.pack_propagate(False)

        self.hex_ticker_lbl = ctk.CTkLabel(
            ticker_bar,
            text="⚡ [TELEMETRY] 0x84 0x29 0x57 0x6E // 802.11 BSSID AIRSPACE SENTINEL ONLINE :: EVIL-TWIN SHIELD ACTIVE :: OVERMATCH ENGAGED",
            font=("Consolas", 9, "bold"),
            text_color="#2dd4bf"
        )
        self.hex_ticker_lbl.pack(side="left", padx=16)

        self.bot_hud_canvas = tk.Canvas(ticker_bar, width=190, height=20, bg="#010507", highlightthickness=0)
        self.bot_hud_canvas.pack(side="right", padx=14)
        self._start_hex_ticker()

        # 3. Main 3-Column HUD Workspace
        main_box = ctk.CTkFrame(self, fg_color="transparent")
        main_box.pack(fill="both", expand=True, padx=12, pady=6)

        # Left HUD Sidebar (4 Vector Module Cards)
        self.left_side = ctk.CTkFrame(main_box, width=164, fg_color="transparent")
        self.left_side.pack(side="left", fill="y", padx=(0, 8))
        self.left_side.pack_propagate(False)

        left_specs = [
            ("Web Tech\nFingerprint", "WEB TECH FINGERPRINT", "ACTIVE // SCANNING", "fingerprint", "◉"),
            ("Domain\nAnalyzer", "DOMAIN ANALYZER", "STANDBY", "magnifier", "🔍"),
            ("WAF\nDetector", "WAF DETECTOR", "READY", "shield", "🛡️"),
            ("Subdomain\nHunter", "SUBDOMAIN HUNTER", "MONITORING", "radar", "📡"),
        ]
        for key, title, st, icon_type, top_sym in left_specs:
            self._create_hud_module_card(self.left_side, key, title, st, icon_type, top_sym)

        # Right HUD Sidebar (4 Vector Module Cards)
        self.right_side = ctk.CTkFrame(main_box, width=164, fg_color="transparent")
        self.right_side.pack(side="right", fill="y", padx=(8, 0))
        self.right_side.pack_propagate(False)

        right_specs = [
            ("SSL & Mail\nAuditor", "SSL & MAIL AUDITOR", "AUDITING", "padlock", "🔒"),
            ("Hash\nAnalyzer", "HASH ANALYZER", "DECRYPTING", "hashlock", "🔐"),
            ("URL\nScanner", "URL SCANNER", "THREAT HUNT", "crosshair", "🎯"),
            ("Scan\nHistory", "SCAN HISTORY", "LOGGED", "clock", "🕒"),
        ]
        for key, title, st, icon_type, top_sym in right_specs:
            self._create_hud_module_card(self.right_side, key, title, st, icon_type, top_sym)

        # Center Command Console
        center_win = ctk.CTkFrame(main_box, fg_color="#041114", corner_radius=12, border_width=2, border_color="#00ffcc")
        center_win.pack(side="left", fill="both", expand=True)

        # Center Header with Dual Equalizer Waves
        win_header = ctk.CTkFrame(center_win, height=34, fg_color="#02090b", corner_radius=10)
        win_header.pack(fill="x", padx=5, pady=(5, 4))
        win_header.pack_propagate(False)

        self.card_title = ctk.CTkLabel(
            win_header,
            text="◉ Active Module: Web Tech Fingerprint",
            font=("Consolas", 11, "bold"),
            text_color="#00ffcc"
        )
        self.card_title.pack(side="left", padx=12)

        self.mid_wave_canvas = tk.Canvas(win_header, width=210, height=22, bg="#02090b", highlightthickness=0)
        self.mid_wave_canvas.pack(side="left", padx=8)

        ctk.CTkLabel(win_header, text="—  ▢  ✕ ", font=("Consolas", 11, "bold"), text_color="#00ffcc").pack(side="right", padx=12)
        self.right_hdr_wave = tk.Canvas(win_header, width=95, height=20, bg="#02090b", highlightthickness=0)
        self.right_hdr_wave.pack(side="right", padx=4)

        # Target Control Bar
        target_bar = ctk.CTkFrame(center_win, fg_color="transparent")
        target_bar.pack(fill="x", padx=12, pady=(4, 6))

        self.input_label = ctk.CTkLabel(target_bar, text="HOST:", font=("Consolas", 11, "bold"), text_color="#00ffcc")
        self.input_label.pack(side="left", padx=(0, 6))

        self.target_entry = ctk.CTkEntry(
            target_bar,
            placeholder_text="https://wordpress.org",
            font=("Consolas", 12, "bold"),
            fg_color="#02080a",
            border_color="#0d4f58",
            text_color="#ccfbf1",
            height=34
        )
        self.target_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.target_entry.insert(0, "https://wordpress.org")
        self.target_entry.bind("<Return>", lambda e: self.handle_action())

        self.scan_btn = ctk.CTkButton(
            target_bar, text="◉ SCAN", font=("Consolas", 11, "bold"),
            fg_color="#053b36", hover_color="#0a5c54", text_color="#00ffcc",
            border_width=2, border_color="#00ffcc", width=78, height=34,
            command=self.handle_action
        )
        self.scan_btn.pack(side="left", padx=(0, 4))

        if self.on_open_airspace:
            self.airspace_btn = ctk.CTkButton(
                target_bar, text="📡 Wi-Fi", font=("Consolas", 10, "bold"),
                fg_color="#1f0a10", hover_color="#38121d", text_color="#fb7185",
                border_width=1, border_color="#f43f5e", width=68, height=34,
                command=self.open_airspace_sentinel
            )
            self.airspace_btn.pack(side="left", padx=(0, 4))

        self.hunter_btn = ctk.CTkButton(
            target_bar, text="🎯 X-Ray", font=("Consolas", 10, "bold"),
            fg_color="#211008", hover_color="#3b1c0e", text_color="#fb923c",
            border_width=1, border_color="#fb923c", width=70, height=34,
            command=self.open_threat_hunter
        )
        self.hunter_btn.pack(side="left", padx=(0, 4))

        self.export_btn = ctk.CTkButton(
            target_bar, text="⤓ Export", font=("Consolas", 10, "bold"),
            fg_color="#05211c", hover_color="#0a3b32", text_color="#34d399",
            border_width=1, border_color="#10b981", width=70, height=34,
            state="disabled", command=self.open_export_modal
        )
        self.export_btn.pack(side="left", padx=(0, 4))

        self.topology_btn = ctk.CTkButton(
            target_bar, text="🕸️ Graph", font=("Consolas", 10, "bold"),
            fg_color="#061c29", hover_color="#0c3247", text_color="#38bdf8",
            border_width=1, border_color="#38bdf8", width=68, height=34,
            state="disabled", command=self.open_topology_modal
        )
        self.topology_btn.pack(side="left", padx=(0, 4))

        self.copilot_btn = ctk.CTkButton(
            target_bar, text="🤖 AI", font=("Consolas", 10, "bold"),
            fg_color="#210912", hover_color="#3b1020", text_color="#f43f5e",
            border_width=1, border_color="#f43f5e", width=54, height=34,
            state="disabled", command=self.open_shadow_copilot
        )
        self.copilot_btn.pack(side="left", padx=(0, 4))

        self.brief_btn = ctk.CTkButton(
            target_bar, text="🧠 Brief", font=("Consolas", 10, "bold"),
            fg_color="#211a06", hover_color="#3b2f0b", text_color="#eab308",
            border_width=1, border_color="#eab308", width=66, height=34,
            state="disabled", command=self.open_ai_brief_modal
        )
        self.brief_btn.pack(side="left", padx=(0, 4))

        self.watchlist_btn = ctk.CTkButton(
            target_bar, text="👁️ Watch", font=("Consolas", 10, "bold"),
            fg_color="#062026", hover_color="#0c3a45", text_color="#22d3ee",
            border_width=1, border_color="#22d3ee", width=66, height=34,
            command=self.open_watchlist_page
        )
        self.watchlist_btn.pack(side="left", padx=(0, 4))

        self.lab_btn = ctk.CTkButton(
            target_bar, text="🔐 Lab", font=("Consolas", 10, "bold"),
            fg_color="#052118", hover_color="#0a3b2b", text_color="#10b981",
            border_width=1, border_color="#10b981", width=58, height=34,
            command=self.open_forensics_lab
        )
        self.lab_btn.pack(side="left", padx=(0, 4))

        self.mass_btn = ctk.CTkButton(
            target_bar, text="⚡ Mass", font=("Consolas", 10, "bold"),
            fg_color="#1a0b29", hover_color="#2d1347", text_color="#c084fc",
            border_width=1, border_color="#a855f7", width=62, height=34,
            command=self.open_mass_recon_modal
        )
        self.mass_btn.pack(side="left")

        # 4. Middle Telemetry Split (Left: Scan Summary + Dedicated Sparkline Column | Right: Jarvis Arc-Reactor)
        cards_frame = ctk.CTkFrame(center_win, fg_color="transparent")
        cards_frame.pack(fill="both", expand=True, padx=12, pady=(2, 6))

        # Left Summary Card
        self.card_summary = ctk.CTkFrame(cards_frame, fg_color="#030d10", corner_radius=10, border_width=1, border_color="#0d4f58")
        self.card_summary.pack(side="left", fill="both", expand=True, padx=(0, 6))

        sum_hdr = ctk.CTkFrame(self.card_summary, height=28, fg_color="#02080a", corner_radius=8)
        sum_hdr.pack(fill="x", padx=6, pady=(6, 4))
        self.lbl_head = ctk.CTkLabel(sum_hdr, text="📡 SCAN SUMMARY & TECH STACK", font=("Consolas", 11, "bold"), text_color="#00ffcc")
        self.lbl_head.pack(side="left", padx=10)

        self.lbl_target = self._make_telemetry_row(self.card_summary, "🌐 Target: Standby", "bars")
        self.lbl_ip = self._make_telemetry_row(self.card_summary, "📍 IP Address: -", "dna")
        self.lbl_server = self._make_telemetry_row(self.card_summary, "🖥️ Web Server: -", "rack")
        self.lbl_cms = self._make_telemetry_row(self.card_summary, "⚙️ Detected CMS: -", "spectrum")
        self.lbl_waf = self._make_telemetry_row(self.card_summary, "🛡️ WAF / Shield: -", "coords")
        self.lbl_frontend = self._make_telemetry_row(self.card_summary, "📦 Frontend Stack: -", "grid")
        self.lbl_duration = self._make_telemetry_row(self.card_summary, "⏱️ Duration: 0.00s", "amber_hist", text_col="#00ffcc")

        # Right Jarvis Concentric Arc-Reactor Posture Card
        card_visual = ctk.CTkFrame(cards_frame, fg_color="#030d10", corner_radius=10, border_width=1, border_color="#0d4f58")
        card_visual.pack(side="right", fill="both", expand=True, padx=(6, 0))

        vis_hdr = ctk.CTkFrame(card_visual, height=28, fg_color="#02080a", corner_radius=8)
        vis_hdr.pack(fill="x", padx=6, pady=(6, 2))
        ctk.CTkLabel(vis_hdr, text="👁️ VISUALS & POSTURE", font=("Consolas", 11, "bold"), text_color="#00ffcc").pack(side="left", padx=10)

        self.jarvis_canvas = tk.Canvas(card_visual, bg="#030d10", highlightthickness=0)
        self.jarvis_canvas.pack(fill="both", expand=True, padx=8, pady=(2, 2))

        self.lbl_score = ctk.CTkLabel(card_visual, text="SECURITY HARDENING: STANDBY (0/100)", font=("Consolas", 10, "bold"), text_color="#00ffcc")
        self.lbl_score.pack(pady=(0, 6))

        # 5. Bottom Operational Recon Logs + Grid-Backed Live Oscilloscope
        bottom_card = ctk.CTkFrame(center_win, fg_color="#030d10", corner_radius=10, border_width=1, border_color="#0d4f58")
        bottom_card.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        log_hdr = ctk.CTkFrame(bottom_card, height=26, fg_color="#02080a", corner_radius=8)
        log_hdr.pack(fill="x", padx=6, pady=(6, 4))
        ctk.CTkLabel(log_hdr, text="🛡️ OPERATIONAL RECON LOGS & ANALYSIS OUTPUT", font=("Consolas", 11, "bold"), text_color="#00ffcc").pack(side="left", padx=10)
        self.log_hdr_wave = tk.Canvas(log_hdr, width=110, height=18, bg="#02080a", highlightthickness=0)
        self.log_hdr_wave.pack(side="right", padx=12)

        log_body = ctk.CTkFrame(bottom_card, fg_color="transparent")
        log_body.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.terminal_box = ctk.CTkTextbox(
            log_body,
            font=("Consolas", 10),
            fg_color="#010709",
            text_color="#00ffcc",
            border_color="#0a3a42",
            border_width=1
        )
        self.terminal_box.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.term_wave_canvas = tk.Canvas(log_body, width=195, bg="#010709", highlightthickness=1, highlightbackground="#0a3a42")
        self.term_wave_canvas.pack(side="right", fill="y")

        self.set_active_mode("Web Tech\nFingerprint")

    def _create_hud_module_card(self, parent, mode_key, title, status_txt, icon_type, top_sym):
        card = tk.Canvas(parent, height=88, bg="#030e11", highlightthickness=1, highlightbackground="#0c464f", cursor="hand2")
        card.pack(fill="both", expand=True, pady=3)
        self.side_cards[mode_key] = {
            "canvas": card,
            "title": title,
            "status": status_txt,
            "icon_type": icon_type,
            "top_sym": top_sym,
            "active": False
        }
        card.bind("<Button-1>", lambda e, m=mode_key: self.set_active_mode(m))
        card.bind("<Configure>", lambda e, m=mode_key: self._draw_single_module_card(m))

    def _draw_single_module_card(self, mode_key):
        info = self.side_cards.get(mode_key)
        if not info:
            return
        c = info["canvas"]
        if not c.winfo_exists():
            return
        c.delete("all")
        w = c.winfo_width() or 160
        h = c.winfo_height() or 135
        active = info["active"]

        bg_col = "#062328" if active else "#030e11"
        border_col = "#00ff99" if active else "#0d4a54"
        text_col = "#00ffcc" if active else "#67e8f9"
        sub_col = "#00ff88" if active else "#475569"

        c.configure(bg=bg_col, highlightbackground=border_col)

        # Corner HUD brackets
        b_len = 9
        c.create_line(3, 3, 3 + b_len, 3, fill=border_col, width=2)
        c.create_line(3, 3, 3, 3 + b_len, fill=border_col, width=2)
        c.create_line(w - 3, 3, w - 3 - b_len, 3, fill=border_col, width=2)
        c.create_line(w - 3, 3, w - 3, 3 + b_len, fill=border_col, width=2)
        c.create_line(3, h - 3, 3 + b_len, h - 3, fill=border_col, width=2)
        c.create_line(3, h - 3, 3, h - 3 - b_len, fill=border_col, width=2)
        c.create_line(w - 3, h - 3, w - 3 - b_len, h - 3, fill=border_col, width=2)
        c.create_line(w - 3, h - 3, w - 3, h - 3 - b_len, fill=border_col, width=2)

        # Top micro-symbol + Title + [ STATUS ]
        c.create_text(w / 2, 11, text=info["top_sym"], fill=text_col, font=("Consolas", 8, "bold"))
        c.create_text(w / 2, 23, text=info["title"], fill=text_col, font=("Consolas", 8, "bold"))
        st_disp = "ACTIVE // SCANNING" if active else info["status"]
        c.create_text(w / 2, 34, text=f"[ {st_disp} ]", fill=sub_col, font=("Consolas", 7, "bold"))

        # Center Custom Vector Emblem inside Concentric Target Ring
        cx, cy = w / 2, h * 0.61
        outer_r = min(26, max(18, h * 0.19))
        c.create_oval(cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r, outline="#0a3a42", width=1, dash=(3, 3))
        c.create_arc(cx - outer_r - 3, cy - outer_r - 3, cx + outer_r + 3, cy + outer_r + 3, start=35, extent=110, outline=border_col, width=1.4, style="arc")
        c.create_arc(cx - outer_r - 3, cy - outer_r - 3, cx + outer_r + 3, cy + outer_r + 3, start=215, extent=110, outline=border_col, width=1.4, style="arc")

        itype = info["icon_type"]
        if itype == "fingerprint":
            for r in [20, 15, 10, 5]:
                c.create_arc(cx - r, cy - r, cx + r, cy + r, start=20, extent=220, outline=text_col, width=1.5, style="arc")
                c.create_arc(cx - r, cy - r, cx + r, cy + r, start=260, extent=95, outline="#2dd4bf", width=1.1, style="arc")
            c.create_line(cx - 24, cy, cx + 24, cy, fill="#00ff88", width=1.4)
        elif itype == "magnifier":
            c.create_oval(cx - 15, cy - 15, cx + 8, cy + 8, outline=text_col, width=1.8)
            c.create_line(cx + 6, cy + 6, cx + 18, cy + 18, fill=text_col, width=2.2)
            c.create_line(cx - 10, cy - 3, cx - 4, cy - 8, cx + 2, cy - 2, cx + 5, cy - 6, fill="#00ff88", width=1.4)
        elif itype == "shield":
            pts = [cx, cy - 20, cx + 17, cy - 11, cx + 14, cy + 8, cx, cy + 21, cx - 14, cy + 8, cx - 17, cy - 11]
            c.create_polygon(pts, outline=text_col, fill="#041c21", width=1.6)
            c.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, outline="#00ff88", width=1.3)
        elif itype == "radar":
            for r in [20, 13, 6]:
                c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=text_col, width=1.1)
            c.create_line(cx - 20, cy, cx + 20, cy, fill="#0d4f58")
            c.create_line(cx, cy - 20, cx, cy + 20, fill="#0d4f58")
            c.create_line(cx, cy, cx + 14, cy - 14, fill="#00ff88", width=1.8)
            c.create_oval(cx + 8, cy - 10, cx + 12, cy - 6, fill="#f43f5e", outline="")
        elif itype == "padlock":
            c.create_arc(cx - 9, cy - 20, cx + 9, cy - 4, start=0, extent=180, outline=text_col, width=1.8, style="arc")
            c.create_rectangle(cx - 13, cy - 10, cx + 13, cy + 14, outline=text_col, fill="#041c21", width=1.6)
            c.create_oval(cx - 3, cy - 2, cx + 3, cy + 2, fill="#00ff88", outline="")
        elif itype == "hashlock":
            c.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, outline="#0d4f58", width=1.2, dash=(3, 3))
            c.create_text(cx, cy, text="#256", fill=text_col, font=("Consolas", 10, "bold"))
        elif itype == "crosshair":
            c.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, outline=text_col, width=1.4)
            c.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, outline="#00ff88", width=1.2)
            c.create_line(cx - 23, cy, cx + 23, cy, fill=text_col, width=1.1)
            c.create_line(cx, cy - 23, cx, cy + 23, fill=text_col, width=1.1)
        elif itype == "clock":
            c.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, outline=text_col, width=1.6)
            c.create_line(cx, cy, cx, cy - 11, fill="#00ff88", width=1.8)
            c.create_line(cx, cy, cx + 9, cy + 4, fill=text_col, width=1.8)

        # Bottom Micro-HUD Footer inside each side card (Left mini-matrix + Right mini-equalizer)
        for mx in range(8, 36, 7):
            for my in (h - 14, h - 9):
                mcol = "#00ffcc" if (mx + my) % 3 == 0 else "#0d4f58"
                c.create_rectangle(mx, my, mx + 4, my + 3, fill=mcol, outline="")

        for bx in range(w - 42, w - 8, 5):
            bh = random.randint(3, 8)
            c.create_line(bx, h - 7, bx, h - 7 - bh, fill=sub_col, width=2)

        if active:
            c.create_line(14, h - 3, w - 14, h - 3, fill="#00ff88", width=2.5)

    def _make_telemetry_row(self, parent, initial_text, spark_type, text_col="#ccfbf1"):
        row = ctk.CTkFrame(parent, fg_color="#02090b", corner_radius=6, border_width=1, border_color="#082f36")
        row.pack(fill="x", padx=8, pady=2)

        lbl = ctk.CTkLabel(row, text=initial_text, font=("Consolas", 10, "bold"), text_color=text_col, anchor="w")
        lbl.pack(side="left", fill="x", expand=True, padx=10, pady=4)

        # Vertical separator line matching concept image
        sep = ctk.CTkFrame(row, width=1, height=18, fg_color="#0d4f58")
        sep.pack(side="left", padx=2)

        sp = tk.Canvas(row, width=136, height=22, bg="#02090b", highlightthickness=0)
        sp.pack(side="right", padx=8, pady=2)
        self.spark_canvases.append((sp, spark_type))
        return lbl

    def _animate_hud_engine(self):
        if not self.winfo_exists():
            return

        # 1. Jarvis Concentric Multi-Ring Posture Gauge (1:1 Concept Replica)
        jc = self.jarvis_canvas
        jc.delete("all")
        w = jc.winfo_width() or 340
        h = jc.winfo_height() or 215
        cx, cy = w / 2.0, h * 0.45
        base_r = min(w, h) * 0.35

        r1 = base_r + 18
        r2 = base_r + 7
        r3 = base_r - 7

        # Subtle background crosshair & horizontal HUD wing-brackets
        jc.create_line(cx - r1 - 36, cy, cx + r1 + 36, cy, fill="#082f36", width=1)
        jc.create_line(cx, cy - r1 - 12, cx, cy + r1 + 12, fill="#082f36", width=1)

        # Left & Right Horizontal Equalizer Wing-Brackets
        for side_dir in (-1, 1):
            for idx in range(6):
                wx = cx + side_dir * (r1 + 8 + idx * 5)
                wh = 8 - idx
                jc.create_line(wx, cy - wh, wx, cy + wh, fill="#00ffcc" if idx < 3 else "#0d4f58", width=2)

        # 360-degree outer tick marks
        for deg in range(0, 360, 12):
            rad = math.radians(deg)
            t_in = r1 + 2
            t_out = r1 + (6 if deg % 36 == 0 else 4)
            jc.create_line(
                cx + t_in * math.cos(rad), cy + t_in * math.sin(rad),
                cx + t_out * math.cos(rad), cy + t_out * math.sin(rad),
                fill="#00ffcc" if deg % 36 == 0 else "#0d4f58", width=1.2
            )

        # Outer segmented rotating cyan rings
        jc.create_arc(cx - r1, cy - r1, cx + r1, cy + r1, start=self.gauge_angle, extent=75, outline="#00ffcc", width=2.2, style="arc")
        jc.create_arc(cx - r1, cy - r1, cx + r1, cy + r1, start=self.gauge_angle + 180, extent=75, outline="#00ffcc", width=2.2, style="arc")

        # Main thick glowing score arc
        jc.create_oval(cx - r2, cy - r2, cx + r2, cy + r2, outline="#08282e", width=11)
        extent = (self.current_score / 100.0) * 359 if self.current_score > 0 else 45
        jc.create_arc(cx - r2, cy - r2, cx + r2, cy + r2, start=90, extent=-extent, outline=self.gauge_color, width=11, style="arc")

        # Counter-rotating inner tactical ring
        jc.create_arc(cx - r3, cy - r3, cx + r3, cy + r3, start=-self.gauge_angle * 1.5, extent=110, outline="#eab308", width=1.8, style="arc")
        jc.create_arc(cx - r3, cy - r3, cx + r3, cy + r3, start=-self.gauge_angle * 1.5 + 180, extent=110, outline="#38bdf8", width=1.8, style="arc")

        # Center Core 3-Line Grade Readout (GRADE / C / 66/100)
        core_r = max(25, r3 - 9)
        jc.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r, fill="#02090b", outline=self.gauge_color, width=1.5)
        jc.create_text(cx, cy - 17, text="GRADE", fill="#94a3b8", font=("Consolas", 7, "bold"))
        grade_disp = self.current_grade if self.current_grade else "—"
        jc.create_text(cx, cy - 1, text=grade_disp, fill=self.gauge_color, font=("Consolas", 18, "bold"))
        jc.create_text(cx, cy + 16, text=f"{self.current_score}/100", fill="#ccfbf1", font=("Consolas", 8, "bold"))

        # Bottom-Left & Bottom-Right Double-Ring Target Status Badges
        lx, rx, by = cx - r1 - 28, cx + r1 + 28, h - 22
        if lx > 24:
            jc.create_oval(lx - 11, by - 11, lx + 11, by + 11, outline="#f43f5e", width=1.8)
            jc.create_oval(lx - 6, by - 6, lx + 6, by + 6, outline="#f43f5e", fill="#2a0810", width=1.2)
            jc.create_text(lx + 15, by, anchor="w", text=f"HEADERS:\n{self.header_status_txt}", fill="#fca5a5", font=("Consolas", 7, "bold"))

        if rx < w - 24:
            jc.create_oval(rx - 11, by - 11, rx + 11, by + 11, outline="#eab308", width=1.8)
            jc.create_oval(rx - 6, by - 6, rx + 6, by + 6, outline="#eab308", fill="#291d05", width=1.2)
            jc.create_text(rx - 15, by, anchor="e", text=f"EXPOSURE:\n{self.exposure_status_txt}", fill="#fde047", font=("Consolas", 7, "bold"))

        # 2. Mini Sparklines inside Summary Rows
        for sp, stype in self.spark_canvases:
            if not sp.winfo_exists():
                continue
            sp.delete("all")
            if stype == "bars":
                for idx in range(17):
                    bh = int(5 + 12 * abs(math.sin(self.wave_phase + idx * 0.45)))
                    sp.create_line(5 + idx * 7, 20, 5 + idx * 7, 20 - bh, fill="#00ffcc", width=3)
            elif stype == "dna":
                pts1, pts2 = [], []
                for x in range(4, 130, 6):
                    y1 = 11 + math.sin(x * 0.11 + self.wave_phase) * 7
                    y2 = 11 - math.sin(x * 0.11 + self.wave_phase) * 7
                    pts1.extend([x, y1])
                    pts2.extend([x, y2])
                sp.create_line(*pts1, fill="#00ffcc", width=1.4, smooth=True)
                sp.create_line(*pts2, fill="#38bdf8", width=1.4, smooth=True)
            elif stype == "rack":
                for idx in range(10):
                    col = "#00ff88" if (idx + int(self.wave_phase * 2)) % 3 != 0 else "#eab308"
                    sp.create_rectangle(6 + idx * 12, 5, 14 + idx * 12, 17, outline=col, fill="#041c21")
            elif stype == "spectrum":
                for idx in range(21):
                    bh = int(4 + 14 * abs(math.cos(self.wave_phase * 1.3 + idx * 0.4)))
                    sp.create_line(5 + idx * 6, 20, 5 + idx * 6, 20 - bh, fill="#2dd4bf", width=2)
            elif stype == "coords":
                sp.create_text(130, 6, anchor="e", text=self.geo_lat_txt, fill="#5eead4", font=("Consolas", 7, "bold"))
                sp.create_text(130, 16, anchor="e", text=self.geo_lon_txt, fill="#2dd4bf", font=("Consolas", 7, "bold"))
            elif stype == "grid":
                for gx in range(6, 128, 10):
                    for gy in (6, 14):
                        col = "#00ffcc" if random.random() > 0.35 else "#0a3a42"
                        sp.create_rectangle(gx, gy, gx + 5, gy + 4, fill=col, outline="")
            elif stype == "amber_hist":
                # Glowing amber/orange histogram bar chart on Duration row (matching concept image)
                for idx in range(19):
                    bh = int(5 + 14 * abs(math.sin(self.wave_phase * 1.4 + idx * 0.55)))
                    col = "#f59e0b" if idx % 2 == 0 else "#fbbf24"
                    sp.create_line(5 + idx * 6, 20, 5 + idx * 6, 20 - bh, fill=col, width=3)

        # 3. Grid-Backed Terminal Live Waveform Oscilloscope
        tw = self.term_wave_canvas
        if tw.winfo_exists():
            tw.delete("all")
            th = tw.winfo_height() or 120
            mid_y = th / 2.0
            for gx in range(0, 195, 24):
                tw.create_line(gx, 0, gx, th, fill="#051c21")
            for gy in range(0, th, 24):
                tw.create_line(0, gy, 195, gy, fill="#051c21")
            tw.create_line(0, mid_y, 195, mid_y, fill="#0d4f58", dash=(2, 3))

            pts = []
            for x in range(4, 190, 5):
                spike = math.sin(x * 0.08 + self.wave_phase * 1.4) * 24
                if int(x + self.wave_phase * 20) % 60 < 10:
                    spike *= 1.45
                pts.extend([x, mid_y + spike])
            if len(pts) >= 4:
                tw.create_line(*pts, fill="#00ffcc", width=1.8, smooth=True)
            tw.create_text(97, 12, text="RF/PKT TELEMETRY", fill="#2dd4bf", font=("Consolas", 7, "bold"))

        # 4. Top / Mid / Bottom Equalizers & Micro-HUD Matrices
        for eq_c, bar_cnt in [(self.mid_wave_canvas, 26), (self.right_hdr_wave, 12), (self.log_hdr_wave, 14)]:
            if eq_c.winfo_exists():
                eq_c.delete("all")
                eh = int(eq_c["height"])
                for idx in range(bar_cnt):
                    bh = int(3 + (eh - 6) * abs(math.sin(self.wave_phase * 1.5 + idx * 0.45)))
                    eq_c.create_line(4 + idx * 7, eh - 2, 4 + idx * 7, eh - 2 - bh, fill="#00ffcc", width=2)

        if self.top_hud_canvas.winfo_exists():
            tc = self.top_hud_canvas
            tc.delete("all")
            tc.create_rectangle(6, 5, 58, 21, outline="#00ff88", fill="#042619")
            tc.create_text(32, 13, text="AES-256", fill="#00ff88", font=("Consolas", 7, "bold"))
            for idx in range(14):
                bh = int(4 + 14 * abs(math.sin(self.wave_phase * 1.6 + idx * 0.5)))
                tc.create_line(68 + idx * 7, 21, 68 + idx * 7, 21 - bh, fill="#00ffcc", width=2)

        if self.bot_hud_canvas.winfo_exists():
            bc = self.bot_hud_canvas
            bc.delete("all")
            for mx in range(8, 72, 8):
                for my in (5, 12):
                    col = "#00ffcc" if random.random() > 0.4 else "#0d4f58"
                    bc.create_rectangle(mx, my, mx + 5, my + 4, fill=col, outline="")
            for idx in range(14):
                bh = int(3 + 12 * abs(math.cos(self.wave_phase * 1.4 + idx * 0.45)))
                bc.create_line(82 + idx * 7, 17, 82 + idx * 7, 17 - bh, fill="#00ffcc", width=2)

        self.gauge_angle = (self.gauge_angle + 5) % 360
        self.wave_phase += 0.22
        self.after(45, self._animate_hud_engine)

    def _start_hex_ticker(self):
        packets = [
            "0x84 0x29 0x57 0x6E :: TLSv1.3 CIPHER_AES_256_GCM :: DEEP JS AST ENGINE ARMED",
            "0x7F 0x45 0x4C 0x46 :: SYN-ACK [PORT 443] :: BGP ROUTE & GEO TELEMETRY VERIFIED",
            "0xCA 0xFE 0xBA 0xBE :: OWASP ASVS & SOFT-404 CALIBRATOR ONLINE :: OVERMATCH ENGAGED",
            "0x13 0x37 0x90 0x90 :: NVD CVE-2026 CORRELATOR SYNCED :: THREAT INTEL FEED NOMINAL"
        ]
        if not hasattr(self, "_ticker_idx"):
            self._ticker_idx = 0

        hex_burst = " ".join(f"0x{random.randint(16, 255):02X}" for _ in range(4))
        msg = f"⚡ [TELEMETRY] {hex_burst} // {packets[self._ticker_idx % len(packets)]}"
        self.hex_ticker_lbl.configure(text=msg)
        self._ticker_idx += 1
        self.after(1800, self._start_hex_ticker)

    def set_active_mode(self, mode_name):
        new_mode = mode_name.replace("\n", " ").strip()
        if new_mode == self.current_mode and self.last_results is not None:
            return
        clean_target = mode_name.replace("\n", " ").strip().lower()
        self.current_mode = mode_name.replace("\n", " ").strip()

        for key, info in self.side_cards.items():
            clean_key = key.replace("\n", " ").strip().lower()
            info["active"] = (clean_key == clean_target)
            self._draw_single_module_card(key)

        self.active_tool_lbl.configure(text=f"[ ACTIVE: {self.current_mode.upper()} // THREAT LEVEL: NOMINAL // SECTOR 04 ]")
        self.card_title.configure(text=f"◉ Active Module: {self.current_mode}")

        self.terminal_box.delete("1.0", "end")
        self.current_score = 0
        self.current_grade = ""
        self.gauge_color = "#00ffcc"
        self.lbl_score.configure(text="SECURITY HARDENING: STANDBY (0/100)", text_color="#00ffcc")
        self.export_btn.configure(state="disabled")

        if "Scan History" in self.current_mode:
            self.input_label.configure(text="QUERY:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "ALL RECORDS")
            self.lbl_head.configure(text="🗄️ SQLITE INTELLIGENCE VAULT")
            self.load_history_view()
        elif "Subdomain" in self.current_mode:
            self.input_label.configure(text="DOMAIN:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "github.com")
            self.lbl_head.configure(text="🔎 SUBDOMAIN DISCOVERY (CT LOGS)")
            self.lbl_target.configure(text="🌐 Root Domain: Standby")
            self.lbl_ip.configure(text="📍 Total Discovered: 0")
            self.lbl_server.configure(text="🖥️ Live Endpoints: -")
            self.lbl_cms.configure(text="⚙️ Dead / Stale: -")
            self.lbl_waf.configure(text="🛡️ Mode: Passive CT Sweep")
            self.lbl_frontend.configure(text="📦 Probe Engine: 12x Threads")
        elif "SSL" in self.current_mode:
            self.input_label.configure(text="DOMAIN:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "google.com")
            self.lbl_head.configure(text="🔒 SSL/TLS & EMAIL SECURITY HEALTH")
            self.lbl_target.configure(text="🌐 Domain: Standby")
            self.lbl_ip.configure(text="📍 Authority: -")
            self.lbl_server.configure(text="🖥️ Protocol: -")
            self.lbl_cms.configure(text="⚙️ Validity: -")
            self.lbl_waf.configure(text="🛡️ SPF Record: -")
            self.lbl_frontend.configure(text="📦 DMARC Policy: -")
        elif "Hash" in self.current_mode:
            self.input_label.configure(text="TEXT:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "admin123")
            self.lbl_head.configure(text="# CRYPTOGRAPHIC HASH ENGINE")
            self.lbl_target.configure(text="🌐 Input: Standby")
            self.lbl_ip.configure(text="📍 Length: 0")
            self.lbl_server.configure(text="🖥️ Algorithm: Multi-Digest")
            self.lbl_cms.configure(text="⚙️ MD5: Ready")
            self.lbl_waf.configure(text="🛡️ SHA-1: Ready")
            self.lbl_frontend.configure(text="📦 SHA-256: Ready")
        elif "Domain" in self.current_mode:
            self.input_label.configure(text="DOMAIN:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "google.com")
            self.lbl_head.configure(text="⚡ DOMAIN INFRASTRUCTURE INTEL")
            self.lbl_target.configure(text="🌐 Domain: Standby")
            self.lbl_ip.configure(text="📍 Resolved IP: -")
            self.lbl_server.configure(text="🖥️ Reverse Host: -")
            self.lbl_cms.configure(text="⚙️ DNS Status: -")
            self.lbl_waf.configure(text="🛡️ Record: -")
            self.lbl_frontend.configure(text="📦 Gateway: -")
        elif "URL" in self.current_mode:
            self.input_label.configure(text="URL:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "https://example.com/login?redirect=admin")
            self.lbl_head.configure(text="🔗 URL SAFETY & INTEGRITY")
            self.lbl_target.configure(text="🌐 URL: Standby")
            self.lbl_ip.configure(text="📍 Scheme: -")
            self.lbl_server.configure(text="🖥️ Parameters: -")
            self.lbl_cms.configure(text="⚙️ Redirect Risk: -")
            self.lbl_waf.configure(text="🛡️ Auth Indicator: -")
            self.lbl_frontend.configure(text="📦 Audit Engine: URL Integrity")
        elif "WAF" in self.current_mode:
            self.input_label.configure(text="HOST:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "https://chatgpt.com")
            self.lbl_head.configure(text="🛡️ FIREWALL & SHIELD ANALYSIS")
            self.lbl_target.configure(text="🌐 Host: Standby")
            self.lbl_ip.configure(text="📍 Detection: Standby")
            self.lbl_server.configure(text="🖥️ Signature: -")
            self.lbl_cms.configure(text="⚙️ Cloud Shield: -")
            self.lbl_waf.configure(text="🛡️ Active WAF: -")
            self.lbl_frontend.configure(text="📦 Verification: -")
        else:
            self.input_label.configure(text="HOST:")
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, "https://wordpress.org")
            self.lbl_head.configure(text="📡 SCAN SUMMARY & TECH STACK")
            self.lbl_target.configure(text="🌐 Target: Standby")
            self.lbl_ip.configure(text="📍 IP Address: -")
            self.lbl_server.configure(text="🖥️ Web Server: -")
            self.lbl_cms.configure(text="⚙️ Detected CMS: -")
            self.lbl_waf.configure(text="🛡️ WAF / Shield: -")
            self.lbl_frontend.configure(text="📦 Frontend Stack: -")

    def handle_action(self):
        val = self.target_entry.get().strip()
        if not val:
            messagebox.showwarning("Warning", "Input cannot be empty.")
            return
        if "Scan History" in self.current_mode:
            self.load_history_view()
            return
        self.on_trigger_scan(val, self.current_mode)

    def populate_results_from_radar(self, data):
        if not data:
            return
        self.last_results = data
        g_info = data.get("grade_info", {})
        score = data.get("score", 0)

        self.current_score = score
        self.current_grade = str(g_info.get("grade", "A"))
        self.gauge_color = g_info.get("color", "#00ffcc")
        self.lbl_score.configure(text=f"{g_info.get('tier', 'AUDITED')} ({score}/100)", text_color=self.gauge_color)

        self.export_btn.configure(state="normal")
        self.topology_btn.configure(state="normal")
        self.brief_btn.configure(state="normal")
        self.copilot_btn.configure(state="normal")

        dur = data.get("duration", "1.85s")
        self.lbl_duration.configure(text=f"⏱️ Duration: {dur} [COMPLETED]")

        geo = data.get("geo_intel", {})
        lat = geo.get("lat", 39.0458)
        lon = geo.get("lon", -77.4874)
        self.geo_lat_txt = f"{lat}° N"
        self.geo_lon_txt = f"{lon}° W"

        deep_hc = data.get("deep_header_cookie", {})
        miss_cnt = len(deep_hc.get("missing_headers", []))
        self.header_status_txt = f"{miss_cnt} MISSING" if miss_cnt else "HARDENED"
        self.exposure_status_txt = "DETECTED" if score < 85 else "MINIMAL"

        self.terminal_box.delete("1.0", "end")
        self.terminal_box.insert("end", f"[*] ENGAGEMENT MISSION COMPLETE FOR: {data.get('domain')}\n")
        self.terminal_box.insert("end", f"[*] EXECUTIVE POSTURE RATING: GRADE {g_info.get('grade')} [{g_info.get('tier')}]\n")
        self.terminal_box.insert("end", f"[*] WATCHLIST DRIFT STATUS  : {data.get('drift_status', 'TRACKED')}\n")
        self.terminal_box.insert("end", f"[*] ACTION ADVISORY         : {g_info.get('recommendation')}\n")
        self.terminal_box.insert("end", "=" * 72 + "\n\n")

        loc_str = f"{geo.get('city', '')}, {geo.get('country', '')}".strip(", ") or "Global Anycast"
        cloud_str = geo.get("cloud_provider", "Direct Allocation")

        if "subdomains" in data:
            self.lbl_target.configure(text=f"🌐 Root: {data.get('domain')} [RESOLVED]")
            self.lbl_ip.configure(text=f"📍 Total Probed: {len(data.get('probed', []))} ENDPOINTS")
            self.lbl_server.configure(text=f"🖥️ Host: {cloud_str[:22]}")
            alive_count = len([p for p in data.get('probed', []) if p['is_alive']])
            self.lbl_cms.configure(text=f"⚙️ Live Endpoints: {alive_count} [ACTIVE]")
            self.lbl_waf.configure(text=f"🛡️ Region: {loc_str[:22]}")
            self.lbl_frontend.configure(text="📦 Probe Engine: Parallel Multi-Thread")

            for p in data.get("probed", []):
                st = "[LIVE]" if p["is_alive"] else "[DEAD]"
                self.terminal_box.insert("end", f"{st:<7} | HTTP {p['status_code']} | {p['ip']:<15} | {p['subdomain']}\n")

        elif "ssl_info" in data:
            s_info = data["ssl_info"]
            m_info = data["mail_info"]
            self.lbl_target.configure(text=f"🌐 Domain: {data.get('domain')}")
            self.lbl_ip.configure(text=f"📍 Issuer: {s_info.get('issuer', 'Unknown')[:20]}")
            self.lbl_server.configure(text=f"🖥️ Protocol: {s_info.get('tls_version')}")
            self.lbl_cms.configure(text=f"⚙️ Days Left: {s_info.get('days_left')}d")
            self.lbl_waf.configure(text=f"🛡️ SPF: {'Configured' if m_info['spf_found'] else 'MISSING'}")
            self.lbl_frontend.configure(text=f"📦 DMARC: {'Enforced' if m_info['dmarc_found'] else 'MISSING'}")

            self.terminal_box.insert("end", f"[+] TLS Issuer  : {s_info.get('issuer')}\n")
            self.terminal_box.insert("end", f"[+] Protocol    : {s_info.get('tls_version')} ({s_info.get('days_left')} days left)\n")
            self.terminal_box.insert("end", f"[+] SPF Defense : {'Configured' if m_info['spf_found'] else 'MISSING'}\n")
            self.terminal_box.insert("end", f"[+] DMARC Policy: {'Enforced' if m_info['dmarc_found'] else 'MISSING'}\n")

        elif "hash" in self.current_mode.lower():
            self.lbl_target.configure(text=f"🌐 Input: {data.get('target')}")
            self.lbl_server.configure(text="🖥️ Digest: Multi-Algorithm")
            self.lbl_ip.configure(text=f"📍 Length: {len(data.get('target', ''))} chars")
            self.terminal_box.insert("end", f"[+] MD5   : {data.get('md5')}\n[+] SHA1  : {data.get('sha1')}\n[+] SHA256: {data.get('sha256')}\n")

        else:
            ip_disp = f"{data.get('ip')} ({geo.get('country', 'Net')})" if geo.get('country') else data.get('ip')
            self.lbl_target.configure(text=f"🌐 Target: {data.get('domain')} [RESOLVED]")
            self.lbl_ip.configure(text=f"📍 IP / Geo: {ip_disp}")
            self.lbl_server.configure(text=f"🖥️ Server: {data.get('server', 'Hidden')}")
            self.lbl_cms.configure(text=f"⚙️ Cloud: {cloud_str[:22]}")
            self.lbl_waf.configure(text=f"🛡️ WAF: {data.get('waf', 'None')}")
            self.lbl_frontend.configure(text=f"📦 Location: {loc_str[:22]}")

            open_ports = data.get("open_services", [])
            if open_ports:
                self.terminal_box.insert("end", f"[*] IDENTIFIED {len(open_ports)} EXPOSED PERIMETER PORTS:\n")
                self.terminal_box.insert("end", "-" * 72 + "\n")
                for p in open_ports:
                    self.terminal_box.insert("end", f" -> [OPEN] Port {p['port']:<5} | {p['service']:<10} | Risk: {p['severity']:<8}\n")
                self.terminal_box.insert("end", "\n")

            audit = data.get("audit_result", {})
            self.terminal_box.insert("end", "[*] OWASP ASVS DEFENSE DIRECTIVE AUDIT:\n")
            self.terminal_box.insert("end", "-" * 72 + "\n")
            for c, d, s in audit.get("findings", []):
                self.terminal_box.insert("end", f"[{s.upper():<7}] {c:<26} -> {d}\n")

            cves = data.get("cves", [])
            if cves:
                self.terminal_box.insert("end", "\n[!] IDENTIFIED CVE VULNERABILITIES:\n")
                for c in cves:
                    self.terminal_box.insert("end", f"  ↳ [{c['severity']}] {c['cve_id']} | {c['summary']}\n")

    def load_history_view(self):
        self.terminal_box.delete("1.0", "end")
        records = ReconDatabase.get_recent_scans(limit=30)
        self.current_score = 100
        self.current_grade = "DB"
        self.lbl_score.configure(text="SQLITE VAULT INTEGRITY: 100%")

        self.terminal_box.insert("end", f"{'ID':<4} | {'TIMESTAMP':<19} | {'MODULE':<20} | {'TARGET':<20} | {'SCORE'}\n" + "-" * 72 + "\n")
        if not records:
            self.terminal_box.insert("end", "[!] No scan records found in local database yet.\n")
            return
        for r in records:
            rec_id, ts, mod, tgt, sc, summ = r
            self.terminal_box.insert("end", f"{rec_id:<4} | {ts:<19} | {mod[:18]:<20} | {tgt[:18]:<20} | {sc}%\n")

    def open_export_modal(self):
        if not self.last_results:
            messagebox.showwarning("Notice", "No scan data available to export.")
            return
        ExportFormatDialog(self, self.last_results)

    def open_topology_modal(self):
        if self.last_results and self.on_open_topology:
            self.on_open_topology(self.last_results)

    def open_ai_brief_modal(self):
        if self.last_results and self.on_open_brief:
            self.on_open_brief(self.last_results)

    def open_shadow_copilot(self):
        if self.last_results and self.on_open_copilot:
            self.on_open_copilot(self.last_results)

    def open_threat_hunter(self):
        if self.on_open_hunter:
            self.on_open_hunter()

    def open_airspace_sentinel(self):
        if self.on_open_airspace:
            self.on_open_airspace()

    def open_watchlist_page(self):
        if self.on_open_watchlist:
            self.on_open_watchlist()

    def open_forensics_lab(self):
        if self.on_open_lab:
            self.on_open_lab()

    def open_mass_recon_modal(self):
        MassReconQueueModal(self)
