#!/usr/bin/env python3
"""
doc_generator.py — Markdown Document Generator from YAML Artifacts
====================================================================
Generates structured Markdown documentation from YAML MBSE model artifacts.
Produces a consolidated architecture summary document and requirement tables
suitable for inclusion in project documentation.

Usage:
    python doc_generator.py --project-root . --output results/architecture_summary.md
    python doc_generator.py --project-root . --template all
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

import yaml

# Allow running from project root without installing as package
sys.path.insert(0, str(Path(__file__).parent))

from mbse_parser import (
    MBSEParser,
    StakeholderNeed,
    SystemRequirement,
    SubsystemRequirement,
    UseCase,
    InterfaceDefinition,
    TestCase,
)

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Jinja2 template rendering (with stdlib fallback)
# ─────────────────────────────────────────────────────────────────────────────


def _try_jinja2_render(template_str: str, context: dict[str, Any]) -> str | None:
    """Attempt Jinja2 rendering; return None if Jinja2 is not installed."""
    try:
        from jinja2 import Environment, BaseLoader, StrictUndefined
        env = Environment(loader=BaseLoader(), undefined=StrictUndefined)
        tpl = env.from_string(template_str)
        return tpl.render(**context)
    except ImportError:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Section generators
# ─────────────────────────────────────────────────────────────────────────────


class DocGenerator:
    """
    Generates Markdown documentation from MBSE model artifacts.

    Parameters
    ----------
    project_root : str | Path
        Path to the MBSE project root.
    """

    def __init__(self, project_root: str | Path) -> None:
        self.parser = MBSEParser(project_root)
        self.root = Path(project_root).resolve()

    # ── Public generators ────────────────────────────────────────────────────

    def generate_architecture_summary(self) -> str:
        """Generate the full architecture summary Markdown document."""
        sections = [
            self._header_section(),
            self._executive_summary_section(),
            self._stakeholder_needs_section(),
            self._system_requirements_section(),
            self._subsystem_requirements_section(),
            self._use_cases_section(),
            self._interfaces_section(),
            self._verification_summary_section(),
            self._appendix_section(),
        ]
        return "\n\n".join(sections)

    def generate_requirements_table(self) -> str:
        """Generate a flat Markdown table of all requirements."""
        lines = [
            "# Requirement Index",
            "",
            "| ID | Title | Type | Verification | Allocated To | Status |",
            "|----|-------|------|--------------|--------------|--------|",
        ]
        for sn in self.parser.load_stakeholder_needs():
            lines.append(f"| {sn.id} | {sn.title} | Stakeholder Need | N/A | N/A | Baselined |")
        for sr in self.parser.load_system_requirements():
            lines.append(
                f"| {sr.id} | {sr.title} | System Requirement | "
                f"{sr.verification_method} | {sr.allocated_to} | {sr.status} |"
            )
        for sub in self.parser.load_subsystem_requirements():
            lines.append(
                f"| {sub.id} | {sub.title} | Subsystem Requirement | "
                f"{sub.verification_method} | {sub.subsystem} | {sub.status} |"
            )
        return "\n".join(lines)

    def generate_test_matrix_table(self) -> str:
        """Generate a Markdown table cross-referencing requirements to test cases."""
        matrix = self.parser.load_traceability_matrix()
        lines = [
            "# Traceability Matrix",
            "",
            "| Requirement ID | Requirement Title | Type | Test Case ID | Test Case Title | Status |",
            "|----------------|-------------------|------|--------------|-----------------|--------|",
        ]
        for entry in matrix:
            lines.append(
                f"| {entry.requirement_id} | {entry.requirement_title} | "
                f"{entry.requirement_type} | {entry.test_case_id} | "
                f"{entry.test_case_title} | {entry.status} |"
            )
        return "\n".join(lines)

    # ── Private section builders ──────────────────────────────────────────────

    def _header_section(self) -> str:
        return (
            "# Tactical Communications Node — Architecture Summary\n"
            "## Model-Based Systems Engineering (MBSE) Report\n\n"
            "**System:** Tactical Communications Node (TCN)  \n"
            "**Version:** 1.0  \n"
            "**Status:** Baselined  \n"
            "**Classification:** UNCLASSIFIED // FOR OFFICIAL USE ONLY  \n"
            "**Standard:** IEEE 15288, MIL-STD-498\n"
        )

    def _executive_summary_section(self) -> str:
        stats = self.parser.summary()
        lines = [
            "## 1. Executive Summary",
            "",
            "The Tactical Communications Node (TCN) is a ruggedised, man-portable",
            "communications platform providing encrypted voice, data, and network",
            "management for tactical military operations. The system integrates a",
            "frequency-hopping UHF radio, IP routing, VoIP gateway, hardware",
            "cryptography, and power management into a single 12 kg unit.",
            "",
            "### Model Statistics",
            "",
            "| Artifact | Count |",
            "|----------|-------|",
        ]
        for k, v in stats.items():
            lines.append(f"| {k.replace('_', ' ').title()} | {v} |")
        return "\n".join(lines)

    def _stakeholder_needs_section(self) -> str:
        needs = self.parser.load_stakeholder_needs()
        lines = [
            "## 2. Stakeholder Needs",
            "",
            f"**Total:** {len(needs)} stakeholder needs",
            "",
            "| ID | Title | Stakeholder | Priority | Allocated To |",
            "|----|-------|-------------|----------|--------------|",
        ]
        for sn in needs:
            allocated = ", ".join(sn.allocated_to_requirements)
            lines.append(
                f"| {sn.id} | {sn.title} | {sn.stakeholder} | "
                f"**{sn.priority}** | {allocated} |"
            )
        lines += ["", "### Stakeholder Need Details", ""]
        for sn in needs:
            lines += [
                f"#### {sn.id} — {sn.title}",
                f"**Stakeholder:** {sn.stakeholder}  ",
                f"**Priority:** {sn.priority}  ",
                f"**Source:** {sn.source}  ",
                "",
                f"> {sn.text.strip()}",
                "",
                f"**Rationale:** {sn.rationale.strip()}",
                "",
            ]
        return "\n".join(lines)

    def _system_requirements_section(self) -> str:
        reqs = self.parser.load_system_requirements()
        lines = [
            "## 3. System Requirements",
            "",
            f"**Total:** {len(reqs)} system requirements  ",
            f"**Status:** All Approved",
            "",
            "| ID | Title | Verification | Allocated To | Test Ref |",
            "|----|-------|--------------|--------------|----------|",
        ]
        for sr in reqs:
            lines.append(
                f"| {sr.id} | {sr.title} | {sr.verification_method} | "
                f"{sr.allocated_to} | {sr.verification_reference} |"
            )
        lines += ["", "### System Requirement Details", ""]
        for sr in reqs:
            derived = ", ".join(sr.derived_from) if sr.derived_from else "N/A"
            lines += [
                f"#### {sr.id} — {sr.title}",
                f"**Allocated to:** {sr.allocated_to}  ",
                f"**Verification Method:** {sr.verification_method} ({sr.verification_reference})  ",
                f"**Derived from:** {derived}  ",
                f"**Status:** {sr.status}  ",
                "",
                f"> {sr.text.strip()}",
                "",
                f"**Rationale:** {sr.rationale.strip()}",
                "",
            ]
        return "\n".join(lines)

    def _subsystem_requirements_section(self) -> str:
        reqs = self.parser.load_subsystem_requirements()

        # Group by subsystem
        subsystems: dict[str, list[SubsystemRequirement]] = {}
        for r in reqs:
            subsystems.setdefault(r.subsystem, []).append(r)

        lines = [
            "## 4. Subsystem Requirements",
            "",
            f"**Total:** {len(reqs)} subsystem requirements across "
            f"{len(subsystems)} subsystems",
            "",
        ]
        for ss_name, ss_reqs in subsystems.items():
            lines += [
                f"### 4.{list(subsystems.keys()).index(ss_name) + 1} {ss_name}",
                "",
                "| ID | Title | Verification | Test Ref |",
                "|----|-------|--------------|----------|",
            ]
            for sub in ss_reqs:
                lines.append(
                    f"| {sub.id} | {sub.title} | "
                    f"{sub.verification_method} | {sub.verification_reference} |"
                )
            lines.append("")
        return "\n".join(lines)

    def _use_cases_section(self) -> str:
        ucs = self.parser.load_use_cases()
        lines = [
            "## 5. Use Cases",
            "",
            f"**Total:** {len(ucs)} use cases",
            "",
            "| ID | Name | Primary Actor | Steps |",
            "|----|------|---------------|-------|",
        ]
        for uc in ucs:
            lines.append(
                f"| {uc.id} | {uc.name} | {uc.primary_actor} | {len(uc.main_flow)} |"
            )
        lines += ["", "### Use Case Summaries", ""]
        for uc in ucs:
            reqs = ", ".join(uc.related_requirements)
            lines += [
                f"#### {uc.id} — {uc.name}",
                f"**Primary Actor:** {uc.primary_actor}  ",
                f"**Level:** {uc.level}  ",
                f"**Related Requirements:** {reqs}  ",
                "",
                f"**Goal:** {uc.goal.strip()}",
                "",
                "**Preconditions:**",
            ]
            for pc in uc.preconditions:
                lines.append(f"- {pc}")
            lines += [
                "",
                "**Main Flow:**",
            ]
            for step in uc.main_flow:
                lines.append(
                    f"{step['step']}. **{step['actor']}** — {step['action'].strip()}"
                )
            lines += [
                "",
                f"**Success End Condition:** {uc.success_end_condition.strip()}",
                "",
            ]
        return "\n".join(lines)

    def _interfaces_section(self) -> str:
        ifaces = self.parser.load_interfaces()
        lines = [
            "## 6. Interface Definitions",
            "",
            f"**Total:** {len(ifaces)} interfaces",
            "",
            "| ID | Name | Type | Provider | Consumer |",
            "|----|------|------|----------|----------|",
        ]
        for iface in ifaces:
            provider = iface.connected_elements.get("provider", "—")
            consumer = iface.connected_elements.get("consumer", "—")
            lines.append(
                f"| {iface.id} | {iface.name} | {iface.type} | {provider} | {consumer} |"
            )
        lines += ["", "### Interface Descriptions", ""]
        for iface in ifaces:
            provider = iface.connected_elements.get("provider", "—")
            consumer = iface.connected_elements.get("consumer", "—")
            lines += [
                f"#### {iface.id} — {iface.name}",
                f"**Type:** {iface.type}  ",
                f"**Provider:** {provider}  ",
                f"**Consumer:** {consumer}  ",
                "",
                f"> {iface.description.strip()}",
                "",
            ]
            if iface.data_characteristics:
                lines.append("**Key Data Characteristics:**")
                for k, v in iface.data_characteristics.items():
                    if isinstance(v, list):
                        lines.append(f"- {k}: {', '.join(str(i) for i in v)}")
                    elif isinstance(v, dict):
                        pass  # Skip nested dicts for brevity
                    else:
                        lines.append(f"- {k}: {v}")
                lines.append("")
        return "\n".join(lines)

    def _verification_summary_section(self) -> str:
        tcs = self.parser.load_test_cases()
        matrix = self.parser.load_traceability_matrix()
        total_hours = sum(tc.estimated_duration_hours for tc in tcs)

        lines = [
            "## 7. Verification Summary",
            "",
            f"**Total Test Cases:** {len(tcs)}  ",
            f"**Total Traceability Entries:** {len(matrix)}  ",
            f"**Estimated Test Duration:** {total_hours:.1f} hours",
            "",
            "| ID | Title | Type | Requirements | Duration (h) |",
            "|----|-------|------|--------------|--------------|",
        ]
        for tc in tcs:
            reqs = ", ".join(tc.related_requirements)
            lines.append(
                f"| {tc.id} | {tc.title} | {tc.test_type} | "
                f"{reqs} | {tc.estimated_duration_hours} |"
            )
        return "\n".join(lines)

    def _appendix_section(self) -> str:
        return "\n".join([
            "## 8. Appendix — Requirement Derivation Chain",
            "",
            "The full three-level requirements derivation chain is:",
            "",
            "```",
            "Stakeholder Needs (SN-001 to SN-008)",
            "    └── System Requirements (SR-001 to SR-015)",
            "            └── Subsystem Requirements (SUB-001 to SUB-012)",
            "                        └── Test Cases (TC-001 to TC-015)",
            "```",
            "",
            "All traceability links are validated by `traceability_checker.py`.",
            "See `verification/traceability_matrix.csv` for the authoritative matrix.",
            "",
            "---",
            "",
            "_Generated by `doc_generator.py` — Tactical Communications Node MBSE Project_",
        ])


# ─────────────────────────────────────────────────────────────────────────────
# CLI entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    cli = argparse.ArgumentParser(
        description="TCN MBSE Document Generator — generates Markdown from YAML artifacts"
    )
    cli.add_argument(
        "--project-root",
        default=".",
        help="Path to MBSE project root (default: current directory)",
    )
    cli.add_argument(
        "--output",
        default="results/architecture_summary.md",
        help="Output path for generated document (default: results/architecture_summary.md)",
    )
    cli.add_argument(
        "--template",
        choices=["summary", "requirements", "traceability", "all"],
        default="summary",
        help="Which document to generate (default: summary)",
    )
    args = cli.parse_args()

    gen = DocGenerator(args.project_root)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if args.template == "summary":
        content = gen.generate_architecture_summary()
        output_path.write_text(content, encoding="utf-8")
        log.info("Architecture summary written to %s", output_path)
    elif args.template == "requirements":
        content = gen.generate_requirements_table()
        output_path.write_text(content, encoding="utf-8")
        log.info("Requirements table written to %s", output_path)
    elif args.template == "traceability":
        content = gen.generate_test_matrix_table()
        output_path.write_text(content, encoding="utf-8")
        log.info("Traceability table written to %s", output_path)
    elif args.template == "all":
        parts = [
            gen.generate_architecture_summary(),
            "",
            "---",
            "",
            gen.generate_requirements_table(),
            "",
            "---",
            "",
            gen.generate_test_matrix_table(),
        ]
        content = "\n".join(parts)
        output_path.write_text(content, encoding="utf-8")
        log.info("Full documentation written to %s", output_path)

    print(f"Document generated: {output_path}")
