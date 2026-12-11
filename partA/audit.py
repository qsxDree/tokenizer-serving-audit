"""Run the tokenizer controls and the aligned FLORES-200 comparison."""

import argparse
import csv
import hashlib
import json
import random
import statistics
import sys
import tarfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fertility import analyze, load_tokenizer, read_lines

LANGUAGES = ("eng_Latn", "hin_Deva", "kan_Knda", "tam_Taml")
SPLITS = {"dev": 997, "devtest": 1012}
ARCHIVE_SHA = "b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6"


def prepare_corpus(path):
    with path.open("rb") as archive:
        if hashlib.file_digest(archive, "sha256").hexdigest() != ARCHIVE_SHA:
            raise ValueError("FLORES-200 archive checksum differs from the pinned release")
    texts = {lang: [] for lang in LANGUAGES}
    ids, sources, dropped = [], [], []
    with tarfile.open(path) as archive:
        for split, expected in SPLITS.items():
            metadata_name = f"./flores200_dataset/metadata_{split}.tsv"
            metadata = archive.extractfile(metadata_name).read().decode("utf-8")
            source_rows = list(csv.DictReader(metadata.splitlines(), delimiter="\t"))
            if len(source_rows) != expected:
                raise ValueError(f"{metadata_name}: expected {expected} metadata rows")
            columns = {}
            for lang in LANGUAGES:
                name = f"./flores200_dataset/{split}/{lang}.{split}"
                lines = archive.extractfile(name).read().decode("utf-8").splitlines()
                if len(lines) != expected:
                    raise ValueError(f"{name}: expected {expected} rows, got {len(lines)}")
                columns[lang] = lines
            for number, group in enumerate(zip(*columns.values(), strict=True), 1):
                row_id = f"{split}:{number}"
                if any(not text.strip() for text in group):
                    dropped.append(row_id)
                    continue
                ids.append(row_id)
                source = source_rows[number - 1]
                sources.append((source["URL"], source["domain"]))
                for lang, text in zip(LANGUAGES, group, strict=True):
                    texts[lang].append(text)
    return ids, texts, sources, dropped


def measure(lines, encode, *, lower=False, literal=False, mean=False, unknown=None):
    counts, words, chars = [], [], []
    unknown_count = 0
    trimmed = normalized = 0
    for raw in lines:
        text = raw.strip()
        trimmed += text != raw
        nfc = unicodedata.normalize("NFC", text)
        normalized += nfc != text
        text = nfc.lower() if lower else nfc
        tokens = encode(text)
        counts.append(len(tokens))
        unknown_count += tokens.count(unknown) if unknown is not None else 0
        words.append(len(text.split(" ") if literal else text.split()))
        chars.append(len(text))
    if not counts or min(words) == 0 or min(chars) == 0:
        raise ValueError("Measurement requires nonempty rows")
    token_total = sum(counts)
    result = {
        "sentences": len(counts), "tokens": token_total, "words": sum(words),
        "codepoints": sum(chars), "trimmed": trimmed, "nfc_changed": normalized,
        "unknown": unknown_count, "tokens_per_sentence": token_total / len(counts),
    }
    for label, units in (("word", words), ("codepoint", chars)):
        result[f"tokens_per_{label}"] = (
            statistics.mean(n / d for n, d in zip(counts, units, strict=True))
            if mean else token_total / sum(units)
        )
    return result, counts


def audit(encode, muril):
    results = {}
    for lang, name in (("eng", "eng"), ("hin", "hin")):
        lines = read_lines(ROOT / "corpus_sample" / f"{name}_sample.txt")
        settings = {
            "v0": dict(lower=True, literal=True, mean=True),
            "whitespace_only": dict(lower=True, mean=True),
            "preserve_case_only": dict(literal=True, mean=True),
            "ratio_of_totals_only": dict(lower=True, literal=True),
            "corrected": {},
        }
        results[lang] = {
            key: measure(lines, encode, **options)[0] for key, options in settings.items()
        }
        v0 = results[lang]["v0"]
        original = analyze(lines, encode)
        assert abs(v0["tokens_per_word"] - original[0]) < 1e-12
        assert abs(v0["tokens_per_codepoint"] - original[1]) < 1e-12
        random.seed(1)
        first = analyze(lines, encode)
        random.seed(2)
        second = analyze(lines, encode)
        assert first == second
        results[lang]["seed_check"] = {"seed_1": first, "seed_2": second}
    results["wrappers"] = []
    for line in ("नमस्ते", "मैं कल इस किताब को पढ़ने के लिए पुस्तकालय जाऊँगा।"):
        plain = muril.encode(line, add_special_tokens=False, truncation=False)
        wrapped = muril.encode(line, add_special_tokens=True, truncation=False)
        results["wrappers"].append({"text": line, "words": len(line.split()),
                                    "plain": plain, "wrapped": wrapped})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--muril", required=True, help="Pinned local tokenizer directory")
    parser.add_argument("--sarvam", required=True, help="Pinned local tokenizer directory")
    parser.add_argument("--output", type=Path, default=Path("partA/results"))
    args = parser.parse_args()

    from transformers import AutoTokenizer

    gpt2 = load_tokenizer("gpt2")
    muril = AutoTokenizer.from_pretrained(args.muril, local_files_only=True)
    sarvam = AutoTokenizer.from_pretrained(args.sarvam, local_files_only=True)
    controls = audit(gpt2, muril)
    ids, texts, sources, dropped = prepare_corpus(args.archive)
    results = {}
    for name, tokenizer in (("gpt2", None), ("muril", muril), ("sarvam", sarvam)):
        if tokenizer is None:
            encode, unknown = gpt2, None
        else:
            def encode(text):
                return tokenizer.encode(text, add_special_tokens=False, truncation=False)
            unknown = tokenizer.unk_token_id
        english = None
        results[name] = {}
        for lang, lines in texts.items():
            row, counts = measure(lines, encode, unknown=unknown)
            if english is None:
                english = counts
            ratios = sorted(n / d for n, d in zip(counts, english, strict=True))
            row["premium"] = sum(counts) / sum(english)
            row["paired_median"] = statistics.median(ratios)
            row["paired_p90"] = ratios[(9 * len(ratios) + 9) // 10 - 1]
            results[name][lang] = row

    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "results.json").open("w", encoding="utf-8") as out:
        json.dump({"controls": controls, "retained": len(ids), "dropped": dropped,
                   "aligned": results}, out, ensure_ascii=False, indent=2)
        out.write("\n")
    with (args.output / "aligned.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t")
        writer.writerow(("id", "source_url", "domain", *LANGUAGES))
        for row_id, source, *translations in zip(ids, sources, *texts.values(), strict=True):
            writer.writerow((row_id, *source, *translations))
    for name, languages in results.items():
        for lang, row in languages.items():
            print(name, lang, row["tokens"], f'{row["premium"]:.3f}')


if __name__ == "__main__":
    main()
