# Technical Viva Questions & Answers

1. **What is a blockchain in simple terms?**
   An append-only chain of data blocks where each block includes the cryptographic hash of the previous block, making silent edits to past records immediately detectable.
2. **Why do blockchains need a consensus mechanism?**
   Because there is no central authority; consensus is the shared rulebook that determines who may propose the next block and keeps distributed copies consistent.
3. **What is SHA-256 and why is it used here?**
   A deterministic cryptographic hash function producing a fixed 64-character hex digest. Any tiny change in input produces a completely different output (avalanche effect).
4. **Why does `Block.compute_hash()` use `json.dumps(..., sort_keys=True, separators=(",", ":"))`?**
   Canonical serialization ensures identical block data always produces the exact same byte sequence and prevents boundary-collision ambiguities from raw string concatenation.
5. **What is a nonce in Proof of Work?**
   A counter ("number used once") incremented by the miner on every attempt until the resulting SHA-256 hash satisfies the difficulty target.
6. **What happens to expected mining attempts when difficulty increases by 1?**
   Each extra leading hexadecimal zero multiplies expected attempts by **16** (because each hex digit has 16 possible values, `0–9` and `a–f`).
7. **Why do we cap difficulty at `5` in this web app?**
   Difficulty 5 already averages $16^5 = 1,048,576$ hashes in Python; capping keeps the interactive web UI responsive and prevents denial-of-service / CPU exhaustion.
8. **How does Proof of Stake pick a validator?**
   Weighted random selection where each validator's probability equals $\text{own stake} / \text{total stake}$. Higher stake raises odds but does not guarantee winning any single round.
9. **Is Python's `random` module secure for a real PoS blockchain?**
   No. Mersenne Twister is predictable if observed; real PoS protocols use verifiable random functions (VRFs), RANDAO/commit-reveal, or threshold cryptography.
10. **What is the difference between a miner and a validator?**
    A PoW miner expends electricity and computation racing to solve a hash puzzle; a PoS validator locks up stake and is selected to propose/attest to blocks.
11. **Why does modifying Block 1 break Block 2?**
    Block 1's hash changes, so Block 2's stored `previous_hash` no longer matches Block 1's recomputed hash—breaking the chain link.
12. **What if an attacker edits Block 1 AND rehashes Block 1?**
    Our `verify()` detects that Block 2's `previous_hash` still mismatches Block 1's new hash. An attacker would have to recompute every subsequent block (and outpace honest nodes in a real network).
13. **What is a limitation of tamper detection on a single machine?**
    A single-node app cannot prevent someone from rewriting and rehashing the entire chain from start to finish; real networks stop that through distributed replication and consensus.
14. **How does the Explorer's tampering demo stay safe?**
    It uses `copy.deepcopy(chain)` so edits happen only on a throwaway copy; the real `st.session_state.chain` is never mutated.
15. **What is a 51% attack?**
    In PoW, controlling >50% of hashing power lets an attacker out-mine honest nodes and rewrite recent blocks. In PoS, controlling a dominant share of stake (often 33%–51% depending on protocol finality) enables similar disruption.
16. **What is slashing in real PoS networks?**
    A financial penalty that destroys part of a validator's locked stake for provable misbehavior (e.g., double-signing two conflicting blocks). It is explained—not implemented—in this simulator.
17. **Why do we store a copy of `Block` inside `Blockchain.add_block()`?**
    To preserve immutability against external mutation: if a caller edits their local `Block` object afterward, the chain's stored record remains untouched.
18. **Why does the app exclude `bool` when checking `isinstance(x, int)`?**
    In Python, `bool` is a subclass of `int` (`isinstance(True, int)` is `True`), so explicitly excluding `bool` prevents accidental inputs like `index=True` or `difficulty=True`.
19. **Why are PoW mining times in this app NOT real Bitcoin timings?**
    They measure a single CPU thread running Python SHA-256 on difficulty 1–5 with no P2P latency, ASICs, or dynamic difficulty adjustment.
20. **How is the energy chart calculated?**
    Illustrative formula: `devices × assumed watts × mean measured seconds`. It is clearly labeled as an estimate—not a real electricity measurement.
21. **Why do we use `math.fsum()` for `total_stake`?**
    `math.fsum()` minimizes floating-point rounding drift when summing validator stakes compared to naive repeated addition.
22. **How does Streamlit `session_state` help this app?**
    Streamlit reruns the script on every widget interaction; `session_state` keeps the shared chain, validators, histories, and block records alive across reruns and page switches.
23. **How did you prevent injection or resource exhaustion attacks?**
    No `eval`/`exec`/`pickle`/shell calls; strict bounds on transaction counts/length/JSON depth, validator names, finite stake values, difficulty, mining attempts/timeout, and explorer search length; Markdown escaping for untrusted names in Markdown contexts.
24. **Why are `requirements.txt` and `requirements-dev.txt` separated?**
    Production/Docker/cloud deployments only need runtime packages (`streamlit`, `pandas`, `plotly`), keeping image size and attack surface smaller while dev/CI installs `pytest` and `pytest-cov`.
25. **What would you add next for a production-grade research extension?**
    Multi-node peer-to-peer simulation, fork-choice rules, ECDSA/Ed25519 digital signatures, validator slashing, persistent storage/export, and dynamic difficulty adjustment.
