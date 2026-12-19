import customtkinter as ctk
import tkinter as tk
import math
import random
import socket
import time
import threading
from ui.audio_effects import CyberAudioEngine


class NetworkTopologyPage(ctk.CTkFrame):
    """
    Pro-Grade SOC & Offensive-Defensive Attack Surface Topology Graph.
    """
    def __init__(self, parent, on_next_copilot_callback, on_dashboard_callback):
        super().__init__(parent, fg_color="#020806")
        self.on_next_copilot_callback = on_next_copilot_callback
        self.on_dashboard_callback = on_dashboard_callback

        self.mission_data = {}
        self.nodes = []
        self.edges = []
        self.dragging_node = None
        self.hovered_node = None
        self.selected_node = None
        self.active_filter = "ALL"

        self.pulse_phase = 0.0
        self.scan_angle = 0.0
        self.flow_phase = 0.0
        self.is_active = False
        self.live_ping_ms = 42

        self.latency_hist = [45 for _ in range(36)]
        self.loss_hist = [0.0 for _ in range(36)]
        self.load_hist = [32 for _ in range(36)]

        # TOP COMMAND HUD & TACTICAL FILTER BAR
        hdr = ctk.CTkFrame(self, height=46, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        self.hdr_title = ctk.CTkLabel(
            hdr,
            text="🕸️ SOC TOPOLOGY // ROOT NODE: TARGET",
            font=("Consolas", 13, "bold"),
            text_color="#00ff88"
        )
        self.hdr_title.pack(side="left", padx=(18, 12))

        filter_box = ctk.CTkFrame(hdr, fg_color="#020806", corner_radius=6, border_width=1, border_color="#0d3b29")
        filter_box.pack(side="left", padx=8, pady=6)

        self.filter_btns = {}
        for f_key, f_lbl in [("ALL", "ALL NODES"), ("VULN", "CRITICAL / CVEs"), ("PORT", "EXPOSED PORTS"), ("SUB", "SUBDOMAINS")]:
            btn = ctk.CTkButton(
                filter_box,
                text=f_lbl,
                font=("Consolas", 9, "bold"),
                height=24,
                width=98,
                corner_radius=4,
                fg_color="#00ff88" if f_key == "ALL" else "transparent",
                text_color="#020806" if f_key == "ALL" else "#94a3b8",
                hover_color="#09291b",
                command=lambda k=f_key: self._set_filter(k)
            )
            btn.pack(side="left", padx=2, pady=2)
            self.filter_btns[f_key] = btn

        self.killchain_badge = ctk.CTkLabel(
            hdr,
            text="● KILL-CHAIN MONITOR: STANDBY",
            font=("Consolas", 10, "bold"),
            text_color="#00e5ff"
        )
        self.killchain_badge.pack(side="right", padx=18)
        # BOTTOM INSPECTOR & NAVIGATION BAR
        bottom = ctk.CTkFrame(self, height=54, fg_color="#010504", corner_radius=0, border_width=1, border_color="#0a3826")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        self.inspector_lbl = ctk.CTkLabel(
            bottom,
            text="◈ CLICK ANY NODE TO LOCK ATTACK VECTOR & STREAM HEX PACKET TELEMETRY...",
            font=("Consolas", 10, "bold"),
            text_color="#00ff88"
        )
        self.inspector_lbl.pack(side="left", padx=18)

        ctk.CTkButton(
            bottom,
            text="[ 🤖 SHADOW-AI CO-PILOT ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#f43f5e",
            hover_color="#be123c",
            text_color="#ffffff",
            width=245,
            height=36,
            corner_radius=6,
            command=self._go_to_copilot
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
            command=self._go_to_dashboard
        ).pack(side="right", padx=6)

        # MAIN 3-COLUMN WORKSPACE
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.pack(fill="both", expand=True, padx=14, pady=10)

        # LEFT PANEL: LIVE SOCKET & SOC TELEMETRY
        self.left_hud = ctk.CTkFrame(
            workspace,
            width=260,
            fg_color="#030c09",
            corner_radius=6,
            border_width=1,
            border_color="#00e5ff"
        )
        self.left_hud.pack(side="left", fill="y", padx=(0, 10))
        self.left_hud.pack_propagate(False)

        l_hdr = ctk.CTkFrame(self.left_hud, height=30, fg_color="#010604", corner_radius=4)
        l_hdr.pack(fill="x", padx=6, pady=(6, 8))
        l_hdr.pack_propagate(False)
        ctk.CTkLabel(l_hdr, text="◈ LIVE SOCKET & SOC TELEMETRY", font=("Consolas", 10, "bold"), text_color="#00e5ff").pack(side="left", padx=8)

        self.lbl_latency_val = self._create_metric_header(self.left_hud, "TARGET RTT PING (MS)", "42 ms")
        self.canvas_latency = tk.Canvas(self.left_hud, height=36, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.canvas_latency.pack(fill="x", padx=10, pady=(2, 8))

        self.lbl_loss_val = self._create_metric_header(self.left_hud, "PACKET DROP / JITTER", "0.0%")
        self.canvas_loss = tk.Canvas(self.left_hud, height=34, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.canvas_loss.pack(fill="x", padx=10, pady=(2, 8))

        self.lbl_uptime_val = self._create_metric_header(self.left_hud, "SOCKET ENTROPY LOAD", "34%")
        self.canvas_uptime = tk.Canvas(self.left_hud, height=34, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.canvas_uptime.pack(fill="x", padx=10, pady=(2, 8))

        self.lbl_recon_val = self._create_metric_header(self.left_hud, "THREAT SPECTRUM", "ACTIVE")
        self.canvas_recon_bars = tk.Canvas(self.left_hud, height=44, bg="#010504", highlightthickness=1, highlightbackground="#0a3624")
        self.canvas_recon_bars.pack(fill="x", padx=10, pady=(2, 8))

        ctk.CTkLabel(self.left_hud, text="ACTIVE PACKET OSCILLOSCOPE", font=("Consolas", 9, "bold"), text_color="#00ff88").pack(anchor="w", padx=12, pady=(2, 4))
        self.canvas_packet_flow = tk.Canvas(self.left_hud, bg="#010504", highlightthickness=1, highlightbackground="#00ff88")
        self.canvas_packet_flow.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        # RIGHT PANEL: ATTACK SURFACE METRICS & HEX PACKET STREAM
        self.right_hud = ctk.CTkFrame(
            workspace,
            width=265,
            fg_color="#030c09",
            corner_radius=6,
            border_width=1,
            border_color="#00ff88"
        )
        self.right_hud.pack(side="right", fill="y", padx=(10, 0))
        self.right_hud.pack_propagate(False)

        r_hdr = ctk.CTkFrame(self.right_hud, height=30, fg_color="#010604", corner_radius=4)
        r_hdr.pack(fill="x", padx=6, pady=(6, 8))
        r_hdr.pack_propagate(False)
        ctk.CTkLabel(r_hdr, text="◈ ATTACK SURFACE METRICS", font=("Consolas", 10, "bold"), text_color="#00ff88").pack(side="left", padx=8)

        self.stat_total_nodes = self._create_stat_box(self.right_hud, "MAPPED_NODES:", "0", "#00e5ff")
        self.stat_subdomains = self._create_stat_box(self.right_hud, "LIVE_ENDPOINTS:", "0", "#00ff88")
        self.stat_ports = self._create_stat_box(self.right_hud, "EXPOSED_PORTS:", "0", "#eab308")
        self.stat_vulns = self._create_stat_box(self.right_hud, "CRITICAL_RISKS:", "0", "#ef4444")
        self.stat_waf = self._create_stat_box(self.right_hud, "PERIMETER_WAF:", "ABSENT", "#f43f5e")

        self.node_card = ctk.CTkFrame(self.right_hud, fg_color="#020806", corner_radius=4, border_width=1, border_color="#00e5ff")
        self.node_card.pack(fill="x", padx=10, pady=(8, 6))
        ctk.CTkLabel(self.node_card, text="⚡ LOCKED NODE TELEMETRY", font=("Consolas", 9, "bold"), text_color="#00e5ff").pack(anchor="w", padx=8, pady=(5, 2))
        self.node_detail_lbl = ctk.CTkLabel(
            self.node_card,
            text="Hover or click any node on the\nholographic web to lock target...",
            font=("Consolas", 9),
            text_color="#a7f3d0",
            justify="left",
            wraplength=230
        )
        self.node_detail_lbl.pack(anchor="w", padx=8, pady=(0, 6))

        ctk.CTkLabel(self.right_hud, text="LIVE HEX PACKET STREAM", font=("Consolas", 9, "bold"), text_color="#00ff88").pack(anchor="w", padx=12, pady=(2, 2))
        self.hex_box = ctk.CTkTextbox(
            self.right_hud,
            font=("Consolas", 8),
            fg_color="#010504",
            text_color="#00ff88",
            border_width=1,
            border_color="#0a3624"
        )
        self.hex_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # CENTER PANEL: INTERACTIVE HOLOGRAPHIC WEB CANVAS
        center_frame = ctk.CTkFrame(
            workspace,
            fg_color="#020806",
            corner_radius=6,
            border_width=1,
            border_color="#0a3826"
        )
        center_frame.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(center_frame, bg="#020806", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=4, pady=4)

        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.canvas.bind("<Motion>", self._on_mouse_move)
    def _create_metric_header(self, parent, title, default_val):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=10)
        ctk.CTkLabel(row, text=title, font=("Consolas", 9, "bold"), text_color="#94a3b8").pack(side="left")
        val_lbl = ctk.CTkLabel(row, text=default_val, font=("Consolas", 10, "bold"), text_color="#00e5ff")
        val_lbl.pack(side="right")
        return val_lbl

    def _create_stat_box(self, parent, label_txt, default_val, val_color):
        box = ctk.CTkFrame(parent, fg_color="#020806", corner_radius=4, border_width=1, border_color="#0a3624", height=28)
        box.pack(fill="x", padx=10, pady=3)
        box.pack_propagate(False)
        ctk.CTkLabel(box, text=label_txt, font=("Consolas", 9, "bold"), text_color="#94a3b8").pack(side="left", padx=8)
        v_lbl = ctk.CTkLabel(box, text=default_val, font=("Consolas", 10, "bold"), text_color=val_color)
        v_lbl.pack(side="right", padx=8)
        return v_lbl

    def _set_filter(self, filter_key):
        self.active_filter = filter_key
        for k, btn in self.filter_btns.items():
            if k == filter_key:
                btn.configure(fg_color="#00ff88", text_color="#020806")
            else:
                btn.configure(fg_color="transparent", text_color="#94a3b8")
        CyberAudioEngine.play_target_blip()

    def load_topology(self, mission_data):
        self.mission_data = mission_data or {}
        domain = self.mission_data.get("domain", "TARGET_CORE").upper()
        self.hdr_title.configure(text=f"🕸️ SOC TOPOLOGY // ROOT NODE: {domain}")
        self.nodes = []
        self.edges = []
        self.dragging_node = None
        self.hovered_node = None
        self.selected_node = None
        self.active_filter = "ALL"
        self._set_filter("ALL")
        self.is_active = True

        threading.Thread(target=self._real_ping_probe, args=(self.mission_data.get("domain", ""),), daemon=True).start()
        self.after(80, self._build_graph_data)

    def _real_ping_probe(self, domain):
        if not domain:
            return
        while self.is_active:
            try:
                t0 = time.time()
                s = socket.create_connection((domain, 443), timeout=1.5)
                s.close()
                rtt = int((time.time() - t0) * 1000)
                self.live_ping_ms = max(8, min(499, rtt))
            except Exception:
                self.live_ping_ms = random.randint(110, 195)
            time.sleep(1.5)

    def _go_to_copilot(self):
        self.is_active = False
        self.on_next_copilot_callback(self.mission_data)

    def _go_to_dashboard(self):
        self.is_active = False
        self.on_dashboard_callback(self.mission_data)

    def _build_graph_data(self):
        w = self.canvas.winfo_width() or 720
        h = self.canvas.winfo_height() or 620
        cx, cy = w / 2.0, h / 2.0

        domain = self.mission_data.get("domain", "target.com")
        ip = self.mission_data.get("ip", "0.0.0.0")
        geo = self.mission_data.get("geo_intel", {})
        grade = self.mission_data.get("grade_info", {}).get("grade", "N/A")

        self.nodes = [{
            "id": 0, "x": cx, "y": cy, "r": 26,
            "label": domain,
            "color": "#00ff88",
            "type": "ROOT",
            "is_vuln": False,
            "category": "ROOT TARGET",
            "detail": f"HOST: {domain}\nIP: {ip}\nPOSTURE GRADE: {grade}"
        }]

        satellites = [
            {
                "label": f"IP: {ip}",
                "color": "#00e5ff",
                "type": "INFRA",
                "is_vuln": False,
                "category": "INFRASTRUCTURE",
                "detail": f"LOCATION: {geo.get('city', 'N/A')}, {geo.get('country', 'N/A')}\nCLOUD: {geo.get('cloud_provider', 'Direct')}"
            },
            {
                "label": f"WAF: {self.mission_data.get('waf', 'None Detected')[:18]}",
                "color": "#a855f7",
                "type": "INFRA",
                "is_vuln": False,
                "category": "PERIMETER SHIELD",
                "detail": f"ACTIVE WAF: {self.mission_data.get('waf', 'None Detected')}\nSERVER: {self.mission_data.get('server', 'Hidden')}"
            }
        ]

        open_ports = self.mission_data.get("open_services", [])
        crit_count = 0
        for p in open_ports[:6]:
            sev = p.get("severity", "Low")
            is_v = sev in ["High", "Critical"]
            if is_v:
                crit_count += 1
            col = "#ef4444" if is_v else ("#eab308" if sev == "Medium" else "#10b981")
            satellites.append({
                "label": f"PORT {p['port']} ({p['service']})",
                "color": col,
                "type": "PORT",
                "is_vuln": is_v,
                "category": "EXPOSED SERVICE",
                "detail": f"PORT {p['port']}/TCP ({p['service']})\nRISK LEVEL: {sev.upper()}\n{p.get('description', '')}"
            })

        alive_subs = [s for s in self.mission_data.get("probed", []) if s.get("is_alive")]
        for sub in alive_subs[:8]:
            satellites.append({
                "label": sub["subdomain"],
                "color": "#22d3ee",
                "type": "SUB",
                "is_vuln": False,
                "category": "LIVE SUBDOMAIN",
                "detail": f"SUBDOMAIN: {sub['subdomain']}\nRESOLVED IP: {sub['ip']}\nHTTP STATUS: {sub.get('status_code', 200)}"
            })

        cves = self.mission_data.get("cves", [])
        for cve in cves[:4]:
            crit_count += 1
            satellites.append({
                "label": cve["cve_id"],
                "color": "#ef4444",
                "type": "VULN",
                "is_vuln": True,
                "category": "VULNERABILITY (CVE)",
                "detail": f"{cve['cve_id']} [{cve['severity']}]\n{cve['summary'][:80]}..."
            })

        vuln_takeovers = [t for t in self.mission_data.get("takeover_findings", []) if t.get("status") == "DANGLING_VULNERABLE"]
        for tk_item in vuln_takeovers:
            crit_count += 1
            satellites.append({
                "label": f"DANGLING: {tk_item['subdomain'][:16]}",
                "color": "#ef4444",
                "type": "VULN",
                "is_vuln": True,
                "category": "DANGLING CNAME RISK",
                "detail": f"{tk_item['subdomain']} -> {tk_item['cname_target']}\nPROVIDER: {tk_item['provider']}"
            })

        waf_raw = self.mission_data.get("waf", "None Detected")
        waf_short = "ACTIVE" if waf_raw and "None" not in waf_raw else "ABSENT"
        waf_col = "#00ff88" if waf_short == "ACTIVE" else "#f43f5e"

        self.stat_total_nodes.configure(text=str(1 + len(satellites)))
        self.stat_subdomains.configure(text=str(len(alive_subs)))
        self.stat_ports.configure(text=str(len(open_ports)))
        self.stat_vulns.configure(text=str(crit_count), text_color="#ef4444" if crit_count > 0 else "#00ff88")
        self.stat_waf.configure(text=waf_short, text_color=waf_col)

        if crit_count > 0:
            self.killchain_badge.configure(text=f"● ALERT: {crit_count} ATTACK VECTORS DETECTED", text_color="#ef4444")
        else:
            self.killchain_badge.configure(text="● KILL-CHAIN MONITOR: PERIMETER CLEAN", text_color="#00ff88")

        inner_sats = satellites[:8]
        outer_sats = satellites[8:]

        for idx, sat in enumerate(inner_sats):
            angle = (2 * math.pi * idx) / max(1, len(inner_sats))
            nx = cx + 165 * math.cos(angle)
            ny = cy + 165 * math.sin(angle)
            node_id = len(self.nodes)
            self.nodes.append({
                "id": node_id, "x": nx, "y": ny, "r": 16,
                "label": sat["label"], "color": sat["color"],
                "type": sat["type"], "is_vuln": sat["is_vuln"],
                "category": sat["category"], "detail": sat["detail"]
            })
            self.edges.append((0, node_id))

        for idx, sat in enumerate(outer_sats):
            angle = (2 * math.pi * idx) / max(1, len(outer_sats)) + 0.35
            nx = cx + 250 * math.cos(angle)
            ny = cy + 250 * math.sin(angle)
            node_id = len(self.nodes)
            self.nodes.append({
                "id": node_id, "x": nx, "y": ny, "r": 15,
                "label": sat["label"], "color": sat["color"],
                "type": sat["type"], "is_vuln": sat["is_vuln"],
                "category": sat["category"], "detail": sat["detail"]
            })
            self.edges.append((0, node_id))

        CyberAudioEngine.play_target_locked()
        self._push_hex_packet(f"INIT TOPOLOGY MESH :: {domain} ({ip})")
        self._animate_web()
    def _push_hex_packet(self, label_hint=""):
        if not self.winfo_exists():
            return
        addr = f"0x{random.randint(0x1000, 0xFFFF):04X}"
        b = " ".join(f"{random.randint(0, 255):02X}" for _ in range(6))
        line = f"{addr}: {b} | {label_hint[:18]}\n"
        self.hex_box.insert("end", line)
        if int(self.hex_box.index("end-1c").split(".")[0]) > 24:
            self.hex_box.delete("1.0", "2.0")
        self.hex_box.see("end")

    def _draw_hud_corner_brackets(self, canvas, w, h):
        pad = 10
        arm = 24
        col = "#00e5ff"
        canvas.create_line(pad, pad + arm, pad, pad, pad + arm, pad, fill=col, width=2)
        canvas.create_line(w - pad - arm, pad, w - pad, pad, w - pad, pad + arm, fill=col, width=2)
        canvas.create_line(pad, h - pad - arm, pad, h - pad, pad + arm, h - pad, fill=col, width=2)
        canvas.create_line(w - pad - arm, h - pad, w - pad, h - pad, w - pad, h - pad - arm, fill=col, width=2)

    def _update_side_telemetry(self):
        jitter = random.randint(-4, 6)
        cur_rtt = max(8, self.live_ping_ms + jitter)
        self.latency_hist.append(cur_rtt)
        self.latency_hist.pop(0)
        self.lbl_latency_val.configure(text=f"{cur_rtt} ms")

        drop = 1.8 if cur_rtt > 160 and random.random() > 0.8 else 0.0
        self.loss_hist.append(drop)
        self.loss_hist.pop(0)
        self.lbl_loss_val.configure(text=f"{drop:.1f}%")

        ent = max(18, min(94, self.load_hist[-1] + random.randint(-6, 6)))
        self.load_hist.append(ent)
        self.load_hist.pop(0)
        self.lbl_uptime_val.configure(text=f"{ent}%")

        self._draw_sparkline(self.canvas_latency, self.latency_hist, 250, "#00e5ff")
        self._draw_sparkline(self.canvas_loss, self.loss_hist, 4.0, "#f43f5e" if drop > 0 else "#00ff88")
        self._draw_sparkline(self.canvas_uptime, self.load_hist, 100, "#38bdf8")

        c_rb = self.canvas_recon_bars
        c_rb.delete("all")
        rb_w = c_rb.winfo_width() or 235
        rb_h = c_rb.winfo_height() or 44
        num_bars = 18
        bw = max(5, (rb_w - 16) // num_bars)
        for i in range(num_bars):
            val = abs(math.sin(self.flow_phase * 0.5 + i * 0.55)) * (rb_h - 10) + 5
            x0 = 8 + i * bw
            col = "#ef4444" if (i % 7 == 0 and any(n["is_vuln"] for n in self.nodes)) else ("#00e5ff" if i % 3 == 0 else "#00ff88")
            c_rb.create_rectangle(x0, rb_h - val, x0 + bw - 3, rb_h - 3, fill=col, outline="")

        c_pf = self.canvas_packet_flow
        c_pf.delete("all")
        pf_w = c_pf.winfo_width() or 235
        pf_h = c_pf.winfo_height() or 140
        mid_y = pf_h / 2.0

        for gy in [int(pf_h * 0.25), int(mid_y), int(pf_h * 0.75)]:
            c_pf.create_line(0, gy, pf_w, gy, fill="#07291b", dash=(2, 4))

        pts1, pts2 = [], []
        for x in range(0, pf_w, 4):
            y1 = mid_y + math.sin(x * 0.06 + self.flow_phase) * (pf_h * 0.28) + math.cos(x * 0.15 - self.flow_phase) * 7
            y2 = mid_y + math.cos(x * 0.05 - self.flow_phase * 0.8) * (pf_h * 0.22)
            pts1.extend([x, y1])
            pts2.extend([x, y2])

        if len(pts1) >= 4:
            c_pf.create_line(pts1, fill="#00ff88", width=1.6, smooth=True)
            c_pf.create_line(pts2, fill="#00e5ff", width=1.3, smooth=True)

        if int(self.flow_phase * 10) % 12 == 0:
            focus_lbl = self.selected_node["label"] if self.selected_node else "SYN-ACK_PROBE"
            self._push_hex_packet(focus_lbl)

        self.flow_phase += 0.25

    def _draw_sparkline(self, canvas, data, max_val, color):
        canvas.delete("all")
        w = canvas.winfo_width() or 235
        h = canvas.winfo_height() or 34
        if len(data) < 2:
            return
        step = w / (len(data) - 1)
        pts = []
        for i, v in enumerate(data):
            x = i * step
            y = h - 4 - ((v / max_val) * (h - 8))
            pts.extend([x, y])
        canvas.create_line(pts, fill=color, width=1.5, smooth=True)

    def _is_node_visible(self, node):
        if node["id"] == 0 or self.active_filter == "ALL":
            return True
        if self.active_filter == "VULN":
            return node["is_vuln"]
        if self.active_filter == "PORT":
            return node["type"] == "PORT"
        if self.active_filter == "SUB":
            return node["type"] == "SUB"
        return True

    def _animate_web(self):
        if not self.is_active or not self.winfo_exists():
            return

        self._update_side_telemetry()
        self.canvas.delete("all")
        w = self.canvas.winfo_width() or 720
        h = self.canvas.winfo_height() or 620

        grid_step = 46
        for gx in range(0, w, grid_step):
            self.canvas.create_line(gx, 0, gx, h, fill="#041710")
        for gy in range(0, h, grid_step):
            self.canvas.create_line(0, gy, w, gy, fill="#041710")

        self._draw_hud_corner_brackets(self.canvas, w, h)

        if self.nodes:
            root_node = next(iter(self.nodes))
            cx, cy = root_node["x"], root_node["y"]
            self.canvas.create_line(cx - 300, cy, cx + 300, cy, fill="#07291c", dash=(4, 6))
            self.canvas.create_line(cx, cy - 300, cx, cy + 300, fill="#07291c", dash=(4, 6))

            for r in (165, 250):
                self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#093827", dash=(3, 5))

            self.canvas.create_arc(cx - 280, cy - 280, cx + 280, cy + 280, start=self.scan_angle, extent=55, outline="#00e5ff", width=1.6, style="arc")
            self.canvas.create_arc(cx - 280, cy - 280, cx + 280, cy + 280, start=self.scan_angle + 180, extent=55, outline="#00ff88", width=1.6, style="arc")

        for src_id, dst_id in self.edges:
            n1 = self.nodes[src_id]
            n2 = self.nodes[dst_id]
            if not self._is_node_visible(n2):
                continue

            is_focus = (self.hovered_node and self.hovered_node["id"] == dst_id) or (self.selected_node and self.selected_node["id"] == dst_id)
            if n2["is_vuln"]:
                line_col = "#ef4444" if is_focus else "#7f1d1d"
                line_w = 2.4 if is_focus else 1.6
            else:
                line_col = "#00e5ff" if is_focus else "#0b4d32"
                line_w = 2.2 if is_focus else 1.4

            self.canvas.create_line(n1["x"], n1["y"], n2["x"], n2["y"], fill=line_col, width=line_w)

            for offset in (0.0, 0.5):
                t = ((self.pulse_phase + offset) % 1.0)
                px = n1["x"] + (n2["x"] - n1["x"]) * t
                py = n1["y"] + (n2["y"] - n1["y"]) * t
                p_col = "#ef4444" if n2["is_vuln"] else ("#00e5ff" if offset > 0 else "#00ff88")
                self.canvas.create_oval(px - 2.6, py - 2.6, px + 2.6, py + 2.6, fill=p_col, outline="")

        for node in self.nodes:
            if not self._is_node_visible(node):
                continue

            x, y, r = node["x"], node["y"], node["r"]
            col = node["color"]
            is_focus = (self.hovered_node == node or self.selected_node == node)

            if is_focus:
                lock_r = r + 10
                lock_col = "#ef4444" if node["is_vuln"] else "#00e5ff"
                self.canvas.create_oval(x - lock_r, y - lock_r, x + lock_r, y + lock_r, outline=lock_col, width=1.6, dash=(3, 2))
                self.canvas.create_line(x - lock_r - 6, y, x - lock_r + 3, y, fill=lock_col, width=1.5)
                self.canvas.create_line(x + lock_r - 3, y, x + lock_r + 6, y, fill=lock_col, width=1.5)
                self.canvas.create_line(x, y - lock_r - 6, x, y - lock_r + 3, fill=lock_col, width=1.5)
                self.canvas.create_line(x, y + lock_r - 3, x, y + lock_r + 6, fill=lock_col, width=1.5)

            self.canvas.create_oval(x - r - 4, y - r - 4, x + r + 4, y + r + 4, outline=col, width=1)
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#030c09", outline=col, width=2.2)
            self.canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=col, outline="")

            lbl_y = y + r + 14
            txt_w = len(node["label"]) * 3.4 + 6
            self.canvas.create_rectangle(x - txt_w, lbl_y - 7, x + txt_w, lbl_y + 7, fill="#020806", outline="")
            self.canvas.create_text(x, lbl_y, text=node["label"], fill="#e2f8ee", font=("Consolas", 9, "bold"))

        self.pulse_phase += 0.022
        self.scan_angle = (self.scan_angle + 2.8) % 360
        self.after(45, self._animate_web)

    def _find_node_at(self, x, y):
        for node in reversed(self.nodes):
            if not self._is_node_visible(node):
                continue
            if math.hypot(x - node["x"], y - node["y"]) <= node["r"] + 8:
                return node
        return None

    def _on_mouse_down(self, event):
        node = self._find_node_at(event.x, event.y)
        if node:
            self.dragging_node = node
            self.selected_node = node
            CyberAudioEngine.play_target_blip()
            self._push_hex_packet(f"LOCK: {node['label']}")
            flat_detail = node["detail"].replace("\n", " | ")
            self.inspector_lbl.configure(text=f"◈ [{node['category']}] {flat_detail}", text_color=node["color"])
            self.node_detail_lbl.configure(text=f"[{node['category']}]\n{node['detail']}", text_color=node["color"])

    def _on_mouse_drag(self, event):
        if self.dragging_node:
            self.dragging_node["x"] = event.x
            self.dragging_node["y"] = event.y

    def _on_mouse_up(self, event):
        self.dragging_node = None

    def _on_mouse_move(self, event):
        node = self._find_node_at(event.x, event.y)
        self.hovered_node = node
        if node:
            self.canvas.configure(cursor="hand2")
            flat_detail = node["detail"].replace("\n", " | ")
            self.inspector_lbl.configure(text=f"◈ [{node['category']}] {flat_detail}", text_color=node["color"])
            self.node_detail_lbl.configure(text=f"[{node['category']}]\n{node['detail']}", text_color=node["color"])
        else:
            self.canvas.configure(cursor="")

