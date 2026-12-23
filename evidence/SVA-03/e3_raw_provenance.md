# Provenance of the committed raw E3 float file (review R2, 2026-12-23)

File: `evidence/SVA-03/e3_float_chains.jsonl.gz`, 198 148 bytes,
sha256 `d2e63032c37e597ca49a3a7265e81f46593037e2f280766f1b3237ba1aa67902`.

- Produced by `experiments/sva03/run_e3.py` (contract section 9) on the exact tree
  `git archive be134b09142f919ae7c66f1657afadc8c56ca672`, as `E3/run-a/raw/float_chains.jsonl.gz`
  (written 2026-12-23 05:54:32 UTC) and `E3/run-b/raw/float_chains.jsonl.gz` (written 06:00:53 UTC),
  two sequential runs with nothing else running; commands in `commands.txt`.
- The two files are byte-identical (`cmp` exit 0); both sha256 values are recorded in
  `e3_runs_sha256.txt` since b074b51. The committed file is the run-a copy, unchanged.
- gzip header mtime is 0 and the JSON lines are written in the fixed order of `run_e3.all_families()`,
  so a rerun of the same code reproduces the same bytes.
- The code that wrote it (`src`, `tests`, `experiments/sva03/run_e3.py`) is byte-identical between
  be134b0 and this commit; review R2 adds files only.
- Kept in git through `evidence/SVA-03/.gitignore` (`!e3_float_chains.jsonl.gz`); the repository-wide
  `*.gz` rule is unchanged.

Check: `python3 -I -B experiments/sva03/verify_e3_raw.py` (also run by `tests/sva03/test_e3_raw.py`).
It refuses a missing file (exit 2), a hash that differs from either recorded run, a gzip header with a
non-zero mtime, any line that breaks the strict schema (exact key set, typed values, canonical float
literals, 1 920 lines in the fixed order), any float value that differs from a byte-for-byte
recomputation by the run_e3 float paths, and aggregated statistics that differ from
`e3_metrics.json["float_chains"]` (exit 1). Negative cases F00-F19 in `review-R2/`.

Not claimed: a float error bound or a speedup (contract T8, section 9). The float numbers stay
measurements only.
