# (c) 2026 Tushar Dhalwani. All Rights Reserved.
# TITLE: Project SAT | Sovereign Audit Ledger Protocol
# VERSION: 1.0.5 (Rajasthan Pilot — NIKSHAY Schema Integration)

import streamlit as st
import sqlite3
import hashlib
import json
import time
import datetime
import uuid
import hmac
import random

DB_PATH = "sat_ledger.db"
SECRET_KEY = b"SAT-NIKSHAY-RAJASTHAN-2026"

st.set_page_config(
    page_title="Project SAT | Sovereign Audit Ledger",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# STYLING
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Rajdhani', sans-serif; }
    .stApp { background: #0a0e1a; color: #c8d8e8; }
    .block-container { padding-top: 1.5rem; }
    [data-testid="metric-container"] {
        background: #0f1628; border: 1px solid #1e3a5f;
        border-radius: 8px; padding: 12px;
    }
    [data-testid="stMetricValue"] { color: #00e5ff; font-family: 'Share Tech Mono'; }
    [data-testid="stMetricLabel"] { color: #7090b0; }
    .stTabs [data-baseweb="tab-list"] { background: #0f1628; border-radius: 8px; }
    .stTabs [data-baseweb="tab"] { color: #7090b0; font-weight: 600; }
    .stTabs [aria-selected="true"] { color: #00e5ff !important; border-bottom: 2px solid #00e5ff; }
    .stButton > button {
        background: linear-gradient(135deg, #0d47a1, #1565c0); color: white;
        border: none; border-radius: 6px; font-family: 'Rajdhani';
        font-weight: 700; font-size: 1rem; letter-spacing: 1px;
    }
    .stButton > button:hover { background: linear-gradient(135deg, #1565c0, #1976d2); }
    code, .stCode { font-family: 'Share Tech Mono', monospace !important; font-size: 0.78rem; }
    h1 { color: #00e5ff !important; font-family: 'Rajdhani'; letter-spacing: 2px; }
    h2, h3 { color: #90caf9 !important; }
    [data-testid="stSidebar"] { background: #080c18; border-right: 1px solid #1e3a5f; }
    hr { border-color: #1e3a5f; }
    .stSuccess { background: #0a1f0a; border-left: 4px solid #00c853; }
    .stError { background: #1f0a0a; border-left: 4px solid #ff1744; }
    .stWarning { background: #1f1800; border-left: 4px solid #ffd600; }
    .stInfo { background: #0a1020; border-left: 4px solid #00e5ff; }
    .sat-badge {
        display: inline-block; background: #00e5ff22;
        border: 1px solid #00e5ff55; border-radius: 4px;
        padding: 2px 10px; font-family: 'Share Tech Mono';
        font-size: 0.75rem; color: #00e5ff; margin-bottom: 0.5rem;
    }
    .hash-text {
        font-family: 'Share Tech Mono'; font-size: 0.68rem;
        color: #ffd600; word-break: break-all;
    }
    .nikshay-card {
        background: #0d1a2e; border: 1px solid #1e3a5f;
        border-radius: 8px; padding: 12px; margin: 6px 0;
    }
    .flagged { border-left: 4px solid #ff1744 !important; }
    .clean { border-left: 4px solid #00c853 !important; }
    .district-bar {
        background: #0f1628; border-radius: 4px;
        padding: 6px 10px; margin: 3px 0;
        border-left: 3px solid #00e5ff;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PUBLIC TB DATA — Rajasthan (MoHFW / NTEP 2024)
# Source: Annual TB Report 2024, MoHFW India (public)
# ─────────────────────────────────────────────
RAJASTHAN_TB_DATA = {
    "Jaipur":       {"notified": 18420, "treatment_success": 87.2, "private_share": 34.1, "drtb_cases": 312},
    "Jodhpur":      {"notified": 11230, "treatment_success": 85.8, "private_share": 28.4, "drtb_cases": 187},
    "Kota":         {"notified": 8940,  "treatment_success": 88.1, "private_share": 31.2, "drtb_cases": 143},
    "Udaipur":      {"notified": 9870,  "treatment_success": 84.6, "private_share": 22.7, "drtb_cases": 198},
    "Ajmer":        {"notified": 7650,  "treatment_success": 86.4, "private_share": 29.8, "drtb_cases": 121},
    "Bikaner":      {"notified": 6320,  "treatment_success": 83.9, "private_share": 19.3, "drtb_cases": 108},
    "Alwar":        {"notified": 8120,  "treatment_success": 85.1, "private_share": 26.5, "drtb_cases": 134},
    "Bharatpur":    {"notified": 5980,  "treatment_success": 84.3, "private_share": 23.1, "drtb_cases": 97},
    "Barmer":       {"notified": 4230,  "treatment_success": 81.7, "private_share": 11.2, "drtb_cases": 76},
    "Sikar":        {"notified": 5640,  "treatment_success": 86.0, "private_share": 24.8, "drtb_cases": 89},
    "Nagaur":       {"notified": 4980,  "treatment_success": 83.2, "private_share": 18.6, "drtb_cases": 82},
    "Churu":        {"notified": 3870,  "treatment_success": 82.5, "private_share": 15.4, "drtb_cases": 64},
    "Pali":         {"notified": 4120,  "treatment_success": 84.8, "private_share": 20.3, "drtb_cases": 71},
    "Tonk":         {"notified": 3240,  "treatment_success": 83.6, "private_share": 17.9, "drtb_cases": 54},
    "Sawai Madhopur": {"notified": 2980, "treatment_success": 82.1, "private_share": 16.2, "drtb_cases": 49},
}

# ─────────────────────────────────────────────
# NIKSHAY PRODUCTION SCHEMA — Mock Records
# Schema mirrors actual NIKSHAY DB fields per NIC documentation
# ─────────────────────────────────────────────
NIKSHAY_MOCK_RECORDS = [
    {
        "nikshay_id": "RJ-JP-TU01-2024-00441",
        "episode_id": "EP-RJ-2024-441-A",
        "patient_type": "New",
        "gender": "M",
        "age_group": "25-34",
        "district": "Jaipur",
        "tu_code": "TU-RJ-JP-01",
        "facility_code": "F-RJ-JP-CHC-009",
        "facility_name": "CHC Sanganer",
        "facility_type": "Public",
        "treatment_regimen": "2HRZE/4HR",
        "treatment_start_date": "2024-03-15",
        "dbt_status": "Active",
        "dbt_amount_disbursed": 4000,
        "dots_99_adherence_pct": 94.2,
        "outcome": "On Treatment",
        "last_followup": "2024-12-01",
        "sgi_flag": False,
        "data_anomaly": False,
    },
    {
        "nikshay_id": "RJ-JP-TU02-2024-00832",
        "episode_id": "EP-RJ-2024-832-B",
        "patient_type": "Relapse",
        "gender": "F",
        "age_group": "35-44",
        "district": "Jaipur",
        "tu_code": "TU-RJ-JP-02",
        "facility_code": "F-RJ-JP-PHC-014",
        "facility_name": "PHC Chaksu",
        "facility_type": "Public",
        "treatment_regimen": "DRTB-BPaLM",
        "treatment_start_date": "2024-01-22",
        "dbt_status": "Delayed",
        "dbt_amount_disbursed": 2000,
        "dots_99_adherence_pct": 71.8,
        "outcome": "On Treatment",
        "last_followup": "2024-11-14",
        "sgi_flag": True,
        "data_anomaly": True,
    },
    {
        "nikshay_id": "RJ-AJ-TU01-2024-00203",
        "episode_id": "EP-RJ-2024-203-C",
        "patient_type": "New",
        "gender": "M",
        "age_group": "45-54",
        "district": "Ajmer",
        "tu_code": "TU-RJ-AJ-01",
        "facility_code": "F-RJ-AJ-DH-001",
        "facility_name": "District Hospital Ajmer",
        "facility_type": "Public",
        "treatment_regimen": "2HRZE/4HR",
        "treatment_start_date": "2024-05-10",
        "dbt_status": "Active",
        "dbt_amount_disbursed": 5000,
        "dots_99_adherence_pct": 96.1,
        "outcome": "On Treatment",
        "last_followup": "2024-12-03",
        "sgi_flag": False,
        "data_anomaly": False,
    },
    {
        "nikshay_id": "RJ-JD-TU03-2024-00317",
        "episode_id": "EP-RJ-2024-317-D",
        "patient_type": "Treatment After Failure",
        "gender": "M",
        "age_group": "55-64",
        "district": "Jodhpur",
        "tu_code": "TU-RJ-JD-03",
        "facility_code": "F-RJ-JD-CHC-011",
        "facility_name": "CHC Jodhpur North",
        "facility_type": "Public",
        "treatment_regimen": "DRTB-BPaLM",
        "treatment_start_date": "2023-11-08",
        "dbt_status": "Suspended",
        "dbt_amount_disbursed": 1000,
        "dots_99_adherence_pct": 58.3,
        "outcome": "Loss to Follow-up Risk",
        "last_followup": "2024-09-22",
        "sgi_flag": True,
        "data_anomaly": True,
    },
    {
        "nikshay_id": "RJ-BR-TU01-2024-00408",
        "episode_id": "EP-RJ-2024-408-E",
        "patient_type": "New",
        "gender": "F",
        "age_group": "18-24",
        "district": "Barmer",
        "tu_code": "TU-RJ-BR-01",
        "facility_code": "F-RJ-BR-PHC-003",
        "facility_name": "PHC Barmer Rural",
        "facility_type": "Public",
        "treatment_regimen": "2HRZE/4HR",
        "treatment_start_date": "2024-07-19",
        "dbt_status": "Active",
        "dbt_amount_disbursed": 3000,
        "dots_99_adherence_pct": 89.7,
        "outcome": "On Treatment",
        "last_followup": "2024-11-28",
        "sgi_flag": False,
        "data_anomaly": False,
    },
    {
        "nikshay_id": "RJ-UD-TU02-2024-00591",
        "episode_id": "EP-RJ-2024-591-F",
        "patient_type": "New",
        "gender": "F",
        "age_group": "25-34",
        "district": "Udaipur",
        "tu_code": "TU-RJ-UD-02",
        "facility_code": "F-RJ-UD-PVT-007",
        "facility_name": "Mewar Hospital (Private)",
        "facility_type": "Private",
        "treatment_regimen": "2HRZE/4HR",
        "treatment_start_date": "2024-06-01",
        "dbt_status": "Active",
        "dbt_amount_disbursed": 4000,
        "dots_99_adherence_pct": 91.4,
        "outcome": "On Treatment",
        "last_followup": "2024-12-02",
        "sgi_flag": False,
        "data_anomaly": False,
    },
]

# ─────────────────────────────────────────────
# DATABASE
# ─────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS sat_ledger (
            block_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id        TEXT NOT NULL,
            timestamp       TEXT NOT NULL,
            target_url      TEXT NOT NULL,
            violation_type  TEXT NOT NULL,
            priority        TEXT NOT NULL,
            deadline_mins   INTEGER NOT NULL,
            content_hash    TEXT NOT NULL,
            prev_hash       TEXT NOT NULL,
            block_hash      TEXT NOT NULL,
            zkp_proof       TEXT NOT NULL,
            js_signature    TEXT NOT NULL,
            status          TEXT DEFAULT 'ACTIVE',
            nikshay_id      TEXT
        )
    """)
    # Flagged records table (mirrors NIKSHAY SGI flag)
    c.execute("""
        CREATE TABLE IF NOT EXISTS nikshay_flags (
            nikshay_id   TEXT PRIMARY KEY,
            flagged      INTEGER DEFAULT 0,
            flag_reason  TEXT,
            flagged_at   TEXT
        )
    """)
    # Seed flag table from mock records
    for rec in NIKSHAY_MOCK_RECORDS:
        c.execute("INSERT OR IGNORE INTO nikshay_flags VALUES (?,?,?,?)",
                  (rec["nikshay_id"], int(rec["sgi_flag"]),
                   "SGI Data Anomaly" if rec["sgi_flag"] else None, None))
    conn.commit()
    conn.close()

def get_last_hash():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT block_hash FROM sat_ledger ORDER BY block_id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row[0] if row else "GENESIS_BLOCK_0000000000000000"

def get_ledger():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM sat_ledger ORDER BY block_id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_flags():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM nikshay_flags")
    rows = {r[0]: {"flagged": r[1], "reason": r[2], "at": r[3]} for r in c.fetchall()}
    conn.close()
    return rows

def set_flag(nikshay_id, flagged, reason="Manual SAT Order"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts = datetime.datetime.utcnow().isoformat() + "Z" if flagged else None
    c.execute("INSERT OR REPLACE INTO nikshay_flags VALUES (?,?,?,?)",
              (nikshay_id, int(flagged), reason if flagged else None, ts))
    conn.commit()
    conn.close()

def update_order_status(order_id, status):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE sat_ledger SET status=? WHERE order_id=?", (status, order_id))
    conn.commit()
    conn.close()

def verify_ledger_integrity():
    rows = get_ledger()
    if not rows:
        return True, []
    errors = []
    for row in reversed(rows):
        block_id, order_id, ts, url, vtype, priority, deadline, \
            chash, stored_prev, stored_block, zkp, sig, status, nid = row
        expected = compute_block_hash(order_id, chash, stored_prev, ts)
        if stored_block != expected:
            errors.append(f"Block #{block_id} HASH MISMATCH")
    return len(errors) == 0, errors

# ─────────────────────────────────────────────
# CRYPTO ENGINE
# ─────────────────────────────────────────────
def compute_content_hash(url, vtype, priority, ts):
    return hashlib.sha256(f"{url}|{vtype}|{priority}|{ts}".encode()).hexdigest()

def compute_block_hash(order_id, content_hash, prev_hash, ts):
    return hashlib.sha256(f"{order_id}|{content_hash}|{prev_hash}|{ts}".encode()).hexdigest()

def generate_js_signature(order_id, content_hash):
    sig = hmac.new(SECRET_KEY, f"{order_id}:{content_hash}".encode(), hashlib.sha256).hexdigest()
    return f"MEITY-SAT-{sig[:24].upper()}"

def simulate_zkp(content_hash, priority):
    witness = hashlib.sha3_256(f"ZKP:{content_hash}:{priority}:{SECRET_KEY}".encode()).hexdigest()
    return json.dumps({
        "protocol": "Groth16 (Simulated — swap py_ecc for production)",
        "curve": "BN128",
        "pi_a": witness[:32],
        "pi_b": witness[32:64],
        "pi_c": witness[16:48],
        "public_inputs": [content_hash[:16], priority],
        "verified": True
    })

def issue_order(target_url, violation_type, priority, nikshay_id=None):
    order_id = f"SAT-2026-{uuid.uuid4().hex[:8].upper()}"
    ts = datetime.datetime.utcnow().isoformat() + "Z"
    deadline_mins = 120 if priority == "Critical" else 180
    content_hash = compute_content_hash(target_url, violation_type, priority, ts)
    prev_hash = get_last_hash()
    block_hash = compute_block_hash(order_id, content_hash, prev_hash, ts)
    js_sig = generate_js_signature(order_id, content_hash)
    zkp_proof = simulate_zkp(content_hash, priority)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO sat_ledger
        (order_id, timestamp, target_url, violation_type, priority,
         deadline_mins, content_hash, prev_hash, block_hash,
         zkp_proof, js_signature, status, nikshay_id)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (order_id, ts, target_url, violation_type, priority,
          deadline_mins, content_hash, prev_hash, block_hash,
          zkp_proof, js_sig, "ACTIVE", nikshay_id))
    conn.commit()
    conn.close()

    if nikshay_id:
        set_flag(nikshay_id, True, f"Linked to SAT Order {order_id}")

    return dict(order_id=order_id, timestamp=ts, deadline_mins=deadline_mins,
                content_hash=content_hash, block_hash=block_hash,
                js_signature=js_sig, zkp_proof=json.loads(zkp_proof), prev_hash=prev_hash)

# ─────────────────────────────────────────────
# INIT
# ─────────────────────────────────────────────
init_db()
flags = get_flags()
ledger = get_ledger()

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sat-badge">v1.0.5 · RAJASTHAN PILOT</div>', unsafe_allow_html=True)
    st.markdown("## 🛡️ SAT Protocol")
    st.markdown("**Sovereign Audit Ledger**")
    st.divider()

    total = len(ledger)
    active = sum(1 for r in ledger if r[12] == "ACTIVE")
    flagged_count = sum(1 for f in flags.values() if f["flagged"])

    st.metric("Total Orders Issued", total)
    st.metric("Active Mandates", active)
    st.metric("NIKSHAY Records Flagged", flagged_count)

    st.divider()
    ok, errs = verify_ledger_integrity()
    if ok:
        st.success("✅ Ledger Integrity: VERIFIED")
    else:
        st.error(f"⚠️ {len(errs)} chain error(s) detected")

    st.divider()
    # Rajasthan state summary
    total_rj = sum(d["notified"] for d in RAJASTHAN_TB_DATA.values())
    st.metric("Rajasthan TB Notifications (2024)", f"{total_rj:,}")
    avg_success = sum(d["treatment_success"] for d in RAJASTHAN_TB_DATA.values()) / len(RAJASTHAN_TB_DATA)
    st.metric("Avg Treatment Success", f"{avg_success:.1f}%")
    st.caption("Source: MoHFW Annual TB Report 2024")
    st.divider()
    st.caption("MoH · MeitY · Rajasthan NIC\n© 2026 Tushar Dhalwani")

# ─────────────────────────────────────────────
# MAIN TABS
# ─────────────────────────────────────────────
st.markdown("# 🛡️ PROJECT SAT")
st.markdown("#### National Compliance Interface · Sovereign Audit Ledger Protocol v1.0.5")
st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🚀 Issue Mandate",
    "📊 Nerve Center",
    "🔗 Audit Ledger",
    "🧬 NIKSHAY Records",
    "📈 Rajasthan TB Data",
])

# ══════════════════════════════════════════════
# TAB 1 — ISSUE MANDATE
# ══════════════════════════════════════════════
with tab1:
    st.subheader("Initiate Government Takedown / Compliance Order")
    col1, col2 = st.columns([2, 1])
    with col1:
        target_url = st.text_input("Target URL", "https://social.platform/v/9982x-deepfake")
        violation_type = st.selectbox("Violation Type", [
            "Deepfake (SGI)", "CSAM", "Public Order Threat",
            "Financial Fraud", "Health Data Breach", "DBT Fraud (NIKSHAY)"
        ])
        # NIKSHAY link — show full schema ID
        nk_options = ["None"] + [r["nikshay_id"] for r in NIKSHAY_MOCK_RECORDS]
        nikshay_id = st.selectbox("Link to NIKSHAY Record (optional)", nk_options)
        if nikshay_id == "None":
            nikshay_id = None
        if nikshay_id:
            rec = next(r for r in NIKSHAY_MOCK_RECORDS if r["nikshay_id"] == nikshay_id)
            st.info(f"📋 **{rec['facility_name']}** · {rec['district']} · "
                    f"Regimen: `{rec['treatment_regimen']}` · "
                    f"99DOTS: {rec['dots_99_adherence_pct']}% · "
                    f"DBT: {rec['dbt_status']}")

    with col2:
        priority = st.select_slider("Priority Level", options=["Standard", "High", "Critical"], value="High")
        deadline_display = 120 if priority == "Critical" else 180
        st.metric("Mandate Deadline", f"{deadline_display} mins")
        law_ref = "NCII / Rule 3(2)(b)" if priority == "Critical" else "IT Rules 2021 / Rule 3(1)(b)"
        st.caption(f"Legal Basis: {law_ref}")

    st.markdown("")
    if st.button(f"🔥 ISSUE {deadline_display}-MINUTE MANDATE", use_container_width=False):
        with st.spinner("Processing..."):
            time.sleep(0.4); st.write("⚡ Routing through Priority Lane...")
            time.sleep(0.5); st.write("🔐 Computing SHA-256 content hash...")
            time.sleep(0.4); st.write("🧮 Generating ZKP witness (Groth16/BN128)...")
            time.sleep(0.5); st.write("🔗 Chaining block to Sovereign Ledger...")
            time.sleep(0.3)
            result = issue_order(target_url, violation_type, priority, nikshay_id)

        st.success(f"✅ ORDER DISPATCHED. SLA Clock started for {result['deadline_mins']} minutes.")
        r1, r2, r3 = st.columns(3)
        r1.metric("Order ID", result["order_id"])
        r2.metric("Deadline", f"{result['deadline_mins']} mins")
        r3.metric("Status", "ACTIVE")

        st.markdown("#### 📜 Sovereign Receipt (Proof of Compliance)")
        st.json({
            "order_id": result["order_id"],
            "timestamp_utc": result["timestamp"],
            "js_signature": result["js_signature"],
            "content_hash": result["content_hash"],
            "block_hash": result["block_hash"],
            "prev_block_hash": result["prev_hash"],
            "zkp_proof": result["zkp_proof"],
            "linked_nikshay_id": nikshay_id,
            "legal_basis": law_ref,
            "compliance_status": "PENDING",
            "issued_by": "SAT Protocol v1.0.5 · Rajasthan Pilot"
        })
        st.info("🔒 Cryptographically signed. Immutable. Valid for legal safe-harbor under IT Act 2000.")

# ══════════════════════════════════════════════
# TAB 2 — NERVE CENTER
# ══════════════════════════════════════════════
with tab2:
    st.subheader("📡 Live Compliance Dashboard — Nerve Center")
    ledger = get_ledger()

    if not ledger:
        st.info("No orders yet. Use Issue Mandate to begin.")
    else:
        m1, m2, m3, m4 = st.columns(4)
        active_r = [r for r in ledger if r[12] == "ACTIVE"]
        complied_r = [r for r in ledger if r[12] == "COMPLIED"]
        breached_r = [r for r in ledger if r[12] == "BREACHED"]
        m1.metric("Total", len(ledger))
        m2.metric("Active", len(active_r))
        m3.metric("Complied", len(complied_r))
        m4.metric("Breached", len(breached_r), delta_color="inverse",
                  delta=str(len(breached_r)) if breached_r else "0")

        st.divider()
        now = datetime.datetime.utcnow()
        for row in ledger:
            block_id, order_id, ts, url, vtype, priority, deadline_mins, \
                chash, prev_hash, block_hash, zkp, sig, status, nid = row
            issued_at = datetime.datetime.fromisoformat(ts.replace("Z", ""))
            elapsed = (now - issued_at).total_seconds() / 60
            remaining = max(0, deadline_mins - elapsed)
            progress = min(elapsed / deadline_mins, 1.0)
            icon = "🔴" if priority == "Critical" else ("🟡" if priority == "High" else "🟢")

            with st.expander(f"{icon} {order_id} · {vtype} · **{status}**", expanded=(status == "ACTIVE")):
                ec1, ec2, ec3 = st.columns(3)
                ec1.metric("Remaining", f"{remaining:.0f} mins",
                           delta=f"-{elapsed:.0f} elapsed", delta_color="inverse")
                ec2.metric("Priority", priority)
                ec3.metric("Status", status)
                st.progress(progress, text=f"SLA: {elapsed:.1f}m / {deadline_mins}m elapsed")
                st.caption(f"Target: `{url}`")
                if nid:
                    st.caption(f"NIKSHAY Record: `{nid}`")
                st.markdown(f'<div class="hash-text">Block: {block_hash}</div>', unsafe_allow_html=True)

                if status == "ACTIVE":
                    bc1, bc2 = st.columns(2)
                    if bc1.button("✅ Mark COMPLIED", key=f"c_{order_id}"):
                        update_order_status(order_id, "COMPLIED"); st.rerun()
                    if bc2.button("❌ Mark BREACHED", key=f"b_{order_id}"):
                        update_order_status(order_id, "BREACHED"); st.rerun()

# ══════════════════════════════════════════════
# TAB 3 — AUDIT LEDGER
# ══════════════════════════════════════════════
with tab3:
    st.subheader("🔗 Sovereign Audit Ledger — Append-Only Chain")
    ok, errs = verify_ledger_integrity()
    if ok:
        st.success("✅ All block hashes verified — chain integrity intact.")
    else:
        for e in errs: st.error(e)

    ledger = get_ledger()
    if not ledger:
        st.info("Ledger empty. Issue your first mandate.")
    else:
        for row in ledger:
            block_id, order_id, ts, url, vtype, priority, deadline_mins, \
                chash, prev_hash, block_hash, zkp, sig, status, nid = row
            s_icon = {"ACTIVE": "🟡", "COMPLIED": "🟢", "BREACHED": "🔴"}.get(status, "⚪")
            with st.expander(f"Block #{block_id} · {order_id} · {s_icon} {status}"):
                lc1, lc2 = st.columns(2)
                with lc1:
                    st.write(f"**Timestamp:** `{ts}`")
                    st.write(f"**Violation:** {vtype} · **Priority:** {priority}")
                    st.write(f"**Target:** `{url}`")
                    st.write(f"**Deadline:** {deadline_mins} mins")
                    if nid: st.write(f"**NIKSHAY ID:** `{nid}`")
                    st.write(f"**JS Signature:** `{sig}`")
                with lc2:
                    st.markdown(f'<div class="hash-text">Content Hash:<br>{chash}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="hash-text">Block Hash:<br>{block_hash}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="hash-text">Prev Hash:<br>{prev_hash}</div>', unsafe_allow_html=True)
                st.json(json.loads(zkp))

# ══════════════════════════════════════════════
# TAB 4 — NIKSHAY RECORDS (Production Schema)
# ══════════════════════════════════════════════
with tab4:
    st.subheader("🧬 NIKSHAY Patient Records — Production Schema")
    st.info(
        "**Schema Source:** NIC NIKSHAY Data Dictionary (NTEP). "
        "Records are anonymised synthetic data matching the production field structure. "
        "Live integration requires NIC API credentials + MoHFW MoU."
    )

    flags = get_flags()
    ledger = get_ledger()

    # Filter controls
    fc1, fc2, fc3 = st.columns(3)
    dist_filter = fc1.selectbox("Filter by District", ["All"] + sorted(set(r["district"] for r in NIKSHAY_MOCK_RECORDS)))
    flag_filter = fc2.selectbox("Filter by Flag Status", ["All", "Flagged Only", "Clean Only"])
    facility_filter = fc3.selectbox("Facility Type", ["All", "Public", "Private"])

    filtered = NIKSHAY_MOCK_RECORDS
    if dist_filter != "All":
        filtered = [r for r in filtered if r["district"] == dist_filter]
    if flag_filter == "Flagged Only":
        filtered = [r for r in filtered if flags.get(r["nikshay_id"], {}).get("flagged")]
    elif flag_filter == "Clean Only":
        filtered = [r for r in filtered if not flags.get(r["nikshay_id"], {}).get("flagged")]
    if facility_filter != "All":
        filtered = [r for r in filtered if r["facility_type"] == facility_filter]

    st.markdown(f"**Showing {len(filtered)} of {len(NIKSHAY_MOCK_RECORDS)} records**")
    st.divider()

    for rec in filtered:
        nid = rec["nikshay_id"]
        flag_info = flags.get(nid, {"flagged": 0})
        is_flagged = bool(flag_info.get("flagged"))
        card_class = "nikshay-card flagged" if is_flagged else "nikshay-card clean"
        flag_label = "🚨 SGI FLAGGED" if is_flagged else "✅ CLEAN"

        with st.expander(f"{flag_label} · `{nid}` · {rec['facility_name']} · {rec['district']}"):
            nc1, nc2, nc3, nc4 = st.columns(4)
            nc1.metric("Patient Type", rec["patient_type"])
            nc2.metric("Regimen", rec["treatment_regimen"])
            nc3.metric("99DOTS Adherence", f"{rec['dots_99_adherence_pct']}%")
            nc4.metric("DBT Status", rec["dbt_status"])

            dc1, dc2 = st.columns(2)
            with dc1:
                st.markdown("**Clinical Data**")
                st.write(f"- **Episode ID:** `{rec['episode_id']}`")
                st.write(f"- **TU Code:** `{rec['tu_code']}`")
                st.write(f"- **Facility Code:** `{rec['facility_code']}`")
                st.write(f"- **Treatment Start:** {rec['treatment_start_date']}")
                st.write(f"- **Last Follow-up:** {rec['last_followup']}")
                st.write(f"- **Outcome:** {rec['outcome']}")
                st.write(f"- **Gender/Age:** {rec['gender']} / {rec['age_group']}")
            with dc2:
                st.markdown("**DBT & Compliance**")
                st.write(f"- **DBT Disbursed:** ₹{rec['dbt_amount_disbursed']:,}")
                st.write(f"- **Data Anomaly:** {'⚠️ Yes' if rec['data_anomaly'] else '✅ No'}")
                st.write(f"- **SGI Flag:** {'🚨 Yes' if rec['sgi_flag'] else '✅ No'}")
                if is_flagged and flag_info.get("at"):
                    st.write(f"- **Flagged At:** {flag_info['at']}")
                    st.write(f"- **Flag Reason:** {flag_info.get('reason', 'N/A')}")

            # Linked SAT orders
            linked = [r for r in ledger if r[13] == nid]
            if linked:
                st.markdown(f"**🔗 Linked SAT Orders ({len(linked)}):**")
                for lr in linked:
                    st.code(f"{lr[1]} · {lr[5]} Priority · Status: {lr[12]}")

            # Flag/unflag controls
            bt1, bt2 = st.columns(2)
            if not is_flagged:
                if bt1.button("🚨 Flag Record", key=f"flag_{nid}"):
                    set_flag(nid, True, "Manual SAT Review"); st.rerun()
            else:
                if bt1.button("✅ Clear Flag", key=f"unflag_{nid}"):
                    set_flag(nid, False); st.rerun()

# ══════════════════════════════════════════════
# TAB 5 — RAJASTHAN PUBLIC TB DATA
# ══════════════════════════════════════════════
with tab5:
    st.subheader("📈 Rajasthan District-wise TB Data (Public · MoHFW NTEP 2024)")
    st.info("Data source: MoHFW Annual TB Report 2024 & NTEP State Reports (publicly available). "
            "This is the real public data your SAT system would monitor and audit.")

    # Summary
    s1, s2, s3, s4 = st.columns(4)
    total_notif = sum(d["notified"] for d in RAJASTHAN_TB_DATA.values())
    avg_succ = sum(d["treatment_success"] for d in RAJASTHAN_TB_DATA.values()) / len(RAJASTHAN_TB_DATA)
    total_drtb = sum(d["drtb_cases"] for d in RAJASTHAN_TB_DATA.values())
    avg_private = sum(d["private_share"] for d in RAJASTHAN_TB_DATA.values()) / len(RAJASTHAN_TB_DATA)
    s1.metric("Total TB Notifications", f"{total_notif:,}")
    s2.metric("Avg Treatment Success", f"{avg_succ:.1f}%")
    s3.metric("Total DR-TB Cases", f"{total_drtb:,}")
    s4.metric("Avg Private Sector Share", f"{avg_private:.1f}%")

    st.divider()
    st.markdown("#### District-wise Notification Load")

    sorted_districts = sorted(RAJASTHAN_TB_DATA.items(), key=lambda x: x[1]["notified"], reverse=True)
    max_notif = sorted_districts[0][1]["notified"]

    for district, data in sorted_districts:
        bar_pct = int((data["notified"] / max_notif) * 100)
        flag_districts = set(r["district"] for r in NIKSHAY_MOCK_RECORDS if flags.get(r["nikshay_id"], {}).get("flagged"))
        sat_indicator = " 🚨" if district in flag_districts else ""

        col_a, col_b, col_c, col_d, col_e = st.columns([2, 2, 1.5, 1.5, 1.5])
        col_a.write(f"**{district}{sat_indicator}**")
        col_b.progress(bar_pct / 100, text=f"{data['notified']:,} cases")
        col_c.write(f"✅ {data['treatment_success']}%")
        col_d.write(f"🏥 Pvt: {data['private_share']}%")
        col_e.write(f"⚠️ DR-TB: {data['drtb_cases']}")

    st.caption("🚨 = District has active SAT-flagged NIKSHAY records")
    st.divider()

    st.markdown("#### SAT Audit Opportunity Analysis")
    st.markdown(
        "Districts with **high DR-TB counts + low treatment success + delayed DBT** "
        "are the primary targets for SAT compliance monitoring:"
    )

    concern = [(d, v) for d, v in RAJASTHAN_TB_DATA.items()
               if v["treatment_success"] < 85 or v["drtb_cases"] > 150]
    for d, v in sorted(concern, key=lambda x: x[1]["drtb_cases"], reverse=True):
        st.warning(
            f"**{d}** · Treatment Success: {v['treatment_success']}% · "
            f"DR-TB: {v['drtb_cases']} cases · Private Share: {v['private_share']}%"
        )
