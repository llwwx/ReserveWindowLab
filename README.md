**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ReserveWindowLab/actions/workflows/ci.yml)

<img src="assets/banner.svg" alt="ReserveWindowLab · Make room for a full reply" width="100%">

**Budget input, reasoning and reply tokens against context and output limits, then preview which optional blocks to trim first.**

[Interactive demo](#interactive-demo) · [Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

A 4,096-token request is short by 640 tokens. Mark the oldest 800-token block as expendable. Dropping it leaves the system message and recent history intact.

From the checkout with Python 3.11 or later

```bash
python reservewindowlab.py examples/trimming.json --json
```

[Input](examples/trimming.json) → [Full report](examples/trimming.report.json) · `REVIEW` · exit `1`.

<img src="assets/concept.svg" alt="A 1,024-token reply is short by 640 tokens. Dropping the 800-token old block leaves 160 tokens free in the window." width="100%">

> Check both limits. Dropping input can relieve the context window, but the output cap still applies to reasoning and the reply.

<details>
<summary>Inspect the JSON example</summary>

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

</details>

## Reading the proposed trim

List removable `input_parts` IDs in `trim_order`, least important first. Unlisted parts stay protected. The plan skips zero-length blocks and stops when the window fits. Duplicate or unknown IDs are input errors. `details.trim_plan` shows the proposed `drop_ids`, freed tokens and any residual window shortfall.

The original request still returns REVIEW. `fits_after_trim` is a simulation. If reasoning plus reply already exceeds `output_cap`, no input removal can fix it, so the drop list stays empty. The tool never edits a message or counts tokens itself.

## Interactive demo

Open [demo/index.html](demo/index.html) locally. The **Trimming** example loads first.

Choose **Use maximum reply** to reduce the request from 1,024 tokens to 384 without removing any input. Reload **Trimming** to compare the alternative.

<img src="assets/browser.png" alt="Check the request against two independent token limits." width="100%">

## Why ReserveWindowLab?

- A prompt fills the window.
- Reasoning leaves too little reply space.
- The output cap binds before the context limit.

## How it works

Budget explicit input token counts, protocol overhead, mandatory reasoning/reply reserve and safety margin under a declared context window and output cap. Compare alternative scenarios without using tokenizer guesses or live provider rates.

## Quick start

You can also open [demo/index.html](demo/index.html), choose any of the three examples or edit the JSON, then select **Analyze**.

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

<img src="assets/demo.svg" alt="ReserveWindowLab terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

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

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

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
