import socket
import threading
import ssl
from datetime import datetime
import requests
import dns.resolver
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup

class ReconEngines:
    @staticmethod
    def get_subdomains(domain: str) -> list:
        clean_domain = domain.strip().lower().replace("https://", "").replace("http://", "").split("/")[0]
        subdomains = set()
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) OSINT-Recon-Suite/5.0'}

        # Source 1: HackerTarget API
        try:
            ht_url = f"https://api.hackertarget.com/hostsearch/?q={clean_domain}"
            ht_resp = requests.get(ht_url, headers=headers, timeout=6)
            if ht_resp.status_code == 200 and "error" not in ht_resp.text.lower():
                for line in ht_resp.text.splitlines():
                    parts = line.split(",")
                    if parts and parts[0]:
                        sub = parts[0].strip().lower()
                        if sub.endswith(clean_domain) and sub != clean_domain:
                            subdomains.add(sub)
        except Exception:
            pass

        # Source 2: AlienVault OTX
        try:
            otx_url = f"https://otx.alienvault.com/api/v1/indicators/domain/{clean_domain}/passive_dns"
            otx_resp = requests.get(otx_url, headers=headers, timeout=6)
            if otx_resp.status_code == 200:
                data = otx_resp.json()
                for record in data.get('passive_dns', []):
                    hostname = record.get('hostname', '').strip().lower()
                    if hostname.endswith(clean_domain) and hostname != clean_domain:
                        subdomains.add(hostname)
        except Exception:
            pass

        # Source 3: crt.sh
        if len(subdomains) < 10:
            try:
                crt_url = f"https://crt.sh/?q=%.{clean_domain}&output=json"
                resp = requests.get(crt_url, headers=headers, timeout=8)
                if resp.status_code == 200:
                    data = resp.json()
                    for entry in data:
                        name_val = entry.get('name_value', '')
                        for sub in name_val.split('\n'):
                            sub = sub.strip().lower()
                            if sub.startswith('*.'):
                                sub = sub[2:]
                            if sub.endswith(clean_domain) and sub != clean_domain:
                                subdomains.add(sub)
            except Exception:
                pass

        return sorted(list(subdomains))

    @staticmethod
    def _probe_single_host(sub: str) -> dict:
        target_info = {
            "subdomain": sub,
            "ip": "Unresolved",
            "status_code": "Down / Unreachable",
            "title": "N/A",
            "is_alive": False
        }

        try:
            ip = socket.gethostbyname(sub)
            target_info["ip"] = ip
        except Exception:
            return target_info

        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Enterprise-Scanner/5.0'}
        for proto in ["https://", "http://"]:
            try:
                r = requests.get(f"{proto}{sub}", headers=headers, timeout=4, verify=False, allow_redirects=True)
                target_info["status_code"] = str(r.status_code)
                target_info["is_alive"] = True

                if "text/html" in r.headers.get("Content-Type", ""):
                    soup = BeautifulSoup(r.text[:4096], 'html.parser')
                    t = soup.title.string.strip() if soup.title and soup.title.string else "No Title"
                    target_info["title"] = (t[:30] + "..") if len(t) > 30 else t
                else:
                    target_info["title"] = "Non-HTML Resource"
                break
            except Exception:
                continue

        return target_info

    @staticmethod
    def probe_subdomains_parallel(subdomains: list, max_workers: int = 15) -> list:
        results = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_sub = {executor.submit(ReconEngines._probe_single_host, s): s for s in subdomains}
            for future in as_completed(future_to_sub):
                try:
                    data = future.result()
                    results.append(data)
                except Exception:
                    pass
        return sorted(results, key=lambda x: (not x["is_alive"], x["subdomain"]))

    @staticmethod
    def audit_security_posture(response_headers: dict, raw_cookies) -> dict:
        """
        Deep-audits HTTP defense headers, directives, CORS configuration,
        and cookie security flags against OWASP ASVS standards.
        """
        findings = []
        score = 0
        total_possible = 100

        # Normalise header keys to lowercase for robust lookup
        headers_lower = {k.lower(): v for k, v in response_headers.items()}

        # 1. HSTS (Strict-Transport-Security) Audit
        hsts = headers_lower.get('strict-transport-security')
        if hsts:
            score += 20
            if 'max-age' in hsts.lower():
                try:
                    age_val = int(hsts.lower().split('max-age=')[1].split(';')[0].strip())
                    if age_val >= 15768000:
                        findings.append(("[PASS] HSTS", f"Robust policy (max-age={age_val}s)", "Low"))
                    else:
                        findings.append(("[WARN] HSTS", f"Short duration (max-age={age_val}s < 180 days)", "Medium"))
                except Exception:
                    findings.append(("[PASS] HSTS", "Present but complex format", "Low"))
            else:
                findings.append(("[WARN] HSTS", "Missing explicit max-age parameter", "Medium"))
        else:
            findings.append(("[FAIL] HSTS", "Missing Strict-Transport-Security header", "High"))

        # 2. Content-Security-Policy (CSP)
        csp = headers_lower.get('content-security-policy')
        if csp:
            score += 20
            weaknesses = []
            if "'unsafe-inline'" in csp: weaknesses.append("unsafe-inline")
            if "'unsafe-eval'" in csp: weaknesses.append("unsafe-eval")
            
            if weaknesses:
                findings.append(("[WARN] CSP", f"Permissive policy: contains {', '.join(weaknesses)}", "Medium"))
            else:
                findings.append(("[PASS] CSP", "Strict baseline policy enforced", "Low"))
        else:
            findings.append(("[FAIL] CSP", "Missing Content-Security-Policy (High XSS exposure)", "High"))

        # 3. X-Frame-Options (Clickjacking defense)
        xfo = headers_lower.get('x-frame-options')
        if xfo:
            score += 20
            findings.append(("[PASS] X-Frame-Options", f"Enforced ({xfo})", "Low"))
        else:
            findings.append(("[FAIL] X-Frame-Options", "Missing Clickjacking protection", "Medium"))

        # 4. X-Content-Type-Options (MIME-Sniffing defense)
        xcto = headers_lower.get('x-content-type-options')
        if xcto and 'nosniff' in xcto.lower():
            score += 20
            findings.append(("[PASS] X-Content-Type-Options", "nosniff directive verified", "Low"))
        else:
            findings.append(("[FAIL] X-Content-Type-Options", "Missing or misconfigured nosniff", "Medium"))

        # 5. CORS Header Inspection
        cors_origin = headers_lower.get('access-control-allow-origin')
        cors_creds = headers_lower.get('access-control-allow-credentials')
        if cors_origin == '*' and str(cors_creds).lower() == 'true':
            findings.append(("[FAIL] CORS", "Critical misconfiguration: Wildcard origin with credentials allowed", "High"))
            score = max(0, score - 15)
        elif cors_origin:
            findings.append(("[INFO] CORS", f"Configured Origin: {cors_origin}", "Informational"))
        else:
            findings.append(("[PASS] CORS", "Strict origin confinement (No open CORS headers)", "Low"))

        # 6. Cookie Security Audit (Flags: HttpOnly, Secure, SameSite)
        cookie_count = 0
        missing_httponly = 0
        missing_secure = 0
        missing_samesite = 0

        for c in raw_cookies:
            cookie_count += 1
            # Check HttpOnly
            if not getattr(c, '_rest', {}).get('HttpOnly') and 'httponly' not in getattr(c, '_rest', {}):
                # fallback check
                if not getattr(c, 'has_nonstandard_attr', lambda x: False)('HttpOnly'):
                    missing_httponly += 1
            # Check Secure flag
            if not c.secure:
                missing_secure += 1
            # Check SameSite
            samesite = getattr(c, '_rest', {}).get('SameSite') or getattr(c, '_rest', {}).get('samesite')
            if not samesite:
                missing_samesite += 1

        if cookie_count > 0:
            if missing_httponly == 0 and missing_secure == 0:
                score += 20
                findings.append(("[PASS] Cookie Defense", f"{cookie_count} cookies audited: HttpOnly & Secure flags fully enforced", "Low"))
            else:
                flaws = []
                if missing_httponly: flaws.append(f"{missing_httponly} missing HttpOnly")
                if missing_secure: flaws.append(f"{missing_secure} missing Secure flag")
                if missing_samesite: flaws.append(f"{missing_samesite} missing SameSite")
                findings.append(("[WARN] Cookie Defense", f"{cookie_count} cookies: {', '.join(flaws)}", "Medium"))
                score += 10
        else:
            # Static sites that do not set cookies
            score += 20
            findings.append(("[INFO] Cookie Defense", "No session or persistent cookies emitted by host", "Informational"))

        final_score = min(total_possible, score)
        return {
            "score": final_score,
            "findings": findings,
            "total_cookies": cookie_count,
            "flaws_detected": len([f for f in findings if f[0].startswith("[FAIL]") or f[0].startswith("[WARN]")])
        }

    @staticmethod
    def audit_ssl_certificate(domain: str, port: int = 443) -> dict:
        clean_domain = domain.split('/')[0].split(':')[0]
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE

        report = {
            "status": "Failed",
            "issuer": "Unknown",
            "subject": "Unknown",
            "expires_on": "N/A",
            "days_left": 0,
            "tls_version": "N/A",
            "cipher": "N/A",
            "san_count": 0
        }

        try:
            with socket.create_connection((clean_domain, port), timeout=6) as sock:
                with context.wrap_socket(sock, server_hostname=clean_domain) as ssock:
                    report["tls_version"] = ssock.version()
                    report["cipher"] = ssock.cipher()[0] if ssock.cipher() else "Unknown"

                    cert_dict = ssock.getpeercert()
                    if cert_dict:
                        issuer_dict = dict(x[0] for x in cert_dict.get('issuer', []))
                        report["issuer"] = issuer_dict.get('organizationName') or issuer_dict.get('commonName', 'Unknown CA')
                        
                        subj_dict = dict(x[0] for x in cert_dict.get('subject', []))
                        report["subject"] = subj_dict.get('commonName', clean_domain)

                        not_after = cert_dict.get('notAfter')
                        if not_after:
                            expire_dt = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
                            report["expires_on"] = expire_dt.strftime("%Y-%m-%d")
                            remaining_days = (expire_dt - datetime.utcnow()).days
                            report["days_left"] = max(0, remaining_days)

                        sans = cert_dict.get('subjectAltName', [])
                        report["san_count"] = len(sans)

                    report["status"] = "Valid"
        except Exception as e:
            report["error"] = str(e)

        return report

    @staticmethod
    def audit_mail_security(domain: str) -> dict:
        clean_domain = domain.split('/')[0].split(':')[0]
        mail_report = {
            "mx_found": False,
            "spf_found": False,
            "dmarc_found": False,
            "spf_record": "None",
            "dmarc_record": "None"
        }

        try:
            mx_answers = dns.resolver.resolve(clean_domain, 'MX')
            if mx_answers:
                mail_report["mx_found"] = True
        except Exception:
            pass

        try:
            txt_answers = dns.resolver.resolve(clean_domain, 'TXT')
            for rdata in txt_answers:
                txt_str = rdata.to_text().replace('"', '')
                if txt_str.startswith('v=spf1'):
                    mail_report["spf_found"] = True
                    mail_report["spf_record"] = txt_str[:60] + "..." if len(txt_str) > 60 else txt_str
                    break
        except Exception:
            pass

        try:
            dmarc_answers = dns.resolver.resolve(f"_dmarc.{clean_domain}", 'TXT')
            for rdata in dmarc_answers:
                txt_str = rdata.to_text().replace('"', '')
                if 'v=DMARC1' in txt_str:
                    mail_report["dmarc_found"] = True
                    mail_report["dmarc_record"] = txt_str[:60] + "..." if len(txt_str) > 60 else txt_str
                    break
        except Exception:
            pass

        return mail_report

    @staticmethod
    def calculate_posture_grade(score: int, cve_count: int = 0) -> dict:
        """
        Calculates letter grade and security risk tier based on
        defensive hardening score and critical CVE exposures.
        """
        effective_score = max(0, score - (cve_count * 20))

        if effective_score >= 90 and cve_count == 0:
            grade = "A+"
            tier = "EXEMPLARY DEFENSE"
            color = "#00ff66"
            action = "Host demonstrates robust security hardening aligned with ASVS standards."
        elif effective_score >= 80 and cve_count == 0:
            grade = "A"
            tier = "HARDENED POSTURE"
            color = "#10b981"
            action = "Minor configuration adjustments recommended; no critical exposures."
        elif effective_score >= 65:
            grade = "B"
            tier = "MODERATE RISK"
            color = "#eab308"
            action = "Remediate missing security headers and review cookie flags."
        elif effective_score >= 45:
            grade = "C"
            tier = "ELEVATED RISK"
            color = "#f97316"
            action = "Urgent attention required: missing fundamental defense headers / spoofing controls."
        elif effective_score >= 25:
            grade = "D"
            tier = "HIGH EXPOSURE"
            color = "#ef4444"
            action = "Immediate action needed: severe misconfigurations or known vulnerabilities detected."
        else:
            grade = "F"
            tier = "CRITICAL NON-COMPLIANT"
            color = "#dc2626"
            action = "Unprotected surface: active critical vulnerabilities or absence of security controls."

        return {
            "grade": grade,
            "tier": tier,
            "color": color,
            "effective_score": effective_score,
            "recommendation": action
        }

    @staticmethod
    def audit_perimeter_ports(host: str) -> list:
        """
        Non-intrusive socket probe for standard web and management service ports.
        Identifies exposed services on the perimeter without aggressive scanning.
        """
        service_map = {
            80: ("HTTP", "Standard Web Server (Unencrypted)", "Medium"),
            443: ("HTTPS", "Secure Web Socket (TLS/SSL)", "Low"),
            8080: ("HTTP-Proxy", "Alternative Web / Dev Gateway", "Medium"),
            8443: ("HTTPS-Alt", "Alternative Secure Web Gateway", "Low"),
            21: ("FTP", "File Transfer Protocol (Cleartext Exposure)", "High"),
            22: ("SSH", "Secure Shell Remote Management", "Medium"),
            25: ("SMTP", "Simple Mail Transfer Protocol", "Low"),
            3306: ("MySQL", "Direct Database Port Exposure", "High"),
            5432: ("PostgreSQL", "Direct Database Port Exposure", "High"),
            6379: ("Redis", "Unauthenticated Cache / Data Store Risk", "Critical")
        }

        results = []

        try:
            target_ip = socket.gethostbyname(host)
        except Exception:
            return results

        def probe_port(port, info):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            try:
                res = s.connect_ex((target_ip, port))
                if res == 0:
                    results.append({
                        "port": port,
                        "service": info[0],
                        "description": info[1],
                        "severity": info[2]
                    })
            except Exception:
                pass
            finally:
                s.close()

        threads = []
        for port, info in service_map.items():
            t = threading.Thread(target=probe_port, args=(port, info))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        return sorted(results, key=lambda x: x["port"])

    @staticmethod
    def resolve_asn_and_geo(ip: str) -> dict:
        """
        Passive reconnaissance to extract ASN, Cloud Provider, Geolocation,
        and exact Latitude/Longitude for the Global Telemetry Map.
        """
        default_data = {
            "country": "Unknown",
            "city": "Unknown",
            "org": "Proprietary Infrastructure",
            "asn": "Private / Direct Allocation",
            "cloud_provider": "Generic Datacenter",
            "lat": 37.0902,
            "lon": -95.7129
        }

        if not ip or ip == "Unresolved":
            return default_data

        try:
            resp = requests.get(f"http://ip-api.com/json/{ip}?fields=status,country,city,org,as,lat,lon", timeout=3)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "success":
                    org_name = data.get("org", "Unknown")
                    as_name = data.get("as", "Unknown")

                    cloud = "On-Prem / Independent"
                    combined = f"{org_name} {as_name}".lower()
                    if "cloudflare" in combined: cloud = "Cloudflare Global Anycast"
                    elif "amazon" in combined or "aws" in combined: cloud = "Amazon Web Services (AWS)"
                    elif "google" in combined: cloud = "Google Cloud Platform (GCP)"
                    elif "microsoft" in combined or "azure" in combined: cloud = "Microsoft Azure"
                    elif "digitalocean" in combined: cloud = "DigitalOcean Cloud"
                    elif "ovh" in combined: cloud = "OVH SAS Network"
                    elif "hetzner" in combined: cloud = "Hetzner Cloud"

                    return {
                        "country": data.get("country", "Unknown"),
                        "city": data.get("city", "Unknown"),
                        "org": org_name,
                        "asn": as_name,
                        "cloud_provider": cloud,
                        "lat": data.get("lat", 37.0902),
                        "lon": data.get("lon", -95.7129)
                    }
        except Exception:
            pass

        return default_data
