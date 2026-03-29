"""Tests for model loading and artifact generation."""

import sys
from pathlib import Path

# Add scripts to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import pytest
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


@pytest.fixture(scope="module")
def model():
    return load_model()


class TestModelLoading:
    def test_model_loads(self, model):
        assert isinstance(model, dict)
        assert len(model) > 0

    def test_has_operational_scenarios(self, model):
        assert "operational_scenarios" in model

    def test_has_system_context(self, model):
        assert "system_context" in model

    def test_has_logical_architecture(self, model):
        assert "logical_architecture" in model

    def test_has_interface_catalog(self, model):
        assert "interface_catalog" in model


class TestOperationalScenarios:
    def test_scenarios_exist(self, model):
        scenarios = get_scenarios(model)
        assert len(scenarios) >= 4

    def test_scenario_has_required_fields(self, model):
        for s in get_scenarios(model):
            assert "id" in s
            assert "name" in s
            assert "description" in s
            assert "actors" in s
            assert "key_exchanges" in s

    def test_scenario_ids_unique(self, model):
        ids = [s["id"] for s in get_scenarios(model)]
        assert len(ids) == len(set(ids))


class TestSystemContext:
    def test_external_actors_exist(self, model):
        actors = get_external_actors(model)
        assert len(actors) >= 5

    def test_boundary_interfaces_exist(self, model):
        bi = get_boundary_interfaces(model)
        assert len(bi) >= 5

    def test_actors_have_id_and_name(self, model):
        for actor in get_external_actors(model):
            assert "id" in actor
            assert "name" in actor
            assert "type" in actor


class TestLogicalArchitecture:
    def test_blocks_exist(self, model):
        blocks = get_logical_blocks(model)
        assert len(blocks) >= 8

    def test_blocks_have_functions(self, model):
        for block in get_logical_blocks(model):
            assert "allocated_functions" in block
            assert len(block["allocated_functions"]) >= 2

    def test_interfaces_exist(self, model):
        interfaces = get_logical_interfaces(model)
        assert len(interfaces) >= 8

    def test_block_ids_unique(self, model):
        ids = [b["id"] for b in get_logical_blocks(model)]
        assert len(ids) == len(set(ids))


class TestInterfaceCatalog:
    def test_external_interfaces_exist(self, model):
        ext = get_external_interfaces(model)
        assert len(ext) >= 5

    def test_internal_interfaces_exist(self, model):
        internal = get_internal_interfaces(model)
        assert len(internal) >= 3

    def test_interfaces_have_verification(self, model):
        for ifc in get_external_interfaces(model):
            assert "verification" in ifc


class TestStakeholderNeeds:
    def test_stakeholders_exist(self, model):
        sh = get_stakeholder_needs(model)
        assert len(sh) >= 4

    def test_needs_have_priority(self, model):
        for sh in get_stakeholder_needs(model):
            for need in sh.get("needs", []):
                assert "priority" in need
                assert need["priority"] in ["critical", "high", "medium", "low"]
