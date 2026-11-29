# Claude 3.5 Haiku
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-3-5-haiku-20241022 ../../../data/intermediate/raw_responses/anthropic/claude-3-5-haiku-20241022

uv run parse_anthropic.py anthropic claude-3-5-haiku-20241022 ../../../data/intermediate/raw_responses/anthropic/claude-3-5-haiku-20241022 ../../../data/intermediate/parsed_responses/anthropic/claude-3-5-haiku-20241022.parquet

# Claude 3.5 Sonnet
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-3-5-sonnet-20241022 ../../../data/intermediate/raw_responses/anthropic/claude-3-5-sonnet-20241022

uv run parse_anthropic.py anthropic claude-3-5-sonnet-20241022 ../../../data/intermediate/raw_responses/anthropic/claude-3-5-sonnet-20241022 ../../../data/intermediate/parsed_responses/anthropic/claude-3-5-sonnet-20241022.parquet

# Claude 3.7 Sonnet
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-3-7-sonnet-20250219 ../../../data/intermediate/raw_responses/anthropic/claude-3-7-sonnet-20250219

uv run parse_anthropic.py anthropic claude-3-7-sonnet-20250219 ../../../data/intermediate/raw_responses/anthropic/claude-3-7-sonnet-20250219 ../../../data/intermediate/parsed_responses/anthropic/claude-3-7-sonnet-20250219.parquet

# Claude Haiku 4.5
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-haiku-4-5-20251001 ../../../data/intermediate/raw_responses/anthropic/claude-haiku-4-5-20251001

uv run parse_anthropic.py anthropic claude-haiku-4-5-20251001 ../../../data/intermediate/raw_responses/anthropic/claude-haiku-4-5-20251001 ../../../data/intermediate/parsed_responses/anthropic/claude-haiku-4-5-20251001.parquet

# Claude Sonnet 4.5
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-sonnet-4-5-20250929 ../../../data/intermediate/raw_responses/anthropic/claude-sonnet-4-5-20250929 20

uv run parse_anthropic.py anthropic claude-sonnet-4-5-20250929 ../../../data/intermediate/raw_responses/anthropic/claude-sonnet-4-5-20250929 ../../../data/intermediate/parsed_responses/anthropic/claude-sonnet-4-5-20250929.parquet

# Claude Opus 4.5
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-opus-4-5-20251101 ../../../data/intermediate/raw_responses/anthropic/claude-opus-4-5-20251101 20

uv run parse_anthropic.py anthropic claude-opus-4-5-20251101 ../../../data/intermediate/raw_responses/anthropic/claude-opus-4-5-20251101 ../../../data/intermediate/parsed_responses/anthropic/claude-opus-4-5-20251101.parquet

# Claude Sonnet 5
uv run ../openai/query_openai.py ../../../data/source/dashboard_query_list.csv anthropic claude-sonnet-5 ../../../data/intermediate/raw_responses/anthropic/claude-sonnet-5 20

uv run parse_anthropic.py anthropic claude-sonnet-5 ../../../data/intermediate/raw_responses/anthropic/claude-sonnet-5 ../../../data/intermediate/parsed_responses/anthropic/claude-sonnet-5.parquet

# Claude 5.5 family (Haiku / Sonnet / Opus) through the Message Batches API.
# Submit, wait for the batch to end (minutes to hours), then collect.
# Rerunning submit retries only domains without a raw response.
for m in claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5; do
    uv run batch_anthropic.py submit ../../../data/source/dashboard_query_list.csv $m ../../../data/intermediate/raw_responses/anthropic/$m ../../../data/intermediate/batch_state/anthropic
done

# uv run batch_anthropic.py collect ../../../data/intermediate/batch_state/anthropic/<model>-<batch_id>.json

for m in claude-haiku-5-5 claude-sonnet-5-5 claude-opus-5-5; do
    uv run parse_anthropic.py anthropic $m ../../../data/intermediate/raw_responses/anthropic/$m ../../../data/intermediate/parsed_responses/anthropic/$m.parquet
done

# Claude Opus 5 (thinking disabled) through the Message Batches API.
uv run batch_anthropic.py submit ../../../data/source/dashboard_query_list.csv claude-opus-5 ../../../data/intermediate/raw_responses/anthropic/claude-opus-5 ../../../data/intermediate/batch_state/anthropic

# uv run batch_anthropic.py collect ../../../data/intermediate/batch_state/anthropic/claude-opus-5-<batch_id>.json

uv run parse_anthropic.py anthropic claude-opus-5 ../../../data/intermediate/raw_responses/anthropic/claude-opus-5 ../../../data/intermediate/parsed_responses/anthropic/claude-opus-5.parquet
