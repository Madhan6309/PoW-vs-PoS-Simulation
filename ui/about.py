"""About Project page."""
import streamlit as st

SECTIONS = {
    "What is a blockchain?": "A blockchain is an append-only list of blocks "
        "linked together using cryptographic hashes (SHA-256 here). Each block "
        "stores transactions, a timestamp, a nonce, and the previous block's "
        "hash so edits to older records break the chain.",
    "What is a distributed ledger?": "In real blockchain networks, many "
        "independent computers (nodes) each hold a synchronized copy of the "
        "ledger rather than relying on one central server. This app simulates "
        "the data structure and consensus rules on one computer.",
    "What is consensus?": "Consensus is the protocol rulebook that lets "
        "participants agree on who may append the next block and which chain "
        "history is valid.",
    "Proof of Work vs Proof of Stake": "- **Proof of Work (PoW):** Miners "
        "repeatedly change a nonce until the SHA-256 hash starts with the "
        "target number of zeros. Security relies on computational work.\n"
        "- **Proof of Stake (PoS):** Validators lock up stake and are selected "
        "with probability proportional to their stake. Security relies on "
        "economic value at risk.",
    "Real-world use cases": "- **PoW networks:** Bitcoin, Litecoin.\n"
        "- **PoS networks:** Ethereum (post-Merge), Cardano, Polkadot.",
    "Security considerations": "All inputs are validated (transaction counts, "
        "lengths, JSON nesting depth, UTF-8 encoding, validator names, finite "
        "stakes, bounded mining attempts/time, and search length). No `eval`, "
        "`exec`, `pickle`, or shell commands are used. Python's `random` "
        "module is used strictly for educational demonstration—not production "
        "cryptographic randomness.",
    "Introduction": "An educational simulator of two blockchain consensus "
        "mechanisms, built as a final-year engineering academic project.",
    "Problem statement": "Consensus is hard to understand from text alone. "
        "Learners need to see how blocks are produced and compare the effort.",
    "Objectives": "- Demonstrate SHA-256 mining and stake-weighted selection.\n"
        "- Show how hash links detect changes.\n- Compare the two methods.",
    "Technologies": "Python 3.11+, Streamlit, Pandas, Plotly, hashlib (SHA-256), "
        "pytest, Docker, Git and GitHub.",
    "System architecture": "- `ui/`: six pages, styling, and session state\n"
        "- `simulations/`: Proof of Work and Proof of Stake engines\n"
        "- `core/`: `Block`, `Blockchain`, and integrity checks\n"
        "- `utils/`: shared parsing, escaping, search, and energy helpers\n"
        "- `app.py`: entry point, state initialization, and navigation\n\n"
        "The interface calls the simulations, which append validated blocks to "
        "the shared chain.",
    "Advantages": "- Runs interactively in a browser.\n- Modular, readable, "
        "tested code.\n- Both methods write to one chain, so links and tamper "
        "effects are easy to follow.",
    "Limitations": "- Single user, single computer, no P2P network or forks.\n"
        "- Session data resets when the browser refreshes.\n"
        "- No wallets, digital signatures, slashing, or real cryptography for "
        "validator selection.\n- Not suitable for real value or production use.",
    "Future scope": "- Digital signatures and validator slashing.\n"
        "- Multiple simulated nodes with fork-choice rules.\n"
        "- Saved sessions, CSV/JSON export, and automatic difficulty adjustment.",
}


def render() -> None:
    st.title("About the project")
    for heading, body in SECTIONS.items():
        st.header(heading)
        st.markdown(body)
