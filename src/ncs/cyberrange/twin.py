"""NetworkX-backed digital twin with compromise/loot/isolation state."""
from __future__ import annotations
import yaml, networkx as nx
from pathlib import Path


class CyberTwin:
    def __init__(self, topology_path: str = "src/ncs/cyberrange/topology.yaml"):
        cfg = yaml.safe_load(Path(topology_path).read_text())
        self.g = nx.DiGraph()
        for n in cfg["nodes"]:
            self.g.add_node(n["id"], **n)
        for e in cfg["edges"]:
            self.g.add_edge(e["src"], e["dst"], vuln=e.get("vuln"))
        self.crown_jewel = cfg["mission"]["crown_jewel"]
        self.compromised: set[str] = set()
        self.looted: set[str] = set()
        self.isolated: set[str] = set()

    def reset(self):
        self.compromised.clear(); self.looted.clear(); self.isolated.clear()

    def state(self) -> dict:
        return {
            "nodes": list(self.g.nodes),
            "edges": list(self.g.edges),
            "compromised": sorted(self.compromised),
            "looted": sorted(self.looted),
            "isolated": sorted(self.isolated),
            "crown_jewel_reached": self.crown_jewel in self.looted,
        }

    def attack_paths_to_crown(self) -> list[list[str]]:
        paths = []
        for src in self.g.nodes:
            if src in self.isolated:
                continue
            for tgt in self.g.nodes:
                if tgt in self.isolated:
                    continue
                if self.g.has_edge(src, tgt) and self.g[src][tgt].get("vuln"):
                    paths.append([src, tgt])
        try:
            return list(nx.all_simple_paths(self.g, "gw", self.crown_jewel))
        except nx.NetworkXNoPath:
            return paths
