# On-device LLM router

A router that decides, per request, whether to answer with a small model running locally on a laptop or send the request to a cloud model. The goal is to answer locally whenever the local model is good enough, and pay for the cloud only when the task needs it, measured on latency, API cost and answer quality.

**Status:** early. Local benchmarking is done; datasets, evaluation and the router itself are in progress.

## Setup

| | |
|---|---|
| Hardware | Laptop with NVIDIA RTX PRO 1000 Blackwell (8 GB), Intel Core Ultra 7 265HX, 32 GB RAM |
| Local runtime | [llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server`, all layers on GPU (`-ngl 99`), 4096-token context, thinking mode off |
| Local models | Qwen3.5-4B and Qwen3.5-9B, both Q4_K_M GGUF |
| Cloud model | gpt-6.2-sol (OpenAI API). See [bench/cloud/cloud_model_choice.md](bench/cloud/cloud_model_choice.md) |

## First results: local speed (2026-11-30)

Five prompts (fact, math, code, writing, reasoning), max 512 output tokens, temperature 0. Full data in [bench/local/results/](bench/local/results/).

| Model | Generation speed (avg) | Prompt speed (range) | Total time, 5 prompts | Peak server RAM |
|---|---|---|---|---|
| Qwen3.5-4B Q4_K_M | 60.3 tok/s | 368–771 tok/s | 20.7 s | 3.9 GB |
| Qwen3.5-9B Q4_K_M | 42.6 tok/s | 264–521 tok/s | 30.5 s | 6.2 GB |

What this means for routing:
- On this laptop the 4B generates about 40% faster than the 9B and uses about 2.3 GB less memory.
- Generation time dominates total latency for anything but very short answers. So the router has to predict answer length as well as task difficulty.
- A repeat run of the 4B averaged 54.6 tok/s, about 10% below the first run. Speeds need several repeated runs before small differences mean anything.
- The test prompts are short (24–80 tokens), so prompt speed is underestimated. Long-prompt tests are still to do.

## Repository layout

| Folder | Contents |
|---|---|
| [bench/](bench/) | Speed and cost benchmarks for local and cloud models |
| [data/](data/) | Prompt datasets for evaluating routing decisions |
| [eval/](eval/) | Evaluation code: quality, latency and cost for each routing policy |
| [routers/](routers/) | Router implementations |
| [from-scratch/](from-scratch/) | Core pieces re-implemented from scratch to understand them |

## Reproduce the local benchmark

```bat
pip install -r requirements.txt
cd bench\local
python run_all.py --server C:\path\to\llama-server.exe ^
    --model qwen3.5-4b-q4km=C:\Models\Qwen3.5-4B-Q4_K_M.gguf ^
    --model qwen3.5-9b-q4km=C:\Models\Qwen3.5-9B-Q4_K_M.gguf ^
    --machine my-laptop --out results\my_run.csv
```

Model weights aren't stored in this repo. Download the GGUF files separately (for example from the `lmstudio-community` Qwen3.5 GGUF repos on Hugging Face).

## Planned

- [ ] Long-prompt (1k–3k token) benchmarks for prompt speed
- [ ] Cloud baseline runs with gpt-6.2-sol on the same prompts
- [ ] Labelled prompt set for routing (which model is good enough for each prompt)
- [ ] Baseline routers, then an on-device learned router
- [ ] Evaluation of quality against latency and cost for each router

## License

MIT
