import socket
import requests
from concurrent.futures import ThreadPoolExecutor

# Known dangling CNAME providers & unclaimed HTTP response fingerprints
TAKEOVER_SIGNATURES = [
    {
        "provider": "GitHub Pages",
        "cname_patterns": [".github.io"],
        "body_fingerprints": ["There isn't a GitHub Pages site here.", "For root URLs (like http://example.com/) you must provide an index.html file"],
        "severity": "High",
        "remediation": "Remove the dangling DNS CNAME record pointing to GitHub Pages or claim the repository custom domain."
    },
    {
        "provider": "Heroku",
        "cname_patterns": [".herokuapp.com", ".herokudns.com"],
        "body_fingerprints": ["No such app", "herokucdn.com/error-pages/no-such-app.html"],
        "severity": "High",
        "remediation": "Delete the orphaned CNAME record or re-bind the custom domain inside your Heroku dashboard."
    },
    {
        "provider": "AWS S3 Bucket",
        "cname_patterns": [".s3.amazonaws.com", ".s3-website"],
        "body_fingerprints": ["NoSuchBucket", "The specified bucket does not exist"],
        "severity": "Critical",
        "remediation": "Remove the stale DNS CNAME record or recreate and lock down the referenced S3 bucket."
    },
    {
        "provider": "Microsoft Azure",
        "cname_patterns": [".azurewebsites.net", ".cloudapp.net", ".trafficmanager.net"],
        "body_fingerprints": ["404 Web Site not found", "Error 404 - Web app not found"],
        "severity": "High",
        "remediation": "Remove the unused Azure DNS CNAME record from your authoritative zone."
    },
    {
        "provider": "Netlify / Vercel",
        "cname_patterns": [".netlify.app", ".vercel.app", ".now.sh"],
        "body_fingerprints": ["Not Found - Request ID:", "The deployment could not be found on Vercel"],
        "severity": "Medium",
        "remediation": "Verify domain ownership in Netlify/Vercel project settings or purge the stale CNAME."
    },
    {
        "provider": "Shopify / Fastly / Pantheonsite",
        "cname_patterns": [".myshopify.com", ".fastly.net", ".pantheonsite.io"],
        "body_fingerprints": ["Sorry, this shop is currently unavailable.", "Fastly error: unknown domain:", "404 error unknown site!"],
        "severity": "High",
        "remediation": "Decommission the orphaned CNAME record pointing to third-party SaaS hosting."
    }
]


class SubdomainTakeoverAuditor:
    """
    Passive DNS CNAME & Unclaimed Cloud Endpoint Posture Auditor.
    Identifies dangling DNS records that expose an organization to domain hijacking.
    """

    @staticmethod
    def _resolve_cname_chain(hostname):
        try:
            canonical, aliases, _ = socket.gethostbyname_ex(hostname)
            chain = [a for a in aliases if a != hostname]
            if canonical and canonical != hostname:
                chain.append(canonical)
            return chain
        except socket.gaierror:
            return []
        except Exception:
            return []

    @classmethod
    def check_single_subdomain(cls, subdomain):
        cname_chain = cls._resolve_cname_chain(subdomain)
        if not cname_chain:
            return None

        joined_cnames = " -> ".join(cname_chain).lower()

        for sig in TAKEOVER_SIGNATURES:
            if any(pat in joined_cnames for pat in sig["cname_patterns"]):
                # Verify HTTP response body for unclaimed endpoint marker
                matched_body = False
                for scheme in ("https://", "http://"):
                    try:
                        resp = requests.get(
                            f"{scheme}{subdomain}",
                            headers={"User-Agent": "Specter-OSINT-Auditor/5.0"},
                            timeout=5,
                            verify=False,
                            allow_redirects=True
                        )
                        body = resp.text or ""
                        if any(fp.lower() in body.lower() for fp in sig["body_fingerprints"]):
                            matched_body = True
                            break
                    except Exception:
                        continue

                if matched_body:
                    return {
                        "subdomain": subdomain,
                        "cname_target": cname_chain[-1],
                        "provider": sig["provider"],
                        "severity": sig["severity"],
                        "status": "DANGLING_VULNERABLE",
                        "remediation": sig["remediation"]
                    }
                else:
                    return {
                        "subdomain": subdomain,
                        "cname_target": cname_chain[-1],
                        "provider": sig["provider"],
                        "severity": "Info",
                        "status": "ACTIVE_CLOUD_CNAME",
                        "remediation": "Cloud CNAME is actively bound and serving valid content."
                    }
        return None

    @classmethod
    def audit_subdomains(cls, subdomains, max_workers=8):
        """Audits a list of subdomains in parallel for dangling CNAME risks."""
        unique_subs = list(dict.fromkeys(subdomains))[:35]
        findings = []
        if not unique_subs:
            return findings

        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            for res in pool.map(cls.check_single_subdomain, unique_subs):
                if res:
                    findings.append(res)

        # Sort vulnerable findings first
        findings.sort(key=lambda x: 0 if x["status"] == "DANGLING_VULNERABLE" else 1)
        return findings