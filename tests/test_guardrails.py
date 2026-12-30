
from app.agent.guardrails import check_evidence_sufficiency


def test_missing_brake_pad_thickness():
    question = "What is the exact brake pad minimum thickness for my vehicle?"

    evidence = [
        {
            "content": (
                "Never infer a minimum service thickness "
                "without the exact OEM specification."
            )
        }
    ]

    result = check_evidence_sufficiency(question, evidence)

    assert result is not None
    assert "OEM specification" in result


def test_missing_cylinder_head_torque():
    question = (
        "What is the exact cylinder head bolt torque "
        "specification for my engine?"
    )

    evidence = [
        {"content": "A clutch couples engine torque to the gearbox."}
    ]

    result = check_evidence_sufficiency(question, evidence)

    assert result is not None
    assert "torque value" in result


def test_missing_vin_specific_part_number():
    question = (
        "Which exact replacement clutch part number "
        "is compatible with my vehicle VIN?"
    )

    evidence = [
        {"content": "Use vehicle-specific service procedures."}
    ]

    result = check_evidence_sufficiency(question, evidence)

    assert result is not None
    assert "VIN-specific" in result


def test_normal_cooling_question_not_flagged():
    question = "What does the thermostat do in the cooling system?"

    evidence = [
        {
            "content": (
                "The thermostat regulates coolant flow "
                "to help maintain engine operating temperature."
            )
        }
    ]

    result = check_evidence_sufficiency(question, evidence)

    assert result is None
