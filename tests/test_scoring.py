from triage_agent.scoring import priority


def test_kev_and_exposed_is_p1():
    assert priority({"cvss": 8.8, "kev": True, "internet_facing": True}) == "P1"


def test_kev_critical_internal_is_p1():
    assert priority({"cvss": 9.8, "kev": True, "internet_facing": False}) == "P1"


def test_high_internal_not_kev_is_p3():
    assert priority({"cvss": 7.4, "kev": False, "internet_facing": False}) == "P3"


def test_low_is_p4():
    assert priority({"cvss": 2.0, "kev": False, "internet_facing": False}) == "P4"
