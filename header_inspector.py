class DeepHeaderCookieInspector:
    """
    Deep Defensive HTTP Security Header, CSP & Cookie Posture Auditor.
    Generates actionable Nginx / Apache server hardening snippets.
    """

    HEADER_POLICIES = [
        {
            "header": "Strict-Transport-Security",
            "severity": "High",
            "description": "Enforces HTTPS connections and prevents SSL-stripping downgrade attacks.",
            "nginx_fix": 'add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;',
            "apache_fix": 'Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"'
        },
        {
            "header": "Content-Security-Policy",
            "severity": "High",
            "description": "Restricts unauthorized script/frame sources to mitigate XSS and data injection.",
            "nginx_fix": 'add_header Content-Security-Policy "default-src \'self\'; object-src \'none\'; frame-ancestors \'self\';" always;',
            "apache_fix": 'Header always set Content-Security-Policy "default-src \'self\'; object-src \'none\'; frame-ancestors \'self\';"'
        },
        {
            "header": "X-Frame-Options",
            "severity": "Medium",
            "description": "Protects users against clickjacking attacks inside external iframes.",
            "nginx_fix": 'add_header X-Frame-Options "SAMEORIGIN" always;',
            "apache_fix": 'Header always set X-Frame-Options "SAMEORIGIN"'
        },
        {
            "header": "X-Content-Type-Options",
            "severity": "Medium",
            "description": "Prevents browsers from MIME-sniffing responses away from declared Content-Type.",
            "nginx_fix": 'add_header X-Content-Type-Options "nosniff" always;',
            "apache_fix": 'Header always set X-Content-Type-Options "nosniff"'
        },
        {
            "header": "Referrer-Policy",
            "severity": "Low",
            "description": "Controls how much referrer URL data is shared during cross-origin navigation.",
            "nginx_fix": 'add_header Referrer-Policy "strict-origin-when-cross-origin" always;',
            "apache_fix": 'Header always set Referrer-Policy "strict-origin-when-cross-origin"'
        },
        {
            "header": "Permissions-Policy",
            "severity": "Low",
            "description": "Disables unused browser hardware APIs (camera, microphone, geolocation).",
            "nginx_fix": 'add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;',
            "apache_fix": 'Header always set Permissions-Policy "geolocation=(), microphone=(), camera=()"'
        }
    ]

    @classmethod
    def inspect(cls, headers, cookies=None):
        """Audits response headers and cookies, returning missing policies, cookie flags, and Nginx fixes."""
        norm_headers = {k.lower(): v for k, v in (headers or {}).items()}
        missing_headers = []
        present_headers = []
        nginx_snippets = []

        for policy in cls.HEADER_POLICIES:
            h_name = policy["header"]
            val = norm_headers.get(h_name.lower())
            if val:
                present_headers.append({"header": h_name, "value": val[:80]})
            else:
                missing_headers.append({
                    "header": h_name,
                    "severity": policy["severity"],
                    "description": policy["description"],
                    "nginx_fix": policy["nginx_fix"],
                    "apache_fix": policy["apache_fix"]
                })
                nginx_snippets.append(policy["nginx_fix"])

        # Inspect Cookies for Secure / HttpOnly / SameSite flags
        cookie_issues = []
        if cookies:
            for c in cookies:
                flags_missing = []
                if not getattr(c, "secure", False):
                    flags_missing.append("Secure")
                rest = getattr(c, "_rest", {}) or {}
                rest_keys = {k.lower(): v for k, v in rest.items()}
                if "httponly" not in rest_keys:
                    flags_missing.append("HttpOnly")
                if "samesite" not in rest_keys:
                    flags_missing.append("SameSite")

                if flags_missing:
                    cookie_issues.append({
                        "cookie_name": c.name,
                        "missing_flags": flags_missing,
                        "severity": "Medium" if "HttpOnly" in flags_missing or "Secure" in flags_missing else "Low"
                    })

        return {
            "present_headers": present_headers,
            "missing_headers": missing_headers,
            "cookie_issues": cookie_issues,
            "nginx_hardening_block": "\n".join(nginx_snippets)
        }