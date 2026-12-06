"""STREAMFORGE_V1410_CHANNEL_LOG_SOURCE_CONTRACT: the channel stream-log
Source column must reflect the input the event happened on (failover target,
started input, failback primary) instead of always showing input #1."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
main = (ROOT / "app/main.py").read_text(encoding="utf-8")
node = (ROOT / "node_agent/app.py").read_text(encoding="utf-8")

checks = []


def check(name, ok):
    checks.append((name, ok))
    assert ok, name


check("main marker", "STREAMFORGE_CHANNEL_LOG_ACTIVE_INPUT_SOURCE_V1410" in main)
check("node marker", "STREAMFORGE_CHANNEL_LOG_ACTIVE_INPUT_SOURCE_V1410" in node)
check("main row_source helper", "def row_source(message_lower: str, details_payload: object, details_text: str) -> str:" in main)
check("main failover uses details url", 'message_lower.startswith("input failover switched to source")' in main)
check("main started-input rule", 're.match(r"local ffmpeg started on input #(\\d+)", message_lower)' in main)
check("main failback rule", 'message_lower.startswith("primary input recovered")' in main)
check("main rows use row_source", '"source": row_source(message_lower, details_payload, details_text)' in main)
check("main input endpoints from channel_input_urls", "input_endpoints = [source_endpoint(u) for u in channel_input_urls(channel)]" in main)
check("node row_source helper", "def node_row_source(message_lower: str, details_text: str) -> str:" in node)
check("node switch rule", 're.match(r"input failed; switching to source #(\\d+)", message_lower)' in node)
check("node started rule", 're.match(r"channel started on input #(\\d+)", message_lower)' in node)
check("node failback rule", 'node_row_source(str(item.get("message") or "").lower(), details)' in node)
check("node keeps main-source hiding", "STREAMFORGE_NODE_MAIN_SHARED_LOG_SOURCE_HIDDEN_V87" in node)

print("PASS: v14.10 channel log active-input source contract")
