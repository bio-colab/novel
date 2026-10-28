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

---

## 3. Autonomous Agent Recipes & Workflows

### Recipe 1: Verifying a New Chapter Draft
1. Identify the line range (e.g. lines 500–650).
2. Run `python -m world_engine.cli audit --lines 500 650 --json`.
3. Check for physical bug hits (e.g. breathing sounds in vacuum, impossible acoustic transmission, hypercapnia violations).
4. If acoustic events occur in the text, simulate them via `space emit-sound`.

### Recipe 2: Epistemic Consistency Check for Dialogue
1. Inspect the character dossier: `python -m world_engine.cli entity inspect "<NAME>" --json`.
2. Check `known_truths` vs `blind_spots`.
3. Verify character location and current zone: `python -m world_engine.cli audit --character "<NAME>" --json`.

### Recipe 3: Pre-flight Causal Verification
1. Check existing causes: `python -m world_engine.cli causal trace-causes <PREVIOUS_EVENT_ID> --json`.
2. Run `python -m world_engine.cli causal verify --json`.
3. Ensure `is_acyclic: true`.
