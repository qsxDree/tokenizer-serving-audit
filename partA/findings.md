# Tokenizer audit findings

Run the Part A command in the README to regenerate `results/results.json`. In the controls below, each isolated experiment changes one factor from the v0 methodology on the same toy inputs.

| Behavior | Classification | Before → after and why |
|---|---|---|
| Literal-space splitting | Confirmed word-count defect | English 79 → 78 words, Hindi 62 → 61, with token totals fixed. V0 fertility increases 1.2652 → 1.2831 (+0.0179) and 7.4485 → 7.5985 (+0.1500). The repeated spaces insert empty fields into the old denominator. |
| Forced lowercasing | Preprocessing policy with a measured transfer risk | Preserving case gives English 99 → 96 tokens and 1.2652 → 1.2293 tok/word (−0.0359). Hindi remains at 459 tokens and 7.4485 tok/word. Use case-preserving text for the corrected run, consistent with a workload that preserves case. |
| Mean of sentence ratios | Estimator mismatch when used as a corpus-total rate | With all else fixed, switching to the ratio of totals changes English 1.2652 → 1.2532 (−0.0120) and Hindi 7.4485 → 7.4032 (−0.0452) tok/word. The per-line mean weights sentences equally. |
| Cross-language word and code-point denominators | Conceptual mismatch for comparable-content routing | On identical aligned GPT-2 rows, Kannada/English is 18.47× per word, 12.95× per code point and 13.59× by total tokens on matched sentences. The denominator changes despite fixed text and tokens. Hindi's 7.45× code-point ratio happens to be close to its 7.44× paired ratio in this corpus. |
| Special tokens disabled | Harmless for reported GPT-2 run and appropriate for HF content counts | V0's GPT-2 branch uses tiktoken and does not execute the HF flag. Turning wrappers on for the MuRIL probes changes 1 → 3 and 12 → 14 tokens. The same two wrapper IDs add 2.0 tok/word to the one-word input and 0.2 tok/word to the ten-word input. |
| Unused seed | Harmless | The only RNG reference is seeding it. Seeds 1 and 2 return identical v0 rates for both languages (delta 0). |

## Reconcile method and corpus changes

All stages use GPT-2. The toy files have shared topics and incomplete matches but cannot be fully paired, so their same-content multiplier is unavailable.

| Stage | English tokens | Hindi tokens | Hindi/English tok/word | Hindi/English tok/code point | Hindi/English on aligned text |
|---|---:|---:|---:|---:|---:|
| Toy, v0 | 99 | 459 | 5.887 | 6.998 | — |
| Toy, corrected | 96 | 459 | 6.114 | 7.386 | — |
| FLORES-200, corrected | 52,785 | 392,516 | 6.342 | 7.450 | 7.436 |

The first transition isolates corrected preprocessing, splitting and aggregation. The second holds the method fixed while changing the corpus. The isolated estimator result above provides the one-change comparison on the toy inputs.

## Aligned comparison

Each ratio uses 2,009 groups. Unknown counts were zero for Sarvam-1 and ranged from two to seven per language for MuRIL. GPT-2's tiktoken path has no unknown-token category. The paired median and p90 summarize individual sentence ratios, while the headline divides corpus token totals. Source-document clustering and domain shift limit extrapolation.

| Tokenizer | Language | Tokens | Tok/word | Tok/code point | Tok/sentence | Headline vs. English | Paired median / p90 |
|---|---|---:|---:|---:|---:|---:|---:|
| GPT-2 | English | 52,785 | 1.232 | 0.205 | 26.274 | 1.000 | 1.000 / 1.000 |
| GPT-2 | Hindi | 392,516 | 7.811 | 1.529 | 195.379 | 7.436 | 7.400 / 9.444 |
| GPT-2 | Kannada | 717,138 | 22.745 | 2.658 | 356.963 | 13.586 | 13.571 / 17.278 |
| GPT-2 | Tamil | 817,334 | 24.836 | 2.722 | 406.836 | 15.484 | 15.550 / 19.545 |
| MuRIL | English | 53,946 | 1.259 | 0.210 | 26.852 | 1.000 | 1.000 / 1.000 |
| MuRIL | Hindi | 62,573 | 1.245 | 0.244 | 31.146 | 1.160 | 1.150 / 1.412 |
| MuRIL | Kannada | 57,326 | 1.818 | 0.212 | 28.535 | 1.063 | 1.050 / 1.333 |
| MuRIL | Tamil | 56,995 | 1.732 | 0.190 | 28.370 | 1.057 | 1.050 / 1.318 |
| Sarvam-1 | English | 61,337 | 1.431 | 0.239 | 30.531 | 1.000 | 1.000 / 1.000 |
| Sarvam-1 | Hindi | 69,760 | 1.388 | 0.272 | 34.724 | 1.137 | 1.135 / 1.400 |
| Sarvam-1 | Kannada | 75,378 | 2.391 | 0.279 | 37.520 | 1.229 | 1.214 / 1.552 |
| Sarvam-1 | Tamil | 70,925 | 2.155 | 0.236 | 35.304 | 1.156 | 1.143 / 1.429 |

The gap changes with tokenizer on the same text. That contradicts the report's tokenizer-independent explanation. For routing, use the matched-content multiplier as the input-volume estimate and keep the absolute counts visible. Test output volume and model performance separately before forecasting cost.
