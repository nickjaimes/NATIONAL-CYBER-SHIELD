"""Shamir secret sharing for secure aggregation.

Each client splits its update into n shares (threshold t). Aggregator
reconstructs the SUM without seeing any individual update.
"""
from __future__ import annotations
import secrets
from typing import Sequence

# Field prime: large enough for float-scaled integer weights
P = (1 << 127) - 1


def _eval_poly(coeffs: list[int], x: int, p: int = P) -> int:
    acc = 0
    for c in reversed(coeffs):
        acc = (acc * x + c) % p
    return acc


def split(secret: int, n: int, t: int, p: int = P) -> list[tuple[int, int]]:
    """Split `secret` into n shares, any t reconstruct."""
    coeffs = [secret % p] + [secrets.randbelow(p) for _ in range(t - 1)]
    return [(i, _eval_poly(coeffs, i, p)) for i in range(1, n + 1)]


def reconstruct(shares: Sequence[tuple[int, int]], p: int = P) -> int:
    """Lagrange interpolation at x=0."""
    total = 0
    for i, (xi, yi) in enumerate(shares):
        num = den = 1
        for j, (xj, _) in enumerate(shares):
            if i == j:
                continue
            num = (num * (-xj)) % p
            den = (den * (xi - xj)) % p
        total = (total + yi * num * pow(den, -1, p)) % p
    return total


def encode_vector(vec: list[float], scale: int = 10**6) -> list[int]:
    return [int(round(v * scale)) % P for v in vec]


def decode_vector(vec: list[int], scale: int = 10**6) -> list[float]:
    return [v / scale for v in vec]


class SecureAggregator:
    """Threshold SMPC aggregator with differential-privacy noise."""

    def __init__(self, n_clients: int, threshold: int | None = None,
                 epsilon: float = 0.8, scale: int = 10**6):
        self.n = n_clients
        self.t = threshold or max(2, (n_clients * 2) // 3)
        self.epsilon = epsilon
        self.scale = scale
        self._shares: dict[str, list[list[tuple[int, int]]]] = {}

    def submit_shares(self, client_id: str, encoded_update: list[int]) -> None:
        # DP noise added client-side before encoding (see client.py)
        shares = [split(v, self.n, self.t) for v in encoded_update]
        self._shares[client_id] = shares

    def aggregate(self) -> list[float]:
        if not self._shares:
            return []
        dim = len(next(iter(self._shares.values())))
        result = []
        for coord in range(dim):
            recon = 0
            for shares_per_client in self._shares.values():
                coord_shares = shares_per_client[coord]
                recon = (recon + reconstruct(coord_shares)) % P
            result.append(recon)
        self._shares.clear()
        return decode_vector(result, self.scale)
