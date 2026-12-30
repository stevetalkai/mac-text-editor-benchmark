# Mac text editor benchmark

## 30 December 2026 · Opening large CSV files in notePad++++ on Mac

We opened 1, 3 and 5 million flight records from the UC Davis archive. The [CSV test notes](2026-12-30/) show the setup, caveats and steps to recreate the files. The app was already running, and we read each file once before timing.

[See the nine runs](2026-12-30/flight-runs.csv) · [Inspect 817 memory readings](2026-12-30/memory-samples.csv) · [Download the results and scripts](2026-12-30/flight-csv-results.zip?raw=true)

## 29 December 2026 · Six Mac text editors

We develop **notePad++++**. On 29 December 2026 we tested six editors on one Apple M1 Mac mini with 16 GB of memory and macOS 27.3. These are our measurements, including the individual runs and the files needed to repeat the tasks.

[View 36 large-file runs](2026-12-29/logs.csv) · [View 30 daily sessions](2026-12-29/daily.csv) · [Compare medians and ranges](2026-12-29/medians.csv) · [Read the methodology](2026-12-29/methodology.txt)

## How long does it take to open a 1 GB log?

We opened a local log containing 10 million short lines. The editor was already running and the file had been read into the system cache. We took the median of three runs per editor.

| Editor | First text (s) | Typed x visible (s) | Find last record (s) | Save (s) | Peak (MB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| BBEdit | 1.57 | 2.07 | 1.52 | 2.21 | 3,729 |
| notePad++++ | 0.21 | 2.45 | 1.48 | 2.99 | 1,157 |
| VS Code | 3.68 | 4.59 | 0.88 | 6.80 | 2,280 |
| TextEdit | 4.98 | 7.68 | 18.71 | 13.31 | 4,139 |
| Sublime Text | 14.64 | 15.63 | 1.25 | 3.03 | 2,149 |
| CotEditor | 9.79 | 15.82 | 8.60 | 4.14 | 8,515 |

**First text** includes previews. Both opening times start at the same open request. The second ends when the character we typed appeared. Search and save were timed separately. Peak memory includes identifiable helper processes. Screenshots usually came 0.06 to 0.15 seconds apart, so small differences are hard to interpret.

**Which notePad++++ build did we test?** All 11 runs used revision `5d2e81d7`, which includes the optimizations intended for **2.0.4 (44)**. We ran these tests before updating the version number. The CSV files preserve the label shown at the time, `2.0.3 (43)`. The Mac App Store release with that label predates these changes.

Daily launch times include the free-edition prompt. Other versions, the exact timing rules and exceptions are in the [measurement notes](2026-12-29/methodology.txt).

## Get the files

- [Download all 66 runs and the methodology](2026-12-29/editor-test-results.zip?raw=true) (8 KB).
- [Download the test files and expected output](2026-12-29/editor-test-files.zip?raw=true) (7.2 MB). The archive includes six notes, a multilingual sample, synthetic 10 MB and 100 MB logs, and a [generator for the 1 GB log](2026-12-29/make-1gb-log.awk).
- [Check the two download fingerprints](2026-12-29/SHA256SUMS.txt). The archives match the copies prepared for the website.

To reproduce the large-file input, extract the test files and run the following commands in the extracted folder on macOS. Allow enough space for the file, a working copy and a save. Keep the original intact.

```sh
mkdir benchmark-log && LC_ALL=C awk -f optional/make-1gb-log.awk > benchmark-log/checkout-1gb.log
shasum -a 256 -c SHA256-1GB.txt
```

The generated file is exactly 1,000,000,000 bytes. Search from the top for `END-1GB-OK` to find record 10,000,000. The sample archive’s `README.txt` explains how to check saved files byte for byte.

## Check the results

For example, filter [logs.csv](2026-12-29/logs.csv) to BBEdit and `file_bytes = 1000000000`. The three `open_to_x_s` values were 3.6100, 2.0660 and 1.5722. The middle value after sorting is 2.0660 seconds, displayed as 2.07 above.

With a local copy of this repository and Python 3, run the [verification script](2026-12-29/verify.py) from the repository root.

```sh
python3 2026-12-29/verify.py
```

It checks both downloads, compares the CSV files with the archived copies, verifies the supplied samples and recalculates the median, minimum and maximum for all 102 measurements. It runs offline and does not launch any editor.

## 中文说明

本次测试由 notePad++++ 开发团队完成。可以直接查看 [36 轮大文件测试](2026-12-29/logs.csv)、[30 轮日常测试](2026-12-29/daily.csv)和[各项中位数及范围](2026-12-29/medians.csv)。[测试说明](2026-12-29/methodology.txt)末尾附有中文解读。

notePad++++ 的 11 轮测试全部使用代码版本 `5d2e81d7`，包含为 **2.0.4（44）** 准备的优化。测试时尚未更新版本号，数据表保留了当时显示的 `2.0.3（43）`。商店里的 2.0.3 发布更早，尚未包含这些优化。

首屏时间包含预览。首屏和输入耗时都从发出打开指令算起，两者不用相加。测试样本中的日志均为模拟数据，1 GB 日志按上方命令在本机生成。
