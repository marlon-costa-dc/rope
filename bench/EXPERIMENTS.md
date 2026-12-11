# Experiments

One entry per measured lever: the command, the host load, the medians and
the verdict (kept or reverted). Baselines are the first entry of each
version line; a lever is kept only when its median beats the baseline by at
least two MADs.

## 1.15.2+dc.12 baseline (stdlib corpus)

Measured 2026-12-11 with the editable `.venv`, two interleaved rounds against
the pre-merge dc.11 baseline in `~/flext/.venv`; host load average ~20, raw
runs in `~/rope-bench/runs-20261211/`. Median seconds:

| scenario | dc.12 | dc.11 |
|---|---|---|
| rescan | 0.018 | 0.020 |
| parse120 | 0.516 | 0.441 |
| analyze40 | 10.493 | 8.841 |
| occurrences40 | 3.573 | 3.328 |
| rename_email | 0.214 | 0.223 |
| rename_all | 14.125 | 14.068 |
| findit_all | 12.719 | 14.404 |
| assist25 | 0.183 | 0.199 |
| autoimport48 | 0.803 | 0.728 |

Every ratio is inside the per-run spread observed under the shared host load
(up to 3.5x on parse120), so this line carries no regression signal; it is
the noise floor every later lever is measured against.

## How to run

```sh
python bench/corpus.py <source-tree> bench/corpus/stdlib
python bench/bench_rope.py --corpus stdlib --repeats 2
ROUNDS=3 bench/autoresearch.sh   # FLEXT corpus, load-gated
```
