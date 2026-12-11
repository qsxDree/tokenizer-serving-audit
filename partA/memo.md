# Routing memo — Indic token volume

Replace the report's blanket 6× Hindi budget with measured input token counts for the deployed model and workload. The original toy result reproduces, but its two language files are only partially related. Its words and code points measure different amounts of content across languages.

| Tokenizer | English tokens | Hindi tokens (× English) | Kannada tokens (× English) | Tamil tokens (× English) |
|---|---:|---:|---:|---:|
| GPT-2 | 52,785 | 392,516 (7.44×) | 717,138 (13.59×) | 817,334 (15.48×) |
| MuRIL | 53,946 | 62,573 (1.16×) | 57,326 (1.06×) | 56,995 (1.06×) |
| Sarvam-1 | 61,337 | 69,760 (1.14×) | 75,378 (1.23×) | 70,925 (1.16×) |

These counts cover the same 2,009 translated sentence groups. The Indic-aware tokenizer comparison changes the volume substantially, including for a decoder model. Verify the current production tokenizer, then evaluate an Indic-capable, tokenizer-compatible generator as a routing candidate. Measure language quality, output length, end-to-end cost and latency on representative traffic before changing routing. The ratio estimates relative input volume. Serving costs also depend on generated tokens, batching, caching and model execution.

The biggest caveat is that translated Wikimedia sentences differ from conversational, romanized and code-mixed production requests. Monitor the **per-language input-token ratio to English on a fixed parallel probe set** passed through the deployed tokenizer and template on every release. Compare the results to a baseline using the same probes and template policy.
