# Threat model

| STRIDE class | Surface | Control |
|---|---|---|
| Spoofing | A claim file presents a different passage | Document hash and byte spans must match; this does not authenticate the author. |
| Tampering | Report, snapshot, or CI workflow altered | Versioned source; archive fingerprints; pinned Actions and scoped CI tokens. |
| Repudiation | A rule outcome cannot be reproduced | Retain input SHA-256, span offsets, tool version and stable rule identifiers. |
| Information disclosure | A private report accidentally becomes a public fixture | No web uploads; CI only packages a fixed public subset, never arbitrary input files. |
| Denial of service | Files or arrays too large to parse | CLI byte/claim bounds and static web files; fetch step limits upstream archive and CSV size. |
| Elevation of privilege | Excerpts interpreted as HTML, or external URL injection | Render text with `textContent`, enforce CSP and exact source origin/paths; no runtime credentials. |

No security claim is made about source authors, local OS protections, or any
deployment outside the provided static workflow.

CI checks the resolved Maven dependency coordinates and versions against OSV.
No source files, user records, or repository credentials are sent to that API.
The audit is not a guarantee against undisclosed issues.
