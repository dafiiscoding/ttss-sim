#!/usr/bin/env python3
"""Generate reproducible synthetic password-like wordlists for A2 (MI4364 academic demo)."""

import argparse
import hashlib
import random
from pathlib import Path

TARGET_WORD = "MayTim!73_BienXanh#2049"


def generate(size: int, seed: int, position: str, algo: str, output: Path) -> str:
    if size < 1:
        raise ValueError("size must be >= 1")
    if position not in ("first", "mid", "last", "none"):
        raise ValueError("position must be first|mid|last|none")
    if algo not in ("sha1", "md5"):
        raise ValueError("algo must be sha1|md5")
    if output.exists():
        raise FileExistsError(f"Output already exists (refusing to overwrite): {output}")

    target_hash = hashlib.new(algo, TARGET_WORD.encode("ascii")).hexdigest()
    rng = random.Random(seed)
    words = []
    idx = 0
    needed_bg = size if position == "none" else size - 1
    while len(words) < needed_bg:
        cand = f"SynthPass_{idx:08d}!{rng.randint(10, 99)}"
        idx += 1
        if cand != TARGET_WORD:
            words.append(cand)
    rng.shuffle(words)

    if position == "first":
        words.insert(0, TARGET_WORD)
    elif position == "mid":
        words.insert(len(words) // 2, TARGET_WORD)
    elif position == "last":
        words.append(TARGET_WORD)

    matches = sum(1 for w in words if hashlib.new(algo, w.encode("ascii")).hexdigest() == target_hash)
    expected = 0 if position == "none" else 1
    if matches != expected:
        raise RuntimeError(f"Expected {expected} target match(es), got {matches}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as f:
        for w in words:
            f.write(w + "\n")
    return target_hash


def main() -> None:
    p = argparse.ArgumentParser(description="Generate synthetic wordlist for A2")
    p.add_argument("--size", type=int, required=True)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--position", choices=("first", "mid", "last", "none"), default="mid")
    p.add_argument("--algo", choices=("sha1", "md5"), default="sha1")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    h = generate(args.size, args.seed, args.position, args.algo, Path(args.output))
    print(f"output={args.output} size={args.size} position={args.position} algo={args.algo} target_hash={h}")


if __name__ == "__main__":
    main()
