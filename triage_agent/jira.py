"""Minimal Jira Cloud issue creation using only the standard library. Dry-run by default."""
import base64
import json
import os
import urllib.request


def create_issue(ticket: dict, dry_run: bool = True) -> str:
    if dry_run:
        return f"[dry-run] would create: {ticket['summary']}"
    base = os.environ["JIRA_BASE_URL"].rstrip("/")
    auth = base64.b64encode(f"{os.environ['JIRA_EMAIL']}:{os.environ['JIRA_API_TOKEN']}".encode()).decode()
    body = {
        "fields": {
            "project": {"key": os.environ["JIRA_PROJECT_KEY"]},
            "summary": ticket["summary"],
            "description": ticket["description"],
            "issuetype": {"name": "Task"},
        }
    }
    req = urllib.request.Request(
        f"{base}/rest/api/2/issue",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())["key"]
