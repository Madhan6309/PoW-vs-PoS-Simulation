import pytest

from core.blockchain import Blockchain
from simulations.proof_of_work import ProofOfWork
from utils.helpers import MAX_SEARCH_LENGTH, energy_joules, filter_blocks


def test_energy():
    assert energy_joules(10, 50, 2) == 1000
    for args in ((1, -1, 1), (True, 10, 1), (1, float("nan"), 1), (1, 10, float("inf"))):
        with pytest.raises(ValueError):
            energy_joules(*args)


def test_filter_blocks():
    chain = Blockchain()
    block = ProofOfWork(1).mine(chain, ["x"]).block
    assert filter_blocks(chain.blocks, "1") == [block]
    assert block in filter_blocks(chain.blocks, block.current_hash.upper())
    assert filter_blocks(chain.blocks, mechanism="PoW") == [block]
    assert filter_blocks(chain.blocks, "zzz") == []
    assert len(filter_blocks(chain.blocks)) == 2
    with pytest.raises(ValueError, match="cannot exceed"):
        filter_blocks(chain.blocks, "a" * (MAX_SEARCH_LENGTH + 1))
