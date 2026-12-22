"""Shared helper functions."""
import math
import re

MAX_SEARCH_LENGTH = 128


def parse_transactions(text: str) -> list[str]:
    """One transaction per non-blank line."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def escape_markdown(text: str) -> str:
    """Stop user-entered text being read as Markdown or HTML."""
    return re.sub(r"([\\`*_{}\[\]<>()#+\-.!|~$:])", r"\\\1", text)


def energy_joules(devices: int, watts: float, seconds: float) -> float:
    """Illustrative estimate only: devices x watts x seconds."""
    for name, value in (("devices", devices), ("watts", watts),
                        ("seconds", seconds)):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value)):
            raise ValueError(f"{name} must be a finite number.")
    if devices < 0 or watts < 0 or seconds < 0:
        raise ValueError("Energy inputs cannot be negative.")
    return devices * watts * seconds


def filter_blocks(blocks, query: str = "", mechanism: str = "All") -> list:
    """Short digit queries match the index; anything else matches the hash."""
    query = query.strip().lower()
    if len(query) > MAX_SEARCH_LENGTH:
        raise ValueError(
            f"Search query cannot exceed {MAX_SEARCH_LENGTH} characters.")
    found = []
    for block in blocks:
        if mechanism != "All" and block.consensus_mechanism != mechanism:
            continue
        if query.isdigit() and len(query) <= 6:
            if block.index != int(query):
                continue
        elif query not in block.current_hash:
            continue
        found.append(block)
    return found
