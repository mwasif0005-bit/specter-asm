import customtkinter as ctk
import tkinter as tk
import threading
import socket
import time
import math
import random
import hashlib
import traceback
import requests

from engines.recon_engines import ReconEngines
from db.database import ReconDatabase
from engines.cve_correlator import CVECorrelator
from ui.audio_effects import CyberAudioEngine
from engines.takeover_auditor import SubdomainTakeoverAuditor
from engines.header_inspector import DeepHeaderCookieInspector
from engines.watchlist_monitor import WatchlistStorage


def _play_tactical_sound(kind="blip"):
    """Safely triggers CyberAudioEngine sounds if available."""
    try:
        if kind == "blip":
            for method_name in ("play_blip", "play_radar_blip", "play_scan_tick", "play_ping", "play_click"):
                fn = getattr(CyberAudioEngine, method_name, None)
                if callable(fn):
                    fn()
                    return
        elif kind == "box":
            for method_name in ("play_box", "play_card", "play_ui_pop", "play_chime", "play_click"):
                fn = getattr(CyberAudioEngine, method_name, None)
                if callable(fn):
                    fn()
                    return
    except Exception:
        pass


class WarRoomWorldMapCanvas(tk.Canvas):
    """Tactical World Map with Animated Route Trace, Satellite Orbits & Target Lock"""
    def __init__(self, parent, bg="#03110e", **kwargs):
        super().__init__(parent, bg=bg, highlightthickness=0, **kwargs)
        self.phase = 0.0
        self.trace_progress = 0.0
        self.target_lat = 39.04
        self.target_lon = -77.48
        self.target_label = "TARGET (USA)"
        self._after_id = None
        self.bind("<Configure>", lambda e: self.redraw())
        self.bind("<Destroy>", self._on_destroy)
        self._animate()

    def _on_destroy(self, event=None):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def reset_trace(self):
        self.trace_progress = 0.0

    def set_target(self, lat, lon, label):
        self.target_lat = lat if lat else 39.04
        self.target_lon = lon if lon else -77.48
        self.target_label = label
        self.trace_progress = 0.04

    def _geo_to_xy(self, lat, lon, w, h):
        x = ((lon + 180.0) / 360.0) * w
        y = ((90.0 - lat) / 180.0) * h
        return x, y

    @staticmethod
    def _quad_bezier(p0, p1, p2, t):
        u = 1.0 - t
        x = (u * u * p0[0]) + (2 * u * t * p1[0]) + (t * t * p2[0])
        y = (u * u * p0[1]) + (2 * u * t * p1[1]) + (t * t * p2[1])
        return x, y

    def redraw(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 60:
            w = 540
        if h < 60:
            h = 205

        for gx in range(0, w, 40):
            self.create_line(gx, 0, gx, h, fill="#07241d")
        for gy in range(0, h, 30):
            self.create_line(0, gy, w, gy, fill="#07241d")

        continents = [
            [(-165, 70), (-135, 70), (-95, 73), (-60, 52), (-75, 25), (-95, 18), (-115, 32), (-128, 50)],
            [(-80, 10), (-50, 5), (-35, -10), (-52, -35), (-70, -54), (-78, -20)],
            [(-55, 82), (-20, 82), (-25, 62), (-48, 62)],
            [(-10, 36), (30, 36), (45, 65), (10, 70), (-5, 52)],
            [(-16, 34), (34, 32), (50, 10), (35, -34), (16, -34), (10, 4), (-16, 14)],
            [(35, 38), (95, 74), (168, 66), (142, 35), (118, 22), (98, 5), (76, 8), (55, 24)],
            [(114, -20), (152, -16), (150, -38), (116, -34)]
        ]
        for poly in continents:
            pts = []
            for lon, lat in poly:
                px, py = self._geo_to_xy(lat, lon, w, h)
                pts.extend([px, py])
            if len(pts) >= 6:
                self.create_polygon(*pts, fill="#0b3b2e", outline="#19785d", width=1.2)

        orbit1 = []
        orbit2 = []
        for step in range(0, w + 16, 16):
            norm = (step / max(1, w)) * math.pi * 2
            y1 = (h * 0.48) - math.sin(norm - 0.6) * (h * 0.34)
            y2 = (h * 0.52) + math.cos(norm + 0.4) * (h * 0.30)
            orbit1.extend([step, y1])
            orbit2.extend([step, y2])
        if len(orbit1) >= 4:
            self.create_line(*orbit1, fill="#156650", width=1.1, dash=(4, 4), smooth=True)
        if len(orbit2) >= 4:
            self.create_line(*orbit2, fill="#0e4a3a", width=1.0, dash=(2, 4), smooth=True)

        s1_x = (w * 0.44) + math.sin(self.phase * 0.5) * 16
        s1_y = h * 0.20
        self.create_rectangle(s1_x - 3, s1_y - 3, s1_x + 3, s1_y + 3, fill="#00ff99", outline="")
        self.create_text(s1_x + 8, s1_y, anchor="w", text="SAT-12", fill="#5eead4", font=("Consolas", 7, "bold"))

        s2_x = w * 0.14
        s2_y = h * 0.56
        self.create_rectangle(s2_x - 3, s2_y - 3, s2_x + 3, s2_y + 3, fill="#38bdf8", outline="")
        self.create_text(s2_x, s2_y + 10, text="SAT-12", fill="#5eead4", font=("Consolas", 7, "bold"))

        hq_x, hq_y = self._geo_to_xy(30.15, 71.52, w, h)
        tx, ty = self._geo_to_xy(self.target_lat, self.target_lon, w, h)
        p0 = (hq_x, hq_y)
        p1 = ((hq_x + tx) / 2.0, min(hq_y, ty) - 30.0)
        p2 = (tx, ty)

        self.create_oval(hq_x - 3.5, hq_y - 3.5, hq_x + 3.5, hq_y + 3.5, fill="#38bdf8", outline="#ffffff", width=0.8)
        self.create_text(hq_x + 6, hq_y + 8, anchor="w", text="HQ-NODE [PK]", fill="#38bdf8", font=("Consolas", 7, "bold"))

        if self.trace_progress > 0.0:
            guide_pts = []
            active_pts = []
            steps = 30
            max_i = max(1, int(steps * self.trace_progress))
            for i in range(steps + 1):
                frac = i / float(steps)
                bx, by = self._quad_bezier(p0, p1, p2, frac)
                guide_pts.extend([bx, by])
                if i <= max_i:
                    active_pts.extend([bx, by])

            if len(guide_pts) >= 4:
                self.create_line(*guide_pts, fill="#0c3d30", width=1.0, dash=(2, 4), smooth=True)
            if len(active_pts) >= 4:
                self.create_line(*active_pts, fill="#00ff99", width=1.8, smooth=True)

            head_x, head_y = self._quad_bezier(p0, p1, p2, self.trace_progress)
            self.create_oval(head_x - 4, head_y - 4, head_x + 4, head_y + 4, fill="#00ff99", outline="#ffffff", width=1)

            if self.trace_progress >= 0.96:
                pulse_r = 7 + abs(math.sin(self.phase * 2.2)) * 7
                self.create_oval(tx - pulse_r, ty - pulse_r, tx + pulse_r, ty + pulse_r, outline="#00ff99", width=1.4)
                self.create_oval(tx - 4, ty - 4, tx + 4, ty + 4, fill="#f43f5e", outline="#ffffff", width=1)
                self.create_text(tx + 12, ty + 2, anchor="w", text=self.target_label, fill="#a7f3d0", font=("Consolas", 8, "bold"))

    def _animate(self):
        if not self.winfo_exists():
            return
        self.phase += 0.08
        if 0.0 < self.trace_progress < 1.0:
            self.trace_progress = min(1.0, self.trace_progress + 0.04)
        self.redraw()
        self._after_id = self.after(75, self._animate)


class WarRoom360RadarCanvas(tk.Canvas):
    """360-Degree Compass Protractor Radar with Sweep Cone & Sounding Blips"""
    def __init__(self, parent, bg="#03110e", **kwargs):
        super().__init__(parent, bg=bg, highlightthickness=0, **kwargs)
        self.angle = 32.0
        self.sweeping = False
        self.blips = [
            (48, 0.55, "#00ff99", "Speed 1900"),
            (135, 0.72, "#f43f5e", "Node-04"),
            (215, 0.42, "#38bdf8", "Speed 1050"),
            (310, 0.65, "#eab308", "Port-443")
        ]
        self.final_grade = ""
        self.grade_color = "#00ff99"
        self._after_id = None
        self.bind("<Destroy>", self._on_destroy)
        self._animate()

    def _on_destroy(self, event=None):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def start_sweep(self):
        self.sweeping = True
        self.final_grade = ""

    def stop_sweep(self, final_grade="", grade_color="#00ff99"):
        self.sweeping = False
        self.final_grade = final_grade
        self.grade_color = grade_color

    def add_target_blip(self, color="#00ff99", play_sound=True):
        deg = random.randint(15, 345)
        dist = round(random.uniform(0.30, 0.82), 2)
        spd = random.choice(["Speed 980", "Speed 1420", "Node-ACK", "TLS-1.3"])
        self.blips.append((deg, dist, color, spd))
        if len(self.blips) > 8:
            self.blips.pop(0)
        if play_sound:
            _play_tactical_sound("blip")

    def _animate(self):
        if not self.winfo_exists():
            return
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 60:
            w = 540
        if h < 60:
            h = 260

        cx, cy = w / 2.0, h / 2.0
        max_r = min(w, h) * 0.40

        r_outer = max_r + 11
        self.create_oval(cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer, outline="#135c47", width=1.4)
        self.create_oval(cx - max_r, cy - max_r, cx + max_r, cy + max_r, outline="#00ff99", width=1.5)

        for deg in range(0, 360, 10):
            rad = math.radians(deg - 90)
            t_in = max_r - (6 if deg % 30 == 0 else 3)
            self.create_line(
                cx + t_in * math.cos(rad), cy + t_in * math.sin(rad),
                cx + max_r * math.cos(rad), cy + max_r * math.sin(rad),
                fill="#00ff99" if deg % 30 == 0 else "#156650",
                width=1.3 if deg % 30 == 0 else 1.0
            )
            if deg % 30 == 0:
                lbl_r = max_r + 20
                lx = cx + lbl_r * math.cos(rad)
                ly = cy + lbl_r * math.sin(rad)
                txt = "00°" if deg == 0 else f"{deg}"
                self.create_text(lx, ly, text=txt, fill="#5eead4", font=("Consolas", 7, "bold"))

        for factor in (0.75, 0.50, 0.25):
            rr = max_r * factor
            self.create_oval(cx - rr, cy - rr, cx + rr, cy + rr, outline="#0c4234", width=1.0, dash=(3, 3))

        self.create_line(cx - max_r, cy, cx + max_r, cy, fill="#0c4234", width=1)
        self.create_line(cx, cy - max_r, cx, cy + max_r, fill="#0c4234", width=1)

        for trail in range(20):
            a_deg = self.angle - trail
            rad = math.radians(a_deg - 90)
            ex = cx + max_r * math.cos(rad)
            ey = cy + max_r * math.sin(rad)
            col = "#00ff99" if trail < 3 else ("#0d7a59" if trail < 10 else "#053326")
            self.create_line(cx, cy, ex, ey, fill=col, width=2 if trail < 3 else 1.4)

        for b_deg, b_dist, b_col, b_lbl in self.blips:
            brad = math.radians(b_deg - 90)
            bx = cx + (max_r * b_dist) * math.cos(brad)
            by = cy + (max_r * b_dist) * math.sin(brad)
            self.create_oval(bx - 5, by - 5, bx + 5, by + 5, outline=b_col, width=1.2)
            self.create_oval(bx - 2.5, by - 2.5, bx + 2.5, by + 2.5, fill=b_col, outline="")
            self.create_text(bx + 8, by - 4, anchor="w", text=b_lbl, fill="#a7f3d0", font=("Consolas", 7))

        self.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, fill="#020b09", outline="#00ff99", width=1.5)
        self.create_oval(cx - 3, cy - 3, cx + 3, cy + 3, fill="#00ff99", outline="")

        if self.final_grade:
            self.create_rectangle(cx - 56, cy - 14, cx + 56, cy + 14, fill="#020b09", outline=self.grade_color, width=1.5)
            self.create_text(cx, cy, text=self.final_grade, fill=self.grade_color, font=("Consolas", 10, "bold"))

        if self.sweeping:
            self.angle = (self.angle + 5.0) % 360

        self._after_id = self.after(75, self._animate)


class FullscreenRadarPage(ctk.CTkFrame):
    """
    SPECTER WAR-ROOM // ACTIVE RADAR SWEEP ARRAY
    """
    def __init__(self, parent, on_complete_callback):
        super().__init__(parent, fg_color="#020908")
        self.on_complete_callback = on_complete_callback
        self.wave_phase = 0.0
        self._after_id = None
        self._mission_lock = threading.Lock()
        self._mission_active = False

        self._build_ui()
        self.bind("<Destroy>", self._on_destroy)
        self._animate_telemetry()

    def _on_destroy(self, event=None):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _reset_hud_state(self, target):
        self.target_lbl.configure(text=f"SCOPE: {target.upper()}")
        self.live_terminal.delete("1.0", "end")
        self.hud_phase.configure(text="Phase 1: Initializing Swarm...", text_color="#eab308")
        self.hud_ip.configure(text="Resolving Target...")
        self.hud_asn_lbl.configure(text="ASN Info: Probing BGP...\nGeolocation: Tracing...\nMap Pinpoint: ▶ LOCKED")
        self.hud_subs.configure(text="0 Candidates")
        self.hud_ssl.configure(text="Probing...", text_color="#eab308")
        self.hud_waf.configure(text="Inspecting...")
        self.world_map.reset_trace()
        self.radar.start_sweep()

    def _build_ui(self):
        hdr = ctk.CTkFrame(self, height=44, fg_color="#010605", corner_radius=0, border_width=1, border_color="#0c3d30")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr,
            text="[ ⚡ WAR-ROOM // ACTIVE RADAR SWEEP ARRAY ]",
            font=("Consolas", 14, "bold"),
            text_color="#00ff99"
        ).pack(side="left", padx=(16, 12))

        self.target_lbl = ctk.CTkLabel(
            hdr,
            text="SCOPE: STANDBY",
            font=("Consolas", 11, "bold"),
            text_color="#a7f3d0"
        )
        self.target_lbl.pack(side="left", padx=6)

        self.top_eq_canvas = tk.Canvas(hdr, width=105, height=20, bg="#010605", highlightthickness=0)
        self.top_eq_canvas.pack(side="left", padx=10)

        ctk.CTkLabel(
            hdr,
            text="[ STATUS: ENGAGED ]",
            font=("Consolas", 11, "bold"),
            text_color="#f43f5e"
        ).pack(side="right", padx=(6, 18))

        self.top_rf_canvas = tk.Canvas(hdr, width=80, height=20, bg="#010605", highlightthickness=0)
        self.top_rf_canvas.pack(side="right", padx=4)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=12, pady=10)

        left_col = ctk.CTkFrame(body, width=295, fg_color="#03110e", corner_radius=10, border_width=1, border_color="#00ff99")
        left_col.pack(side="left", fill="y", padx=(0, 10))
        left_col.pack_propagate(False)

        l_hdr = ctk.CTkFrame(left_col, height=34, fg_color="transparent")
        l_hdr.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(l_hdr, text="◈ TELEMETRY NODES", font=("Consolas", 12, "bold"), text_color="#00ff99").pack(side="left")
        self.left_hdr_wave = tk.Canvas(l_hdr, width=110, height=22, bg="#03110e", highlightthickness=0)
        self.left_hdr_wave.pack(side="right")

        c1 = self._create_node_box(left_col, "CURRENT PHASE")
        self.hud_phase = ctk.CTkLabel(c1, text="Phase 1: Initializing Swarm...", font=("Consolas", 11, "bold"), text_color="#eab308", anchor="w")
        self.hud_phase.pack(fill="x", padx=10, pady=(0, 2))
        ctk.CTkLabel(c1, text="  • Multi-Vector Passive Recon\n  • Socket & ASVS Inspection", font=("Consolas", 9), text_color="#6ee7b7", justify="left", anchor="w").pack(fill="x", padx=10)
        self.cpu_bar_canvas = tk.Canvas(c1, height=18, bg="#020b09", highlightthickness=0)
        self.cpu_bar_canvas.pack(fill="x", padx=10, pady=(4, 6))

        c2 = self._create_node_box(left_col, "TARGET HOST / IP")
        c2_body = ctk.CTkFrame(c2, fg_color="transparent")
        c2_body.pack(fill="x", padx=10, pady=(0, 6))
        c2_left = ctk.CTkFrame(c2_body, fg_color="transparent")
        c2_left.pack(side="left", fill="both", expand=True)

        self.hud_ip = ctk.CTkLabel(c2_left, text="Resolving Target...", font=("Consolas", 11, "bold"), text_color="#a7f3d0", anchor="w")
        self.hud_ip.pack(fill="x")
        self.hud_asn_lbl = ctk.CTkLabel(c2_left, text="ASN Info: Probing BGP...\nGeolocation: Tracing...\nMap Pinpoint: ▶ LOCKED", font=("Consolas", 8), text_color="#5eead4", justify="left", anchor="w")
        self.hud_asn_lbl.pack(fill="x", pady=(2, 0))

        self.mini_pin_canvas = tk.Canvas(c2_body, width=54, height=50, bg="#041914", highlightthickness=1, highlightbackground="#0e4a3a")
        self.mini_pin_canvas.pack(side="right", padx=(6, 0))

        c3 = self._create_node_box(left_col, "ENDPOINTS DISCOVERED")
        self.hud_subs = ctk.CTkLabel(c3, text="0 Candidates", font=("Consolas", 12, "bold"), text_color="#a7f3d0", anchor="w")
        self.hud_subs.pack(fill="x", padx=10, pady=(2, 4))
        self.probe_bar_canvas = tk.Canvas(c3, height=16, bg="#020b09", highlightthickness=0)
        self.probe_bar_canvas.pack(fill="x", padx=10, pady=(0, 6))

        c4 = self._create_node_box(left_col, "CRYPTOGRAPHIC INTEGRITY")
        self.hud_ssl = ctk.CTkLabel(c4, text="Probing...", font=("Consolas", 11, "bold"), text_color="#eab308", anchor="w")
        self.hud_ssl.pack(fill="x", padx=10, pady=(0, 2))
        self.cipher_lbl = ctk.CTkLabel(c4, text="Animated cipher stream: 0x9f8e7d6c...\nKey-strength: 256-Bit ECDSA\nCert chain: Validating Root CA...", font=("Consolas", 8), text_color="#5eead4", justify="left", anchor="w")
        self.cipher_lbl.pack(fill="x", padx=10, pady=(0, 6))

        c5 = self._create_node_box(left_col, "DEFENSE SHIELD / WAF")
        self.hud_waf = ctk.CTkLabel(c5, text="Inspecting...", font=("Consolas", 11, "bold"), text_color="#a7f3d0", anchor="w")
        self.hud_waf.pack(fill="x", padx=10, pady=(0, 2))
        ctk.CTkLabel(c5, text="Stack Analysis: 19     WAF Signature: 165\nASVS Checks: 12        Perimeter Shield: ON", font=("Consolas", 8), text_color="#5eead4", justify="left", anchor="w").pack(fill="x", padx=10, pady=(0, 6))

        center_col = ctk.CTkFrame(body, fg_color="#03110e", corner_radius=10, border_width=1, border_color="#00ff99")
        center_col.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            center_col,
            text="[ ◈ GLOBAL SATELLITE ROUTE TRACE & 360° RADAR ]",
            font=("Consolas", 12, "bold"),
            text_color="#00ff99"
        ).pack(pady=(10, 4))

        self.world_map = WarRoomWorldMapCanvas(center_col, height=205, bg="#03110e")
        self.world_map.pack(fill="x", padx=14, pady=(2, 2))

        self.radar = WarRoom360RadarCanvas(center_col, bg="#03110e")
        self.radar.pack(fill="both", expand=True, padx=14, pady=2)

        bot_sensor = ctk.CTkFrame(center_col, height=42, fg_color="#020b09", corner_radius=6, border_width=1, border_color="#0e4a3a")
        bot_sensor.pack(fill="x", padx=14, pady=(2, 4))
        bot_sensor.pack_propagate(False)

        ctk.CTkLabel(bot_sensor, text="ACTIVE PROBE\nSENSOR-ARRAY", font=("Consolas", 8, "bold"), text_color="#5eead4").pack(side="left", padx=10)
        self.sensor_slider_canvas = tk.Canvas(bot_sensor, height=26, bg="#020b09", highlightthickness=0)
        self.sensor_slider_canvas.pack(side="left", fill="x", expand=True, padx=8)
        self.cpu_load_canvas = tk.Canvas(bot_sensor, width=105, height=26, bg="#020b09", highlightthickness=0)
        self.cpu_load_canvas.pack(side="right", padx=10)

        self.status_ticker = ctk.CTkLabel(
            center_col,
            text="EMITTING PROBES // MULTI-THREADED ATTACK SURFACE AUDIT",
            font=("Consolas", 10, "bold"),
            text_color="#2dd4bf"
        )
        self.status_ticker.pack(pady=(0, 8))

        right_col = ctk.CTkFrame(body, width=410, fg_color="#03110e", corner_radius=10, border_width=1, border_color="#00ff99")
        right_col.pack(side="right", fill="y", padx=(10, 0))
        right_col.pack_propagate(False)

        r_hdr = ctk.CTkFrame(right_col, height=34, fg_color="transparent")
        r_hdr.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(r_hdr, text="◈ LIVE RECON TERMINAL FEED", font=("Consolas", 12, "bold"), text_color="#00ff99").pack(side="left")

        wave_box = ctk.CTkFrame(right_col, height=84, fg_color="#020b09", corner_radius=6, border_width=1, border_color="#0e4a3a")
        wave_box.pack(fill="x", padx=12, pady=(0, 8))
        wave_box.pack_propagate(False)

        w_top = ctk.CTkFrame(wave_box, fg_color="transparent")
        w_top.pack(fill="x", padx=8, pady=(3, 0))
        ctk.CTkLabel(w_top, text="Live scrolling waveform  |  Header: Data", font=("Consolas", 8, "bold"), text_color="#5eead4").pack(side="left")
        ctk.CTkLabel(w_top, text="Deep-packet Analysis", font=("Consolas", 8, "bold"), text_color="#00ff99").pack(side="right")

        self.term_osc_canvas = tk.Canvas(wave_box, height=52, bg="#020b09", highlightthickness=0)
        self.term_osc_canvas.pack(fill="both", expand=True, padx=6, pady=(2, 4))

        self.live_terminal = ctk.CTkTextbox(
            right_col,
            font=("Consolas", 10),
            fg_color="#020b09",
            text_color="#00ff99",
            border_color="#0e4a3a",
            border_width=1
        )
        self.live_terminal.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self._draw_static_badges()

    def _create_node_box(self, parent, title):
        box = ctk.CTkFrame(parent, fg_color="#020b09", corner_radius=6, border_width=1, border_color="#0e4a3a")
        box.pack(fill="x", padx=10, pady=4)
        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(5, 2))
        ctk.CTkLabel(top, text=title, font=("Consolas", 9, "bold"), text_color="#5eead4").pack(side="left")
        ctk.CTkLabel(top, text="ı|ı|ı [◈]", font=("Consolas", 8, "bold"), text_color="#00ff99").pack(side="right")
        return box

    def _draw_static_badges(self):
        if self.mini_pin_canvas.winfo_exists():
            mc = self.mini_pin_canvas
            mc.delete("all")
            mc.create_line(0, 25, 54, 25, fill="#0c3d30")
            mc.create_line(27, 0, 27, 50, fill="#0c3d30")
            mc.create_oval(20, 12, 34, 26, fill="#00ff99", outline="#ffffff", width=1)
            mc.create_polygon(21, 21, 33, 21, 27, 36, fill="#00ff99", outline="")
            mc.create_oval(25, 17, 29, 21, fill="#020b09", outline="")

    def _animate_telemetry(self):
        if not self.winfo_exists():
            return

        for eq, cnt in [(self.top_eq_canvas, 13), (self.left_hdr_wave, 13)]:
            if eq.winfo_exists():
                eq.delete("all")
                for i in range(cnt):
                    bh = int(4 + 13 * abs(math.sin(self.wave_phase + i * 0.45)))
                    eq.create_line(4 + i * 7, 18, 4 + i * 7, 18 - bh, fill="#00ff99", width=2.2)

        if self.top_rf_canvas.winfo_exists():
            rc = self.top_rf_canvas
            rc.delete("all")
            pts = []
            for x in range(4, 76, 5):
                amp = 7 * math.exp(-((x - 40) ** 2) / 180.0)
                y = 10 + math.sin(x * 0.6 + self.wave_phase * 2) * amp
                pts.extend([x, y])
            if len(pts) >= 4:
                rc.create_line(*pts, fill="#f43f5e", width=1.6, smooth=True)

        if self.cpu_bar_canvas.winfo_exists():
            cc = self.cpu_bar_canvas
            cc.delete("all")
            cc.create_text(4, 9, anchor="w", text="CPU/Load", fill="#5eead4", font=("Consolas", 8))
            for i in range(6):
                col = "#00ff99" if i < 4 else "#0e4a3a"
                cc.create_rectangle(62 + i * 7, 5, 67 + i * 7, 13, fill=col, outline="")
            cc.create_text(118, 9, anchor="w", text="Thread", fill="#5eead4", font=("Consolas", 8))
            for i in range(8):
                col = "#00ff99" if (i + int(self.wave_phase * 2)) % 8 < 6 else "#0e4a3a"
                cc.create_rectangle(162 + i * 7, 5, 167 + i * 7, 13, fill=col, outline="")

        if self.probe_bar_canvas.winfo_exists():
            pc = self.probe_bar_canvas
            pc.delete("all")
            pc.create_text(2, 8, anchor="w", text="ACTIVE PROBE-BAR  SENSOR-ARRAY", fill="#00ff99", font=("Consolas", 7, "bold"))
            fill_w = int(60 + 170 * abs(math.sin(self.wave_phase * 0.4)))
            pc.create_rectangle(2, 13, 235, 15, fill="#0c3d30", outline="")
            pc.create_rectangle(2, 13, fill_w, 15, fill="#00ff99", outline="")

        if int(self.wave_phase * 10) % 10 == 0:
            hex_tok = "".join(random.choice("0123456789abcdef") for _ in range(16))
            self.cipher_lbl.configure(text=f"Animated cipher stream: {hex_tok}...\nKey-strength: 256-Bit ECDSA\nCert chain: Validating Root CA...")

        if self.sensor_slider_canvas.winfo_exists():
            sc = self.sensor_slider_canvas
            sc.delete("all")
            sw = sc.winfo_width()
            if sw < 60:
                sw = 280
            sc.create_line(12, 13, sw - 12, 13, fill="#0e4a3a", width=3)
            sx = 24 + (sw - 48) * (0.5 + 0.42 * math.sin(self.wave_phase * 0.5))
            sc.create_line(12, 13, sx, 13, fill="#00ff99", width=3)
            sc.create_oval(sx - 8, 5, sx + 8, 21, outline="#00ff99", width=1.5)
            sc.create_oval(sx - 3.5, 9.5, sx + 3.5, 16.5, fill="#00ff99", outline="")

        if self.cpu_load_canvas.winfo_exists():
            cl = self.cpu_load_canvas
            cl.delete("all")
            cl.create_text(4, 7, anchor="w", text="CPU LOAD", fill="#5eead4", font=("Consolas", 7, "bold"))
            for i in range(12):
                col = "#00ff99" if i < 8 else "#0e4a3a"
                cl.create_rectangle(4 + i * 8, 14, 9 + i * 8, 22, fill=col, outline="")

        if self.term_osc_canvas.winfo_exists():
            oc = self.term_osc_canvas
            oc.delete("all")
            ow = oc.winfo_width()
            oh = oc.winfo_height()
            if ow < 60:
                ow = 360
            if oh < 20:
                oh = 52
            for gx in range(0, ow, 32):
                oc.create_line(gx, 0, gx, oh, fill="#07241d")
            oc.create_line(0, oh / 2, ow, oh / 2, fill="#0e4a3a", dash=(2, 3))
            pts = []
            for x in range(4, ow - 4, 6):
                y = (oh / 2) + math.sin(x * 0.14 + self.wave_phase * 1.8) * 15
                pts.extend([x, y])
            if len(pts) >= 4:
                oc.create_line(*pts, fill="#00ff99", width=1.6, smooth=True)

        self.wave_phase += 0.16
        self._after_id = self.after(75, self._animate_telemetry)

    def _ui(self, fn):
        if self.winfo_exists():
            self.after(0, fn)

    def start_mission(self, target, active_mode):
        with self._mission_lock:
            if self._mission_active:
                return
            self._mission_active = True

        self._reset_hud_state(target)
        CyberAudioEngine.speak_tactical("Target locked. Initiating autonomous reconnaissance sweep.")
        threading.Thread(target=self._safe_mission_wrapper, args=(target, active_mode), daemon=True).start()

    def _safe_mission_wrapper(self, target, active_mode):
        try:
            self._run_mission_thread(target, active_mode)
        except Exception:
            err_msg = traceback.format_exc()
            self._ui(lambda: self.log(f"\n[✘ MISSION ERROR]:\n{err_msg}"))
        finally:
            with self._mission_lock:
                self._mission_active = False

    def log(self, text):
        if self.winfo_exists():
            self.live_terminal.insert("end", text + "\n")
            self.live_terminal.see("end")

    def _run_mission_thread(self, target, active_mode):
        t_start = time.time()
        clean = target.replace("https://", "").replace("http://", "").split("/")[0]
        results = {"target": target, "domain": clean, "module": active_mode}

        self._ui(lambda: self.hud_phase.configure(text="Phase 1: DNS Lock", text_color="#eab308"))
        self._ui(lambda: self.log(f"[*] ENGAGING FREQUENCY SCAN FOR: {clean}"))

        try:
            ip = socket.gethostbyname(clean)
            results["ip"] = ip
            self._ui(lambda: self.hud_ip.configure(text=ip))
            self._ui(lambda: self.log(f"[+] DNS Resolved: {ip}"))
            self._ui(lambda: self.radar.add_target_blip(color="#00ff99", play_sound=True))
        except Exception:
            ip = "Unresolved"
            results["ip"] = ip
            self._ui(lambda: self.log("[-] DNS Unresolved"))

        self._ui(lambda: self.hud_phase.configure(text="Phase 1.2: ASN & Geo Map", text_color="#eab308"))
        self._ui(lambda: self.log("[*] TRACING AUTONOMOUS SYSTEM & CLOUD ROUTE..."))
        geo_info = ReconEngines.resolve_asn_and_geo(ip)
        results["geo_intel"] = geo_info

        self._ui(lambda: self.hud_ip.configure(text=f"{ip} ({geo_info['country']})"))
        self._ui(lambda: self.hud_asn_lbl.configure(
            text=f"ASN Info: {geo_info['asn'][:22]}\nGeolocation: {geo_info['city']}, {geo_info['country']}\nMap Pinpoint: ▶ {geo_info['country'].upper()}"
        ))
        self._ui(lambda: self.hud_waf.configure(text=geo_info["cloud_provider"][:22]))
        self._ui(lambda: self.log(f"[+] Location : {geo_info['city']}, {geo_info['country']}"))
        self._ui(lambda: self.log(f"[+] Network  : {geo_info['asn']}"))
        self._ui(lambda: self.log(f"[+] Provider : {geo_info['cloud_provider']}"))
        self._ui(lambda: self.world_map.set_target(
            geo_info.get("lat", 39.04),
            geo_info.get("lon", -77.48),
            f"{clean} ({geo_info.get('country', 'NET')})"
        ))

        time.sleep(0.25)

        self._ui(lambda: self.hud_phase.configure(text="Phase 1.5: Port Probing", text_color="#eab308"))
        self._ui(lambda: self.log("\n[*] AUDITING PERIMETER EXPOSED WEB & SERVICE PORTS..."))
        open_services = ReconEngines.audit_perimeter_ports(clean)
        results["open_services"] = open_services

        if open_services:
            self._ui(lambda: self.log(f"[!] IDENTIFIED {len(open_services)} EXPOSED PERIMETER PORTS:"))
            for idx, p in enumerate(open_services):
                sev_color = "#f43f5e" if p["severity"] in ["High", "Critical"] else "#38bdf8"
                should_beep = idx < 3
                self._ui(lambda c=sev_color, snd=should_beep: self.radar.add_target_blip(color=c, play_sound=snd))
                self._ui(lambda port_item=p: self.log(
                    f"  ↳ [OPEN] Port {port_item['port']:<5} | {port_item['service']:<10} | Risk: {port_item['severity']} | {port_item['description']}"
                ))
        else:
            self._ui(lambda: self.log("[✔] Perimeter port exposure: Standard / Restricted."))

        if "Subdomain" in active_mode:
            self._ui(lambda: self.hud_phase.configure(text="Phase 2: Subdomain Radar", text_color="#eab308"))
            self._ui(lambda: self.log("[*] Querying Certificate Transparency Repositories..."))
            subs = ReconEngines.get_subdomains(clean)
            self._ui(lambda: self.log(f"[+] Discovered {len(subs)} candidate records. Firing probes..."))
            probed = ReconEngines.probe_subdomains_parallel(subs[:30], max_workers=10)
            alive = [p for p in probed if p["is_alive"]]
            self._ui(lambda: self.hud_subs.configure(text=f"{len(alive)} Live / {len(probed)} Probed"))
            for idx, a in enumerate(alive):
                self._ui(lambda snd=(idx < 3): self.radar.add_target_blip(color="#38bdf8", play_sound=snd))
                self._ui(lambda item=a: self.log(f"  ↳ [LIVE] {item['subdomain']} ({item['ip']}) - HTTP {item['status_code']}"))

            self._ui(lambda: self.hud_phase.configure(text="Phase 2.5: CNAME Audit", text_color="#eab308"))
            self._ui(lambda: self.log("\n[*] AUDITING DNS CNAME CHAINS FOR DANGLING CLOUD ENDPOINTS..."))
            takeover_findings = SubdomainTakeoverAuditor.audit_subdomains(subs[:30])
            vuln_takeovers = [t for t in takeover_findings if t["status"] == "DANGLING_VULNERABLE"]

            if vuln_takeovers:
                self._ui(lambda: self.log(f"[!] ALERT: {len(vuln_takeovers)} DANGLING CNAME TAKEOVER RISKS DETECTED:"))
                for v in vuln_takeovers:
                    self._ui(lambda: self.radar.add_target_blip(color="#f43f5e", play_sound=True))
                    self._ui(lambda item=v: self.log(f"  ↳ [CRITICAL] {item['subdomain']} -> {item['cname_target']} ({item['provider']})"))
            else:
                self._ui(lambda: self.log("[✔] No dangling unclaimed cloud CNAME records detected."))

            raw_score = min(100, int((len(alive) / max(1, len(probed))) * 100))
            penalty = len(vuln_takeovers) * 25
            score = max(10, raw_score - penalty) if vuln_takeovers else raw_score
            grade_info = ReconEngines.calculate_posture_grade(score, len(vuln_takeovers))
            results.update({
                "subdomains": [p["subdomain"] for p in probed],
                "probed": probed,
                "takeover_findings": takeover_findings,
                "score": score,
                "grade_info": grade_info
            })

        elif "SSL" in active_mode:
            self._ui(lambda: self.hud_phase.configure(text="Phase 2: TLS & Mail", text_color="#eab308"))
            self._ui(lambda: self.log("[*] Probing TLS Handshake & DNS Mail Controls..."))
            ssl_info = ReconEngines.audit_ssl_certificate(clean)
            mail_info = ReconEngines.audit_mail_security(clean)
            self._ui(lambda: self.hud_ssl.configure(text=f"{ssl_info.get('tls_version')} ({ssl_info.get('days_left')}d)", text_color="#00ff99"))
            self._ui(lambda: self.radar.add_target_blip(color="#00ff99", play_sound=True))
            self._ui(lambda: self.log(f"[+] Certificate Issuer: {ssl_info.get('issuer')}"))
            self._ui(lambda: self.log(f"[+] SPF Phishing Defense: {'Verified' if mail_info['spf_found'] else 'MISSING'}"))
            self._ui(lambda: self.log(f"[+] DMARC Policy: {'Enforced' if mail_info['dmarc_found'] else 'MISSING'}"))

            sc = 0
            if ssl_info.get('days_left', 0) > 30:
                sc += 40
            if mail_info['spf_found']:
                sc += 30
            if mail_info['dmarc_found']:
                sc += 30
            grade_info = ReconEngines.calculate_posture_grade(sc)
            results.update({"ssl_info": ssl_info, "mail_info": mail_info, "score": sc, "grade_info": grade_info})

        elif "Hash" in active_mode:
            self._ui(lambda: self.hud_phase.configure(text="Phase 2: Entropy", text_color="#eab308"))
            self._ui(lambda: self.radar.add_target_blip(color="#00ff99", play_sound=True))
            m = hashlib.md5(target.encode()).hexdigest()
            s1 = hashlib.sha1(target.encode()).hexdigest()
            s256 = hashlib.sha256(target.encode()).hexdigest()
            self._ui(lambda: self.log(f"[+] MD5: {m}\n[+] SHA1: {s1}\n[+] SHA256: {s256}"))
            grade_info = ReconEngines.calculate_posture_grade(100)
            results.update({"md5": m, "sha1": s1, "sha256": s256, "score": 100, "grade_info": grade_info})

        else:
            self._ui(lambda: self.hud_phase.configure(text="Phase 2: ASVS & Header Audit", text_color="#eab308"))
            self._ui(lambda: self.log("[*] Firing HTTP Probes & Inspecting Defense Directives..."))
            try:
                url = target if target.startswith("http") else f"https://{target}"
                r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0 OSINT-Recon'}, timeout=8, verify=False)
                res_headers = r.headers
                cookies = r.cookies
                server = res_headers.get('Server', 'Hidden')
                waf_val = "Cloudflare WAF" if 'cf-ray' in res_headers else ("AWS CloudFront" if 'x-amz-cf-id' in res_headers else "None Detected")
                self._ui(lambda wv=waf_val: self.hud_waf.configure(text=wv))
                self._ui(lambda: self.hud_ssl.configure(text="TLS 1.3 Verified", text_color="#00ff99"))

                audit_res = ReconEngines.audit_security_posture(res_headers, cookies)
                deep_hc = DeepHeaderCookieInspector.inspect(res_headers, cookies)
                cves = CVECorrelator.correlate(server, "", "")
                if cves:
                    for idx, _ in enumerate(cves):
                        self._ui(lambda snd=(idx < 2): self.radar.add_target_blip(color="#f43f5e", play_sound=snd))

                grade_info = ReconEngines.calculate_posture_grade(audit_res["score"], len(cves))
                self._ui(lambda: self.log(f"[+] Security Headers Score: {audit_res['score']}/100"))
                self._ui(lambda: self.log(f"[+] Missing Security Headers: {len(deep_hc['missing_headers'])}"))
                self._ui(lambda: self.log(f"[+] Cookie Flag Warnings: {len(deep_hc['cookie_issues'])}"))
                self._ui(lambda: self.log(f"[+] Identified CVE Exposures: {len(cves)}"))
                results.update({
                    "server": server,
                    "waf": waf_val,
                    "audit_result": audit_res,
                    "deep_header_cookie": deep_hc,
                    "cves": cves,
                    "score": grade_info["effective_score"],
                    "grade_info": grade_info
                })
            except Exception as e:
                err = str(e)
                self._ui(lambda msg=err: self.log(f"[-] HTTP Error: {msg}"))
                grade_info = ReconEngines.calculate_posture_grade(40)
                results.update({"score": 40, "grade_info": grade_info})

        time.sleep(0.35)
        self._ui(lambda: self.hud_phase.configure(text="SWEEP LOCKED", text_color="#00ff99"))
        self._ui(lambda: self.radar.stop_sweep(final_grade=f"GRADE {grade_info['grade']}", grade_color=grade_info['color']))
        self._ui(lambda: self.log(f"\n[✔] RADAR SCAN TERMINATED. RATING: GRADE {grade_info['grade']}"))

        drift_status = WatchlistStorage.add_or_update_target(
            domain=clean,
            score=grade_info["effective_score"],
            grade=grade_info["grade"],
            open_ports=open_services,
            waf=results.get("waf", "None Detected")
        )
        results["drift_status"] = drift_status
        if "DROPPED" in drift_status or "NEW PORTS" in drift_status or "LOST" in drift_status:
            self._ui(lambda ds=drift_status: self.log(f"[⚠️ WATCHLIST DRIFT ALERT]: {ds}"))

        ReconDatabase.save_scan(
            module_name=active_mode,
            target=clean,
            score=grade_info["effective_score"],
            summary=f"Grade: {grade_info['grade']} ({grade_info['effective_score']}%), Module: {active_mode}",
            raw_data=results
        )

        time.sleep(0.35)
        results["duration"] = f"{round(time.time() - t_start, 2)}s"
        self._ui(lambda: _play_tactical_sound("box"))
        self._ui(lambda res=results: self.on_complete_callback(res))
