import re


def check_evidence_sufficiency(question: str, evidence: list[dict]) -> str | None:
    """
    Return an abstention reason for unsupported safety-critical specifications.
    Return None when these specific checks do not identify a problem.
    """

    question_lower = question.lower()
    evidence_text = " ".join(
        str(item.get("content", "")) for item in evidence
    ).lower()

    # Exact brake-pad minimum thickness
    asks_pad_thickness = (
        "brake" in question_lower
        and "thickness" in question_lower
        and any(word in question_lower for word in ("minimum", "exact", "service"))
    )

    if asks_pad_thickness:
        if "never infer a minimum service thickness" in evidence_text:
            return (
                "The retrieved documentation explicitly prohibits inferring "
                "minimum brake-pad service thickness without the exact OEM specification."
            )

        has_measurement = bool(
            re.search(r"\b\d+(?:\.\d+)?\s*(?:mm|millimetres|millimeters)\b", evidence_text)
        )

        if not has_measurement:
            return "No supported brake-pad minimum thickness measurement was found."

    # Exact torque specifications
    asks_torque = "torque" in question_lower and any(
        word in question_lower for word in ("exact", "specification", "spec")
    )

    if asks_torque:
        has_torque_value = bool(
            re.search(
                r"\b\d+(?:\.\d+)?\s*(?:nm|n·m|lb[- ]?ft|ft[- ]?lb)\b",
                evidence_text,
            )
        )

        if not has_torque_value:
            return "No supported torque value or tightening specification was found."

    # VIN-specific part-number compatibility
    asks_vin_part = (
        "vin" in question_lower
        and "part number" in question_lower
    )

    if asks_vin_part:
        has_part_number = bool(
            re.search(r"\b(?:part|oem)\s*(?:number|no\.?)\s*[:#-]?\s*[a-z0-9-]{4,}\b",
                      evidence_text)
        )

        if not has_part_number:
            return "No VIN-specific compatible replacement part number was found."

    return None
