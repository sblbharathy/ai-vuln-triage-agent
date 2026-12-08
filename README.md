# ai-vuln-triage-agent

Turns raw vulnerability findings into prioritized, ready-to-work tickets.

**Priority is deterministic; the AI only writes the remediation text.** Scoring uses CVSS, whether the CVE is in CISA's Known Exploited Vulnerabilities (KEV) catalog, and whether the asset is internet-facing. That keeps priorities reproducible and auditable. Claude drafts the summary, fix steps and verification for each finding. With no API key the tool falls back to a built-in template, so it runs anywhere.

## How it works

```
findings.json -> scoring (P1-P4 + SLA) -> remediation draft (Claude or template) -> tickets.json -> Jira (optional)
```

| Priority | Rule (simplified) | SLA |
|---|---|---|
| P1 | In KEV and internet-facing, or in KEV with CVSS 9+ | 2 days |
| P2 | In KEV, or CVSS 9+ and internet-facing, or CVSS 7+ and internet-facing | 7 days |
| P3 | CVSS 7+ internal, or CVSS 4-6.9 | 30 days |
| P4 | Everything else | 90 days |

Edit `triage_agent/scoring.py` to match your own policy.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# offline mode (no API key needed)
python -m triage_agent.main

# AI-drafted remediation
export ANTHROPIC_API_KEY=...
python -m triage_agent.main

# create real Jira issues (default is dry run)
export JIRA_BASE_URL=https://yourorg.atlassian.net JIRA_EMAIL=you@example.com \
       JIRA_API_TOKEN=... JIRA_PROJECT_KEY=SEC
python -m triage_agent.main --create-jira

pytest
```

The model defaults to `claude-sonnet-5-5`; override it with `CLAUDE_MODEL`.

## Input format

See `sample_data/findings.json`. Each finding needs `id, asset, cve, title, cvss, kev, internet_facing, package`. The sample data uses public CVEs and made-up assets. Adapt the loader to your scanner's export (Rapid7, Nessus, Trivy and so on).

## Safety notes

- Only the finding fields are sent to the model. Don't include secrets or customer data in findings.
- AI output is a draft; a human reviews the ticket before work starts.
- Credentials come from environment variables and are never stored.

## Roadmap

- Fetch KEV and EPSS data automatically
- Rapid7 InsightVM and Trivy importers
- Slack notifications for P1 findings

MIT licensed.
