"""Query Anthropic models through the Message Batches API (50% of list price).

Two steps:

    # 1. Submit one batch with every domain that has no raw response yet.
    uv run batch_anthropic.py submit <domain_csv> <model> <output_root> <state_dir> [--limit N]

    # 2. Check the batch; once it has ended, write one <domain>.txt per success.
    uv run batch_anthropic.py collect <state_file>

The raw files have the same format as `query_openai.py` output (the Message
JSON), so `parse_anthropic.py` reads them unchanged. Requests are built by
`AnthropicClient.build_request`, so they match the non-batch path.

Domains that error or expire get no file; running `submit` again sends only
those. `submit` refuses to run while an earlier batch for the same model and
output directory has not been collected, to avoid paying twice.
"""

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timezone

import pandas as pd
from llmdomainrating import AnthropicClient, get_domain_to_query


def submit(args):
    os.makedirs(args.state_dir, exist_ok=True)
    out_root = os.path.abspath(args.output_root)
    for path in glob.glob(os.path.join(args.state_dir, "*.json")):
        with open(path) as f:
            state = json.load(f)
        if (
            state["model"] == args.model
            and state["output_root"] == out_root
            and not state.get("collected")
        ):
            sys.exit(
                f"Batch {state['batch_id']} for this model/output is not "
                f"collected yet. Run: collect {path}"
            )

    domains = get_domain_to_query(args.domain_csv, out_root)
    if args.limit:
        domains = (
            pd.Series(sorted(domains))
            .sample(n=min(args.limit, len(domains)), random_state=0)
            .tolist()
        )
    if not domains:
        print("Nothing to submit: every domain already has a response.")
        return

    client = AnthropicClient()
    # custom_id allows only [a-zA-Z0-9_-]{1,64}; domains contain dots, so we
    # use an index and keep the mapping in the state file.
    id_to_domain = {f"d{i}": d for i, d in enumerate(domains)}
    requests = [
        {"custom_id": cid, "params": client.build_request(d, args.model)}
        for cid, d in id_to_domain.items()
    ]
    batch = client.client.messages.batches.create(requests=requests)

    state = {
        "batch_id": batch.id,
        "model": args.model,
        "output_root": out_root,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "n_requests": len(requests),
        "collected": False,
        "id_to_domain": id_to_domain,
    }
    state_path = os.path.join(args.state_dir, f"{args.model}-{batch.id}.json")
    with open(state_path, "w") as f:
        json.dump(state, f, indent=2)
    print(f"Submitted {batch.id}: {len(requests)} requests for {args.model}")
    print(f"State file: {state_path}")


def collect(args):
    with open(args.state_file) as f:
        state = json.load(f)
    if state.get("collected"):
        print(f"Batch {state['batch_id']} was already collected.")
        return

    client = AnthropicClient()
    batch = client.client.messages.batches.retrieve(state["batch_id"])
    print(f"Batch {batch.id}: {batch.processing_status}")
    print(f"Counts: {batch.request_counts.to_dict()}")
    if batch.processing_status != "ended":
        print("Not finished yet; run collect again later.")
        return

    os.makedirs(state["output_root"], exist_ok=True)
    tally = {}
    errors = []
    for item in client.client.messages.batches.results(batch.id):
        kind = item.result.type
        tally[kind] = tally.get(kind, 0) + 1
        domain = state["id_to_domain"][item.custom_id]
        if kind == "succeeded":
            with open(os.path.join(state["output_root"], f"{domain}.txt"), "w") as f:
                f.write(item.result.message.to_json())
        elif kind == "errored" and len(errors) < 5:
            errors.append((domain, item.result.error.to_dict()))

    state["collected"] = True
    state["collected_at"] = datetime.now(timezone.utc).isoformat()
    state["result_counts"] = tally
    with open(args.state_file, "w") as f:
        json.dump(state, f, indent=2)
    print(f"Results: {tally}")
    for domain, err in errors:
        print(f"  errored {domain}: {err}")
    if tally.get("succeeded", 0) < state["n_requests"]:
        print("Some requests did not succeed; run submit again to retry them.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_submit = sub.add_parser("submit")
    p_submit.add_argument("domain_csv")
    p_submit.add_argument("model")
    p_submit.add_argument("output_root")
    p_submit.add_argument("state_dir")
    p_submit.add_argument("--limit", type=int, help="random sample of N domains")
    p_submit.set_defaults(func=submit)

    p_collect = sub.add_parser("collect")
    p_collect.add_argument("state_file")
    p_collect.set_defaults(func=collect)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
