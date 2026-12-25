# ReserveWindowLab

**Know whether a requested reply fits before starting streaming.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) in your browser. Edit the supplied measured counts or rankings and compute results offline.

![Actual browser demo](assets/browser.png)

## Why

Budget explicit input token counts, protocol overhead, mandatory reasoning/reply reserve and safety margin under a declared context window and output cap. Compare alternative scenarios without using tokenizer guesses or live provider rates.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
reservewindowlab examples/clean.json
reservewindowlab examples/flagged.json --json
```

Or run without installing: `python reservewindowlab.py examples/clean.json`.

## Input contract

window, output_cap, overhead, margin, reasoning_reserve, reply_request are nonnegative integers (window/output_cap positive); input_parts list unique id/tokens. Output cap covers reasoning + reply. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from reservewindowlab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
window: 8192
input_with_margin: 4456
max_reply: 1792
requested_reply: 1200
window_shortfall: 0
output_cap_shortfall: 0
exit: 0
```
### Flagged fixture

```text
window: 8192
input_with_margin: 7056
max_reply: 624
requested_reply: 1900
window_shortfall: 1276
output_cap_shortfall: 364
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Assumes the declared context window counts input and generated tokens together. Provider-specific counting and hidden tokens must be handled by caller. No pricing or tokenization.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
