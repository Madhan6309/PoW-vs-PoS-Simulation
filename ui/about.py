"""About Project page."""
import streamlit as st

SECTIONS = {
    "Introduction": "An educational simulator of two blockchain consensus "
        "mechanisms, built as an engineering academic project.",
    "Problem statement": "Consensus is hard to understand from text alone. "
        "Learners need to see how blocks are produced and compare the effort.",
    "Objectives": "- Demonstrate SHA-256 mining and stake-weighted selection.\n"
        "- Show how hash links detect changes.\n- Compare the two methods.",
    "Technologies": "Python, Streamlit, Pandas, Plotly, hashlib (SHA-256), "
        "pytest, Git and GitHub.",
    "System architecture": "- `ui/`: pages and styling\n"
        "- `simulations/`: Proof of Work and Proof of Stake\n"
        "- `core/`: blocks, chain and integrity checks\n"
        "- `app.py`: session state and navigation\n\n"
        "The interface calls the simulations, which add blocks to the chain.",
    "Advantages": "- Runs in a browser.\n- Modular, tested code.\n"
        "- Both methods write to one chain, so links are easy to follow.",
    "Limitations": "- One user, one computer, no network.\n"
        "- Data is lost when the session ends.\n"
        "- No wallets, signatures, slashing or fork handling.\n"
        "- Not suitable for real value.",
    "Future scope": "- Digital signatures and slashing.\n"
        "- Multiple simulated nodes.\n- Saved sessions and exports.",
}


def render() -> None:
    st.title("About the project")
    for heading, body in SECTIONS.items():
        st.header(heading)
        st.markdown(body)
