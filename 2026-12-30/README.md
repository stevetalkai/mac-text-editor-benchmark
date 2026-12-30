# Opening 1, 3 and 5 million CSV rows on a Mac

We develop **notePad++++**. On 30 December 2026 we tested automatic table preview in a local Mac build of version 2.0.4 (44). The files came from the [UC Davis airline data archive](https://www.stat.ucdavis.edu/~duncan/Data/rdatasciencecases/Airline/). We ran each size three times on one Apple M1 Mac with 16 GB of memory and macOS 27.3.

[All 9 runs](flight-runs.csv) · [817 memory readings](memory-samples.csv) · [Medians](flight-medians.csv) · [Method and caveats](methodology.txt) · [Sample details](samples.json)

| Data rows | File size | Text visible | Table ready | Jump to last row | Browsing | Median peak |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000,000 | 97.83 MB | 0.70 s | 1.29 s | 40 ms | 502 MB | 535 MB |
| 3,000,000 | 294.01 MB | 1.26 s | 2.83 s | 33 ms | 620 MB | 744 MB |
| 5,000,000 | 490.07 MB | 2.08 s | 4.84 s | 55 ms | 712 MB | 882 MB |

The app was running and the file had been read once before we started the timer. Both opening times start at the same request. “Table ready” means the first record was drawn and the full row count was correct. Each jump starts in the open table. Memory includes the app and its helpers. The largest file produced peaks of 897.98, 860.92 and 882.04 MB.

## Check the results without opening an editor

Use the files in this folder or extract `flight-csv-results.zip`. Run these commands in the folder containing `verify.py` with Python 3.8 or later. Both scripts use only the Python standard library.

```sh
python3 verify.py
```

The verifier checks file fingerprints, groups memory readings by file and run, checks each browsing and peak value, and recalculates the medians. For example, the three 5-million-row values of `table_ready_at_ms` were 4896, 4533 and 4838. Their middle value is 4838 ms, which rounds to 4.84 seconds.

## Recreate the exact CSVs

Keep about 1 GB free for the archive and the three output files, plus space for any copies you edit. Download the [2008 archive (114 MB)](https://www.stat.ucdavis.edu/~duncan/Data/rdatasciencecases/Airline/2008.csv.bz2) into this folder. You can also use the first command below to download it into a folder without an existing copy.

```sh
curl -fLO https://www.stat.ucdavis.edu/~duncan/Data/rdatasciencecases/Airline/2008.csv.bz2
python3 make_samples.py 2008.csv.bz2
python3 verify.py --samples samples
```

The generator checks the compressed source against the recorded SHA-256 fingerprint. It keeps the header and the first 1, 3 or 5 million data rows in the original order without reformatting the file. It checks every output before creating the new `samples` folder. It stops if that folder already exists. The source has 7,009,728 records and 29 columns.

The second check verifies the complete file fingerprints and compares the header and three records in each file with [the saved values](samples.json). To check existing copies using macOS tools, place [SHA256SUMS](SHA256SUMS), the compressed archive and the three CSVs together in one folder and run `shasum -a 256 -c SHA256SUMS`.

## Try the same task

1. Open a sample in the Mac app. Leave **First row as header** checked. Watch for the first row in the table and the expected record count. App startup and the first read from disk were outside our timer.
2. Go to the last record. In the three samples, look for MQ 4695 (MCI to RDU), WN 2900 (FLL to BWI) and OO 6567 (ORD to COS). Jump to the middle, then scroll down.
3. To check an edit, duplicate the 5-million-row CSV. Keep the original unchanged. In the last row of the duplicate, change column 29, `LateAircraftDelay`. Column 16, `DepDelay`, also contains 65 and should stay untouched. Try a value containing a comma and a double quote, then save the copy as `edited.csv` in this folder.

```sh
python3 verify.py --samples samples --edited edited.csv
```

This compares the first 490,072,960 bytes with the original, checks that one changed CSV field remains at the end and prints the decoded replacement for you to check. Our separate save check used simulated Pro access. In the test build, table viewing and editing the source text were free. Direct cell editing on these large files required Pro or an active trial.

The scripts reproduce the input files and check the published numbers. They do not launch or time the app. The test instrumentation and Mac build are not part of this download. A different build, machine, disk cache or CSV layout may give different times.

## 中文说明

本次只测了 notePad++++ 在 Mac 上打开真实航班 CSV 的表现。每份文件测三轮，取中间值。应用已启动，系统已读过文件一次。500 万行表格显示耗时 4.84 秒，浏览时占用 712 MB 内存，三轮峰值的中间值为 882 MB，最高一次读数为 898 MB。

- 在本目录运行 `python3 verify.py`，可以直接核对 9 轮记录、817 条内存采样和各项中位数。
- 下载上面的 `2008.csv.bz2`，运行 `python3 make_samples.py 2008.csv.bz2` 生成三份原始样本，再运行 `python3 verify.py --samples samples` 核对文件和关键行。
- 在 500 万行文件的副本中只修改最后一个单元格，按上文命令检查保存前后的差异。程序会核对前面所有字节，再输出最后一个字段供你确认。
