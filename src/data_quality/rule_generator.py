EXPECTED_RULE_TYPES = {
    "min",
    "max",
    "non-negative",
    "positive",
    "length"
}

EXPECTED_RESPONSE_FIELDS = {
    "column_rules",
    "excluded_columns"
}

def validate_rule_type(rule_type: str) -> bool:
    """Validate if the provided rule type is in the expected rule types."""
    return rule_type in EXPECTED_RULE_TYPES

def validate_rule_parameters(rule: dict) -> bool:
    """check whether a rule contains valid parameters"""

    rule_type = rule["type"]

    if rule_type in {"min","max"}:
        return (
            "value" in rule
            and isinstance(rule["value"],(int,float))
            and not isinstance(rule["value"], bool)
        )

    elif rule_type in {"non-negative", "positive"}:
        return "value" not in rule

    elif rule_type == "length":
        return (
            "value" in rule
            and isinstance(rule["value"], int)
            and not isinstance(rule["value"], bool)
            and rule["value"] > 0
        )

    return False
