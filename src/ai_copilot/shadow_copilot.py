import customtkinter as ctk
import tkinter as tk
import math
import random
from ui.audio_effects import CyberAudioEngine


class ShadowAICopilotPage(ctk.CTkFrame):
    """
    SPECTER SHADOW-AI: Hollywood Cyber HUD Defensive Threat-Chain Visualizer,
    MITRE ATT&CK Framework Mapper, 3D Neural Core Sphere & Autonomous Co-Pilot.
    """
    def __init__(self, parent, on_next_brief_callback, on_dashboard_callback):
        super().__init__(parent, fg_color="#020806")
        self.on_next_brief_callback = on_next_brief_callback
        self.on_dashboard_callback = on_dashboard_callback

        self.mission_data = {}
        self.stages = []
        self.stage_hitboxes = []
        self.hovered_stage = None
        self.mitre_mappings = []

        self.pulse_offset = 0.0
        self.sphere_angle = 0.0
        self.neural_phase = 0.0
        self.is_active = False

        # ==========================================
        # 1. TOP CYBER COMMAND HEADER
        # ==========================================
        hdr = ctk.CTkFrame(self, height=46, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        self.hdr_title = ctk.CTkLabel(
            hdr,
            text="🤖 SHADOW-AI CO-PILOT // TARGET: STANDBY",
            font=("Consolas", 13, "bold"),
            text_color="#00ff88"
        )
        self.hdr_title.pack(side="left", padx=20)

        right_hdr = ctk.CTkFrame(hdr, fg_color="transparent")
        right_hdr.pack(side="right", padx=18)

        ctk.CTkLabel(
            right_hdr,
            text="● NEURAL CORE: 99.4% SYNC",
            font=("Consolas", 10, "bold"),
            text_color="#00e5ff"
        ).pack(side="left", padx=(0, 14))

        self.risk_badge = ctk.CTkLabel(
            right_hdr,
            text=" POSTURE: STANDBY ",
            font=("Consolas", 10, "bold"),
            text_color="#00ff88",
            fg_color="#041c13",
            corner_radius=4
        )
        self.risk_badge.pack(side="left", padx=4)

        # ==========================================
        # 2. BOTTOM TACTICAL ACTION BAR
        # ==========================================
        bottom = ctk.CTkFrame(self, height=54, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        ctk.CTkButton(
            bottom,
            text="🔊 VOICE TACTICAL BRIEF",
            font=("Consolas", 11, "bold"),
            fg_color="#041711",
            hover_color="#0a3326",
            text_color="#00ff88",
            border_width=1,
            border_color="#00ff88",
            width=205,
            height=36,
            corner_radius=6,
            command=self._speak_summary
        ).pack(side="left", padx=20)

        ctk.CTkLabel(
            bottom,
            text="◈ CLICK ANY HOLOGRAPHIC PIPELINE NODE TO STREAM STAGE INTEL",
            font=("Consolas", 9, "bold"),
            text_color="#00e5ff"
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            bottom,
            text="[ 🧠 AI THREAT BRIEFING ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#eab308",
            hover_color="#ca8a04",
            text_color="#020806",
            width=250,
            height=36,
            corner_radius=6,
            command=self._go_to_brief
        ).pack(side="right", padx=18)

        ctk.CTkButton(
            bottom,
            text="[ ⌂ MAIN DASHBOARD ]",
            font=("Consolas", 11, "bold"),
            fg_color="#041711",
            hover_color="#0a3326",
            text_color="#00ff88",
            border_width=1,
            border_color="#00ff88",
            width=175,
            height=36,
            corner_radius=6,
            command=self._go_dashboard
        ).pack(side="right", padx=6)
        # ==========================================
        # 3. TOP CHAMFERED 4-STAGE THREAT-CHAIN PIPELINE
        # ==========================================
        chain_frame = ctk.CTkFrame(
            self,
            height=210,
            fg_color="#030c09",
            corner_radius=8,
            border_width=1,
            border_color="#00ff88"
        )
        chain_frame.pack(fill="x", padx=18, pady=(10, 8))
        chain_frame.pack_propagate(False)

        c_hdr = ctk.CTkFrame(chain_frame, height=28, fg_color="#010604", corner_radius=6)
        c_hdr.pack(fill="x", padx=6, pady=(6, 2))
        c_hdr.pack_propagate(False)

        ctk.CTkLabel(
            c_hdr,
            text="◈ ANIMATED THREAT-CHAIN & DEFENSIVE CONTROL PIPELINE",
            font=("Consolas", 11, "bold"),
            text_color="#00ff88"
        ).pack(side="left", padx=10)

        ctk.CTkLabel(
            c_hdr,
            text="[ HOLOGRAPHIC KILL-CHAIN // CLICK STAGE NODE TO AUDIT ]",
            font=("Consolas", 9, "bold"),
            text_color="#00e5ff"
        ).pack(side="right", padx=10)

        self.chain_canvas = tk.Canvas(chain_frame, bg="#020806", highlightthickness=0)
        self.chain_canvas.pack(fill="both", expand=True, padx=10, pady=(2, 8))
        self.chain_canvas.bind("<Button-1>", self._on_chain_click)
        self.chain_canvas.bind("<Motion>", self._on_chain_hover)

        # ==========================================
        # 4. LOWER SPLIT: LEFT MITRE CARDS | RIGHT AI + 3D SPHERE
        # ==========================================
        lower_split = ctk.CTkFrame(self, fg_color="transparent")
        lower_split.pack(fill="both", expand=True, padx=18, pady=(2, 10))

        # Left Panel: MITRE ATT&CK Tactical Cards
        left_panel = ctk.CTkFrame(
            lower_split,
            width=455,
            fg_color="#030c09",
            corner_radius=8,
            border_width=1,
            border_color="#00e5ff"
        )
        left_panel.pack(side="left", fill="both", expand=False, padx=(0, 10))
        left_panel.pack_propagate(False)

        l_hdr = ctk.CTkFrame(left_panel, height=30, fg_color="#010604", corner_radius=6)
        l_hdr.pack(fill="x", padx=6, pady=(6, 6))
        l_hdr.pack_propagate(False)

        ctk.CTkLabel(
            l_hdr,
            text="◈ MITRE ATT&CK® TECHNIQUE CORRELATION",
            font=("Consolas", 11, "bold"),
            text_color="#00e5ff"
        ).pack(side="left", padx=10)

        self.mitre_count_lbl = ctk.CTkLabel(
            l_hdr,
            text="[0 MAPPED]",
            font=("Consolas", 9, "bold"),
            text_color="#00ff88"
        )
        self.mitre_count_lbl.pack(side="right", padx=10)

        self.mitre_scroll = ctk.CTkScrollableFrame(
            left_panel,
            fg_color="#010504",
            corner_radius=6,
            border_width=1,
            border_color="#0a3624"
        )
        self.mitre_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        # Right Panel: Interactive SHADOW-AI Co-Pilot Terminal + 3D Neural Sphere
        right_panel = ctk.CTkFrame(
            lower_split,
            fg_color="#030c09",
            corner_radius=8,
            border_width=1,
            border_color="#00ff88"
        )
        right_panel.pack(side="right", fill="both", expand=True)

        r_hdr = ctk.CTkFrame(right_panel, height=30, fg_color="#010604", corner_radius=6)
        r_hdr.pack(fill="x", padx=6, pady=(6, 6))
        r_hdr.pack_propagate(False)

        ctk.CTkLabel(
            r_hdr,
            text="◈ SHADOW-AI AUTONOMOUS BLUE-TEAM CO-PILOT TERMINAL",
            font=("Consolas", 11, "bold"),
            text_color="#eab308"
        ).pack(side="left", padx=10)

        ctk.CTkLabel(
            r_hdr,
            text="[SYNAPSE ENGINE v5.1]",
            font=("Consolas", 9, "bold"),
            text_color="#00e5ff"
        ).pack(side="right", padx=10)

        # Quick Tactical Prompt Chips
        chips_bar = ctk.CTkFrame(right_panel, fg_color="transparent")
        chips_bar.pack(fill="x", padx=10, pady=(2, 6))

        for label, prompt_cmd in (
            ("🛡️ Hardening Plan", "Generate priority hardening blueprint"),
            ("🔥 Firewall Rules", "Generate edge firewall and WAF rules"),
            ("🎯 Top Risk Analysis", "Analyze highest severity exposure"),
            ("📋 MITRE Mitigations", "Map MITRE ATT&CK defensive mitigations")
        ):
            ctk.CTkButton(
                chips_bar,
                text=label,
                font=("Consolas", 10, "bold"),
                fg_color="#041711",
                hover_color="#0a3326",
                text_color="#00ff88",
                border_width=1,
                border_color="#00ff88",
                height=26,
                corner_radius=5,
                command=lambda p=prompt_cmd: self._run_copilot_query(p)
            ).pack(side="left", padx=3)

        # Middle Console Split: Left = Chat Output | Right = 3D Neural Core Sphere
        console_split = ctk.CTkFrame(right_panel, fg_color="transparent")
        console_split.pack(fill="both", expand=True, padx=10, pady=(2, 8))

        self.chat_box = ctk.CTkTextbox(
            console_split,
            font=("Consolas", 11),
            fg_color="#010504",
            text_color="#d1fae5",
            border_width=1,
            border_color="#0a3624"
        )
        self.chat_box.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.chat_box.tag_config("sys", foreground="#00e5ff")
        self.chat_box.tag_config("op", foreground="#eab308")
        self.chat_box.tag_config("crit", foreground="#ef4444")
        self.chat_box.tag_config("ok", foreground="#00ff88")

        # 3D Holographic Neural Core HUD Box
        core_box = ctk.CTkFrame(
            console_split,
            width=185,
            fg_color="#010504",
            corner_radius=6,
            border_width=1,
            border_color="#00e5ff"
        )
        core_box.pack(side="right", fill="y")
        core_box.pack_propagate(False)

        ctk.CTkLabel(core_box, text="NEURAL CORE", font=("Consolas", 9, "bold"), text_color="#00e5ff").pack(pady=(6, 0))
        self.sphere_canvas = tk.Canvas(core_box, width=170, height=170, bg="#010504", highlightthickness=0)
        self.sphere_canvas.pack(pady=2)

        self.wave_canvas = tk.Canvas(core_box, width=160, height=34, bg="#010504", highlightthickness=0)
        self.wave_canvas.pack(pady=(2, 4))

        self.core_status_lbl = ctk.CTkLabel(
            core_box,
            text="HEURISTICS: ARMED\nMITRE SYNC: 100%",
            font=("Consolas", 8, "bold"),
            text_color="#00ff88",
            justify="center"
        )
        self.core_status_lbl.pack(pady=(0, 6))

        # Command Input Bar
        cmd_bar = ctk.CTkFrame(right_panel, fg_color="#020806", corner_radius=6, border_width=1, border_color="#0d3b29")
        cmd_bar.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(cmd_bar, text="SHADOW>", font=("Consolas", 11, "bold"), text_color="#00ff88").pack(side="left", padx=(10, 6), pady=6)
        self.cmd_entry = ctk.CTkEntry(
            cmd_bar,
            placeholder_text="Ask SHADOW-AI about hardening, WAF, ports, cookies, or MITRE controls...",
            font=("Consolas", 11),
            fg_color="#010504",
            border_width=0,
            text_color="#00ff88",
            height=32
        )
        self.cmd_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), pady=6)
        self.cmd_entry.bind("<Return>", lambda e: self._submit_entry())

        ctk.CTkButton(
            cmd_bar,
            text="⚡ EXECUTE",
            font=("Consolas", 11, "bold"),
            fg_color="#00ff88",
            hover_color="#00cc6e",
            text_color="#020806",
            width=105,
            height=32,
            corner_radius=5,
            command=self._submit_entry
        ).pack(side="right", padx=(0, 6), pady=6)
    def load_mission(self, mission_data):
        self.mission_data = mission_data or {}
        domain = self.mission_data.get("domain", "TARGET_ENTITY").upper()
        grade = self.mission_data.get("grade_info", {}).get("grade", "N/A")
        self.hdr_title.configure(text=f"🤖 SHADOW-AI CO-PILOT // TARGET: {domain}")
        self.risk_badge.configure(text=f" POSTURE: GRADE {grade} ")

        self._build_threat_model()
        self.is_active = True
        self._animate_all()
        CyberAudioEngine.play_target_locked()

    def _go_to_brief(self):
        self.is_active = False
        self.on_next_brief_callback(self.mission_data)

    def _go_dashboard(self):
        self.is_active = False
        self.on_dashboard_callback(self.mission_data)

    def _build_threat_model(self):
        data = self.mission_data
        domain = data.get("domain", "target.com")
        waf = data.get("waf", "None Detected")
        ports = data.get("open_services", [])
        cves = data.get("cves", [])
        takeovers = [t for t in data.get("takeover_findings", []) if t.get("status") == "DANGLING_VULNERABLE"]
        deep_hc = data.get("deep_header_cookie", {})
        missing_hdrs = deep_hc.get("missing_headers", [])
        cookie_issues = deep_hc.get("cookie_issues", [])

        s1_color = "#00e5ff"
        s1_sub = f"DNS/IP: {data.get('ip', 'Resolved')}"
        s1_load = 0.45

        is_edge_crit = bool(takeovers or len(ports) > 2)
        s2_color = "#ef4444" if is_edge_crit else ("#eab308" if "None" in str(waf) else "#00ff88")
        s2_sub = f"WAF: {str(waf)[:16]} | {len(ports)} Ports"
        s2_load = 0.88 if is_edge_crit else (0.62 if "None" in str(waf) else 0.28)

        has_app_risk = len(cves) > 0 or len(missing_hdrs) >= 3 or len(cookie_issues) > 0
        s3_color = "#ef4444" if cves else ("#eab308" if has_app_risk else "#00ff88")
        s3_sub = f"CVEs: {len(cves)} | Missing Hdrs: {len(missing_hdrs)}"
        s3_load = 0.92 if cves else (0.58 if has_app_risk else 0.25)

        s4_color = "#00ff88"
        s4_sub = "Zero-Trust & WAF Blueprint"
        s4_load = 1.0

        self.stages = [
            {"code": "STAGE 01", "title": "OSINT SURFACE", "sub": s1_sub, "color": s1_color, "load": s1_load, "query": "Analyze highest severity exposure"},
            {"code": "STAGE 02", "title": "PERIMETER EDGE", "sub": s2_sub, "color": s2_color, "load": s2_load, "query": "Generate edge firewall and WAF rules"},
            {"code": "STAGE 03", "title": "APP & SESSION", "sub": s3_sub, "color": s3_color, "load": s3_load, "query": "Generate priority hardening blueprint"},
            {"code": "STAGE 04", "title": "BLUE-TEAM SHIELD", "sub": s4_sub, "color": s4_color, "load": s4_load, "query": "Map MITRE ATT&CK defensive mitigations"},
        ]

        self.mitre_mappings = [
            ("T1595.002", "Active Scanning: Vulnerability Scanning", "Exposed perimeter services & banners observable externally.", "M1050 Exploit Protection / Firewall Filtering", 0.55, "#00e5ff"),
        ]
        if "None" in str(waf) or cves:
            self.mitre_mappings.append(
                ("T1190", "Exploit Public-Facing Application", "Unfiltered edge or unpatched server components increase Layer-7 risk.", "M1048 Application Isolation & Edge WAF", 0.85, "#ef4444")
            )
        if missing_hdrs or cookie_issues:
            self.mitre_mappings.append(
                ("T1539", "Steal Web Session Cookie", "Missing CSP, HSTS, or HttpOnly/Secure cookie flags weaken session defense.", "M1054 Software Configuration Hardening", 0.68, "#eab308")
            )
        if takeovers:
            self.mitre_mappings.append(
                ("T1584.001", "Compromise Infrastructure: Domains", "Dangling cloud CNAME records allow unauthorized subdomain claiming.", "M1031 Network Intrusion Prevention / DNS Hygiene", 0.94, "#ef4444")
            )
        mail = data.get("mail_info", {})
        if mail and (not mail.get("spf_found") or not mail.get("dmarc_found")):
            self.mitre_mappings.append(
                ("T1566.002", "Phishing: Spearphishing Link / Spoofing", "Missing SPF/DMARC records allow domain spoofing in email campaigns.", "M1054 Enforce DMARC p=reject & SPF -all", 0.62, "#eab308")
            )

        self.mitre_count_lbl.configure(text=f"[{len(self.mitre_mappings)} MAPPED]")

        # Render Interactive MITRE Tactical Cards with Severity Bars
        for child in self.mitre_scroll.winfo_children():
            child.destroy()

        for tid, tname, reason, mitigation, sev_val, col in self.mitre_mappings:
            card = ctk.CTkFrame(
                self.mitre_scroll,
                fg_color="#030c09",
                corner_radius=6,
                border_width=1,
                border_color=col
            )
            card.pack(fill="x", padx=4, pady=5)

            top_r = ctk.CTkFrame(card, fg_color="transparent")
            top_r.pack(fill="x", padx=8, pady=(6, 2))

            ctk.CTkLabel(top_r, text=f"[{tid}] {tname}", font=("Consolas", 10, "bold"), text_color=col).pack(side="left")
            ctk.CTkLabel(top_r, text=f"{int(sev_val * 100)}%", font=("Consolas", 9, "bold"), text_color=col).pack(side="right")

            pbar = ctk.CTkProgressBar(card, height=5, corner_radius=2, fg_color="#010504", progress_color=col)
            pbar.pack(fill="x", padx=8, pady=(0, 4))
            pbar.set(sev_val)

            ctk.CTkLabel(
                card,
                text=f"├─ Exposure   : {reason}\n└─ Mitigation : {mitigation}",
                font=("Consolas", 9),
                text_color="#a7f3d0",
                justify="left",
                wraplength=395
            ).pack(anchor="w", padx=8, pady=(0, 6))

            # Click card to query SHADOW-AI about that MITRE ID
            for w in card.winfo_children():
                w.bind("<Button-1>", lambda e, t=tid: self._run_copilot_query(f"Map MITRE ATT&CK mitigation for {t}"))

        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.insert("end", f"[SHADOW-AI ONLINE] Neural telemetry ingested for {domain}.\n", "sys")
        self.chat_box.insert("end", f"[*] Correlated {len(self.mitre_mappings)} MITRE ATT&CK techniques across 4 defensive stages.\n", "ok")
        self.chat_box.insert("end", "[*] Click any holographic stage node, MITRE card, or tactical chip below.\n", "sys")
        self.chat_box.insert("end", "-" * 64 + "\n\n", "sys")
        self.chat_box.configure(state="disabled")
    def _animate_neural_sphere(self):
        c = self.sphere_canvas
        c.delete("all")
        cx, cy = 85, 85
        r_main = 62

        # Outer tactical ticks
        for deg in range(0, 360, 20):
            rad = math.radians(deg)
            x1 = cx + (r_main + 6) * math.cos(rad)
            y1 = cy + (r_main + 6) * math.sin(rad)
            x2 = cx + (r_main + 11) * math.cos(rad)
            y2 = cy + (r_main + 11) * math.sin(rad)
            c.create_line(x1, y1, x2, y2, fill="#0d4d34", width=1)

        # Outer & Inner rotating scanner arcs
        c.create_arc(cx - r_main, cy - r_main, cx + r_main, cy + r_main, start=self.sphere_angle, extent=85, outline="#00e5ff", width=2, style="arc")
        c.create_arc(cx - r_main, cy - r_main, cx + r_main, cy + r_main, start=self.sphere_angle + 180, extent=85, outline="#00ff88", width=2, style="arc")

        # 3D Wireframe Gyroscope Ellipses
        for tilt in (0.35, 0.72):
            rx = r_main * 0.82
            ry = rx * abs(math.sin(math.radians(self.sphere_angle) + tilt * 2.5)) + 10
            c.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, outline="#00e5ff" if tilt < 0.5 else "#00ff88", width=1.2)

        # Glowing Core
        c.create_oval(cx - 18, cy - 18, cx + 18, cy + 18, fill="#041c13", outline="#00ff88", width=1.5)
        c.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, fill="#00e5ff", outline="")
        self.sphere_angle = (self.sphere_angle + 3.2) % 360

        # Equalizer Bars below sphere
        wc = self.wave_canvas
        wc.delete("all")
        for i in range(0, 160, 6):
            amp = abs(math.sin((i * 0.14) + self.neural_phase)) * 26 + 4
            y0 = (34 - amp) / 2
            col = "#00e5ff" if (i // 6) % 3 == 0 else "#00ff88"
            wc.create_rectangle(i, y0, i + 4, y0 + amp, fill=col, outline="")
        self.neural_phase += 0.32

    def _draw_chamfered_box(self, canvas, x0, y0, x1, y1, cut, fill_col, border_col, width=1.8):
        pts = [
            x0 + cut, y0,
            x1 - cut, y0,
            x1, y0 + cut,
            x1, y1 - cut,
            x1 - cut, y1,
            x0 + cut, y1,
            x0, y1 - cut,
            x0, y0 + cut
        ]
        canvas.create_polygon(pts, fill=fill_col, outline=border_col, width=width)

    def _animate_all(self):
        if not self.is_active or not self.winfo_exists():
            return

        self._animate_neural_sphere()
        self.chain_canvas.delete("all")
        w = self.chain_canvas.winfo_width() or 1160
        h = self.chain_canvas.winfo_height() or 150

        for gx in range(0, w, 40):
            self.chain_canvas.create_line(gx, 0, gx, h, fill="#041710")
        for gy in range(0, h, 36):
            self.chain_canvas.create_line(0, gy, w, gy, fill="#041710")

        if not self.stages:
            return

        count = len(self.stages)
        margin_x = 140
        step_x = (w - 2 * margin_x) / max(1, count - 1)
        cy = h / 2.0

        coords = []
        self.stage_hitboxes = []
        for idx, st in enumerate(self.stages):
            cx = margin_x + idx * step_x
            coords.append((cx, cy, st))
            self.stage_hitboxes.append((cx - 96, cy - 48, cx + 96, cy + 48, st))

        for i in range(len(coords) - 1):
            x1, y1, _ = coords[i]
            x2, y2, _ = coords[i + 1]
            sx, ex = x1 + 96, x2 - 96
            self.chain_canvas.create_line(sx, y1 - 4, ex, y2 - 4, fill="#0b4d32", width=2)
            self.chain_canvas.create_line(sx, y1 + 4, ex, y2 + 4, fill="#073322", width=1.5)

            for offset in (0.0, 0.5):
                t = ((self.pulse_offset + offset) % 1.0)
                px = sx + (ex - sx) * t
                p_col = "#00e5ff" if offset > 0 else "#00ff88"
                py = y1 - 4 if offset > 0 else y1 + 4
                self.chain_canvas.create_oval(px - 3.5, py - 3.5, px + 3.5, py + 3.5, fill=p_col, outline="")

        for cx, cy, st in coords:
            col = st["color"]
            is_hov = (self.hovered_stage == st)
            bw, bh = 96, 48
            x0, y0, x1, y1 = cx - bw, cy - bh, cx + bw, cy + bh

            self._draw_chamfered_box(
                self.chain_canvas, x0, y0, x1, y1, cut=11,
                fill_col="#061c14" if is_hov else "#030c09",
                border_col="#00e5ff" if is_hov else col,
                width=2.2 if is_hov else 1.6
            )

            self.chain_canvas.create_text(cx, cy - 26, text=st["code"], fill=col, font=("Consolas", 9, "bold"))
            self.chain_canvas.create_text(cx, cy - 8, text=st["title"], fill="#ffffff", font=("Consolas", 10, "bold"))
            self.chain_canvas.create_text(cx, cy + 10, text=st["sub"], fill="#a7f3d0", font=("Consolas", 8))

            bar_w = 148
            bx0 = cx - (bar_w / 2)
            by0 = cy + 26
            self.chain_canvas.create_rectangle(bx0, by0, bx0 + bar_w, by0 + 5, fill="#010504", outline="#0d3b29")
            fill_w = bar_w * st.get("load", 0.5)
            self.chain_canvas.create_rectangle(bx0, by0, bx0 + fill_w, by0 + 5, fill=col, outline="")

        self.pulse_offset += 0.025
        self.after(45, self._animate_all)

    def _on_chain_hover(self, event):
        found = None
        for x0, y0, x1, y1, st in self.stage_hitboxes:
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                found = st
                break
        self.hovered_stage = found
        self.chain_canvas.configure(cursor="hand2" if found else "")

    def _on_chain_click(self, event):
        for x0, y0, x1, y1, st in self.stage_hitboxes:
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                self._run_copilot_query(st["query"])
                break

    def _submit_entry(self):
        q = self.cmd_entry.get().strip()
        if not q:
            return
        self.cmd_entry.delete(0, "end")
        self._run_copilot_query(q)

    def _run_copilot_query(self, query):
        CyberAudioEngine.play_target_blip()
        q_low = query.lower()
        data = self.mission_data
        domain = data.get("domain", "target.com")
        ports = data.get("open_services", [])
        deep_hc = data.get("deep_header_cookie", {})
        nginx_fix = deep_hc.get("nginx_hardening_block", "").strip()
        takeovers = [t for t in data.get("takeover_findings", []) if t.get("status") == "DANGLING_VULNERABLE"]

        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", f"OPERATOR> {query}\n", "op")
        self.chat_box.insert("end", "SHADOW-AI>\n", "sys")

        if "firewall" in q_low or "waf" in q_low or "port" in q_low:
            self.chat_box.insert("end", f"  [PERIMETER FIREWALL & WAF POLICY FOR {domain.upper()}]\n", "ok")
            if ports:
                p_nums = ", ".join(str(p["port"]) for p in ports)
                self.chat_box.insert("end", f"  • Detected open TCP ports: {p_nums}.\n", "crit")
                self.chat_box.insert("end", "  • Restrict inbound traffic to 80/443 from CDN/WAF edge IP ranges only.\n")
                self.chat_box.insert("end", "  • Deny direct origin IP access at cloud security-group level.\n")
            else:
                self.chat_box.insert("end", "  • No high-risk non-web ports exposed. Maintain default-deny inbound ACLs.\n", "ok")
            if nginx_fix:
                self.chat_box.insert("end", "\n  [NGINX EDGE HARDENING RULES]\n", "sys")
                for line in nginx_fix.splitlines():
                    self.chat_box.insert("end", f"    {line}\n", "ok")

        elif "mitre" in q_low or "technique" in q_low:
            self.chat_box.insert("end", "  [MITRE ATT&CK DEFENSIVE CONTROL MATRIX]\n", "sys")
            for tid, tname, _, mitigation, _, _ in self.mitre_mappings:
                self.chat_box.insert("end", f"  • [{tid}] {tname} -> Apply {mitigation}\n", "ok")

        elif "risk" in q_low or "highest" in q_low or "priority" in q_low:
            self.chat_box.insert("end", f"  [TOP PRIORITY RISK TRIAGE FOR {domain.upper()}]\n", "sys")
            if takeovers:
                first_tk = next(iter(takeovers))
                self.chat_box.insert("end", f"  1. CRITICAL: Remove dangling CNAME on {first_tk['subdomain']} -> {first_tk['cname_target']}.\n", "crit")
            if data.get("cves"):
                self.chat_box.insert("end", f"  2. HIGH: Patch {len(data['cves'])} correlated CVE exposures on server stack ({data.get('server', 'Unknown')}).\n", "crit")
            if deep_hc.get("missing_headers"):
                self.chat_box.insert("end", f"  3. MEDIUM: Add {len(deep_hc['missing_headers'])} missing HTTP security headers (CSP/HSTS/XFO).\n", "op")
            if not (takeovers or data.get("cves") or deep_hc.get("missing_headers")):
                self.chat_box.insert("end", "  • No critical perimeter exposures found. Maintain continuous watchlist monitoring.\n", "ok")

        else:
            self.chat_box.insert("end", f"  [AUTONOMOUS HARDENING BLUEPRINT FOR {domain.upper()}]\n", "sys")
            self.chat_box.insert("end", "  1. Enforce TLS 1.3 + HSTS (max-age=31536000; includeSubDomains; preload).\n", "ok")
            self.chat_box.insert("end", "  2. Deploy strict Content-Security-Policy (CSP) & X-Frame-Options: DENY.\n", "ok")
            self.chat_box.insert("end", "  3. Set Secure, HttpOnly, and SameSite=Strict flags on all session cookies.\n", "ok")
            self.chat_box.insert("end", "  4. Route public DNS through an active Layer-7 WAF with bot/rate-limit rules.\n", "ok")

        self.chat_box.insert("end", "\n" + "-" * 64 + "\n\n", "sys")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def _speak_summary(self):
        domain = self.mission_data.get("domain", "target")
        grade = self.mission_data.get("grade_info", {}).get("grade", "B")
        CyberAudioEngine.speak_tactical(
f"Shadow AI tactical brief for {domain}. Security posture grade {grade}. "
f"{len(self.mitre_mappings)} MITRE ATT&CK vectors mapped. Priority edge WAF and header hardening recommended."
)
