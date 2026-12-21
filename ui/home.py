"""Home dashboard."""
import streamlit as st

from ui.theme import chain_strip


def render(pages) -> None:
    st.title("Proof of Work vs Proof of Stake")
    st.subheader("Interactive Blockchain Consensus Mechanism Simulator")
    st.write("A blockchain is a list of records in which each block stores the "
             "hash of the one before it. Consensus is how participants agree "
             "who may add the next block. Run both methods and watch your "
             "blocks join one shared chain.")
    chain = st.session_state.chain
    chain_strip(chain.blocks)

    cols = st.columns(4)
    cols[0].metric("Blocks in chain", len(chain.blocks))
    cols[1].metric("Blocks mined (PoW)", len(st.session_state.pow_results))
    cols[2].metric("Blocks validated (PoS)", len(st.session_state.pos_results))
    cols[3].metric("Validators", len(st.session_state.pos.validators))

    left, right = st.columns(2)
    with left.container(border=True):
        st.header("Proof of Work")
        st.write("Miners try nonce after nonce until a block's hash starts "
                 "with enough zeros. The cost is computation and electricity.")
        st.page_link(pages[0], label="Mine a block")
    with right.container(border=True):
        st.header("Proof of Stake")
        st.write("Validators lock up funds. One is picked at random, weighted "
                 "by stake. The cost of cheating is the money at risk.")
        st.page_link(pages[1], label="Validate a block")

    st.page_link(pages[3], label="Compare the two methods")
    st.page_link(pages[4], label="Explore the blockchain")

    st.header("Project objectives")
    st.markdown("- Show how mining and staking choose a block producer.\n"
                "- Show how hashes link blocks and expose tampering.\n"
                "- Compare the effort each method needs.")
    st.page_link(pages[2], label="Read about the project")
