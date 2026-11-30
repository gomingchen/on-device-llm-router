"""Benchmark a local model served by llama.cpp's llama-server on 5 prompts.

Usage (with llama-server already running on port 8080):
    pip install requests psutil
    python bench_local.py --label qwen3.5-9b-q4km --machine my-laptop --out results.csv

Run it once per model; rows are appended to the same CSV.
"""
import argparse
import csv
import datetime as dt
import os
import time

import psutil
import requests

PROMPTS = [
    ("fact", "What is the capital of Australia? Answer in one sentence."),
    ("math", "A store sells pens at 3 for $2. Maria buys 18 pens and pays with a $20 bill. "
             "How much change does she get? Show your steps briefly."),
    ("code", "Write a Python function that returns the k most frequent words in a string, "
             "ignoring case and punctuation. Include a short docstring."),
    ("writing", "Write a polite 200-word email to a colleague asking to move our Thursday "
                "meeting to next Monday because of a product demo."),
    ("reasoning", "A laptop can run a 9B model locally at 20 tokens per second or call a cloud "
                  "model that costs $3 per million output tokens and responds at 80 tokens per "
                  "second after a 1 second delay. For a 500-token answer, compare latency and "
                  "cost, and say when each option is better."),
]


def server_rss_gb():
    """Peak resident memory of the llama-server process, in GB (None if not found)."""
    for p in psutil.process_iter(["name", "memory_info"]):
        name = (p.info.get("name") or "").lower()
        if name.startswith("llama-server"):
            return round(p.info["memory_info"].rss / 1e9, 2)
    return None


def ask(url, prompt, max_tokens, think):
    body = {
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
        "chat_template_kwargs": {"enable_thinking": think},
    }
    t0 = time.perf_counter()
    r = requests.post(f"{url}/v1/chat/completions", json=body, timeout=600)
    wall = time.perf_counter() - t0
    r.raise_for_status()
    data = r.json()
    timings = data.get("timings", {})
    usage = data.get("usage", {})
    text = data["choices"][0]["message"].get("content") or ""
    out_tokens = timings.get("predicted_n", usage.get("completion_tokens"))
    return {
        "wall_s": round(wall, 2),
        "prompt_tokens": timings.get("prompt_n", usage.get("prompt_tokens")),
        "prompt_tok_per_s": round(timings.get("prompt_per_second", 0), 1) or None,
        "output_tokens": out_tokens,
        "gen_tok_per_s": round(timings.get("predicted_per_second", 0), 1)
        or (round(out_tokens / wall, 1) if out_tokens else None),
        "answer_preview": text[:120].replace("\n", " "),
    }


def main():
    ap = argparse.ArgumentParser()
    # 127.0.0.1 rather than localhost: on Windows, localhost may resolve to IPv6
    # first, and llama-server listens on IPv4 only, so connections can fail.
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--label", required=True, help="e.g. qwen3.5-9b-q4km")
    ap.add_argument("--machine", default="local",
                    help="hardware label written to the CSV (kept generic: no hostname)")
    ap.add_argument("--out", default="results.csv")
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--think", action="store_true", help="turn thinking mode on (default off)")
    args = ap.parse_args()

    print("Warm-up request (not recorded)...")
    ask(args.url, "Say hello.", 16, args.think)

    rows = []
    for task, prompt in PROMPTS:
        res = ask(args.url, prompt, args.max_tokens, args.think)
        res.update({
            "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
            "model": args.label,
            "thinking": args.think,
            "task": task,
            "server_rss_gb": server_rss_gb(),
            "machine": args.machine,
        })
        rows.append(res)
        print(f"{task:10s} gen {res['gen_tok_per_s']} tok/s, prompt {res['prompt_tok_per_s']} tok/s, "
              f"{res['output_tokens']} tokens, {res['wall_s']} s, RAM {res['server_rss_gb']} GB")

    new_file = not os.path.exists(args.out)
    with open(args.out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        if new_file:
            w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
