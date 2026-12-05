---
name: dragon3-devsecops
description: Apply threat modeling and layered security verification for authorized
  projects.
---
Identify assets, trust boundaries, data classification and threat scenarios. Apply OWASP ASVS/API principles; check object authorization, tenant isolation, sessions, CSRF, XSS, injection, SSRF, file uploads, CORS, secret storage, rate limits, payment webhook verification, logging redaction and recovery. Use Semgrep, Gitleaks, OSV, Trivy and existing SonarQube when installed; use ZAP only against explicitly authorized local/test targets. No exploit against third parties. Triage findings, fix and rerun; report severity and residual risk. No secrets in logs or uploads. Missing scanner is not pass. Separate approval for deployment or billing.
