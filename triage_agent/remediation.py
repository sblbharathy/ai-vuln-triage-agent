"""Remediation drafting: Claude API when ANTHROPIC_API_KEY is set, offline template otherwise."""
import json
import os

SYSTEM = (
    "You are a vulnerability remediation assistant for a security team. "
    "Given one finding, reply with ONLY a JSON object with keys: "
    "summary (one sentence), steps (array of 3-5 short imperative strings), "
    "verification (one sentence on how to confirm the fix). "
    "Do not invent CVE details; if unsure, say to check the vendor advisory."
)


def offline_draft(finding: dict) -> dict:
    return {
        "summary": f"Remediate {finding['cve']} in {finding['package']} on {finding['asset']}.",
        "steps": [
            f"Check the vendor advisory for {finding['cve']} and the fixed version.",
            f"Upgrade or patch {finding['package']} in a test environment first.",
            "Deploy the fix through the normal change process.",
            "Re-scan the asset to confirm the finding is closed.",
        ],
        "verification": "Re-run the scanner and confirm the finding no longer appears.",
        "source": "offline-template",
    }


def ai_draft(finding: dict) -> dict:
    import anthropic  # imported lazily so offline mode needs no dependency

    client = anthropic.Anthropic()
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
    msg = client.messages.create(
        model=model,
        max_tokens=600,
        system=SYSTEM,
        messages=[{"role": "user", "content": json.dumps(finding)}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    text = text.strip().removeprefix("```json").removesuffix("```").strip()
    data = json.loads(text)
    data["source"] = f"claude:{model}"
    return data


def draft(finding: dict) -> dict:
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return ai_draft(finding)
        except Exception as exc:  # fall back rather than lose the ticket
            result = offline_draft(finding)
            result["note"] = f"AI draft failed ({type(exc).__name__}); used template"
            return result
    return offline_draft(finding)
