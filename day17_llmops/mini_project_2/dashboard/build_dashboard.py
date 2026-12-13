# ruff: noqa: E501
import json
import math
from html import escape
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
METRICS_FILE = BASE_DIR / "metrics.json"
OUTPUT_FILE = BASE_DIR / "dashboard.html"

with METRICS_FILE.open("r", encoding="utf-8") as file:
    metrics = json.load(file)

latencies = sorted(metrics["workflow_latency_seconds"])
search_latencies = metrics["knowledge_search_latency_seconds"]

run_count = len(latencies)
average_latency = sum(latencies) / run_count if run_count else 0

# Nearest-rank p95 calculation
p95_index = max(0, math.ceil(0.95 * run_count) - 1)
p95_latency = latencies[p95_index] if run_count else 0

average_search = (
    sum(search_latencies) / len(search_latencies) if search_latencies else 0
)

success_rate = metrics["success_rate_percent"]
tool_calls = metrics["mcp_tool_calls"]
successful_tools = metrics["successful_mcp_tool_calls"]
api_cost = metrics["external_model_api_cost_usd_per_query"]

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Day 17 Helpdesk Dashboard</title>
<style>
body {{
    font-family: Arial, sans-serif;
    background: #f3f5f8;
    color: #202938;
    margin: 0;
    padding: 30px;
}}
.container {{
    max-width: 1100px;
    margin: auto;
}}
h1 {{ margin-bottom: 5px; }}
.subtitle {{ color: #657080; margin-bottom: 25px; }}
.grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 18px;
}}
.card {{
    background: white;
    padding: 22px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}}
.card h3 {{
    color: #657080;
    font-size: 14px;
    margin-top: 0;
}}
.value {{
    font-size: 30px;
    font-weight: bold;
    margin: 10px 0;
}}
.details {{
    color: #657080;
    font-size: 13px;
}}
.section {{
    background: white;
    padding: 22px;
    border-radius: 10px;
    margin-top: 20px;
}}
.note {{
    background: #fff8e6;
    border-left: 4px solid #d69b25;
    padding: 14px;
    margin-top: 20px;
    line-height: 1.5;
}}
table {{
    width: 100%;
    border-collapse: collapse;
}}
td, th {{
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #e5e8ed;
}}
footer {{
    margin-top: 25px;
    color: #657080;
    font-size: 12px;
}}
</style>
</head>
<body>
<div class="container">
<h1>Day 17 - Helpdesk Performance Dashboard</h1>
<p class="subtitle">{escape(metrics["project"])} | {escape(metrics["environment"])}</p>

<div class="grid">
  <div class="card">
    <h3>Workflow Success Rate</h3>
    <div class="value">{success_rate:.1f}%</div>
    <div class="details">{metrics["successful_runs"]} successful out of {metrics["workflow_runs"]} runs</div>
  </div>

  <div class="card">
    <h3>Workflow Runs</h3>
    <div class="value">{metrics["workflow_runs"]}</div>
    <div class="details">{metrics["failed_runs"]} failed runs</div>
  </div>

  <div class="card">
    <h3>Average Workflow Latency</h3>
    <div class="value">{average_latency:.2f}s</div>
    <div class="details">Across {run_count} measured runs</div>
  </div>

  <div class="card">
    <h3>P95 Workflow Latency</h3>
    <div class="value">{p95_latency:.2f}s</div>
    <div class="details">Nearest-rank method</div>
  </div>

  <div class="card">
    <h3>MCP Tool Calls</h3>
    <div class="value">{successful_tools}/{tool_calls}</div>
    <div class="details">Successful tool calls</div>
  </div>

  <div class="card">
    <h3>External Model API Cost</h3>
    <div class="value">${api_cost:.2f}</div>
    <div class="details">Per query; local Ollama used</div>
  </div>
</div>

<div class="section">
<h2>Latency Measurements</h2>
<table>
<tr><th>Metric</th><th>Measured value</th></tr>
<tr><td>Average workflow latency</td><td>{average_latency:.2f} seconds</td></tr>
<tr><td>P95 workflow latency</td><td>{p95_latency:.2f} seconds</td></tr>
<tr><td>Average knowledge search latency</td><td>{average_search:.2f} seconds</td></tr>
<tr><td>Workflow measurements</td><td>{run_count}</td></tr>
</table>
</div>

<div class="note">
<strong>Measurement limitation:</strong>
{escape(metrics["latency_note"])}
The sample is too small to treat p95 as a stable production performance measure.
</div>

<div class="section">
<h2>Cost Information</h2>
<p>{escape(metrics["cost_note"])}</p>
</div>

<footer>Generated from dashboard/metrics.json | Day 17 LLMOps Mini-Project 2</footer>
</div>
</body>
</html>
"""

OUTPUT_FILE.write_text(html, encoding="utf-8")

print("Dashboard generated successfully.")
print(f"Output: {OUTPUT_FILE}")
print(f"Workflow success rate: {success_rate:.1f}%")
print(f"Average workflow latency: {average_latency:.2f}s")
print(f"Provisional p95 latency: {p95_latency:.2f}s")
print(f"Average knowledge search latency: {average_search:.2f}s")
