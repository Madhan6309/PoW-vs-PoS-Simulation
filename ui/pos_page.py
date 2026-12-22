"""Proof of Stake page."""
import pandas as pd
import streamlit as st

from core.blockchain import BlockchainError
from simulations.proof_of_stake import NoValidatorsError
from utils.helpers import escape_markdown, parse_transactions


def render() -> None:
    state = st.session_state
    pos = state.pos
    st.title("Proof of Stake")

    with st.form("add_validator"):
        name = st.text_input("Validator name")
        stake = st.number_input("Stake amount", value=100.0, step=10.0)
        if st.form_submit_button("Add validator"):
            try:
                added = pos.register(name, stake)
            except ValueError as error:
                st.error(escape_markdown(str(error)))
            else:
                st.success(f"{escape_markdown(added.name)} registered.")

    st.header("Validators")
    if pos.validators:
        chances = pos.probabilities()
        st.dataframe(pd.DataFrame([{
            "Validator": v.name, "Stake": v.stake,
            "Selection probability": f"{chances[v.name]:.2%}",
        } for v in pos.validators]), hide_index=True)
        st.metric("Total stake", f"{pos.total_stake:,.2f}")
    else:
        st.info("No validators yet. Add one with the form.")

    text = st.text_area("Transactions (one per line, up to 20)", "Carol pays Dan 2 coins")
    if st.button("Start Validation"):
        try:
            result = pos.validate_block(state.chain, parse_transactions(text))
        except NoValidatorsError as error:
            st.warning(str(error))
        except (BlockchainError, ValueError) as error:
            st.error(str(error))
        else:
            state.pos_results.append(result)
            state.block_records[result.block.current_hash] = {
                "consensus": "PoS", "validator": result.validator.name}
            if result.is_valid:
                st.success(f"Block {result.block.index} validated and added.")
            else:
                st.error("The block failed the integrity check.")

    if state.pos_results:
        last = state.pos_results[-1]
        st.header("Latest result")
        cols = st.columns(4)
        cols[0].metric("Selected validator", last.validator.name)
        cols[1].metric("Stake", f"{last.validator.stake:,.2f}")
        cols[2].metric("Probability when picked",
                       f"{last.selection_probability:.2%}")
        cols[3].metric("Validation time",
                       f"{last.duration_seconds * 1000:.3f} ms")
        st.code(last.block.current_hash, language=None, wrap_lines=True)
        st.header("Validation history")
        st.dataframe(pd.DataFrame([{
            "Block": r.block.index, "Validator": r.validator.name,
            "Stake": r.validator.stake,
            "Probability": f"{r.selection_probability:.2%}",
        } for r in state.pos_results]), hide_index=True)

    st.header("How selection works")
    st.write("Each validator's chance is its stake divided by the total stake. "
             "Someone holding 60 of 100 staked coins is picked about 60% of "
             "the time over many rounds, but any validator can win one round. "
             "This educational model uses Python's pseudorandom generator (not "
             "production-grade cryptographic randomness) and has no signatures, "
             "slashing, or network voting.")
