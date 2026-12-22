"""Shared colours and styling."""
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap');
h1,h2,h3{font-family:'Space Grotesk',system-ui,sans-serif;color:#E6EAF5}
[data-testid="stSidebar"]{border-right:1px solid #2B3656}
[data-testid="stMetric"]{background:#1B2133;border-left:3px solid #22D3EE;border-radius:8px;padding:.8rem 1rem}
.stButton>button,.stFormSubmitButton>button{background:linear-gradient(90deg,#2563EB,#7C3AED);color:#fff;border:0;font-weight:600;border-radius:8px;transition:opacity .15s ease}
.stButton>button:hover,.stFormSubmitButton>button:hover{opacity:.92}
.chain{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;margin:.5rem 0 1rem}
.blk{border:1px solid #7C5CFF;border-radius:8px;padding:.5rem .8rem;background:#141B30;min-width:8.5rem;flex:1 1 8.5rem;max-width:13rem}
.blk b{display:block}.blk code{color:#22D3EE;background:none;padding:0;font-size:.82rem}
.link{width:1.4rem;height:3px;background:#3B82F6;flex:0 0 1.4rem}
@media(max-width:640px){
  .link{display:none}
  .blk{min-width:100%;max-width:100%}
  [data-testid="stMetric"]{padding:.6rem .75rem}
  .stButton>button,.stFormSubmitButton>button{width:100%}
}
</style>"""


def apply_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def chain_strip(blocks) -> None:
    """Draw the newest blocks as linked boxes."""
    boxes = [
        f'<div class="blk"><b>Block {b.index}</b>{b.consensus_mechanism}<br>'
        f'<code>{b.current_hash[:10]}…</code></div>' for b in blocks[-5:]]
    st.markdown('<div class="chain">' + '<span class="link"></span>'.join(boxes)
                + "</div>", unsafe_allow_html=True)
