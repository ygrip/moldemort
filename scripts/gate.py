#!/usr/bin/env python3
"""Evaluate a predeclared Moldemort numeric contract against an artifact-bound report."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def numeric(value):
    return type(value) in (int, float) and math.isfinite(value)


def evaluate(contract, report, artifact):
    if contract.get("schema_version") != 1 or report.get("schema_version") != 1:
        raise ValueError("unsupported schema version")
    if report.get("artifact_sha256") != digest(artifact):
        raise ValueError("measurement artifact SHA-256 mismatch")
    if report.get("contract_sha256") != digest(contract["_source_path"]):
        raise ValueError("measurement contract SHA-256 mismatch")
    metrics, gates = report.get("metrics"), contract.get("gates")
    if not isinstance(metrics, dict) or not isinstance(gates, list) or not gates:
        raise ValueError("metrics and nonempty gates required")
    results, seen = [], set()
    for gate in gates:
        name = gate.get("metric")
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("gate metric must be unique and nonempty")
        seen.add(name)
        limits = {k: gate[k] for k in ("min", "max") if k in gate}
        if not limits or not all(numeric(v) for v in limits.values()):
            raise ValueError(f"invalid bounds for {name}")
        if "min" in limits and "max" in limits and limits["min"] > limits["max"]:
            raise ValueError(f"inverted bounds for {name}")
        actual = metrics.get(name)
        if not numeric(actual):
            status = "missing_or_nonfinite"
        elif actual < limits.get("min", -math.inf) or actual > limits.get("max", math.inf):
            status = "fail"
        else:
            status = "pass"
        results.append({"metric": name, **limits, "actual": actual if numeric(actual) else None,
                        "status": status})
    passed = all(row["status"] == "pass" for row in results)
    return {"numeric_gates_passed": passed, "results": results,
            "visual_review_required": True, "artifact_sha256": report["artifact_sha256"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("contract", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("--artifact", required=True, type=Path)
    a = p.parse_args()
    try:
        contract = json.loads(a.contract.read_text())
        contract["_source_path"] = a.contract
        report = json.loads(a.report.read_text())
        result = evaluate(contract, report, a.artifact)
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0 if result["numeric_gates_passed"] else 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        print(f"moldemort gate: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
