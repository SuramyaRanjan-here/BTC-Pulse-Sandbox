# BTCPulse — Proof-of-Work, Consensus & Halving Virtual Sandbox

**BTCPulse** is a Cisco Packet Tracer-inspired educational simulator for exploring **SHA-256 block chaining**, **Proof-of-Work (PoW) nonce mining**, **tamper detection**, **multi-node chain propagation**, **Bitcoin's 21M supply & halving eras**, and **mining hardware/cooling economics** in a zero-hardware virtual sandbox.

---

## Why I Built This

Abstract blockchain concepts like hash chaining, cascading tamper invalidation, longest-chain consensus, and halving economics are easiest to grasp when you can break things safely and watch what happens in real time. BTCPulse lets learners, students, and reviewers experiment interactively without buying ASIC hardware or managing a live node.

---

## Key Features

### 1. Chain & Proof-of-Work Lab (`backend/blockchain.py`, `frontend/chain_lab.py`)
* **SHA-256 Block Fingerprinting:** Computes block hashes from block index, timestamp, payload data, `previous_hash`, and `nonce`.
* **Interactive Nonce Mining:** Searches for a `nonce` matching a chosen leading-zero difficulty target and reports attempt counts and mining time.
* **Tamper Detection & Re-Mining:** Edit any historical block's data to see immediate hash/link invalidation and downstream effects, then re-mine blocks to restore chain validity.
* **Export / Import Lab State (`.json`):** Save or reload simulation snapshots anytime without requiring a login or database.

### 2. Multi-Node P2P Consensus (`backend/network.py`)
* Simulates multiple virtual nodes across regions broadcasting chains to peers.
* Demonstrates peer validation and longest-valid-chain adoption when a node broadcasts a valid chain or attempts to share an invalid/tampered chain.

### 3. Halving Schedule, 21M Supply & Hardware Economics (`backend/halving.py`, `frontend/halving_lab.py`)
* **21 Million Supply & Halving Eras:** Models block rewards starting at **50 BTC** and halving every **210,000 blocks**, tracking cumulative supply toward the 21M cap.
* **Hardware & Infrastructure Presets:** Compare real-world hardware profiles—such as **NerdMiner NerdQaxe++** and **Canaan Avalon Q**—alongside infrastructure details like **control boards**, **PDUs (Power Distribution Units)**, **hydro cooling**, and **immersion cooling** racks.
* **Live Network Sync (with Safe Fallback):** Pulls live Bitcoin market/network figures when online and falls back smoothly to default values if offline or rate-limited.

---

## Project Structure

```text
BTCPulse/
├── app.py                  # Root Streamlit application & sidebar lab controls
├── requirements.txt        # Python dependencies
├── .gitignore
├── README.md
├── backend/
│   ├── __init__.py
│   ├── blockchain.py       # Block, SHA-256 hashing, PoW mining, tamper validation, JSON I/O
│   ├── halving.py          # 21M supply cap, halving eras, hardware/cooling presets, live sync
│   └── network.py          # Multi-node propagation & longest-chain consensus logic
└── frontend/
    ├── __init__.py
    ├── styles.py           # Theme styling and visual card rules
    ├── chain_lab.py        # Interactive Chain & PoW Lab UI
    └── halving_lab.py      # Halving schedule, charts & hardware economics UI
```

---

## Run Locally

1. **Clone the repository and enter the folder:**
   ```bash
   git clone <your-repo-url>
   cd BTCPulse
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the app:**
   ```bash
   python -m streamlit run app.py
   ```

---

## Deployment Notes

You can deploy BTCPulse directly from GitHub on **Streamlit Community Cloud** (or a free web host) by pointing it to `app.py` and `requirements.txt`. On free tiers, apps may sleep after periods of inactivity and take a few seconds to wake up on the first visit.

---

## Disclaimer

BTCPulse is an educational simulation and modeling tool. Mining economics estimates are approximate illustrations based on user-selected inputs, hardware presets, and simulated scenarios—not financial or investment advice.