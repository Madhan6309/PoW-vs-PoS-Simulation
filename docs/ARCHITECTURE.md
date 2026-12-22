# System Architecture

## High-Level Overview

The application is a modular, single-process Python + Streamlit educational simulator. Both Proof of Work (PoW) and Proof of Stake (PoS) operate on the **same shared in-memory `Blockchain`** stored in Streamlit `session_state`.

```mermaid
flowchart TD
    User["User (Desktop or Mobile Browser)"] --> Entry["app.py (st.navigation & startup)"]
    Entry --> Theme["ui/theme.py (CSS & chain_strip)"]
    Entry --> State["ui/state.py (session_state init)"]
    Entry --> Pages["ui/ (6 Streamlit Pages)"]

    Pages --> Home["home.py"]
    Pages --> PowUI["pow_page.py"]
    Pages --> PosUI["pos_page.py"]
    Pages --> CompUI["comparison.py"]
    Pages --> ExpUI["explorer.py"]
    Pages --> AboutUI["about.py"]

    PowUI --> PoW["simulations/proof_of_work.py"]
    PosUI --> PoS["simulations/proof_of_stake.py"]
    CompUI --> PoW
    CompUI --> PoS
    CompUI --> Helpers["utils/helpers.py"]
    ExpUI --> Helpers
    PosUI --> Helpers
    PowUI --> Helpers

    PoW --> Core["core/blockchain.py (Block, Blockchain)"]
    PoS --> Core
    ExpUI --> Core
    State --> Core
    State --> PoS
```

## Module Responsibilities

| Layer | File | Responsibility |
| --- | --- | --- |
| Entry | `app.py` | Page config, initializes `session_state`, applies dark theme, configures 6-page `st.navigation`. |
| Core | `core/blockchain.py` | `Block` dataclass (canonical sorted JSON SHA-256 hash), `Blockchain` chain integrity checks, strict non-`bool` integer & 64-char hex validation, bounded `validate_transaction_json()`. |
| Simulation | `simulations/proof_of_work.py` | `ProofOfWork` miner (`difficulty` 1–5, bounded `max_attempts` and finite `max_seconds`), captures `sample_attempts` for learning. |
| Simulation | `simulations/proof_of_stake.py` | `Validator` validation (printable name, finite stake bounds), seedable `ProofOfStake` with `math.fsum`, probability calculation, and copy-isolated `history`. |
| Helpers | `utils/helpers.py` | `parse_transactions`, `escape_markdown`, bounded `filter_blocks` (`MAX_SEARCH_LENGTH = 128`), finite/non-`bool` `energy_joules`. |
| UI | `ui/*.py` | Six interactive pages, shared dark responsive styling, and session-state management. |
| Tests | `tests/*.py` | Unit, reliability, security regression, and Streamlit `AppTest` checks. |

## Session State Layout

| Key | Type | Purpose |
| --- | --- | --- |
| `chain` | `Blockchain` | Shared chain starting at genesis block `0`. |
| `pos` | `ProofOfStake` | Registered validators, seedable RNG, validation history. |
| `pow_results` | `list[MiningResult]` | Mining runs performed on the shared chain. |
| `pos_results` | `list[ValidationResult]` | Validation runs performed on the shared chain. |
| `block_records` | `dict[str, dict]` | Maps `block.current_hash` to consensus type and validator name. |
| `benchmark` | `tuple[list, list]` | Optional throwaway-chain benchmark results (never modifies `chain`). |

## Security Boundaries & Dependency Advisory Note

- **No unsafe primitives:** No `eval()`, `exec()`, `pickle`, `subprocess`, `os.system`, or shell execution.
- **Bounded resources:** Max 20 transactions × 200 chars; JSON validation capped at 8,192 bytes and 4 nesting levels; validator names ≤ 50 printable chars; finite stake ≤ `1e12`; mining difficulty 1–5, 20M max attempts, 60 s default timeout; explorer search ≤ 128 chars.
- **Randomness caveat:** `ProofOfStake` uses Python's `random.Random` (Mersenne Twister) for educational determinism/testing—not cryptographic randomness.
- **Pillow dependency advisory note:** Pillow is a **transitive dependency** of Streamlit; this application does not open, parse, or process user-uploaded images directly.
  - Public advisories note Pillow `13.0.0` (Oct 2026) fixed multiple `< 13.0.0` CVEs (e.g., `CVE-2026-112900`, `CVE-2026-112406`, `CVE-2026-96639`, `CVE-2026-96641`), while subsequent advisory `CVE-2026-137940` (`ImageMath`) affects Pillow through `13.1.0`.
  - In the tested local Python `3.11.0` environment, global `pillow==12.3.0` was present. No blind upgrade/downgrade was forced. Because this app exposes no image-upload or `ImageMath`/EPS/PDF paths, direct reachability from app code is not expected—however, this repository **must not be claimed vulnerability-free**. Check your deployment lockfile and update Pillow once patched versions are validated by Streamlit.
