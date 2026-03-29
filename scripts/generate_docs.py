#!/usr/bin/env python3
"""
Documentation Generator

Reads the YAML model and generates Markdown summary documents
in the generated/ directory.
"""

from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from model_loader import (
    get_boundary_interfaces,
    get_external_actors,
    get_external_interfaces,
    get_internal_interfaces,
    get_logical_blocks,
    get_logical_interfaces,
    get_scenarios,
    get_stakeholder_needs,
    load_model,
)


GENERATED_DIR = Path(__file__).resolve().parent.parent / "generated"


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
ARCHITECTURE_SUMMARY = Template("""\
# System Architecture Summary

**System:** Tactical Communications System (TCS)

---

## 1. Operational Scenarios

{% for s in scenarios %}
### {{ s.id }}: {{ s.name }}

{{ s.description }}

**Actors:** {{ s.actors | join(', ') }}
**Context:** {{ s.operational_context }}

| Exchange | From | To | Type | Requirement |
|----------|------|----|------|-------------|
{% for ex in s.key_exchanges %}
| {{ ex.name }} | {{ ex.from }} | {{ ex.to }} | {{ ex.data_type }} | {% if ex.latency_requirement_ms is defined %}Latency ≤ {{ ex.latency_requirement_ms }} ms{% elif ex.update_rate_hz is defined %}Update rate: {{ ex.update_rate_hz }} Hz{% elif ex.bandwidth_kbps is defined %}BW: {{ ex.bandwidth_kbps }} kbps{% endif %} |
{% endfor %}

{% endfor %}

---

## 2. Stakeholder Needs

{% for sh in stakeholders %}
### {{ sh.id }}: {{ sh.name }} ({{ sh.role }})

| ID | Need | Priority |
|----|------|----------|
{% for n in sh.needs %}
| {{ n.id }} | {{ n.text }} | {{ n.priority | upper }} |
{% endfor %}

{% endfor %}

---

## 3. System Context

### External Actors

| ID | Actor | Type | Interface |
|----|-------|------|-----------|
{% for ea in external_actors %}
| {{ ea.id }} | {{ ea.name }} | {{ ea.type }} | {{ ea.interface_to_system }} |
{% endfor %}

### Boundary Interfaces

| ID | Interface | Direction | Protocol |
|----|-----------|-----------|----------|
{% for bi in boundary_interfaces %}
| {{ bi.id }} | {{ bi.name }} | {{ bi.direction }} | {{ bi.protocol }} |
{% endfor %}

---

## 4. Logical Architecture

### Functional Blocks

{% for b in blocks %}
#### {{ b.id }}: {{ b.name }}

{{ b.description }}

**Allocated Functions:**
{% for f in b.allocated_functions %}
- {{ f }}
{% endfor %}

{% endfor %}

### Internal Logical Interfaces

| ID | Interface | From | To | Data | Rate |
|----|-----------|------|----|------|------|
{% for li in logical_interfaces %}
| {{ li.id }} | {{ li.name }} | {{ li.from }} | {{ li.to }} | {{ li.data }} | {{ li.rate }} |
{% endfor %}

---

## 5. Interface Catalog

### External Interfaces

| ID | Name | Type | Standard | Verification |
|----|------|------|----------|--------------|
{% for ei in ext_interfaces %}
| {{ ei.id }} | {{ ei.name }} | {{ ei.type }} | {{ ei.standard }} | {{ ei.verification }} |
{% endfor %}

### Internal Interfaces

| ID | Name | Type | Standard | Verification |
|----|------|------|----------|--------------|
{% for ii in int_interfaces %}
| {{ ii.id }} | {{ ii.name }} | {{ ii.type }} | {{ ii.standard }} | {{ ii.verification }} |
{% endfor %}

---

## Diagrams

- [System Context Diagram](../exports/system_context.svg)
- [Logical Architecture](../exports/logical_architecture.svg)
- [Interface Matrix (N²)](../exports/interface_matrix.svg)

---

*Auto-generated from YAML model — do not edit manually.*
""")


TRACEABILITY = Template("""\
# Requirements Traceability Matrix

Maps stakeholder needs → operational scenarios → logical blocks → interfaces.

## Stakeholder Needs to Operational Scenarios

| Stakeholder Need | Related Scenarios |
|-----------------|-------------------|
{% for sh in stakeholders %}
{% for n in sh.needs %}
| {{ n.id }}: {{ n.text[:60] }}{% if n.text | length > 60 %}...{% endif %} | {% for s in scenarios %}{% if s.id in need_to_scenario.get(n.id, []) %}{{ s.id }} {% endif %}{% endfor %} |
{% endfor %}
{% endfor %}

## Logical Blocks to Allocated Functions

| Block | Functions |
|-------|-----------|
{% for b in blocks %}
| {{ b.id }}: {{ b.name }} | {{ b.allocated_functions | join('; ') }} |
{% endfor %}

## Interface Coverage

| Interface | From → To | Verification Method |
|-----------|-----------|-------------------|
{% for ei in ext_interfaces %}
| {{ ei.id }}: {{ ei.name }} | {{ ei.from }} → {{ ei.to }} | {{ ei.verification }} |
{% endfor %}
{% for ii in int_interfaces %}
| {{ ii.id }}: {{ ii.name }} | {{ ii.from }} → {{ ii.to }} | {{ ii.verification }} |
{% endfor %}

---

*Auto-generated from YAML model — do not edit manually.*
""")


def _build_need_scenario_map(stakeholders, scenarios):
    """Simple heuristic mapping based on keyword overlap."""
    mapping = {}
    for sh in stakeholders:
        for need in sh.get("needs", []):
            need_text = need["text"].lower()
            related = []
            for s in scenarios:
                desc = s.get("description", "").lower()
                name = s.get("name", "").lower()
                # Check keyword overlap
                keywords = need_text.split()
                if any(kw in desc or kw in name for kw in keywords if len(kw) > 4):
                    related.append(s["id"])
            if not related and scenarios:
                related.append(scenarios[0]["id"])
            mapping[need["id"]] = related
    return mapping


def main():
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    model = load_model()

    scenarios = get_scenarios(model)
    stakeholders = get_stakeholder_needs(model)
    external_actors = get_external_actors(model)
    boundary_interfaces = get_boundary_interfaces(model)
    blocks = get_logical_blocks(model)
    logical_interfaces = get_logical_interfaces(model)
    ext_interfaces = get_external_interfaces(model)
    int_interfaces = get_internal_interfaces(model)

    # Architecture summary
    md = ARCHITECTURE_SUMMARY.render(
        scenarios=scenarios,
        stakeholders=stakeholders,
        external_actors=external_actors,
        boundary_interfaces=boundary_interfaces,
        blocks=blocks,
        logical_interfaces=logical_interfaces,
        ext_interfaces=ext_interfaces,
        int_interfaces=int_interfaces,
    )
    (GENERATED_DIR / "architecture_summary.md").write_text(md, encoding="utf-8")
    print("Generated: generated/architecture_summary.md")

    # Traceability
    need_to_scenario = _build_need_scenario_map(stakeholders, scenarios)
    md = TRACEABILITY.render(
        stakeholders=stakeholders,
        scenarios=scenarios,
        blocks=blocks,
        ext_interfaces=ext_interfaces,
        int_interfaces=int_interfaces,
        need_to_scenario=need_to_scenario,
    )
    (GENERATED_DIR / "traceability_matrix.md").write_text(md, encoding="utf-8")
    print("Generated: generated/traceability_matrix.md")


if __name__ == "__main__":
    main()
