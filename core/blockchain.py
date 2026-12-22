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
MAX_TRANSACTION_JSON_BYTES = 8_192
MAX_JSON_DEPTH = 4
_HEX_CHARS = frozenset("0123456789abcdef")


def _is_non_negative_int(value) -> bool:
    # bool is a subclass of int, so exclude it explicitly.
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _is_sha256_hex(value) -> bool:
    return (isinstance(value, str) and len(value) == 64
            and all(ch in _HEX_CHARS for ch in value))


def _check_json_depth(value, depth: int = 0) -> None:
    if depth > MAX_JSON_DEPTH:
        raise BlockchainError(
            f"Transaction JSON nesting cannot exceed {MAX_JSON_DEPTH} levels.")
    if isinstance(value, dict):
        for item in value.values():
            _check_json_depth(item, depth + 1)
    elif isinstance(value, list):
        for item in value:
            _check_json_depth(item, depth + 1)


def validate_transaction_json(raw: str) -> list[str]:
    """Safely parse and validate a JSON array of transaction strings."""
    if not isinstance(raw, str) or not raw.strip():
        raise BlockchainError("Transaction JSON must be non-empty text.")
    if len(raw.encode("utf-8", errors="replace")) > MAX_TRANSACTION_JSON_BYTES:
        raise BlockchainError(
            f"Transaction JSON cannot exceed {MAX_TRANSACTION_JSON_BYTES} bytes.")
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as error:
        raise BlockchainError("Transaction JSON is malformed.") from error
    _check_json_depth(parsed)
    return _clean_transactions(parsed)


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
        if not _is_non_negative_int(self.index):
            raise BlockchainError("Index must be a non-negative integer.")
        if not _is_non_negative_int(self.nonce):
            raise BlockchainError("Nonce must be a non-negative integer.")
        if not _is_sha256_hex(self.previous_hash):
            raise BlockchainError(
                "Previous hash must be a 64-character lowercase hex string.")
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
        if not _is_sha256_hex(block.current_hash):
            raise BlockchainError("Current hash must be a 64-character lowercase hex string.")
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
            if not _is_sha256_hex(block.current_hash):
                found.append("Stored hash format is invalid.")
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
