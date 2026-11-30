"""Build the first 100 prompts of the router eval set: 50 GSM8K (math) + 50 MMLU (multiple choice).

Usage:
    pip install datasets
    python build_eval_set.py --out data/eval_v0.jsonl

Both sources are MIT-licensed. Sampling is seeded, so the same set is produced every time.
"""
import argparse
import json
import os
import random

from datasets import load_dataset

LETTERS = "ABCD"


def gsm8k(n, rng):
    ds = load_dataset("openai/gsm8k", "main", split="test")
    idx = rng.sample(range(len(ds)), n)
    for i in idx:
        row = ds[i]
        answer = row["answer"].split("####")[-1].strip().replace(",", "")
        yield {
            "id": f"gsm8k-{i}",
            "task": "math",
            "prompt": row["question"].strip()
            + "\n\nSolve step by step, then give the final answer on the last line as: Answer: <number>",
            "answer": answer,
            "scorer": "numeric_match",
            "source": "openai/gsm8k (MIT)",
        }


def mmlu(n, rng):
    ds = load_dataset("cais/mmlu", "all", split="test")
    idx = rng.sample(range(len(ds)), n)
    for i in idx:
        row = ds[i]
        options = "\n".join(f"{LETTERS[k]}. {c}" for k, c in enumerate(row["choices"]))
        yield {
            "id": f"mmlu-{i}",
            "task": "multiple_choice",
            "subject": row["subject"],
            "prompt": f"{row['question'].strip()}\n\n{options}\n\nAnswer with the letter only.",
            "answer": LETTERS[row["answer"]],
            "scorer": "letter_match",
            "source": "cais/mmlu (MIT)",
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/eval_v0.jsonl")
    ap.add_argument("--n", type=int, default=50, help="prompts per source")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    rows = list(gsm8k(args.n, rng)) + list(mmlu(args.n, rng))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} prompts to {args.out}")
    print("Example:", json.dumps(rows[0], ensure_ascii=False)[:300])


if __name__ == "__main__":
    main()
