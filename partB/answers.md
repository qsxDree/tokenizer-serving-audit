# Capacity reconciliation

Run `python3 partB/reconcile.py` from the repository root. For the FP8 counterfactual, run `python3 partB/reconcile.py --kv-bytes 1 --batch 48`.

## B1. KV capacity

The spec has 28 layers, 8 KV heads, dimension 128, and FP16 KV. Keys and values take `2 × 28 × 8 × 128 × 2 = 114,688 bytes/token`. The 24 query heads do not change the cache size. Using decimal GB, weights take about `4.2B × 2 = 8.4 GB`, leaving `24 × 0.92 − 8.4 − 1.6 = 12.08 GB` for KV. Each full 4,096-token sequence takes 469,762,048 bytes, giving a capacity estimate of 25 sequences after rounding down. Block size is unspecified and the memory inputs are approximate. At batch 24 the long run peaks at 0.93 cache utilization with zero preempted sequences. Batch 32 needs 15.03 GB if all 32 finish at full length simultaneously, against the 12.08 GB budget, and the log shows 7 distinct sequences preempted.

## B2. Long-context anomaly

| Batch | Output tok/s | Peak KV utilization | Preempted sequences | Median TTFT (ms) | Median ITL (ms) |
|---:|---:|---:|---:|---:|---:|
| 16 | 163.94 | 0.62 | 0 | 498.3 | 77.20 |
| 24 | 200.92 | 0.93 | 0 | 500.5 | 96.07 |
| 32 | 172.99 | 0.97 | 7 | 636.9 | 101.79 |
| 48 | 162.31 | 0.97 | 23 | 955.4 | 100.00 |

All four runs use 3,584 prompt tokens and 512 generated tokens per request. Doubling batch from 24 to 48 lowers output throughput by about 19%. With KV close to full, increasing concurrency brings preemptions and delayed first tokens. The log establishes cache pressure and preemption. Scheduler telemetry is needed to identify how much time goes to recomputation, swapping, or waiting.

Test FP8 KV if supported and check quality. Halving payload bytes to 57,344 raises theoretical capacity to 51 full sequences, just three above batch 48 before allocator overhead, block rounding and scale metadata. If usable capacity increases but stays below 48, expect fewer preemptions with some still occurring. If usable capacity reaches 48 and the run sustains batch 24's useful rate without offsetting kernel or compute costs, target ~201 output tok/s at batch 48, versus ~162 today (~122 s versus 151.41 s). Measure actual capacity, preemptions and output throughput in the repeated sweep.

## B3. Throughput and goodput

For all 13 rows the reported rate matches `num_requests × (prompt_len + gen_len) / wall_clock_s` to the rounding allowed by the displayed columns. Batch 24 long-context goodput is `24 × 512 / 61.16 = 200.92 output tok/s`. Independently, the output fraction is `512 / 4096`, so `1607.4 × 512 / 4096 = 200.93 output tok/s`. The difference is rounding.

At batch 16 the short and long runs deliver 294.46 and 163.94 output tok/s respectively. Their generation lengths also differ, so the comparison describes the two workloads as run. The batch-48 long run actually reached 162.31 output tok/s. Replace linear extrapolation of the combined counter with measured output rates and latency for the intended workload. Clarify timing boundaries before SLA analysis because some p95 request latencies exceed the reported wall time.

## B4. Confirming metric

Measure excess prefill tokens as total prefill tokens computed minus `batch × 3584`, with prefix caching disabled and replay of generated prefixes included. If full recomputation explains the observed preemptions and distinct counts reproduce, expect near zero at batches 16 and 24, at least 25,088 at 32 and at least 82,432 at 48. The floors are one full prompt per distinct preempted sequence. Extra generated tokens or repeated preemptions raise the excess.
