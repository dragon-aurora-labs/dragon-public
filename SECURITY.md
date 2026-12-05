# Security policy

## Status

DRAGON v3.0.0-beta.1 is a public beta. It is not a security certification and does not
provide an OS sandbox. Host permissions and sandboxes remain authoritative.

## Reporting a vulnerability

Do not report vulnerabilities, credential exposures or exploit details in public issues.
Use **Security ? Report a vulnerability** on this repository (GitHub private vulnerability
reporting). Include the affected version/commit, component, impact, safe reproduction,
environment and suggested mitigation.

Use synthetic data and redact secrets. Do not access another user's data, test third-party
systems without authorization, or perform disruptive testing.

## Handling

The maintainer will triage, reproduce in an isolated environment, assess impact, prepare a
fix and regression tests, and coordinate disclosure. No response-time SLA is promised.

Optional tools, models and provider accounts are external and retain their own security
policies. DRAGON's permission layer is a host policy, not an OS sandbox.
