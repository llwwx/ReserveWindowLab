"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ReserveWindowLab"
TAGLINE = "Know whether a requested reply fits before starting streaming."


def analyze(data, base_dir):
    limit = 10**9
    w = integer(data["window"], 1, limit)
    cap = integer(data["output_cap"], 1, limit)
    overhead = integer(data["overhead"], 0, limit)
    margin = integer(data["margin"], 0, limit)
    reason = integer(data["reasoning_reserve"], 0, limit)
    reply = integer(data["reply_request"], 0, limit)
    seen = set()
    parts = []
    for x in rows(data, "input_parts"):
        i = x["id"]
        n = integer(x["tokens"], 0, limit)
        if not isinstance(i, str) or not i or i in seen:
            raise ValueError("invalid part")
        seen.add(i)
        parts.append({"id": i, "tokens": n})
    consumed = sum(x["tokens"] for x in parts) + overhead + margin
    remaining = w - consumed
    available = min(cap, max(0, remaining))
    max_reply = max(0, available - reason)
    window_short = max(0, consumed + reason + reply - w)
    cap_short = max(0, reason + reply - cap)
    ok = window_short == 0 and cap_short == 0
    return report(
        ok,
        {
            "window": w,
            "input_with_margin": consumed,
            "max_reply": max_reply,
            "requested_reply": reply,
            "window_shortfall": window_short,
            "output_cap_shortfall": cap_short,
        },
        {
            "parts": parts,
            "overhead": overhead,
            "margin": margin,
            "reasoning_reserve": reason,
            "available_generation": available,
            "output_cap": cap,
        },
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
