import re

class CVECorrelator:
    VULN_DATABASE = [
        {
            "tech": "apache",
            "regex": r"apache[/ ]?2\.4\.49",
            "cve": "CVE-2021-41773",
            "severity": "CRITICAL",
            "cvss": 9.8,
            "description": "Path traversal and remote code execution flaw in Apache HTTP Server 2.4.49.",
            "remediation": "Upgrade immediately to Apache HTTP Server 2.4.51 or later."
        },
        {
            "tech": "apache",
            "regex": r"apache[/ ]?2\.4\.50",
            "cve": "CVE-2021-42013",
            "severity": "CRITICAL",
            "cvss": 9.8,
            "description": "Incomplete fix for CVE-2021-41773 path traversal / RCE.",
            "remediation": "Upgrade to Apache HTTP Server 2.4.51 or later."
        },
        {
            "tech": "nginx",
            "regex": r"nginx[/ ]?(0\.[0-9.]+|1\.[0-9]\.|1\.1[0-7]\.)",
            "cve": "CVE-2021-23017",
            "severity": "HIGH",
            "cvss": 7.7,
            "description": "1-byte memory overwrite in resolver component for Nginx versions 0.6.18 through 1.20.0.",
            "remediation": "Update to Nginx 1.20.1+, 1.21.0+, or disable internal DNS resolver."
        },
        {
            "tech": "wordpress",
            "regex": r"wordpress[/ ]?(5\.[0-7]|5\.8\.[0-2]|4\.[0-9])",
            "cve": "CVE-2022-21661",
            "severity": "HIGH",
            "cvss": 8.0,
            "description": "SQL Injection vulnerability via WP_Query in WordPress core.",
            "remediation": "Update WordPress core to the latest stable release (6.x branch)."
        },
        {
            "tech": "wordpress",
            "regex": r"wordpress[/ ]?(5\.0|4\.[0-9])",
            "cve": "CVE-2019-8942",
            "severity": "HIGH",
            "cvss": 8.8,
            "description": "Remote Code Execution via path traversal in image cropping handling.",
            "remediation": "Apply security maintenance patch or upgrade WordPress."
        },
        {
            "tech": "jquery",
            "regex": r"jquery[/ ]?(1\.[0-9.]+|2\.[0-9.]+|3\.[0-4]\.)",
            "cve": "CVE-2020-11022",
            "severity": "MEDIUM",
            "cvss": 6.1,
            "description": "Cross-site scripting (XSS) in jQuery.htmlPrefilter passing untrusted HTML.",
            "remediation": "Upgrade to jQuery 3.5.0 or newer."
        },
        {
            "tech": "php",
            "regex": r"php[/ ]?(5\.[0-9.]+|7\.[0-3]\.)",
            "cve": "CVE-2019-11043",
            "severity": "CRITICAL",
            "cvss": 9.8,
            "description": "Buffer underflow in PHP-FPM causing Remote Code Execution on Nginx configurations.",
            "remediation": "Migrate from End-of-Life PHP branches to currently maintained PHP versions (8.x)."
        }
    ]

    @classmethod
    def correlate(cls, server_banner: str, cms_banner: str, frontend_stack: str) -> list:
        findings = []
        combined_text = f"{server_banner} {cms_banner} {frontend_stack}".lower()

        for entry in cls.VULN_DATABASE:
            pattern = entry["regex"]
            if re.search(pattern, combined_text, re.IGNORECASE):
                findings.append({
                    "cve_id": entry["cve"],
                    "severity": entry["severity"],
                    "cvss": entry["cvss"],
                    "component": entry["tech"].upper(),
                    "summary": entry["description"],
                    "fix": entry["remediation"]
                })

        return findings