"""Edge cases for limits and integrity checks."""
import pytest

from core.blockchain import Block, Blockchain, BlockchainError
from simulations.proof_of_stake import Validator
from simulations.proof_of_work import MiningError, ProofOfWork
from utils.helpers import parse_transactions


@pytest.mark.parametrize("kwargs", [
    {"index": -1}, {"nonce": -1}, {"consensus_mechanism": "other"}])
def test_invalid_block_fields(kwargs):
    fields = {"index": 1, "transactions": ["x"], "previous_hash": "0" * 64,
              "consensus_mechanism": "PoW", **kwargs}
    with pytest.raises(BlockchainError):
        Block(**fields)


def test_transaction_limits():
    chain = Blockchain()
    chain.create_block(["x" * 200] * 20, "PoW")  # exactly at the limits
    for bad in (["x" * 201], ["x"] * 21, ["\ud800"]):
        with pytest.raises(BlockchainError):
            chain.create_block(bad, "PoW")


def test_add_block_rejects_wrong_objects_and_links():
    chain = Blockchain()
    with pytest.raises(BlockchainError):
        chain.add_block("block")
    for index, previous, kind in ((2, chain.last_block.current_hash, "PoW"),
                                  (1, "f" * 64, "PoW"),
                                  (1, chain.last_block.current_hash, "Genesis")):
        block = Block(index, ["x"], previous, kind)
        block.finalize()
        with pytest.raises(BlockchainError):
            chain.add_block(block)
    assert len(chain.blocks) == 1


def test_verify_reports_structural_damage():
    chain = Blockchain()
    chain.blocks[0].index = 3
    chain.blocks[0].transactions = [object()]
    messages = chain.verify().errors[0]
    assert "Index is out of sequence." in messages
    assert "Block data cannot be hashed." in messages
    chain.blocks.clear()
    assert not chain.verify().is_valid


def test_mining_time_limit():
    chain = Blockchain()
    with pytest.raises(MiningError, match="seconds"):
        ProofOfWork(5, max_seconds=1e-9).mine(chain, ["fixed input"])
    assert len(chain.blocks) == 1
    with pytest.raises(ValueError):
        ProofOfWork(1, max_seconds=0)


def test_unprintable_name_and_parsing():
    with pytest.raises(ValueError):
        Validator("a\x00b", 1)
    assert parse_transactions(" a \n\n b ") == ["a", "b"]
