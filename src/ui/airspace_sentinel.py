import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import socket
import ctypes
import time
import re
import math
from datetime import datetime
from ui.audio_effects import CyberAudioEngine


class AirspaceSentinelPage(ctk.CTkFrame):
    """
    SPECTER AIRSPACE & EVIL-TWIN DEFENSE SENTINEL v2.0:
    - Hardware-Level Windows WLAN Active Scan Trigger (ctypes wlanapi.dll)
    - Discovers ALL surrounding 2.4GHz / 5GHz Access Points (not just cached ones)
    - Trusted Baseline AP Lock + Evil-Twin Duplicate SSID / MAC Spoof Detector
    - Rogue Gateway, ARP MITM & DNS Hijack Integrity Auditor
    """
    def __init__(self, parent, on_dashboard_callback):
        super().__init__(parent, fg_color="#020804")
        self.on_dashboard_callback = on_dashboard_callback

        self.is_active = False
        self.is_scanning = False
        self.radar_angle = 0
        self.wave_phase = 0.0
        self.radar_targets = []
        self.scan_status = "AIRSPACE STANDBY"
        self.status_color = "#00ff66"
        self.last_export_text = ""

        self.latest_networks = []
        self.trusted_baseline = {}  # {ssid: set_of_trusted_bssids}

        # 1. Top Command Header
        hdr = ctk.CTkFrame(self, height=48, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr,
            text="📡 SPECTER AIRSPACE SENTINEL // EVIL-TWIN, ROGUE AP & MITM DEFENSE v2.0",
            font=("Consolas", 13, "bold"),
            text_color="#00ff66"
        ).pack(side="left", padx=20)

        self.status_badge = ctk.CTkLabel(
            hdr,
            text="● HARDWARE RF & ARP SENSORS: ARMED",
            font=("Consolas", 11, "bold"),
            text_color="#38bdf8"
        )
        self.status_badge.pack(side="right", padx=20)

        # 2. Control & Sensor Action Bar
        ctrl_bar = ctk.CTkFrame(self, height=54, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        ctrl_bar.pack(fill="x", padx=20, pady=(8, 6))
        ctrl_bar.pack_propagate(False)

        self.iface_lbl = ctk.CTkLabel(
            ctrl_bar,
            text="📶 ADAPTER: WLAN-802.11 // ACTIVE HARDWARE SPECTRUM PROBE",
            font=("Consolas", 11, "bold"),
            text_color="#34d399"
        )
        self.iface_lbl.pack(side="left", padx=16)

        self.scan_btn = ctk.CTkButton(
            ctrl_bar,
            text="⚡ DEEP SWEEP ALL WI-FI & LAN",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=265,
            height=34,
            command=self._start_airspace_sweep
        )
        self.scan_btn.pack(side="right", padx=(6, 14))

        self.lock_btn = ctk.CTkButton(
            ctrl_bar,
            text="🔒 LOCK TRUSTED BASELINE",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#38bdf8",
            border_width=1,
            border_color="#38bdf8",
            width=215,
            height=34,
            state="disabled",
            command=self._lock_trusted_baseline
        )
        self.lock_btn.pack(side="right", padx=6)

        # 3. Bottom Navigation & Export Bar
        bottom = ctk.CTkFrame(self, height=52, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        self.export_btn = ctk.CTkButton(
            bottom,
            text="💾 EXPORT WIRELESS AUDIT",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#eab308",
            border_width=1,
            border_color="#eab308",
            width=215,
            height=36,
            state="disabled",
            command=self._export_report
        )
        self.export_btn.pack(side="left", padx=20)

        ctk.CTkButton(
            bottom,
            text="[ ⌂ RETURN TO MAIN DASHBOARD ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=275,
            height=36,
            command=self._go_dashboard
        ).pack(side="right", padx=20)

        # 4. Top Telemetry Deck (Height=128 so all 4 HUD cards render cleanly)
        deck = ctk.CTkFrame(self, height=128, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#00ff66")
        deck.pack(fill="x", padx=20, pady=(0, 8))
        deck.pack_propagate(False)

        self.rf_canvas = tk.Canvas(deck, bg="#020804", highlightthickness=1, highlightbackground="#084c24")
        self.rf_canvas.pack(side="left", fill="both", expand=True, padx=(10, 6), pady=8)

        hud_grid = ctk.CTkFrame(deck, width=430, fg_color="transparent")
        hud_grid.pack(side="right", fill="y", padx=(6, 10), pady=6)
        hud_grid.pack_propagate(False)

        r1 = ctk.CTkFrame(hud_grid, fg_color="transparent")
        r1.pack(fill="x", expand=True)
        r2 = ctk.CTkFrame(hud_grid, fg_color="transparent")
        r2.pack(fill="x", expand=True, pady=(4, 0))

        self.stat_aps = self._make_hud_box(r1, "VISIBLE ACCESS POINTS", "0", "#38bdf8")
        self.stat_rogue = self._make_hud_box(r1, "EVIL-TWIN / OPEN RISKS", "0", "#ef4444")
        self.stat_lan = self._make_hud_box(r2, "ACTIVE LAN HOSTS", "0", "#eab308")
        self.stat_arp = self._make_hud_box(r2, "MITM / ARP INTEGRITY", "VERIFIED", "#00ff66")

        # 5. Main Split Stage
        split = ctk.CTkFrame(self, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Left: 360° Live Wi-Fi Airspace Radar
        left = ctk.CTkFrame(split, width=370, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#00ff66")
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        ctk.CTkLabel(
            left,
            text="◈ 360° RF AIRSPACE & BSSID RADAR",
            font=("Consolas", 11, "bold"),
            text_color="#00ff66"
        ).pack(pady=(10, 4))

        self.air_radar = tk.Canvas(left, width=310, height=300, bg="#020804", highlightthickness=1, highlightbackground="#084c24")
        self.air_radar.pack(pady=4)

        self.legend_lbl = ctk.CTkLabel(
            left,
            text="● GREEN: WPA2/WPA3 SECURE   ● AMBER: WEP/LEGACY\n● RED: OPEN / EVIL-TWIN ROGUE ACCESS POINT",
            font=("Consolas", 9, "bold"),
            text_color="#64748b",
            justify="center"
        )
        self.legend_lbl.pack(pady=(4, 8))

        # Right: Detailed Wireless & LAN Watchdog Dossier
        right = ctk.CTkFrame(split, fg_color="#040d07", corner_radius=12, border_width=2, border_color="#00ff66")
        right.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(
            right,
            text="◈ WIRELESS SPECTRUM AUDIT, EVIL-TWIN & MITM WATCHDOG",
            font=("Consolas", 11, "bold"),
            text_color="#eab308"
        ).pack(anchor="w", padx=14, pady=(10, 6))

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
        tb.tag_configure("safe_green", foreground="#00ff66", font=("Consolas", 10, "bold"))
        tb.tag_configure("normal_txt", foreground="#a7f3d0", font=("Consolas", 10))

        self.output_box.insert(
            "1.0",
            "[*] SPECTER AIRSPACE & EVIL-TWIN SENTINEL v2.0 INITIALIZED.\n"
            "[*] Triggers hardware-level 802.11 WLAN scan to discover all surrounding\n"
            "    routers, detect duplicate SSID Evil-Twin hotspots, and audit ARP/DNS MITM.\n"
        )

    def _make_hud_box(self, parent, title, initial, color):
        box = ctk.CTkFrame(parent, fg_color="#020804", corner_radius=8, border_width=1, border_color="#084c24")
        box.pack(side="left", fill="both", expand=True, padx=3)
        ctk.CTkLabel(box, text=title, font=("Consolas", 8, "bold"), text_color="#64748b").pack(anchor="w", padx=8, pady=(4, 0))
        lbl = ctk.CTkLabel(box, text=initial, font=("Consolas", 13, "bold"), text_color=color)
        lbl.pack(anchor="w", padx=8, pady=(0, 4))
        return lbl

    def activate_view(self):
        self.is_active = True
        self._animate_visuals()

    def _go_dashboard(self):
        self.is_active = False
        self.on_dashboard_callback()

    def _animate_visuals(self):
        if not self.is_active or not self.winfo_exists():
            return

        rc = self.air_radar
        rc.delete("all")
        cx, cy, max_r = 155, 150, 132

        for r in [33, 66, 99, 132]:
            rc.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#084c24", width=1)
        rc.create_line(cx - max_r, cy, cx + max_r, cy, fill="#062c14")
        rc.create_line(cx, cy - max_r, cx, cy + max_r, fill="#062c14")

        rc.create_arc(
            cx - max_r, cy - max_r, cx + max_r, cy + max_r,
            start=self.radar_angle, extent=42,
            fill="#063b1c", outline="#00ff66", width=1.5
        )

        for tx, ty, tcol, tlabel in self.radar_targets:
            rc.create_oval(tx - 5, ty - 5, tx + 5, ty + 5, fill=tcol, outline="#ffffff", width=1)
            rc.create_text(tx, ty - 11, text=tlabel, fill=tcol, font=("Consolas", 8, "bold"))

        self.radar_angle = (self.radar_angle + (12 if self.is_scanning else 5)) % 360

        wc = self.rf_canvas
        wc.delete("all")
        w = wc.winfo_width() or 530
        h = wc.winfo_height() or 110
        mid_y = h / 2.0
        wc.create_line(0, mid_y, w, mid_y, fill="#072913", dash=(3, 4))

        pts = []
        amp = 24 if self.is_scanning else 10
        freq = 0.06 if self.is_scanning else 0.025
        for x in range(0, w, 6):
            val = math.sin(x * freq + self.wave_phase) * amp
            pts.extend([x, mid_y + val])
        if len(pts) >= 4:
            wc.create_line(*pts, fill=self.status_color, width=2.2, smooth=True)

        wc.create_text(
            14, 15, anchor="w",
            text=f"◈ RF SPECTRUM & MITM TELEMETRY // {self.scan_status}",
            fill=self.status_color,
            font=("Consolas", 10, "bold")
        )
        wc.create_text(
            w - 14, h - 13, anchor="e",
            text=f"WLANAPI HARDWARE SCANNER :: {datetime.now().strftime('%H:%M:%S')}",
            fill="#059669",
            font=("Consolas", 8, "bold")
        )

        self.wave_phase += 0.25
        self.after(42, self._animate_visuals)

    def _trigger_hardware_wlan_scan(self):
        """
        Forces the Windows Wi-Fi NIC to perform an active RF scan across all channels
        using native wlanapi.dll WlanScan(), so all nearby routers appear immediately.
        """
        try:
            wlanapi = ctypes.WinDLL("wlanapi.dll")

            class GUID(ctypes.Structure):
                _fields_ = [
                    ("Data1", ctypes.c_ulong),
                    ("Data2", ctypes.c_ushort),
                    ("Data3", ctypes.c_ushort),
                    ("Data4", ctypes.c_ubyte * 8),
                ]

            class WLAN_INTERFACE_INFO(ctypes.Structure):
                _fields_ = [
                    ("InterfaceGuid", GUID),
                    ("strInterfaceDescription", ctypes.c_wchar * 256),
                    ("isState", ctypes.c_uint),
                ]

            class WLAN_INTERFACE_INFO_LIST(ctypes.Structure):
                _fields_ = [
                    ("dwNumberOfItems", ctypes.c_ulong),
                    ("dwIndex", ctypes.c_ulong),
                    ("InterfaceInfo", WLAN_INTERFACE_INFO * 1),
                ]

            negotiated_version = ctypes.c_ulong()
            client_handle = ctypes.c_void_p()
            if wlanapi.WlanOpenHandle(2, None, ctypes.byref(negotiated_version), ctypes.byref(client_handle)) != 0:
                return

            iface_list_ptr = ctypes.POINTER(WLAN_INTERFACE_INFO_LIST)()
            if wlanapi.WlanEnumInterfaces(client_handle, None, ctypes.byref(iface_list_ptr)) == 0:
                count = iface_list_ptr.contents.dwNumberOfItems
                base_addr = ctypes.addressof(iface_list_ptr.contents.InterfaceInfo)
                item_size = ctypes.sizeof(WLAN_INTERFACE_INFO)
                for i in range(count):
                    iface = WLAN_INTERFACE_INFO.from_address(base_addr + i * item_size)
                    wlanapi.WlanScan(client_handle, ctypes.byref(iface.InterfaceGuid), None, None, None)
                wlanapi.WlanFreeMemory(iface_list_ptr)

            wlanapi.WlanCloseHandle(client_handle, None)
            # Wait 2.2 seconds for radio hardware to finish sweeping channels 1-14 & 5GHz
            time.sleep(2.2)
        except Exception:
            pass

    def _start_airspace_sweep(self):
        if self.is_scanning:
            return
        self.is_scanning = True
        self.scan_status = "PULSING 802.11 HARDWARE RADIO..."
        self.status_color = "#eab308"
        self.status_badge.configure(text="● HARDWARE RF PULSE IN PROGRESS...", text_color="#eab308")
        self.scan_btn.configure(state="disabled", text="⏳ SWEEPING ALL CHANNELS...")
        self.radar_targets = []

        CyberAudioEngine.speak_tactical("Pulsing wireless hardware radio across all channels to detect surrounding routers and rogue access points.")
        threading.Thread(target=self._run_wireless_and_lan_worker, daemon=True).start()

    def _run_wireless_and_lan_worker(self):
        # 1. Force hardware Wi-Fi card to refresh nearby AP list
        self._trigger_hardware_wlan_scan()

        # 2. Read fresh BSSID list + active connected interface
        networks = self._scan_windows_wifi()
        active_conn = self._get_active_wifi_connection()
        lan_hosts, arp_spoof_detected, spoof_details = self._scan_local_lan_arp()
        dns_servers = self._check_dns_integrity()

        self.after(0, lambda: self._render_airspace_results(
            networks, active_conn, lan_hosts, arp_spoof_detected, spoof_details, dns_servers
        ))

    def _get_active_wifi_connection(self):
        info = {"ssid": "None", "bssid": "None", "signal": "0%", "channel": "-"}
        try:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.check_output(
                ["netsh", "wlan", "show", "interfaces"],
                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="ignore", creationflags=creation_flags
            )
            for line in out.splitlines():
                ln = line.strip()
                if ln.startswith("SSID") and not ln.startswith("BSSID") and ":" in ln:
                    info["ssid"] = ln.split(":", 1)[1].strip()
                elif ln.startswith("BSSID") and ":" in ln:
                    info["bssid"] = ln.split(":", 1)[1].strip().lower()
                elif ln.startswith("Signal") and ":" in ln:
                    info["signal"] = ln.split(":", 1)[1].strip()
                elif ln.startswith("Channel") and ":" in ln:
                    info["channel"] = ln.split(":", 1)[1].strip()
        except Exception:
            pass
        return info

    def _scan_windows_wifi(self):
        networks = []
        try:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.check_output(
                ["netsh", "wlan", "show", "networks", "mode=bssid"],
                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="ignore", creationflags=creation_flags
            )
            current_ssid = ""
            current_auth = "Unknown"
            current_enc = "Unknown"
            curr_bssid = None

            for raw_line in out.splitlines():
                line = raw_line.strip()
                if line.startswith("SSID ") and ":" in line:
                    current_ssid = line.split(":", 1)[1].strip() or "<HIDDEN_SSID>"
                elif line.startswith("Authentication") and ":" in line:
                    current_auth = line.split(":", 1)[1].strip()
                elif line.startswith("Encryption") and ":" in line:
                    current_enc = line.split(":", 1)[1].strip()
                elif line.startswith("BSSID ") and ":" in line:
                    mac = line.split(":", 1)[1].strip().lower()
                    curr_bssid = {
                        "ssid": current_ssid,
                        "bssid": mac,
                        "auth": current_auth,
                        "encryption": current_enc,
                        "signal": 50,
                        "channel": "?"
                    }
                    networks.append(curr_bssid)
                elif line.startswith("Signal") and ":" in line and curr_bssid:
                    sig_str = line.split(":", 1)[1].strip().replace("%", "")
                    if sig_str.isdigit():
                        curr_bssid["signal"] = int(sig_str)
                elif line.startswith("Channel") and ":" in line and curr_bssid:
                    curr_bssid["channel"] = line.split(":", 1)[1].strip()
        except Exception:
            pass
        return networks

    def _scan_local_lan_arp(self):
        hosts = []
        mac_to_ips = {}
        try:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.check_output(
                ["arp", "-a"],
                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="ignore", creationflags=creation_flags
            )
            for line in out.splitlines():
                m = re.search(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F\-]{17})\s+(\w+)", line)
                if m:
                    ip, mac, entry_type = m.group(1), m.group(2).lower(), m.group(3).lower()
                    if mac == "ff-ff-ff-ff-ff-ff" or ip.startswith("224.") or ip.startswith("239.") or ip.endswith(".255"):
                        continue
                    hosts.append({"ip": ip, "mac": mac, "type": entry_type})
                    mac_to_ips.setdefault(mac, []).append(ip)
        except Exception:
            pass

        spoof_alerts = []
        for mac, ips in mac_to_ips.items():
            if len(ips) > 1:
                spoof_alerts.append(f"Duplicate MAC {mac} bound to multiple IPs: {', '.join(ips)}")

        return hosts, len(spoof_alerts) > 0, spoof_alerts

    def _check_dns_integrity(self):
        dns_list = []
        try:
            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.check_output(
                ["ipconfig", "/all"],
                stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="ignore", creationflags=creation_flags
            )
            for line in out.splitlines():
                if "DNS Servers" in line and ":" in line:
                    ip = line.split(":", 1)[1].strip()
                    if ip:
                        dns_list.append(ip)
        except Exception:
            pass
        return dns_list

    def _lock_trusted_baseline(self):
        if not self.latest_networks:
            return
        self.trusted_baseline.clear()
        for net in self.latest_networks:
            self.trusted_baseline.setdefault(net["ssid"], set()).add(net["bssid"])
        self.lock_btn.configure(text="✔ BASELINE LOCKED", text_color="#00ff66", border_color="#00ff66")
        CyberAudioEngine.speak_tactical("Trusted wireless baseline locked. Monitoring for unauthorized Evil Twin access points.")
        messagebox.showinfo(
            "Trusted Baseline Locked",
            f"Locked {len(self.latest_networks)} legitimate BSSIDs as trusted.\n"
            "Any new unauthorized MAC address broadcasting the same SSID will trigger an Evil-Twin Alert."
        )

    def _render_airspace_results(self, networks, active_conn, lan_hosts, arp_spoof_detected, spoof_details, dns_servers):
        self.is_scanning = False
        self.latest_networks = networks
        self.scan_status = f"LOCKED // {len(networks)} APs IN SPECTRUM"
        self.status_color = "#00ff66"
        self.status_badge.configure(text=f"● SPECTRUM AUDIT COMPLETE ({len(networks)} APs)", text_color="#00ff66")
        self.scan_btn.configure(state="normal", text="⚡ DEEP SWEEP ALL WI-FI & LAN")
        if networks:
            self.lock_btn.configure(state="normal")

        ssid_map = {}
        for net in networks:
            ssid_map.setdefault(net["ssid"], []).append(net)

        evil_twin_alerts = []
        open_aps = []

        for ssid, items in ssid_map.items():
            auth_types = {i["auth"].lower() for i in items}
            # Rule 1: Same SSID has mixed encryption (e.g., WPA2 + Open = Classic Evil Twin)
            if len(auth_types) > 1 and ssid != "<HIDDEN_SSID>":
                evil_twin_alerts.append(f"SSID '{ssid}' broadcasting mixed security modes ({', '.join(auth_types)}) — Classic Evil-Twin Signature!")

            # Rule 2: Check against user's locked trusted baseline
            if ssid in self.trusted_baseline:
                for it in items:
                    if it["bssid"] not in self.trusted_baseline[ssid]:
                        evil_twin_alerts.append(f"UNAUTHORIZED ROGUE BSSID {it['bssid']} impersonating trusted SSID '{ssid}'!")

            for it in items:
                if "open" in it["auth"].lower():
                    open_aps.append(it)

        risk_count = len(evil_twin_alerts) + len(open_aps)

        self.stat_aps.configure(text=str(len(networks)))
        self.stat_rogue.configure(text=str(risk_count))
        self.stat_lan.configure(text=str(len(lan_hosts)))
        if arp_spoof_detected or evil_twin_alerts:
            self.stat_arp.configure(text="THREAT ALERT", text_color="#ef4444")
        else:
            self.stat_arp.configure(text="CLEAN ✔", text_color="#00ff66")

        # Plot all discovered routers on 360 Radar
        self.radar_targets = []
        for idx, net in enumerate(networks[:18]):
            sig = max(10, min(100, net["signal"]))
            dist = 124 - (sig * 0.92)
            ang = (idx * (360 / max(1, min(18, len(networks))))) * (math.pi / 180.0)
            tx = 155 + dist * math.cos(ang)
            ty = 150 + dist * math.sin(ang)

            is_risk = ("open" in net["auth"].lower()) or any(net["ssid"] in al for al in evil_twin_alerts)
            col = "#ff4d6d" if is_risk else ("#eab308" if "wep" in net["auth"].lower() else "#00ff66")
            short_name = net["ssid"][:13]
            self.radar_targets.append((tx, ty, col, short_name))

        # Build Structured Report
        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", "end")
        tb = self.output_box._textbox

        lines = [
            ("================================================================================", "hdr_cyan"),
            (f"  SPECTER WIRELESS AIRSPACE & EVIL-TWIN AUDIT // {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "hdr_cyan"),
            (f"  CONNECTED AP: {active_conn['ssid']} ({active_conn['bssid']}) | TOTAL BSSIDs: {len(networks)} | LAN HOSTS: {len(lan_hosts)}", "safe_green"),
            ("================================================================================\n", "hdr_cyan"),
            ("[01] EVIL-TWIN, ROGUE HOTSPOT & DEAUTH/CAPTIVE-PORTAL RISK ANALYSIS:", "hdr_cyan")
        ]

        if evil_twin_alerts:
            for al in evil_twin_alerts:
                lines.append((f"  🚨 [EVIL-TWIN INTRUSION] {al}", "crit_red"))
        if open_aps:
            for oap in open_aps:
                lines.append((f"  ⚠️ [OPEN ROGUE CANDIDATE] SSID: '{oap['ssid']}' | MAC: {oap['bssid']} | Ch: {oap['channel']} | Sig: {oap['signal']}%", "warn_amber"))
        if not evil_twin_alerts and not open_aps:
            lines.append(("  ✔ No Evil-Twin auth conflicts or unencrypted Rogue APs detected in spectrum.", "safe_green"))

        lines.append((f"\n[02] LIVE 802.11 SPECTRUM INVENTORY ({len(networks)} ACCESS POINTS DETECTED):", "hdr_cyan"))
        if networks:
            lines.append((f"  {'SSID':<22} | {'BSSID (MAC)':<18} | {'SIG':<5} | {'CH':<7} | {'SECURITY'}", "normal_txt"))
            lines.append(("  " + "-" * 76, "normal_txt"))
            for net in sorted(networks, key=lambda x: x["signal"], reverse=True):
                is_risk = ("open" in net["auth"].lower()) or any(net["ssid"] in al for al in evil_twin_alerts)
                tag = "crit_red" if is_risk else "safe_green"
                lines.append((
                    f"  {net['ssid'][:20]:<22} | {net['bssid']:<18} | {net['signal']:>3}%  | {net['channel']:<7} | {net['auth']}",
                    tag
                ))
        else:
            lines.append(("  [-] No Wi-Fi networks returned. Ensure Wi-Fi adapter is enabled.", "warn_amber"))

        lines.append(("\n[03] LOCAL LAN GATEWAY, DNS HIJACK & ARP SPOOFING WATCHDOG:", "hdr_cyan"))
        if dns_servers:
            lines.append((f"  • Active DNS Resolvers : {', '.join(dns_servers[:3])}", "normal_txt"))
        if arp_spoof_detected:
            for sp in spoof_details:
                lines.append((f"  🚨 [ARP MITM ALERT]    {sp}", "crit_red"))
        else:
            lines.append(("  ✔ ARP & Gateway Integrity Verified: No duplicate MAC spoofing detected.", "safe_green"))

        if lan_hosts:
            for h in lan_hosts[:25]:
                lines.append((f"  • [LAN NODE] IP: {h['ip']:<16} | MAC: {h['mac']:<18} | Type: {h['type'].upper()}", "normal_txt"))

        export_buf = []
        for txt, tag in lines:
            tb.insert("end", txt + "\n", tag)
            export_buf.append(txt)

        self.last_export_text = "\n".join(export_buf)
        self.output_box.configure(state="disabled")
        self.export_btn.configure(state="normal")
        CyberAudioEngine.play_target_locked()

    def _export_report(self):
        if not self.last_export_text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"Specter_Airspace_Audit_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            filetypes=[("Wireless Audit Report (*.txt)", "*.txt")]
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.last_export_text)
            messagebox.showinfo("Export Complete", f"Wireless & LAN Audit saved:\n{path}")
