import customtkinter as ctk
import tkinter as tk
import math
import random
from ui.audio_effects import CyberAudioEngine


class AIThreatBriefPage(ctk.CTkFrame):
    """
    Hollywood Cyber-Warfare AI Threat Briefing with 3D Threat Orbit Globe,
    Interactive Node Lock-On, Tabbed Tactical Matrix & Typewriter Hacker Terminal.
    """
    def __init__(self, parent, on_dashboard_callback):
        super().__init__(parent, fg_color="#020806")
        self.on_dashboard_callback = on_dashboard_callback
        self.mission_data = {}
        self.top_vector_summary = ""
        self.nginx_snippet_text = ""

        self.globe_angle = 0.0
        self.voice_phase = 0.0
        self.base_score = 0
        self.base_grade = "C"
        self.is_patched = False
        self.is_active = False

        self.vectors_data = []
        self.remediations_data = []
        self.selected_vec_idx = 0
        self.active_tab = "VECTORS"
        self.stream_queue = []
        self.is_streaming = False

        # ==========================================
        # 1. TOP CYBER COMMAND HEADER
        # ==========================================
        hdr = ctk.CTkFrame(self, height=46, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        self.hdr_title = ctk.CTkLabel(
            hdr,
            text="🧠 AI THREAT BRIEFING // ENTITY: TARGET",
            font=("Consolas", 13, "bold"),
            text_color="#00ff88"
        )
        self.hdr_title.pack(side="left", padx=20)

        right_hdr = ctk.CTkFrame(hdr, fg_color="transparent")
        right_hdr.pack(side="right", padx=18)

        self.sim_status_lbl = ctk.CTkLabel(
            right_hdr,
            text="● STATE: LIVE EXPOSURE",
            font=("Consolas", 10, "bold"),
            text_color="#ef4444"
        )
        self.sim_status_lbl.pack(side="left", padx=(0, 14))

        self.hdr_posture = ctk.CTkLabel(
            right_hdr,
            text=" POSTURE: GRADE N/A ",
            font=("Consolas", 10, "bold"),
            text_color="#eab308",
            fg_color="#041711",
            corner_radius=4
        )
        self.hdr_posture.pack(side="left", padx=4)

        # ==========================================
        # 2. BOTTOM TACTICAL CONTROL BAR
        # ==========================================
        bottom = ctk.CTkFrame(self, height=54, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        ctk.CTkButton(
            bottom,
            text="🔊 REPLAY VOICE BRIEF",
            font=("Consolas", 11, "bold"),
            fg_color="#041711",
            hover_color="#0a3326",
            text_color="#00ff88",
            border_width=1,
            border_color="#00ff88",
            width=190,
            height=36,
            corner_radius=6,
            command=self._speak_briefing
        ).pack(side="left", padx=(20, 8))

        self.sim_patch_btn = ctk.CTkButton(
            bottom,
            text="⚡ SIMULATE HARDENING PATCH",
            font=("Consolas", 11, "bold"),
            fg_color="#00e5ff",
            hover_color="#0284c7",
            text_color="#020806",
            width=245,
            height=36,
            corner_radius=6,
            command=self._toggle_patch_simulation
        )
        self.sim_patch_btn.pack(side="left", padx=6)

        ctk.CTkButton(
            bottom,
            text="[ ⌂ RETURN TO MAIN DASHBOARD ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff88",
            hover_color="#00cc6e",
            text_color="#020806",
            width=285,
            height=36,
            corner_radius=6,
            command=self._go_to_dashboard
        ).pack(side="right", padx=20)
        # ==========================================
        # 3. MAIN 2-COLUMN CYBER-WARFARE WORKSPACE
        # ==========================================
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.pack(fill="both", expand=True, padx=16, pady=10)

        # --- LEFT COLUMN: 3D HOLOGRAPHIC THREAT GLOBE & REACTOR ---
        left_col = ctk.CTkFrame(
            workspace,
            width=345,
            fg_color="#030c09",
            corner_radius=8,
            border_width=1,
            border_color="#00e5ff"
        )
        left_col.pack(side="left", fill="y", padx=(0, 12))
        left_col.pack_propagate(False)

        l_hdr = ctk.CTkFrame(left_col, height=30, fg_color="#010604", corner_radius=6)
        l_hdr.pack(fill="x", padx=6, pady=(6, 4))
        l_hdr.pack_propagate(False)
        ctk.CTkLabel(l_hdr, text="◈ 3D THREAT ORBIT & POSTURE CORE", font=("Consolas", 10, "bold"), text_color="#00e5ff").pack(side="left", padx=8)

        self.globe_canvas = tk.Canvas(left_col, width=325, height=285, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.globe_canvas.pack(padx=10, pady=(4, 8))

        # Live Score & Tier Banner inside Left Column
        score_box = ctk.CTkFrame(left_col, fg_color="#020806", corner_radius=6, border_width=1, border_color="#0d3b29")
        score_box.pack(fill="x", padx=10, pady=(0, 8))

        self.lbl_big_grade = ctk.CTkLabel(score_box, text="GRADE C // 60/100", font=("Consolas", 16, "bold"), text_color="#eab308")
        self.lbl_big_grade.pack(pady=(8, 2))

        self.score_bar = ctk.CTkProgressBar(score_box, height=8, corner_radius=4, fg_color="#010504", progress_color="#eab308")
        self.score_bar.pack(fill="x", padx=14, pady=(2, 6))
        self.score_bar.set(0.6)

        self.lbl_infra_compact = ctk.CTkLabel(
            score_box,
            text="IP: - | SERVER: -\nWAF: None Detected",
            font=("Consolas", 9, "bold"),
            text_color="#a7f3d0",
            justify="center"
        )
        self.lbl_infra_compact.pack(pady=(0, 8))

        # Voice Waveform Equalizer at bottom of Left Column
        ctk.CTkLabel(left_col, text="◈ AI VOICE SYNTHESIS STREAM", font=("Consolas", 9, "bold"), text_color="#00ff88").pack(anchor="w", padx=12)
        self.voice_canvas = tk.Canvas(left_col, width=320, height=46, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.voice_canvas.pack(padx=10, pady=(4, 10), fill="both", expand=True)
        # --- RIGHT COLUMN: INTERACTIVE CYBER-WARFARE CONSOLE ---
        right_col = ctk.CTkFrame(
            workspace,
            fg_color="#030c09",
            corner_radius=8,
            border_width=1,
            border_color="#00ff88"
        )
        right_col.pack(side="right", fill="both", expand=True)

        # Top Tactical Bar with Mode Switcher Tabs
        r_hdr = ctk.CTkFrame(right_col, height=38, fg_color="#010604", corner_radius=6)
        r_hdr.pack(fill="x", padx=6, pady=(6, 6))
        r_hdr.pack_propagate(False)

        self.tab_btns = {}
        for t_key, t_lbl in (
            ("VECTORS", "⚡ ATTACK VECTORS & PAYLOADS"),
            ("DEFENSE", "🛡️ DEFENSE BLUEPRINT"),
            ("CONFIG", "🔧 NGINX / WAF CONFIG")
        ):
            btn = ctk.CTkButton(
                r_hdr,
                text=t_lbl,
                font=("Consolas", 10, "bold"),
                height=26,
                corner_radius=4,
                fg_color="#00ff88" if t_key == "VECTORS" else "#041711",
                text_color="#020806" if t_key == "VECTORS" else "#94a3b8",
                hover_color="#0a3326",
                command=lambda k=t_key: self._switch_tab(k)
            )
            btn.pack(side="left", padx=(6, 2), pady=6)
            self.tab_btns[t_key] = btn

        self.copy_cfg_btn = ctk.CTkButton(
            r_hdr,
            text="📋 COPY CONFIG",
            font=("Consolas", 9, "bold"),
            fg_color="#041711",
            hover_color="#0a3326",
            text_color="#00e5ff",
            border_width=1,
            border_color="#00e5ff",
            width=110,
            height=26,
            corner_radius=4,
            command=self._copy_nginx_config
        )
        self.copy_cfg_btn.pack(side="right", padx=8, pady=6)

        # Upper Dynamic Matrix Panel (Changes based on selected tab)
        self.matrix_scroll = ctk.CTkScrollableFrame(
            right_col,
            height=245,
            fg_color="#010504",
            corner_radius=6,
            border_width=1,
            border_color="#0a3624"
        )
        self.matrix_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Lower Live Cyber-Crime Decryption & Exploit Terminal
        term_hdr = ctk.CTkFrame(right_col, height=26, fg_color="#010604", corner_radius=5)
        term_hdr.pack(fill="x", padx=8, pady=(0, 3))
        term_hdr.pack_propagate(False)

        ctk.CTkLabel(
            term_hdr,
            text="◈ LIVE EXPLOIT & REMEDIATION DECRYPTION STREAM",
            font=("Consolas", 9, "bold"),
            text_color="#00e5ff"
        ).pack(side="left", padx=8)

        self.live_hex_lbl = ctk.CTkLabel(
            term_hdr,
            text="0x7F 0x45 0x4C 0x46 // STREAM ACTIVE",
            font=("Consolas", 8, "bold"),
            text_color="#00ff88"
        )
        self.live_hex_lbl.pack(side="right", padx=8)

        self.hacker_terminal = ctk.CTkTextbox(
            right_col,
            height=175,
            font=("Consolas", 10),
            fg_color="#010403",
            text_color="#00ff88",
            border_width=1,
            border_color="#00ff88"
        )
        self.hacker_terminal.pack(fill="x", padx=8, pady=(0, 8))

        self.hacker_terminal.tag_config("crit", foreground="#ef4444")
        self.hacker_terminal.tag_config("warn", foreground="#f59e0b")
        self.hacker_terminal.tag_config("sys", foreground="#00e5ff")
        self.hacker_terminal.tag_config("ok", foreground="#00ff88")
    def load_briefing(self, mission_data):
        self.mission_data = mission_data or {}
        domain = self.mission_data.get("domain", "TARGET").upper()
        grade_info = self.mission_data.get("grade_info", {})
        self.base_grade = grade_info.get("grade", "C")
        self.base_score = self.mission_data.get("score", 60)
        self.is_patched = False
        self.selected_vec_idx = 0
        self.active_tab = "VECTORS"

        self.hdr_title.configure(text=f"🧠 AI THREAT BRIEFING // ENTITY: {domain}")
        self.sim_patch_btn.configure(text="⚡ SIMULATE HARDENING PATCH", fg_color="#00e5ff")
        self.sim_status_lbl.configure(text="● STATE: LIVE EXPOSURE", text_color="#ef4444")

        self._generate_briefing()
        self._switch_tab("VECTORS")
        self.is_active = True
        self._animate_war_room()

    def _go_to_dashboard(self):
        self.is_active = False
        self.on_dashboard_callback(self.mission_data)

    def _switch_tab(self, tab_key):
        self.active_tab = tab_key
        for k, btn in self.tab_btns.items():
            if k == tab_key:
                btn.configure(fg_color="#00ff88", text_color="#020806")
            else:
                btn.configure(fg_color="#041711", text_color="#94a3b8")
        CyberAudioEngine.play_target_blip()
        self._render_matrix_panel()

    def _copy_nginx_config(self):
        if self.nginx_snippet_text:
            self.clipboard_clear()
            self.clipboard_append(self.nginx_snippet_text)
            self.copy_cfg_btn.configure(text="✔ COPIED")
            CyberAudioEngine.play_target_blip()
            self.after(1500, lambda: self.copy_cfg_btn.configure(text="📋 COPY CONFIG"))

    def _toggle_patch_simulation(self):
        self.is_patched = not self.is_patched
        CyberAudioEngine.play_target_locked()
        if self.is_patched:
            self.sim_patch_btn.configure(text="↺ REVERT TO RAW SCAN", fg_color="#eab308")
            self.sim_status_lbl.configure(text="● STATE: HARDENING SIMULATED", text_color="#00ff88")
            CyberAudioEngine.speak_tactical("Hardening patch simulation engaged. Attack vectors neutralized. Projected posture Grade A plus.")
            self._queue_terminal_stream([
                ("[SYS] INITIATING AUTONOMOUS EDGE HARDENING SIMULATION...", "sys"),
                ("[OK]  DEPLOYING LAYER-7 WAF + STRICT HSTS/CSP HEADERS...", "ok"),
                ("[OK]  NEUTRALIZING ALL EXPOSED ATTACK VECTORS -> POSTURE GRADE A+ (98/100)", "ok")
            ])
        else:
            self.sim_patch_btn.configure(text="⚡ SIMULATE HARDENING PATCH", fg_color="#00e5ff")
            self.sim_status_lbl.configure(text="● STATE: LIVE EXPOSURE", text_color="#ef4444")
            self._select_vector(self.selected_vec_idx)
        self._render_matrix_panel()

    def _generate_briefing(self):
        data = self.mission_data
        domain = data.get("domain", "target.com")
        ip = data.get("ip", "Unresolved")
        waf = data.get("waf", "None Detected")
        server = data.get("server", "Hidden")
        ports = data.get("open_services", [])
        cves = data.get("cves", [])

        self.lbl_infra_compact.configure(text=f"IP: {ip} | SERVER: {server}\nWAF: {waf}")

        vectors = []
        remediations = []

        if "None" in str(waf) or not waf:
            vectors.append({
                "sev": "HIGH", "col": "#ef4444", "ratio": 0.85,
                "title": "UNFILTERED PERIMETER EXPOSURE",
                "mitre": "T1190 // EXPLOIT PUBLIC-FACING APP",
                "payload": f"GET /?id=1' OR '1'='1 HTTP/1.1 | Host: {domain} -> 200 OK (NO WAF BLOCK)",
                "desc": "No active Web Application Firewall detected at the edge. Direct origin IP is exposed to automated injection payloads."
            })
            remediations.append("Deploy an edge reverse-proxy WAF (Cloudflare, AWS WAF, or Imperva) and restrict origin firewall rules.")
        else:
            vectors.append({
                "sev": "LOW", "col": "#00ff88", "ratio": 0.25,
                "title": "EDGE WAF SHIELD ACTIVE",
                "mitre": "M1048 // EDGE APPLICATION ISOLATION",
                "payload": f"PROBE: SQLi/XSS Vector -> 403 FORBIDDEN ({waf})",
                "desc": f"Perimeter is protected by {waf}, filtering automated Layer-7 probing."
            })

        high_ports = [p for p in ports if p.get("severity") in ("High", "Critical", "Medium")]
        if high_ports:
            p_list = ", ".join(f"{p['port']}/{p['service']}" for p in high_ports)
            vectors.append({
                "sev": "ELEVATED", "col": "#f59e0b", "ratio": 0.72,
                "title": "EXPOSED ATTACK SURFACE PORTS",
                "mitre": "T1046 // NETWORK SERVICE DISCOVERY",
                "payload": f"SYN-SCAN {ip} -> OPEN: {p_list}",
                "desc": f"Active listening services detected on: {p_list}. Increases credential brute-force and lateral movement risk."
            })
            remediations.append("Enforce strict security-group ACLs, disable legacy cleartext HTTP/FTP services, and tunnel admin interfaces via VPN.")

        mail = data.get("mail_info", {})
        if mail and (not mail.get("spf_found") or not mail.get("dmarc_found")):
            vectors.append({
                "sev": "MEDIUM", "col": "#eab308", "ratio": 0.60,
                "title": "DOMAIN SPOOFING & PHISHING VECTOR",
                "mitre": "T1566.002 // SPEARPHISHING LINK",
                "payload": f"DIG TXT _dmarc.{domain} -> NXDOMAIN / NO REJECT POLICY",
                "desc": "Missing or unenforced SPF/DMARC DNS records allow threat actors to forge executive emails originating from this domain."
            })
            remediations.append("Publish strict SPF (-all) and DMARC (p=reject) TXT records in authoritative DNS.")

        if cves:
            vectors.append({
                "sev": "CRITICAL", "col": "#ef4444", "ratio": 0.95,
                "title": "KNOWN CVE FINGERPRINT CORRELATION",
                "mitre": "T1203 // EXPLOITATION FOR CLIENT/SERVER",
                "payload": f"BANNER MATCH: {server} -> {len(cves)} KNOWN CVEs IDENTIFIED",
                "desc": f"{len(cves)} historical vulnerabilities matched against detected software stack ({server}). Immediate patch verification required."
            })
            remediations.append("Upgrade web server and CMS packages to latest vendor-patched releases and strip version banners.")

        takeovers = [t for t in data.get("takeover_findings", []) if t.get("status") == "DANGLING_VULNERABLE"]
        if takeovers:
            t_subs = ", ".join(t["subdomain"] for t in takeovers[:3])
            first_tk = next(iter(takeovers))
            vectors.append({
                "sev": "CRITICAL", "col": "#ef4444", "ratio": 0.96,
                "title": "DANGLING CLOUD CNAME TAKEOVER",
                "mitre": "T1584.001 // COMPROMISE INFRASTRUCTURE",
                "payload": f"CNAME {first_tk['subdomain']} -> {first_tk['cname_target']} [UNCLAIMED]",
                "desc": f"Unclaimed cloud endpoints detected on: {t_subs}. External parties could claim the orphaned service target."
            })
            remediations.append(first_tk["remediation"])

        deep_hc = data.get("deep_header_cookie", {})
        missing_hdrs = deep_hc.get("missing_headers", [])
        cookie_issues = deep_hc.get("cookie_issues", [])
        if missing_hdrs:
            h_names = ", ".join(h["header"] for h in missing_hdrs[:4])
            vectors.append({
                "sev": "MEDIUM", "col": "#00e5ff", "ratio": 0.55,
                "title": "MISSING HTTP DEFENSE HEADERS",
                "mitre": "T1185 // BROWSER SESSION HIJACKING",
                "payload": f"HTTP/1.1 200 OK -> OMITTED: {h_names}",
                "desc": f"Target response omits {len(missing_hdrs)} security headers ({h_names}), increasing clickjacking and XSS exposure."
            })
            remediations.append("Inject strict HSTS, CSP, X-Frame-Options, and X-Content-Type-Options directives at the reverse-proxy layer.")

        if cookie_issues:
            c_names = ", ".join(f"{c['cookie_name']} ({'/'.join(c['missing_flags'])})" for c in cookie_issues[:3])
            vectors.append({
                "sev": "MEDIUM", "col": "#00e5ff", "ratio": 0.52,
                "title": "INSECURE SESSION COOKIE FLAGS",
                "mitre": "T1539 // STEAL WEB SESSION COOKIE",
                "payload": f"Set-Cookie: {c_names} [FLAG MISSING]",
                "desc": f"Cookies missing protective attributes: {c_names}. Session tokens may be exposed to scripts."
            })
            remediations.append("Set Secure, HttpOnly, and SameSite=Lax/Strict attributes on all session cookies.")

        if not vectors:
            vectors.append({
                "sev": "NOMINAL", "col": "#00ff88", "ratio": 0.20,
                "title": "HARDENED PERIMETER POSTURE",
                "mitre": "M1050 // EXPLOIT PROTECTION VERIFIED",
                "payload": f"AUDIT {domain} -> ALL BASELINE CHECKS PASSED",
                "desc": "Target demonstrates strong baseline configuration with minimal passive attack surface leakage."
            })
            remediations.append("Continue periodic attack-surface monitoring and automated TLS certificate rotation.")

        self.vectors_data = vectors
        self.remediations_data = remediations

        nginx_block = deep_hc.get("nginx_hardening_block", "").strip()
        if not nginx_block:
            nginx_block = (
                "# SPECTER RECOMMENDED EDGE SECURITY HEADERS\n"
                "add_header Strict-Transport-Security 'max-age=31536000; includeSubDomains; preload' always;\n"
                "add_header Content-Security-Policy \"default-src 'self'; object-src 'none';\" always;\n"
                "add_header X-Frame-Options 'SAMEORIGIN' always;\n"
                "add_header X-Content-Type-Options 'nosniff' always;"
            )
        self.nginx_snippet_text = nginx_block

        first_v = next(iter(vectors))
        self.top_vector_summary = f"{first_v['sev']} {first_v['title']}"
        self._select_vector(0)
        self._speak_briefing()
    def _select_vector(self, idx):
        if not self.vectors_data:
            return
        self.selected_vec_idx = max(0, min(idx, len(self.vectors_data) - 1))
        vec = self.vectors_data[self.selected_vec_idx]
        CyberAudioEngine.play_target_blip()
        self._render_matrix_panel()

        lines = [
            (f"[TARGET LOCKED] VECTOR 0{self.selected_vec_idx + 1} :: {vec['title']}", "sys"),
            (f"[MITRE MAPPING] {vec['mitre']}", "warn"),
            (f"[EXPLOIT PROBE] {vec['payload']}", "crit"),
            (f"[INTEL SUMMARY] {vec['desc']}", "ok"),
            ("-" * 68, "sys")
        ]
        self._queue_terminal_stream(lines)

    def _queue_terminal_stream(self, lines):
        self.stream_queue = list(lines)
        self.hacker_terminal.configure(state="normal")
        self.hacker_terminal.delete("1.0", "end")
        self.hacker_terminal.configure(state="disabled")
        if not self.is_streaming:
            self._process_stream_step()

    def _process_stream_step(self):
        if not self.stream_queue or not self.winfo_exists():
            self.is_streaming = False
            return
        self.is_streaming = True
        text, tag = self.stream_queue.pop(0)
        self.hacker_terminal.configure(state="normal")
        self.hacker_terminal.insert("end", text + "\n", tag)
        self.hacker_terminal.see("end")
        self.hacker_terminal.configure(state="disabled")
        self.after(110, self._process_stream_step)

    def _render_matrix_panel(self):
        target_score = 98 if self.is_patched else self.base_score
        disp_grade = "A+" if self.is_patched else self.base_grade
        grade_col = "#00ff88" if self.is_patched else self.mission_data.get("grade_info", {}).get("color", "#eab308")

        self.hdr_posture.configure(text=f" POSTURE: GRADE {disp_grade} ({target_score}/100) ", text_color=grade_col)
        self.lbl_big_grade.configure(text=f"GRADE {disp_grade} // {target_score}/100", text_color=grade_col)
        self.score_bar.configure(progress_color=grade_col)
        self.score_bar.set(max(0.05, target_score / 100.0))

        for child in self.matrix_scroll.winfo_children():
            child.destroy()

        if self.active_tab == "VECTORS":
            for idx, vec in enumerate(self.vectors_data):
                is_sel = (idx == self.selected_vec_idx)
                col = "#00ff88" if self.is_patched else vec["col"]
                badge_txt = "NEUTRALIZED" if self.is_patched else vec["sev"]

                card = ctk.CTkFrame(
                    self.matrix_scroll,
                    fg_color="#061f16" if is_sel else "#030c09",
                    corner_radius=6,
                    border_width=2 if is_sel else 1,
                    border_color="#00e5ff" if is_sel else col
                )
                card.pack(fill="x", padx=4, pady=4)

                top_r = ctk.CTkFrame(card, fg_color="transparent")
                top_r.pack(fill="x", padx=8, pady=(6, 2))

                ctk.CTkLabel(top_r, text=f"V0{idx + 1} :: {vec['title']}", font=("Consolas", 10, "bold"), text_color="#ffffff").pack(side="left")
                ctk.CTkLabel(top_r, text=f" {badge_txt} ", font=("Consolas", 8, "bold"), text_color="#020806", fg_color=col, corner_radius=4).pack(side="right")

                ctk.CTkLabel(card, text=f"├─ {vec['mitre']}  |  {vec['payload'][:52]}", font=("Consolas", 9), text_color="#00e5ff").pack(anchor="w", padx=8, pady=(0, 6))

                for w in (card, top_r) + tuple(card.winfo_children()) + tuple(top_r.winfo_children()):
                    w.bind("<Button-1>", lambda e, i=idx: self._select_vector(i))

        elif self.active_tab == "DEFENSE":
            for idx, rem in enumerate(self.remediations_data, 1):
                r_card = ctk.CTkFrame(self.matrix_scroll, fg_color="#030c09", corner_radius=6, border_width=1, border_color="#00ff88")
                r_card.pack(fill="x", padx=4, pady=4)
                st = "✔ APPLIED & VERIFIED" if self.is_patched else f"◈ DIRECTIVE 0{idx}"
                ctk.CTkLabel(r_card, text=st, font=("Consolas", 9, "bold"), text_color="#00ff88").pack(anchor="w", padx=8, pady=(5, 1))
                ctk.CTkLabel(r_card, text=rem, font=("Consolas", 10), text_color="#d1fae5", justify="left", wraplength=640).pack(anchor="w", padx=8, pady=(0, 6))

        else:
            cfg_box = ctk.CTkTextbox(self.matrix_scroll, height=220, font=("Consolas", 10), fg_color="#010403", text_color="#00ff88", border_width=0)
            cfg_box.pack(fill="both", expand=True, padx=4, pady=4)
            cfg_box.insert("1.0", self.nginx_snippet_text)
            cfg_box.configure(state="disabled")

    def _animate_war_room(self):
        if not self.is_active or not self.winfo_exists():
            return

        gc = self.globe_canvas
        gc.delete("all")
        cx, cy, r_globe = 162, 142, 102

        for gx in range(0, 325, 32):
            gc.create_line(gx, 0, gx, 285, fill="#041710")
        for gy in range(0, 285, 32):
            gc.create_line(0, gy, 325, gy, fill="#041710")

        ring_col = "#00ff88" if self.is_patched else "#00e5ff"
        gc.create_oval(cx - r_globe - 14, cy - r_globe - 14, cx + r_globe + 14, cy + r_globe + 14, outline="#0a3826", dash=(3, 4))
        gc.create_arc(cx - r_globe - 14, cy - r_globe - 14, cx + r_globe + 14, cy + r_globe + 14, start=self.globe_angle, extent=75, outline=ring_col, width=2, style="arc")
        gc.create_arc(cx - r_globe - 14, cy - r_globe - 14, cx + r_globe + 14, cy + r_globe + 14, start=self.globe_angle + 180, extent=75, outline="#00ff88", width=2, style="arc")

        gc.create_oval(cx - r_globe, cy - r_globe, cx + r_globe, cy + r_globe, outline="#0d4d34", width=1.5)
        for lat in (-55, 0, 55):
            ry = math.sqrt(max(1, r_globe ** 2 - lat ** 2))
            gc.create_oval(cx - ry, cy + lat - 10, cx + ry, cy + lat + 10, outline="#093827", width=1)

        for offset in (0, 60, 120):
            ang = math.radians(self.globe_angle + offset)
            rx = abs(math.cos(ang)) * r_globe + 6
            gc.create_oval(cx - rx, cy - r_globe, cx + rx, cy + r_globe, outline="#0a3d2a", width=1)

        num_v = max(1, len(self.vectors_data))
        for idx, vec in enumerate(self.vectors_data):
            orbit_ang = math.radians(self.globe_angle * 1.4 + (360 / num_v) * idx)
            nx = cx + (r_globe - 16) * math.cos(orbit_ang)
            ny = cy + (r_globe * 0.45) * math.sin(orbit_ang)
            node_col = "#00ff88" if self.is_patched else vec["col"]
            is_locked = (idx == self.selected_vec_idx)

            gc.create_line(cx, cy, nx, ny, fill=node_col, width=1.6 if is_locked else 1, dash=(2, 3))
            if is_locked:
                gc.create_oval(nx - 10, ny - 10, nx + 10, ny + 10, outline="#00e5ff", width=1.4, dash=(2, 2))
            gc.create_oval(nx - 6, ny - 6, nx + 6, ny + 6, fill="#020806", outline=node_col, width=2)
            gc.create_oval(nx - 2.5, ny - 2.5, nx + 2.5, ny + 2.5, fill=node_col, outline="")

        gc.create_oval(cx - 16, cy - 16, cx + 16, cy + 16, fill="#020806", outline=ring_col, width=1.5)
        gc.create_text(cx, cy, text="🛡️" if self.is_patched else "🎯", fill=ring_col, font=("Consolas", 12, "bold"))
        self.globe_angle = (self.globe_angle + 2.6) % 360

        vc = self.voice_canvas
        vc.delete("all")
        vw = vc.winfo_width() or 316
        vh = vc.winfo_height() or 46
        for i in range(6, vw - 6, 7):
            amp = abs(math.sin((i * 0.11) + self.voice_phase)) * (vh - 10) + 4
            y0 = (vh - amp) / 2
            col = "#00ff88" if self.is_patched else ("#00e5ff" if (i // 7) % 3 == 0 else "#00ff88")
            vc.create_rectangle(i, y0, i + 4, y0 + amp, fill=col, outline="")
        self.voice_phase += 0.35

        hex_str = " ".join(f"0x{random.randint(16, 255):02X}" for _ in range(4))
        self.live_hex_lbl.configure(text=f"{hex_str} // STREAM ACTIVE")

        self.after(45, self._animate_war_room)

    def _speak_briefing(self):
        domain = self.mission_data.get("domain", "target")
        grade = "A plus" if self.is_patched else self.mission_data.get("grade_info", {}).get("grade", "unknown")
        msg = f"AI Threat Briefing ready for {domain}. Overall posture Grade {grade}. Primary finding: {self.top_vector_summary}."
        CyberAudioEngine.speak_tactical(msg)

