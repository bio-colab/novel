#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
TEST WORLD ENGINE GRANULAR AGENT-NATIVE CLI & SDK (CLI-Anything Paradigm)
Project: «قطار الرمل» (Sand Train) - Narrative Engineering Core
Milestone: MILESTONE-GRANULAR-AGENT-NATIVE-v2.7.0
==============================================================================
"""

import argparse
import json
import sys
from io import StringIO
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import world_engine
from world_engine import GranularEngine
from world_engine.cli import cmd_audit, cmd_entity, cmd_space, cmd_causal


@pytest.fixture
def engine():
    return GranularEngine()


def test_package_exports_and_version():
    """Verify GranularEngine export and framework version."""
    assert hasattr(world_engine, "GranularEngine")
    assert world_engine.__version__ == "1.0.0"
    assert world_engine.__framework_version__ == "2.7.0"


def test_entity_listing_and_filtering(engine):
    """GranularEngine lists entities and correctly filters by tier."""
    all_chars = engine.list_entities()
    assert len(all_chars) >= 5
    names = [c["name"] for c in all_chars]
    assert "أبو علي" in names

    primary = engine.list_entities(tier="primary")
    assert len(primary) >= 1
    assert all(c["tier"] in ("primary", "primary_agent") for c in primary)


def test_entity_inspect(engine):
    """GranularEngine inspects existing and non-existing entities."""
    dossier = engine.inspect_entity("أبو علي")
    assert dossier["found"] is True
    assert dossier["name"] == "أبو علي"
    assert "location" in dossier
    assert "affordance_slot" in dossier
    assert isinstance(dossier["known_truths"], list)
    assert isinstance(dossier["blind_spots"], list)

    missing = engine.inspect_entity("شخصية_وهمية_غير_موجودة")
    assert missing["found"] is False
    assert "error" in missing


def test_entity_locate(engine):
    """GranularEngine relocates a character to a valid zone."""
    res = engine.locate_entity("أبو علي", "car_02_middle")
    assert res["success"] is True
    assert res["new_location"] == "car_02_middle"

    invalid_zone = engine.locate_entity("أبو علي", "car_99_fantasy")
    assert invalid_zone["success"] is False


def test_space_status(engine):
    """GranularEngine returns topology and zone occupants."""
    status = engine.get_space_status()
    assert status["spatial_scope"] in ("linear_train_envelope_1d", "قطار الرمل السردي")
    assert status["total_length_m"] == 57.4
    assert len(status["zones"]) >= 3


def test_space_acoustic_simulation(engine):
    """GranularEngine computes acoustic attenuation across carriages."""
    report = engine.simulate_sound_emission("car_01_guard", sound_type="GUNSHOT")
    assert report["source_zone"] == "car_01_guard"
    assert report["sound_type"] == "GUNSHOT"
    assert report["emitted_db"] == 150.0
    assert "car_01_guard" in report["zone_attenuations"]
    assert "car_02_middle" in report["zone_attenuations"]
    assert "car_03_rear" in report["zone_attenuations"]

    # car_01 receives source level 150dB, car_02 should attenuate
    assert report["zone_attenuations"]["car_01_guard"]["received_db"] == 150.0
    assert report["zone_attenuations"]["car_02_middle"]["received_db"] < 150.0


def test_space_check_air(engine):
    """GranularEngine checks air quality and hypercapnia risk."""
    air = engine.check_air_quality("car_02_middle")
    assert air["zone_id"] == "car_02_middle"
    assert air["co2_ppm"] >= 400
    assert "hypercapnia_status" in air
    assert "governing_law" in air


def test_space_telemetry(engine):
    """GranularEngine returns physical environmental telemetry."""
    telem = engine.get_telemetry(milestone_idx=0)
    assert "temperature_c" in telem
    assert "westinghouse_brake_pressure_bar" in telem
    assert "ambient_lux" in telem
    assert "diesel_paraffin_gelling" in telem


def test_causal_listing_and_tracing(engine):
    """GranularEngine queries causal timeline and traces DAG dependencies."""
    events = engine.list_causal_events()
    assert len(events) >= 3

    # DAG acyclicity verification
    dag_status = engine.verify_causality()
    assert dag_status["is_acyclic"] is True
    assert dag_status["status"] == "PASS"

    first_event_id = events[0]["id"]
    causes = engine.trace_causes(first_event_id)
    assert causes["found"] is True

    effects = engine.trace_effects(first_event_id)
    assert effects["found"] is True


def test_audit_single_rule(engine):
    """GranularEngine evaluates single statutory rule by ID."""
    res = engine.audit_single_rule("LAW-THERMO-01")
    assert res["found"] is True
    assert res["passed"] is True
    assert res["status"] == "PASS"

    missing = engine.audit_single_rule("NON-EXISTENT-RULE")
    assert missing["found"] is False


def test_audit_character(engine):
    """GranularEngine evaluates character epistemic and physical invariants."""
    res = engine.audit_character("أبو علي")
    assert res["character"] == "أبو علي"
    assert res["status"] == "PASS"
    assert res["spatial_collision"] in ("PASS_NON_COLLIDING", "NONE")


def test_audit_lines(engine):
    """GranularEngine audits line ranges and detects documented bugs/invariants."""
    res = engine.audit_lines(500, 600)
    assert res["start_line"] == 500
    assert res["end_line"] == 600
    # Line 577 has WORLD-BUG-007
    assert res["bugs_count"] >= 1
    bug_ids = [b["id"] for b in res["detected_invariants"]]
    assert "WORLD-BUG-007" in bug_ids


def test_cli_entity_subcommand_json(capsys):
    """CLI entity command works and returns valid JSON."""
    args = argparse.Namespace(
        entity_action="list",
        tier="primary",
        name=None,
        zone=None,
        slot=None,
        instance=None,
        json=True,
    )
    code = cmd_entity(args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert isinstance(parsed, list)
    assert len(parsed) >= 1

    # Inspect command via CLI
    inspect_args = argparse.Namespace(
        entity_action="inspect",
        name="أبو علي",
        tier=None,
        zone=None,
        slot=None,
        instance=None,
        json=True,
    )
    code = cmd_entity(inspect_args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["found"] is True
    assert parsed["name"] == "أبو علي"


def test_cli_space_subcommand_json(capsys):
    """CLI space command works and returns valid JSON."""
    args = argparse.Namespace(
        space_action="emit-sound",
        source="car_01_guard",
        type="GUNSHOT",
        zone=None,
        milestone=None,
        instance=None,
        json=True,
    )
    code = cmd_space(args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["source_zone"] == "car_01_guard"
    assert parsed["sound_type"] == "GUNSHOT"


def test_cli_causal_subcommand_json(capsys):
    """CLI causal command works and returns valid JSON."""
    args = argparse.Namespace(
        causal_action="verify",
        event_id=None,
        actor=None,
        instance=None,
        json=True,
    )
    code = cmd_causal(args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["is_acyclic"] is True


def test_cli_audit_granular_subcommands_json(capsys):
    """CLI audit command handles granular flags with JSON output."""
    # Audit rule
    rule_args = argparse.Namespace(
        manifest=None,
        rule="LAW-THERMO-01",
        character=None,
        lines=None,
        json=True,
    )
    code = cmd_audit(rule_args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["rule_id"] == "LAW-THERMO-01"
    assert parsed["passed"] is True

    # Audit lines
    lines_args = argparse.Namespace(
        manifest=None,
        rule=None,
        character=None,
        lines=[500, 600],
        json=True,
    )
    code = cmd_audit(lines_args)
    assert code == 0
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["start_line"] == 500
    assert parsed["bugs_count"] >= 1
