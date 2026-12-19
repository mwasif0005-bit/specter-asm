import customtkinter as ctk
import tkinter as tk
import threading
import socket
import time
import random
import hashlib
import traceback
from datetime import datetime
import requests
import math

# Custom Modules
from engines.recon_engines import ReconEngines
from db.database import ReconDatabase
from engines.cve_correlator import CVECorrelator
from ui.cyber_radar import CyberRadarWidget
from ui.intel_cascade import IntelCascadePage
from ui.audio_effects import CyberAudioEngine
from ui.world_map import CyberWorldMapWidget
from ui.topology_graph import NetworkTopologyPage
from ai_copilot.ai_threat_brief import AIThreatBriefPage
from engines.takeover_auditor import SubdomainTakeoverAuditor
from engines.header_inspector import DeepHeaderCookieInspector
from engines.watchlist_monitor import WatchlistStorage, WatchlistMonitorPage
from ai_copilot.shadow_copilot import ShadowAICopilotPage
from ui.forensics_lab import CyberForensicsLabPage
from engines.threat_hunter import ThreatHunterPage
from ui.hud_dashboard import MainDashboardPage
from ui.radar_hud import FullscreenRadarPage
from ui.cyber_gateway import launch_cyber_gateway


# Optional Wi-Fi Sentinel support if present
try:
    from ui.airspace_sentinel import AirspaceSentinelPage
    HAS_AIRSPACE = True
except Exception:
    HAS_AIRSPACE = False

ctk.set_appearance_mode("Dark")
ReconDatabase.init_db()
WatchlistStorage.init_table()


# ==========================================
# 1. CYBER TERMINAL PASSWORD GATEWAY (HOLLYWOOD BIOMETRIC VAULT)
# ==========================================
class CyberLoginGateway(ctk.CTk):
    def __init__(self, on_auth_success):
        super().__init__()
        self.on_auth_success = on_auth_success

        self.title("SPECTER // CRYPTOGRAPHIC ACCESS CONTROL GATEWAY")
        self.geometry("1180x760")
        self.minsize(920, 660)
        self.configure(fg_color="#010608")

        self.font_size = 14
        self.drops = []
        self.trail_lengths = []
        self.scan_angle = 0.0
        self.laser_pos = 0.0
        self.wave_phase = 0.0
        self.attempts = 0
        self.show_pass = False
        self.is_authenticating = False
        self.auth_unlocked = False

        self.setup_matrix_canvas()
        self.setup_ui()
        self.animate_matrix()
        self.animate_reticle()
        self.update_live_clock()

    def setup_matrix_canvas(self):
        self.bg_canvas = tk.Canvas(self, bg="#010608", highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.chars = "01アイウエオカキクケコサシスセソタチツテトナニヌネハヒフヘホマミムメモヤユヨラリルレロワヲンABCDEF0123456789#$&*+=-<>~"
        self.init_drops()
        self.bind("<Configure>", lambda e: self.init_drops())

    def init_drops(self):
        w = self.winfo_width()
        if w < 100:
            w = 1180
        columns = int(w / self.font_size)
        self.drops = [random.randint(-45, 0) for _ in range(columns)]
        self.trail_lengths = [random.randint(6, 14) for _ in range(columns)]

    def animate_matrix(self):
        if not self.winfo_exists():
            return
        w = self.winfo_width() or 1180
        h = self.winfo_height() or 760
        self.bg_canvas.delete("stream")

        # Subtle Tactical Grid Lines
        for gx in range(0, w, 64):
            self.bg_canvas.create_line(gx, 0, gx, h, fill="#031216", tag="stream")
        for gy in range(0, h, 64):
            self.bg_canvas.create_line(0, gy, w, gy, fill="#031216", tag="stream")

        for i in range(len(self.drops)):
            x = i * self.font_size
            head_y = self.drops[i] * self.font_size
            t_len = self.trail_lengths[i]

            for step in range(t_len):
                ty = head_y - (step * self.font_size)
                if 0 <= ty <= h:
                    if step == 0:
                        col = "#ccfbf1"
                    elif step < 3:
                        col = "#00ffcc"
                    elif step < 6:
                        col = "#0d9488"
                    else:
                        col = "#042f2e"
                    self.bg_canvas.create_text(
                        x, ty,
                        text=random.choice(self.chars),
                        fill=col,
                        font=("Consolas", 10, "bold" if step < 2 else "normal"),
                        tag="stream"
                    )

            if head_y - (t_len * self.font_size) > h and random.random() > 0.96:
                self.drops[i] = random.randint(-15, 0)
            self.drops[i] += 1

        self.after(45, self.animate_matrix)
    def setup_ui(self):
        # Main Outer Wrapper (Left Telemetry Wing + Center Vault + Right Telemetry Wing)
        self.vault_wrap = ctk.CTkFrame(self, fg_color="transparent")
        self.vault_wrap.place(relx=0.5, rely=0.5, anchor="center")

        # --- LEFT SIDE MINI-HUD: RSA-4096 KEY ENTROPY ---
        left_wing = ctk.CTkFrame(
            self.vault_wrap,
            width=195,
            height=460,
            fg_color="#030d10",
            corner_radius=12,
            border_width=1,
            border_color="#0d5c66"
        )
        left_wing.pack(side="left", padx=(0, 12))
        left_wing.pack_propagate(False)

        ctk.CTkLabel(left_wing, text="◈ RSA-4096 ENTROPY", font=("Consolas", 9, "bold"), text_color="#00ffcc").pack(pady=(12, 4))
        self.left_wave_canvas = tk.Canvas(left_wing, width=170, height=130, bg="#010608", highlightthickness=1, highlightbackground="#093840")
        self.left_wave_canvas.pack(padx=10, pady=4)

        ctk.CTkLabel(left_wing, text="◈ CLEARANCE MATRIX", font=("Consolas", 9, "bold"), text_color="#00ff88").pack(pady=(10, 4))
        self.left_telemetry_lbl = ctk.CTkLabel(
            left_wing,
            text="NODE: WAR-ROOM-01\nCIPHER: AES-256-GCM\nKERNEL: SPECTER v5.0\nFIREWALL: ACTIVE\nPROXY: TOR-HYBRID\nAUTH_MODE: BIOMETRIC",
            font=("Consolas", 9),
            text_color="#5eead4",
            justify="left"
        )
        self.left_telemetry_lbl.pack(padx=12, pady=4, anchor="w")

        # --- CENTER MAIN CRYPTOGRAPHIC VAULT CARD ---
        self.center_card = ctk.CTkFrame(
            self.vault_wrap,
            width=620,
            height=610,
            fg_color="#041114",
            corner_radius=16,
            border_width=2,
            border_color="#00ffcc"
        )
        self.center_card.pack(side="left")
        self.center_card.pack_propagate(False)

        # --- RIGHT SIDE MINI-HUD: LIVE HEX FIREWALL STREAM ---
        right_wing = ctk.CTkFrame(
            self.vault_wrap,
            width=195,
            height=460,
            fg_color="#030d10",
            corner_radius=12,
            border_width=1,
            border_color="#0d5c66"
        )
        right_wing.pack(side="left", padx=(12, 0))
        right_wing.pack_propagate(False)

        ctk.CTkLabel(right_wing, text="◈ LIVE PACKET SHIELD", font=("Consolas", 9, "bold"), text_color="#00ffcc").pack(pady=(12, 4))
        self.right_hex_canvas = tk.Canvas(right_wing, width=170, height=270, bg="#010608", highlightthickness=1, highlightbackground="#093840")
        self.right_hex_canvas.pack(padx=10, pady=4)

        ctk.CTkLabel(
            right_wing,
            text="INTRUSION: 0 DETECTED\nZERO-TRUST: ENFORCED",
            font=("Consolas", 9, "bold"),
            text_color="#00ff88",
            justify="center"
        ).pack(pady=(10, 6))
        # Inside Center Vault Card: Top Security Header
        top_bar = ctk.CTkFrame(self.center_card, height=38, fg_color="#010608", corner_radius=10)
        top_bar.pack(fill="x", padx=8, pady=(8, 4))
        ctk.CTkLabel(top_bar, text="⚡ SPECTER // CRYPTOGRAPHIC GATEWAY v5.0", font=("Consolas", 11, "bold"), text_color="#00ffcc").pack(side="left", padx=12)
        self.sec_badge = ctk.CTkLabel(top_bar, text="● LOCKED // CLEARANCE REQ", font=("Consolas", 9, "bold"), text_color="#ef4444")
        self.sec_badge.pack(side="right", padx=12)

        # Holographic Biometric Iris & Laser Reticle Canvas
        self.reticle_canvas = tk.Canvas(self.center_card, width=156, height=156, bg="#041114", highlightthickness=0)
        self.reticle_canvas.pack(pady=(4, 2))

        banner_box = ctk.CTkFrame(self.center_card, fg_color="#02090b", corner_radius=8, border_width=1, border_color="#0d4f58")
        banner_box.pack(padx=40, pady=(2, 6), fill="x")
        ctk.CTkLabel(
            banner_box,
            text="SPECTER OSINT CORE v5.0\nAUTONOMOUS THREAT INTELLIGENCE & WAR-ROOM SUITE",
            font=("Consolas", 11, "bold"),
            text_color="#00ffcc",
            justify="center"
        ).pack(pady=7)

        id_strip = ctk.CTkFrame(self.center_card, fg_color="transparent")
        id_strip.pack(pady=(2, 6))
        ctk.CTkLabel(
            id_strip,
            text="OPERATOR: WASIF  |  NODE: WAR-ROOM-01  |  ENCRYPTION: AES-256-GCM",
            font=("Consolas", 10, "bold"),
            text_color="#2dd4bf"
        ).pack()

        input_box = ctk.CTkFrame(self.center_card, fg_color="#02090b", corner_radius=10, border_width=1, border_color="#00ffcc")
        input_box.pack(padx=55, pady=6, fill="x")

        ctk.CTkLabel(input_box, text="🔑 KEY:", font=("Consolas", 12, "bold"), text_color="#00ffcc").pack(side="left", padx=(14, 8), pady=10)

        self.pass_entry = ctk.CTkEntry(
            input_box,
            show="●",
            font=("Consolas", 14, "bold"),
            height=36,
            fg_color="#010608",
            border_width=0,
            text_color="#00ffcc",
            placeholder_text="Enter Master Override Key..."
        )
        self.pass_entry.pack(side="left", fill="x", expand=True, padx=4, pady=8)
        self.pass_entry.focus()
        self.pass_entry.bind("<Return>", lambda e: self.verify_access())
        self.pass_entry.bind("<KeyRelease>", self._on_key_type)

        self.eye_btn = ctk.CTkButton(
            input_box,
            text="👁️",
            width=36,
            height=32,
            font=("Consolas", 12),
            fg_color="#072227",
            hover_color="#0d3b42",
            text_color="#00ffcc",
            command=self._toggle_password_visibility
        )
        self.eye_btn.pack(side="right", padx=(4, 10))

        self.progress_bar = ctk.CTkProgressBar(
            self.center_card,
            width=500,
            height=8,
            corner_radius=4,
            fg_color="#02090b",
            progress_color="#00ffcc"
        )
        self.progress_bar.pack(pady=(8, 6))
        self.progress_bar.set(0.0)

        self.auth_btn = ctk.CTkButton(
            self.center_card,
            text="[ ⚡ INITIATE CRYPTOGRAPHIC HANDSHAKE ]",
            font=("Consolas", 12, "bold"),
            fg_color="#00ffcc",
            hover_color="#0d9488",
            text_color="#02090b",
            width=500,
            height=42,
            corner_radius=8,
            command=self.verify_access
        )
        self.auth_btn.pack(pady=(8, 6))

        self.status_lbl = ctk.CTkLabel(
            self.center_card,
            text="STATUS: AWAITING OPERATOR OVERRIDE TOKEN...",
            font=("Consolas", 10, "bold"),
            text_color="#64748b"
        )
        self.status_lbl.pack(pady=(2, 4))

        footer = ctk.CTkFrame(self.center_card, height=30, fg_color="#010608", corner_radius=8)
        footer.pack(side="bottom", fill="x", padx=8, pady=8)
        self.clock_lbl = ctk.CTkLabel(footer, text="SYS_TIME: --:--:--", font=("Consolas", 9, "bold"), text_color="#2dd4bf")
        self.clock_lbl.pack(side="left", padx=12)
        self.attempt_lbl = ctk.CTkLabel(footer, text="FAILED ATTEMPTS: 0/5", font=("Consolas", 9, "bold"), text_color="#34d399")
        self.attempt_lbl.pack(side="right", padx=12)
    def animate_reticle(self):
        if not self.winfo_exists():
            return

        # 1. Center Holographic Biometric Iris & Laser Sweep Scanner
        c = self.reticle_canvas
        c.delete("all")
        cx, cy = 78, 78
        main_col = "#00ff88" if self.auth_unlocked else "#00ffcc"

        # Degree Ticks
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            x1 = cx + 66 * math.cos(rad)
            y1 = cy + 66 * math.sin(rad)
            x2 = cx + 72 * math.cos(rad)
            y2 = cy + 72 * math.sin(rad)
            c.create_line(x1, y1, x2, y2, fill="#0d4f58", width=1)

        # Rotating Dual Tactical Arcs
        c.create_arc(14, 14, 142, 142, start=self.scan_angle, extent=95, outline=main_col, width=2.4, style="arc")
        c.create_arc(14, 14, 142, 142, start=self.scan_angle + 180, extent=95, outline=main_col, width=2.4, style="arc")
        c.create_arc(26, 26, 130, 130, start=-self.scan_angle * 1.6, extent=115, outline="#eab308", width=1.8, style="arc")

        # Concentric Fingerprint / Iris Rings
        for r_iris in (38, 30, 22):
            c.create_oval(cx - r_iris, cy - r_iris, cx + r_iris, cy + r_iris, outline="#0f766e", width=1.2)

        # Sweeping Horizontal Biometric Laser Line
        sweep_y = cy + math.sin(self.laser_pos) * 38
        c.create_line(cx - 42, sweep_y, cx + 42, sweep_y, fill="#00ff88", width=2)

        # Center Lock Core
        c.create_oval(cx - 14, cy - 14, cx + 14, cy + 14, fill="#02090b", outline=main_col, width=1.5)
        icon_txt = "🔓" if self.auth_unlocked else "🔒"
        c.create_text(cx, cy, text=icon_txt, fill=main_col, font=("Consolas", 13, "bold"))

        # 2. Left Wing RSA-4096 Oscilloscope Wave
        lw = self.left_wave_canvas
        lw.delete("all")
        pts = []
        for x in range(0, 170, 5):
            y = 65 + math.sin(x * 0.08 + self.wave_phase) * 32 + math.cos(x * 0.18 - self.wave_phase) * 12
            pts.extend([x, y])
        if len(pts) >= 4:
            lw.create_line(pts, fill="#00ffcc", width=1.6, smooth=True)

        # 3. Right Wing Live Hex Packet Bars
        rh = self.right_hex_canvas
        rh.delete("all")
        for row in range(12):
            y_pos = 14 + row * 21
            hex_val = f"0x{random.randint(0x1000, 0xFFFF):04X} : {random.randint(10, 99)}"
            col = "#00ff88" if row % 4 == 0 else "#2dd4bf"
            rh.create_text(12, y_pos, text=hex_val, anchor="w", fill=col, font=("Consolas", 8, "bold"))
            bar_len = int(abs(math.sin(self.wave_phase + row * 0.5)) * 42) + 8
            rh.create_rectangle(116, y_pos - 4, 116 + bar_len, y_pos + 4, fill=col, outline="")

        self.scan_angle = (self.scan_angle + 3.0) % 360
        self.laser_pos += 0.12
        self.wave_phase += 0.25
        self.after(45, self.animate_reticle)

    def update_live_clock(self):
        if not self.winfo_exists():
            return
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.clock_lbl.configure(text=f"SYS_TIME: {now_str}")
        self.after(1000, self.update_live_clock)

    def _toggle_password_visibility(self):
        self.show_pass = not self.show_pass
        self.pass_entry.configure(show="" if self.show_pass else "●")

    def _on_key_type(self, event=None):
        if self.is_authenticating:
            return
        val = self.pass_entry.get()
        ratio = min(1.0, len(val) / 8.0)
        self.progress_bar.set(ratio)
        if len(val) > 0:
            self.status_lbl.configure(text=f"STATUS: KEY BUFFER LOADED ({len(val)} BYTES) // READY", text_color="#00ffcc")
        else:
            self.status_lbl.configure(text="STATUS: AWAITING OPERATOR OVERRIDE TOKEN...", text_color="#64748b")

    def verify_access(self):
        if self.is_authenticating:
            return
        entered = self.pass_entry.get().strip().lower()
        valid_keys = ("wasif", "admin", "specter", "1234", "root")

        if entered in valid_keys:
            self.is_authenticating = True
            self.auth_unlocked = True
            self.sec_badge.configure(text="● UNLOCKED // ACCESS GRANTED", text_color="#00ff88")
            self.center_card.configure(border_color="#00ff88")
            self.status_lbl.configure(text="STATUS: CRYPTOGRAPHIC HANDSHAKE VERIFIED! LAUNCHING...", text_color="#00ff88")
            self.progress_bar.configure(progress_color="#00ff88")
            self.progress_bar.set(1.0)
            CyberAudioEngine.play_target_locked()
            CyberAudioEngine.speak_tactical("Access granted. Welcome Commander Wasif. Initializing Specter War Room Suite.")
            self.after(950, self._complete_login)
        else:
            self.attempts += 1
            self.attempt_lbl.configure(text=f"FAILED ATTEMPTS: {self.attempts}/5", text_color="#ef4444")
            self.sec_badge.configure(text="● INTRUSION ALERT // INVALID KEY", text_color="#ef4444")
            self.status_lbl.configure(text="ACCESS DENIED: INVALID CRYPTOGRAPHIC OVERRIDE KEY!", text_color="#ef4444")
            self.pass_entry.delete(0, "end")
            self.progress_bar.set(0.0)
            CyberAudioEngine.play_target_blip()

    def _complete_login(self):
        self.destroy()
        self.on_auth_success()


# ==========================================
# 3. MASTER CONTROLLER (SINGLE-WINDOW SWITCHING)
# ==========================================
class SpecterMasterSuite(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SPECTER // ENTERPRISE RECON, JS X-RAY & AIRSPACE DEFENSE SUITE v5.0")
        self.geometry("1280x820")
        self.minsize(1050, 720)
        self.configure(fg_color="#02090b")

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.dashboard_page = MainDashboardPage(
            self.container,
            on_trigger_scan=self.activate_radar_sweep,
            on_open_topology=self.activate_topology_page,
            on_open_brief=self.activate_brief_page,
            on_open_watchlist=self.activate_watchlist_page,
            on_open_copilot=self.activate_copilot_page,
            on_open_lab=self.activate_forensics_lab,
            on_open_hunter=self.activate_threat_hunter,
            on_open_airspace=self.activate_airspace_sentinel if HAS_AIRSPACE else None
        )
        self.radar_page = FullscreenRadarPage(
            self.container,
            on_complete_callback=self.activate_intel_cascade
        )
        self.cascade_page = IntelCascadePage(
            self.container,
            on_topology_callback=self.activate_topology_page,
            on_dashboard_callback=self.return_to_dashboard,
            on_surface_hunter_callback=self.activate_auto_surface_hunter
        )
        self.hunter_page = ThreatHunterPage(
            self.container,
            on_dashboard_callback=self.return_to_dashboard,
            on_next_topology_callback=self.activate_topology_page
        )
        self.topology_page = NetworkTopologyPage(
            self.container,
            on_next_copilot_callback=self.activate_copilot_page,
            on_dashboard_callback=self.return_to_dashboard
        )
        self.copilot_page = ShadowAICopilotPage(
            self.container,
            on_next_brief_callback=self.activate_brief_page,
            on_dashboard_callback=self.return_to_dashboard
        )
        self.brief_page = AIThreatBriefPage(
            self.container,
            on_dashboard_callback=self.return_to_dashboard
        )
        self.watchlist_page = WatchlistMonitorPage(
            self.container,
            on_dashboard_callback=self.return_to_dashboard_plain,
            on_trigger_scan_callback=self.activate_radar_sweep
        )
        self.forensics_page = CyberForensicsLabPage(
            self.container,
            on_dashboard_callback=self.return_to_dashboard_plain
        )

        pages = [
            self.dashboard_page,
            self.radar_page,
            self.cascade_page,
            self.hunter_page,
            self.topology_page,
            self.copilot_page,
            self.brief_page,
            self.watchlist_page,
            self.forensics_page
        ]

        if HAS_AIRSPACE:
            self.airspace_page = AirspaceSentinelPage(
                self.container,
                on_dashboard_callback=self.return_to_dashboard_plain
            )
            pages.append(self.airspace_page)

        for page in pages:
            page.place(x=0, y=0, relwidth=1, relheight=1)

        self.dashboard_page.tkraise()

    def activate_radar_sweep(self, target, active_mode):
        self.radar_page.tkraise()
        self.radar_page.start_mission(target, active_mode)

    def activate_intel_cascade(self, mission_data):
        self.cascade_page.tkraise()
        self.cascade_page.start_cascade(mission_data)

    def activate_auto_surface_hunter(self, mission_data):
        self.hunter_page.tkraise()
        self.hunter_page.start_auto_mission(mission_data)

    def activate_topology_page(self, mission_data):
        self.topology_page.tkraise()
        self.topology_page.load_topology(mission_data)

    def activate_copilot_page(self, mission_data):
        self.copilot_page.tkraise()
        self.copilot_page.load_mission(mission_data)

    def activate_brief_page(self, mission_data):
        self.brief_page.tkraise()
        self.brief_page.load_briefing(mission_data)

    def activate_watchlist_page(self):
        self.watchlist_page.tkraise()
        self.watchlist_page.refresh_view()

    def activate_forensics_lab(self):
        self.forensics_page.tkraise()

    def activate_threat_hunter(self):
        self.hunter_page.tkraise()
        self.hunter_page.activate_view()

    def activate_airspace_sentinel(self):
        if HAS_AIRSPACE:
            self.airspace_page.tkraise()
            self.airspace_page.activate_view()

    def return_to_dashboard(self, mission_data):
        self.dashboard_page.tkraise()
        if mission_data:
            self.dashboard_page.populate_results_from_radar(mission_data)

    def return_to_dashboard_plain(self):
        self.dashboard_page.tkraise()


def launch_application():
    app = SpecterMasterSuite()
    app.mainloop()


if __name__ == "__main__":
    launch_cyber_gateway(launch_application)
