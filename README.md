<div align="center">

<img src="assets/banner.svg" alt="ReserveWindowLab · Know whether a requested reply fits before starting streaming." width="100%">

**Find which context blocks could be dropped to fit a requested reply.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ReserveWindowLab/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

**One-minute check** · Python 3.11+ · Run from the checkout · Standard library only

A 4,096-token request is short by 640 tokens. Mark the oldest 800-token block as expendable. Dropping it leaves the system message and recent history intact.

```bash
python reservewindowlab.py examples/trimming.json --json
```

[Input](examples/trimming.json) → [Full report](examples/trimming.report.json) · `REVIEW` · exit `1`.

Reported `summary`

```json
{
  "window": 4096,
  "input_with_margin": 3456,
  "max_reply": 384,
  "requested_reply": 1024,
  "window_shortfall": 640,
  "output_cap_shortfall": 0,
  "fits_after_trim": true
}
```

## Reading the proposed trim

List removable `input_parts` IDs in `trim_order`, least important first. Unlisted parts stay protected. The plan skips zero-length blocks and stops when the window fits. Duplicate or unknown IDs are input errors. `details.trim_plan` shows the proposed `drop_ids`, freed tokens and any residual window shortfall.

The original request still returns REVIEW. `fits_after_trim` is a simulation. If reasoning plus reply already exceeds `output_cap`, no input removal can fix it, so the drop list stays empty. The tool never edits a message or counts tokens itself.

Open the [interactive demo](demo/index.html) locally and select **Trimming** to edit and rerun this case.

## Why ReserveWindowLab?

- A prompt fills the window.
- Reasoning leaves too little reply space.
- The output cap binds before the context limit.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · window_shortfall" width="100%">

## Quick start

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python reservewindowlab.py examples/clean.json
python -m pip install .
reservewindowlab examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
reservewindowlab examples/flagged.json
```

<img src="assets/demo.svg" alt="ReserveWindowLab terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

Budget explicit input token counts, protocol overhead, mandatory reasoning/reply reserve and safety margin under a declared context window and output cap. Compare alternative scenarios without using tokenizer guesses or live provider rates.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from reservewindowlab import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["reply_request"] = 2048
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "window": 8192,
  "input_with_margin": 4456,
  "max_reply": 1792,
  "requested_reply": 2048,
  "window_shortfall": 0,
  "output_cap_shortfall": 256
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
reservewindowlab examples/clean.json --json > report.json
```

## Input and output

window, output_cap, overhead, margin, reasoning_reserve, reply_request are nonnegative integers (window/output_cap positive); input_parts list unique id/tokens. Output cap covers reasoning + reply.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `window` | `8192` | `8192` |
| `output_cap` | `2048` | `2048` |
| `overhead` | `128` | `128` |
| `margin` | `128` | `128` |
| `reasoning_reserve` | `256` | `512` |
| `reply_request` | `1200` | `1900` |
| `input_parts` | array (2) | array (2) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `window` | `8192` | `8192` |
| `input_with_margin` | `4456` | `7056` |
| `max_reply` | `1792` | `624` |
| `requested_reply` | `1200` | `1900` |
| `window_shortfall` | `0` | `1276` |
| `output_cap_shortfall` | `0` | `364` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
reservewindowlab [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Assumes the declared context window counts input and generated tokens together. Provider-specific counting and hidden tokens must be handled by caller. No pricing or tokenization.

## Development

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
