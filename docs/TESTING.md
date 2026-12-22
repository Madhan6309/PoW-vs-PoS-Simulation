# Testing & Quality Assurance

## Test Suite Overview

| File | Coverage Area |
| --- | --- |
| `tests/test_blockchain.py` | Genesis block, SHA-256 hash consistency, previous-hash links, tamper/rehash detection, copy isolation, `bool` rejection, 64-char hex validation, bounded `validate_transaction_json`. |
| `tests/test_proof_of_work.py` | Difficulty `1..3` mining, invalid difficulty/attempts/`max_seconds` (`bool`, `NaN`, `inf`), winning nonce order, `sample_attempts`, attempt limit leaves chain unchanged, corrupted chain guard. |
| `tests/test_proof_of_stake.py` | Registration, invalid/non-finite/oversized stake, invalid/duplicate names, empty validators, 20,000-round weighted distribution, `history` copy isolation, seeded reproducibility, boundary `1e12` stake. |
| `tests/test_helpers.py` | `energy_joules` negative/`bool`/`NaN`/`inf` checks, `filter_blocks` index/hash/mechanism filters & `MAX_SEARCH_LENGTH`. |
| `tests/test_reliability.py` | Structural damage reporting, tx length/count/UTF-8 limits, mining timeout guard, unprintable validator names. |
| `tests/test_app.py` | End-to-end Streamlit `AppTest` across all 6 pages, mining, validation, charts, throwaway benchmark, explorer search/filter/tamper copy, error messages. |

## How to Run Full Tests

Install dev dependencies in your virtual environment:

```powershell
python -m pip install -r requirements-dev.txt
pytest
pytest --cov --cov-report=term-missing
python -m pip check
```

## Actual Verification Results (Current Environment)

Environment: **Windows, Python `3.11.0`**, `streamlit==1.61.1`, `pandas==3.0.5`, `plotly==6.9.0`, `pillow==12.3.0`.

| Check | Command / Scope | Actual Result |
| --- | --- | --- |
| Python bytecode compile | `python -m compileall -q core simulations ui utils tests app.py` | **PASS** (exit code `0`) |
| Stages 2–4 core/sim/helper smoke checks | Direct Python assertions on `core`, `simulations`, `utils` | **PASS** (`ALL_STAGE_2_TO_4_SMOKE_CHECKS_PASSED`) |
| Streamlit `AppTest` smoke check | All 6 pages, empty comparison chart, PoW mining + sample attempts table, PoS validation + metric formatting, 6 comparison charts, Explorer search/filter/integrity/tamper copy | **PASS** (`ALL_APPTEST_SMOKE_CHECKS_PASSED`; *first cold-import run timed out at 30 s, warm run started in `1.61 s`*) |
| Static security & secret scan | Non-test `.py`, `.toml`, `.txt`, `.md` checked for `eval(`, `exec(`, `pickle`, `subprocess`, `os.system`, `yaml.load`, secrets/keys | **PASS** (0 unsafe calls, 0 secrets found) |
| Full `pytest` / `--cov` run | Requires `pytest` and `pytest-cov` (`requirements-dev.txt`) | **Not run yet** — `pytest` is not installed in global Python `3.11.0` |
| Docker build & container startup | Requires Docker Desktop | **Not run yet** — `docker` CLI is not installed on this machine |
| Live desktop & mobile browser screenshot check | Visual check on current edited build | **Not run yet** (original Stage 10a screenshots exist in `docs/screenshots/`) |

## Remaining Risk & Dependency Note

- `requirements.txt` pins `streamlit==1.68.0`, `pandas==3.1.2`, `plotly==7.2.0`; local testing ran on `streamlit==1.61.1`, `pandas==3.0.5`, `plotly==6.9.0`.
- **Pillow advisory:** See [ARCHITECTURE.md](ARCHITECTURE.md#security-boundaries--dependency-advisory-note). The app does not process user-uploaded images directly, and this document does not claim zero vulnerabilities.
