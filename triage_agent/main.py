"""CLI: triage findings -> prioritized tickets (JSON) -> optional Jira creation."""
import argparse
import json
from pathlib import Path

from .jira import create_issue
from .remediation import draft
from .scoring import SLA_DAYS, priority, reason


def build_ticket(finding: dict) -> dict:
    p = priority(finding)
    plan = draft(finding)
    steps = "\n".join(f"- {s}" for s in plan["steps"])
    description = (
        f"{plan['summary']}\n\nWhy {p}: {reason(finding)}\nSLA: {SLA_DAYS[p]} days\n\n"
        f"Remediation steps:\n{steps}\n\nVerification: {plan['verification']}\n"
        f"(drafted by: {plan['source']})"
    )
    return {
        "finding_id": finding["id"],
        "priority": p,
        "sla_days": SLA_DAYS[p],
        "summary": f"[{p}] {finding['cve']} - {finding['title']} on {finding['asset']}",
        "description": description,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="AI-assisted vulnerability triage")
    ap.add_argument("--input", default="sample_data/findings.json")
    ap.add_argument("--output", default="out/tickets.json")
    ap.add_argument("--create-jira", action="store_true", help="create real Jira issues (default: dry run)")
    args = ap.parse_args()

    findings = json.loads(Path(args.input).read_text())
    tickets = sorted((build_ticket(f) for f in findings), key=lambda t: t["priority"])
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(tickets, indent=2))
    for t in tickets:
        print(create_issue(t, dry_run=not args.create_jira))
    print(f"\n{len(tickets)} tickets written to {args.output}")


if __name__ == "__main__":
    main()
