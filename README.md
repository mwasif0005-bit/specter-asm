# specter-asm
Defensive Attack Surface Management (ASM) and auditing desktop suite in Python (CustomTkinter, SQLite3) featuring 8 parallel recon engines, MITRE ATT&amp;CK co-pilot, forensics lab, and multi-format reporting.
# SPECTER ASM v5.0 — Enterprise Recon, JS X-Ray & Defense Suite

A modular desktop Attack Surface Management (ASM) and external security auditing suite built with **Python**, **CustomTkinter**, and **SQLite3**. Designed for authorized posture reviews, academic security demonstrations, and defensive reporting.

## Scope & Authorization
Use this tool only on systems, domains, and lab environments where you have explicit authorization. It is structured for external auditing, exposure visibility, and remediation planning rather than unauthorized intrusion.

## Core Capabilities
- **8 Parallel Recon Engines:** Multi-threaded auditing across web tech fingerprinting, domain/ASN telemetry, WAF detection, subdomain & CNAME checks, SSL/mail posture, hash analysis, URL probing, and SQLite3 scan vault history.
- **Endpoint & JS X-Ray:** Inspects discovered paths, redirects, protected routes, and JavaScript bundles to compute risk scores.
- **Radar, Topology & Decryption Views:** Interactive war-room screens for route telemetry, port/TLS radar sweeps, header hardening checks, and grade verdicts.
- **Shadow-AI Co-Pilot & Threat Briefings:** Maps exposures to MITRE ATT&CK techniques, prioritizes vectors, and provides hardening guidance plus NGINX/WAF configuration snippets.
- **Forensics Lab & Drift Monitoring:** Utilities for JWT, Base64/Hex, TLS, and entropy inspection, paired with watchlist drift tracking.
- **Multi-Format Exports:** Generates structured reports in PDF, HTML, CSV, and JSON.

## Repository Layout
```text
specter-asm/
├── docs/              # Architecture notes, presentation assets, screenshots
├── src/
│   ├── main.py        # Application entry point
│   ├── db/            # SQLite3 persistence layer
│   ├── engines/       # Recon, X-Ray, CVE, takeover, monitor, and export modules
│   ├── ai_copilot/    # MITRE mapping and threat briefing logic
│   └── ui/            # CustomTkinter HUD, radar, topology, and lab views
├── tests/             # Test package placeholder
├── requirements.txt
└── LICENSE
