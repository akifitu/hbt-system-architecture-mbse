"""
Model Loader

Reads all YAML model files and provides a unified model object
for diagram generation and documentation export.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import yaml


MODEL_DIR = Path(__file__).resolve().parent.parent / "model"


def load_yaml(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_model() -> Dict[str, Any]:
    """Load all model YAML files into a unified dictionary."""
    model = {}

    # Operational
    ops_dir = MODEL_DIR / "operational"
    if ops_dir.exists():
        for f in sorted(ops_dir.glob("*.yaml")):
            model[f.stem] = load_yaml(f)

    # System context
    ctx_dir = MODEL_DIR / "system_context"
    if ctx_dir.exists():
        for f in sorted(ctx_dir.glob("*.yaml")):
            model[f.stem] = load_yaml(f)

    # Logical
    log_dir = MODEL_DIR / "logical"
    if log_dir.exists():
        for f in sorted(log_dir.glob("*.yaml")):
            model[f.stem] = load_yaml(f)

    # Interfaces
    ifc_dir = MODEL_DIR / "interfaces"
    if ifc_dir.exists():
        for f in sorted(ifc_dir.glob("*.yaml")):
            model[f.stem] = load_yaml(f)

    return model


def get_logical_blocks(model: Dict[str, Any]):
    return model.get("logical_architecture", {}).get("logical_blocks", [])


def get_logical_interfaces(model: Dict[str, Any]):
    return model.get("logical_architecture", {}).get("logical_interfaces", [])


def get_external_actors(model: Dict[str, Any]):
    return model.get("system_context", {}).get("external_actors", [])


def get_boundary_interfaces(model: Dict[str, Any]):
    return model.get("system_context", {}).get("boundary_interfaces", [])


def get_scenarios(model: Dict[str, Any]):
    return model.get("operational_scenarios", {}).get("scenarios", [])


def get_stakeholder_needs(model: Dict[str, Any]):
    return model.get("stakeholder_needs", {}).get("stakeholders", [])


def get_external_interfaces(model: Dict[str, Any]):
    return model.get("interface_catalog", {}).get("external_interfaces", [])


def get_internal_interfaces(model: Dict[str, Any]):
    return model.get("interface_catalog", {}).get("internal_interfaces", [])
