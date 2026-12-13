"""Simulate 3-agency federated LoRA round."""
import numpy as np
from ncs.federation.lora_client import LoRAFederatedClient
from ncs.federation.lora_aggregator import LoRAAggregator

def main():
    n = 3
    agg = LoRAAggregator(n_clients=n, epsilon=0.8)
    # V4 cure (declared, Dec 13, 2026): clients share the aggregator's SMPC
    # instance — as pasted they each submitted to a private aggregator and
    # this one aggregated nothing.
    clients = [LoRAFederatedClient(f"agency-{i}", n, aggregator=agg.smpc)
               for i in range(n)]
    # each client produces a dummy adapter delta (would be real after local_train)
    for c in clients:
        c.submit_update()
    global_flat = agg.aggregate()
    print(f"Global LoRA vector dim={len(global_flat)}, mean={np.mean(global_flat):.4f}")
    for c in clients:
        c.receive_global(global_flat)

if __name__ == "__main__":
    main()
