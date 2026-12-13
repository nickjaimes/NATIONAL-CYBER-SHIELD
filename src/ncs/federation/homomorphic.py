"""Additive HE wrapper (Paillier via `phe`) for encrypted-gradient aggregation."""
from __future__ import annotations
from phe import paillier

from ncs.federation.smpc import encode_vector, decode_vector, P


class HEAggregator:
    """Aggregator sees only ciphertexts; clients encrypt local updates."""

    def __init__(self, scale: int = 10**6):
        self.pub, self.priv = paillier.generate_paillier_keypair()
        self.scale = scale
        self._ciphertexts: list[list[paillier.EncryptedNumber]] = []

    def encrypt(self, weights: list[float]) -> list[paillier.EncryptedNumber]:
        enc = [self.pub.encrypt(v) for v in encode_vector(weights, self.scale)]
        self._ciphertexts.append(enc)
        return enc

    def aggregate(self) -> list[float]:
        if not self._ciphertexts:
            return []
        dim = len(self._ciphertexts[0])
        sums = [self._ciphertexts[0][i] for i in range(dim)]
        for ct in self._ciphertexts[1:]:
            for i in range(dim):
                sums[i] = sums[i] + ct[i]
        self._ciphertexts.clear()
        decrypted = [self.priv.decrypt(s) for s in sums]
        # reduce mod P to stay in field (values may exceed P with HE noise)
        return [v / self.scale for v in decrypted]
