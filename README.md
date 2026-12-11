# Tokenizer and serving audit

Start with the [assignment](AI_Intern_Assignment_2026.md), [notebook](NOTEBOOK.md), and [AI usage](AI_USAGE.md). The submission consists of the [corpus notes](partA/CORPUS.md), [tokenizer findings](partA/findings.md), [routing memo](partA/memo.md), [serving answers](partB/answers.md) and [product memo](partC/memo.md).

## Reproduce

Use Python 3.14 on the verified environment. Part B can run independently with Python 3 and standard library only. Initial setup downloads FLORES-200 and tokenizer files. The first GPT-2 run downloads its vocabulary data. The tokenizer comparison runs on CPU.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
mkdir -p .audit-inputs
curl -fL https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz \
  -o .audit-inputs/flores200_dataset.tar.gz
.venv/bin/python partA/fetch_tokenizers.py .audit-inputs/tokenizers
PYTHON=.venv/bin/python sh run_all.sh \
  .audit-inputs/flores200_dataset.tar.gz .audit-inputs/tokenizers
```

The runner prints the tokenizer headline table and writes the unchanged baseline, complete machine-readable tokenizer results, aligned TSV with source metadata, and serving outputs under `partA/results/`. Pass a third path to write elsewhere. A comparison snapshot of `results.json` is included. The input data stays in `.audit-inputs`. On Nix, if a pip wheel cannot find `libstdc++.so.6`, expose the local GCC runtime library on `LD_LIBRARY_PATH`.

Use the [live defense checklist](DEFENSE.md) to rehearse the reruns and counterfactuals. For defense, rerun `fertility.py` against a new `--corpus lang=path`. Re-run `python3 partB/reconcile.py --kv-bytes 1 --batch 32` for an FP8 capacity counterfactual. The implementation pins the FLORES-200 archive rather than the gated FLORES+ release listed in the plan. The deployment test and native review in the memos are proposed experiments.
