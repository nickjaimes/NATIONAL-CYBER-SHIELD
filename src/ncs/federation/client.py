import numpy as np
from ncs.federation.smpc import SecureAggregator, encode_vector


class FederatedClient:
    def __init__(self, client_id: str, n_clients: int, epsilon: float = 0.8):
        self.client_id = client_id
        self.epsilon = epsilon
        self.aggregator = SecureAggregator(n_clients, epsilon=epsilon)

    def local_update(self, weights: np.ndarray) -> list[float]:
        # DP: Laplace noise scaled to sensitivity (assumed 1) / epsilon
        noise = np.random.laplace(0, 1.0 / self.epsilon, weights.shape)
        return (weights + noise).tolist()

    def submit(self, weights: np.ndarray) -> None:
        noisy = self.local_update(weights)
        encoded = encode_vector(noisy)
        self.aggregator.submit_shares(self.client_id, encoded)

    def result(self) -> list[float]:
        return self.aggregator.aggregate()
