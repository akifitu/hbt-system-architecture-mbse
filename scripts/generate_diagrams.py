#!/usr/bin/env python3
"""
Diagram Generator

Generates SVG diagrams from the YAML model:
  1. System Context Diagram
  2. Logical Architecture Block Diagram
  3. Interface Matrix Diagram

Uses inline SVG generation (no external tool dependencies).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List

from model_loader import (
    get_boundary_interfaces,
    get_external_actors,
    get_logical_blocks,
    get_logical_interfaces,
    load_model,
)


EXPORTS_DIR = Path(__file__).resolve().parent.parent / "exports"


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------------------------------------------------------------------------
# 1. System Context Diagram
# ---------------------------------------------------------------------------
def generate_system_context_svg(model: Dict[str, Any]) -> str:
    actors = get_external_actors(model)
    interfaces = get_boundary_interfaces(model)

    cx, cy = 500, 350
    system_w, system_h = 220, 100
    radius = 260
    n = len(actors)

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 700" '
                 'font-family="Segoe UI, system-ui, sans-serif">')

    # Background
    lines.append('<rect width="1000" height="700" fill="#0f172a"/>')

    # Title
    lines.append(f'<text x="500" y="35" text-anchor="middle" fill="#38bdf8" '
                 f'font-size="20" font-weight="700">System Context Diagram</text>')
    lines.append(f'<text x="500" y="55" text-anchor="middle" fill="#94a3b8" '
                 f'font-size="12">Tactical Communications System (TCS)</text>')

    # Central system box
    lines.append(f'<rect x="{cx - system_w//2}" y="{cy - system_h//2}" '
                 f'width="{system_w}" height="{system_h}" rx="10" '
                 f'fill="#1e3a5f" stroke="#38bdf8" stroke-width="2"/>')
    lines.append(f'<text x="{cx}" y="{cy - 10}" text-anchor="middle" fill="#e2e8f0" '
                 f'font-size="14" font-weight="600">Tactical Comms</text>')
    lines.append(f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" fill="#e2e8f0" '
                 f'font-size="14" font-weight="600">System (TCS)</text>')

    # Actors arranged in circle
    actor_positions = {}
    for i, actor in enumerate(actors):
        angle = (2 * math.pi * i / n) - math.pi / 2
        ax = cx + radius * math.cos(angle)
        ay = cy + radius * math.sin(angle)
        actor_positions[actor["id"]] = (ax, ay)

        # Actor box
        aw, ah = 140, 50
        color = "#22c55e" if actor.get("type") == "human" else "#a78bfa"
        lines.append(f'<rect x="{ax - aw//2}" y="{ay - ah//2}" width="{aw}" height="{ah}" '
                     f'rx="8" fill="#1e293b" stroke="{color}" stroke-width="1.5"/>')
        # Wrap name
        name = _escape(actor["name"])
        lines.append(f'<text x="{ax}" y="{ay + 4}" text-anchor="middle" fill="#e2e8f0" '
                     f'font-size="11">{name}</text>')

        # Connection line
        lines.append(f'<line x1="{cx}" y1="{cy}" x2="{ax}" y2="{ay}" '
                     f'stroke="#334155" stroke-width="1" stroke-dasharray="4,3"/>')

    # Legend
    lines.append('<rect x="20" y="640" width="12" height="12" rx="2" fill="#1e293b" stroke="#22c55e"/>')
    lines.append('<text x="38" y="651" fill="#94a3b8" font-size="10">Human Actor</text>')
    lines.append('<rect x="130" y="640" width="12" height="12" rx="2" fill="#1e293b" stroke="#a78bfa"/>')
    lines.append('<text x="148" y="651" fill="#94a3b8" font-size="10">External System</text>')

    lines.append('</svg>')
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 2. Logical Architecture Block Diagram
# ---------------------------------------------------------------------------
def generate_logical_architecture_svg(model: Dict[str, Any]) -> str:
    blocks = get_logical_blocks(model)
    interfaces = get_logical_interfaces(model)

    # Layout: 3 columns
    cols = 3
    rows = math.ceil(len(blocks) / cols)
    bw, bh = 260, 120
    gap_x, gap_y = 40, 40
    margin_x, margin_y = 60, 80
    total_w = margin_x * 2 + cols * bw + (cols - 1) * gap_x
    total_h = margin_y + 50 + rows * bh + (rows - 1) * gap_y + 60

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" '
                 f'font-family="Segoe UI, system-ui, sans-serif">')
    lines.append(f'<rect width="{total_w}" height="{total_h}" fill="#0f172a"/>')

    # Title
    lines.append(f'<text x="{total_w//2}" y="35" text-anchor="middle" fill="#38bdf8" '
                 f'font-size="20" font-weight="700">Logical Architecture</text>')
    lines.append(f'<text x="{total_w//2}" y="55" text-anchor="middle" fill="#94a3b8" '
                 f'font-size="12">Functional Block Decomposition</text>')

    colors = ["#38bdf8", "#a78bfa", "#22c55e", "#f59e0b", "#ef4444", "#ec4899",
              "#14b8a6", "#f97316", "#6366f1"]

    block_positions = {}
    for i, block in enumerate(blocks):
        col = i % cols
        row = i // cols
        x = margin_x + col * (bw + gap_x)
        y = margin_y + 30 + row * (bh + gap_y)
        block_positions[block["id"]] = (x + bw // 2, y + bh // 2)
        color = colors[i % len(colors)]

        # Block rectangle
        lines.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" '
                     f'fill="#1e293b" stroke="{color}" stroke-width="1.5"/>')

        # Block ID badge
        lines.append(f'<rect x="{x + 8}" y="{y + 8}" width="42" height="18" rx="4" '
                     f'fill="{color}" fill-opacity="0.2"/>')
        lines.append(f'<text x="{x + 29}" y="{y + 21}" text-anchor="middle" fill="{color}" '
                     f'font-size="9" font-weight="700">{_escape(block["id"])}</text>')

        # Block name
        name = _escape(block["name"])
        lines.append(f'<text x="{x + bw // 2}" y="{y + 42}" text-anchor="middle" fill="#e2e8f0" '
                     f'font-size="12" font-weight="600">{name}</text>')

        # Functions (first 3)
        funcs = block.get("allocated_functions", [])[:3]
        for j, func in enumerate(funcs):
            fy = y + 58 + j * 14
            lines.append(f'<text x="{x + 15}" y="{fy}" fill="#94a3b8" font-size="9">'
                         f'• {_escape(func)}</text>')

    # Draw interface connections
    for ifc in interfaces:
        from_id = ifc.get("from")
        to_id = ifc.get("to")
        if from_id in block_positions and to_id in block_positions:
            x1, y1 = block_positions[from_id]
            x2, y2 = block_positions[to_id]
            lines.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                         f'stroke="#334155" stroke-width="1" stroke-dasharray="3,3"/>')

    lines.append('</svg>')
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 3. Interface Matrix
# ---------------------------------------------------------------------------
def generate_interface_matrix_svg(model: Dict[str, Any]) -> str:
    blocks = get_logical_blocks(model)
    interfaces = get_logical_interfaces(model)

    n = len(blocks)
    cell = 80
    label_w = 160
    total = label_w + n * cell + 20
    header_h = 160

    lines = []
    lines.append('<?xml version="1.0" encoding="UTF-8"?>')
    lines.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {header_h + n * cell + 60}" '
                 f'font-family="Segoe UI, system-ui, sans-serif">')
    lines.append(f'<rect width="{total}" height="{header_h + n * cell + 60}" fill="#0f172a"/>')

    lines.append(f'<text x="{total//2}" y="30" text-anchor="middle" fill="#38bdf8" '
                 f'font-size="18" font-weight="700">Interface Matrix (N²)</text>')

    # Build adjacency
    block_ids = [b["id"] for b in blocks]
    block_names = [b["name"] for b in blocks]
    adj = {}
    for ifc in interfaces:
        key = (ifc.get("from"), ifc.get("to"))
        if key[0] in block_ids and key[1] in block_ids:
            adj[key] = ifc["id"]

    y_start = 50

    # Column headers (rotated)
    for j, name in enumerate(block_names):
        x = label_w + j * cell + cell // 2
        lines.append(f'<text x="{x}" y="{y_start + header_h - 10}" text-anchor="end" '
                     f'fill="#94a3b8" font-size="9" '
                     f'transform="rotate(-45, {x}, {y_start + header_h - 10})">'
                     f'{_escape(name)}</text>')

    # Rows
    for i, row_name in enumerate(block_names):
        y = y_start + header_h + i * cell

        # Row label
        lines.append(f'<text x="{label_w - 10}" y="{y + cell // 2 + 4}" text-anchor="end" '
                     f'fill="#94a3b8" font-size="9">{_escape(row_name)}</text>')

        for j in range(n):
            x = label_w + j * cell
            # Cell background
            bg = "#1e293b" if (i + j) % 2 == 0 else "#162032"
            if i == j:
                bg = "#1a2744"
            lines.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                         f'fill="{bg}" stroke="#334155" stroke-width="0.5"/>')

            # Check connection
            key_fwd = (block_ids[i], block_ids[j])
            key_rev = (block_ids[j], block_ids[i])
            ifc_id = adj.get(key_fwd) or adj.get(key_rev)
            if ifc_id and i != j:
                lines.append(f'<circle cx="{x + cell//2}" cy="{y + cell//2}" r="12" '
                             f'fill="#38bdf8" fill-opacity="0.2" stroke="#38bdf8" stroke-width="1"/>')
                lines.append(f'<text x="{x + cell//2}" y="{y + cell//2 + 3}" text-anchor="middle" '
                             f'fill="#38bdf8" font-size="7">{_escape(ifc_id)}</text>')

    lines.append('</svg>')
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    model = load_model()

    # System Context
    svg = generate_system_context_svg(model)
    (EXPORTS_DIR / "system_context.svg").write_text(svg, encoding="utf-8")
    print("Generated: exports/system_context.svg")

    # Logical Architecture
    svg = generate_logical_architecture_svg(model)
    (EXPORTS_DIR / "logical_architecture.svg").write_text(svg, encoding="utf-8")
    print("Generated: exports/logical_architecture.svg")

    # Interface Matrix
    svg = generate_interface_matrix_svg(model)
    (EXPORTS_DIR / "interface_matrix.svg").write_text(svg, encoding="utf-8")
    print("Generated: exports/interface_matrix.svg")


if __name__ == "__main__":
    main()
