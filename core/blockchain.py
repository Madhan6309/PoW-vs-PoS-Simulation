"""Core blockchain: Block and Blockchain classes.

Educational model only. SHA-256 links make edits *detectable*; without
consensus between many nodes they do not make edits impossible.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime

GENESIS_PREVIOUS_HASH = "0" * 64
GENESIS_MECHANISM = "Genesis"
MECHANISMS = ("PoW", "PoS")
# Every mining attempt re-hashes all transactions, so their size is limited.
MAX_TRANSACTIONS = 20
MAX_TRANSACTION_LENGTH = 200


class BlockchainError(ValueError):
    """Raised when a block or operation would break the chain's rules."""


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _clean_transactions(transactions) -> list[str]:
    """Validate transactions and return a private copy of the list."""
    if not isinstance(transactions, (list, tuple)) or not transactions:
        raise BlockchainError("Add at least one transaction, as a list of text.")
    if len(transactions) > MAX_TRANSACTIONS:
        raise BlockchainError(
            f"A block holds at most {MAX_TRANSACTIONS} transactions.")
    if not all(isinstance(t, str) and t.strip() for t in transactions):
        raise BlockchainError("Each transaction must be non-empty text.")
    if any(len(t) > MAX_TRANSACTION_LENGTH for t in transactions):
        raise BlockchainError(
            f"Keep each transaction to {MAX_TRANSACTION_LENGTH} characters.")
    try:
        "".join(transactions).encode("utf-8")
    except UnicodeEncodeError as error:
        raise BlockchainError("A transaction has an invalid character.") from error
    return list(transactions)


@dataclass
class Block:
    """One block. It stays unfinalized (empty hash) until finalize() is called."""

    index: int
    transactions: list[str]
    previous_hash: str
    consensus_mechanism: str
    nonce: int = 0
    timestamp: str = field(default_factory=_utc_now)
    current_hash: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.index, int) or self.index < 0:
            raise BlockchainError("Index must be a non-negative integer.")
        if not isinstance(self.nonce, int) or self.nonce < 0:
            raise BlockchainError("Nonce must be a non-negative integer.")
        if self.consensus_mechanism not in (*MECHANISMS, GENESIS_MECHANISM):
            raise BlockchainError(
                f"Unknown consensus mechanism: {self.consensus_mechanism!r}")
        self.transactions = _clean_transactions(self.transactions)

    def compute_hash(self) -> str:
        """SHA-256 of every field except current_hash, in a fixed order."""
        payload = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "transactions": self.transactions,
                "previous_hash": self.previous_hash,
                "nonce": self.nonce,
                "consensus_mechanism": self.consensus_mechanism,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def finalize(self) -> str:
        """Seal the block. Call after the nonce is settled."""
        self.current_hash = self.compute_hash()
        return self.current_hash

    def has_valid_hash(self) -> bool:
        return self.current_hash == self.compute_hash()


@dataclass(frozen=True)
class ValidationResult:
    """Outcome of an integrity check; errors are keyed by block position."""

    errors: dict[int, list[str]]

    @property
    def is_valid(self) -> bool:
        return not self.errors


class Blockchain:
    """An in-memory chain that always begins with a genesis block."""

    def __init__(self) -> None:
        genesis = Block(0, ["Genesis block"], GENESIS_PREVIOUS_HASH,
                        GENESIS_MECHANISM)
        genesis.finalize()
        self.blocks: list[Block] = [genesis]

    @property
    def last_block(self) -> Block:
        return self.blocks[-1]

    def create_block(self, transactions, consensus_mechanism: str) -> Block:
        """Build an unfinalized candidate that links to the current tip."""
        if consensus_mechanism not in MECHANISMS:
            raise BlockchainError("Mechanism must be 'PoW' or 'PoS'.")
        return Block(len(self.blocks), transactions,
                     self.last_block.current_hash, consensus_mechanism)

    def add_block(self, block: Block) -> Block:
        """Append a finalized block and return the stored copy."""
        if not isinstance(block, Block):
            raise BlockchainError("Only Block objects can be added.")
        if not self.verify().is_valid:
            raise BlockchainError("Chain is corrupted; refusing to extend it.")
        if not block.current_hash:
            raise BlockchainError("Block is not finalized.")
        if not block.has_valid_hash():
            raise BlockchainError("Block changed after it was finalized.")
        if block.index != len(self.blocks):
            raise BlockchainError("Block index is out of sequence.")
        if block.previous_hash != self.last_block.current_hash:
            raise BlockchainError("Previous hash does not match the chain tip.")
        if block.consensus_mechanism not in MECHANISMS:
            raise BlockchainError("Only one genesis block is allowed.")
        # Copy, so later changes to the caller's object cannot alter history.
        stored = Block(**{**vars(block),
                          "transactions": list(block.transactions)})
        self.blocks.append(stored)
        return stored

    def verify(self) -> ValidationResult:
        """Check every hash, index and link without changing anything."""
        errors: dict[int, list[str]] = {}
        if not self.blocks:
            return ValidationResult({0: ["Genesis block is missing."]})
        for position, block in enumerate(self.blocks):
            found = []
            if block.index != position:
                found.append("Index is out of sequence.")
            try:
                if not block.has_valid_hash():
                    found.append("Stored hash does not match block data.")
            except (TypeError, ValueError):
                found.append("Block data cannot be hashed.")
            expected = (self.blocks[position - 1].current_hash
                        if position else GENESIS_PREVIOUS_HASH)
            if block.previous_hash != expected:
                found.append("Previous hash link is broken.")
            if (block.consensus_mechanism == GENESIS_MECHANISM) != (position == 0):
                found.append("Genesis block is missing or misplaced.")
            if found:
                errors[position] = found
        return ValidationResult(errors)
