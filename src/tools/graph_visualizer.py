# abf-agent/src/tools/graph_visualizer.py

"""
Improved conversation graph visualizer:
- Color-coded nodes by severity (if provided in session)
- Better layout (Kamada-Kawai)
- Robust error handling
- Clearer labels
"""

import networkx as nx
import matplotlib.pyplot as plt

def conversation_graph_png(messages, outpath, findings=None):
    """
    messages: list of message dicts (must contain id, sender)
    findings: list of manipulation findings (optional)
              Must contain: {id, severity}
    """

    try:
        G = nx.DiGraph()

        # Build severity map (default=low)
        severity_map = {}
        if findings:
            for f in findings:
                severity_map[f["id"]] = f.get("severity", "low")

        # Add nodes
        for i, m in enumerate(messages):
            label = f"{m['id']}\\n{m['sender']}"
            sev = severity_map.get(m["id"], "low")
            G.add_node(m["id"], label=label, severity=sev)

        # Add simple sequential edges
        for i in range(1, len(messages)):
            prev = messages[i-1]["id"]
            curr = messages[i]["id"]
            G.add_edge(prev, curr)

        # Graph layout
        pos = nx.kamada_kawai_layout(G)

        # Node colors by severity
        color_map = {
            "low": "#8ab4f8",
            "medium": "#fbbc04",
            "high": "#ea4335",
        }
        node_colors = [color_map[G.nodes[n].get("severity", "low")] for n in G.nodes()]

        plt.figure(figsize=(9, 6))
        nx.draw(
            G,
            pos,
            with_labels=False,
            node_size=1600,
            node_color=node_colors,
            arrowsize=18,
            edge_color="#999"
        )

        # labels
        labels = {n: data["label"] for n, data in G.nodes(data=True)}
        nx.draw_networkx_labels(G, pos, labels, font_size=8, font_weight="bold")

        plt.title("Conversation Graph (severity-colored nodes)")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(outpath, dpi=180)
        plt.close()

    except Exception as e:
        print(f"[GraphVisualizer] ERROR: {e}")
