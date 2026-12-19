import customtkinter as ctk
import tkinter as tk
import threading
import time
import socket
import math
from engines.recon_engines import ReconEngines
from ui.audio_effects import CyberAudioEngine


class MassReconQueueModal(ctk.CTkToplevel):
    """
    Two-Stage Multi-Target War-Room:
    Stage 1: Live Sequential Radar Sweep & Target Probing.
    Stage 2: Automatic Transition to Multi-Site Spider-Web Topology Matrix + AI Brief Button.
    """
    def __init__(self, parent):
        super().__init__(parent)
        self.title("SPECTER // MULTI-TARGET AUTO-PILOT RECON & TOPOLOGY WAR-ROOM")
        self.geometry("1150x700")
        self.configure(fg_color="#020804")
        self.grab_set()

        self.is_running = False
        self.phase = "IDLE"  # IDLE -> SCANNING -> TOPOLOGY
        self.results_list = []
        self.constellations = []
        self.current_scan_domain = ""
        self.scan_progress = (0, 0)
        self.radar_angle = 0
        self.pulse_phase = 0.0

        # Top Header
        hdr = ctk.CTkFrame(self, height=48, fg_color="#010503", corner_radius=0)
        hdr.pack(fill="x", side="top")
        ctk.CTkLabel(hdr, text="⚡ MULTI-TARGET AUTO-PILOT // SEQUENTIAL SCANNER & TOPOLOGY", font=("Consolas", 13, "bold"), text_color="#00ff66").pack(side="left", padx=20)
        self.status_lbl = ctk.CTkLabel(hdr, text="STATUS: STANDBY // READY FOR TARGETS", font=("Consolas", 11, "bold"), text_color="#34d399")
        self.status_lbl.pack(side="right", padx=20)

        # Bottom Action Bar
        bottom = ctk.CTkFrame(self, height=52, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        self.start_btn = ctk.CTkButton(
            bottom,
            text="▶ LAUNCH AUTO-PILOT SCAN",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=230,
            height=34,
            command=self._start_batch
        )
        self.start_btn.pack(side="left", padx=20)

        self.brief_all_btn = ctk.CTkButton(
            bottom,
            text="🧠 VIEW ALL AI THREAT BRIEFS ➔",
            font=("Consolas", 12, "bold"),
            fg_color="#eab308",
            hover_color="#ca8a04",
            text_color="#020804",
            width=260,
            height=34,
            command=self._open_all_briefs_window
        )

        ctk.CTkButton(
            bottom,
            text="✕ CLOSE",
            font=("Consolas", 11, "bold"),
            fg_color="#ef4444",
            hover_color="#b91c1c",
            text_color="#ffffff",
            width=110,
            height=34,
            command=self._on_close
        ).pack(side="right", padx=20)

        # Main Split Body
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=12)

        # Left Panel: Target List & Live Log
        left_panel = ctk.CTkFrame(body, width=310, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        left_panel.pack(side="left", fill="y", padx=(0, 12))
        left_panel.pack_propagate(False)

        ctk.CTkLabel(left_panel, text="◈ TARGET QUEUE (1 PER LINE)", font=("Consolas", 10, "bold"), text_color="#00ff66").pack(anchor="w", padx=12, pady=(10, 4))
        self.targets_input = ctk.CTkTextbox(left_panel, height=140, font=("Consolas", 11), fg_color="#010503", text_color="#a7f3d0", border_width=1, border_color="#062c14")
        self.targets_input.pack(fill="x", padx=12, pady=(0, 10))
        self.targets_input.insert("1.0", "google.com\ngithub.com\nwordpress.org\ncloudflare.com\npython.org")

        ctk.CTkLabel(left_panel, text="◈ SEQUENTIAL SCANNER LOG", font=("Consolas", 10, "bold"), text_color="#00ff66").pack(anchor="w", padx=12, pady=(2, 4))
        self.log_box = ctk.CTkTextbox(left_panel, font=("Consolas", 10), fg_color="#010503", text_color="#34d399", border_width=1, border_color="#062c14")
        self.log_box.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Right Panel: Stage 1 Radar Scanner -> Stage 2 Topology Matrix
        right_panel = ctk.CTkFrame(body, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        right_panel.pack(side="right", fill="both", expand=True)

        top_bar = ctk.CTkFrame(right_panel, height=30, fg_color="#010503", corner_radius=8)
        top_bar.pack(fill="x", padx=6, pady=6)
        self.stage_title = ctk.CTkLabel(top_bar, text="📡 STAGE 1: TACTICAL RECON SCANNER STANDBY", font=("Consolas", 10, "bold"), text_color="#00ff66")
        self.stage_title.pack(side="left", padx=10)
        self.hover_info = ctk.CTkLabel(top_bar, text="READY", font=("Consolas", 10, "bold"), text_color="#38bdf8")
        self.hover_info.pack(side="right", padx=10)

        self.canvas = tk.Canvas(right_panel, bg="#020804", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.canvas.bind("<Motion>", self._on_canvas_hover)

        self._animation_loop()

    def _start_batch(self):
        if self.is_running:
            return
        raw = self.targets_input.get("1.0", "end").strip()
        targets = [line.strip() for line in raw.splitlines() if line.strip()][:6]
        if not targets:
            return

        self.is_running = True
        self.phase = "SCANNING"
        self.results_list = []
        self.constellations = []
        self.brief_all_btn.pack_forget()
        self.start_btn.configure(state="disabled", text="⏳ SCANNING IN PROGRESS...")
        self.stage_title.configure(text="📡 STAGE 1: SEQUENTIAL TARGET RECONNAISSANCE IN PROGRESS...", text_color="#eab308")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("end", f"[*] QUEUED {len(targets)} TARGETS FOR SEQUENTIAL SCAN...\n\n")

        CyberAudioEngine.speak_tactical(f"Auto-pilot scanning initiated for {len(targets)} targets.")
        threading.Thread(target=self._run_queue_worker, args=(targets,), daemon=True).start()

    def _clean_domain(self, raw):
        d = raw.strip().lower()
        for prefix in ["https://", "http://"]:
            if d.startswith(prefix):
                d = d[len(prefix):]
        return d.split("/")[0].split(":")[0]

    def _run_queue_worker(self, targets):
        total = len(targets)
        for idx, raw_target in enumerate(targets, 1):
            if not self.is_running or not self.winfo_exists():
                return

            domain = self._clean_domain(raw_target)
            self.current_scan_domain = domain
            self.scan_progress = (idx, total)

            self._ui_status(f"STAGE 1 // SCANNING [{idx}/{total}]: {domain.upper()}", "#eab308")
            self._ui_log(f"[{idx}/{total}] ► Probing target: {domain}...")

            start_t = time.time()
            try:
                ip = ReconEngines.resolve_ip(domain) if hasattr(ReconEngines, "resolve_ip") else socket.gethostbyname(domain)
            except Exception:
                ip = "Unresolved"

            geo = {"country": "Unknown", "city": "Unknown", "cloud_provider": "Direct"}
            if hasattr(ReconEngines, "resolve_asn_and_geo"):
                try:
                    geo = ReconEngines.resolve_asn_and_geo(ip)
                except Exception:
                    pass

            waf = "None Detected"
            if hasattr(ReconEngines, "detect_waf"):
                try:
                    waf = ReconEngines.detect_waf(raw_target)
                except Exception:
                    pass

            ports = []
            if hasattr(ReconEngines, "scan_common_ports") and ip != "Unresolved":
                try:
                    ports = ReconEngines.scan_common_ports(ip)
                except Exception:
                    pass

            score = 100
            if ip == "Unresolved":
                score = 50
            if "None" in str(waf):
                score -= 15
            for p in ports:
                sev = p.get("severity", "Low")
                if sev in ["High", "Critical"]:
                    score -= 20
                elif sev == "Medium":
                    score -= 10
            score = max(10, score)

            if hasattr(ReconEngines, "calculate_security_grade"):
                grade = ReconEngines.calculate_security_grade(score).get("grade", "B")
            else:
                grade = "A" if score >= 85 else ("B" if score >= 70 else ("C" if score >= 55 else "D"))

            elapsed = round(time.time() - start_t, 2)

            entry = {
                "index": idx - 1,
                "total": total,
                "domain": domain,
                "ip": ip,
                "country": geo.get("country", "N/A"),
                "cloud": geo.get("cloud_provider", "Direct"),
                "waf": str(waf),
                "ports": ports,
                "score": score,
                "grade": grade,
                "duration": elapsed
            }
            self.results_list.append(entry)
            self._ui_log(f"    ✔ IP: {ip} | WAF: {str(waf)[:15]} | GRADE: {grade} ({score}/100)\n")
            CyberAudioEngine.play_target_blip()

        # Scanning Complete -> Now automatically transition to Stage 2: Topologies!
        self._ui_log("==========================================")
        self._ui_log("✔ ALL SCANS COMPLETE! GENERATING TOPOLOGIES...")
        self.is_running = False
        self.phase = "TOPOLOGY"

        if self.winfo_exists():
            self.after(0, self._build_all_topologies)

    def _build_all_topologies(self):
        self.stage_title.configure(text="🕸️ STAGE 2: MULTI-SITE TOPOLOGY MATRIX (HOVER NODES FOR DETAILS)", text_color="#00ff66")
        self._ui_status("STATUS: ALL TOPOLOGIES GENERATED // READY FOR AI BRIEF", "#00ff66")
        self.start_btn.configure(state="normal", text="▶ LAUNCH AUTO-PILOT SCAN")
        self.brief_all_btn.pack(side="left", padx=15)

        w = self.canvas.winfo_width() or 780
        h = self.canvas.winfo_height() or 560
        cols = 3
        cell_w = w / 3.0
        cell_h = h / 2.0

        self.constellations = []
        for entry in self.results_list:
            col = entry["index"] % cols
            row = entry["index"] // cols
            cx = cell_w * col + (cell_w / 2.0)
            cy = cell_h * row + (cell_h / 2.0)

            satellites = [
                {"label": f"IP: {entry['ip']}", "color": "#38bdf8", "info": f"{entry['domain']} -> IP {entry['ip']} ({entry['country']})"},
                {"label": f"WAF: {entry['waf'][:12]}", "color": "#a855f7", "info": f"WAF Shield: {entry['waf']}"},
                {"label": f"GRADE {entry['grade']}", "color": "#eab308" if entry["score"] < 80 else "#10b981", "info": f"Security Score: {entry['score']}/100 (Grade {entry['grade']})"}
            ]
            for p in entry["ports"][:3]:
                satellites.append({
                    "label": f"P:{p['port']}",
                    "color": "#ef4444" if p.get("severity") in ["High", "Critical"] else "#22d3ee",
                    "info": f"Open Port {p['port']} ({p['service']}) - Risk: {p.get('severity', 'Low')}"
                })

            sat_nodes = []
            radius = min(cell_w, cell_h) * 0.31
            for i, sat in enumerate(satellites):
                angle = (2 * math.pi * i) / len(satellites) - (math.pi / 2)
                sx = cx + radius * math.cos(angle)
                sy = cy + radius * math.sin(angle)
                sat_nodes.append({
                    "x": sx, "y": sy,
                    "label": sat["label"],
                    "color": sat["color"],
                    "info": sat["info"]
                })

            self.constellations.append({
                "cx": cx, "cy": cy,
                "domain": entry["domain"],
                "grade": entry["grade"],
                "info": f"ROOT: {entry['domain']} | IP: {entry['ip']} | GRADE: {entry['grade']}",
                "sats": sat_nodes
            })

        CyberAudioEngine.play_target_locked()
        CyberAudioEngine.speak_tactical("All target scans complete. Topologies generated.")

    def _animation_loop(self):
        if not self.winfo_exists():
            return

        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 780
        h = self.canvas.winfo_height() or 560

        if self.phase == "SCANNING":
            # Stage 1 Visual: Tactical Radar Sweep & Progress Bar
            cx, cy = w / 2.0, h / 2.0 - 20
            for r in [60, 120, 180]:
                self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#0a3d1d", width=1.5)
            self.canvas.create_line(cx - 190, cy, cx + 190, cy, fill="#062c14")
            self.canvas.create_line(cx, cy - 190, cx, cy + 190, fill="#062c14")

            rad = math.radians(self.radar_angle)
            sx = cx + 180 * math.cos(rad)
            sy = cy + 180 * math.sin(rad)
            self.canvas.create_line(cx, cy, sx, sy, fill="#00ff66", width=2.5)
            self.radar_angle = (self.radar_angle + 6) % 360

            idx, total = self.scan_progress
            self.canvas.create_text(cx, cy + 215, text=f"SCANNING TARGET [{idx}/{total}]: {self.current_scan_domain.upper()}", fill="#eab308", font=("Consolas", 13, "bold"))
            self.canvas.create_text(cx, cy + 240, text="TOPOLOGY MATRIX WILL AUTO-DEPLOY UPON COMPLETION...", fill="#34d399", font=("Consolas", 10))

        elif self.phase == "TOPOLOGY":
            # Stage 2 Visual: Multi-Site Spider-Web Constellations
            for web in self.constellations:
                cx, cy = web["cx"], web["cy"]
                if web["sats"]:
                    r = math.hypot(web["sats"][0]["x"] - cx, web["sats"][0]["y"] - cy)
                    self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#072913", dash=(2, 4))

                for sat in web["sats"]:
                    self.canvas.create_line(cx, cy, sat["x"], sat["y"], fill="#0d5c2b", width=1.2)
                    t = self.pulse_phase % 1.0
                    px = cx + (sat["x"] - cx) * t
                    py = cy + (sat["y"] - cy) * t
                    self.canvas.create_oval(px - 2, py - 2, px + 2, py + 2, fill="#00ff66", outline="")

                    self.canvas.create_oval(sat["x"] - 8, sat["y"] - 8, sat["x"] + 8, sat["y"] + 8, fill="#040d07", outline=sat["color"], width=1.5)
                    self.canvas.create_text(sat["x"], sat["y"] + 15, text=sat["label"], fill="#a7f3d0", font=("Consolas", 8))

                self.canvas.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, outline="#00ff66", width=1)
                self.canvas.create_oval(cx - 13, cy - 13, cx + 13, cy + 13, fill="#040d07", outline="#00ff66", width=2)
                self.canvas.create_text(cx, cy, text=web["grade"], fill="#00ff66", font=("Consolas", 9, "bold"))
                self.canvas.create_text(cx, cy + 26, text=web["domain"].upper(), fill="#ffffff", font=("Consolas", 9, "bold"))

            self.pulse_phase += 0.03

        else:
            self.canvas.create_text(w / 2.0, h / 2.0, text="[ CLICK 'LAUNCH AUTO-PILOT SCAN' TO INITIATE RECON ]", fill="#059669", font=("Consolas", 12, "bold"))

        self.after(45, self._animation_loop)

    def _on_canvas_hover(self, event):
        if self.phase != "TOPOLOGY":
            return
        for web in self.constellations:
            if math.hypot(event.x - web["cx"], event.y - web["cy"]) <= 20:
                self.hover_info.configure(text=web["info"], text_color="#00ff66")
                return
            for sat in web["sats"]:
                if math.hypot(event.x - sat["x"], event.y - sat["y"]) <= 12:
                    self.hover_info.configure(text=sat["info"], text_color=sat["color"])
                    return

    def _open_all_briefs_window(self):
        if not self.results_list:
            return

        brief_win = ctk.CTkToplevel(self)
        brief_win.title("SPECTER // CONSOLIDATED AI THREAT BRIEFINGS")
        brief_win.geometry("920x620")
        brief_win.configure(fg_color="#020804")
        brief_win.grab_set()

        hdr = ctk.CTkFrame(brief_win, height=45, fg_color="#010503", corner_radius=0)
        hdr.pack(fill="x", side="top")
        ctk.CTkLabel(hdr, text=f"🧠 CONSOLIDATED AI THREAT INTELLIGENCE ({len(self.results_list)} TARGETS)", font=("Consolas", 13, "bold"), text_color="#eab308").pack(side="left", padx=20)

        box = ctk.CTkTextbox(brief_win, font=("Consolas", 11), fg_color="#040d07", text_color="#a7f3d0", border_width=2, border_color="#00ff66")
        box.pack(fill="both", expand=True, padx=18, pady=15)

        ranked = sorted(self.results_list, key=lambda x: x["score"])
        lines = [
            "================================================================================",
            "  SPECTER EXECUTIVE MULTI-TARGET THREAT BRIEFING & RISK RANKING",
            "================================================================================\n"
        ]

        for rank, item in enumerate(ranked, 1):
            lines.append(f"  [RANK #{rank}] TARGET: {item['domain'].upper()}  |  GRADE: {item['grade']} ({item['score']}/100)")
            lines.append(f"  ├─ IP & HOSTING : {item['ip']} ({item['country']} - {item['cloud']})")
            lines.append(f"  ├─ PERIMETER WAF: {item['waf']}")
            if item["ports"]:
                p_str = ", ".join(f"{p['port']}/{p['service']}" for p in item["ports"])
                lines.append(f"  ├─ EXPOSED PORTS: {p_str}")
            else:
                lines.append("  ├─ EXPOSED PORTS: Filtered / Minimal Surface")

            if "None" in item["waf"]:
                lines.append("  └─ AI ADVISORY  : [ELEVATED] No edge WAF detected. Recommend deploying reverse-proxy WAF protection.\n")
            else:
                lines.append("  └─ AI ADVISORY  : [NOMINAL] Edge shield active. Maintain TLS and header hardening.\n")

        lines.append("================================================================================")
        box.insert("1.0", "\n".join(lines))
        box.configure(state="disabled")

    def _ui_log(self, text):
        if self.winfo_exists():
            self.after(0, lambda: (self.log_box.insert("end", text + "\n"), self.log_box.see("end")))

    def _ui_status(self, text, color):
        if self.winfo_exists():
            self.after(0, lambda: self.status_lbl.configure(text=text, text_color=color))

    def _on_close(self):
        self.is_running = False
        self.destroy()
