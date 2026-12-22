"""Proof of Work page."""
import pandas as pd
import streamlit as st

from core.blockchain import BlockchainError
from simulations.proof_of_work import (
    MAX_DIFFICULTY,
    MIN_DIFFICULTY,
    MiningError,
    ProofOfWork,
)
from utils.helpers import parse_transactions


def render() -> None:
    state = st.session_state
    st.title("Proof of Work")
    text = st.text_area("Transactions (one per line, up to 20)", "Alice pays Bob 5 coins")
    difficulty = st.slider("Mining difficulty (leading zeros)",
                           MIN_DIFFICULTY, MAX_DIFFICULTY, 3)
    st.caption(f"Expected attempts: about {16 ** difficulty:,}")
    if difficulty == MAX_DIFFICULTY:
        st.warning("This level can take 10 seconds or much longer.")

    if st.button("Start Mining"):
        try:
            with st.spinner("Mining…"):
                result = ProofOfWork(difficulty).mine(
                    state.chain, parse_transactions(text))
        except (BlockchainError, MiningError, ValueError) as error:
            st.error(str(error))
        else:
            state.pow_results.append(result)
            state.block_records[result.hash] = {"consensus": "PoW",
                                                "validator": None}
            st.success(f"Block {result.block.index} mined and added.")

    if state.pow_results:
        last = state.pow_results[-1]
        st.header("Latest result")
        cols = st.columns(4)
        cols[0].metric("Nonce", f"{last.nonce:,}")
        cols[1].metric("Attempts", f"{last.attempts:,}")
        cols[2].metric("Duration", f"{last.duration_seconds:.4f} s")
        cols[3].metric("Difficulty", last.difficulty)
        st.write("Block hash")
        st.code(last.hash, language=None, wrap_lines=True)
        if last.sample_attempts:
            st.subheader("Sample nonce attempts")
            st.caption(
                "Shows the first attempts plus the winning nonce so you can see "
                "how changing the nonce completely changes the SHA-256 hash."
            )
            st.dataframe(pd.DataFrame([
                {
                    "Nonce": nonce,
                    "Hash prefix": f"{digest[:18]}…",
                    "Matches target": digest.startswith("0" * last.difficulty),
                }
                for nonce, digest in last.sample_attempts
            ]), hide_index=True)
        st.caption(
            "Local simulation timing only — depends on this computer's CPU and "
            "Python speed, not real-world mining networks."
        )
        st.header("Mining history")
        st.dataframe(pd.DataFrame([{
            "Block": r.block.index, "Difficulty": r.difficulty,
            "Attempts": r.attempts,
            "Seconds": round(r.duration_seconds, 4),
            "Hashes per second": round(r.hashes_per_second),
        } for r in state.pow_results]), hide_index=True)

    st.header("How mining works")
    st.markdown(
        "1. Your transactions go into a block with the previous block's hash.\n"
        "2. The block is hashed with SHA-256, starting at nonce 0.\n"
        "3. If the hash lacks the required zeros, the nonce goes up by one.\n"
        "4. The first matching hash seals the block and it joins the chain.")
