# Project Workflow

## 1. Proof of Work (PoW) Mining Workflow

```mermaid
flowchart LR
    Start["User enters transactions & difficulty (1-5)"] --> Parse["parse_transactions()"]
    Parse --> Verify["chain.verify()"]
    Verify -->|Invalid| Abort["Raise BlockchainError"]
    Verify -->|Valid| Create["Create unfinalized PoW Block"]
    Create --> Loop["Increment nonce from 0"]
    Loop --> Hash["Compute canonical SHA-256 hash"]
    Hash --> Check{"Starts with target zeros?"}
    Check -->|No, within limits| Loop
    Check -->|Timeout / attempt cap| Fail["Raise MiningError (chain unchanged)"]
    Check -->|Yes| Store["Finalize & chain.add_block(copy)"]
    Store --> Record["Save MiningResult + sample_attempts"]
```

## 2. Proof of Stake (PoS) Validation Workflow

```mermaid
flowchart LR
    Reg["Register validators (name, finite stake > 0)"] --> CheckV{"Validators available?"}
    CheckV -->|No| Warn["Raise NoValidatorsError"]
    CheckV -->|Yes| Verify["chain.verify()"]
    Verify -->|Invalid| Abort["Raise BlockchainError"]
    Verify -->|Valid| Create["Create unfinalized PoS Block"]
    Create --> Select["Weighted PRNG select_validator()"]
    Select --> Finalize["block.finalize() & chain.add_block(copy)"]
    Finalize --> Recheck["chain.verify()"]
    Recheck --> Save["Append to PoS.history & session_state"]
```

## 3. Explorer Safe Tampering Workflow

```mermaid
flowchart TD
    Open["User opens Blockchain Explorer"] --> Toggle{"Tamper toggle enabled?"}
    Toggle -->|No| Real["Inspect real session chain"]
    Toggle -->|Yes| Copy["Create copy.deepcopy(chain)"]
    Copy --> Pick["Select target block (>= 1, default 1)"]
    Pick --> Edit["Alter transaction text on COPY only"]
    Edit --> Compare["Show original hash vs recomputed hash"]
    Real --> Verify["chain.verify()"]
    Compare --> Verify
    Verify --> Filter["Apply bounded search & mechanism filter"]
    Filter --> Display["Render block expanders & integrity status"]
```

## 4. Development & Verification Workflow

1. Edit module code preserving backward-compatible interfaces.
2. Run Python syntax/compile verification (`python -m compileall`).
3. Run unit, edge-case, security regression, and Streamlit `AppTest` checks (`pytest`).
4. Review `git status` and `git diff` and scan for secrets before any commit.
5. Wait for explicit approval before committing, pushing, or deploying.
