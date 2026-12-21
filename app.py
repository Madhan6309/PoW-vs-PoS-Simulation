"""Entry point: page setup, session state and navigation."""
import streamlit as st

from ui import about, comparison, explorer, home, pos_page, pow_page
from ui.state import init_state
from ui.theme import apply_theme

st.set_page_config(page_title="Proof of Work vs Proof of Stake",
                   page_icon="⛓️", layout="wide")


def page(module, title: str, icon: str, path: str):
    return st.Page(module.render, title=title, icon=icon, url_path=path)


init_state()
apply_theme()

pow_nav = page(pow_page, "Proof of Work", "⛏️", "pow")
pos_nav = page(pos_page, "Proof of Stake", "🪙", "pos")
compare_nav = page(comparison, "Comparison", "📊", "compare")
explorer_nav = page(explorer, "Blockchain Explorer", "🔎", "explorer")
about_nav = page(about, "About", "ℹ️", "about")
# The Home page links to the others in this order.
links = [pow_nav, pos_nav, about_nav, compare_nav, explorer_nav]
home_nav = st.Page(lambda: home.render(links), title="Home", icon="🏠",
                   url_path="home", default=True)
st.navigation([home_nav, pow_nav, pos_nav, compare_nav, explorer_nav,
               about_nav]).run()
