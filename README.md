# Proof of Work vs Proof of Stake Simulation

An interactive, educational blockchain consensus simulator built with Python and Streamlit.

## Overview

**Problem statement:** consensus mechanisms are hard to understand from text alone. Learners need to see how blocks are produced, linked and checked, and to compare the effort each method needs.

This app lets you mine blocks with Proof of Work, validate blocks with Proof of Stake, and inspect both on one shared chain.

## Objectives

- Demonstrate SHA-256 nonce mining and stake-weighted validator selection.
- Show how hash links expose changes to past data.
- Compare the two methods using measured and clearly labelled theoretical data.

## Key features

- Mining with difficulty 1 to 5, attempt counts and timing
- Validator registration with selection probabilities
- Interactive Plotly charts and a repeatable benchmark
- Blockchain explorer with search, filter, integrity check and a tamper demo
- Automated tests with pytest

## How the two mechanisms work

**Proof of Work.** A miner hashes the block with a nonce, raising the nonce until the SHA-256 hash starts with the required number of zeros. Each extra hexadecimal zero multiplies the expected attempts by 16.

**Proof of Stake.** One validator is selected at random with probability `own stake / total stake`. A higher stake means a higher chance, not a guaranteed win.

## Screenshots

Captured from a local run with sample data.

| Home | Proof of Work |
|---|---|
| ![Home dashboard](docs/screenshots/home.png) | ![Proof of Work page](docs/screenshots/proof-of-work.png) |
| **Proof of Stake** | **Comparison** |
| ![Proof of Stake page](docs/screenshots/proof-of-stake.png) | ![Comparison page](docs/screenshots/comparison.png) |
| **Blockchain Explorer** | **Live deployment** |
| ![Blockchain Explorer](docs/screenshots/explorer.png) | *Placeholder: add after deployment* |

## Architecture

```mermaid
flowchart TD
    U[User in a browser] --> A[app.py: navigation]
    A --> UI[ui: pages, theme, session state]
    UI --> S[simulations: PoW and PoS]
    UI --> C[core: Block and Blockchain]
    UI --> H[utils: helpers]
    S --> C
```

Data lives in Streamlit session state. There is no database or external service for blockchain data.

## Technology stack

Python 3.11+ (tested on 3.11 and 3.12), Streamlit, Pandas, Plotly, `hashlib` (SHA-256), pytest, pytest-cov. Exact versions are in `requirements.txt`.

## Project structure

```text
PoW-vs-PoS-Simulation/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── pytest.ini
├── .coveragerc
├── .gitignore
├── .streamlit/config.toml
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
└── docs/screenshots/
```

## Installation and running

Open a terminal in the project folder (the one containing `app.py`).

### Windows (PowerShell)

Install Python 3.12 first.

```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process RemoteSigned
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. Press Ctrl+C to stop it.

### GitHub Codespaces

1. On the repository page, choose **Code**, **Codespaces**, then create a codespace.
2. Check that `python --version` shows 3.11 or later.
3. Run:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

4. Open port 8501 from the notification or the **Ports** tab.

## Testing

```bash
pytest
pytest --cov --cov-report=term-missing
pip check
```

## Dashboard pages

| Page | What it shows |
|---|---|
| Home | Introduction, newest blocks, session metrics, links |
| Proof of Work | Transactions, difficulty, mining results and history |
| Proof of Stake | Validators, total stake, selection results and history |
| Comparison | Feature table, concept explanations, charts, benchmark |
| Blockchain Explorer | Block details, search, filter, verification, tamper demo |
| About | Objectives, architecture, limitations, future scope |

### Charts

| Chart | Data |
|---|---|
| Mean mining time by difficulty | Measured |
| Mining attempts by difficulty | Theoretical (16^difficulty) and measured |
| Mean execution time, PoW and PoS | Measured on the host computer |
| Stake distribution | Registered validators |
| Selection probability | Theoretical and observed share |
| Energy per block | **Illustrative estimate**: devices × assumed watts × measured seconds |

Energy values are not measurements of real consumption. Charts appear once the data they need exists.

## Input limits

Up to 20 transactions per block, 200 characters each. Validator names up to 50 characters. Mining stops after 60 seconds.

## Limitations

- One user and one computer: no network, forks or distributed consensus.
- Refreshing the browser clears all data.
- No signatures, wallets or slashing. Python's `random` is not secure randomness.
- A changed and rehashed newest block is not detected, nor is a fully rehashed chain.
- Blocks do not store the validator; it is kept in a session record.
- On phones, the menu may stay open until you tap **«**.
- Local execution times say nothing about real network speed.

## Future enhancements

Digital signatures, slashing, several simulated nodes, saved sessions, data export and difficulty adjustment.

## Deploying to Streamlit Community Cloud

1. Push this folder's contents to a GitHub repository, with `app.py` at the top level.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) and connect GitHub.
3. Click **Create app** and choose to deploy an existing app.
4. Select the repository and branch, and set the main file path to `app.py`.
5. Open **Advanced settings**, choose Python **3.12**, and save.
6. Click **Deploy**.
7. Open the public URL and test every page.

## Disclaimer

This is an academic, educational simulation. It is not a production blockchain or a secure consensus protocol, and must not be used to hold or transfer real value.

## License

Released under the [MIT License](LICENSE).
