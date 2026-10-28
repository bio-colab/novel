#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
WORLD ENGINE - UNIFIED COMMAND-LINE INTERFACE (CLI)
Project: «قطار الرمل» (Sand Train) - Narrative Engineering Core / Framework
Milestone: MILESTONE-NARRATIVE-OS-v1.0 (Phase 3 Decoupling)
License: MIT
==============================================================================
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from world_engine.evaluator import DeclarativeInvariantEvaluator
from world_engine.validator import WorldSchemaValidator
from world_engine.dag import CausalityDAGVerifier
from world_engine.granular import GranularEngine

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "novel_template"
DEFAULT_MANIFEST_PATH = PROJECT_ROOT / "05_WORLD_BRAIN" / "world_manifest.yaml"


def audit_world(manifest_path: Path) -> Dict[str, Any]:
    """Execute holistic schema validation, DAG verification, and invariant evaluation on a world manifest."""
    manifest_path = Path(manifest_path).resolve()
    result: Dict[str, Any] = {
        "manifest_path": str(manifest_path),
        "is_valid": True,
        "manifest_valid": False,
        "rules_valid": False,
        "entities_valid": False,
        "cross_references_valid": False,
        "schema_errors": [],
        "cross_ref_errors": [],
        "dag_valid": False,
        "events_count": 0,
        "rules_evaluated": 0,
        "triggered_rules": 0,
        "invariants_passed": 0,
        "invariants_checked": 0,
        "invariant_violations": [],
    }

    if not manifest_path.exists():
        result["is_valid"] = False
        result["schema_errors"].append(f"Manifest file not found: {manifest_path}")
        return result

    # 1. Schema & Contract Validation
    validator = WorldSchemaValidator()
    report = validator.validate_world_contract(manifest_path)
    result["manifest_valid"] = report["manifest_valid"]
    result["rules_valid"] = report["rules_valid"]
    result["entities_valid"] = report["entities_valid"]
    result["cross_references_valid"] = report["cross_references_valid"]
    result["schema_errors"] = report["errors"]

    if report["errors"]:
        result["is_valid"] = False
        return result

    # 2. Causality Graph Acyclicity Check
    world_dir = manifest_path.parent
    workspace_root = manifest_path.parent.parent
    manifest = validator.load_yaml(manifest_path)
    causality_ref = manifest.get("causality_graph_ref")
    if causality_ref:
        cand1 = world_dir / causality_ref
        cand2 = workspace_root / causality_ref
        c_path = cand1 if cand1.exists() else cand2
        if c_path.exists():
            dag_verifier = CausalityDAGVerifier.from_yaml_file(c_path)
            is_acyclic, order = dag_verifier.verify_dag_acyclicity()
            result["dag_valid"] = is_acyclic
            result["events_count"] = len(dag_verifier.nodes)
            if not is_acyclic:
                result["is_valid"] = False

    # 3. Declarative Invariant Evaluation
    rules_ref = manifest.get("rules_manifest_ref")
    rules_path = None
    if rules_ref:
        cand1 = world_dir / rules_ref
        cand2 = workspace_root / rules_ref
        rules_path = cand1 if cand1.exists() else cand2

    state_path = world_dir / "world_state.yaml"
    evaluator = DeclarativeInvariantEvaluator(
        rules_path=rules_path,
        state_path=state_path if state_path.exists() else None,
        manifest_path=manifest_path
    )
    eval_report = evaluator.evaluate_all()
    result["rules_evaluated"] = eval_report.total_rules
    result["triggered_rules"] = eval_report.triggered_rules
    result["invariants_passed"] = eval_report.invariants_passed
    result["invariants_checked"] = eval_report.invariants_checked
    result["invariant_violations"] = eval_report.violations

    if eval_report.violations:
        result["is_valid"] = False

    return result


def cmd_audit(args: argparse.Namespace) -> int:
    """Execute holistic or granular schema validation and invariant evaluation on a world."""
    manifest_path = Path(args.manifest) if getattr(args, "manifest", None) else DEFAULT_MANIFEST_PATH
    use_json = getattr(args, "json", False)
    instance_dir = manifest_path.parent if manifest_path else None

    # Granular option 1: Audit single rule
    if getattr(args, "rule", None):
        engine = GranularEngine(instance_dir=instance_dir)
        report = engine.audit_single_rule(args.rule)
        if use_json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            if not report.get("found"):
                print(f"❌ {report.get('error')}")
                return 1
            print(f"Audit Law [{report['rule_id']}] {report.get('name')}: {report['status']}")
            print(f"  Domain: {report.get('domain')} | Severity: {report.get('severity')}")
            if report.get("violations"):
                for v in report["violations"]:
                    print(f"  ❌ Violation: {v.get('message')}")
        return 0 if report.get("passed") else 1

    # Granular option 2: Audit single character
    if getattr(args, "character", None):
        engine = GranularEngine(instance_dir=instance_dir)
        report = engine.audit_character(args.character)
        if use_json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            if not report.get("found", True):
                print(f"❌ {report.get('error')}")
                return 1
            print(f"Audit Character [{report.get('character')}]: {report.get('status')}")
            print(f"  Location: {report.get('location')} ({report.get('affordance_slot')})")
            print(f"  Zone Confinement: {report.get('zone_confinement')} | Spatial Collision: {report.get('spatial_collision')}")
            print(f"  Bio-thermal State: {report.get('bio_thermal_status')}")
        return 0

    # Granular option 3: Audit line range
    if getattr(args, "lines", None):
        engine = GranularEngine(instance_dir=instance_dir)
        start_line, end_line = args.lines
        report = engine.audit_lines(start_line, end_line)
        if use_json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(f"Audit Lines [{start_line}..{end_line}]: {report['bugs_count']} documented invariants found")
            for bug in report.get("detected_invariants", []):
                print(f"  ⚠️ [{bug.get('id')}] Lines: {bug.get('matched_lines')} - {bug.get('title')}")
                print(f"     Law Broken: {bug.get('law_broken')} | Severity: {bug.get('severity')}")
        return 0

    # Holistic Audit (classic behavior)
    report = audit_world(manifest_path)

    if use_json:
        # Format serializable dict
        serializable_report = {
            "manifest_path": report["manifest_path"],
            "is_valid": report["is_valid"],
            "manifest_valid": report["manifest_valid"],
            "rules_valid": report["rules_valid"],
            "entities_valid": report["entities_valid"],
            "cross_references_valid": report["cross_references_valid"],
            "schema_errors": report["schema_errors"],
            "dag_valid": report["dag_valid"],
            "events_count": report["events_count"],
            "rules_evaluated": report["rules_evaluated"],
            "triggered_rules": report["triggered_rules"],
            "invariants_passed": report["invariants_passed"],
            "invariants_checked": report["invariants_checked"],
            "violations_count": len(report["invariant_violations"]),
            "invariant_violations": [
                {
                    "rule_id": v.rule_id,
                    "rule_name": v.rule_name,
                    "severity": v.severity,
                    "message": v.message,
                }
                for v in report["invariant_violations"]
            ],
        }
        print(json.dumps(serializable_report, ensure_ascii=False, indent=2))
        return 0 if report["is_valid"] else 1

    print("===========================================================================")
    print("  WORLD ENGINE CLI: UNIFIED AUDIT (مدقق نظام تشغيل العوالم الموحد)")
    print("===========================================================================")
    print(f"Auditing world manifest: {manifest_path}")

    print("\n--- 1. SCHEMA & CONTRACT VALIDATION ---")
    print(f"  • World Manifest Schema:  {'✅ VALID' if report['manifest_valid'] else '❌ INVALID'}")
    print(f"  • Rules Manifest Schema:   {'✅ VALID' if report['rules_valid'] else '❌ INVALID'}")
    print(f"  • Entities Catalog Schema: {'✅ VALID' if report['entities_valid'] else '❌ INVALID'}")
    print(f"  • Cross-References Check:  {'✅ VALID' if report['cross_references_valid'] else '❌ INVALID'}")

    if report["schema_errors"]:
        print("\n--- SCHEMA ERRORS ---")
        for e in report["schema_errors"]:
            print(f"  ❌ {e}")
        return 1

    print("\n--- 2. CAUSALITY DAG CHECK ---")
    print(f"  • Event Chain Acyclicity: {'✅ ACYCLIC (100% Causal)' if report['dag_valid'] else '❌ CYCLIC'}")
    print(f"  • Verified Events Count:  {report['events_count']}")

    print("\n--- 3. DECLARATIVE INVARIANT EVALUATION ---")
    print(f"  • Rules Evaluated:       {report['rules_evaluated']}")
    print(f"  • Active Triggered Laws: {report['triggered_rules']}")
    print(f"  • Invariants Passed:     {report['invariants_passed']} / {report['invariants_checked']}")
    print(f"  • Invariant Violations:  {len(report['invariant_violations'])}")

    if report["invariant_violations"]:
        print("\n--- INVARIANT VIOLATIONS ---")
        for v in report["invariant_violations"]:
            print(f"  ❌ [{v.severity}] {v.rule_id}: {v.message}")
        return 1

    print("\n===========================================================================")
    print("  AUDIT SUCCESS: World passes all schema, causal, and invariant contracts.")
    print("===========================================================================")
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    """Initialize a new narrative world instance from boilerplate template."""
    world_name = args.name
    output_dir = Path(args.output).resolve()
    genre = args.genre or "existential_survival_tragedy"

    print("===========================================================================")
    print("  WORLD ENGINE CLI: SCAFFOLD NEW WORLD (بناء عالم روائي جديد)")
    print("===========================================================================")
    print(f"World Name: {world_name}")
    print(f"Target Directory: {output_dir}")

    if output_dir.exists() and any(output_dir.iterdir()):
        if not args.force:
            print(f"❌ Error: Output directory '{output_dir}' already exists and is not empty. Use --force to overwrite.")
            return 1

    output_dir.mkdir(parents=True, exist_ok=True)

    if not TEMPLATE_DIR.exists():
        print(f"❌ Error: Template directory not found at '{TEMPLATE_DIR}'")
        return 1

    # Copy and customize templates
    replacements = {
        "{{WORLD_ID}}": world_name.lower().replace(" ", "_"),
        "{{WORLD_TITLE}}": world_name,
        "{{GENRE}}": genre,
    }

    files_created = []
    for template_file in TEMPLATE_DIR.glob("*.template.yaml"):
        dest_filename = template_file.name.replace(".template.yaml", ".yaml")
        dest_path = output_dir / dest_filename
        
        content = template_file.read_text(encoding="utf-8")
        for placeholder, val in replacements.items():
            content = content.replace(placeholder, val)
        
        dest_path.write_text(content, encoding="utf-8")
        files_created.append(dest_filename)

    # Copy README if present
    readme_template = TEMPLATE_DIR / "README.md"
    if readme_template.exists():
        shutil.copy(readme_template, output_dir / "README.md")
        files_created.append("README.md")

    print("\n--- SCAFFOLDING COMPLETE ---")
    for f in files_created:
        print(f"  📄 Created: {f}")

    # Automatically validate the newly generated world!
    new_manifest_path = output_dir / "world_manifest.yaml"
    if new_manifest_path.exists():
        validator = WorldSchemaValidator()
        report = validator.validate_world_contract(new_manifest_path)
        print("\n--- AUTOMATIC INITIAL VALIDATION ---")
        print(f"  • Template Contract Valid: {'✅ PASS' if report['overall_success'] else '❌ FAIL'}")

    print("\n===========================================================================")
    print(f"  NEW WORLD READY: cd {output_dir} and start authoring.")
    print("===========================================================================")
    return 0


def cmd_ingest(args: argparse.Namespace) -> int:
    """Ingest a raw narrative text, extract characters/sensory conditions, and synthesize a world instance."""
    input_file = Path(args.input).resolve()
    output_dir = Path(args.output).resolve()

    if not input_file.exists():
        print(f"❌ Error: Input narrative file not found: {input_file}")
        return 1

    print("===========================================================================")
    print("  WORLD ENGINE CLI: NARRATIVE INGESTION (استيراد وتأريض النص السردي)")
    print("===========================================================================")
    print(f"Source Narrative: {input_file}")
    print(f"Target Directory: {output_dir}")

    from world_engine.ingest.manifest_synthesizer import WorldManifestSynthesizer

    synthesizer = WorldManifestSynthesizer()
    res = synthesizer.synthesize_from_file(
        file_path=input_file,
        output_dir=output_dir,
        world_id=args.world_id,
        title=args.title,
        genre=args.genre,
    )

    print("\n--- 1. STRUCTURAL & SENSORY INGESTION ---")
    print(f"  • Total Words Extracted:   {res['total_words']}")
    print(f"  • Chapters Detected:       {res['chapters_count']}")
    print(f"  • Physical Thermal Regime: {res['grounded_regime'].upper()}")

    print("\n--- 2. EXTRACTED NARRATIVE ENTITIES ---")
    print(f"  • Characters Found:        {res['characters_count']}")
    print(f"  • Vehicles / Spaces:       {res['vehicles_count']}")
    print(f"  • Material Props:          {res['props_count']}")
    print(f"  • Landmarks:               {res['landmarks_count']}")

    print("\n--- 3. SYNTHESIZED WORLD SPECIFICATION ---")
    for f in res["files_created"]:
        print(f"  📄 Generated: {f}")

    # Automatic contract audit on newly generated world
    manifest_path = output_dir / "world_manifest.yaml"
    audit_report = audit_world(manifest_path)
    print("\n--- 4. AUTOMATIC INITIAL AUDIT ---")
    print(f"  • Contract Compliance:  {'✅ PASS' if audit_report['is_valid'] else '❌ FAIL'}")
    print(f"  • Invariants Evaluated: {audit_report['invariants_passed']} / {audit_report['invariants_checked']}")

    print("\n===========================================================================")
    print(f"  INGESTION COMPLETE: cd {output_dir} and inspect your synthesized world.")
    print("===========================================================================")
    return 0 if audit_report["is_valid"] else 1


def cmd_recommend_rules(args: argparse.Namespace) -> int:
    """Analyze a narrative text and recommend appropriate domain physical law packs."""
    input_file = Path(args.input).resolve()
    if not input_file.exists():
        print(f"❌ Error: Input narrative file not found: {input_file}")
        return 1

    text = input_file.read_text(encoding="utf-8", errors="replace")
    from world_engine.law_catalog.recommender import DomainLawRecommender

    recommender = DomainLawRecommender()
    report = recommender.recommend_for_text(text, genre_hint=args.genre)

    print("===========================================================================")
    print("  WORLD ENGINE CLI: PHYSICAL LAW RECOMMENDER (مستكشف ومقترح القوانين)")
    print("===========================================================================")
    print(f"Source File: {input_file}")
    print("\n--- 1. DOMAIN CLASSIFICATION ---")
    print(f"  • Recommended Pack:   {report.pack_title} [{report.recommended_pack_id}]")
    print(f"  • Confidence Score:   {report.confidence_score * 100:.0f}%")
    print(f"  • Matched Keywords:   {', '.join(report.matched_keywords) if report.matched_keywords else 'None'}")

    print("\n--- 2. EXPLANATION ---")
    print(f"  {report.explanation}")

    print(f"\n--- 3. SUGGESTED STATUTORY LAWS ({len(report.suggested_rules)}) ---")
    for r in report.suggested_rules:
        print(f"  📜 [{r['id']}] {r['name']} ({r['domain']}) - Severity: {r['severity']}")

    if args.output:
        out_path = Path(args.output).resolve()
        with open(out_path, "w", encoding="utf-8") as f:
            yaml.dump(report.to_rules_manifest_dict(), f, allow_unicode=True, sort_keys=False)
        print(f"\n  📄 Exported rules manifest to: {out_path}")

    print("\n===========================================================================")
    return 0


def cmd_entity(args: argparse.Namespace) -> int:
    """Manage and inspect entities in granular mode."""
    engine = GranularEngine(instance_dir=getattr(args, "instance", None))
    action = args.entity_action
    use_json = getattr(args, "json", False)

    if action == "list":
        data = engine.list_entities(tier=getattr(args, "tier", None))
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  WORLD ENGINE: ENTITY CATALOG ({len(data)} characters)")
            print("===========================================================================")
            for c in data:
                print(f"  • {c['name']} [{c['tier']}] - Role: {c['role']} | Location: {c['location']} ({c['affordance_slot']})")
        return 0

    elif action == "inspect":
        if not getattr(args, "name", None):
            print("❌ Error: Missing character name or ID to inspect.")
            return 1
        data = engine.inspect_entity(args.name)
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            if not data.get("found"):
                print(f"❌ {data.get('error')}")
                return 1
            print("===========================================================================")
            print(f"  CHARACTER DOSSIER: {data['name']} ({data['id']})")
            print("===========================================================================")
            print(f"  Tier: {data['tier']} | Status: {data['status']}")
            print(f"  Role: {data['role']}")
            print(f"  Location: {data['location']} | Affordance Slot: {data['affordance_slot']}")
            print(f"  Behavioral Tic: {data['behavioral_tic']}")
            print(f"  Known Truths: {len(data['known_truths'])} items | Blind Spots: {len(data['blind_spots'])} items")
        return 0 if data.get("found") else 1

    elif action == "locate":
        if not getattr(args, "name", None) or not getattr(args, "zone", None):
            print("❌ Error: Must specify character name and --zone.")
            return 1
        data = engine.locate_entity(args.name, args.zone, slot=getattr(args, "slot", None))
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            if not data.get("success"):
                print(f"❌ {data.get('error')}")
                return 1
            print(f"✅ Relocated {data['character']}: {data['previous_location']} -> {data['new_location']} ({data['assigned_affordance_slot']})")
        return 0 if data.get("success") else 1

    return 1


def cmd_space(args: argparse.Namespace) -> int:
    """Simulate spatial acoustics, atmosphere, and telemetry."""
    engine = GranularEngine(instance_dir=getattr(args, "instance", None))
    action = args.space_action
    use_json = getattr(args, "json", False)

    if action == "status":
        data = engine.get_space_status(milestone_idx=getattr(args, "milestone", None))
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  SPATIAL TOPOLOGY STATUS: {data['spatial_scope']} ({data['total_length_m']}m)")
            print("===========================================================================")
            for z in data["zones"]:
                print(f"  • {z['name']} ({z['id']}): {z['occupants_count']} occupants {z['occupants']}")
        return 0

    elif action == "emit-sound":
        src = getattr(args, "source", "car_01_guard") or "car_01_guard"
        stype = getattr(args, "type", "GUNSHOT") or "GUNSHOT"
        data = engine.simulate_sound_emission(src, sound_type=stype)
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  ACOUSTIC SIMULATION: {data['sound_type']} emitted at {data['source_zone']} ({data['emitted_db']} dB)")
            print("===========================================================================")
            for zid, zinfo in data["zone_attenuations"].items():
                print(f"  • {zinfo['zone_name']}: {zinfo['received_db']} dB ({zinfo['perception_classification']})")
        return 0

    elif action == "check-air":
        zone = getattr(args, "zone", "car_02_middle") or "car_02_middle"
        data = engine.check_air_quality(zone_id=zone)
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  ATMOSPHERIC & AIR AUDIT: {data['zone_id']}")
            print("===========================================================================")
            print(f"  CO2: {data['co2_ppm']} ppm | O2: {data['o2_percentage']}%")
            print(f"  Hypercapnia Status: {data['hypercapnia_status']} (Severity: {data['severity']})")
            print(f"  Governing Law: {data['governing_law']}")
        return 0

    elif action == "telemetry":
        data = engine.get_telemetry(milestone_idx=getattr(args, "milestone", None))
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  PHYSICAL TELEMETRY: [{data['milestone_id']} - {data['clock_time']}]")
            print("===========================================================================")
            print(f"  Temperature: {data['temperature_c']}°C (Diesel gelling: {data['diesel_paraffin_gelling']})")
            print(f"  Westinghouse Pneumatics: {data['westinghouse_brake_pressure_bar']} bar (Brakes clamped: {data['brakes_clamped']})")
            print(f"  Ambient Lux: {data['ambient_lux']} Lux | CO2: {data['co2_car_02_ppm']} ppm")
            print(f"  Battery: {data['battery_charge_percent']}% | Water Reserve: {data['water_reserve_liters']}L")
        return 0

    return 1


def cmd_causal(args: argparse.Namespace) -> int:
    """Inspect and verify causality DAG."""
    engine = GranularEngine(instance_dir=getattr(args, "instance", None))
    action = args.causal_action
    use_json = getattr(args, "json", False)

    if action == "list":
        data = engine.list_causal_events(actor=getattr(args, "actor", None))
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  CAUSALITY TIMELINE ({len(data)} events)")
            print("===========================================================================")
            for ev in data:
                print(f"  • [{ev.get('id')}] T+{ev.get('minute', 0)}m | Actor: {ev.get('actor')} - {ev.get('description')}")
        return 0

    elif action == "trace-causes":
        if not getattr(args, "event_id", None):
            print("❌ Error: Missing event_id to trace causes.")
            return 1
        data = engine.trace_causes(args.event_id)
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            if not data.get("found"):
                print(f"❌ {data.get('error')}")
                return 1
            print("===========================================================================")
            print(f"  UPSTREAM CAUSAL DEPENDENCIES for [{data['event_id']}]: {data['upstream_causes_count']} causes")
            print("===========================================================================")
            for c in data["causes"]:
                print(f"  ⬅️ Caused by: [{c.get('id')}] {c.get('description')}")
        return 0 if data.get("found") else 1

    elif action == "trace-effects":
        if not getattr(args, "event_id", None):
            print("❌ Error: Missing event_id to trace effects.")
            return 1
        data = engine.trace_effects(args.event_id)
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            if not data.get("found"):
                print(f"❌ {data.get('error')}")
                return 1
            print("===========================================================================")
            print(f"  DOWNSTREAM CAUSAL EFFECTS of [{data['event_id']}]: {data['downstream_effects_count']} effects")
            print("===========================================================================")
            for ef in data["effects"]:
                print(f"  ➡️ Leads to: [{ef.get('id')}] {ef.get('description')}")
        return 0 if data.get("found") else 1

    elif action == "verify":
        data = engine.verify_causality()
        if use_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("===========================================================================")
            print(f"  CAUSALITY GRAPH ACYCLICITY: {data['status']}")
            print("===========================================================================")
            print(f"  Is Acyclic: {data['is_acyclic']} | Total Events: {data['events_count']}")
        return 0 if data["is_acyclic"] else 1

    return 1


def cmd_export_vault(args: argparse.Namespace) -> int:
    """Export world instance to a fully connected Obsidian vault."""
    from world_engine.vault_generator import ObsidianVaultGenerator

    instance_dir = args.instance
    if not instance_dir:
        # Default to instances/sand_train_auto or 05_WORLD_BRAIN
        auto_dir = PROJECT_ROOT / "instances" / "sand_train_auto"
        instance_dir = auto_dir if auto_dir.exists() else PROJECT_ROOT / "05_WORLD_BRAIN"

    instance_path = Path(instance_dir).resolve()
    out_path = Path(args.output).resolve()

    if not instance_path.exists():
        print(f"❌ Error: Instance directory not found: {instance_path}")
        return 1

    print("===========================================================================")
    print("  WORLD ENGINE CLI: OBSIDIAN VAULT GENERATOR (مُوَلِّد مستودع أوبسيديان)")
    print("===========================================================================")
    print(f"Source Instance: {instance_path}")
    print(f"Output Vault:    {out_path}")

    generator = ObsidianVaultGenerator(instance_dir=instance_path)
    stats = generator.export(output_dir=out_path)

    print("\n--- VAULT GENERATION STATISTICS ---")
    print(f"  👥 Characters Notes: {stats['characters']}")
    print(f"  📍 Locations Notes:  {stats['locations']}")
    print(f"  ⚖️ Laws Notes:       {stats['laws']}")
    print(f"  ⛓️ Events Notes:     {stats['events']}")
    print(f"  🗝️ Props Notes:      {stats['props']}")
    print(f"  📄 Master Dashboard: 00_لوحة_تحكم_العالم.md")
    print(f"  📊 Total Notes:      {stats['total_notes']}")
    print("\n  ✅ Vault ready! Open in Obsidian with 'Open folder as vault'.")
    print("===========================================================================")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    """Run local writer dashboard server."""
    from world_engine.serve import run_server

    print("===========================================================================")
    print("  WORLD ENGINE CLI: WRITER DASHBOARD SERVER (خادم لوحة الكاتب)")
    print("===========================================================================")
    print(f"Host: http://{args.host}:{args.port}")
    run_server(host=args.host, port=args.port, open_browser=args.open)
    return 0


def main():
    parser = argparse.ArgumentParser(
        prog="world_engine",
        description="Narrative World OS - Core CLI"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Subcommand: audit
    audit_parser = subparsers.add_parser("audit", help="Audit a narrative world against schemas and invariants")
    audit_parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Path to world_manifest.yaml (defaults to Sand Train manifest)"
    )
    audit_parser.add_argument(
        "--rule",
        type=str,
        default=None,
        help="Audit a specific statutory rule or invariant by ID (e.g. LAW-PHYS-01)"
    )
    audit_parser.add_argument(
        "--character",
        type=str,
        default=None,
        help="Audit epistemic and behavioral invariants for a specific character"
    )
    audit_parser.add_argument(
        "--lines",
        type=int,
        nargs=2,
        metavar=("START", "END"),
        default=None,
        help="Audit narrative physical invariants within a specific line range"
    )
    audit_parser.add_argument(
        "--json",
        action="store_true",
        help="Output results in machine-readable JSON format"
    )

    # Subcommand: entity
    entity_parser = subparsers.add_parser("entity", help="Inspect and query narrative entities (characters, agents)")
    entity_parser.add_argument("entity_action", choices=["list", "inspect", "locate"], help="Action to execute")
    entity_parser.add_argument("name", nargs="?", default=None, help="Character name or ID (for inspect/locate)")
    entity_parser.add_argument("--tier", type=str, default=None, help="Filter by tier: primary, secondary, tertiary")
    entity_parser.add_argument("--zone", type=str, default=None, help="Target zone for locate")
    entity_parser.add_argument("--slot", type=str, default=None, help="Specific affordance slot for locate")
    entity_parser.add_argument("--instance", type=Path, default=None, help="Path to world instance directory")
    entity_parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")

    # Subcommand: space
    space_parser = subparsers.add_parser("space", help="Simulate spatial topology, acoustic attenuation, and telemetry")
    space_parser.add_argument("space_action", choices=["status", "emit-sound", "check-air", "telemetry"], help="Action to execute")
    space_parser.add_argument("--source", type=str, default=None, help="Sound emission source zone (e.g. car_01_guard)")
    space_parser.add_argument("--type", type=str, default=None, help="Sound type (GUNSHOT, WHISPER, SCREAM, METAL_GROAN)")
    space_parser.add_argument("--zone", type=str, default=None, help="Zone to check (e.g. car_02_middle)")
    space_parser.add_argument("--milestone", type=int, default=None, help="Milestone index (0 to 4)")
    space_parser.add_argument("--instance", type=Path, default=None, help="Path to world instance directory")
    space_parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")

    # Subcommand: causal
    causal_parser = subparsers.add_parser("causal", help="Inspect and verify causal DAG and event dependencies")
    causal_parser.add_argument("causal_action", choices=["list", "trace-causes", "trace-effects", "verify"], help="Action to execute")
    causal_parser.add_argument("event_id", nargs="?", default=None, help="Event ID (for trace-causes / trace-effects)")
    causal_parser.add_argument("--actor", type=str, default=None, help="Filter events by actor")
    causal_parser.add_argument("--instance", type=Path, default=None, help="Path to world instance directory")
    causal_parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")

    # Subcommand: init
    init_parser = subparsers.add_parser("init", help="Initialize a new narrative world instance from template")
    init_parser.add_argument("--name", type=str, required=True, help="Title of the new narrative world")
    init_parser.add_argument("--output", type=Path, required=True, help="Target directory for the new world")
    init_parser.add_argument("--genre", type=str, default="existential_survival_tragedy", help="Narrative genre")
    init_parser.add_argument("--force", action="store_true", help="Force overwrite existing directory")

    # Subcommand: ingest
    ingest_parser = subparsers.add_parser("ingest", help="Ingest raw narrative text and synthesize world instance")
    ingest_parser.add_argument("input", type=Path, help="Path to raw narrative text file (txt, md)")
    ingest_parser.add_argument("--output", type=Path, required=True, help="Target output directory for synthesized world")
    ingest_parser.add_argument("--world-id", type=str, default=None, help="Identifier for the new world")
    ingest_parser.add_argument("--title", type=str, default=None, help="Title of the novel")
    ingest_parser.add_argument("--genre", type=str, default="existential_survival_tragedy", help="Narrative genre")

    # Subcommand: recommend-rules
    rules_parser = subparsers.add_parser("recommend-rules", help="Recommend domain physical laws for a narrative text")
    rules_parser.add_argument("input", type=Path, help="Path to raw narrative text file (txt, md)")
    rules_parser.add_argument("--genre", type=str, default=None, help="Optional narrative genre hint")
    rules_parser.add_argument("--output", type=Path, default=None, help="Optional output path to export rules_manifest.yaml")

    # Subcommand: export-vault
    vault_parser = subparsers.add_parser("export-vault", help="Export world instance to an Obsidian vault")
    vault_parser.add_argument("--instance", type=Path, default=None, help="Path to world instance directory")
    vault_parser.add_argument("--output", type=Path, required=True, help="Target directory for Obsidian vault")

    # Subcommand: serve
    serve_parser = subparsers.add_parser("serve", help="Launch local writer dashboard server")
    serve_parser.add_argument("--host", type=str, default="127.0.0.1", help="Host interface (default 127.0.0.1)")
    serve_parser.add_argument("--port", type=int, default=8080, help="Port to listen on (default 8080)")
    serve_parser.add_argument("--open", action="store_true", help="Open browser automatically")

    args = parser.parse_args()

    if args.command == "audit":
        sys.exit(cmd_audit(args))
    elif args.command == "entity":
        sys.exit(cmd_entity(args))
    elif args.command == "space":
        sys.exit(cmd_space(args))
    elif args.command == "causal":
        sys.exit(cmd_causal(args))
    elif args.command == "init":
        sys.exit(cmd_init(args))
    elif args.command == "ingest":
        sys.exit(cmd_ingest(args))
    elif args.command == "recommend-rules":
        sys.exit(cmd_recommend_rules(args))
    elif args.command == "export-vault":
        sys.exit(cmd_export_vault(args))
    elif args.command == "serve":
        sys.exit(cmd_serve(args))
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()

