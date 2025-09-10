from typing import Dict, Any, List
import json

def tokenized_fix(issue: Dict[str, Any], tokens: Dict[str, Any]) -> Dict[str, Any]:
    # Simple token-grounded fix
    if issue["rule"] == "contrast":
        return {"action": "adjustColor", "value": tokens["colors"].get("text", "#111111"), "reason": "Map to text token for contrast"}
    if issue["rule"] == "fontSize":
        target = max(tokens["typography"]["scale"][2], 14)
        return {"action": "setFontSize", "value": target, "reason": "Increase to base readable size"}
    if issue["rule"] == "tapTarget":
        return {"action": "expandBounds", "value": 44, "reason": "Minimum tap target per WCAG"}
    if issue["rule"] == "grid":
        return {"action": "snapToGrid", "value": 4, "reason": "Align to 4px grid"}
    return {"action": "noop", "value": None, "reason": "No fix available"}

def ab_variants(node: Dict[str, Any], tokens: Dict[str, Any]) -> List[Dict[str, Any]]:
    # Dummy A/B/C variants grounded in tokens
    return [
        {"variant": "A", "color": tokens["colors"]["text"], "fontSize": tokens["typography"]["scale"][2]},
        {"variant": "B", "color": tokens["colors"]["primary"], "fontSize": tokens["typography"]["scale"][3]},
        {"variant": "C", "color": tokens["colors"]["muted"], "fontSize": tokens["typography"]["scale"][1]},
    ]
