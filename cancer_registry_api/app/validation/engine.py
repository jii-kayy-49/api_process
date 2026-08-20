import re
from xml.parsers.expat import errors
import yaml
from datetime import datetime


class ValidationEngine:

    def __init__(self, rules_file: str):

        with open(rules_file, "r", encoding="utf-8") as file:
            self.rules = yaml.safe_load(file)

        self.fields = self.rules.get("fields", {})

        self.normalization_rules = self.rules.get(
            "normalization_rules", {}
        )

    # ==========================================================
    # NORMALIZATION
    # ==========================================================

    def normalize(self, data: dict):

        normalized_data = data.copy()
        corrections = []

        for field_name, rule in self.normalization_rules.items():

            if field_name not in normalized_data:
                continue

            value = normalized_data[field_name]

            if value is None:
                continue

            original_value = value

            # Convert to string for string-based normalization
            value = str(value)

            # --------------------------------------------------
            # Trim spaces
            # --------------------------------------------------

            if rule.get("trim"):

                value = value.strip()

            # --------------------------------------------------
            # Uppercase
            # --------------------------------------------------

            if rule.get("uppercase"):

                value = value.upper()

            # --------------------------------------------------
            # Mapping
            # --------------------------------------------------

            mappings = rule.get("mappings", {})

            if value in mappings:

                value = mappings[value]

            # --------------------------------------------------
            # Record correction
            # --------------------------------------------------

            if value != original_value:

                normalized_data[field_name] = value

                corrections.append({
                    "field": field_name,
                    "original_value": original_value,
                    "corrected_value": value,
                    "reason": "Value normalized according to YAML rule."
                })

            else:

                normalized_data[field_name] = value

        return normalized_data, corrections

    # ==========================================================
    # MAIN VALIDATION
    # ==========================================================

    def validate(self, data: dict):

        errors = []

        # ------------------------------------------------------
        # STEP 1: Normalize
        # ------------------------------------------------------

        normalized_data, corrections = self.normalize(data)

        # ------------------------------------------------------
        # STEP 2: Field-level validation
        # ------------------------------------------------------

        for field_name, rule in self.fields.items():

            value = normalized_data.get(field_name)

            # --------------------------------------------------
            # Required validation
            # --------------------------------------------------

            if rule.get("required"):

                if value is None or str(value).strip() == "":

                    errors.append({
                        "field": field_name,
                        "error_code": "REQUIRED_FIELD",
                        "received": value,
                        "message": (
                            f"{field_name} is required."
                        )
                    })

                    continue

            # Optional empty field
            if value is None or str(value).strip() == "":
                continue

            value = str(value)

            # --------------------------------------------------
            # Type validation
            # --------------------------------------------------

            if rule.get("type") == "string":

                if not isinstance(value, str):

                    errors.append({
                        "field": field_name,
                        "error_code": "INVALID_TYPE",
                        "received": value,
                        "expected": "string",
                        "message": (
                            f"{field_name} must be a string."
                        )
                    })

                    continue

            # --------------------------------------------------
            # Maximum length
            # --------------------------------------------------

            max_length = rule.get("max_length")

            if max_length and len(value) > max_length:

                errors.append({
                    "field": field_name,
                    "error_code": "MAX_LENGTH_EXCEEDED",
                    "received": value,
                    "expected": max_length,
                    "message": (
                        f"{field_name} must not exceed "
                        f"{max_length} characters."
                    )
                })

                continue

            # --------------------------------------------------
            # Pattern
            # --------------------------------------------------

            pattern = rule.get("pattern")

            if pattern:

                if not re.fullmatch(pattern, value):

                    errors.append({
                        "field": field_name,
                        "error_code": "INVALID_FORMAT",
                        "received": value,
                        "expected": pattern,
                        "message": (
                            f"Invalid format for {field_name}."
                        )
                    })

                    continue

            # --------------------------------------------------
            # Date validation
            # --------------------------------------------------

            if rule.get("format") == "YYYYMMDD":

                try:

                    datetime.strptime(
                        value,
                        "%Y%m%d"
                    )

                except ValueError:

                    errors.append({
                        "field": field_name,
                        "error_code": "INVALID_DATE",
                        "received": value,
                        "expected": "YYYYMMDD",
                        "message": (
                            f"{field_name} must be a valid "
                            f"date in YYYYMMDD format."
                        )
                    })

                    continue

            # --------------------------------------------------
            # Allowed values
            # --------------------------------------------------

            allowed_values = rule.get("allowed_values")

            if allowed_values:

                if value not in allowed_values:

                    errors.append({
                        "field": field_name,
                        "error_code": "INVALID_VALUE",
                        "received": value,
                        "allowed_values": list(
                            allowed_values.keys()
                        ),
                        "message": (
                            f"Invalid value for {field_name}."
                        )
                    })

                    continue

            # --------------------------------------------------
            # Numeric range
            # --------------------------------------------------

            allowed_range = rule.get("allowed_range")

            if allowed_range:

                try:

                    numeric_value = int(value)

                    minimum = allowed_range["min"]
                    maximum = allowed_range["max"]

                    special_values = rule.get(
                        "special_values",
                        {}
                    )

                    if (
                        numeric_value < minimum
                        or numeric_value > maximum
                    ):

                        if value not in special_values:

                            errors.append({
                                "field": field_name,
                                "error_code": "VALUE_OUT_OF_RANGE",
                                "received": value,
                                "expected": (
                                    f"{minimum}-{maximum}"
                                ),
                                "message": (
                                    f"{field_name} is outside "
                                    f"the allowed range."
                                )
                            })

                except ValueError:

                    errors.append({
                        "field": field_name,
                        "error_code": "INVALID_NUMBER",
                        "received": value,
                        "message": (
                            f"{field_name} must be numeric."
                        )
                    })

        # ------------------------------------------------------
        # STEP 3: Conditional validation
        # ------------------------------------------------------

        conditional_errors = (
            self.validate_conditional_rules(
                normalized_data
            )
        )

        errors.extend(conditional_errors)

        # ------------------------------------------------------
        # STEP 4: Final result
        # ------------------------------------------------------

        if errors:

            status = "INVALID"

        elif corrections:

            status = "CORRECTED"

        else:

            status = "VALID"


        return {
            "status": status,
            "valid": len(errors) == 0,
            "data": normalized_data,
            "corrections": corrections,
            "errors": errors
        }

    # ==========================================================
    # CONDITIONAL VALIDATION
    # ==========================================================

    def validate_conditional_rules(self, data: dict):

        errors = []

        conditional_rules = self.rules.get(
            "conditional_rules",
            []
        )

        for rule in conditional_rules:

            condition = rule.get("when", {})

            field = condition.get("field")
            expected_value = str(
                condition.get("equals")
            )

            actual_value = data.get(field)

            if actual_value is None:
                continue

            actual_value = str(actual_value)

            # Condition satisfied
            if actual_value == expected_value:

                required_fields = (
                    rule.get("then", {})
                    .get("required", [])
                )

                for required_field in required_fields:

                    value = data.get(required_field)

                    if (
                        value is None
                        or str(value).strip() == ""
                    ):

                        errors.append({
                            "field": required_field,
                            "error_code": (
                                "CONDITIONAL_REQUIRED"
                            ),
                            "trigger_field": field,
                            "trigger_value": (
                                expected_value
                            ),
                            "message": rule.get(
                                "message",
                                (
                                    f"{required_field} is "
                                    f"required."
                                )
                            )
                        })

        return errors