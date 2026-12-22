# Proof of Work vs Proof of Stake Simulation

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75)
![License](https://img.shields.io/badge/License-MIT-green)

An interactive, educational blockchain consensus simulator built with Python, Streamlit, Pandas, and Plotly.

> **Repository:** <https://github.com/Madhan6309/PoW-vs-PoS-Simulation>  
> **Author:** [Madhan6309](https://github.com/Madhan6309)

## Overview

**Problem statement:** consensus mechanisms are hard to understand from text alone. Learners need to see how blocks are produced, linked, and verified, and to compare the effort each method needs.

This app lets you mine blocks with **Proof of Work (PoW)**, validate blocks with **Proof of Stake (PoS)**, inspect both on **one shared blockchain**, compare them with interactive Plotly charts, and safely simulate tampering on a copy.

## Objectives

- Demonstrate SHA-256 nonce mining and stake-weighted validator selection.
- Show how hash links expose changes to past block data.
- Compare both mechanisms using measured local runs, theoretical curves, and clearly labeled illustrative estimates.

## Key Features

- **Home Dashboard:** Live linked block strip, session metrics, consensus intro, Getting Started guide, and navigation.
- **Proof of Work:** Difficulty `1–5`, attempt counts, timing, winning hash, **sample nonce attempts table**, and step-by-step explanation.
- **Proof of Stake:** Validator registration, input validation, selection probabilities, copy-isolated history, seedable RNG for tests, and caveats about non-cryptographic randomness.
- **Comparison Dashboard:** 12-aspect comparison table, security/design concept selector, throwaway-chain benchmark, and 6 interactive Plotly charts.
- **Blockchain Explorer:** Bounded search by index/hash, mechanism filter, chain integrity verification, and **non-destructive copy tampering** with original vs. recomputed hash comparison.
- **About Page:** Beginner-friendly explanations of blockchain, distributed ledgers, consensus, real-world use cases, security considerations, and limitations.

## Screenshots

Captured from a local Stage 10a run with sample data.

| Home | Proof of Work |
| --- | --- |
| ![Home dashboard](docs/screenshots/home.png) | ![Proof of Work page](docs/screenshots/proof-of-work.png) |
| **Proof of Stake** | **Comparison** |
| ![Proof of Stake page](docs/screenshots/proof-of-stake.png) | ![Comparison page](docs/screenshots/comparison.png) |
| **Blockchain Explorer** | **Live Deployment** |
| ![Blockchain Explorer](docs/screenshots/explorer.png) | *Add live URL after deployment* |

## Architecture

```mermaid
flowchart TD
    U[User in a browser] --> A[app.py: navigation]
    A --> UI[ui: 6 pages, theme, session state]
    UI --> S[simulations: PoW and PoS]
    UI --> C[core: Block and Blockchain]
    UI --> H[utils: helpers]
    S --> C
```

Detailed diagrams and module docs are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/PROJECT_WORKFLOW.md](docs/PROJECT_WORKFLOW.md).

## Technology Stack

Python 3.11+ (Dockerfile uses `python:3.12-slim`), Streamlit, Pandas, Plotly, `hashlib` (SHA-256), Pytest, pytest-cov, Docker, Git & GitHub.

- Runtime dependencies: `requirements.txt`
- Development/testing dependencies: `requirements-dev.txt`

## Project Structure

```text
PoW-vs-PoS-Simulation/
├── app.py
├── core/
│   ├── __init__.py
│   └── blockchain.py
├── simulations/
│   ├── __init__.py
│   ├── proof_of_work.py
│   └── proof_of_stake.py
├── ui/
│   ├── __init__.py
│   ├── about.py
│   ├── comparison.py
│   ├── explorer.py
│   ├── home.py
│   ├── pos_page.py
│   ├── pow_page.py
│   ├── state.py
│   └── theme.py
├── utils/
│   ├── __init__.py
│   └── helpers.py
├── tests/
│   ├── test_app.py
│   ├── test_blockchain.py
│   ├── test_helpers.py
│   ├── test_proof_of_stake.py
│   ├── test_proof_of_work.py
│   └── test_reliability.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PROJECT_WORKFLOW.md
│   ├── DEMO_GUIDE.md
│   ├── TESTING.md
│   ├── VIVA_QUESTIONS.md
│   ├── ACADEMIC_PROJECT_GUIDE.md
│   └── screenshots/
├── .streamlit/config.toml
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .coveragerc
├── pytest.ini
├── README.md
└── LICENSE
```

## Installation and Running Locally

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501`. Press `Ctrl+C` to stop.

## Running with Docker

```bash
docker build -t pow-vs-pos-simulation .
docker run --rm -p 8501:8501 pow-vs-pos-simulation
```

Open `http://localhost:8501`.

## Testing

```powershell
python -m pip install -r requirements-dev.txt
pytest
pytest --cov --cov-report=term-missing
python -m pip check
```

See [docs/TESTING.md](docs/TESTING.md) for actual verification results and notes on the current environment.

## Documentation

| Document | Purpose |
| --- | --- |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture, state layout, security boundaries, Pillow advisory note |
| [docs/PROJECT_WORKFLOW.md](docs/PROJECT_WORKFLOW.md) | Mermaid workflow diagrams for PoW, PoS, and Explorer tampering |
| [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) | Step-by-step live demo script |
| [docs/TESTING.md](docs/TESTING.md) | Test inventory, commands, and actual verification results |
| [docs/VIVA_QUESTIONS.md](docs/VIVA_QUESTIONS.md) | 25 viva questions and concise answers |
| [docs/ACADEMIC_PROJECT_GUIDE.md](docs/ACADEMIC_PROJECT_GUIDE.md) | Complete 20-section academic project report outline |

## Input Limits & Security Guardrails

- Up to `20` transactions per block, `200` characters each (JSON helper capped at `8,192` bytes and depth `4`).
- Validator names up to `50` printable characters; finite stake `0 < stake <= 1e12`.
- PoW difficulty `1–5`, default max `20,000,000` attempts and `60 s` timeout.
- Explorer search capped at `128` characters.
- No `eval()`, `exec()`, `pickle`, `subprocess`, or shell execution.

## Limitations & Disclaimer

- Single user, single machine: no P2P network, forks, wallets, signatures, or slashing.
- Refreshing the browser resets session state.
- Python's `random` PRNG is **not** production cryptographic randomness.
- Local timings and energy values are **illustrative estimates only**, not real-world benchmarks.
- Pillow is a transitive dependency via Streamlit; this app does not process user-uploaded images directly. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#security-boundaries--dependency-advisory-note) for details—no claim of being vulnerability-free is made.
- Educational academic simulation only; do **not** use for real financial value.

## Future Enhancements

Digital signatures, validator slashing, multi-node P2P simulation, fork-choice rules, persistent sessions, CSV/JSON exports, and dynamic difficulty adjustment.

## Deploying to Streamlit Community Cloud

1. Push the repository contents (with `app.py` at the root) to GitHub.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) and choose **Create app**.
3. Select `Madhan6309/PoW-vs-PoS-Simulation`, branch `main`, and main file `app.py`.
4. Under **Advanced settings**, choose Python **3.12** and deploy.

## License

Released under the [MIT License](LICENSE).
