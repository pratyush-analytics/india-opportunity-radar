import json
from pathlib import Path

wf_dir = Path(r"c:\Users\praty\IndiaOpportunityRadar\n8n_workflows")
for wf_path in sorted(wf_dir.glob("*.json")):
    data = json.loads(wf_path.read_text(encoding="utf-8"))
    print(f"=== {wf_path.name} ===")
    for node in data.get("nodes", []):
        if node.get("type") == "n8n-nodes-base.googleSheets":
            params = node.get("parameters", {})
            op = params.get("operation")
            sheet = params.get("sheetName", {}).get("value")
            cols = params.get("columns", {})
            matching = cols.get("matchingColumns", [])
            val = cols.get("value", {})
            mappingMode = cols.get("mappingMode")
            range_opt = params.get("options", {}).get("range")
            print(f"  Node: {node['name']:<27} | Op: {op:<14} | Sheet: {sheet:<20} | Range: {str(range_opt):<6} | Match: {matching}")
            if val:
                print(f"    Cols: {list(val.keys())}")
