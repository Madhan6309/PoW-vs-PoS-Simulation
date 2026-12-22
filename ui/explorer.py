"""Blockchain Explorer page."""
import copy

import streamlit as st

from utils.helpers import MAX_SEARCH_LENGTH, escape_markdown, filter_blocks


def render() -> None:
    state = st.session_state
    st.title("Blockchain Explorer")
    chain = state.chain
    tamper_info = None
    if len(chain.blocks) == 1:
        st.info("Only the genesis block exists. Mine or validate a block to grow the chain.")
    elif st.toggle("Simulate tampering on a copy"):
        indices = list(range(1, len(chain.blocks)))
        target_index = st.selectbox("Block to tamper with (copy only)", indices, index=0)
        original_hash = chain.blocks[target_index].current_hash
        chain = copy.deepcopy(chain)
        chain.blocks[target_index].transactions[0] += " (altered)"
        recomputed_hash = chain.blocks[target_index].compute_hash()
        tamper_info = (target_index, original_hash, recomputed_hash)

    errors = chain.verify().errors  # checked once per page run
    if tamper_info:
        idx, orig_h, new_h = tamper_info
        st.info(
            f"Simulated edit on a **copy** of block {idx}. "
            "Your real session blockchain is untouched."
        )
        left, right = st.columns(2)
        left.caption("Original stored hash")
        left.code(orig_h, language=None, wrap_lines=True)
        right.caption("Recomputed hash after edit")
        right.code(new_h, language=None, wrap_lines=True)
    if st.button("Verify chain integrity"):
        if not errors:
            st.success(f"All {len(chain.blocks)} blocks passed verification.")
        else:
            bad = ", ".join(str(i) for i in errors)
            st.warning(f"Verification failed at block {bad}. Your real chain is unchanged.")

    query = st.text_input("Search by block index or hash",
                          max_chars=MAX_SEARCH_LENGTH,
                          help="Up to 6 digits searches the index. "
                               "Anything else searches the current hash.")
    mechanism = st.selectbox("Consensus mechanism", ["All", "Genesis", "PoW", "PoS"])
    try:
        found = filter_blocks(chain.blocks, query, mechanism)
    except ValueError as error:
        st.error(str(error))
        found = []
    if not found:
        st.warning("No blocks match. Clear the search or choose All.")

    for block in found:
        record = state.block_records.get(block.current_hash, {})
        kind = record.get("consensus", block.consensus_mechanism)
        bad = errors.get(block.index)
        status = "Failed check" if bad else {"PoW": "Mined", "PoS": "Validated"}.get(kind, "Genesis")
        with st.expander(f"Block {block.index}, {kind}, {status}, {block.current_hash[:12]}…"):
            for problem in bad or []:
                st.error(problem)
            st.markdown(f"**Timestamp (UTC):** {block.timestamp}")
            st.markdown(f"**Consensus:** {kind}  \n**Status:** {status}  \n**Nonce:** {block.nonce}")
            if kind == "PoS":
                name = record.get("validator")
                st.markdown(f"**Selected validator:** {escape_markdown(name) if name else 'No session record'}")
            st.write("Transactions")
            st.code("\n".join(block.transactions), language=None, wrap_lines=True)
            st.write("Previous hash")
            st.code(block.previous_hash, language=None, wrap_lines=True)
            st.write("Current hash")
            st.code(block.current_hash, language=None, wrap_lines=True)
            if block.index and not bad:
                st.caption(f"Previous hash matches block {block.index - 1}.")
