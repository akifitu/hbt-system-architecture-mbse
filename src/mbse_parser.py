#!/usr/bin/env python3
"""
mbse_parser.py — MBSE Artifact Parser
======================================
Parses YAML-based MBSE model artifacts for the Tactical Communications Node
project. Provides a unified Python API for loading, validating, and querying
requirements, use cases, interfaces, and test cases.

Usage:
    parser = MBSEParser(project_root="path/to/project")
    requirements = parser.load_all_requirements()
    use_cases = parser.load_use_cases()
    interfaces = parser.load_interfaces()
    test_cases = parser.load_test_cases()
"""

from __future__ import annotations

import csv
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Data model classes
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class StakeholderNeed:
    id: str
    title: str
    text: str
    stakeholder: str
    priority: str
    rationale: str
    source: str
    allocated_to_requirements: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StakeholderNeed":
        return cls(
            id=data["id"],
            title=data["title"],
            text=data["text"].strip(),
            stakeholder=data["stakeholder"],
            priority=data["priority"],
            rationale=data["rationale"].strip(),
            source=data["source"],
            allocated_to_requirements=data.get("allocated_to_requirements", []),
        )


@dataclass
class SystemRequirement:
    id: str
    title: str
    text: str
    rationale: str
    verification_method: str
    verification_reference: str
    allocated_to: str
    derived_from: list[str] = field(default_factory=list)
    status: str = "Draft"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SystemRequirement":
        derived = data.get("derived_from", [])
        if isinstance(derived, str):
            derived = [derived]
        return cls(
            id=data["id"],
            title=data["title"],
            text=data["text"].strip(),
            rationale=data["rationale"].strip(),
            verification_method=data["verification_method"],
            verification_reference=data["verification_reference"],
            allocated_to=data["allocated_to"],
            derived_from=derived,
            status=data.get("status", "Draft"),
        )


@dataclass
class SubsystemRequirement:
    id: str
    title: str
    subsystem: str
    text: str
    rationale: str
    verification_method: str
    verification_reference: str
    derived_from: list[str] = field(default_factory=list)
    status: str = "Draft"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SubsystemRequirement":
        derived = data.get("derived_from", [])
        if isinstance(derived, str):
            derived = [derived]
        return cls(
            id=data["id"],
            title=data["title"],
            subsystem=data["subsystem"],
            text=data["text"].strip(),
            rationale=data["rationale"].strip(),
            verification_method=data["verification_method"],
            verification_reference=data["verification_reference"],
            derived_from=derived,
            status=data.get("status", "Draft"),
        )


@dataclass
class UseCase:
    id: str
    name: str
    level: str
    primary_actor: str
    secondary_actors: list[str]
    goal: str
    preconditions: list[str]
    success_end_condition: str
    failure_end_condition: str
    main_flow: list[dict[str, Any]]
    alternative_flows: list[dict[str, Any]] = field(default_factory=list)
    related_requirements: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UseCase":
        return cls(
            id=data["id"],
            name=data["name"],
            level=data["level"],
            primary_actor=data["primary_actor"],
            secondary_actors=data.get("secondary_actors", []),
            goal=data["goal"].strip(),
            preconditions=data.get("preconditions", []),
            success_end_condition=data["success_end_condition"].strip(),
            failure_end_condition=data["failure_end_condition"].strip(),
            main_flow=data.get("main_flow", []),
            alternative_flows=data.get("alternative_flows", []),
            related_requirements=data.get("related_requirements", []),
        )


@dataclass
class InterfaceDefinition:
    id: str
    name: str
    type: str
    description: str
    connected_elements: dict[str, str]
    physical_characteristics: dict[str, Any]
    data_characteristics: dict[str, Any]
    security: dict[str, Any] = field(default_factory=dict)
    references: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "InterfaceDefinition":
        return cls(
            id=data["id"],
            name=data["name"],
            type=data["type"],
            description=data["description"].strip(),
            connected_elements=data.get("connected_elements", {}),
            physical_characteristics=data.get("physical_characteristics", {}),
            data_characteristics=data.get("data_characteristics", {}),
            security=data.get("security", {}),
            references=data.get("references", []),
        )


@dataclass
class TestCase:
    id: str
    title: str
    objective: str
    related_requirements: list[str]
    test_type: str
    test_method: str
    test_environment: str
    preconditions: list[str]
    procedure: list[dict[str, Any]]
    pass_criteria: list[str]
    estimated_duration_hours: float

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TestCase":
        return cls(
            id=data["id"],
            title=data["title"],
            objective=data["objective"].strip(),
            related_requirements=data.get("related_requirements", []),
            test_type=data["test_type"],
            test_method=data["test_method"],
            test_environment=data["test_environment"].strip(),
            preconditions=data.get("preconditions", []),
            procedure=data.get("procedure", []),
            pass_criteria=data.get("pass_criteria", []),
            estimated_duration_hours=float(data.get("estimated_duration_hours", 0)),
        )


@dataclass
class TraceabilityEntry:
    requirement_id: str
    requirement_title: str
    requirement_type: str
    test_case_id: str
    test_case_title: str
    test_type: str
    status: str
    verified_by: str
    verification_date: str
    notes: str


# ─────────────────────────────────────────────────────────────────────────────
# Parser
# ─────────────────────────────────────────────────────────────────────────────


class MBSEParser:
    """
    Loads and validates YAML-based MBSE model artifacts from the project tree.

    Parameters
    ----------
    project_root : str | Path
        Path to the root of the MBSE project (directory containing
        requirements/, architecture/, etc.).
    """

    def __init__(self, project_root: str | Path) -> None:
        self.root = Path(project_root).resolve()
        self._validate_project_structure()

    # ── Public API ────────────────────────────────────────────────────────────

    def load_stakeholder_needs(self) -> list[StakeholderNeed]:
        """Load all stakeholder needs from YAML."""
        data = self._load_yaml(self.root / "requirements" / "stakeholder_needs.yaml")
        needs = [StakeholderNeed.from_dict(sn) for sn in data.get("stakeholder_needs", [])]
        log.info("Loaded %d stakeholder needs", len(needs))
        return needs

    def load_system_requirements(self) -> list[SystemRequirement]:
        """Load all system requirements from YAML."""
        data = self._load_yaml(self.root / "requirements" / "system_requirements.yaml")
        reqs = [SystemRequirement.from_dict(sr) for sr in data.get("system_requirements", [])]
        log.info("Loaded %d system requirements", len(reqs))
        return reqs

    def load_subsystem_requirements(self) -> list[SubsystemRequirement]:
        """Load all subsystem requirements from YAML."""
        data = self._load_yaml(self.root / "requirements" / "subsystem_requirements.yaml")
        reqs = [SubsystemRequirement.from_dict(sr) for sr in data.get("subsystem_requirements", [])]
        log.info("Loaded %d subsystem requirements", len(reqs))
        return reqs

    def load_all_requirements(self) -> dict[str, Any]:
        """
        Load all requirements grouped by type.

        Returns
        -------
        dict with keys: 'stakeholder_needs', 'system_requirements',
        'subsystem_requirements'
        """
        return {
            "stakeholder_needs": self.load_stakeholder_needs(),
            "system_requirements": self.load_system_requirements(),
            "subsystem_requirements": self.load_subsystem_requirements(),
        }

    def load_use_cases(self) -> list[UseCase]:
        """Load all use cases from YAML."""
        data = self._load_yaml(self.root / "architecture" / "use_cases.yaml")
        ucs = [UseCase.from_dict(uc) for uc in data.get("use_cases", [])]
        log.info("Loaded %d use cases", len(ucs))
        return ucs

    def load_interfaces(self) -> list[InterfaceDefinition]:
        """Load all interface definitions from YAML."""
        data = self._load_yaml(self.root / "interfaces" / "interface_definitions.yaml")
        ifaces = [InterfaceDefinition.from_dict(i) for i in data.get("interfaces", [])]
        log.info("Loaded %d interface definitions", len(ifaces))
        return ifaces

    def load_test_cases(self) -> list[TestCase]:
        """Load all test cases from YAML."""
        data = self._load_yaml(self.root / "verification" / "test_cases.yaml")
        tcs = [TestCase.from_dict(tc) for tc in data.get("test_cases", [])]
        log.info("Loaded %d test cases", len(tcs))
        return tcs

    def load_traceability_matrix(self) -> list[TraceabilityEntry]:
        """Load the traceability matrix from CSV."""
        path = self.root / "verification" / "traceability_matrix.csv"
        if not path.exists():
            raise FileNotFoundError(f"Traceability matrix not found: {path}")
        entries: list[TraceabilityEntry] = []
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                entries.append(
                    TraceabilityEntry(
                        requirement_id=row["Requirement ID"],
                        requirement_title=row["Requirement Title"],
                        requirement_type=row["Type"],
                        test_case_id=row["Test Case ID"],
                        test_case_title=row["Test Case Title"],
                        test_type=row["Test Type"],
                        status=row["Status"],
                        verified_by=row.get("Verified By", ""),
                        verification_date=row.get("Verification Date", ""),
                        notes=row.get("Notes", ""),
                    )
                )
        log.info("Loaded %d traceability entries", len(entries))
        return entries

    def get_requirement_by_id(self, req_id: str) -> Any | None:
        """
        Look up any requirement by ID across all three requirement levels.

        Parameters
        ----------
        req_id : str
            Requirement identifier (e.g. 'SN-001', 'SR-007', 'SUB-012')

        Returns
        -------
        The matching requirement dataclass instance, or None if not found.
        """
        all_reqs = self.load_all_requirements()
        for collection in all_reqs.values():
            for req in collection:
                if req.id == req_id:
                    return req
        return None

    def get_requirements_by_subsystem(self, subsystem: str) -> list[SubsystemRequirement]:
        """Return all subsystem requirements allocated to a given subsystem."""
        return [
            r for r in self.load_subsystem_requirements()
            if r.subsystem.lower() == subsystem.lower()
        ]

    def get_requirements_by_verification_method(
        self, method: str
    ) -> list[SystemRequirement | SubsystemRequirement]:
        """Return all SR and SUB requirements using a given verification method."""
        results: list[Any] = []
        for r in self.load_system_requirements():
            if r.verification_method.lower() == method.lower():
                results.append(r)
        for r in self.load_subsystem_requirements():
            if r.verification_method.lower() == method.lower():
                results.append(r)
        return results

    def get_test_case_by_id(self, tc_id: str) -> TestCase | None:
        """Look up a test case by ID."""
        for tc in self.load_test_cases():
            if tc.id == tc_id:
                return tc
        return None

    def summary(self) -> dict[str, Any]:
        """
        Return a high-level summary dict of the model contents.

        Returns
        -------
        dict with counts of each artifact type.
        """
        return {
            "stakeholder_needs": len(self.load_stakeholder_needs()),
            "system_requirements": len(self.load_system_requirements()),
            "subsystem_requirements": len(self.load_subsystem_requirements()),
            "use_cases": len(self.load_use_cases()),
            "interfaces": len(self.load_interfaces()),
            "test_cases": len(self.load_test_cases()),
            "traceability_entries": len(self.load_traceability_matrix()),
        }

    # ── Private helpers ───────────────────────────────────────────────────────

    def _load_yaml(self, path: Path) -> dict[str, Any]:
        """Load and parse a YAML file."""
        if not path.exists():
            raise FileNotFoundError(f"YAML file not found: {path}")
        with path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        if data is None:
            raise ValueError(f"Empty YAML file: {path}")
        return data

    def _validate_project_structure(self) -> None:
        """Check that expected directories exist."""
        required_dirs = ["requirements", "architecture", "interfaces", "verification"]
        missing = [d for d in required_dirs if not (self.root / d).is_dir()]
        if missing:
            raise ValueError(
                f"Project root '{self.root}' is missing required directories: {missing}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# CLI entry point (quick inspection)
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse
    import json

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    parser_cli = argparse.ArgumentParser(
        description="MBSE Artifact Parser — quick inspection CLI"
    )
    parser_cli.add_argument(
        "--project-root",
        default=".",
        help="Path to MBSE project root (default: current directory)",
    )
    parser_cli.add_argument(
        "--show",
        choices=["summary", "sn", "sr", "sub", "uc", "icd", "tc"],
        default="summary",
        help="What to display (default: summary)",
    )
    args = parser_cli.parse_args()

    mbse = MBSEParser(args.project_root)

    if args.show == "summary":
        s = mbse.summary()
        print("\nMBSE Model Summary")
        print("=" * 40)
        for k, v in s.items():
            print(f"  {k:<28} {v}")
    elif args.show == "sn":
        for sn in mbse.load_stakeholder_needs():
            print(f"[{sn.id}] {sn.title} (Priority: {sn.priority})")
            print(f"  Stakeholder: {sn.stakeholder}")
    elif args.show == "sr":
        for sr in mbse.load_system_requirements():
            print(f"[{sr.id}] {sr.title}")
            print(f"  Verification: {sr.verification_method} | {sr.verification_reference}")
            print(f"  Allocated to: {sr.allocated_to}")
    elif args.show == "sub":
        for sub in mbse.load_subsystem_requirements():
            print(f"[{sub.id}] {sub.title} — {sub.subsystem}")
    elif args.show == "uc":
        for uc in mbse.load_use_cases():
            print(f"[{uc.id}] {uc.name}")
            print(f"  Actor: {uc.primary_actor} | Steps: {len(uc.main_flow)}")
    elif args.show == "icd":
        for iface in mbse.load_interfaces():
            print(f"[{iface.id}] {iface.name} ({iface.type})")
    elif args.show == "tc":
        total_h = 0.0
        for tc in mbse.load_test_cases():
            print(f"[{tc.id}] {tc.title} ({tc.test_type}) — {tc.estimated_duration_hours}h")
            total_h += tc.estimated_duration_hours
        print(f"\nTotal estimated test duration: {total_h:.1f} hours")
