# Audit notebook

## Phase 1 — Original tokenizer baseline

**Hypothesis.** Running the unchanged GPT-2 script on the two supplied text files should reproduce the original report's printed metrics. Compare the output against English 1.27 / 0.226 and Hindi 7.45 / 1.579, then preserve the observed run as the experimental control.

**17:25 IST, 2026-12-11.** The command below exited with `ModuleNotFoundError: No module named 'tiktoken'`. The existing virtual environment listed only pip. Install dependencies and retry unchanged.

```sh
.venv/bin/python fertility.py --tokenizer gpt2 --corpus eng=corpus_sample/eng_sample.txt --corpus hin=corpus_sample/hin_sample.txt
```

**Baseline retry.** Installed the tokenizer packages in the existing virtual environment after the sandboxed package download failed DNS resolution. With tiktoken 0.14.0 and a writable tokenizer cache, the same command printed English 1.27 / 0.226 and Hindi 7.45 / 1.579, and the 5.89× fertility headline. These match the published values. Preserve the original script as the baseline.

**Corpus choice.** FLORES+ lists the files but gates access. Use Meta's publicly downloadable FLORES-200 release instead. Its archive SHA-256 is `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`. Expect 997 dev and 1,012 devtest rows for each language. Check positional IDs and drop any incomplete translation group together.

## Phase 2 — Isolated checks and paired analysis

**Hypotheses.** Repeated spaces inflate word counts. Lowercasing changes some input tokens, with unknown aggregate direction. Changing the weighting may move the ratios without changing any tokens. HF wrappers add overhead to content counts. The unused seed has no effect. Use the same English–Hindi inputs for v0 and the corrected toy run, then hold the corrected method fixed on aligned FLORES-200.

**Environment dead end.** The first Part A command failed importing NumPy because the Nix shell did not expose `libstdc++.so.6` to the pip wheel. Retry with the existing GCC runtime library on the dynamic loader path.

**Outcome.** The loader-path fix allowed the full run and retained 2,009 four-language groups. The audit harness matched both v0 rates within 1e-12 before testing changes. The double-space check reduced the word count 79 → 78 in English and 62 → 61 in Hindi with token counts fixed. Lowercasing turned 96 English tokens into 99, while Hindi stayed at 459. Using a ratio of totals changed the estimates in both languages. The MuRIL wrapper probe added two tokens to each input. Varying the seed left both v0 outputs identical. The complete before/after data is in `partA/results/results.json`.

**Pairing spot checks.** `paste corpus_sample/eng_sample.txt corpus_sample/hin_sample.txt` showed approximate topic matches English 4 → Hindi 7, 5 → 6, and 8 → 4. English 3 → Hindi 3 retains the book purchase but drops the location. English 7 → Hindi 10 changes a request into a statement. English lines 1, 2, 6, 9 and 10 have no translation counterpart in the supplied Hindi rows. The files cannot be recovered by a single shift or permutation. In the aligned release, `dev:1` and `dev:2` are from the same news source and address the same topics across languages. The Tamil `dev:1` row appears to end mid-sentence, which shows that source alignment does not guarantee perfect translations. Retain the pinned release as supplied and report this caveat.

**Correction.** Treat the original metrics as descriptive segmentation rates. Within aligned GPT-2 data, the Hindi-to-English tok/word ratio is 6.34, the code-point ratio is 7.45 and the matched-content ratio is 7.44. The near agreement of the last two for Hindi is itself a useful dead end. Kannada's 18.47× per-word ratio versus 13.59× per-aligned-sentence ratio illustrates the dependence on the measurement unit. Holding the rows fixed, the Hindi paired ratio moves from 7.44 for GPT-2 to 1.16 for MuRIL and 1.14 for Sarvam-1.

## Phase 3 — Serving reconciliation

**Hypothesis.** The reported throughput represents submitted prompt and generated output tokens together. Peak KV pressure and preemptions explain the knee. Commands: `python3 partB/reconcile.py` and `python3 partB/reconcile.py --kv-bytes 1 --batch 48`.

**Outcome.** All 13 rows match the combined rate within the displayed precision. Batch-24 long-context throughput changes from 1,607.4 combined tok/s to 200.92 output tok/s directly and 200.93 by conversion. Batch 48 reaches 162.31 output tok/s. Observed preemptions at batches 24, 32 and 48 are 0, 7 and 23. The two budget calculations yield 25 and 51 full-length sequences. The p95 consistency check flagged 12 of 13 rows. Use the supplied wall-clock field for the prescribed goodput calculation and avoid claiming a reconciled SLA from p95. FP8 and replay are predictions for a future run.

## Phase 4 — Product memo and rerun

The prompting recommendation uses a planned native review, so preference scores and local throughput remain unmeasured. The base case sizes the week-one pilot and held-out review separately. Reran the audit with pinned tokenizers, the checksummed archive and `sh run_all.sh` as documented in the README.

**Setup rerun correction.** The first fetch helper attempted a repository listing even with a pinned revision and a warm offline cache. Switched to explicit public tokenizer filenames and pinned per-file fetches, then tested from an empty tokenizer destination using the existing download cache.

## Phase 5 — Submission rehearsal

Package only the named submission files and starter inputs. Rehearse the original GPT-2 run and the FP8 counterfactuals from a fresh extraction, and compare the regenerated evidence byte-for-byte against the retained results.
