"""JSON parsing utilities."""

import json
import re
from typing import Any, Dict, Optional


def extract_json_from_text(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract JSON from text that may contain markdown code blocks or other text.
    
    Args:
        text: Text containing JSON
    
    Returns:
        Parsed JSON dict or None if parsing fails
    """
    # Try to find JSON in code block
    code_block_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
    match = re.search(code_block_pattern, text, re.DOTALL)
    
    if match:
        json_str = match.group(1)
    else:
        # Try to find raw JSON object
        json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
        match = re.search(json_pattern, text, re.DOTALL)
        if match:
            json_str = match.group(0)
        else:
            json_str = text.strip()
    
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None


def safe_json_parse(json_str: str, default: Any = None) -> Any:
    """
    Safely parse JSON string with a default fallback.
    
    Args:
        json_str: JSON string to parse
        default: Default value if parsing fails
    
    Returns:
        Parsed JSON or default value
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default
