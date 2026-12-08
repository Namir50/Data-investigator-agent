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


def validate_column_config(config: dict) -> bool:
    """Validate the rule configuration for one column."""

    if not isinstance(config, dict):
        return False

    if not isinstance(config.get("reasoning"), str):
        return False

    if not isinstance(config.get("rules"), list):
        return False

    for rule in config["rules"]:

        if not isinstance(rule, dict):
            return False

        if "type" not in rule:
            return False

        if not validate_rule_type(rule["type"]):
            return False

        if not validate_rule_parameters(rule):
            return False

    return True


def validate_ai_response_structure(response: dict) -> bool:
    """Validate the overall structure of the AI response."""

    if not isinstance(response, dict):
        return False

    if set(response.keys()) != EXPECTED_RESPONSE_FIELDS:
        return False

    if not isinstance(response["column_rules"], dict):
        return False

    if not isinstance(response["excluded_columns"], list):
        return False

    return True


def validate_column_rules(column_rules: dict) -> bool:
    """Validate the configurations of all columns."""

    for column, config in column_rules.items():

        if not isinstance(column, str):
            return False

        if not validate_column_config(config):
            return False

    return True


def validate_excluded_columns(excluded_columns: list) -> bool:
    """Validate the excluded columns section of the AI response."""

    for item in excluded_columns:

        if not isinstance(item, dict):
            return False

        if not isinstance(item.get("column"), str):
            return False

        if not isinstance(item.get("reason"), str):
            return False

    return True


def validate_column_names(response: dict, available_columns: list) -> bool:
    """Check whether AI-generated column names exist in the dataset."""

    for column in response["column_rules"]:

        if column not in available_columns:
            return False

    for item in response["excluded_columns"]:

        if item["column"] not in available_columns:
            return False

    return True


def validate_column_conflicts(response: dict) -> bool:
    """Check whether a column is both included and excluded."""

    rule_columns = set(response["column_rules"].keys())

    excluded_columns = {
        item["column"]
        for item in response["excluded_columns"]
    }

    conflicts = rule_columns.intersection(excluded_columns)

    return len(conflicts) == 0


def validate_ai_response(response: dict,available_columns: list) -> bool:
    """Validate the complete AI-generated response."""

    if not validate_ai_response_structure(response):
        return False

    if not validate_column_rules(response["column_rules"]):
        return False

    if not validate_excluded_columns(response["excluded_columns"]):
        return False

    if not validate_column_names(response, available_columns):
        return False

    if not validate_column_conflicts(response):
        return False

    return True