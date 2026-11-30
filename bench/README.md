# Benchmarks

- [local/](local/): speed and memory of local GGUF models served by llama.cpp `llama-server`.
  - `bench_local.py` sends 5 fixed prompts to a running server and appends one CSV row per prompt.
  - `run_all.py` starts the server for each model in turn, runs `bench_local.py` and stops the server.
  - `results/` holds one CSV per run.
- [cloud/](cloud/): choice of cloud model, prices and the cost formula used in evaluation.

## CSV columns

| Column | Meaning |
|---|---|
| `wall_s` | Total request time seen by the client, in seconds |
| `prompt_tokens` / `prompt_tok_per_s` | Tokens in the prompt, and how fast the model read them |
| `output_tokens` / `gen_tok_per_s` | Tokens generated, and how fast they were written |
| `answer_preview` | First 120 characters of the answer |
| `model`, `thinking`, `task` | Which model, whether thinking mode was on, which prompt |
| `server_rss_gb` | Memory used by the `llama-server` process |
| `machine` | Hardware label |
