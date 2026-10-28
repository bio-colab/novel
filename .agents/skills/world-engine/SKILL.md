---
name: world-engine
license: MIT
description: >
  Granular, agent-native CLI and programmatic SDK for the Narrative World Operating System (Novel-OS).
  Use when inspecting narrative entities, auditing physical invariants and statutory laws,
  simulating acoustic attenuation and atmospheric telemetry across spatial topologies,
  tracing causality DAGs, or performing line-by-line deterministic fiction verification.
  Conforms to the CLI-Anything agent harness specification with machine-readable JSON contracts
  and strict non-destructive introspection.
---

# Narrative World OS — Agent Harness & Skill

The **World Engine** (`world-engine`) transforms literary narratives into deterministic, computable digital twins. Following the **CLI-Anything** specification, the CLI is decomposed into atomic, composable verbs that provide **high controllability** and **pinpoint accuracy** for autonomous coding agents and narrative engineers.

---

## 1. Core Principles (CLI-Anything Paradigm)

1. **Introspection before Mutation:** Agents must query entity states, physical boundaries, and epistemic horizons (`entity inspect`, `space telemetry`, `causal trace-causes`) before suggesting or validating narrative changes.
2. **Machine-Readable JSON Contracts:** Every subcommand accepts `--json`. When `--json` is supplied, stdout contains valid JSON and nothing else; logs/errors go to stderr or structured JSON error blocks.
3. **Atomic Decomposition:** Rather than running an all-or-nothing audit, agents invoke granular subcommands to inspect individual rules, characters, or line spans.
4. **Deterministic Physical Truth:** Spatial acoustics, air composition, and thermodynamics are grounded in statutory equations, never LLM hallucinations.

---

## 2. Command Reference

### A. Granular Entity & Character State (`entity`)

```bash
# List all entities (filter by tier: primary, secondary, tertiary)
python -m world_engine.cli entity list [--tier primary] [--json]

# Inspect a specific entity's profile, location, epistemic truths, and blind spots
python -m world_engine.cli entity inspect <CHARACTER_NAME_OR_ID> [--json]

# Relocate character to a target spatial zone and affordance slot
python -m world_engine.cli entity locate <CHARACTER_NAME> --zone <ZONE_ID> [--slot <SLOT_ID>] [--json]
```

**JSON Output Example (`entity inspect "أبو علي"`):**
```json
{
  "found": true,
  "name": "أبو علي",
  "id": "char_abu_ali",
  "tier": "primary",
  "status": "ACTIVE",
  "role": "العنبرجي الأقدم / حارس المفاتيح",
  "location": "car_01_guard",
  "affordance_slot": "guard_bunk_lower",
  "behavioral_tic": "فرك المفتاح النحاسي في سبابته اليمنى",
  "known_truths": ["توقف المحرك عن الضخ", "نفاد ماء الخزان الأول"],
  "blind_spots": ["تمرد المساجين في العربة 3", "تجمد وقود الديزل في العازل الخارجي"]
}
```

---

### B. Spatial Topology, Acoustics & Telemetry (`space`)

```bash
# Query topological status of all zones and their current occupants
python -m world_engine.cli space status [--milestone <IDX>] [--json]

# Simulate acoustic wave propagation and decibel attenuation across sealed carriages
python -m world_engine.cli space emit-sound --source <ZONE_ID> --type <GUNSHOT|WHISPER|SCREAM|METAL_GROAN> [--json]

# Check atmospheric conditions, CO2 ppm, O2 percentage, and hypercapnia risk
python -m world_engine.cli space check-air --zone <ZONE_ID> [--json]

# Query physical environmental telemetry (temperature, Westinghouse brakes, lux)
python -m world_engine.cli space telemetry [--milestone <IDX>] [--json]
```

**JSON Output Example (`space emit-sound --source car_01_guard --type GUNSHOT`):**
```json
{
  "source_zone": "car_01_guard",
  "sound_type": "GUNSHOT",
  "emitted_db": 140.0,
  "zone_attenuations": {
    "car_01_guard": {
      "zone_name": "عربة الحراسة الأمامية (01)",
      "received_db": 140.0,
      "audible": true,
      "perception_classification": "DEAFENING"
    },
    "car_02_middle": {
      "zone_name": "عربة الزنازين الوسطى (02)",
      "received_db": 98.0,
      "audible": true,
      "perception_classification": "CLEARLY_AUDIBLE"
    },
    "car_03_rear": {
      "zone_name": "عربة المؤونة الخلفية (03)",
      "received_db": 56.0,
      "audible": true,
      "perception_classification": "FAINT_RUMBLE"
    }
  }
}
```

---

### C. Causality DAG & Temporal Reasoning (`causal`)

```bash
# List timeline events in causal sequence (optionally filtered by actor)
python -m world_engine.cli causal list [--actor <CHARACTER_NAME>] [--json]

# Trace upstream causes that an event directly or indirectly depends on
python -m world_engine.cli causal trace-causes <EVENT_ID> [--json]

# Trace downstream causal ripple effects triggered by an event
python -m world_engine.cli causal trace-effects <EVENT_ID> [--json]

# Formally verify acyclicity and temporal consistency of the causality DAG
python -m world_engine.cli causal verify [--json]
```

**JSON Output Example (`causal trace-causes EVT-004`):**
```json
{
  "found": true,
  "event_id": "EVT-004",
  "event_description": "محاولة تشغيل المولد الاحتياطي اليدوي",
  "upstream_causes_count": 2,
  "causes": [
    {
      "id": "EVT-001",
      "minute": 15,
      "actor": "المحرك",
      "description": "انقطاع تيار الديزل وتجمد البخاخات"
    },
    {
      "id": "EVT-002",
      "minute": 30,
      "actor": "أبو علي",
      "description": "إعلان حالة الطوارئ وفصل الإنارة الرئيسية"
    }
  ]
}
```

---

### D. Pinpoint & Granular Auditing (`audit`)

```bash
# Audit a single physical statutory rule by ID
python -m world_engine.cli audit --rule <RULE_ID> [--json]

# Audit epistemic and behavioral invariants for a specific character
python -m world_engine.cli audit --character <CHARACTER_NAME> [--json]

# Audit narrative lines against cataloged physical bugs and invariants
python -m world_engine.cli audit --lines <START_LINE> <END_LINE> [--json]

# Comprehensive holistic audit across all 30 world subsystems
python -m world_engine.cli audit [--manifest <PATH>] [--json]
```

**JSON Output Example (`audit --rule LAW-THERMO-01`):**
```json
{
  "rule_id": "LAW-THERMO-01",
  "found": true,
  "name": "انكماش الصاج 1.8 ملم وطقطقة الغسق",
  "domain": "thermodynamics",
  "severity": "VIOLATION",
  "passed": true,
  "status": "PASS",
  "violations_count": 0,
  "violations": []
}
```

---

## 3. Autonomous Agent Recipes & Workflows

### Recipe 1: Verifying a New Chapter Draft
When the user submits a draft or modified chapter lines:
1. Identify the line range (e.g. lines 500–650).
2. Run `python -m world_engine.cli audit --lines 500 650 --json`.
3. Check for physical bug hits (e.g. breathing sounds in vacuum, impossible acoustic transmission, hypercapnia violations).
4. If acoustic events occur in the text (e.g. a character hearing a sound from another carriage), run:
   `python -m world_engine.cli space emit-sound --source <ZONE> --type <TYPE> --json`
   to verify whether the sound realistically penetrates the acoustic seals.

### Recipe 2: Epistemic Consistency Check for Dialogue
When evaluating whether a character can reveal or act on a piece of plot information:
1. Inspect the character dossier: `python -m world_engine.cli entity inspect "<NAME>" --json`.
2. Verify `known_truths` vs `blind_spots`.
3. Verify character location and current zone: `python -m world_engine.cli audit --character "<NAME>" --json`.
4. If the character speaks of an event in their `blind_spots`, flag a narrative hallucination/leak!

### Recipe 3: Pre-flight Causal Verification
Before adding a milestone or plot branch:
1. Check existing causes: `python -m world_engine.cli causal trace-causes <PREVIOUS_EVENT_ID> --json`.
2. Run `python -m world_engine.cli causal verify --json`.
3. Ensure the graph is strictly acyclic (`is_acyclic: true`).

---

## 4. Programmatic Python SDK Integration

Agents can also directly import and instantiate `GranularEngine`:

```python
from world_engine import GranularEngine

engine = GranularEngine()

# Entity queries
chars = engine.list_entities(tier="primary")
char_dossier = engine.inspect_entity("أبو علي")

# Spatial acoustics
acoustic_report = engine.simulate_sound_emission(source_zone="car_01_guard", sound_type="GUNSHOT")

# Causality DAG
causes = engine.trace_causes("EVT-004")
dag_status = engine.verify_causality()

# Targeted Auditing
rule_audit = engine.audit_single_rule("LAW-THERMO-01")
line_audit = engine.audit_lines(500, 600)
```
