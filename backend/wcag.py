from typing import List, Dict, Any
import math

def luminance(hex_color: str) -> float:
    c = hex_color.lstrip('#')
    r = int(c[0:2], 16) / 255.0
    g = int(c[2:4], 16) / 255.0
    b = int(c[4:6], 16) / 255.0
    f = lambda u: u/12.92 if u <= 0.03928 else ((u+0.055)/1.055)**2.4
    return 0.2126*f(r) + 0.7152*f(g) + 0.0722*f(b)

def contrast_ratio(fg: str, bg: str) -> float:
    L1 = luminance(fg) + 0.05
    L2 = luminance(bg) + 0.05
    return max(L1, L2) / min(L1, L2)

def check_contrast(node: Dict[str, Any], parent_fill: str = "#FFFFFF") -> List[Dict[str, Any]]:
    issues = []
    fg = (node.get("fills") or ["#000000"])[0]
    bg = parent_fill
    cr = round(contrast_ratio(fg, bg), 2)
    if cr < 4.5:
        issues.append({"id": node["id"], "rule": "contrast", "value": cr, "message": f"Low contrast ({cr})"})
    return issues

def check_font_size(node: Dict[str, Any]) -> List[Dict[str, Any]]:
    issues = []
    fs = node.get("fontSize")
    if fs is not None and fs < 12:
        issues.append({"id": node["id"], "rule": "fontSize", "value": fs, "message": f"Font size {fs}px below recommended"})
    return issues

def check_tap_target(node: Dict[str, Any]) -> List[Dict[str, Any]]:
    issues = []
    w, h = node.get("w", 0), node.get("h", 0)
    if w < 44 or h < 44:
        issues.append({"id": node["id"], "rule": "tapTarget", "value": f"{w}x{h}", "message": "Tap target below 44x44px"})
    return issues

def check_grid(node: Dict[str, Any], grid: int = 4) -> List[Dict[str, Any]]:
    issues = []
    x, y = round(node.get("x", 0)), round(node.get("y", 0))
    if x % grid != 0 or y % grid != 0:
        issues.append({"id": node["id"], "rule": "grid", "value": f"{x},{y}", "message": "Off-grid alignment"})
    return issues

def run_all(graph: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    issues = []
    by_id = {n["id"]: n for n in graph}
    for n in graph:
        parent = by_id.get(n.get("parent"))
        parent_fill = (parent.get("fills") or ["#FFFFFF"])[0] if parent else "#FFFFFF"
        if n.get("type") == "TEXT":
            issues += check_contrast(n, parent_fill)
            issues += check_font_size(n)
            issues += check_tap_target(n)
        issues += check_grid(n)
    return issues
