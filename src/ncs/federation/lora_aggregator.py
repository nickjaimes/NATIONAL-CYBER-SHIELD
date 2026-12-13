"""SMPC aggregator for LoRA adapter deltas."""
from ncs.federation.smpc import SecureAggregator


class LoRAAggregator:
    def __init__(self, n_clients: int, epsilon: float = 0.8):
        self.smpc = SecureAggregator(n_clients, epsilon=epsilon)

    def accept(self, client_id: str, encoded_update: list[int]):
        self.smpc.submit_shares(client_id, encoded_update)

    def aggregate(self) -> list[float]:
        return self.smpc.aggregate()
