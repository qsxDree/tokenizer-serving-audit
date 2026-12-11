# Tokenizer and Serving Audit

This submission audits a report that used tokenizer and throughput measurements to recommend how to route requests in Indian languages and size GPU capacity. It also proposes a way to make the assistant's replies sound more conversational.

## Part A — Tokenizer audit

The audit reproduces the original GPT-2 results, isolates the effects of word splitting and other measurement choices, and compares three tokenizers on 2,009 aligned English, Hindi, Kannada, and Tamil sentence groups. On that corpus, the Hindi-to-English input token ratio is **7.44× with GPT-2** and **1.14× with Sarvam-1**. The routing memo uses these ratios to estimate input token volume and calls for separate measurements of quality, latency, and cost. [Tokenizer findings](partA/findings.md) · [Routing memo](partA/memo.md)

## Part B — Serving capacity

The model specification gives an estimated FP16 KV-cache capacity of **25 concurrent 4,096-token sequences**. The benchmark's throughput counter includes prompt and output tokens. For the long-context runs, output goodput falls from **200.92 tokens/s at batch 24** to **162.31 tokens/s at batch 48** as cache pressure and preemptions rise. The analysis proposes an FP8 experiment to measure whether greater cache capacity improves goodput. [Serving analysis](partB/answers.md)

## Part C — Conversational replies

The decision memo recommends a blind prompting pilot for Hindi and Kannada. It compares prompting, supervised fine-tuning, and a separate rewriter under the assignment's compute and reviewer limits. It defines numeric thresholds for casualness and meaning preservation, with additional review for borderline results. [Decision memo](partC/memo.md)

The [lab notebook](NOTEBOOK.md) records the experiments and revisions. The [AI usage summary](AI_USAGE.md) records where AI helped and where its suggestions required correction.
