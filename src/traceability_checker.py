#!/usr/bin/env python3
"""
traceability_checker.py — Traceability Completeness Verifier
=============================================================
Verifies that the MBSE model is fully traced:
  1. Every system requirement (SR-xxx) is linked to at least one test case.
  2. Every subsystem requirement (SUB-xxx) is linked to at least one test case.
  3. Every test case references at least one valid requirement ID.
  4. No requirement is orphaned (exists in YAML but absent from traceability CSV).
  5. No test case is orphaned (exists in YAML but absent from traceability CSV).
  6. Traceability links in CSV point to real requirement and test case IDs.

Exit codes:
  0 — all checks pass
  1 — one or more traceability gaps found

Usage:
    python traceability_checker.py --project-root /path/to/project
    python traceability_checker.py --project-root . --report results/traceability_report.html
"""

from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Allow running from project root without installing as package
sys.path.insert(0, str(Path(__file__).parent))

from mbse_parser import MBSEParser

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Result data models
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class TraceabilityIssue:
    severity: str  # ERROR, WARNING
    category: str  # ORPHAN_REQ, ORPHAN_TC, BROKEN_LINK, MISSING_TEST, etc.
    item_id: str
    message: str


@dataclass
class TraceabilityReport:
    pass_count: int = 0
    issue_count: int = 0
    issues: list[TraceabilityIssue] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(i.severity != "ERROR" for i in self.issues)

    def add_issue(self, severity: str, category: str, item_id: str, message: str) -> None:
        self.issues.append(TraceabilityIssue(severity, category, item_id, message))
        self.issue_count += 1

    def add_pass(self, count: int = 1) -> None:
        self.pass_count += count


# ─────────────────────────────────────────────────────────────────────────────
# Checker
# ─────────────────────────────────────────────────────────────────────────────


class TraceabilityChecker:
    """
    Performs comprehensive traceability analysis on MBSE model artifacts.

    Parameters
    ----------
    project_root : str | Path
        Path to the MBSE project root directory.
    """

    def __init__(self, project_root: str | Path) -> None:
        self.parser = MBSEParser(project_root)

    def run_all_checks(self) -> TraceabilityReport:
        """
        Execute all traceability checks and return a consolidated report.

        Returns
        -------
        TraceabilityReport with pass/fail details.
        """
        report = TraceabilityReport()

        # Load all artifacts
        sn_list = self.parser.load_stakeholder_needs()
        sr_list = self.parser.load_system_requirements()
        sub_list = self.parser.load_subsystem_requirements()
        tc_list = self.parser.load_test_cases()
        matrix = self.parser.load_traceability_matrix()

        # Build ID sets for cross-referencing
        sn_ids = {sn.id for sn in sn_list}
        sr_ids = {sr.id for sr in sr_list}
        sub_ids = {sub.id for sub in sub_list}
        all_req_ids = sn_ids | sr_ids | sub_ids
        tc_ids = {tc.id for tc in tc_list}

        # IDs from the traceability matrix
        matrix_req_ids = {e.requirement_id for e in matrix}
        matrix_tc_ids = {e.test_case_id for e in matrix}

        # Build forward map: requirement_id → list of TC IDs from matrix
        req_to_tcs: dict[str, list[str]] = {}
        for entry in matrix:
            req_to_tcs.setdefault(entry.requirement_id, []).append(entry.test_case_id)

        # Build reverse map: TC_id → list of req IDs from matrix
        tc_to_reqs: dict[str, list[str]] = {}
        for entry in matrix:
            tc_to_reqs.setdefault(entry.test_case_id, []).append(entry.requirement_id)

        report.stats = {
            "stakeholder_needs": len(sn_ids),
            "system_requirements": len(sr_ids),
            "subsystem_requirements": len(sub_ids),
            "test_cases": len(tc_ids),
            "traceability_entries": len(matrix),
        }

        # ── Check 1: Every SR must appear in the traceability matrix ──────────
        log.info("Check 1: SR coverage in traceability matrix")
        for sr in sr_list:
            if sr.id in matrix_req_ids:
                report.add_pass()
            else:
                report.add_issue(
                    "ERROR",
                    "MISSING_SR_IN_MATRIX",
                    sr.id,
                    f"System requirement {sr.id} ({sr.title!r}) has no entry in the traceability matrix.",
                )

        # ── Check 2: Every SUB must appear in the traceability matrix ─────────
        log.info("Check 2: SUB coverage in traceability matrix")
        for sub in sub_list:
            if sub.id in matrix_req_ids:
                report.add_pass()
            else:
                report.add_issue(
                    "ERROR",
                    "MISSING_SUB_IN_MATRIX",
                    sub.id,
                    f"Subsystem requirement {sub.id} ({sub.title!r}) has no entry in the traceability matrix.",
                )

        # ── Check 3: Every TC must appear in the traceability matrix ──────────
        log.info("Check 3: TC coverage in traceability matrix")
        for tc in tc_list:
            if tc.id in matrix_tc_ids:
                report.add_pass()
            else:
                report.add_issue(
                    "ERROR",
                    "MISSING_TC_IN_MATRIX",
                    tc.id,
                    f"Test case {tc.id} ({tc.title!r}) has no entry in the traceability matrix.",
                )

        # ── Check 4: Every test case references at least one real requirement ──
        log.info("Check 4: TC → Requirement forward links")
        for tc in tc_list:
            for req_ref in tc.related_requirements:
                if req_ref in all_req_ids:
                    report.add_pass()
                else:
                    report.add_issue(
                        "ERROR",
                        "BROKEN_TC_TO_REQ_LINK",
                        tc.id,
                        f"Test case {tc.id} references unknown requirement ID {req_ref!r}.",
                    )

        # ── Check 5: Every SR/SUB has a verification_reference pointing to a real TC
        log.info("Check 5: Req → TC backward links")
        for sr in sr_list:
            tc_ref = sr.verification_reference
            if tc_ref in tc_ids:
                report.add_pass()
            else:
                report.add_issue(
                    "ERROR",
                    "BROKEN_REQ_TO_TC_LINK",
                    sr.id,
                    f"System requirement {sr.id} references unknown test case {tc_ref!r}.",
                )
        for sub in sub_list:
            tc_ref = sub.verification_reference
            if tc_ref in tc_ids:
                report.add_pass()
            else:
                report.add_issue(
                    "ERROR",
                    "BROKEN_REQ_TO_TC_LINK",
                    sub.id,
                    f"Subsystem requirement {sub.id} references unknown test case {tc_ref!r}.",
                )

        # ── Check 6: Traceability matrix entries point to real IDs ────────────
        log.info("Check 6: Traceability matrix link integrity")
        for entry in matrix:
            req_ok = entry.requirement_id in all_req_ids
            tc_ok = entry.test_case_id in tc_ids
            if req_ok and tc_ok:
                report.add_pass()
            else:
                if not req_ok:
                    report.add_issue(
                        "ERROR",
                        "MATRIX_BROKEN_REQ_ID",
                        entry.requirement_id,
                        f"Traceability matrix entry references unknown requirement ID {entry.requirement_id!r}.",
                    )
                if not tc_ok:
                    report.add_issue(
                        "ERROR",
                        "MATRIX_BROKEN_TC_ID",
                        entry.test_case_id,
                        f"Traceability matrix entry references unknown test case ID {entry.test_case_id!r}.",
                    )

        # ── Check 7: Stakeholder needs are allocated to real system requirements
        log.info("Check 7: Stakeholder need → SR allocation")
        for sn in sn_list:
            for sr_ref in sn.allocated_to_requirements:
                if sr_ref in sr_ids:
                    report.add_pass()
                else:
                    report.add_issue(
                        "WARNING",
                        "BROKEN_SN_ALLOCATION",
                        sn.id,
                        f"Stakeholder need {sn.id} is allocated to unknown SR {sr_ref!r}.",
                    )

        # ── Check 8: SR derived_from references are valid SN IDs ─────────────
        log.info("Check 8: SR → SN derivation chain")
        for sr in sr_list:
            for sn_ref in sr.derived_from:
                if sn_ref in sn_ids:
                    report.add_pass()
                else:
                    report.add_issue(
                        "WARNING",
                        "BROKEN_SR_DERIVATION",
                        sr.id,
                        f"System requirement {sr.id} derived_from unknown SN {sn_ref!r}.",
                    )

        # ── Check 9: SUB derived_from references are valid SR IDs ────────────
        log.info("Check 9: SUB → SR derivation chain")
        for sub in sub_list:
            for sr_ref in sub.derived_from:
                if sr_ref in sr_ids:
                    report.add_pass()
                else:
                    report.add_issue(
                        "WARNING",
                        "BROKEN_SUB_DERIVATION",
                        sub.id,
                        f"Subsystem requirement {sub.id} derived_from unknown SR {sr_ref!r}.",
                    )

        log.info(
            "Traceability check complete: %d passes, %d issues (%d errors)",
            report.pass_count,
            report.issue_count,
            sum(1 for i in report.issues if i.severity == "ERROR"),
        )
        return report


# ─────────────────────────────────────────────────────────────────────────────
# Report printers
# ─────────────────────────────────────────────────────────────────────────────


def print_report_console(report: TraceabilityReport) -> None:
    """Print a human-readable report to stdout."""
    status = "PASS" if report.passed else "FAIL"
    print()
    print("=" * 70)
    print(f"  TRACEABILITY CHECK REPORT — {status}")
    print("=" * 70)
    print()
    print("Model Statistics:")
    for k, v in report.stats.items():
        print(f"  {k:<32} {v}")
    print()
    print(f"  Checks passed  : {report.pass_count}")
    print(f"  Issues found   : {report.issue_count}")
    error_count = sum(1 for i in report.issues if i.severity == "ERROR")
    warning_count = sum(1 for i in report.issues if i.severity == "WARNING")
    print(f"    Errors       : {error_count}")
    print(f"    Warnings     : {warning_count}")
    print()

    if not report.issues:
        print("  All traceability checks passed. Model is fully traced.")
    else:
        print("Issues:")
        print("-" * 70)
        for issue in sorted(report.issues, key=lambda x: (x.severity, x.item_id)):
            icon = "[ERROR]  " if issue.severity == "ERROR" else "[WARNING]"
            print(f"  {icon} [{issue.item_id}] {issue.message}")
    print()
    print("=" * 70)


def generate_html_report(report: TraceabilityReport, output_path: Path) -> None:
    """Generate a self-contained HTML traceability report."""
    status_color = "#28a745" if report.passed else "#dc3545"
    status_text = "PASS" if report.passed else "FAIL"

    error_count = sum(1 for i in report.issues if i.severity == "ERROR")
    warning_count = sum(1 for i in report.issues if i.severity == "WARNING")

    # Build issues table rows
    issue_rows = ""
    for issue in sorted(report.issues, key=lambda x: (x.severity, x.item_id)):
        severity_class = "table-danger" if issue.severity == "ERROR" else "table-warning"
        issue_rows += (
            f"<tr class='{severity_class}'>"
            f"<td>{issue.severity}</td>"
            f"<td>{issue.category}</td>"
            f"<td><code>{issue.item_id}</code></td>"
            f"<td>{issue.message}</td>"
            f"</tr>\n"
        )

    no_issues_message = ""
    if not report.issues:
        no_issues_message = (
            "<div class='alert alert-success mt-3'>"
            "<strong>All traceability checks passed.</strong> "
            "The model is fully traced with no orphaned requirements or broken links."
            "</div>"
        )

    stats_rows = ""
    for k, v in report.stats.items():
        stats_rows += f"<tr><td>{k.replace('_', ' ').title()}</td><td>{v}</td></tr>\n"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TCN MBSE Traceability Report</title>
  <link rel="stylesheet"
    href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
  <style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f8f9fa; }}
    .report-header {{ background: {status_color}; color: white; padding: 2rem; border-radius: 8px; }}
    .stat-card {{ background: white; border-radius: 8px; padding: 1.5rem;
                  box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
    code {{ color: #d63384; }}
    .section-title {{ border-left: 4px solid #0d6efd; padding-left: 0.75rem; margin-bottom: 1rem; }}
  </style>
</head>
<body>
<div class="container py-4">

  <!-- Header -->
  <div class="report-header mb-4">
    <h1 class="mb-1">Tactical Communications Node</h1>
    <h2 class="mb-3">MBSE Traceability Report</h2>
    <div class="d-flex gap-4">
      <div>
        <span class="fs-1 fw-bold">{status_text}</span>
      </div>
      <div>
        <div>Checks Passed: <strong>{report.pass_count}</strong></div>
        <div>Errors: <strong>{error_count}</strong></div>
        <div>Warnings: <strong>{warning_count}</strong></div>
      </div>
    </div>
  </div>

  <!-- Model Statistics -->
  <div class="row mb-4">
    <div class="col-md-6">
      <div class="stat-card h-100">
        <h4 class="section-title">Model Statistics</h4>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr><th>Artifact</th><th>Count</th></tr>
          </thead>
          <tbody>
            {stats_rows}
          </tbody>
        </table>
      </div>
    </div>
    <div class="col-md-6">
      <div class="stat-card h-100">
        <h4 class="section-title">Check Summary</h4>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr><th>Check</th><th>Count</th></tr>
          </thead>
          <tbody>
            <tr class="table-success"><td>Checks Passed</td><td>{report.pass_count}</td></tr>
            <tr class="{'table-danger' if error_count > 0 else 'table-success'}">
              <td>Errors (FAIL)</td><td>{error_count}</td></tr>
            <tr class="{'table-warning' if warning_count > 0 else 'table-success'}">
              <td>Warnings</td><td>{warning_count}</td></tr>
            <tr><td><strong>Total Issues</strong></td><td><strong>{report.issue_count}</strong></td></tr>
          </tbody>
        </table>
        <h5 class="mt-3">Checks Performed:</h5>
        <ol class="small">
          <li>Every SR in traceability matrix</li>
          <li>Every SUB in traceability matrix</li>
          <li>Every TC in traceability matrix</li>
          <li>TC → Requirement forward links valid</li>
          <li>Req → TC backward links valid</li>
          <li>Traceability matrix link integrity</li>
          <li>SN → SR allocation chain</li>
          <li>SR → SN derivation chain</li>
          <li>SUB → SR derivation chain</li>
        </ol>
      </div>
    </div>
  </div>

  <!-- Issues Table -->
  <div class="stat-card mb-4">
    <h4 class="section-title">Traceability Issues</h4>
    {no_issues_message}
    {"" if not report.issues else f"""
    <div class="table-responsive">
      <table class="table table-sm table-bordered table-hover">
        <thead class="table-dark">
          <tr>
            <th>Severity</th>
            <th>Category</th>
            <th>Item ID</th>
            <th>Message</th>
          </tr>
        </thead>
        <tbody>
          {issue_rows}
        </tbody>
      </table>
    </div>
    """}
  </div>

  <div class="text-muted text-center small">
    Generated by traceability_checker.py &mdash;
    Tactical Communications Node MBSE Project
  </div>

</div>
</body>
</html>
"""

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    log.info("HTML report written to %s", output_path)


# ─────────────────────────────────────────────────────────────────────────────
# CLI entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    cli = argparse.ArgumentParser(description="TCN MBSE Traceability Checker")
    cli.add_argument(
        "--project-root",
        default=".",
        help="Path to MBSE project root (default: current directory)",
    )
    cli.add_argument(
        "--report",
        default=None,
        help="Optional path to write HTML report (e.g. results/traceability_report.html)",
    )
    cli.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress detailed console output",
    )
    args = cli.parse_args()

    checker = TraceabilityChecker(args.project_root)
    report = checker.run_all_checks()

    if not args.quiet:
        print_report_console(report)

    if args.report:
        generate_html_report(report, Path(args.report))
        print(f"HTML report written: {args.report}")

    sys.exit(0 if report.passed else 1)
