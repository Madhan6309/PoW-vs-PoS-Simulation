"""Tests for simulations.proof_of_stake."""
import random
from collections import Counter

import pytest

from core.blockchain import Blockchain, BlockchainError
from simulations.proof_of_stake import NoValidatorsError, ProofOfStake
from simulations.proof_of_work import ProofOfWork


@pytest.fixture
def pos():
    p = ProofOfStake(rng=random.Random(42))
    p.register("Alice", 60)
    p.register("Bob", 30)
    p.register("Carol", 10)
    return p


def test_registration(pos):
    assert [v.name for v in pos.validators] == ["Alice", "Bob", "Carol"]
    assert pos.total_stake == 100
    assert pos.register("  Dan ", 5).name == "Dan"


@pytest.mark.parametrize(
    "stake", [0, -1, float("nan"), float("inf"), 1e13, "10", None, True])
def test_invalid_stake(stake):
    pos = ProofOfStake()
    with pytest.raises(ValueError):
        pos.register("Eve", stake)
    assert pos.validators == []


@pytest.mark.parametrize("name", ["", "   ", None, 7])
def test_invalid_name(name):
    with pytest.raises(ValueError):
        ProofOfStake().register(name, 10)


def test_duplicate_name_rejected(pos):
    with pytest.raises(ValueError, match="already"):
        pos.register("alice", 5)
    assert pos.total_stake == 100


def test_empty_validators():
    pos, chain = ProofOfStake(), Blockchain()
    assert pos.probabilities() == {} and pos.total_stake == 0
    with pytest.raises(NoValidatorsError):
        pos.select_validator()
    with pytest.raises(NoValidatorsError):
        pos.validate_block(chain, ["x"])
    assert len(chain.blocks) == 1


def test_weighted_selection(pos):
    rounds = 20_000
    counts = Counter(pos.select_validator().name for _ in range(rounds))
    for name, expected in pos.probabilities().items():
        assert counts[name] / rounds == pytest.approx(expected, abs=0.015)


def test_probabilities(pos):
    assert pos.probabilities() == pytest.approx(
        {"Alice": 0.6, "Bob": 0.3, "Carol": 0.1})
    assert sum(pos.probabilities().values()) == pytest.approx(1)


def test_validation_result(pos):
    chain = Blockchain()
    result = pos.validate_block(chain, ["A pays B 5"])
    assert result.validator in pos.validators
    assert result.selection_probability == pytest.approx(
        result.validator.stake / 100)
    assert result.total_stake == 100
    assert result.duration_seconds >= 0 and result.is_valid
    assert result.block.consensus_mechanism == "PoS"
    assert chain.last_block is result.block


def test_integrity_with_mixed_chain(pos):
    chain = Blockchain()
    mined = ProofOfWork(1).mine(chain, ["one"])
    staked = pos.validate_block(chain, ["two"])
    assert staked.block.previous_hash == mined.hash
    assert staked.block.has_valid_hash() and chain.verify().is_valid
    chain.blocks[2].transactions[0] = "changed"
    assert not chain.verify().is_valid


def test_corrupted_chain_rejected(pos):
    chain = Blockchain()
    chain.blocks[0].nonce = 1
    with pytest.raises(BlockchainError):
        pos.validate_block(chain, ["x"])
    assert len(chain.blocks) == 1


def test_invalid_transactions(pos):
    with pytest.raises(BlockchainError):
        pos.validate_block(Blockchain(), [])


def test_selection_history_and_copy_isolation(pos):
    chain = Blockchain()
    first = pos.validate_block(chain, ["one"])
    second = pos.validate_block(chain, ["two"])
    history = pos.history
    assert history == [first, second]
    history.clear()
    assert len(pos.history) == 2


def test_seeded_selection_reproducible():
    def run_once():
        p = ProofOfStake(rng=random.Random(123))
        p.register("Alice", 70)
        p.register("Bob", 30)
        return [p.select_validator().name for _ in range(10)]
    assert run_once() == run_once()


def test_large_valid_boundary_stake():
    pos = ProofOfStake(rng=random.Random(1))
    pos.register("Whale", 1e12)
    pos.register("Minnow", 1.0)
    assert pos.total_stake == 1e12 + 1.0
    assert pos.probabilities()["Whale"] > 0.999999999
