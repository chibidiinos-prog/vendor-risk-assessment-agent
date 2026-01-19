def control_to_score(present: str) -> float:
    """
    Convert a control's 'present' value into a numeric score.
    """
    val = str(present).lower()

    if val in ["true", "yes"]:
        return 1.0
    if val in ["partial", "sometimes"]:
        return 0.5
    if val in ["false", "no"]:
        return 0.0

    # Default if unclear
    return 0.5


def compute_domain_score(controls):
    """
    Compute a weighted score for a list of controls.

    controls: list of dicts like:
      {"weight": 0.2, "present": "yes"}
    """
    if not controls:
        return 1.0  # assume good if no controls provided

    num = sum(c.get("weight", 0) * control_to_score(c.get("present", "")) for c in controls)
    denom = sum(c.get("weight", 0) for c in controls)

    return num / denom if denom else 1.0


def score_to_risk_level(score: float) -> str:
    """
    Convert a 0–1 score (goodness) into a risk level.
    Higher risk = lower score.
    """
    risk = 1 - score

    if risk >= 0.7:
        return "High"
    if risk >= 0.4:
        return "Medium"
    return "Low"


def infer_impact_from_sensitivity(facts: dict) -> int:
    """
    Infer impact level (1–5) based on sensitive data types.
    """
    types = [t.lower() for t in facts.get("sensitive_data_types", [])]

    if any(t in types for t in ["pci", "credit card", "card"]):
        return 5
    if any(t in types for t in ["phi", "health"]):
        return 5
    if any(t in types for t in ["pii", "ssn", "id"]):
        return 4
    if any(t in types for t in ["financial"]):
        return 4
    if not types or "none" in types:
        return 2

    return 3


def infer_certification_requirements(facts: dict) -> dict:
    """
    Determine whether required certifications are present
    based on the types of sensitive data handled.
    """
    types = [t.lower() for t in facts.get("sensitive_data_types", [])]
    certs = [c.lower() for c in facts.get("certifications", [])]

    required = {}

    if any(t in types for t in ["pci", "credit card"]):
        required["pci_dss_required"] = "pci dss" in certs

    if any(t in types for t in ["phi", "health"]):
        required["hipaa_required"] = "hipaa" in certs

    if any(t in types for t in ["pii", "ssn"]):
        required["iso27001_required"] = "iso 27001" in certs

    return required


def score_vendor(facts: dict) -> dict:
    """
    Main scoring function that combines:
    - control scoring
    - sensitivity impact
    - certification requirements
    """

    # Score security controls if present
    controls = facts.get("security_controls", [])
    domain_score = compute_domain_score(controls)

    # Convert to risk level
    risk_level = score_to_risk_level(domain_score)

    # Impact score based on sensitive data
    impact = infer_impact_from_sensitivity(facts)

    # Required certifications
    cert_requirements = infer_certification_requirements(facts)

    return {
        "vendor_name": facts.get("vendor_name"),
        "domain_score": domain_score,
        "risk_level": risk_level,
        "impact_score": impact,
        "certification_requirements": cert_requirements,
    }


def compute_domain_scores(facts: dict) -> dict:
    """
    Compute domain-level scores based on security controls.
    Groups controls by their 'section' field.
    """
    controls = facts.get("security_controls", [])
    domains = {}

    for c in controls:
        section = c.get("section", "other")
        if section not in domains:
            domains[section] = []
        domains[section].append({
            "weight": c.get("weight", 1.0),
            "present": c.get("present", "")
        })

    # Compute weighted score for each domain
    domain_scores = {
        section: compute_domain_score(ctrls)
        for section, ctrls in domains.items()
    }

    return domain_scores


def compute_overall_risk(domain_scores: dict) -> str:
    """
    Convert domain scores into a single overall risk level.
    """
    if not domain_scores:
        return "Low"

    avg_score = sum(domain_scores.values()) / len(domain_scores)
    return score_to_risk_level(avg_score)
