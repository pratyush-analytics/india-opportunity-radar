import json
from pathlib import Path

wf_dir = Path(r"c:\Users\praty\IndiaOpportunityRadar\n8n_workflows")
for wf_file in sorted(wf_dir.glob("*.json")):
    data = json.loads(wf_file.read_text(encoding="utf-8"))
    print(f"=== {wf_file.name} ===")
    print(f"Workflow Name: {data.get('name')}")
    settings = data.get("settings", {})
    print(f"Timezone: {settings.get('timezone')}")
    print(f"Execution Order: {settings.get('executionOrder')}")
    nodes = data.get("nodes", [])
    print(f"Total Nodes: {len(nodes)}")
    
    node_types = set(n.get("type") for n in nodes)
    print(f"Node Types ({len(node_types)}):")
    for nt in sorted(node_types):
        print(f"  - {nt}")
        
    creds = set()
    for n in nodes:
        for ctype, cval in n.get("credentials", {}).items():
            creds.add(f"{ctype} -> {cval.get('name')} (id: {cval.get('id')})")
    print(f"Credentials ({len(creds)}):")
    for c in sorted(creds):
        print(f"  - {c}")
        
    # Check connections validity
    node_names = set(n["name"] for n in nodes)
    conns = data.get("connections", {})
    conn_count = 0
    conn_issues = []
    for src, targets in conns.items():
        if src not in node_names:
            conn_issues.append(f"Source node '{src}' not in nodes list")
        for out_type, out_list in targets.items():
            for branch in out_list:
                for target in branch:
                    conn_count += 1
                    t_name = target.get("node")
                    if t_name not in node_names:
                        conn_issues.append(f"Target node '{t_name}' not in nodes list")
                        
    print(f"Connections Count: {conn_count}")
    if conn_issues:
        print("Connection Issues:")
        for ci in conn_issues:
            print(f"  ❌ {ci}")
    else:
        print("  ✅ All connections link valid nodes")
    print()
