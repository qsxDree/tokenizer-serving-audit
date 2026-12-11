"""Reconcile the supplied throughput log and calculate KV capacity."""

import argparse
import csv
from pathlib import Path

LOG = Path(__file__).resolve().parents[1] / "bench" / "bench_log.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kv-bytes", type=int, choices=(1, 2), default=2)
    parser.add_argument("--context", type=int, default=4096)
    parser.add_argument("--batch", type=int, default=48)
    parser.add_argument("--log", type=Path, default=LOG)
    args = parser.parse_args()
    if args.context < 1 or args.batch < 1:
        parser.error("context and batch must be positive")

    bytes_per_token = 2 * 28 * 8 * 128 * args.kv_bytes
    budget = 24 * 10**9 * 92 // 100 - 4_200_000_000 * 2 - 1_600_000_000
    capacity = budget // (bytes_per_token * args.context)
    demand = args.batch * args.context * bytes_per_token
    print(f"KV bytes/token: {bytes_per_token:,}; budget: {budget:,} bytes")
    print(f"Full-length capacity at {args.context:,} tokens: {capacity}")
    print(f"Batch {args.batch} full-length demand: {demand:,} bytes")
    print("prompt,gen,batch,output_tok_s,from_report,all_tok_s,preempted,peak_kv,"
          "p95_exceeds_wall")
    with args.log.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            prompt = int(row["prompt_len"])
            generation = int(row["gen_len"])
            requests = int(row["num_requests"])
            wall = float(row["wall_clock_s"])
            reported = float(row["reported_tok_s"])
            total = requests * (prompt + generation)
            # Both wall time and the published rate are displayed at finite precision.
            lower = total / (wall + 0.005) - 0.05
            upper = total / (wall - 0.005) + 0.05
            if not lower <= reported <= upper:
                raise ValueError(f"Reported counter does not match total-token rate: {row}")
            output = requests * generation / wall
            converted = reported * generation / (prompt + generation)
            p95_exceeds_wall = float(row["e2e_ms_p95"]) > wall * 1000
            print(f"{prompt},{generation},{row['batch_size']},{output:.2f},"
                  f"{converted:.2f},{total / wall:.2f},{row['preempted_seqs']},"
                  f"{row['kv_cache_util']},{p95_exceeds_wall}")


if __name__ == "__main__":
    main()
