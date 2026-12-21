"""Application tests using Streamlit's AppTest."""
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest
from streamlit.util import calc_hash

APP = str(Path(__file__).parent.parent / "app.py")
PAGES = {"pow": "Proof of Work", "pos": "Proof of Stake",
         "compare": "PoW vs PoS comparison",
         "explorer": "Blockchain Explorer", "about": "About the project"}


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=30).run()


def go(app, page):
    # AppTest has no public way to open a function-based page.
    app._page_hash = calc_hash(page)
    app.run()
    assert not app.exception
    return app


def click(app, label):
    next(b for b in app.button if b.label == label).click()
    app.run()
    assert not app.exception


def add(app, name, stake):
    app.text_input[0].input(name)
    app.number_input[0].set_value(stake)
    click(app, "Add validator")


def mine(app, difficulty=2):
    go(app, "pow")
    app.slider[0].set_value(difficulty)
    click(app, "Start Mining")


def validate(app):
    go(app, "pos")
    add(app, "Alice", 75.0)
    add(app, "Bob", 25.0)
    click(app, "Start Validation")


def charts(app):
    specs = [json.loads(c.proto.spec) for c in app.get("plotly_chart")]
    return {s["layout"]["title"]["text"]: s for s in specs}


def test_startup_and_session_state(app):
    assert not app.exception
    assert app.title[0].value == "Proof of Work vs Proof of Stake"
    assert len(app.session_state["chain"].blocks) == 1
    assert app.session_state["pos"].validators == []
    for key in ("pow_results", "pos_results"):
        assert app.session_state[key] == []
    assert app.session_state["block_records"] == {}


@pytest.mark.parametrize("page", PAGES)
def test_every_page_opens_with_empty_history(app, page):
    assert go(app, page).title[0].value == PAGES[page]


def test_empty_comparison_shows_theory_only(app):
    go(app, "compare")
    assert list(charts(app)) == ["Mining attempts by difficulty"]


def test_mining_result_and_record(app):
    mine(app)
    result = app.session_state["pow_results"][0]
    assert result.hash.startswith("00")
    assert app.session_state["block_records"][result.hash]["consensus"] == "PoW"
    assert any("mined and added" in s.value for s in app.success)


def test_validation_result_and_record(app):
    validate(app)
    result = app.session_state["pos_results"][0]
    record = app.session_state["block_records"][result.block.current_hash]
    assert record == {"consensus": "PoS", "validator": result.validator.name}
    assert len(app.session_state["chain"].blocks) == 2


def test_state_survives_navigation(app):
    mine(app)
    validate(app)
    for page in PAGES:
        go(app, page)
    assert len(app.session_state["chain"].blocks) == 3
    assert app.session_state["chain"].verify().is_valid
    assert len(app.session_state["block_records"]) == 2


def test_comparison_chart_data(app):
    mine(app)
    validate(app)
    go(app, "compare")
    found = charts(app)
    assert len(found) == 6
    assert found["Stake distribution"]["data"][0]["labels"] == ["Alice", "Bob"]
    assert [t["name"] for t in found["Selection probability"]["data"]] == [
        "Theoretical", "Observed in 1 runs"]


def test_benchmark_leaves_chain_alone(app):
    go(app, "compare")
    app.slider[0].set_value(3)
    app.slider[1].set_value(2)
    click(app, "Run benchmark")
    mined, staked = app.session_state["benchmark"]
    assert (len(mined), len(staked)) == (6, 0)
    assert len(app.session_state["chain"].blocks) == 1


def test_explorer_search_filter_and_integrity(app):
    mine(app)
    validate(app)
    go(app, "explorer")
    assert len(app.expander) == 3
    app.text_input[0].input("2").run()
    assert len(app.expander) == 1 and "PoS" in app.expander[0].label
    app.text_input[0].input("zzz").run()
    assert len(app.expander) == 0 and app.warning
    app.text_input[0].input("").run()
    app.selectbox[0].set_value("PoW").run()
    assert len(app.expander) == 1
    click(app, "Verify chain integrity")
    assert app.success
    app.toggle[0].set_value(True).run()
    click(app, "Verify chain integrity")
    assert "block 1" in app.warning[0].value
    assert app.session_state["chain"].verify().is_valid


@pytest.mark.parametrize("text", ["", "   \n  ", "x" * 201, "a\n" * 21])
def test_invalid_transactions_show_error(app, text):
    go(app, "pow")
    app.text_area[0].input(text)
    click(app, "Start Mining")
    assert app.error
    assert len(app.session_state["chain"].blocks) == 1


@pytest.mark.parametrize("name,stake", [("", 10.0), ("Eve", 0.0),
                                        ("Eve", -5.0), ("x" * 51, 10.0)])
def test_invalid_validator_shows_error(app, name, stake):
    go(app, "pos")
    add(app, name, stake)
    assert app.error and app.session_state["pos"].validators == []


def test_validation_without_validators_warns(app):
    go(app, "pos")
    click(app, "Start Validation")
    assert "at least one validator" in app.warning[0].value


def test_corrupted_chain_is_reported(app):
    app.session_state["chain"].blocks[0].nonce = 5
    go(app, "pow")
    click(app, "Start Mining")
    assert "corrupted" in app.error[0].value
