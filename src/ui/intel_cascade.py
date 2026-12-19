import customtkinter as ctk
from ui.audio_effects import CyberAudioEngine
from ui.world_map import CyberWorldMapWidget


class IntelCascadePage(ctk.CTkFrame):
    """
    Full-screen tactical 4-box reveal page with top mini-map,
    hacking-style typewriter streaming inside each box, and 10-second timer.
    """
    def __init__(self, parent, on_topology_callback, on_dashboard_callback, on_surface_hunter_callback=None):
        super().__init__(parent, fg_color="#020804")
        self.on_topology_callback = on_topology_callback
        self.on_dashboard_callback = on_dashboard_callback
        self.on_surface_hunter_callback = on_surface_hunter_callback
        self.mission_data = None
        self.auto_jump_job = None
        self._reveal_job = None
        self.countdown_val = 10
        self._run_id = 0

        # 1. Top Tactical Bar
        hdr = ctk.CTkFrame(self, height=44, fg_color="#010503", corner_radius=0)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)
        ctk.CTkLabel(
            hdr,
            text="⚡ WAR-ROOM // SEQUENTIAL INTEL DECRYPTION CASCADE",
            font=("Consolas", 14, "bold"),
            text_color="#00ff66"
        ).pack(side="left", padx=20)

        self.target_lbl = ctk.CTkLabel(hdr, text="TARGET: -", font=("Consolas", 12, "bold"), text_color="#34d399")
        self.target_lbl.pack(side="left", padx=15)

        self.progress_lbl = ctk.CTkLabel(hdr, text="STREAMING MODULE 0/4...", font=("Consolas", 11, "bold"), text_color="#eab308")
        self.progress_lbl.pack(side="right", padx=20)

        # 2. Bottom Action Footer
        footer = ctk.CTkFrame(self, height=56, fg_color="#010503", corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.dash_btn = ctk.CTkButton(
            footer,
            text="⌂ RETURN TO MAIN DASHBOARD",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#94a3b8",
            border_width=1,
            border_color="#334155",
            width=230,
            height=38,
            state="disabled",
            command=self._go_dashboard
        )
        self.dash_btn.pack(side="left", padx=25, pady=9)

        self.next_btn = ctk.CTkButton(
            footer,
            text="[ ⚡ LAUNCH LIVE SURFACE INTERCEPTOR ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=370,
            height=38,
            state="disabled",
            command=self._go_next_stage
        )
        self.next_btn.pack(side="right", padx=25, pady=9)

        # 3. Top Mini World Map Strip
        map_strip = ctk.CTkFrame(self, height=130, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        map_strip.pack(fill="x", padx=20, pady=(8, 4))
        map_strip.pack_propagate(False)

        self.mini_map = CyberWorldMapWidget(map_strip, width=420, height=116, bg="#020804")
        self.mini_map.pack(side="left", padx=10, pady=6)

        map_info = ctk.CTkFrame(map_strip, fg_color="transparent")
        map_info.pack(side="left", fill="both", expand=True, padx=12, pady=8)

        self.map_title_lbl = ctk.CTkLabel(
            map_info,
            text="◈ GLOBAL SATELLITE GEO-LOCK & ROUTE TELEMETRY",
            font=("Consolas", 12, "bold"),
            text_color="#00ff66"
        )
        self.map_title_lbl.pack(anchor="w")

        self.map_detail_lbl = ctk.CTkLabel(
            map_info,
            text="Awaiting coordinate lock...",
            font=("Consolas", 10),
            text_color="#a7f3d0",
            justify="left"
        )
        self.map_detail_lbl.pack(anchor="w", pady=(4, 0))

        # 4. 2x2 Grid of Intelligence Boxes
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=20, pady=(4, 10))

        grid.grid_rowconfigure(0, weight=1)
        grid.grid_rowconfigure(1, weight=1)
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        self.box1, self.txt1, self.badge1 = self.create_intel_box(grid, "BOX 01 // INFRASTRUCTURE & GEO TELEMETRY", 0, 0)
        self.box2, self.txt2, self.badge2 = self.create_intel_box(grid, "BOX 02 // PERIMETER ATTACK SURFACE & PORTS", 0, 1)
        self.box3, self.txt3, self.badge3 = self.create_intel_box(grid, "BOX 03 // CRYPTOGRAPHIC & HEADER HARDENING", 1, 0)
        self.box4, self.txt4, self.badge4 = self.create_intel_box(grid, "BOX 04 // CVE THREAT MATRIX & GRADE VERDICT", 1, 1)

    def create_intel_box(self, parent, title, row, col):
        card = ctk.CTkFrame(parent, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#083818")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=6)

        top = ctk.CTkFrame(card, height=30, fg_color="#010503", corner_radius=8)
        top.pack(fill="x", padx=6, pady=(6, 4))
        top.pack_propagate(False)
        ctk.CTkLabel(top, text=title, font=("Consolas", 10, "bold"), text_color="#00ff66").pack(side="left", padx=10)
        badge = ctk.CTkLabel(top, text="[STANDBY]", font=("Consolas", 9, "bold"), text_color="#475569")
        badge.pack(side="right", padx=10)

        txt = ctk.CTkTextbox(card, font=("Consolas", 10), fg_color="#020804", text_color="#a7f3d0", border_width=0)
        txt.pack(fill="both", expand=True, padx=10, pady=(2, 8))
        txt.insert("end", "Awaiting cryptographic decryption stream...\n")
        txt.configure(state="disabled")
        return card, txt, badge

    def _cancel_jobs(self):
        if self.auto_jump_job is not None:
            try:
                self.after_cancel(self.auto_jump_job)
            except Exception:
                pass
            self.auto_jump_job = None
        if self._reveal_job is not None:
            try:
                self.after_cancel(self._reveal_job)
            except Exception:
                pass
            self._reveal_job = None

    def start_cascade(self, mission_data):
        self._cancel_jobs()
        self._run_id += 1
        current_run = self._run_id

        self.mission_data = mission_data or {}
        domain = self.mission_data.get("domain", "UNKNOWN").upper()
        self.target_lbl.configure(text=f"TARGET: {domain}")
        self.next_btn.configure(state="disabled", text="[ ⚡ LAUNCH LIVE SURFACE INTERCEPTOR ➔ ]")
        self.dash_btn.configure(state="disabled")
        self.progress_lbl.configure(text="DECRYPTING MODULE 1/4...", text_color="#eab308")

        geo = self.mission_data.get("geo_intel", {})
        city_lbl = f"{geo.get('city', 'TARGET')}, {geo.get('country', '')}".strip(", ")
        try:
            self.mini_map.animating = False
            self.mini_map.draw_base_map()
            self.mini_map.trace_route(geo.get("lat", 37.09), geo.get("lon", -95.71), label=city_lbl.upper())
        except Exception:
            pass

        self.map_detail_lbl.configure(
            text=(
                f"HOST: {domain}  |  IP: {self.mission_data.get('ip', 'Unresolved')}\n"
                f"LOCATION: {city_lbl}  |  ASN/CLOUD: {geo.get('cloud_provider', 'Direct Allocation')}\n"
                f"WAF SHIELD: {self.mission_data.get('waf', 'Standard Perimeter')}"
            )
        )

        for b, t, bdg in [
            (self.box1, self.txt1, self.badge1),
            (self.box2, self.txt2, self.badge2),
            (self.box3, self.txt3, self.badge3),
            (self.box4, self.txt4, self.badge4)
        ]:
            b.configure(border_color="#083818", border_width=1)
            bdg.configure(text="[QUEUED]", text_color="#475569")
            t.configure(state="normal")
            t.delete("1.0", "end")
            t.insert("end", "Decrypting telemetry stream...\n")
            t.configure(state="disabled")

        CyberAudioEngine.speak_tactical("Radar sweep complete. Streaming decrypted intelligence modules.")
        self._reveal_job = self.after(300, lambda r=current_run: self.reveal_box_1(r))

    def _typewriter_write_box(self, run_id, box, txt, badge, full_text, border_col, on_done_callback, char_idx=0):
        if not self.winfo_exists() or run_id != self._run_id:
            return

        if char_idx == 0:
            box.configure(border_color=border_col, border_width=2)
            badge.configure(text="[STREAMING...]", text_color="#eab308")
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            txt.configure(state="disabled")
            CyberAudioEngine.play_target_blip()

        if char_idx < len(full_text):
            chunk = full_text[char_idx:char_idx + 3]
            txt.configure(state="normal")
            txt.insert("end", chunk)
            txt.see("end")
            txt.configure(state="disabled")
            self._reveal_job = self.after(
                22,
                lambda: self._typewriter_write_box(
                    run_id, box, txt, badge, full_text, border_col, on_done_callback, char_idx + 3
                )
            )
        else:
            badge.configure(text="[DECRYPTED ✔]", text_color=border_col)
            if on_done_callback:
                self._reveal_job = self.after(220, lambda r=run_id: on_done_callback(r))

    def reveal_box_1(self, run_id):
        if run_id != self._run_id:
            return
        d = self.mission_data or {}
        geo = d.get("geo_intel", {})
        lines = [
            f"• Target Host    : {d.get('domain')}",
            f"• Resolved IP    : {d.get('ip', 'Unresolved')}",
            f"• Geo Location   : {geo.get('city', 'Global')}, {geo.get('country', 'Anycast')}",
            f"• Cloud / ASN    : {geo.get('cloud_provider', 'Direct')}",
            f"• Active Shield  : {d.get('waf', 'Standard Perimeter')}",
            f"• Scan Latency   : {d.get('duration', '1.8s')}"
        ]
        self.progress_lbl.configure(text="DECRYPTING MODULE 1/4...")
        self._typewriter_write_box(
            run_id, self.box1, self.txt1, self.badge1, "\n".join(lines), "#00ff66", self.reveal_box_2
        )

    def reveal_box_2(self, run_id):
        if run_id != self._run_id:
            return
        d = self.mission_data or {}
        ports = d.get("open_services", [])
        probed = d.get("probed", [])
        lines = []
        if probed:
            alive = [p for p in probed if p["is_alive"]]
            lines.append(f"• Subdomains Discovered : {len(probed)} (Live: {len(alive)})")
            for a in alive[:5]:
                lines.append(f"  ↳ [LIVE] {a['subdomain']} ({a['ip']}) - HTTP {a['status_code']}")
        if ports:
            lines.append(f"• Exposed Perimeter Ports ({len(ports)}):")
            for p in ports[:6]:
                lines.append(f"  ↳ [OPEN] Port {p['port']} ({p['service']}) - Risk: {p['severity']}")
        if not lines:
            lines.append("• Perimeter Attack Surface: Hardened / Minimal Exposure")
        self.progress_lbl.configure(text="DECRYPTING MODULE 2/4...")
        self._typewriter_write_box(
            run_id, self.box2, self.txt2, self.badge2, "\n".join(lines), "#38bdf8", self.reveal_box_3
        )

    def reveal_box_3(self, run_id):
        if run_id != self._run_id:
            return
        d = self.mission_data or {}
        lines = []
        if "ssl_info" in d:
            s = d["ssl_info"]
            m = d["mail_info"]
            lines.append(f"• TLS Protocol   : {s.get('tls_version')} ({s.get('days_left')} days left)")
            lines.append(f"• Cert Issuer    : {s.get('issuer')}")
            lines.append(f"• SPF Record     : {'Verified' if m['spf_found'] else 'MISSING'}")
            lines.append(f"• DMARC Policy   : {'Enforced' if m['dmarc_found'] else 'MISSING'}")
        elif "audit_result" in d:
            findings = d["audit_result"].get("findings", [])
            for c, desc, st in findings[:6]:
                lines.append(f"• [{st.upper()}] {c}")
        else:
            lines.append("• Cryptographic Digest Integrity: Verified")
            lines.append(f"• SHA-256: {d.get('sha256', 'N/A')[:32]}...")
        self.progress_lbl.configure(text="DECRYPTING MODULE 3/4...")
        self._typewriter_write_box(
            run_id, self.box3, self.txt3, self.badge3, "\n".join(lines), "#eab308", self.reveal_box_4
        )

    def reveal_box_4(self, run_id):
        if run_id != self._run_id:
            return
        d = self.mission_data or {}
        g = d.get("grade_info", {})
        cves = d.get("cves", [])
        lines = [
            f"• EXECUTIVE GRADE  : GRADE {g.get('grade', 'A')} [{g.get('tier', 'AUDITED')}]",
            f"• HARDENING SCORE  : {g.get('effective_score', d.get('score', 80))}/100",
            f"• MATCHED CVEs     : {len(cves)} Known Vulnerabilities"
        ]
        for c in cves[:3]:
            lines.append(f"  ↳ [{c['severity']}] {c['cve_id']}")
        lines.append(f"• ADVISORY         : {g.get('recommendation', 'Maintain continuous posture monitoring.')}")

        b_col = g.get("color", "#00ff66")
        self.progress_lbl.configure(text="DECRYPTING MODULE 4/4...")
        self._typewriter_write_box(
            run_id, self.box4, self.txt4, self.badge4, "\n".join(lines), b_col, self._on_all_boxes_complete
        )

    def _on_all_boxes_complete(self, run_id):
        if run_id != self._run_id:
            return
        self.next_btn.configure(state="normal")
        self.dash_btn.configure(state="normal")
        CyberAudioEngine.play_target_locked()
        CyberAudioEngine.speak_tactical("All four intelligence modules decrypted. Launching live surface interceptor in ten seconds.")
        self.countdown_val = 10
        self._run_10s_countdown(run_id)

    def _run_10s_countdown(self, run_id):
        if not self.winfo_exists() or run_id != self._run_id:
            return
        if self.countdown_val > 0:
            self.progress_lbl.configure(
                text=f"✔ ALL 4 MODULES DECRYPTED // AUTO-LAUNCHING SURFACE HUNTER IN {self.countdown_val}s...",
                text_color="#00ff66"
            )
            self.next_btn.configure(text=f"[ ⚡ LAUNCH SURFACE INTERCEPTOR ({self.countdown_val}s) ➔ ]")
            self.countdown_val -= 1
            self.auto_jump_job = self.after(1000, lambda r=run_id: self._run_10s_countdown(r))
        else:
            self._go_next_stage()

    def _go_next_stage(self):
        self._cancel_jobs()
        if self.on_surface_hunter_callback:
            self.on_surface_hunter_callback(self.mission_data)
        else:
            self.on_topology_callback(self.mission_data)

    def _go_dashboard(self):
        self._cancel_jobs()
        self.on_dashboard_callback(self.mission_data)
