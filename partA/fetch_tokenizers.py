"""Fetch only the pinned tokenizer files into a caller-specified directory."""

import argparse
from pathlib import Path
from shutil import copyfile

from huggingface_hub import hf_hub_download

TOKENIZERS = {
    "google/muril-base-cased": (
        "afd9f36c7923d54e97903922ff1b260d091d202f",
        ("vocab.txt",),
    ),
    "sarvamai/sarvam-1": (
        "e9607337286ddf496d4a2562b194e489dcf3feea",
        ("tokenizer.json", "tokenizer.model"),
    ),
}
COMMON_FILES = ("config.json", "tokenizer_config.json", "special_tokens_map.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    for repo, (revision, files) in TOKENIZERS.items():
        destination = args.destination / repo.rsplit("/", 1)[-1]
        destination.mkdir(parents=True, exist_ok=True)
        for filename in (*COMMON_FILES, *files):
            cached = hf_hub_download(repo, filename, revision=revision)
            copyfile(cached, destination / filename)


if __name__ == "__main__":
    main()
