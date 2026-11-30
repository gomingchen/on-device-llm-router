# Cloud model choice for router benchmarking

Recorded: 2026-11-30 (prices checked this day)

## Decision

Cloud model: **gpt-6.2-sol** (OpenAI API), standard tier.

Reason: OpenAI's everyday model and the realistic cloud option a laptop user would call instead of a local model. The router competes against it.

## Prices (USD per 1M tokens, standard tier)

| Model | Input | Cached input | Output | Role |
| --- | --- | --- | --- | --- |
| gpt-6.2-sol | 2.00 | 0.10 | 10.00 | **Cloud model for the evaluation** |
| gpt-6.2-astra | 8.00 | 0.40 | 40.00 | Optional third tier later (frontier) |
| gpt-6.1-terra | 0.50 | 0.025 | 2.50 | Not used; confirm price on live page if needed |
| gpt-6-luna | 0.05 | 0.005 | 0.25 | Not used; confirm price on live page if needed |

Batch requests are about 50% of standard: fine for generating labels, not for latency measurements.

Sources:
- https://developers.openai.com/api/docs/pricing
- https://openai.com/index/introducing-gpt-6-2-astra-sol/

## Settings to keep fixed for the whole evaluation

- Model: gpt-6.2-sol
- Temperature: 0 (or the closest supported setting)
- Reasoning / effort setting: ______ (fill in; keep constant)
- Max output tokens: 512 (same as local runs)
- API key: read from the `OPENAI_API_KEY` environment variable; never commit it

## Estimated cost, week 1

300 prompts x ~200 input + ~500 output tokens
= 60k input + 150k output tokens
- gpt-6.2-sol: about $0.12 + $1.50 = **~$1.60**
- gpt-6.2-astra: about $0.48 + $6.00 = ~$6.50

## Cost formula used by the router evaluation

cost_usd = input_tokens / 1e6 * 2.00 + cached_input_tokens / 1e6 * 0.10 + output_tokens / 1e6 * 10.00

Local model cost is treated as $0 in API spend; report local energy and latency separately.

## Local models in the same evaluation (for reference)

- Qwen3.5-9B-Q4_K_M.gguf (main local model), llama.cpp `llama-server`, thinking off
- Qwen3.5-4B-Q4_K_M.gguf (optional small tier), same settings
