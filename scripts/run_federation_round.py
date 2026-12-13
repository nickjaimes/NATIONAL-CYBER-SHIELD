"""Simulate one federated round with 3 clients + 1 Byzantine, SMPC aggregation."""
import numpy as np
from ncs.federation.smpc import SecureAggregator, encode_vector
from ncs.federation.byzantine import aggregate_robust

async def main():
    n = 4
    agg = SecureAggregator(n_clients=n, epsilon=0.8)
    updates = []
    for i in range(n):
        w = np.random.randn(5).tolist()
        if i == n - 1:                    # Byzantine client
            w = [100.0] * 5
        updates.append(np.array(w))
        agg.submit_shares(f"client-{i}", encode_vector(w))

    smpc_sum = agg.aggregate()
    robust = aggregate_robust(updates, f=1, method="trimmed")
    print("SMPC sum (includes Byzantine):", smpc_sum)
    print("Robust trimmed-mean:", robust.tolist())

if __name__ == "__main__":
    import asyncio; asyncio.run(main())
