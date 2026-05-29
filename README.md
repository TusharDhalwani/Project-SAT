# Project SAT — Sovereign Audit Ledger Protocol v1.0.4
## Rajasthan Pilot Demo
**(c) 2026 Tushar Dhalwani. All Rights Reserved.**

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## What's Built

| Module | Status |
|--------|--------|
| Nerve Center Dashboard | ✅ Full |
| Cryptographic Hashing (SHA-256) | ✅ Real |
| HMAC JS Signature (MEITY) | ✅ Real |
| Append-Only SQLite Ledger | ✅ Real |
| Chain Integrity Verifier | ✅ Real |
| ZKP Engine (Groth16 simulated) | ✅ Demo |
| 180-min SLA Tracker | ✅ Full |
| NIKSHAY Mock Integration | ✅ Full |
| Sovereign Receipt Generator | ✅ Full |

---

## Architecture
- **Database:** SQLite (append-only, no DELETE triggers in production)
- **Hashing:** SHA-256 for content + block hash chaining
- **Signing:** HMAC-SHA256 with sovereign key
- **ZKP:** Simulated Groth16 on BN128 curve (swap for py_ecc in production)
- **Frontend:** Streamlit with custom CSS

---

## For Production Upgrade
1. Replace SQLite with PostgreSQL + row-level security
2. Replace simulated ZKP with `py_ecc` (real Groth16)
3. Load `SECRET_KEY` from environment variable / HSM
4. Add NIKSHAY live API credentials (NIC)
5. Deploy on NIC cloud / MeitY GovCloud
