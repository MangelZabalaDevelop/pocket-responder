#!/usr/bin/env python3
"""Show what the on-device model did during an investigation, from the model server's own counters.

Perplexity Portable Computer serves its local model with vLLM and publishes the server on 127.0.0.1
only (port 18080 on our Dell Pro Precision with GB10). The counters start when the model server
starts, so run this right after an investigation:

    python3 scripts/inference_stats.py [--url http://127.0.0.1:18080/metrics]

It reads one local URL and sends nothing anywhere. Standard library only.
"""
import argparse
import re
import sys
import urllib.request
from collections import defaultdict

LINE = re.compile(r"^(vllm:[\w:]+)(?:\{(.*)\})?\s+(\S+)$")
LABEL = re.compile(r'(\w+)="((?:[^"\\]|\\.)*)"')


def read(url: str):
    """Sum every vLLM counter over its label sets; keep the cache config and the finish reasons apart."""
    text = urllib.request.urlopen(url, timeout=5).read().decode()
    total: dict[str, float] = defaultdict(float)
    reasons: dict[str, float] = {}
    info: dict[str, str] = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        name, labels, value = m.group(1), dict(LABEL.findall(m.group(2) or "")), float(m.group(3))
        if name == "vllm:cache_config_info":
            info.update(labels)
            continue
        if "model_name" in labels:
            info.setdefault("model_name", labels["model_name"])
        if name == "vllm:request_success_total":
            reasons[labels.get("finished_reason", "?")] = value
        total[name] += value
    return total, reasons, info


def main() -> int:
    ap = argparse.ArgumentParser(description="Counters of the on-device model server (vLLM).")
    ap.add_argument("--url", default="http://127.0.0.1:18080/metrics", help="metrics URL (default: %(default)s)")
    url = ap.parse_args().url
    try:
        t, reasons, info = read(url)
    except OSError as e:
        print(f"Could not read {url}: {e}\nIs Perplexity Portable Computer open with a local model loaded?",
              file=sys.stderr)
        return 1

    def g(name: str) -> float:
        return t.get(f"vllm:{name}", 0.0)

    calls = g("request_success_total")
    failed = reasons.get("error", 0) + reasons.get("abort", 0)
    prompt, hits, queries = g("prompt_tokens_total"), g("prefix_cache_hits_total"), g("prefix_cache_queries_total")
    drafts, drafted, accepted = (g("spec_decode_num_drafts_total"), g("spec_decode_num_draft_tokens_total"),
                                 g("spec_decode_num_accepted_tokens_total"))
    blocks, block_size = int(info.get("num_gpu_blocks") or 0), int(info.get("block_size") or 0)
    ttft_n, e2e_n = g("time_to_first_token_seconds_count"), g("e2e_request_latency_seconds_count")

    rows = [
        ("model", info.get("model_name", "unknown")),
        ("model calls", f"{calls:,.0f} ({failed:,.0f} failed)"),
        ("prompt tokens", f"{prompt:,.0f}" + (f" ({hits / queries:.0%} served from the prefix cache)" if queries else "")),
        ("average context", f"{prompt / calls:,.0f} tokens per call" if calls else "n/a"),
        ("generated tokens", f"{g('generation_tokens_total'):,.0f}"),
    ]
    if drafts:
        rows.append(("speculative decoding", f"{1 + accepted / drafts:.1f} tokens per model pass "
                                             f"({accepted / drafted:.0%} of drafted tokens accepted)"))
    if blocks and block_size:
        rows.append(("cache", f"room for {blocks * block_size:,} tokens ({info.get('cache_dtype', '?')}), "
                              f"{float(info.get('gpu_memory_utilization') or 0):.0%} of memory reserved"))
    rows.append(("preemptions", f"{g('num_preemptions_total'):,.0f} (requests paused for lack of memory)"))
    if ttft_n and e2e_n:
        rows.append(("latency", f"{g('time_to_first_token_seconds_sum') / ttft_n:.1f} s to first token, "
                                f"{g('e2e_request_latency_seconds_sum') / e2e_n:.1f} s per call on average"))

    print(f"On-device model server at {url}  (counters since it started)")
    for k, v in rows:
        print(f"  {k:.<24} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
