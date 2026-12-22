"""Tests for simulations.proof_of_work."""
import pytest

from core.blockchain import Blockchain, BlockchainError
from simulations.proof_of_work import MiningError, ProofOfWork


@pytest.mark.parametrize("difficulty", [1, 2, 3])
def test_successful_mining(difficulty):
    chain = Blockchain()
    result = ProofOfWork(difficulty).mine(chain, ["A pays B 5"])
    assert result.hash.startswith("0" * difficulty)
    assert result.difficulty == difficulty
    assert result.duration_seconds >= 0
    assert chain.last_block is result.block


@pytest.mark.parametrize("bad", [0, -1, 6, 2.5, "3", None, True])
def test_invalid_difficulty(bad):
    with pytest.raises(ValueError):
        ProofOfWork(bad)


@pytest.mark.parametrize("bad", [0, -5, 1.5, True])
def test_invalid_max_attempts(bad):
    with pytest.raises(ValueError):
        ProofOfWork(1, max_attempts=bad)


def test_attempt_count_is_first_winning_nonce():
    pow_ = ProofOfWork(2)
    result = pow_.mine(Blockchain(), ["x"])
    assert result.attempts == result.nonce + 1
    block = result.block
    for nonce in range(result.nonce):  # no earlier nonce should have won
        block.nonce = nonce
        assert not block.compute_hash().startswith("00")


def test_hash_correctness():
    pow_ = ProofOfWork(2)
    result = pow_.mine(Blockchain(), ["x"])
    assert result.hash == result.block.current_hash
    assert result.hash == result.block.compute_hash()
    assert pow_.is_valid_proof(result.block)


def test_chain_integrity_after_mining():
    chain = Blockchain()
    pow_ = ProofOfWork(2)
    first = pow_.mine(chain, ["one"])
    second = pow_.mine(chain, ["two"])
    assert second.block.previous_hash == first.hash
    assert len(chain.blocks) == 3 and chain.verify().is_valid
    chain.blocks[1].transactions[0] = "changed"
    assert not chain.verify().is_valid
    assert not pow_.is_valid_proof(chain.blocks[1])


def test_attempt_limit_leaves_chain_unchanged():
    chain = Blockchain()
    with pytest.raises(MiningError):
        # One try at difficulty 5 succeeds about once in a million.
        ProofOfWork(5, max_attempts=1).mine(chain, ["fixed"])
    assert len(chain.blocks) == 1


def test_corrupted_chain_is_not_mined():
    chain = Blockchain()
    chain.blocks[0].nonce = 1
    with pytest.raises(BlockchainError):
        ProofOfWork(1).mine(chain, ["x"])


def test_invalid_transactions():
    with pytest.raises(BlockchainError):
        ProofOfWork(1).mine(Blockchain(), [])


@pytest.mark.parametrize("bad", [0, -1, True, False, float("nan"), float("inf"), "5", None])
def test_invalid_max_seconds(bad):
    with pytest.raises(ValueError):
        ProofOfWork(1, max_seconds=bad)


def test_sample_attempts_recorded():
    result = ProofOfWork(2).mine(Blockchain(), ["sample"])
    assert result.sample_attempts
    assert result.sample_attempts[-1] == (result.nonce, result.hash)
    assert result.sample_attempts[0][0] == 0
