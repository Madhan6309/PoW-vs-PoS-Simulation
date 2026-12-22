# Live Demonstration Guide

Use this 5–8 minute walkthrough during project reviews, viva demonstrations, or portfolio recordings.

## Before You Start

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501` in a browser (refreshing clears session state for a clean demo).

## Step-by-Step Script

### 1. Home Dashboard (~45 s)
- Show the **linked block strip** starting with Block `0` (`Genesis`).
- Briefly explain **What is consensus?** and point to the 4 live metrics.

### 2. Proof of Work (~90 s)
- Open **Proof of Work**.
- Enter 1–2 transactions (e.g. `Alice pays Bob 5 coins`).
- Set difficulty to `3` (expected ~4,096 attempts).
- Click **Start Mining**.
- Highlight:
  - **Nonce**, **Attempts**, **Duration**, and **leading zeros** in the SHA-256 hash.
  - The **Sample nonce attempts** table showing how changing the nonce completely scrambles the hash.
  - Note clearly that timings are **local illustrative CPU measurements**, not real network block times.

### 3. Proof of Stake (~90 s)
- Open **Proof of Stake**.
- Register validators:
  - `Alice` with stake `60`
  - `Bob` with stake `30`
  - `Carol` with stake `10`
- Show the **Selection probability** column (`60%`, `30%`, `10%`) and **Total stake** (`100.00`).
- Click **Start Validation** 2–3 times to show that higher stake improves odds without guaranteeing every single win.
- Briefly note that Python's `random` is used for education (not cryptographic randomness).

### 4. Comparison Dashboard (~90 s)
- Open **Comparison**.
- Walk through key rows: mechanism, security basis, energy use, decentralization, scalability, and practical applications.
- Set **Trials per setting** to `5`, **Highest benchmark difficulty** to `3`, and click **Run benchmark** (note it uses throwaway chains so your main chain stays intact).
- Show:
  - **Mining attempts by difficulty** (theoretical $16^d$ vs measured mean).
  - **Stake distribution** & **Selection probability** (theoretical vs observed).
  - **Illustrative energy per block** — explicitly emphasize this is a formula estimate, not a real power meter reading.

### 5. Blockchain Explorer (~90 s)
- Open **Blockchain Explorer**.
- Search by block index (`1`) and filter by mechanism (`PoW`, `PoS`).
- Click **Verify chain integrity** → green success banner.
- Enable **Simulate tampering on a copy**, keep Block `1` selected (or pick another block), and point to:
  - **Original stored hash** vs **Recomputed hash after edit** (completely different!).
  - Click **Verify chain integrity** → warning flagging the tampered block.
  - Disable the toggle and verify again → real chain is completely untouched.

### 6. About Page (~30 s)
- Close on **About the project**, highlighting architecture, security guardrails, honest limitations, and future enhancements.
