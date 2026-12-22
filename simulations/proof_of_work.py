"""Proof of Work: search for a nonce whose SHA-256 block hash starts with zeros.

Each extra leading hex zero makes the expected work about 16 times larger.
Educational model: one miner, no network and no difficulty adjustment.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from core.blockchain import Block, Blockchain, BlockchainError

MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 5  # keeps the web app responsive on small cloud servers
DEFAULT_MAX_ATTEMPTS = 20_000_000
DEFAULT_MAX_SECONDS = 60.0
SAMPLE_ATTEMPT_LIMIT = 5


class MiningError(RuntimeError):
    """Raised when no valid hash is found within the attempt or time limit."""


@dataclass(frozen=True)
class MiningResult:
    """Everything the interface needs to report one mining run."""

    block: Block  # the copy stored in the chain
    nonce: int
    hash: str
    difficulty: int
    attempts: int
    duration_seconds: float
    sample_attempts: tuple[tuple[int, str], ...] = ()

    @property
    def hashes_per_second(self) -> float:
        if self.duration_seconds <= 0:
            return 0.0
        return self.attempts / self.duration_seconds


def _is_positive_int(value) -> bool:
    # bool is a subclass of int, so exclude it explicitly.
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


class ProofOfWork:
    def __init__(self, difficulty: int = 3,
                 max_attempts: int = DEFAULT_MAX_ATTEMPTS,
                 max_seconds: float = DEFAULT_MAX_SECONDS) -> None:
        if (not _is_positive_int(difficulty)
                or not MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY):
            raise ValueError(
                f"Difficulty must be a whole number from "
                f"{MIN_DIFFICULTY} to {MAX_DIFFICULTY}.")
        if not _is_positive_int(max_attempts):
            raise ValueError("max_attempts must be a positive whole number.")
        if (isinstance(max_seconds, bool)
                or not isinstance(max_seconds, (int, float))
                or not math.isfinite(max_seconds)
                or max_seconds <= 0):
            raise ValueError("max_seconds must be a finite number above zero.")
        self.max_seconds = max_seconds
        self.difficulty = difficulty
        self.max_attempts = max_attempts

    @property
    def target_prefix(self) -> str:
        return "0" * self.difficulty

    def is_valid_proof(self, block: Block) -> bool:
        """True if the stored hash is genuine and meets the difficulty."""
        return (block.has_valid_hash()
                and block.current_hash.startswith(self.target_prefix))

    def mine(self, chain: Blockchain, transactions) -> MiningResult:
        """Mine a block for these transactions and add it to the chain."""
        if not chain.verify().is_valid:
            raise BlockchainError("Chain is corrupted; mining was not started.")
        block = chain.create_block(transactions, "PoW")

        start = time.perf_counter()
        samples: list[tuple[int, str]] = []
        for nonce in range(self.max_attempts):
            # Check the clock only now and then to keep the loop fast.
            if (nonce and nonce % 4096 == 0
                    and time.perf_counter() - start > self.max_seconds):
                raise MiningError(
                    f"Mining stopped after {self.max_seconds:g} seconds. "
                    "Try again or lower the difficulty.")
            block.nonce = nonce
            digest = block.compute_hash()
            if len(samples) < SAMPLE_ATTEMPT_LIMIT:
                samples.append((nonce, digest))
            if digest.startswith(self.target_prefix):
                duration = time.perf_counter() - start
                if not samples or samples[-1][0] != nonce:
                    samples.append((nonce, digest))
                block.current_hash = digest  # finalize with the winning hash
                stored = chain.add_block(block)
                return MiningResult(stored, nonce, digest, self.difficulty,
                                    nonce + 1, duration, tuple(samples))
        raise MiningError(
            f"No valid hash in {self.max_attempts:,} attempts. "
            "Lower the difficulty or raise the limit.")
