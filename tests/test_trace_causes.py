#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""trace_causes must reverse `causes` edges (the only edge field shipped YAML uses)."""
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from world_engine import GranularEngine

def test_trace_causes_reverses_causes_edges():
    engine = GranularEngine()
    events = engine.list_causal_events()
    # Find an event that other events declare they cause.
    target = next(e["id"] for e in events
                  if any(e["id"] in (o.get("causes") or []) for o in events))
    expected_direct = {o["id"] for o in events if target in (o.get("causes") or [])}
    result = engine.trace_causes(target)
    assert result["found"] is True
    got = {c["id"] for c in result["causes"]}
    assert expected_direct <= got, f"missing direct causes {expected_direct - got}"
    assert result["upstream_causes_count"] == len(result["causes"]) >= len(expected_direct)

def test_trace_causes_unknown_event():
    engine = GranularEngine()
    assert engine.trace_causes("EVT-DOES-NOT-EXIST")["found"] is False
