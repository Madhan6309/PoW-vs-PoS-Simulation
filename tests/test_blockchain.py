"""Tests for core.blockchain."""
import hashlib
import json

import pytest

from core.blockchain import (
    GENESIS_PREVIOUS_HASH,
    MAX_JSON_DEPTH,
    MAX_TRANSACTION_JSON_BYTES,
    Block,
    Blockchain,
    BlockchainError,
    validate_transaction_json,
)


def add(chain, text="A pays B 5", mechanism="PoW"):
    block = chain.create_block([text], mechanism)
    block.finalize()
    return chain.add_block(block)


@pytest.fixture
def chain():
    c = Blockchain()
    add(c, "A pays B 5")
    add(c, "B pays C 2", "PoS")
    return c


def test_genesis_block():
    c = Blockchain()
    genesis = c.blocks[0]
    assert len(c.blocks) == 1
    assert (genesis.index, genesis.consensus_mechanism) == (0, "Genesis")
    assert genesis.previous_hash == GENESIS_PREVIOUS_HASH
    assert genesis.has_valid_hash() and c.verify().is_valid


def test_block_addition(chain):
    assert [b.index for b in chain.blocks] == [0, 1, 2]
    assert chain.last_block.transactions == ["B pays C 2"]


def test_hash_generation_matches_sha256():
    block = Block(1, ["x"], "0" * 64, "PoW", nonce=7, timestamp="t")
    raw = json.dumps({"index": 1, "timestamp": "t", "transactions": ["x"],
                      "previous_hash": "0" * 64, "nonce": 7,
                      "consensus_mechanism": "PoW"},
                     sort_keys=True, separators=(",", ":"))
    assert block.compute_hash() == hashlib.sha256(raw.encode()).hexdigest()
    first = block.compute_hash()
    block.nonce = 8
    assert block.compute_hash() != first


def test_previous_hash_linking(chain):
    for earlier, later in zip(chain.blocks, chain.blocks[1:]):
        assert later.previous_hash == earlier.current_hash


def test_valid_chain_verification(chain):
    result = chain.verify()
    assert result.is_valid and result.errors == {}


def test_modified_transaction_detected(chain):
    chain.blocks[1].transactions[0] = "A pays B 500"
    assert not chain.verify().is_valid
    assert 1 in chain.verify().errors


def test_rehashed_tampered_block_breaks_next_link(chain):
    chain.blocks[1].transactions[0] = "A pays B 500"
    chain.blocks[1].finalize()
    assert chain.verify().errors == {2: ["Previous hash link is broken."]}


def test_modified_previous_hash_detected(chain):
    chain.blocks[2].previous_hash = "f" * 64
    assert "Previous hash link is broken." in chain.verify().errors[2]


def test_unfinalized_block_rejected():
    c = Blockchain()
    with pytest.raises(BlockchainError, match="not finalized"):
        c.add_block(c.create_block(["x"], "PoW"))


def test_block_edited_after_finalizing_rejected():
    c = Blockchain()
    block = c.create_block(["x"], "PoW")
    block.finalize()
    block.nonce += 1
    with pytest.raises(BlockchainError, match="changed"):
        c.add_block(block)


def test_stale_block_rejected():
    c = Blockchain()
    stale = c.create_block(["x"], "PoW")
    stale.finalize()
    add(c)
    with pytest.raises(BlockchainError):
        c.add_block(stale)


def test_stored_block_is_a_copy():
    c = Blockchain()
    block = c.create_block(["x"], "PoW")
    block.finalize()
    c.add_block(block)
    block.transactions.append("sneaky")
    assert c.verify().is_valid


def test_corrupted_chain_cannot_be_extended(chain):
    chain.blocks[1].nonce = 99
    with pytest.raises(BlockchainError, match="corrupted"):
        add(chain)


@pytest.mark.parametrize("bad", [[], [""], ["   "], [5], "text", None])
def test_invalid_transactions_rejected(bad):
    with pytest.raises(BlockchainError):
        Blockchain().create_block(bad, "PoW")


def test_invalid_mechanism_rejected():
    with pytest.raises(BlockchainError):
        Blockchain().create_block(["x"], "PoA")


@pytest.mark.parametrize("field,bad", [
    ("index", True),
    ("nonce", False),
    ("previous_hash", "not-a-hex-hash"),
    ("previous_hash", "A" * 64),
    ("previous_hash", "0" * 63),
])
def test_strict_block_field_validation(field, bad):
    fields = {"index": 1, "transactions": ["x"], "previous_hash": "0" * 64,
              "consensus_mechanism": "PoW", field: bad}
    with pytest.raises(BlockchainError):
        Block(**fields)


def test_add_block_rejects_malformed_current_hash():
    chain = Blockchain()
    block = chain.create_block(["x"], "PoW")
    block.current_hash = "Z" * 64
    with pytest.raises(BlockchainError, match="64-character"):
        chain.add_block(block)


def test_verify_flags_malformed_hash_format(chain):
    chain.blocks[1].current_hash = "bad-hash"
    assert "Stored hash format is invalid." in chain.verify().errors[1]


def test_validate_transaction_json():
    assert validate_transaction_json('["Alice pays Bob 5"]') == ["Alice pays Bob 5"]
    deep = "[" * (MAX_JSON_DEPTH + 1) + "]" * (MAX_JSON_DEPTH + 1)
    huge = json.dumps(["x" * MAX_TRANSACTION_JSON_BYTES])
    for bad in ("", "{bad", "{}", deep, huge, '[""]'):
        with pytest.raises(BlockchainError):
            validate_transaction_json(bad)
