from ncs.anchoring.merkle import merkle_root

def test_merkle_root_deterministic():
    hashes = ["aa" * 32, "bb" * 32, "cc" * 32]
    assert merkle_root(hashes) == merkle_root(hashes)

def test_merkle_root_changes_on_tamper():
    hashes = ["aa" * 32, "bb" * 32]
    tampered = ["aa" * 32, "dd" * 32]
    assert merkle_root(hashes) != merkle_root(tampered)
