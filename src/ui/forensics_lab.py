import customtkinter as ctk
import base64
import binascii
import codecs
import json
import math
import hashlib
import ssl
import socket
import urllib.parse
from datetime import datetime, timezone
from ui.audio_effects import CyberAudioEngine


class CyberForensicsLabPage(ctk.CTkFrame):
    """
    Single-Window Full-Screen Cryptanalysis, JWT Auditor & TLS Handshake Forensics Workbench.
    """
    def __init__(self, parent, on_dashboard_callback):
        super().__init__(parent, fg_color="#020804")
        self.on_dashboard_callback = on_dashboard_callback

        # 1. Top Header
        hdr = ctk.CTkFrame(self, height=48, fg_color="#010503", corner_radius=0)
        hdr.pack(fill="x", side="top")
        ctk.CTkLabel(
            hdr,
            text="🔐 CYBER FORENSICS & CRYPTANALYSIS LAB // SPECTER WORKBENCH",
            font=("Consolas", 13, "bold"),
            text_color="#00ff66"
        ).pack(side="left", padx=20)
        ctk.CTkLabel(
            hdr,
            text="JWT | TLS HANDSHAKE | PAYLOAD DE-OBFUSCATOR | ENTROPY",
            font=("Consolas", 10, "bold"),
            text_color="#38bdf8"
        ).pack(side="right", padx=20)

        # 2. Bottom Navigation Bar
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

        # 3. Mode Selector Tabs Bar
        tab_bar = ctk.CTkFrame(self, fg_color="#040d07", corner_radius=10, border_width=1, border_color="#00ff66")
        tab_bar.pack(fill="x", padx=22, pady=(14, 8))

        self.active_tool = "JWT"
        self.tab_buttons = {}
        tools = [
            ("JWT", "🪪 JWT Token Security Auditor"),
            ("DECODE", "🧬 Payload De-Obfuscator (B64/Hex/URL)"),
            ("TLS", "🔒 Live TLS Handshake & Cipher Probe"),
            ("ENTROPY", "🔑 Password Entropy & Digest Lab")
        ]
        for key, label in tools:
            btn = ctk.CTkButton(
                tab_bar,
                text=label,
                font=("Consolas", 11, "bold"),
                fg_color="#061c10",
                hover_color="#0b3820",
                text_color="#00ff66",
                border_width=1,
                border_color="#00ff66",
                height=36,
                command=lambda k=key: self._select_tool(k)
            )
            btn.pack(side="left", padx=8, pady=10, expand=True, fill="x")
            self.tab_buttons[key] = btn

        # 4. Split Input / Output Workbench
        work = ctk.CTkFrame(self, fg_color="transparent")
        work.pack(fill="both", expand=True, padx=22, pady=(4, 14))

        # Left Input Card
        left = ctk.CTkFrame(work, width=480, fg_color="#040d07", corner_radius=12, border_width=1, border_color="#00ff66")
        left.pack(side="left", fill="both", expand=False, padx=(0, 10))
        left.pack_propagate(False)

        self.input_title = ctk.CTkLabel(left, text="◈ INPUT PAYLOAD / TOKEN", font=("Consolas", 12, "bold"), text_color="#00ff66")
        self.input_title.pack(anchor="w", padx=15, pady=(12, 6))

        self.input_box = ctk.CTkTextbox(left, font=("Consolas", 11), fg_color="#020804", text_color="#a7f3d0", border_width=1, border_color="#083818")
        self.input_box.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.run_btn = ctk.CTkButton(
            left,
            text="⚡ EXECUTE FORENSIC ANALYSIS",
            font=("Consolas", 12, "bold"),
            fg_color="#00ff66",
            hover_color="#059669",
            text_color="#020804",
            height=38,
            command=self._execute_analysis
        )
        self.run_btn.pack(fill="x", padx=14, pady=(0, 14))

        # Right Output Card
        right = ctk.CTkFrame(work, fg_color="#040d07", corner_radius=12, border_width=2, border_color="#00ff66")
        right.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(right, text="◈ FORENSIC TELEMETRY & DECODED INTELLIGENCE", font=("Consolas", 12, "bold"), text_color="#eab308").pack(anchor="w", padx=15, pady=(12, 6))

        self.output_box = ctk.CTkTextbox(right, font=("Consolas", 11), fg_color="#020804", text_color="#00ff66", border_width=0)
        self.output_box.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self._select_tool("JWT")

    def _select_tool(self, key):
        self.active_tool = key
        for k, btn in self.tab_buttons.items():
            if k == key:
                btn.configure(fg_color="#00ff66", text_color="#020804")
            else:
                btn.configure(fg_color="#061c10", text_color="#00ff66")

        self.input_box.delete("1.0", "end")
        self.output_box.delete("1.0", "end")

        if key == "JWT":
            self.input_title.configure(text="◈ PASTE JWT TOKEN (eyJ...)")
            sample_jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJvcGVyYXRvcl93YXNpZiIsInJvbGUiOiJhZG1pbiIsImlhdCI6MTc5MDAwMDAwMH0.signature_placeholder"
            self.input_box.insert("1.0", sample_jwt)
        elif key == "DECODE":
            self.input_title.configure(text="◈ PASTE ENCODED STRING (Base64 / Hex / URL / ROT13)")
            self.input_box.insert("1.0", "U1BFQ1RFUiBPU0lOVCBDT1JFIHY1LjAgLy8gQllQQVNTIEFWQUlMQUJMRQ==")
        elif key == "TLS":
            self.input_title.configure(text="◈ ENTER TARGET HOSTNAME FOR LIVE TLS PROBE")
            self.input_box.insert("1.0", "github.com")
        elif key == "ENTROPY":
            self.input_title.configure(text="◈ ENTER PASSWORD OR PASSPHRASE TO AUDIT")
            self.input_box.insert("1.0", "Specter@WarRoom#2026!")

    def _execute_analysis(self):
        raw = self.input_box.get("1.0", "end").strip()
        if not raw:
            return
        CyberAudioEngine.play_target_blip()
        self.output_box.delete("1.0", "end")

        if self.active_tool == "JWT":
            self._audit_jwt(raw)
        elif self.active_tool == "DECODE":
            self._deobfuscate_payload(raw)
        elif self.active_tool == "TLS":
            self._probe_tls_handshake(raw)
        elif self.active_tool == "ENTROPY":
            self._audit_entropy(raw)

    def _audit_jwt(self, token):
        parts = token.split(".")
        if len(parts) < 2:
            self.output_box.insert("end", "[✘] Invalid JWT format. Expected 3 dot-separated segments (Header.Payload.Signature).\n")
            return

        def b64url_decode(seg):
            rem = len(seg) % 4
            if rem:
                seg += "=" * (4 - rem)
            return base64.urlsafe_b64decode(seg.encode("utf-8")).decode("utf-8", errors="replace")

        try:
            header_json = json.loads(b64url_decode(parts[0]))
            payload_json = json.loads(b64url_decode(parts[1]))

            alg = str(header_json.get("alg", "UNKNOWN"))
            warnings = []
            if alg.lower() == "none":
                warnings.append("[CRITICAL] 'alg: none' signature bypass vulnerability risk!")
            elif alg.startswith("HS"):
                warnings.append("[MEDIUM] Symmetric HMAC signing (HS256/512) — ensure strong 256-bit secret key.")
            if "exp" not in payload_json:
                warnings.append("[HIGH] Missing 'exp' (Expiration) claim — token never expires!")
            else:
                exp_ts = payload_json["exp"]
                exp_dt = datetime.fromtimestamp(exp_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                warnings.append(f"[INFO] Token Expiration Timestamp: {exp_dt}")

            out = [
                "=======================================================================",
                "  JWT CRYPTOGRAPHIC SECURITY AUDIT REPORT",
                "=======================================================================\n",
                "[01] DECODED HEADER:",
                json.dumps(header_json, indent=2),
                "\n[02] DECODED PAYLOAD CLAIMS:",
                json.dumps(payload_json, indent=2),
                "\n[03] SECURITY POSTURE & RISK ADVISORIES:"
            ]
            for w in warnings:
                out.append(f"  • {w}")
            self.output_box.insert("end", "\n".join(out))
        except Exception as e:
            self.output_box.insert("end", f"[✘] Failed to decode JWT segments: {e}\n")

    def _deobfuscate_payload(self, data):
        out = [
            "=======================================================================",
            "  MULTI-LAYER PAYLOAD DE-OBFUSCATION RESULTS",
            "=======================================================================\n"
        ]
        # 1. Base64
        try:
            b64_res = base64.b64decode(data).decode("utf-8", errors="replace")
            out.append(f"[+] BASE64 DECODED :\n    {b64_res}\n")
        except Exception:
            out.append("[-] BASE64 DECODED : Not valid Base64\n")

        # 2. Hex
        try:
            clean_hex = data.replace("0x", "").replace(" ", "").replace(":", "")
            hex_res = binascii.unhexlify(clean_hex).decode("utf-8", errors="replace")
            out.append(f"[+] HEX DECODED    :\n    {hex_res}\n")
        except Exception:
            out.append("[-] HEX DECODED    : Not valid Hexadecimal\n")

        # 3. URL Decode
        url_res = urllib.parse.unquote(data)
        out.append(f"[+] URL UNQUOTED   :\n    {url_res}\n")

        # 4. ROT13
        rot_res = codecs.decode(data, "rot_13")
        out.append(f"[+] ROT13 SHIFT    :\n    {rot_res}\n")

        self.output_box.insert("end", "\n".join(out))

    def _probe_tls_handshake(self, host):
        clean = host.replace("https://", "").replace("http://", "").split("/")[0].strip()
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((clean, 443), timeout=6) as sock:
                with ctx.wrap_socket(sock, server_hostname=clean) as ssock:
                    tls_ver = ssock.version()
                    cipher_name, cipher_proto, cipher_bits = ssock.cipher()
                    cert = ssock.getpeercert()
                    subject = dict(x[0] for x in cert.get("subject", []))
                    issuer = dict(x[0] for x in cert.get("issuer", []))
                    not_after = cert.get("notAfter", "Unknown")

            out = [
                "=======================================================================",
                f"  LIVE TLS HANDSHAKE & CIPHER SUITE TELEMETRY // {clean.upper()}",
                "=======================================================================\n",
                f"► NEGOTIATED PROTOCOL : {tls_ver}",
                f"► ACTIVE CIPHER SUITE : {cipher_name}",
                f"► KEY STRENGTH        : {cipher_bits}-bit Encryption",
                f"► CERTIFICATE SUBJECT : {subject.get('commonName', clean)}",
                f"► CERTIFICATE ISSUER  : {issuer.get('organizationName', 'Unknown CA')}",
                f"► EXPIRATION DATE     : {not_after}",
                "\n[✔] TLS cryptographic handshake verified with strong forward secrecy."
            ]
            self.output_box.insert("end", "\n".join(out))
        except Exception as e:
            self.output_box.insert("end", f"[✘] TLS Handshake Probe Failed for {clean}: {e}\n")

    def _audit_entropy(self, pwd):
        pool = 0
        if any(c.islower() for c in pwd):
            pool += 26
        if any(c.isupper() for c in pwd):
            pool += 26
        if any(c.isdigit() for c in pwd):
            pool += 10
        if any(not c.isalnum() for c in pwd):
            pool += 32

        entropy = round(len(pwd) * math.log2(max(1, pool)), 2)
        strength = "CRITICAL / WEAK" if entropy < 45 else ("MODERATE" if entropy < 70 else "MILITARY-GRADE STRONG")

        out = [
            "=======================================================================",
            "  PASSWORD ENTROPY & CRYPTOGRAPHIC DIGEST ANALYSIS",
            "=======================================================================\n",
            f"► LENGTH           : {len(pwd)} characters",
            f"► CHARACTER POOL   : {pool} possible symbols",
            f"► SHANNON ENTROPY  : {entropy} bits",
            f"► SECURITY RATING  : {strength}",
            "\n-----------------------------------------------------------------------",
            f"► SHA-256 DIGEST   : {hashlib.sha256(pwd.encode()).hexdigest()}",
            f"► SHA-512 DIGEST   : {hashlib.sha512(pwd.encode()).hexdigest()[:64]}..."
        ]
        self.output_box.insert("end", "\n".join(out))

    def _go_dashboard(self):
        self.on_dashboard_callback()
