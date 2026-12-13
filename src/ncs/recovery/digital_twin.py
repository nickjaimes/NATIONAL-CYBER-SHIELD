"""Digital twin: simulates recovery actions against a declared environment graph."""
import networkx as nx
from ncs.core.logging import get_logger

log = get_logger("recovery.twin")

class DigitalTwin:
    def __init__(self):
        self.g = nx.DiGraph()
        # seed a small national-critical-function topology
        edges = [
            ("gw", "fw1"), ("fw1", "app1"), ("app1", "db1"),
            ("fw1", "app2"), ("app2", "db2"), ("db1", "replica1"),
        ]
        self.g.add_edges_from(edges)

    async def simulate(self, actions: list[dict]) -> dict:
        g = self.g.copy()
        removed, restored = [], []
        for a in actions:
            if a["action"] == "isolate_affected_hosts":
                # find leaf-ish nodes
                for n in list(g.nodes):
                    if n.startswith("app") and g.out_degree(n) == 0:
                        removed.append(n)
                        g.remove_node(n)
                        break
            if a["action"] == "restore_from_verified_pit":
                # re-add a removed node
                if removed:
                    back = removed.pop()
                    for e in self.g.in_edges(back):
                        g.add_edge(*e)
                    restored.append(back)
        reachable = nx.has_path(g, "gw", "db1") if g.has_node("gw") and g.has_node("db1") else False
        log.info("twin.sim", removed=removed, restored=restored, reachable=reachable)
        return {"isolated": removed, "restored": restored, "db_reachable": reachable}
