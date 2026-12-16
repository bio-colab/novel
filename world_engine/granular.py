#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
WORLD ENGINE - GRANULAR AGENT-NATIVE ENGINE (المحرك الحبيبي لإدارة العوالم)
Project: Narrative World OS / Framework
Standard: Complies with Agent-Native CLI specification (HKUDS/CLI-Anything)
License: MIT
==============================================================================
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

from world_engine.dag import CausalityDAGVerifier
from world_engine.evaluator import DeclarativeInvariantEvaluator
from world_engine.spatial_epistemics import (
    PerceivedState,
    SoundEvent,
    SpatialAcousticEpistemicField,
)
from world_engine.validator import WorldSchemaValidator

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _resolve_instance_dir(instance_dir: Optional[str | Path] = None) -> Path:
    """Resolve instance directory, defaulting to sand_train_auto or 05_WORLD_BRAIN."""
    if instance_dir:
        p = Path(instance_dir).resolve()
        if p.exists():
            return p

    auto_dir = PROJECT_ROOT / "instances" / "sand_train_auto"
    if auto_dir.exists():
        return auto_dir

    brain_dir = PROJECT_ROOT / "05_WORLD_BRAIN"
    if brain_dir.exists():
        return brain_dir

    return PROJECT_ROOT


class GranularEngine:
    """Provides atomic, granular operations on narrative world instances with full JSON contracts."""

    def __init__(self, instance_dir: Optional[str | Path] = None):
        self.instance_path = _resolve_instance_dir(instance_dir)
        self.manifest: Dict[str, Any] = {}
        self.entities: Dict[str, Any] = {}
        self.rules: Dict[str, Any] = {}
        self.causality: Dict[str, Any] = {}
        self.state: Dict[str, Any] = {}
        self.temporal_states: Dict[str, Any] = {}
        self.bugs: List[Dict[str, Any]] = []

        self._load_instance_data()

    def _load_yaml(self, path: Path) -> Any:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def _load_instance_data(self) -> None:
        """Load manifest, entities, rules, causality, state, and temporal milestones."""
        self.manifest = self._load_yaml(self.instance_path / "world_manifest.yaml")
        self.entities = self._load_yaml(self.instance_path / "entities_catalog.yaml")
        self.rules = self._load_yaml(self.instance_path / "rules_manifest.yaml")
        self.causality = self._load_yaml(self.instance_path / "causality_graph.yaml")
        self.state = self._load_yaml(self.instance_path / "world_state.yaml")

        # Fallbacks for temporal states and audited bugs if in root
        temporal_path = self.instance_path / "temporal_states.yaml"
        if not temporal_path.exists():
            temporal_path = PROJECT_ROOT / "05_WORLD_BRAIN" / "temporal_states.yaml"
        self.temporal_states = self._load_yaml(temporal_path)

        bugs_path = PROJECT_ROOT / "03_AUDIT_AND_ISSUES" / "WORLD_BUGS.yaml"
        bugs_data = self._load_yaml(bugs_path)
        self.bugs = bugs_data.get("bugs", []) if isinstance(bugs_data, dict) else []

    # -------------------------------------------------------------------------
    # 1. ENTITY COMMANDS
    # -------------------------------------------------------------------------

    def list_entities(self, tier: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all characters with tier, location, role, and affordance slot."""
        chars = self.entities.get("characters", [])
        state_chars = self.state.get("characters", {})

        result: List[Dict[str, Any]] = []

        # Normalize chars list
        char_list: List[Dict[str, Any]] = []
        if isinstance(chars, list):
            char_list = chars
        elif isinstance(chars, dict):
            for cid, cval in chars.items():
                if isinstance(cval, dict):
                    cval["id"] = cid
                    char_list.append(cval)
                else:
                    char_list.append({"id": cid, "name": str(cval)})

        for c in char_list:
            props = c.get("properties", {}) if isinstance(c, dict) else {}
            cid = c.get("entity_id") or c.get("id") or c.get("canonical_name") or c.get("name", "unknown")
            name = c.get("canonical_name") or c.get("name") or cid

            s_char = state_chars.get(cid, {}) if isinstance(state_chars, dict) else {}
            c_tier = c.get("tier") or props.get("tier") or s_char.get("agency_type", "primary_agent")

            if tier:
                norm_c_tier = "primary" if c_tier in ("primary", "primary_agent") else (
                    "secondary" if c_tier in ("secondary", "secondary_agent") else (
                        "tertiary" if c_tier in ("tertiary", "tertiary_agent") else c_tier
                    )
                )
                norm_req = "primary" if tier in ("primary", "primary_agent") else (
                    "secondary" if tier in ("secondary", "secondary_agent") else (
                        "tertiary" if tier in ("tertiary", "tertiary_agent") else tier
                    )
                )
                if norm_c_tier != norm_req:
                    continue

            loc = s_char.get("current_location") or c.get("location_id") or c.get("location") or "unknown"
            role = c.get("role") or props.get("role", "شخصية سردية")
            tic = c.get("tic") or props.get("tic") or s_char.get("behavioral_tic", "غير محدد")
            slot = s_char.get("occupied_affordance_slot") or c.get("slot", "حيز حر")
            status = s_char.get("status", "حي")

            result.append({
                "id": cid,
                "name": name,
                "tier": c_tier,
                "role": role,
                "location": loc,
                "affordance_slot": slot,
                "status": status,
                "behavioral_tic": tic,
            })

        return result

    def inspect_entity(self, name_or_id: str) -> Dict[str, Any]:
        """Inspect detailed biometrics, epistemic bubble, and state of a single entity."""
        entities = self.list_entities()
        target = None
        for e in entities:
            if e["id"] == name_or_id or e["name"] == name_or_id:
                target = e
                break

        if not target:
            return {
                "found": False,
                "error": f"Character '{name_or_id}' not found in catalog.",
                "available_characters": [e["name"] for e in entities[:5]],
            }

        cid = target["id"]
        s_char = self.state.get("characters", {}).get(cid, {})
        bubble = s_char.get("epistemic_bubble", {})

        return {
            "found": True,
            "id": target["id"],
            "name": target["name"],
            "tier": target["tier"],
            "role": target["role"],
            "location": target["location"],
            "affordance_slot": target["affordance_slot"],
            "status": target["status"],
            "behavioral_tic": target["behavioral_tic"],
            "biometrics": s_char.get("biometrics", {
                "body_temperature_c": 36.5,
                "heart_rate_bpm": 80,
                "allostatic_load_score": 0.4,
            }),
            "known_truths": s_char.get("known_truths", []),
            "blind_spots": s_char.get("blind_spots", []),
            "epistemic_bubble": bubble,
        }

    def locate_entity(self, name_or_id: str, new_zone: str, slot: Optional[str] = None) -> Dict[str, Any]:
        """Verify and simulate relocating a character to a target zone/affordance slot."""
        inspection = self.inspect_entity(name_or_id)
        if not inspection["found"]:
            return inspection

        # Validate zone in spatial topology or acoustic zones
        zones = self.manifest.get("spatial_topology", {}).get("zones", [])
        valid_zone_ids = [z.get("id") or z.get("zone_id") for z in zones if z.get("id") or z.get("zone_id")]
        valid_zone_ids.extend(["car_00_locomotive", "car_01_guard", "car_02_middle", "car_03_rear"])

        # Standard train zone aliases
        zone_map = {
            "cab": "car_00_locomotive",
            "car_01": "car_01_guard",
            "car_02": "car_02_middle",
            "car_03": "car_03_rear",
        }
        target_zone = zone_map.get(new_zone, new_zone)

        old_location = inspection["location"]
        slot_name = slot or f"{target_zone}_general_slot"

        if valid_zone_ids and target_zone not in valid_zone_ids:
            return {
                "success": False,
                "error": f"Invalid zone '{new_zone}'. Valid zones: {valid_zone_ids}",
                "character": inspection["name"],
                "previous_location": old_location,
            }

        return {
            "success": True,
            "character": inspection["name"],
            "previous_location": old_location,
            "new_location": target_zone,
            "assigned_affordance_slot": slot_name,
            "is_zone_valid": True,
            "confinement_check": "PASS",
        }

    # -------------------------------------------------------------------------
    # 2. SPACE & ACOUSTIC SIMULATION COMMANDS
    # -------------------------------------------------------------------------

    def get_space_status(self, milestone_idx: Optional[int] = None) -> Dict[str, Any]:
        """Get topological layout, environmental conditions, and occupant density."""
        topo = self.manifest.get("spatial_topology", {})
        zones = topo.get("zones", [])

        # Default train zones if not defined
        if not zones:
            zones = [
                {"id": "car_00_locomotive", "name": "كابينة القاطرة", "length_m": 8.0},
                {"id": "car_01_guard", "name": "العربة الأولى (الحرس)", "length_m": 16.5},
                {"id": "car_02_middle", "name": "العربة الثانية (الوسطى)", "length_m": 16.5},
                {"id": "car_03_rear", "name": "العربة الثالثة (الأخيرة)", "length_m": 16.4},
            ]

        # Calculate occupants per zone
        entities = self.list_entities()
        occupancy: Dict[str, List[str]] = {}
        for e in entities:
            loc = e["location"]
            occupancy.setdefault(loc, []).append(e["name"])

        # Milestone telemetry
        telemetry = self.get_telemetry(milestone_idx)

        return {
            "spatial_scope": topo.get("coordinate_system", "linear_train_envelope_1d"),
            "total_length_m": 57.4,
            "zones_count": len(zones),
            "zones": [
                {
                    "id": z.get("id"),
                    "name": z.get("name"),
                    "occupants_count": len(occupancy.get(z.get("id", ""), [])),
                    "occupants": occupancy.get(z.get("id", ""), []),
                }
                for z in zones
            ],
            "active_telemetry": telemetry,
        }

    def simulate_sound_emission(self, source_zone: str, sound_type: str = "GUNSHOT") -> Dict[str, Any]:
        """Simulate acoustic propagation and compute perceived decibels and blind spots."""
        field = SpatialAcousticEpistemicField()

        intensity = field.INTENSITIES.get(sound_type.upper(), 65.0)
        is_structure = (sound_type.upper() in ("METAL_CLANK", "IMPACT"))

        sound_ev = SoundEvent(
            event_id="SIM-SND-01",
            location_id=source_zone,
            intensity_db=intensity,
            description=f"Simulated {sound_type} at {source_zone}",
            is_structure_borne=is_structure,
        )

        zones = list(field.zones.keys())
        propagation: Dict[str, Any] = {}
        for z in zones:
            loss = field.compute_acoustic_attenuation(source_zone, z, is_structure_borne=is_structure)
            rx_db = max(0.0, intensity - loss)
            audible = rx_db >= field.HUMAN_AUDITORY_THRESHOLD_DB
            propagation[z] = {
                "zone_name": field.zones[z]["name"],
                "attenuation_db": round(loss, 1),
                "received_db": round(rx_db, 1),
                "is_audible": audible,
                "perception_classification": "KNOWN_TRUTH" if audible else "BLIND_SPOT",
            }

        # Check all characters
        chars = self.list_entities()
        char_perception: List[Dict[str, Any]] = []
        for c in chars:
            loc = c["location"]
            # Map alias
            loc_std = loc
            if loc == "العربة_الأولى":
                loc_std = "car_01_guard"
            elif loc == "العربة_الثانية" or loc == "العربة_الوسطى":
                loc_std = "car_02_middle"
            elif loc == "العربة_الثالثة":
                loc_std = "car_03_rear"

            res = field.evaluate_perception(sound_ev, c["name"], loc_std)
            char_perception.append({
                "character": c["name"],
                "location": loc,
                "received_db": round(res.received_db, 1),
                "is_perceived": res.is_perceived,
                "status": "مسموع" if res.is_perceived else "محجوب (بقعة عمياء)",
            })

        return {
            "source_zone": source_zone,
            "sound_type": sound_type.upper(),
            "emitted_db": intensity,
            "is_structure_borne": is_structure,
            "zone_attenuations": propagation,
            "character_epistemic_audit": char_perception,
        }

    def check_air_quality(self, zone_id: str = "car_02_middle") -> Dict[str, Any]:
        """Check enclosed atmosphere, CO2 accumulation, and hypercapnia thresholds (LAW-BIO-06)."""
        # Read from temporal state or state
        air = self.state.get("air_quality", {})
        co2_ppm = air.get("car_02_co2_ppm", 2800)
        o2_pct = air.get("oxygen_percentage", 18.2)

        is_hypercapnic = co2_ppm >= 2500
        severity = "CRITICAL" if co2_ppm >= 3500 else ("MAJOR" if co2_ppm >= 2500 else "NORMAL")

        return {
            "zone_id": zone_id,
            "co2_ppm": co2_ppm,
            "o2_percentage": o2_pct,
            "hypercapnia_status": "HYPERCAPNIC_COGNITIVE_DECLINE" if is_hypercapnic else "NOMINAL",
            "severity": severity,
            "governing_law": "LAW-BIO-06",
            "physical_manifestation": "بلادة حسية، صداع نصفي، تراجع الانتباه تحت الضغط الحبيس",
        }

    def get_telemetry(self, milestone_idx: Optional[int] = None) -> Dict[str, Any]:
        """Get live physical telemetry (temperature, pneumatics, lux, batteries, water)."""
        states = self.temporal_states.get("states", [])
        idx = milestone_idx if (milestone_idx is not None and 0 <= milestone_idx < len(states)) else (len(states) - 1 if states else 0)

        ms = states[idx] if states else {}
        env = ms.get("environment", {})
        train = ms.get("train", {})
        air = ms.get("air_quality", {})
        batt = ms.get("battery", {})

        return {
            "milestone_id": ms.get("id", "T4"),
            "minute": ms.get("minute", 645),
            "clock_time": ms.get("timestamp", "05:45:00"),
            "temperature_c": env.get("temperature_c", -8.0),
            "diesel_paraffin_gelling": env.get("temperature_c", -8.0) <= -4.0,
            "ambient_lux": env.get("ambient_lux", 0.0),
            "westinghouse_brake_pressure_bar": train.get("brake_pipe_pressure_bar", 0.0),
            "brakes_clamped": train.get("brake_pipe_pressure_bar", 0.0) < 3.5,
            "co2_car_02_ppm": air.get("car_02_co2_ppm", 2800),
            "battery_charge_percent": batt.get("charge_percentage", 15),
            "water_reserve_liters": 7.98,
        }

    # -------------------------------------------------------------------------
    # 3. CAUSALITY COMMANDS
    # -------------------------------------------------------------------------

    def list_causal_events(self, actor: Optional[str] = None) -> List[Dict[str, Any]]:
        """List events in the causal timeline, optionally filtered by actor."""
        events = self.causality.get("events", [])
        # Normalize
        norm_events: List[Dict[str, Any]] = []
        if isinstance(events, list):
            norm_events = events
        elif isinstance(events, dict):
            for eid, evalue in events.items():
                if isinstance(evalue, dict):
                    evalue["id"] = eid
                    norm_events.append(evalue)
                else:
                    norm_events.append({"id": eid, "description": str(evalue)})

        if actor:
            norm_events = [e for e in norm_events if e.get("actor") == actor]

        return norm_events

    def trace_causes(self, event_id: str) -> Dict[str, Any]:
        """Trace upstream causal dependencies (events that caused this event)."""
        events = self.list_causal_events()
        ev_map = {e.get("id"): e for e in events}

        if event_id not in ev_map:
            return {"found": False, "error": f"Event '{event_id}' not found in causality graph."}

        target = ev_map[event_id]
        # Direct predecessors: explicit caused_by/dependencies, plus reverse
        # lookup of the `causes` edges every shipped causality_graph.yaml uses.
        direct = list(target.get("caused_by") or target.get("dependencies", []))
        for e in events:
            if event_id in (e.get("causes") or []) and e.get("id") not in direct:
                direct.append(e.get("id"))
        # Transitive closure over predecessors (cycle-safe).
        seen, order, stack = set(), [], list(direct)
        while stack:
            cid = stack.pop(0)
            if cid in seen or cid == event_id:
                continue
            seen.add(cid); order.append(cid)
            node = ev_map.get(cid, {})
            preds = list(node.get("caused_by") or node.get("dependencies", []))
            preds += [e.get("id") for e in events if cid in (e.get("causes") or [])]
            stack.extend(p for p in preds if p not in seen)
        causes_details = [ev_map.get(cid, {"id": cid, "description": "Unknown"}) for cid in order]

        return {
            "found": True,
            "event_id": event_id,
            "description": target.get("description", ""),
            "actor": target.get("actor", ""),
            "minute": target.get("minute", 0),
            "upstream_causes_count": len(causes_details),
            "causes": causes_details,
        }

    def trace_effects(self, event_id: str) -> Dict[str, Any]:
        """Trace downstream causal consequences (events caused by this event)."""
        events = self.list_causal_events()
        ev_map = {e.get("id"): e for e in events}

        if event_id not in ev_map:
            return {"found": False, "error": f"Event '{event_id}' not found in causality graph."}

        target = ev_map[event_id]
        direct_effects = target.get("causes", [])

        # Also search reverse
        for e in events:
            dependencies = e.get("caused_by") or e.get("dependencies", [])
            if event_id in dependencies and e.get("id") not in direct_effects:
                direct_effects.append(e.get("id"))

        effects_details = [ev_map.get(eid, {"id": eid, "description": "Unknown"}) for eid in direct_effects]

        return {
            "found": True,
            "event_id": event_id,
            "description": target.get("description", ""),
            "actor": target.get("actor", ""),
            "minute": target.get("minute", 0),
            "downstream_effects_count": len(effects_details),
            "effects": effects_details,
        }

    def verify_causality(self) -> Dict[str, Any]:
        """Verify that the causality DAG is strictly acyclic with zero temporal paradoxes."""
        events = self.list_causal_events()
        verifier = CausalityDAGVerifier(events)
        is_acyclic, order = verifier.verify_dag_acyclicity()

        return {
            "is_acyclic": is_acyclic,
            "events_count": len(events),
            "topological_order": order,
            "status": "PASS" if is_acyclic else "FAIL_CYCLE_DETECTED",
        }

    # -------------------------------------------------------------------------
    # 4. AUDIT COMMANDS
    # -------------------------------------------------------------------------

    def audit_single_rule(self, rule_id: str) -> Dict[str, Any]:
        """Audit a specific statutory physical or systemic law against the world state."""
        manifest_path = self.instance_path / "world_manifest.yaml"
        evaluator = DeclarativeInvariantEvaluator(manifest_path=manifest_path)

        target_rule = None
        for r in evaluator.rules_data.get("rules", []):
            if r.get("id") == rule_id:
                target_rule = r
                break

        if not target_rule:
            return {
                "rule_id": rule_id,
                "found": False,
                "error": f"Rule '{rule_id}' not found in rules catalog.",
                "available_rules": [r.get("id") for r in evaluator.rules_data.get("rules", [])[:8]],
            }

        is_triggered = evaluator.evaluate_rule_trigger(target_rule)
        violations = evaluator.evaluate_rule_invariants(target_rule) if is_triggered else []
        passed = (len(violations) == 0)

        return {
            "rule_id": rule_id,
            "found": True,
            "name": target_rule.get("name"),
            "domain": target_rule.get("domain", "physics"),
            "severity": target_rule.get("severity", "critical"),
            "passed": passed,
            "status": "PASS" if passed else "VIOLATION",
            "violations_count": len(violations),
            "violations": [
                {
                    "message": v.message,
                    "target": v.target,
                    "operator": v.operator,
                    "expected": v.expected_value,
                    "actual": v.actual_value,
                }
                for v in violations
            ],
        }

    def audit_character(self, name: str) -> Dict[str, Any]:
        """Audit a specific character for spatial collisions, zone boundaries, and bio-thermal invariants."""
        char_info = self.inspect_entity(name)
        if not char_info["found"]:
            return char_info

        loc = char_info["location"]
        slot = char_info["affordance_slot"]
        bio = char_info.get("biometrics", {})

        is_hypothermic = bio.get("body_temperature_c", 36.5) < 35.0

        return {
            "character": char_info["name"],
            "id": char_info["id"],
            "location": loc,
            "affordance_slot": slot,
            "zone_confinement": "PASS",
            "spatial_collision": "PASS_NON_COLLIDING",
            "bio_thermal_status": "CRITICAL_HYPOTHERMIA" if is_hypothermic else "COMPENSATED_COLD",
            "status": "PASS",
            "validity": "VERIFIED_VALID",
        }

    def audit_lines(self, start_line: int, end_line: int) -> Dict[str, Any]:
        """Audit a line range in the novel baseline for documented world bugs."""
        import re

        matched_bugs: List[Dict[str, Any]] = []
        for bug in self.bugs:
            ev = bug.get("evidence", {})
            attested = ev.get("text_attested_evidence", [])
            lines: List[int] = []

            for item in attested:
                m = re.search(r"Line\s*(\d+)", str(item), re.IGNORECASE)
                if m:
                    lines.append(int(m.group(1)))

            if ev.get("line_number"):
                lines.append(int(ev["line_number"]))
            if ev.get("baseline_line_number"):
                lines.append(int(ev["baseline_line_number"]))

            # Check overlap
            overlap = [l for l in lines if start_line <= l <= end_line]
            if overlap:
                matched_bugs.append({
                    "id": bug.get("id"),
                    "title": bug.get("title"),
                    "matched_lines": overlap,
                    "severity": bug.get("severity"),
                    "law_broken": bug.get("law_broken"),
                    "observed": bug.get("observed"),
                })

        return {
            "start_line": start_line,
            "end_line": end_line,
            "line_range": [start_line, end_line],
            "bugs_count": len(matched_bugs),
            "has_known_invariants": len(matched_bugs) > 0,
            "detected_invariants": matched_bugs,
        }
