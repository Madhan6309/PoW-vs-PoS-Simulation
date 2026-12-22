"""PoW vs PoS comparison page."""
import pandas as pd
import plotly.express as px
import streamlit as st

from core.blockchain import Blockchain
from simulations.proof_of_work import MiningError, ProofOfWork
from utils.helpers import energy_joules

COLOURS = ["#3B82F6", "#7C5CFF", "#22D3EE", "#A855F7", "#60A5FA"]
ROWS = [
    ("Consensus mechanism", "Computational puzzle", "Stake-weighted selection"),
    ("Block creation", "First miner to find a valid hash", "A chosen validator proposes, others attest"),
    ("Mining or validation time", "Set by difficulty", "Set by the protocol's time slots"),
    ("Energy use", "High", "Low"),
    ("Hardware", "ASICs or GPUs at real scale", "Ordinary server and a reliable connection"),
    ("Security rests on", "Cost of computing power", "Value of stake that can be lost"),
    ("Decentralization", "Tends to concentrate in large mining pools", "Tends to concentrate among large token holders"),
    ("Transaction validation", "Miners bundle and hash transactions until target met", "Chosen validator proposes; peer validators attest"),
    ("Scalability", "Limited; Bitcoin handles about 7 transactions per second", "Easier to combine with scaling layers; not automatically fast"),
    ("Practical applications", "Bitcoin, Litecoin, Dogecoin", "Ethereum, Cardano, Solana (hybrid)"),
    ("Advantages", "Long track record, simple to verify", "Energy efficient, no mining race"),
    ("Disadvantages", "Energy and hardware cost, mining pools", "Stake concentration, more complex rules"),
]
TOPICS = {
    "51% attack": "In PoW, an attacker with most of the computing power can rewrite recent blocks. In PoS, control of a large share of stake gives similar influence; many designs act from one third.",
    "Slashing": "PoS networks can destroy part of a validator's stake for provable misbehaviour. This simulator does not implement it.",
    "Difficulty": "Each extra leading hex zero multiplies the expected attempts by 16. Real networks adjust difficulty to keep block times steady.",
    "Stake concentration": "Selection follows stake, so large holders are picked more often and earn more rewards.",
}


def run_benchmark(trials: int, max_difficulty: int):
    """Time runs on throwaway chains so the shared chain is untouched."""
    pos = st.session_state.pos
    mined, staked = [], []
    for level in range(1, max_difficulty + 1):
        for i in range(trials):
            mined.append(ProofOfWork(level).mine(Blockchain(), [f"trial {i}"]))
    if pos.validators:
        for i in range(trials):
            staked.append(pos.validate_block(Blockchain(), [f"trial {i}"]))
    return mined, staked


def show(figure, key: str) -> None:
    figure.update_layout(margin={"l": 10, "r": 10, "t": 50, "b": 10},
                         legend={"orientation": "h", "y": -0.3})
    st.plotly_chart(figure, key=key)


def render() -> None:
    state = st.session_state
    st.title("PoW vs PoS comparison")
    st.table(pd.DataFrame(ROWS, columns=["Aspect", "Proof of Work", "Proof of Stake"]).set_index("Aspect"))
    st.caption("General descriptions of real networks, not results from this app.")
    topic = st.selectbox("Explain a security or design concept", list(TOPICS))
    st.info(TOPICS[topic])

    st.header("Measured results")
    st.write("Uses your runs from this session. A benchmark adds repeated trials without changing your chain.")
    trials = st.slider("Trials per setting", 3, 20, 5)
    top = st.slider("Highest benchmark difficulty", 2, 4, 4)
    if st.button("Run benchmark"):
        try:
            with st.spinner("Running trials…"):
                state.benchmark = run_benchmark(trials, top)
        except MiningError as error:
            st.error(str(error))
        else:
            st.success("Benchmark finished.")
    bench_pow, bench_pos = state.get("benchmark", ([], []))
    mined = state.pow_results + bench_pow
    staked = state.pos_results + bench_pos

    pow_data = pd.DataFrame([{"Difficulty": r.difficulty, "Seconds": r.duration_seconds,
                              "Attempts": r.attempts} for r in mined])
    cols = st.columns(3)
    cols[0].metric("PoW runs measured", len(mined))
    cols[1].metric("PoS runs measured", len(staked))
    cols[2].metric("Mean PoS time", f"{pd.Series([r.duration_seconds for r in staked]).mean() * 1000:.3f} ms" if staked else "No data")

    theory = pd.DataFrame({"Difficulty": range(1, 6), "Attempts": [16 ** d for d in range(1, 6)], "Source": "Theoretical (16^difficulty)"})
    if mined:
        means = pow_data.groupby("Difficulty", as_index=False).mean()
        show(px.line(means, x="Difficulty", y="Seconds", markers=True, log_y=True, title="Measured mean mining time", color_discrete_sequence=COLOURS), "time")
        attempts = pd.concat([theory, means[["Difficulty", "Attempts"]].assign(Source="Measured mean")])
    else:
        st.info("No mining runs yet. Mine a block or run the benchmark to chart time.")
        attempts = theory
    show(px.line(attempts, x="Difficulty", y="Attempts", color="Source", markers=True, log_y=True, title="Mining attempts by difficulty", color_discrete_sequence=COLOURS), "attempts")

    if mined and staked:
        times = [{"Run": f"PoW level {d}", "Seconds": s} for d, s in zip(means.Difficulty, means.Seconds)]
        times.append({"Run": "PoS", "Seconds": sum(r.duration_seconds for r in staked) / len(staked)})
        show(px.bar(pd.DataFrame(times), x="Run", y="Seconds", log_y=True, title="Measured mean execution time (local computer only)", color_discrete_sequence=COLOURS), "execution")
    else:
        st.info("The execution time chart needs both PoW and PoS runs.")

    st.header("Validators")
    validators = state.pos.validators
    if validators:
        chances = state.pos.probabilities()
        table = pd.DataFrame([{"Validator": v.name, "Stake": v.stake, "Probability": chances[v.name]} for v in validators])
        show(px.pie(table, names="Validator", values="Stake", hole=0.5, title="Stake distribution", color_discrete_sequence=COLOURS), "stake")
        bars = table.assign(Source="Theoretical", Share=table.Probability)[["Validator", "Share", "Source"]]
        if staked:
            picks = pd.Series([r.validator.name for r in staked]).value_counts(normalize=True)
            bars = pd.concat([bars, bars.assign(Share=bars.Validator.map(picks).fillna(0), Source=f"Observed in {len(staked)} runs")])
        figure = px.bar(bars, x="Validator", y="Share", color="Source", barmode="group", title="Selection probability", color_discrete_sequence=COLOURS)
        figure.update_yaxes(tickformat=".0%")
        show(figure, "probability")
        st.caption("Observed shares vary with few runs, or if validators were added between runs.")
    else:
        st.info("Register validators on the Proof of Stake page to see stake charts.")

    st.header("Simulated energy estimate")
    st.warning("Illustrative estimates only. Nothing here measures real energy use or any real blockchain.")
    st.write("Estimate = devices × assumed watts × mean measured seconds. In PoW every miner works on the puzzle; in this model validators are assumed to be active for the validation time.")
    watts = st.number_input("Assumed watts per device", 1.0, 5000.0, 65.0)
    devices = st.number_input("Devices in each network", 1, 10000, 100)
    if mined and staked:
        level = st.selectbox("PoW difficulty to compare", list(means.Difficulty),
                             index=len(means) - 1)
        pow_seconds = float(means.loc[means.Difficulty == level, "Seconds"].iloc[0])
        pos_seconds = sum(r.duration_seconds for r in staked) / len(staked)
        energy = pd.DataFrame({"Mechanism": ["PoW", "PoS"], "Joules (estimate)": [energy_joules(devices, watts, pow_seconds), energy_joules(devices, watts, pos_seconds)]})
        show(px.bar(energy, x="Mechanism", y="Joules (estimate)", color="Mechanism", log_y=True, title="Illustrative energy per block", color_discrete_sequence=COLOURS), "energy")
        st.caption("The gap comes only from measured time. At very low difficulty PoW can look cheaper because the puzzle is trivial. Real validators also run continuously, which this estimate ignores.")
    else:
        st.info("The energy chart needs both PoW and PoS runs.")
