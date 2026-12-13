"""Seed the recovery vault with an initial clean snapshot."""
import os
from ncs.recovery.vault import ImmutableVault

def main():
    v = ImmutableVault(os.getenv("NCS_VAULT_PATH", "./data/vault"))
    h = v.put(b"initial-clean-baseline", "baseline")
    print(f"✔ seeded baseline snapshot: {h}")

if __name__ == "__main__":
    main()
