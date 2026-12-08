"""Deterministic, explainable priority scoring. The AI only drafts remediation text;
priority is never left to a model so results are reproducible and auditable."""

SLA_DAYS = {"P1": 2, "P2": 7, "P3": 30, "P4": 90}


def priority(finding: dict) -> str:
    cvss = float(finding.get("cvss", 0))
    kev = bool(finding.get("kev", False))
    exposed = bool(finding.get("internet_facing", False))
    if kev and exposed:
        return "P1"
    if kev or (cvss >= 9.0 and exposed):
        return "P2" if not (kev and cvss >= 9.0) else "P1"
    if cvss >= 7.0:
        return "P2" if exposed else "P3"
    if cvss >= 4.0:
        return "P3"
    return "P4"


def reason(finding: dict) -> str:
    bits = [f"CVSS {finding.get('cvss')}"]
    if finding.get("kev"):
        bits.append("listed in CISA KEV (exploited in the wild)")
    bits.append("internet-facing" if finding.get("internet_facing") else "internal only")
    return ", ".join(bits)
