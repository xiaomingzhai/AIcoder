"""Validation utilities."""
from typing import Any, Dict
from decimal import Decimal


def validate_json_structure(data: Dict[str, Any], schema: Dict[str, Any]) -> tuple[bool, str]:
    """Validate JSON structure against schema.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(data, dict):
        return False, "Data must be a dictionary"
    
    # Check for required 'codes' array
    if "codes" not in data:
        return False, "Missing required field: 'codes'"
    
    if not isinstance(data["codes"], list):
        return False, "Field 'codes' must be an array"
    
    # Validate each code entry
    for idx, code in enumerate(data["codes"]):
        if not isinstance(code, dict):
            return False, f"Code at index {idx} must be an object"
        
        if "code" not in code:
            return False, f"Code at index {idx} missing required field: 'code'"
        
        if "confidence" in code:
            conf = code["confidence"]
            if not isinstance(conf, (int, float, Decimal)):
                return False, f"Code at index {idx} has invalid confidence type"
            if not (0.0 <= float(conf) <= 1.0):
                return False, f"Code at index {idx} has confidence out of range [0.0, 1.0]"
    
    return True, ""


def validate_confidence_score(confidence: Any) -> bool:
    """Validate confidence score is in range [0.0, 1.0]."""
    try:
        conf_float = float(confidence)
        return 0.0 <= conf_float <= 1.0
    except (ValueError, TypeError):
        return False

