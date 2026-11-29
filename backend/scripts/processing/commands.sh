# OpenAI
uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-4.1-nano-2025-04-14.parquet gpt-4.1-nano-2025-04-14 OpenAI non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-4.1-mini-2025-04-14.parquet gpt-4.1-mini-2025-04-14 OpenAI non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-4.1-2025-04-14.parquet gpt-4.1-2025-04-14 OpenAI non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/o4-mini-2025-04-16.parquet o4-mini-2025-04-16 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/o3-mini-2025-01-31.parquet o3-mini-2025-01-31 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/o3-2025-04-16.parquet o3-2025-04-16 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/o1-2024-12-17.parquet o1-2024-12-17 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5-nano-2025-08-07.parquet gpt-5-nano-2025-08-07 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5-mini-2025-08-07.parquet gpt-5-mini-2025-08-07 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5-2025-08-07.parquet gpt-5-2025-08-07 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.1-2025-11-13.parquet gpt-5.1-2025-11-13 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.2-2025-12-11.parquet gpt-5.2-2025-12-11 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.4-nano-2026-03-17.parquet gpt-5.4-nano-2026-03-17 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.4-mini-2026-03-17.parquet gpt-5.4-mini-2026-03-17 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.4-2026-03-05.parquet gpt-5.4-2026-03-05 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.5-2026-04-23.parquet gpt-5.5-2026-04-23 OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.6-luna.parquet gpt-5.6-luna OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.6-terra.parquet gpt-5.6-terra OpenAI reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/openai/gpt-5.6-sol.parquet gpt-5.6-sol OpenAI reasoning

# Anthropic
uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-3-5-haiku-20241022.parquet claude-3-5-haiku-20241022 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-3-5-sonnet-20241022.parquet claude-3-5-sonnet-20241022 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-3-7-sonnet-20250219.parquet claude-3-7-sonnet-20250219 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-sonnet-5.parquet claude-sonnet-5 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-opus-5.parquet claude-opus-5 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-haiku-5-5.parquet claude-haiku-5-5 Anthropic non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-sonnet-5-5.parquet claude-sonnet-5-5 Anthropic non_reasoning

# Thinking cannot be turned off on Opus 5.5 (run at effort low).
uv run gen_stats.py ../../../data/intermediate/parsed_responses/anthropic/claude-opus-5-5.parquet claude-opus-5-5 Anthropic reasoning

# XAI
uv run gen_stats.py ../../../data/intermediate/parsed_responses/xai/grok-3-beta.parquet grok-3-beta XAI non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/xai/grok-3-mini-beta.parquet grok-3-mini-beta XAI reasoning

# Together
uv run gen_stats.py ../../../data/intermediate/parsed_responses/together/Llama-3.3-70B-Instruct-Turbo.parquet Llama-3.3-70B-Instruct-Turbo Meta non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/together/Llama-4-Scout-17B-16E-Instruct.parquet Llama-4-Scout-17B-16E-Instruct Meta non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/together/Llama-4-Maverick-17B-128E-Instruct-FP8.parquet Llama-4-Maverick-17B-128E-Instruct-FP8 Meta non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/together/DeepSeek-V3.parquet DeepSeek-V3 DeepSeek non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/together/DeepSeek-R1.parquet DeepSeek-R1 DeepSeek reasoning

# Google
uv run gen_stats.py ../../../data/intermediate/parsed_responses/google/gemini-2.0-flash.parquet gemini-2.0-flash-001 Google non_reasoning

uv run gen_stats.py ../../../data/intermediate/parsed_responses/google/gemini-2.0-flash-lite.parquet gemini-2.0-flash-lite-001 Google non_reasoning
