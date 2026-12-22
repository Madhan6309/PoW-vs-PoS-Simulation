"""Proof of Stake: pick a validator with probability proportional to stake.

Educational model only. It has no cryptographic signatures, slashing or
distributed consensus, and Python's `random` is not secure randomness.
"""
from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass

from core.blockchain import Block, Blockchain, BlockchainError

MAX_STAKE = 1e12  # keeps totals finite and readable
MAX_NAME_LENGTH = 50


class NoValidatorsError(RuntimeError):
    """Raised when validation is attempted with no registered validators."""


@dataclass(frozen=True)
class Validator:
    name: str
    stake: float

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Validator name cannot be empty.")
        name = self.name.strip()
        if len(name) > MAX_NAME_LENGTH or not name.isprintable():
            raise ValueError(
                f"Use a name of up to {MAX_NAME_LENGTH} printable characters.")
        if (isinstance(self.stake, bool)
                or not isinstance(self.stake, (int, float))):
            raise ValueError("Stake must be a number.")
        if (not math.isfinite(self.stake)
                or not 0 < self.stake <= MAX_STAKE):
            raise ValueError(
                f"Stake must be a finite number above zero and at most {MAX_STAKE:,.0f}.")
        # frozen dataclass: normalise through object.__setattr__
        object.__setattr__(self, "name", self.name.strip())
        object.__setattr__(self, "stake", float(self.stake))


@dataclass(frozen=True)
class ValidationResult:
    """Everything the interface needs to report one validation round."""

    block: Block  # the copy stored in the chain
    validator: Validator
    total_stake: float
    selection_probability: float  # 0 to 1, at the time of selection
    duration_seconds: float
    is_valid: bool  # the appended block passed the integrity check


class ProofOfStake:
    def __init__(self, rng: random.Random | None = None) -> None:
        self._validators: dict[str, Validator] = {}
        self._rng = rng or random.Random()  # pass a seeded one for tests
        self._history: list[ValidationResult] = []

    @property
    def history(self) -> list[ValidationResult]:
        """Return a shallow copy of recorded validation rounds."""
        return list(self._history)

    @property
    def validators(self) -> list[Validator]:
        return list(self._validators.values())

    @property
    def total_stake(self) -> float:
        return math.fsum(v.stake for v in self.validators)

    def register(self, name: str, stake: float) -> Validator:
        validator = Validator(name, stake)
        key = validator.name.casefold()
        if key in self._validators:
            raise ValueError(f"'{validator.name}' is already registered.")
        self._validators[key] = validator
        return validator

    def probabilities(self) -> dict[str, float]:
        """Map each validator name to stake / total stake."""
        total = self.total_stake
        return {v.name: v.stake / total for v in self.validators}

    def select_validator(self) -> Validator:
        if not self._validators:
            raise NoValidatorsError("Register at least one validator first.")
        validators = self.validators
        return self._rng.choices(
            validators, weights=[v.stake for v in validators], k=1)[0]

    def validate_block(self, chain: Blockchain,
                       transactions) -> ValidationResult:
        """Select a validator, then add and check a PoS block."""
        if not self._validators:
            raise NoValidatorsError("Register at least one validator first.")
        start = time.perf_counter()
        if not chain.verify().is_valid:
            raise BlockchainError("Chain is corrupted; validation not started.")
        block = chain.create_block(transactions, "PoS")
        validator = self.select_validator()
        block.finalize()
        stored = chain.add_block(block)
        is_valid = chain.verify().is_valid
        duration = time.perf_counter() - start
        result = ValidationResult(
            stored, validator, self.total_stake,
            self.probabilities()[validator.name], duration, is_valid)
        self._history.append(result)
        return result
