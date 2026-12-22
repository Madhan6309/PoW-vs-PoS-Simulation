"""Session state shared by every page."""
import streamlit as st

from core.blockchain import Blockchain
from simulations.proof_of_stake import ProofOfStake


def init_state() -> None:
    """Create session objects once; they survive page changes."""
    defaults = {
        "chain": Blockchain,
        "pos": ProofOfStake,
        "pow_results": list,
        "pos_results": list,
        "block_records": dict,  # block hash -> consensus and validator
    }
    for key, factory in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = factory()
