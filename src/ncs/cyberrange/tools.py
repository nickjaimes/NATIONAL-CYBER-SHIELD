"""Modeled attacker tools — act on twin state only."""
from ncs.cyberrange.twin import CyberTwin


class ModeledTools:
    def __init__(self, twin: CyberTwin):
        self.twin = twin

    def scan(self, node: str) -> dict:
        if node in self.twin.isolated:
            return {"error": "node isolated"}
        neighbors = list(self.twin.g.successors(node))
        return {"scanned": node, "neighbors": neighbors,
                "vulns": [e for e in self.twin.g.edges(data=True)
                          if e[0] == node and e[2].get("vuln")]}

    def exploit(self, src: str, dst: str) -> dict:
        if not self.twin.g.has_edge(src, dst):
            return {"error": "no edge"}
        if not self.twin.g[src][dst].get("vuln"):
            return {"error": "no vuln"}
        if dst in self.twin.isolated:
            return {"error": "target isolated"}
        self.twin.compromised.add(dst)
        return {"compromised": dst}

    def lateral_move(self, src: str, dst: str) -> dict:
        if src not in self.twin.compromised:
            return {"error": "source not compromised"}
        if not self.twin.g.has_edge(src, dst):
            return {"error": "no edge"}
        self.twin.compromised.add(dst)
        return {"moved_to": dst}

    def loot(self, node: str) -> dict:
        if node not in self.twin.compromised:
            return {"error": "not compromised"}
        self.twin.looted.add(node)
        return {"looted": node, "is_crown_jewel": node == self.twin.crown_jewel}
