#!/usr/bin/env python3
"""
test_mbse_parser.py — Unit Tests for MBSE Parser and Traceability Checker
==========================================================================
Tests cover:
  - YAML loading and dataclass construction for all artifact types
  - Validation of required fields
  - Cross-reference integrity (IDs exist, links are valid)
  - Traceability checker logic
  - Doc generator output structure

Run with:
    pytest tests/test_mbse_parser.py -v
    pytest tests/test_mbse_parser.py -v --tb=short
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Ensure src/ is on path when running from project root
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from mbse_parser import (
    MBSEParser,
    StakeholderNeed,
    SystemRequirement,
    SubsystemRequirement,
    UseCase,
    InterfaceDefinition,
    TestCase,
)
from traceability_checker import TraceabilityChecker, TraceabilityReport
from doc_generator import DocGenerator


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def parser() -> MBSEParser:
    """Return an MBSEParser pointed at the real project root."""
    return MBSEParser(PROJECT_ROOT)


@pytest.fixture(scope="module")
def checker() -> TraceabilityChecker:
    """Return a TraceabilityChecker pointed at the real project root."""
    return TraceabilityChecker(PROJECT_ROOT)


@pytest.fixture(scope="module")
def doc_gen() -> DocGenerator:
    """Return a DocGenerator pointed at the real project root."""
    return DocGenerator(PROJECT_ROOT)


# ─────────────────────────────────────────────────────────────────────────────
# Stakeholder Needs Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestStakeholderNeeds:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        needs = parser.load_stakeholder_needs()
        assert len(needs) == 8, f"Expected 8 stakeholder needs, got {len(needs)}"

    def test_all_have_required_fields(self, parser: MBSEParser) -> None:
        for sn in parser.load_stakeholder_needs():
            assert sn.id.startswith("SN-"), f"Invalid SN ID format: {sn.id}"
            assert sn.title, f"SN {sn.id} missing title"
            assert sn.text, f"SN {sn.id} missing text"
            assert sn.stakeholder, f"SN {sn.id} missing stakeholder"
            assert sn.priority in {"Critical", "High", "Medium", "Low"}, (
                f"SN {sn.id} has invalid priority: {sn.priority}"
            )

    def test_id_sequence_sn001_to_sn008(self, parser: MBSEParser) -> None:
        ids = {sn.id for sn in parser.load_stakeholder_needs()}
        for i in range(1, 9):
            expected_id = f"SN-{i:03d}"
            assert expected_id in ids, f"Missing stakeholder need ID: {expected_id}"

    def test_allocated_requirements_not_empty(self, parser: MBSEParser) -> None:
        for sn in parser.load_stakeholder_needs():
            assert sn.allocated_to_requirements, (
                f"SN {sn.id} has no allocated requirements"
            )

    def test_allocated_requirements_reference_valid_sr_ids(
        self, parser: MBSEParser
    ) -> None:
        sr_ids = {sr.id for sr in parser.load_system_requirements()}
        for sn in parser.load_stakeholder_needs():
            for sr_ref in sn.allocated_to_requirements:
                assert sr_ref in sr_ids, (
                    f"SN {sn.id} allocates to unknown SR {sr_ref!r}"
                )


# ─────────────────────────────────────────────────────────────────────────────
# System Requirements Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestSystemRequirements:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        reqs = parser.load_system_requirements()
        assert len(reqs) == 15, f"Expected 15 system requirements, got {len(reqs)}"

    def test_id_sequence_sr001_to_sr015(self, parser: MBSEParser) -> None:
        ids = {sr.id for sr in parser.load_system_requirements()}
        for i in range(1, 16):
            expected_id = f"SR-{i:03d}"
            assert expected_id in ids, f"Missing system requirement ID: {expected_id}"

    def test_all_have_required_fields(self, parser: MBSEParser) -> None:
        for sr in parser.load_system_requirements():
            assert sr.id.startswith("SR-"), f"Invalid SR ID format: {sr.id}"
            assert sr.title, f"SR {sr.id} missing title"
            assert sr.text, f"SR {sr.id} missing text"
            assert sr.rationale, f"SR {sr.id} missing rationale"
            assert sr.verification_method, f"SR {sr.id} missing verification_method"
            assert sr.verification_reference, f"SR {sr.id} missing verification_reference"
            assert sr.allocated_to, f"SR {sr.id} missing allocated_to"

    def test_verification_methods_are_valid(self, parser: MBSEParser) -> None:
        valid_methods = {"Test", "Analysis", "Inspection", "Demonstration"}
        for sr in parser.load_system_requirements():
            assert sr.verification_method in valid_methods, (
                f"SR {sr.id} has invalid verification_method: {sr.verification_method!r}"
            )

    def test_verification_references_point_to_real_test_cases(
        self, parser: MBSEParser
    ) -> None:
        tc_ids = {tc.id for tc in parser.load_test_cases()}
        for sr in parser.load_system_requirements():
            assert sr.verification_reference in tc_ids, (
                f"SR {sr.id} references non-existent test case {sr.verification_reference!r}"
            )

    def test_derived_from_reference_valid_sn_ids(self, parser: MBSEParser) -> None:
        sn_ids = {sn.id for sn in parser.load_stakeholder_needs()}
        for sr in parser.load_system_requirements():
            for sn_ref in sr.derived_from:
                assert sn_ref in sn_ids, (
                    f"SR {sr.id} is derived_from unknown SN {sn_ref!r}"
                )

    def test_all_approved(self, parser: MBSEParser) -> None:
        for sr in parser.load_system_requirements():
            assert sr.status == "Approved", (
                f"SR {sr.id} has unexpected status: {sr.status!r}"
            )

    def test_get_requirement_by_id(self, parser: MBSEParser) -> None:
        sr = parser.get_requirement_by_id("SR-001")
        assert sr is not None
        assert sr.id == "SR-001"
        assert "AES-256" in sr.title or "Encr" in sr.title

    def test_get_requirements_by_subsystem(self, parser: MBSEParser) -> None:
        radio_reqs = parser.get_requirements_by_subsystem("Radio Subsystem")
        assert len(radio_reqs) >= 3
        for r in radio_reqs:
            assert r.subsystem == "Radio Subsystem"


# ─────────────────────────────────────────────────────────────────────────────
# Subsystem Requirements Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestSubsystemRequirements:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        reqs = parser.load_subsystem_requirements()
        assert len(reqs) == 12, f"Expected 12 subsystem requirements, got {len(reqs)}"

    def test_id_sequence_sub001_to_sub012(self, parser: MBSEParser) -> None:
        ids = {sub.id for sub in parser.load_subsystem_requirements()}
        for i in range(1, 13):
            expected_id = f"SUB-{i:03d}"
            assert expected_id in ids, f"Missing subsystem requirement ID: {expected_id}"

    def test_all_have_required_fields(self, parser: MBSEParser) -> None:
        for sub in parser.load_subsystem_requirements():
            assert sub.id.startswith("SUB-"), f"Invalid SUB ID: {sub.id}"
            assert sub.title, f"SUB {sub.id} missing title"
            assert sub.subsystem, f"SUB {sub.id} missing subsystem"
            assert sub.text, f"SUB {sub.id} missing text"

    def test_derived_from_reference_valid_sr_ids(self, parser: MBSEParser) -> None:
        sr_ids = {sr.id for sr in parser.load_system_requirements()}
        for sub in parser.load_subsystem_requirements():
            for sr_ref in sub.derived_from:
                assert sr_ref in sr_ids, (
                    f"SUB {sub.id} is derived_from unknown SR {sr_ref!r}"
                )

    def test_subsystems_cover_expected_set(self, parser: MBSEParser) -> None:
        subsystem_names = {sub.subsystem for sub in parser.load_subsystem_requirements()}
        expected = {
            "Radio Subsystem",
            "Routing Subsystem",
            "VoIP Gateway",
            "Crypto Module",
        }
        for exp in expected:
            assert exp in subsystem_names, f"Expected subsystem missing: {exp!r}"

    def test_verification_references_point_to_real_test_cases(
        self, parser: MBSEParser
    ) -> None:
        tc_ids = {tc.id for tc in parser.load_test_cases()}
        for sub in parser.load_subsystem_requirements():
            assert sub.verification_reference in tc_ids, (
                f"SUB {sub.id} references non-existent test case {sub.verification_reference!r}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# Use Cases Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestUseCases:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        ucs = parser.load_use_cases()
        assert len(ucs) == 5, f"Expected 5 use cases, got {len(ucs)}"

    def test_id_sequence_uc001_to_uc005(self, parser: MBSEParser) -> None:
        ids = {uc.id for uc in parser.load_use_cases()}
        for i in range(1, 6):
            expected_id = f"UC-{i:03d}"
            assert expected_id in ids, f"Missing use case ID: {expected_id}"

    def test_all_have_main_flow_steps(self, parser: MBSEParser) -> None:
        for uc in parser.load_use_cases():
            assert len(uc.main_flow) > 0, f"UC {uc.id} has no main flow steps"
            assert len(uc.main_flow) >= 4, (
                f"UC {uc.id} has only {len(uc.main_flow)} steps; expected ≥4"
            )

    def test_related_requirements_reference_valid_ids(
        self, parser: MBSEParser
    ) -> None:
        sr_ids = {sr.id for sr in parser.load_system_requirements()}
        sub_ids = {sub.id for sub in parser.load_subsystem_requirements()}
        all_ids = sr_ids | sub_ids
        for uc in parser.load_use_cases():
            for req_ref in uc.related_requirements:
                assert req_ref in all_ids, (
                    f"UC {uc.id} references unknown requirement {req_ref!r}"
                )

    def test_use_case_names_are_the_five_expected(self, parser: MBSEParser) -> None:
        names = {uc.name for uc in parser.load_use_cases()}
        expected_keywords = [
            "Normal",
            "Degraded",
            "Emergency",
            "Key",  # Crypto Key Update
            "Failover",  # Link Failover
        ]
        for keyword in expected_keywords:
            assert any(keyword in name for name in names), (
                f"No use case with keyword {keyword!r} found in: {names}"
            )


# ─────────────────────────────────────────────────────────────────────────────
# Interface Definitions Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestInterfaceDefinitions:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        ifaces = parser.load_interfaces()
        assert len(ifaces) == 5, f"Expected 5 interfaces, got {len(ifaces)}"

    def test_id_sequence_icd001_to_icd005(self, parser: MBSEParser) -> None:
        ids = {iface.id for iface in parser.load_interfaces()}
        for i in range(1, 6):
            expected_id = f"ICD-{i:03d}"
            assert expected_id in ids, f"Missing interface ID: {expected_id}"

    def test_all_have_connected_elements(self, parser: MBSEParser) -> None:
        for iface in parser.load_interfaces():
            assert "provider" in iface.connected_elements, (
                f"Interface {iface.id} missing 'provider' in connected_elements"
            )
            assert "consumer" in iface.connected_elements, (
                f"Interface {iface.id} missing 'consumer' in connected_elements"
            )

    def test_interface_types_are_defined(self, parser: MBSEParser) -> None:
        for iface in parser.load_interfaces():
            assert iface.type, f"Interface {iface.id} missing type"

    def test_rf_interface_frequency_in_uhf_band(self, parser: MBSEParser) -> None:
        rf_iface = next(
            (i for i in parser.load_interfaces() if i.id == "ICD-001"), None
        )
        assert rf_iface is not None
        phys = rf_iface.physical_characteristics
        assert "225" in str(phys.get("frequency_band", "")), (
            "RF interface frequency band should include 225 MHz"
        )

    def test_crypto_interface_is_ds101(self, parser: MBSEParser) -> None:
        crypto_iface = next(
            (i for i in parser.load_interfaces() if i.id == "ICD-004"), None
        )
        assert crypto_iface is not None
        # DS-101 is referenced in the description, physical characteristics, or references
        all_text = (
            crypto_iface.description
            + str(crypto_iface.physical_characteristics)
            + str(crypto_iface.references)
        )
        assert "DS-101" in all_text, (
            "Crypto interface (ICD-004) should reference DS-101 standard"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Test Cases Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestTestCases:
    def test_loads_correct_count(self, parser: MBSEParser) -> None:
        tcs = parser.load_test_cases()
        assert len(tcs) == 15, f"Expected 15 test cases, got {len(tcs)}"

    def test_id_sequence_tc001_to_tc015(self, parser: MBSEParser) -> None:
        ids = {tc.id for tc in parser.load_test_cases()}
        for i in range(1, 16):
            expected_id = f"TC-{i:03d}"
            assert expected_id in ids, f"Missing test case ID: {expected_id}"

    def test_all_have_pass_criteria(self, parser: MBSEParser) -> None:
        for tc in parser.load_test_cases():
            assert len(tc.pass_criteria) > 0, (
                f"TC {tc.id} has no pass criteria"
            )

    def test_all_have_procedure_steps(self, parser: MBSEParser) -> None:
        for tc in parser.load_test_cases():
            assert len(tc.procedure) >= 3, (
                f"TC {tc.id} has fewer than 3 procedure steps"
            )

    def test_all_reference_requirements(self, parser: MBSEParser) -> None:
        for tc in parser.load_test_cases():
            assert len(tc.related_requirements) > 0, (
                f"TC {tc.id} references no requirements"
            )

    def test_estimated_durations_are_positive(self, parser: MBSEParser) -> None:
        for tc in parser.load_test_cases():
            assert tc.estimated_duration_hours > 0, (
                f"TC {tc.id} has non-positive estimated duration: {tc.estimated_duration_hours}"
            )

    def test_get_test_case_by_id(self, parser: MBSEParser) -> None:
        tc = parser.get_test_case_by_id("TC-007")
        assert tc is not None
        assert tc.id == "TC-007"
        assert "Crypto" in tc.title or "Key" in tc.title

    def test_total_duration_reasonable(self, parser: MBSEParser) -> None:
        total = sum(tc.estimated_duration_hours for tc in parser.load_test_cases())
        assert total > 50, f"Total test duration seems too low: {total}h"
        assert total < 500, f"Total test duration seems too high: {total}h"

    def test_tc_battery_endurance_72hours(self, parser: MBSEParser) -> None:
        tc = parser.get_test_case_by_id("TC-012")
        assert tc is not None
        assert tc.estimated_duration_hours >= 72, (
            "Battery endurance test should take ≥72 hours"
        )


# ─────────────────────────────────────────────────────────────────────────────
# Traceability Matrix Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestTraceabilityMatrix:
    def test_loads_without_error(self, parser: MBSEParser) -> None:
        matrix = parser.load_traceability_matrix()
        assert len(matrix) > 0

    def test_all_sr_in_matrix(self, parser: MBSEParser) -> None:
        sr_ids = {sr.id for sr in parser.load_system_requirements()}
        matrix_req_ids = {e.requirement_id for e in parser.load_traceability_matrix()}
        missing = sr_ids - matrix_req_ids
        assert not missing, f"System requirements missing from matrix: {missing}"

    def test_all_sub_in_matrix(self, parser: MBSEParser) -> None:
        sub_ids = {sub.id for sub in parser.load_subsystem_requirements()}
        matrix_req_ids = {e.requirement_id for e in parser.load_traceability_matrix()}
        missing = sub_ids - matrix_req_ids
        assert not missing, f"Subsystem requirements missing from matrix: {missing}"

    def test_all_tc_in_matrix(self, parser: MBSEParser) -> None:
        tc_ids = {tc.id for tc in parser.load_test_cases()}
        matrix_tc_ids = {e.test_case_id for e in parser.load_traceability_matrix()}
        missing = tc_ids - matrix_tc_ids
        assert not missing, f"Test cases missing from matrix: {missing}"

    def test_no_duplicate_sr_entries(self, parser: MBSEParser) -> None:
        matrix = parser.load_traceability_matrix()
        sr_entries = [e for e in matrix if e.requirement_id.startswith("SR-")]
        sr_ids = [e.requirement_id for e in sr_entries]
        assert len(sr_ids) == len(set(sr_ids)), "Duplicate SR entries in traceability matrix"

    def test_matrix_entries_have_test_type(self, parser: MBSEParser) -> None:
        for entry in parser.load_traceability_matrix():
            assert entry.test_type, f"Matrix entry {entry.requirement_id} missing test type"


# ─────────────────────────────────────────────────────────────────────────────
# Traceability Checker Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestTraceabilityChecker:
    def test_checker_runs_without_exception(self, checker: TraceabilityChecker) -> None:
        report = checker.run_all_checks()
        assert isinstance(report, TraceabilityReport)

    def test_all_checks_pass(self, checker: TraceabilityChecker) -> None:
        """This is the key integration test — the model must be fully traced."""
        report = checker.run_all_checks()
        error_issues = [i for i in report.issues if i.severity == "ERROR"]
        error_messages = "\n".join(f"  {i.item_id}: {i.message}" for i in error_issues)
        assert report.passed, (
            f"Traceability check failed with {len(error_issues)} errors:\n{error_messages}"
        )

    def test_report_has_pass_count_greater_than_zero(
        self, checker: TraceabilityChecker
    ) -> None:
        report = checker.run_all_checks()
        assert report.pass_count > 0

    def test_report_stats_have_expected_keys(
        self, checker: TraceabilityChecker
    ) -> None:
        report = checker.run_all_checks()
        expected_keys = {
            "stakeholder_needs",
            "system_requirements",
            "subsystem_requirements",
            "test_cases",
            "traceability_entries",
        }
        assert expected_keys.issubset(set(report.stats.keys()))

    def test_report_stats_counts_are_correct(
        self, checker: TraceabilityChecker
    ) -> None:
        report = checker.run_all_checks()
        assert report.stats["stakeholder_needs"] == 8
        assert report.stats["system_requirements"] == 15
        assert report.stats["subsystem_requirements"] == 12
        assert report.stats["test_cases"] == 15


# ─────────────────────────────────────────────────────────────────────────────
# Doc Generator Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestDocGenerator:
    def test_generates_architecture_summary(self, doc_gen: DocGenerator) -> None:
        content = doc_gen.generate_architecture_summary()
        assert len(content) > 1000, "Architecture summary seems too short"
        assert "Tactical Communications Node" in content
        assert "## 1. Executive Summary" in content
        assert "## 2. Stakeholder Needs" in content
        assert "## 3. System Requirements" in content
        assert "## 4. Subsystem Requirements" in content
        assert "## 5. Use Cases" in content
        assert "## 6. Interface Definitions" in content
        assert "## 7. Verification Summary" in content

    def test_all_sr_ids_appear_in_summary(self, doc_gen: DocGenerator) -> None:
        content = doc_gen.generate_architecture_summary()
        for i in range(1, 16):
            sr_id = f"SR-{i:03d}"
            assert sr_id in content, f"SR ID {sr_id} not found in architecture summary"

    def test_all_sn_ids_appear_in_summary(self, doc_gen: DocGenerator) -> None:
        content = doc_gen.generate_architecture_summary()
        for i in range(1, 9):
            sn_id = f"SN-{i:03d}"
            assert sn_id in content, f"SN ID {sn_id} not found in architecture summary"

    def test_requirements_table_is_valid_markdown(self, doc_gen: DocGenerator) -> None:
        content = doc_gen.generate_requirements_table()
        assert "| ID |" in content
        assert "SN-001" in content
        assert "SR-001" in content
        assert "SUB-001" in content

    def test_traceability_table_is_valid_markdown(self, doc_gen: DocGenerator) -> None:
        content = doc_gen.generate_test_matrix_table()
        assert "| Requirement ID |" in content
        assert "TC-001" in content


# ─────────────────────────────────────────────────────────────────────────────
# Parser Summary Tests
# ─────────────────────────────────────────────────────────────────────────────


class TestParserSummary:
    def test_summary_returns_correct_artifact_counts(
        self, parser: MBSEParser
    ) -> None:
        s = parser.summary()
        assert s["stakeholder_needs"] == 8
        assert s["system_requirements"] == 15
        assert s["subsystem_requirements"] == 12
        assert s["use_cases"] == 5
        assert s["interfaces"] == 5
        assert s["test_cases"] == 15

    def test_invalid_project_root_raises(self) -> None:
        with pytest.raises((ValueError, FileNotFoundError)):
            MBSEParser("/nonexistent/path/that/does/not/exist")

    def test_get_requirement_by_id_returns_none_for_unknown(
        self, parser: MBSEParser
    ) -> None:
        result = parser.get_requirement_by_id("XX-999")
        assert result is None
