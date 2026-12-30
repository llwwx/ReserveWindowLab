[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ReserveWindowLab/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="ReserveWindowLab · 给完整回复留够空间" width="100%">

**对照上下文和输出上限核算输入、推理与回复词元，预览按指定顺序移除哪些可选输入块。**

[交互演示](#交互演示) · [快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

总窗口为 4,096 个词元，还差 640 个。最旧片段占 800 个，试算只移除它就能保留系统消息和近期历史。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python reservewindowlab.py examples/trimming.json --json
```

[输入](examples/trimming.json) → [完整报告](examples/trimming.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="预留 1,024 个回复词元时还差 640 个。移除 800 个词元的 old 块，窗口还剩 160 个词元。" width="100%">

> 两个限制都要核对。删减输入能释放上下文空间，推理和回复仍须符合输出上限。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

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

## 怎样判断裁剪是否可行

在 `trim_order` 中按重要性从低到高列出可移除的 `input_parts` 编号。未列出的片段保留。试算跳过零长度片段，窗口足够即停止。重复或未知编号会触发输入错误。`details.trim_plan` 中的 `drop_ids` 列出建议移除的片段，同时给出释放量和剩余窗口缺口。

原请求仍返回 REVIEW，`fits_after_trim` 仅表示试算结果。若推理预留与回复之和已超出 `output_cap`，删输入也无效，因此建议移除列表为空。工具不会修改消息，也不负责分词计数。

## 交互演示

在本地打开 [demo/index.html](demo/index.html)，点击右上角的 **简体中文**。页面默认载入 **删减预览** 样例。

点击 **采用最大回复量**，回复请求就会从 1,024 降到 384 个词元，原输入全部保留。再次选择 **删减预览** 即可对照原方案。

<img src="assets/browser.png" alt="分别核对上下文和输出两项词元限制。" width="100%">

## 为什么用 ReserveWindowLab

- 提示词占满窗口。
- 推理预留挤占答复空间。
- 输出上限先于上下文限制生效。

## 工作原理

上下文窗口同时容纳输入和生成词元。先从窗口中扣除各段输入、协议开销与安全余量，再取剩余空间和输出上限的较小值。扣除推理预留后，得到可供回复使用的词元数。

## 快速开始

也可以打开 [demo/index.html](demo/index.html)，切换到中文后任选三组样例之一，或编辑 JSON 并点击 **重新分析**。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python reservewindowlab.py examples/clean.json
python -m pip install .
reservewindowlab examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
reservewindowlab examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="ReserveWindowLab 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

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

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
reservewindowlab examples/clean.json --json > report.json
```

## 输入与输出

`window` 与 `output_cap` 为正整数。`overhead`、`margin`、`reasoning_reserve` 与 `reply_request` 为非负整数。`input_parts` 的每项需要唯一的 `id` 和非负整数 `tokens`。推理预留和回复请求合计不得超过 `output_cap`。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `window` | `8192` | `8192` |
| `output_cap` | `2048` | `2048` |
| `overhead` | `128` | `128` |
| `margin` | `128` | `128` |
| `reasoning_reserve` | `256` | `512` |
| `reply_request` | `1200` | `1900` |
| `input_parts` | 数组 (2) | 数组 (2) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `window` | `8192` | `8192` |
| `input_with_margin` | `4456` | `7056` |
| `max_reply` | `1792` | `624` |
| `requested_reply` | `1200` | `1900` |
| `window_shortfall` | `0` | `1276` |
| `output_cap_shortfall` | `0` | `364` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
reservewindowlab [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

词元数由调用方提供。具体服务的计数差异与隐藏开销需单独计入。工具不负责分词或计价。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
