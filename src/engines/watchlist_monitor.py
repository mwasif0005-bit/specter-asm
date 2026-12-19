import customtkinter as ctk
import sqlite3
import json
import socket
from datetime import datetime
from engines.recon_engines import ReconEngines
from ui.audio_effects import CyberAudioEngine

DB_PATH = "specter_recon.db"


class WatchlistStorage:
    """SQLite storage & posture drift analyzer for monitored domains."""

    @staticmethod
    def init_table():
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS target_watchlist (
                domain TEXT PRIMARY KEY,
                baseline_score INTEGER,
                baseline_grade TEXT,
                baseline_ports TEXT,
                baseline_waf TEXT,
                last_checked TEXT,
                drift_status TEXT
            )
        """)
        conn.commit()
        conn.close()

    @classmethod
    def add_or_update_target(cls, domain, score, grade, open_ports, waf):
        cls.init_table()
        clean = domain.replace("https://", "").replace("http://", "").split("/")[0].strip().lower()
        ports_list = sorted([p.get("port") for p in (open_ports or []) if isinstance(p, dict)])
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT baseline_score, baseline_ports, baseline_waf FROM target_watchlist WHERE domain = ?", (clean,))
        row = cur.fetchone()

        drift_notes = []
        if row:
            old_score, old_ports_json, old_waf = row
            old_ports = json.loads(old_ports_json or "[]")
            new_ports = [p for p in ports_list if p not in old_ports]

            if score < old_score:
                drift_notes.append(f"SCORE DROPPED ({old_score} -> {score})")
            if new_ports:
                drift_notes.append(f"NEW PORTS EXPOSED: {new_ports}")
            if old_waf and "None" not in old_waf and ("None" in str(waf) or not waf):
                drift_notes.append("EDGE WAF SHIELD LOST")

        status = " | ".join(drift_notes) if drift_notes else "STABLE / BASELINE LOCKED"

        cur.execute("""
            INSERT OR REPLACE INTO target_watchlist
            (domain, baseline_score, baseline_grade, baseline_ports, baseline_waf, last_checked, drift_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (clean, int(score), str(grade), json.dumps(ports_list), str(waf), now_str, status))
        conn.commit()
        conn.close()
        return status

    @classmethod
    def get_all(cls):
        cls.init_table()
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT domain, baseline_score, baseline_grade, baseline_ports, baseline_waf, last_checked, drift_status FROM target_watchlist ORDER BY last_checked DESC")
        rows = cur.fetchall()
        conn.close()
        return rows

    @classmethod
    def remove_target(cls, domain):
        cls.init_table()
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("DELETE FROM target_watchlist WHERE domain = ?", (domain,))
        conn.commit()
        conn.close()


class WatchlistMonitorPage(ctk.CTkFrame):
    """
    Single-Window Full-Screen Continuous Attack Surface Watchlist & Drift Monitor.
    """
    def __init__(self, parent, on_dashboard_callback, on_trigger_scan_callback):
        super().__init__(parent, fg_color="#020804")
        self.on_dashboard_callback = on_dashboard_callback
        self.on_trigger_scan_callback = on_trigger_scan_callback
        WatchlistStorage.init_table()

        # Top Header
        hdr = ctk.CTkFrame(self, height=48, fg_color="#010503", corner_radius=0)
        hdr.pack(fill="x", side="top")
        ctk.CTkLabel(hdr, text="👁️ CONTINUOUS WATCHLIST // POSTURE DRIFT & PERIMETER MONITOR", font=("Consolas", 13, "bold"), text_color="#00ff66").pack(side="left", padx=20)
        ctk.CTkLabel(hdr, text="AUTO-DRIFT DETECTION ENGINE", font=("Consolas", 11, "bold"), text_color="#38bdf8").pack(side="right", padx=20)

        # Bottom Navigation Bar
        bottom = ctk.CTkFrame(self, height=54, fg_color="#010503", corner_radius=0, border_width=1, border_color="#062c14")
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)

        ctk.CTkButton(
            bottom,
            text="[ ⌂ RETURN TO MAIN DASHBOARD ➔ ]",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=280,
            height=36,
            command=self._go_dashboard
        ).pack(side="right", padx=20)

        # Control Bar (Add Domain / Quick Re-Audit)
        ctrl = ctk.CTkFrame(self, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        ctrl.pack(fill="x", padx=25, pady=(15, 10))

        ctk.CTkLabel(ctrl, text="ADD DOMAIN TO WATCHLIST:", font=("Consolas", 11, "bold"), text_color="#00ff66").pack(side="left", padx=(15, 10), pady=12)
        self.domain_entry = ctk.CTkEntry(ctrl, placeholder_text="e.g. example.com", font=("Consolas", 12), fg_color="#020804", border_color="#00ff66", text_color="#34d399", width=280, height=34)
        self.domain_entry.pack(side="left", padx=(0, 10), pady=12)

        ctk.CTkButton(
            ctrl,
            text="+ ADD & LOCK BASELINE",
            font=("Consolas", 11, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            width=190,
            height=34,
            command=self._add_domain_action
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            ctrl,
            text="⚡ FULL SCAN SELECTED",
            font=("Consolas", 11, "bold"),
            fg_color="#061c10",
            hover_color="#0b3820",
            text_color="#38bdf8",
            border_width=1,
            border_color="#38bdf8",
            width=180,
            height=34,
            command=self._scan_entered_domain
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            ctrl,
            text="✕ REMOVE",
            font=("Consolas", 11, "bold"),
            fg_color="#1f0909",
            hover_color="#450a0a",
            text_color="#ef4444",
            border_width=1,
            border_color="#ef4444",
            width=110,
            height=34,
            command=self._remove_entered_domain
        ).pack(side="right", padx=15)

        # Watchlist Table Display
        body = ctk.CTkFrame(self, fg_color="#040d07", corner_radius=12, border_width=2, border_color="#00ff66")
        body.pack(fill="both", expand=True, padx=25, pady=(5, 15))

        self.table_box = ctk.CTkTextbox(body, font=("Consolas", 11), fg_color="#020804", text_color="#a7f3d0", border_width=0)
        self.table_box.pack(fill="both", expand=True, padx=16, pady=16)

    def refresh_view(self):
        self.table_box.configure(state="normal")
        self.table_box.delete("1.0", "end")

        rows = WatchlistStorage.get_all()
        header = f"{'DOMAIN':<24} | {'GRADE':<6} | {'SCORE':<7} | {'PORTS':<18} | {'LAST CHECKED':<19} | {'DRIFT STATUS'}\n"
        self.table_box.insert("end", header)
        self.table_box.insert("end", "=" * 115 + "\n")

        if not rows:
            self.table_box.insert("end", "\n[!] Watchlist is empty. Any domain you scan is automatically tracked here, or add one above.\n")
        else:
            for dom, sc, gr, ports_json, waf, checked, status in rows:
                ports_str = ",".join(str(p) for p in json.loads(ports_json or "[]")) or "None"
                flag = "⚠️" if "DROPPED" in status or "NEW PORTS" in status or "LOST" in status else "✔"
                line = f"{dom:<24} | {gr:<6} | {str(sc)+'/100':<7} | {ports_str:<18} | {checked:<19} | {flag} {status}\n"
                self.table_box.insert("end", line)

        self.table_box.configure(state="disabled")

    def _add_domain_action(self):
        dom = self.domain_entry.get().strip()
        if not dom:
            return
        clean = dom.replace("https://", "").replace("http://", "").split("/")[0].strip().lower()
        ports = ReconEngines.audit_perimeter_ports(clean)
        WatchlistStorage.add_or_update_target(clean, 85, "B", ports, "Baseline Pending")
        CyberAudioEngine.play_target_blip()
        self.refresh_view()

    def _scan_entered_domain(self):
        dom = self.domain_entry.get().strip()
        if dom:
            self.on_trigger_scan_callback(dom, "Web Tech Fingerprint")

    def _remove_entered_domain(self):
        dom = self.domain_entry.get().strip().replace("https://", "").replace("http://", "").split("/")[0].strip().lower()
        if dom:
            WatchlistStorage.remove_target(dom)
            self.refresh_view()

    def _go_dashboard(self):
        self.on_dashboard_callback()
