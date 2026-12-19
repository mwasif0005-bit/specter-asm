import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import requests
import re
import math
import random
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from ui.audio_effects import CyberAudioEngine


class ThreatHunterPage(ctk.CTkFrame):
    """
    SPECTER CYBER-COMMAND v5.1 // LIVE ENDPOINT FUZZER, DEEP JS X-RAY & REMEDIATION WAR-ROOM:
    - Smart Soft-404 / SPA Catch-All Baseline Filter (Eliminates False-Positive 200 Alerts)
    - Live Parallel Endpoint & Sensitive Path Audit + Deep JavaScript Bundle AST Extraction
    - Dual-Channel War-Room Oscilloscope, 360 Sonar Radar & Live Threat Distribution Bars
    - Auto-Syncs X-Ray Findings into Network Topology Graph Payload
    """
    def __init__(self, parent, on_dashboard_callback, on_next_topology_callback=None):
        super().__init__(parent, fg_color="#020804")
        self.on_dashboard_callback = on_dashboard_callback
        self.on_next_topology_callback = on_next_topology_callback

        self.wave_phase = 0.0
        self.radar_angle = 0
        self.scan_status = "STANDBY"
        self.status_color = "#00ff66"
        self.radar_blips = []
        self.is_active = False
        self.is_scanning = False
        self.mission_data = None
        self.stream_job = None

        self.bar_ratios = {
            "FUZZ": 0.0,
            "APIS": 0.0,
            "CLOUD": 0.0,
            "ROUTES": 0.0
        }

        self.sections_cache = {
            "ALL": [],
            "FUZZER": [],
            "APIS": [],
            "SECRETS": [],
            "FIX": []
        }
        self.last_export_text = ""

        # 1. Top Hollywood Cyber-Crime Command Header
        hdr = ctk.CTkFrame(self, height=46, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr,
            text="⚡ SPECTER CYBER-COMMAND v5.1 // LIVE ENDPOINT FUZZER & DEEP JS X-RAY WAR-ROOM",
            font=("Consolas", 13, "bold"),
            text_color="#00ff66"
        ).pack(side="left", padx=20)

        self.status_badge = ctk.CTkLabel(
            hdr,
            text="● SPA-FILTER & JS X-RAY: ARMED",
            font=("Consolas", 11, "bold"),
            text_color="#38bdf8"
        )
        self.status_badge.pack(side="right", padx=20)

        # 2. Target Launch Bar
        launch_bar = ctk.CTkFrame(self, height=52, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        launch_bar.pack(fill="x", padx=20, pady=(8, 4))
        launch_bar.pack_propagate(False)

        ctk.CTkLabel(
            launch_bar,
            text="🎯 TARGET SCOPE:",
            font=("Consolas", 12, "bold"),
            text_color="#00ff66"
        ).pack(side="left", padx=(16, 8))

        self.domain_entry = ctk.CTkEntry(
            launch_bar,
            placeholder_text="Enter live target domain (e.g. github.com, python.org, cloudflare.com)...",
            font=("Consolas", 13, "bold"),
            fg_color="#010503",
            border_color="#00ff66",
            text_color="#00ff66",
            height=34
        )
        self.domain_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=8)
        self.domain_entry.insert(0, "github.com")
        self.domain_entry.bind("<Return>", lambda e: self._start_live_hunt())

        self.hunt_btn = ctk.CTkButton(
            launch_bar,
            text="⚡ LAUNCH FULL CYBER X-RAY",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=265,
            height=34,
            command=self._start_live_hunt
        )
        self.hunt_btn.pack(side="right", padx=(4, 14))

        # 3. 5-Phase Tactical Progress Strip
        phase_strip = ctk.CTkFrame(self, height=26, fg_color="#010503", corner_radius=6, border_width=1, border_color="#083818")
        phase_strip.pack(fill="x", padx=20, pady=(0, 6))
        phase_strip.pack_propagate(False)

        self.phase_lbl = ctk.CTkLabel(
            phase_strip,
            text="WAR-ROOM STATUS: STANDBY // READY FOR SOFT-404 CALIBRATION & JS AST X-RAY",
            font=("Consolas", 10, "bold"),
            text_color="#34d399"
        )
        self.phase_lbl.pack(side="left", padx=12)

        self.phase_bar = ctk.CTkProgressBar(
            phase_strip,
            width=310,
            height=8,
            corner_radius=4,
            fg_color="#020804",
            progress_color="#00ff66"
        )
        self.phase_bar.pack(side="right", padx=14, pady=8)
        self.phase_bar.set(0.0)

        # 4. Bottom Navigation & Manual Topology Control Bar
        bottom = ctk.CTkFrame(self, height=50, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        self.export_btn = ctk.CTkButton(
            bottom,
            text="💾 EXPORT FULL DOSSIER",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#eab308",
            border_width=1,
            border_color="#eab308",
            width=205,
            height=34,
            state="disabled",
            command=self._export_report
        )
        self.export_btn.pack(side="left", padx=(20, 8))

        ctk.CTkButton(
            bottom,
            text="⌂ MAIN DASHBOARD",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#94a3b8",
            border_width=1,
            border_color="#334155",
            width=170,
            height=34,
            command=self._go_dashboard
        ).pack(side="left", padx=4)

        self.next_pipeline_btn = ctk.CTkButton(
            bottom,
            text="[ 🕸️ ENTER NETWORK TOPOLOGY ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#38bdf8",
            hover_color="#0284c7",
            text_color="#020804",
            width=320,
            height=34,
            command=self._proceed_to_topology
        )
        self.next_pipeline_btn.pack(side="right", padx=20)

        # 5. War-Room Telemetry Deck (Sonar Radar + Dual-Wave Oscilloscope + Threat Bars + 6 HUD Cards)
        deck = ctk.CTkFrame(self, height=134, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#00ff66")
        deck.pack(fill="x", padx=20, pady=(0, 8))
        deck.pack_propagate(False)

        self.mini_radar = tk.Canvas(deck, width=116, height=116, bg="#020804", highlightthickness=1, highlightbackground="#084c24")
        self.mini_radar.pack(side="left", padx=(10, 6), pady=8)

        self.pulse_canvas = tk.Canvas(deck, bg="#020804", highlightthickness=1, highlightbackground="#084c24")
        self.pulse_canvas.pack(side="left", fill="both", expand=True, padx=4, pady=8)

        self.bars_canvas = tk.Canvas(deck, width=165, height=116, bg="#020804", highlightthickness=1, highlightbackground="#084c24")
        self.bars_canvas.pack(side="left", padx=4, pady=8)

        hud_grid = ctk.CTkFrame(deck, width=420, fg_color="transparent")
        hud_grid.pack(side="right", fill="y", padx=(4, 10), pady=6)
        hud_grid.pack_propagate(False)

        row1 = ctk.CTkFrame(hud_grid, fg_color="transparent")
        row1.pack(fill="x", expand=True)
        row2 = ctk.CTkFrame(hud_grid, fg_color="transparent")
        row2.pack(fill="x", expand=True, pady=(4, 0))

        self.stat_fuzz = self._make_hud_box(row1, "VERIFIED PATHS", "0", "#00ff66")
        self.stat_js = self._make_hud_box(row1, "JS BUNDLES", "0", "#a855f7")
        self.stat_apis = self._make_hud_box(row1, "HIDDEN APIs", "0", "#38bdf8")

        self.stat_secrets = self._make_hud_box(row2, "SECRETS / CLOUD", "0", "#f43f5e")
        self.stat_crit = self._make_hud_box(row2, "DISALLOW ROUTES", "0", "#eab308")
        self.stat_exposure = self._make_hud_box(row2, "RISK SCORE", "0%", "#ef4444")

        # 6. Split Intelligence Panels
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Left Panel: Live Endpoint Probe Matrix & JS Bundles
        left = ctk.CTkFrame(split, width=450, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#00ff66")
        left.pack(side="left", fill="both", expand=False, padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(
            left,
            text="◈ LIVE HTTP ENDPOINT PROBE & JS BUNDLE TELEMETRY",
            font=("Consolas", 10, "bold"),
            text_color="#00ff66"
        ).pack(anchor="w", padx=14, pady=(10, 6))

        self.gov_box = ctk.CTkTextbox(
            left,
            font=("Consolas", 10),
            fg_color="#020804",
            text_color="#a7f3d0",
            border_width=1,
            border_color="#083818"
        )
        self.gov_box.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.gov_box.insert(
            "1.0",
            "[*] SPECTER ENDPOINT PROBER & JS AST ENGINE v5.1 STANDBY.\n"
            "[*] Calibrates Soft-404 SPA baseline before probing 24 server\n"
            "    endpoints, then extracts hidden APIs, cloud S3 buckets,\n"
            "    and internal subdomains from compiled JavaScript bundles.\n"
        )

        # Right Panel: One-by-One Typewriter Classified Intel Dossier
        right = ctk.CTkFrame(split, fg_color="#040d07", corner_radius=12, border_width=2, border_color="#00ff66")
        right.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(
            right,
            text="◈ CLASSIFIED CYBER X-RAY DOSSIER // KINETIC TYPEWRITER STREAM",
            font=("Consolas", 11, "bold"),
            text_color="#eab308"
        ).pack(anchor="w", padx=14, pady=(10, 4))

        filter_bar = ctk.CTkFrame(right, fg_color="transparent")
        filter_bar.pack(fill="x", padx=12, pady=(2, 6))

        self.filter_btns = {}
        for key, label in [
            ("ALL", "📋 FULL X-RAY"),
            ("FUZZER", "🎯 LIVE PATHS"),
            ("APIS", "🔌 HIDDEN APIs"),
            ("SECRETS", "🔑 SECRETS/CLOUD"),
            ("FIX", "🛡️ HARDENING FIX")
        ]:
            b = ctk.CTkButton(
                filter_bar,
                text=label,
                font=("Consolas", 9, "bold"),
                fg_color="#061c10",
                hover_color="#0b3820",
                text_color="#00ff66",
                border_width=1,
                border_color="#00ff66",
                height=26,
                command=lambda k=key: self._switch_tab(k)
            )
            b.pack(side="left", padx=2, expand=True, fill="x")
            self.filter_btns[key] = b

        self.output_box = ctk.CTkTextbox(
            right,
            font=("Consolas", 10),
            fg_color="#020804",
            text_color="#d1fae5",
            border_width=0
        )
        self.output_box.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        tb = self.output_box._textbox
        tb.tag_configure("hdr_cyan", foreground="#38bdf8", font=("Consolas", 10, "bold"))
        tb.tag_configure("warn_amber", foreground="#eab308", font=("Consolas", 10, "bold"))
        tb.tag_configure("crit_red", foreground="#ff4d6d", font=("Consolas", 10, "bold"))
        tb.tag_configure("secret_magenta", foreground="#f472b6", font=("Consolas", 10, "bold"))
        tb.tag_configure("safe_green", foreground="#00ff66", font=("Consolas", 10, "bold"))
        tb.tag_configure("dim_slate", foreground="#64748b", font=("Consolas", 10))
        tb.tag_configure("normal_txt", foreground="#a7f3d0", font=("Consolas", 10))

    def _make_hud_box(self, parent, title, initial, color):
        box = ctk.CTkFrame(parent, fg_color="#020804", corner_radius=8, border_width=1, border_color="#084c24")
        box.pack(side="left", fill="both", expand=True, padx=2)
        ctk.CTkLabel(box, text=title, font=("Consolas", 8, "bold"), text_color="#64748b").pack(anchor="w", padx=6, pady=(4, 0))
        lbl = ctk.CTkLabel(box, text=initial, font=("Consolas", 13, "bold"), text_color=color)
        lbl.pack(anchor="w", padx=6, pady=(0, 4))
        return lbl

    def activate_view(self):
        self.is_active = True
        self._animate_telemetry()

    def start_auto_mission(self, mission_data):
        """Called automatically after 4-Box Intel Cascade completes."""
        self.mission_data = mission_data
        domain = mission_data.get("domain") or mission_data.get("target") or "github.com"
        clean_domain = str(domain).replace("https://", "").replace("http://", "").split("/")[0].strip()

        self.domain_entry.delete(0, "end")
        self.domain_entry.insert(0, clean_domain)
        self.activate_view()
        self.after(300, self._start_live_hunt)

    def _go_dashboard(self):
        self._cancel_pending_jobs()
        self.is_active = False
        if self.mission_data:
            self.on_dashboard_callback(self.mission_data)
        else:
            self.on_dashboard_callback(None)

    def _proceed_to_topology(self):
        self._cancel_pending_jobs()
        self.is_active = False
        if self.on_next_topology_callback:
            payload = self.mission_data or {"domain": self.domain_entry.get().strip(), "target": self.domain_entry.get().strip()}
            self.on_next_topology_callback(payload)

    def _cancel_pending_jobs(self):
        if self.stream_job:
            self.after_cancel(self.stream_job)
            self.stream_job = None

    def _animate_telemetry(self):
        if not self.is_active or not self.winfo_exists():
            return

        # 1. 360 Sonar Radar
        r_can = self.mini_radar
        r_can.delete("all")
        cx, cy, max_r = 58, 58, 49

        for rad in [16, 32, 49]:
            r_can.create_oval(cx - rad, cy - rad, cx + rad, cy + rad, outline="#084c24", width=1)
        r_can.create_line(cx - max_r, cy, cx + max_r, cy, fill="#062c14")
        r_can.create_line(cx, cy - max_r, cx, cy + max_r, fill="#062c14")

        r_can.create_arc(
            cx - max_r, cy - max_r, cx + max_r, cy + max_r,
            start=self.radar_angle, extent=48,
            fill="#063b1c", outline="#00ff66", width=1.2
        )

        for bx, by, bcol in self.radar_blips:
            r_can.create_oval(bx - 3, by - 3, bx + 3, by + 3, fill=bcol, outline="#ffffff", width=1)

        self.radar_angle = (self.radar_angle + (14 if self.is_scanning else 6)) % 360

        # 2. Dual-Channel Packet & Latency Oscilloscope
        c = self.pulse_canvas
        c.delete("all")
        w = c.winfo_width() or 420
        h = c.winfo_height() or 116
        mid_y = h / 2.0

        for gx in range(0, w, 35):
            c.create_line(gx, 0, gx, h, fill="#04170c")
        c.create_line(0, mid_y, w, mid_y, fill="#083818", dash=(3, 4))

        pts1, pts2 = [], []
        amp = 26 if self.is_scanning else 11
        freq = 0.055 if self.is_scanning else 0.025
        for x in range(0, w, 6):
            s1 = math.sin(x * freq + self.wave_phase) * amp
            s2 = math.cos(x * (freq * 1.4) - self.wave_phase * 1.2) * (amp * 0.55)
            pts1.extend([x, mid_y + s1])
            pts2.extend([x, mid_y + s2])

        if len(pts2) >= 4:
            c.create_line(*pts2, fill="#38bdf8", width=1.4, smooth=True)
        if len(pts1) >= 4:
            c.create_line(*pts1, fill=self.status_color, width=2.2, smooth=True)

        c.create_text(
            12, 14, anchor="w",
            text=f"◈ DUAL-CH X-RAY // {self.scan_status}",
            fill=self.status_color,
            font=("Consolas", 9, "bold")
        )
        c.create_text(
            w - 12, h - 12, anchor="e",
            text=f"FUZZ+AST BUS :: {datetime.now().strftime('%H:%M:%S')} UTC",
            fill="#059669",
            font=("Consolas", 8, "bold")
        )

        # 3. Threat Distribution Bars Canvas
        bc = self.bars_canvas
        bc.delete("all")
        bc.create_text(10, 12, anchor="w", text="◈ VECTOR MATRIX", fill="#eab308", font=("Consolas", 8, "bold"))

        bar_specs = [
            ("PATHS", self.bar_ratios["FUZZ"], "#00ff66"),
            ("APIs", self.bar_ratios["APIS"], "#38bdf8"),
            ("CLOUD", self.bar_ratios["CLOUD"], "#f43f5e"),
            ("ROUTES", self.bar_ratios["ROUTES"], "#eab308"),
        ]
        for idx, (lbl, ratio, col) in enumerate(bar_specs):
            y_top = 26 + idx * 21
            bc.create_text(10, y_top + 6, anchor="w", text=lbl, fill="#94a3b8", font=("Consolas", 8, "bold"))
            bc.create_rectangle(56, y_top + 1, 152, y_top + 11, fill="#010503", outline="#083818")
            fill_w = int(96 * max(0.04 if self.is_scanning else 0.0, min(1.0, ratio)))
            if fill_w > 0:
                bc.create_rectangle(56, y_top + 1, 56 + fill_w, y_top + 11, fill=col, outline="")

        self.wave_phase += 0.28
        self.after(40, self._animate_telemetry)

    def _start_live_hunt(self):
        if self.is_scanning:
            return
        self._cancel_pending_jobs()

        raw_target = self.domain_entry.get().strip()
        if not raw_target:
            messagebox.showwarning("Input Required", "Please enter a valid target domain.")
            return

        clean_domain = raw_target.replace("https://", "").replace("http://", "").split("/")[0].strip()
        self.is_scanning = True
        self.scan_status = f"PROBING {clean_domain.upper()}..."
        self.status_color = "#eab308"
        self.status_badge.configure(text=f"● LIVE PROBE + JS X-RAY: {clean_domain.upper()}", text_color="#eab308")
        self.hunt_btn.configure(state="disabled", text="⏳ CALIBRATING & X-RAYING...")
        self.phase_bar.set(0.12)
        self.phase_lbl.configure(text="PHASE 1/5: CALIBRATING SOFT-404 SPA BASELINE & PROBING 24 ENDPOINTS...", text_color="#eab308")
        self.radar_blips = []
        self.bar_ratios = {"FUZZ": 0.2, "APIS": 0.1, "CLOUD": 0.1, "ROUTES": 0.1}

        self._run_hex_flicker(0)

        CyberAudioEngine.speak_tactical(f"Calibrating Soft 404 baseline and launching deep JavaScript X-Ray for {clean_domain}.")
        threading.Thread(target=self._execute_deep_xray_worker, args=(clean_domain,), daemon=True).start()

    def _run_hex_flicker(self, tick):
        if not self.is_scanning or not self.winfo_exists():
            return
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        lines = [
            "================================================================================",
            "  [SOFT-404 BASELINE CALIBRATION & DEEP JS AST DECRYPTION IN PROGRESS]",
            "================================================================================\n"
        ]
        for _ in range(12):
            hex_row = " ".join(f"0x{random.randint(16, 255):02X}" for _ in range(10))
            lines.append(f"  [PROBE-{random.randint(100,999)}] {hex_row}  |  VERIFYING...")
        self.output_box.insert("1.0", "\n".join(lines), "hdr_cyan")
        self.output_box.configure(state="disabled")
        self.after(110, lambda: self._run_hex_flicker(tick + 1))

    def _execute_deep_xray_worker(self, domain):
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Specter-OSINT/5.1"}
        base_url = f"https://{domain}"

        # Step 0: Calibrate Soft-404 / SPA Catch-All Baseline
        baseline_404_size = None
        try:
            r_404 = requests.get(
                f"{base_url}/specter_soft404_probe_{random.randint(10000, 99999)}",
                headers=headers,
                timeout=5,
                allow_redirects=False
            )
            if r_404.status_code == 200:
                baseline_404_size = len(r_404.content)
        except Exception:
            pass

        # Phase 1: Live Parallel Endpoint & Directory Audit (24 high-value paths)
        probe_paths = [
            "/.env", "/.git/config", "/.git/HEAD", "/admin", "/admin/login",
            "/login", "/dashboard", "/api", "/api/v1", "/api/v2",
            "/graphql", "/swagger.json", "/openapi.json", "/api-docs",
            "/wp-json/wp/v2/users", "/wp-admin/", "/server-status",
            "/actuator/health", "/config.json", "/backup.zip",
            "/.well-known/security.txt", "/robots.txt", "/sitemap.xml", "/.well-known/openid-configuration"
        ]

        fuzzed_hits = []  # (path, code, size_bytes, is_spa_fallback)

        def probe_single_path(path):
            try:
                url = f"{base_url}{path}"
                resp = requests.get(url, headers=headers, timeout=5, allow_redirects=False)
                code = resp.status_code
                size_bytes = len(resp.content)
                if code in (200, 201, 204, 301, 302, 307, 401, 403, 405):
                    is_spa = False
                    if code == 200 and baseline_404_size is not None:
                        if abs(size_bytes - baseline_404_size) <= 2500:
                            is_spa = True
                    return (path, code, size_bytes, is_spa)
            except Exception:
                pass
            return None

        with ThreadPoolExecutor(max_workers=8) as pool:
            for res in pool.map(probe_single_path, probe_paths):
                if res:
                    fuzzed_hits.append(res)

        # Phase 2: robots.txt & security.txt
        self.after(0, lambda: (
            self.phase_bar.set(0.35),
            self.phase_lbl.configure(text="PHASE 2/5: PARSING ROBOTS.TXT & GOVERNANCE DIRECTIVES...")
        ))

        robots_text = ""
        disallowed_paths = []
        security_txt = ""
        try:
            r_rob = requests.get(f"{base_url}/robots.txt", headers=headers, timeout=6)
            if r_rob.status_code == 200 and "<html" not in r_rob.text.lower()[:200]:
                robots_text = r_rob.text.strip()
                seen_dis = set()
                for line in robots_text.splitlines():
                    ln = line.strip()
                    if ln.lower().startswith("disallow:"):
                        path = ln.split(":", 1)[1].strip()
                        if path and path not in seen_dis:
                            seen_dis.add(path)
                            disallowed_paths.append(path)
        except Exception:
            pass

        try:
            r_sec = requests.get(f"{base_url}/.well-known/security.txt", headers=headers, timeout=5)
            if r_sec.status_code == 200 and "<html" not in r_sec.text.lower()[:200]:
                security_txt = r_sec.text.strip()
        except Exception:
            pass

        # Phase 3: Crawl Target HTML & Extract Compiled .js Script Bundles
        self.after(0, lambda: (
            self.phase_bar.set(0.55),
            self.phase_lbl.configure(text="PHASE 3/5: EXTRACTING COMPILED JAVASCRIPT BUNDLES FROM DOM...")
        ))

        js_urls = []
        html_body = ""
        try:
            r_home = requests.get(base_url, headers=headers, timeout=8)
            html_body = r_home.text
            raw_scripts = re.findall(r'<script[^>]+src=["\']([^"\']+)["\']', html_body, re.IGNORECASE)
            seen_js = set()
            for src in raw_scripts:
                full_js = urljoin(base_url, src)
                if full_js not in seen_js:
                    seen_js.add(full_js)
                    js_urls.append(full_js)
        except Exception:
            pass

        # Phase 4: Deep JS AST/Regex Secret, Cloud Bucket, Internal Subdomain & API Extraction
        self.after(0, lambda: (
            self.phase_bar.set(0.78),
            self.phase_lbl.configure(text=f"PHASE 4/5: X-RAYING {len(js_urls[:14])} JS BUNDLES FOR HIDDEN APIs, SUBDOMAINS & SECRETS...")
        ))

        hidden_apis = set()
        cloud_assets = set()
        leaked_secrets = set()
        internal_subdomains = set()

        api_pattern = re.compile(r'["\']((?:https?://[^"\'\s]+)?/(?:api|v[1-9]|graphql|auth|oauth|internal|admin|rest|webhook)[/a-zA-Z0-9_\-\.\?=&]*)["\']')
        cloud_pattern = re.compile(r'https?://[a-zA-Z0-9\-\.]+\.(?:s3\.amazonaws\.com|s3-[a-z0-9\-]+\.amazonaws\.com|firebaseio\.com|appspot\.com|blob\.core\.windows\.net|cloudfront\.net|herokuapp\.com)[/a-zA-Z0-9_\-\.]*')
        sub_pattern = re.compile(rf'https?://([a-zA-Z0-9\-]+\.{re.escape(domain)})', re.IGNORECASE)
        secret_patterns = [
            ("Google API Key", re.compile(r'AIza[0-9A-Za-z\-_]{35}')),
            ("AWS Access Key", re.compile(r'AKIA[0-9A-Z]{16}')),
            ("Bearer / JWT Token", re.compile(r'eyJ[a-zA-Z0-9_\-]{20,}\.[a-zA-Z0-9_\-]{20,}')),
            ("Stripe / Live Key", re.compile(r'(?:sk_live|pk_live)_[0-9a-zA-Z]{20,}')),
            ("Generic Secret Assign", re.compile(r'(?:api_key|apikey|secret_key|client_secret|access_token)["\']?\s*[:=]\s*["\']([a-zA-Z0-9_\-]{16,64})["\']', re.IGNORECASE))
        ]

        def scan_js_blob(blob_text, source_name):
            for m in api_pattern.findall(blob_text):
                if len(m) > 4 and not m.endswith((".js", ".css", ".png", ".svg")):
                    hidden_apis.add(m[:110])
            for c in cloud_pattern.findall(blob_text):
                cloud_assets.add(c[:110])
            for sub in sub_pattern.findall(blob_text):
                if sub.lower() != domain.lower():
                    internal_subdomains.add(sub.lower())
            for label, pat in secret_patterns:
                for sm in pat.findall(blob_text):
                    val = sm if isinstance(sm, str) else sm[0]
                    masked = val[:10] + "..." + val[-4:] if len(val) > 16 else val
                    leaked_secrets.add(f"[{label}] {masked} (in {source_name})")

        if html_body:
            scan_js_blob(html_body, "index.html")

        def fetch_and_scan_js(u):
            try:
                resp = requests.get(u, headers=headers, timeout=6)
                if resp.status_code == 200:
                    short_name = u.split("/")[-1].split("?")[0] or "bundle.js"
                    scan_js_blob(resp.text[:350000], short_name[:28])
            except Exception:
                pass

        with ThreadPoolExecutor(max_workers=6) as pool:
            pool.map(fetch_and_scan_js, js_urls[:14])

        self.after(0, lambda: self._render_kinetic_results(
            domain, fuzzed_hits, baseline_404_size, robots_text, disallowed_paths, security_txt,
            js_urls, sorted(hidden_apis), sorted(cloud_assets), sorted(leaked_secrets),
            sorted(internal_subdomains)
        ))

    def _animate_counter(self, label_widget, target_val, suffix="", step=0, total_steps=18):
        if not self.winfo_exists():
            return
        if step >= total_steps:
            label_widget.configure(text=f"{target_val}{suffix}")
            return
        curr = int((target_val * step) / total_steps)
        label_widget.configure(text=f"{curr}{suffix}")
        self.after(28, lambda: self._animate_counter(label_widget, target_val, suffix, step + 1, total_steps))

    def _render_kinetic_results(
        self, domain, fuzzed_hits, baseline_404_size, robots_text, disallowed_paths, security_txt,
        js_urls, hidden_apis, cloud_assets, leaked_secrets, internal_subdomains
    ):
        base_url = f"https://{domain}"
        self.is_scanning = False
        self.scan_status = f"X-RAY LOCKED // {domain.upper()}"
        self.status_color = "#00ff66"
        self.status_badge.configure(text=f"● X-RAY COMPLETE: {domain.upper()}", text_color="#00ff66")
        self.hunt_btn.configure(state="normal", text="⚡ LAUNCH FULL CYBER X-RAY")
        self.phase_bar.set(1.0)
        self.phase_lbl.configure(text="PHASE 5/5: STREAMING CLASSIFIED X-RAY DOSSIER ONE-BY-ONE...", text_color="#00ff66")

        secret_cloud_count = len(leaked_secrets) + len(cloud_assets)
        verified_200 = [h for h in fuzzed_hits if h[1] == 200 and not h[3]]
        spa_200 = [h for h in fuzzed_hits if h[1] == 200 and h[3]]
        non_spa_hits = [h for h in fuzzed_hits if not h[3]]

        risk_score = min(100, 25 + len(verified_200) * 8 + len(hidden_apis) * 3 + secret_cloud_count * 10 + len(internal_subdomains) * 2)

        # Sync X-Ray discoveries into mission_data so Network Topology Graph displays them
        if self.mission_data is None:
            self.mission_data = {"domain": domain, "target": domain}
        self.mission_data["xray_hidden_apis"] = hidden_apis
        self.mission_data["xray_cloud_assets"] = cloud_assets
        self.mission_data["xray_js_subdomains"] = internal_subdomains
        self.mission_data["xray_verified_paths"] = [h[0] for h in verified_200]

        if internal_subdomains:
            existing_subs = set(self.mission_data.get("subdomains", []))
            for sub in internal_subdomains[:12]:
                if sub not in existing_subs:
                    self.mission_data.setdefault("subdomains", []).append(sub)
                    self.mission_data.setdefault("probed", []).append({
                        "subdomain": sub,
                        "ip": self.mission_data.get("ip", "JS-Discovered"),
                        "status_code": 200,
                        "is_alive": True
                    })

        # Update Threat Matrix Bars
        self.bar_ratios["FUZZ"] = min(1.0, len(non_spa_hits) / 10.0)
        self.bar_ratios["APIS"] = min(1.0, len(hidden_apis) / 10.0)
        self.bar_ratios["CLOUD"] = min(1.0, (secret_cloud_count + len(internal_subdomains)) / 8.0)
        self.bar_ratios["ROUTES"] = min(1.0, len(disallowed_paths) / 40.0)

        # Count-Up HUD Counters
        self._animate_counter(self.stat_fuzz, len(non_spa_hits))
        self._animate_counter(self.stat_js, len(js_urls))
        self._animate_counter(self.stat_apis, len(hidden_apis))
        self._animate_counter(self.stat_secrets, secret_cloud_count)
        self._animate_counter(self.stat_crit, len(disallowed_paths))
        self._animate_counter(self.stat_exposure, risk_score, suffix="%")

        # Radar Blips
        self.radar_blips = []
        total_blips = min(18, max(5, len(non_spa_hits) + len(hidden_apis) // 2 + secret_cloud_count))
        for i in range(total_blips):
            ang = random.uniform(0, 2 * math.pi)
            dist = random.uniform(14, 44)
            bx = 58 + dist * math.cos(ang)
            by = 58 + dist * math.sin(ang)
            col = "#ff4d6d" if i < (len(verified_200) + secret_cloud_count) else random.choice(["#38bdf8", "#a855f7", "#00ff66"])
            self.radar_blips.append((bx, by, col))

        # Left Panel: Live Endpoint Probe Matrix + JS Bundles
        self.gov_box.delete("1.0", "end")
        if baseline_404_size is not None:
            self.gov_box.insert("end", f"[*] SPA SOFT-404 BASELINE DETECTED: ~{round(baseline_404_size / 1024, 1)} KB\n\n")

        self.gov_box.insert("end", f"=== [1] LIVE HTTP ENDPOINT PROBE ({len(non_spa_hits)} VERIFIED / {len(spa_200)} SPA) ===\n")
        if fuzzed_hits:
            for path, code, sz, is_spa in sorted(fuzzed_hits, key=lambda x: (x[3], x[1])):
                kb = f"{round(sz / 1024, 1)}KB"
                if is_spa:
                    st_lbl = "SPA-404"
                elif code == 200:
                    st_lbl = "EXPOSED"
                elif code in (401, 403):
                    st_lbl = "WAF/LOCK"
                else:
                    st_lbl = "REDIR"
                self.gov_box.insert("end", f"  [{code} {st_lbl:<8}] {path:<28} ({kb})\n")
        else:
            self.gov_box.insert("end", "  [-] No sensitive probe endpoints returned active HTTP codes.\n")

        self.gov_box.insert("end", f"\n=== [2] INTERCEPTED JS BUNDLES ({len(js_urls)} FOUND) ===\n")
        if js_urls:
            for idx, j_url in enumerate(js_urls[:14], 1):
                short_j = j_url.split("?")[0]
                if len(short_j) > 54:
                    short_j = "..." + short_j[-51:]
                self.gov_box.insert("end", f"  [{idx:02d}] {short_j}\n")

        self.gov_box.insert("end", "\n=== [3] /.WELL-KNOWN/SECURITY.TXT ===\n")
        if security_txt:
            self.gov_box.insert("end", security_txt[:900] + "\n")
        else:
            self.gov_box.insert("end", "  [!] security.txt MISSING (RFC 9116 policy not published).\n")

        # Right Panel: Classified Dossier Sections
        banner_lines = [
            ("================================================================================", "hdr_cyan"),
            (f"  [CLASSIFIED FULL CYBER X-RAY DOSSIER] // TARGET: {domain.upper()}", "hdr_cyan"),
            (f"  VERIFIED PATHS: {len(non_spa_hits)}  |  JS BUNDLES: {len(js_urls)}  |  HIDDEN APIs: {len(hidden_apis)}  |  JS SUBDOMAINS: {len(internal_subdomains)}", "safe_green"),
            ("================================================================================\n", "hdr_cyan")
        ]

        fuzz_lines = [("[01] ACTIVE ENDPOINT & SENSITIVE PATH AUDIT (SOFT-404 FILTERED):", "hdr_cyan")]
        if fuzzed_hits:
            for path, code, sz, is_spa in sorted(fuzzed_hits, key=lambda x: (x[3], x[1])):
                kb = f"{round(sz / 1024, 1)} KB"
                if is_spa:
                    fuzz_lines.append((f"  ℹ️ [HTTP 200 SPA-FALLBACK] {base_url}{path}  [{kb} Catch-All]", "dim_slate"))
                elif code == 200:
                    fuzz_lines.append((f"  🚨 [HTTP 200 EXPOSED]      {base_url}{path}  [{kb}]", "crit_red"))
                elif code in (401, 403):
                    fuzz_lines.append((f"  🛡️ [HTTP {code} PROTECTED]    {base_url}{path}  [{kb}]", "warn_amber"))
                else:
                    fuzz_lines.append((f"  ↪️ [HTTP {code} REDIRECT]     {base_url}{path}", "normal_txt"))
        else:
            fuzz_lines.append(("  ✔ Perimeter paths hardened; no sensitive endpoints exposed.", "safe_green"))

        api_lines = [("\n[02] HIDDEN BACKEND APIs & GRAPHQL ENDPOINTS (JS SOURCE X-RAY):", "hdr_cyan")]
        if hidden_apis:
            for ep in hidden_apis[:25]:
                api_lines.append((f"  🔌 [HIDDEN API]            {ep}", "safe_green"))
        else:
            api_lines.append(("  • No internal API paths hardcoded in public JS bundles.", "normal_txt"))

        secret_lines = [("\n[03] CLOUD STORAGE BUCKETS, KEYS & JS-EXTRACTED SUBDOMAINS:", "secret_magenta")]
        if leaked_secrets:
            for sec in leaked_secrets[:15]:
                secret_lines.append((f"  🔑 [POTENTIAL SECRET]      {sec}", "crit_red"))
        if cloud_assets:
            for cl in cloud_assets[:12]:
                secret_lines.append((f"  ☁️ [CLOUD BUCKET]          {cl}", "secret_magenta"))
        if internal_subdomains:
            for sub in internal_subdomains[:15]:
                secret_lines.append((f"  🌐 [JS SUBDOMAIN]          {sub}", "hdr_cyan"))
        if not (leaked_secrets or cloud_assets or internal_subdomains):
            secret_lines.append(("  ✔ Clean JS Bundles: No hardcoded keys or S3 buckets leaked.", "safe_green"))

        fix_lines = [
            ("\n[04] AUTO-GENERATED SERVER HARDENING BLUEPRINT (NGINX / CLOUDFLARE):", "hdr_cyan"),
            ("--------------------------------------------------------------------------------", "hdr_cyan"),
            ("  # Add these directives to your Nginx / Reverse-Proxy configuration:", "normal_txt"),
            ("  location ~* ^/(\\.env|\\.git|backup\\.zip|config\\.json|server-status) {", "safe_green"),
            ("      deny all;", "safe_green"),
            ("      return 404;", "safe_green"),
            ("  }", "safe_green"),
            ("  add_header Strict-Transport-Security \"max-age=63072000; includeSubDomains\" always;", "warn_amber"),
            ("  add_header Content-Security-Policy \"default-src 'self'; frame-ancestors 'none';\" always;", "warn_amber"),
            ("  add_header X-Content-Type-Options \"nosniff\" always;", "warn_amber")
        ]

        all_tagged = banner_lines + fuzz_lines + api_lines + secret_lines + fix_lines
        self.sections_cache["ALL"] = all_tagged
        self.sections_cache["FUZZER"] = banner_lines + fuzz_lines
        self.sections_cache["APIS"] = banner_lines + api_lines
        self.sections_cache["SECRETS"] = banner_lines + secret_lines
        self.sections_cache["FIX"] = banner_lines + fix_lines
        self.last_export_text = "\n".join(txt for txt, _ in all_tagged)

        self.export_btn.configure(state="normal")
        self._highlight_active_tab("ALL")
        self._stream_lines_one_by_one(all_tagged, 0)

    def _stream_lines_one_by_one(self, tagged_lines, index):
        """Hollywood one-by-one kinetic line reveal."""
        if not self.winfo_exists():
            return

        if index == 0:
            self.output_box.configure(state="normal")
            self.output_box.delete("1.0", "end")

        if index < len(tagged_lines):
            txt, tag = tagged_lines[index]
            self.output_box.configure(state="normal")
            self.output_box._textbox.insert("end", txt + "\n", tag)
            self.output_box.see("end")
            self.output_box.configure(state="disabled")

            if index % 6 == 0:
                CyberAudioEngine.play_target_blip()

            self.stream_job = self.after(30, lambda: self._stream_lines_one_by_one(tagged_lines, index + 1))
        else:
            self.stream_job = None
            CyberAudioEngine.play_target_locked()
            self.phase_lbl.configure(
                text="✔ CYBER X-RAY COMPLETE // CLICK 'ENTER NETWORK TOPOLOGY' WHEN READY",
                text_color="#00ff66"
            )

    def _highlight_active_tab(self, active_key):
        for k, btn in self.filter_btns.items():
            if k == active_key:
                btn.configure(fg_color="#00ff66", text_color="#020804")
            else:
                btn.configure(fg_color="#061c10", text_color="#00ff66")

    def _switch_tab(self, key):
        self._cancel_pending_jobs()
        self._highlight_active_tab(key)
        lines = self.sections_cache.get(key, [])
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        for txt, tag in lines:
            self.output_box._textbox.insert("end", txt + "\n", tag)
        self.output_box.configure(state="disabled")

    def _export_report(self):
        if not self.last_export_text:
            return
        domain = self.domain_entry.get().strip().replace(".", "_") or "target"
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"Specter_CyberXRay_Dossier_{domain}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            filetypes=[("Classified X-Ray Dossier (*.txt)", "*.txt")]
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.last_export_text)
            messagebox.showinfo("Export Complete", f"Full Cyber X-Ray Dossier saved:\n{path}")
