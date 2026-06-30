import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.signal import welch
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="SmartVibe Premium Layer Analysis",
    page_icon="📊",
    layout="wide"
)

ICONS = {
    "dashboard": """
    <svg viewBox="0 0 24 24" fill="none">
        <path d="M4 13h6V4H4v9Zm0 7h6v-5H4v5Zm10 0h6v-9h-6v9Zm0-16v5h6V4h-6Z"
        stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>
    </svg>
    """,
    "building": """
    <svg viewBox="0 0 24 24" fill="none">
        <path d="M4 21h16M6 21V5.8C6 4.8 6.8 4 7.8 4h8.4c1 0 1.8.8 1.8 1.8V21M9 8h2M13 8h2M9 12h2M13 12h2M9 16h2M13 16h2"
        stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    </svg>
    """,
    "activity": """
    <svg viewBox="0 0 24 24" fill="none">
        <path d="M3 12h4l2.5-6 5 12 2.5-6h4"
        stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """,
    "cloud": """
    <svg viewBox="0 0 24 24" fill="none">
        <path d="M7 18h10a4 4 0 0 0 .8-7.9A6 6 0 0 0 6.5 8.4 4.8 4.8 0 0 0 7 18Z"
        stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>
    </svg>
    """,
    "settings": """
    <svg viewBox="0 0 24 24" fill="none">
        <path d="M12 15.2A3.2 3.2 0 1 0 12 8.8a3.2 3.2 0 0 0 0 6.4Z"
        stroke="currentColor" stroke-width="1.8"/>
        <path d="M19.4 13.5c.1-.5.1-1 .1-1.5s0-1-.1-1.5l2-1.5-2-3.4-2.4 1a8 8 0 0 0-2.6-1.5L14 2.5h-4l-.4 2.6A8 8 0 0 0 7 6.6l-2.4-1-2 3.4 2 1.5A9 9 0 0 0 4.5 12c0 .5 0 1 .1 1.5l-2 1.5 2 3.4 2.4-1a8 8 0 0 0 2.6 1.5l.4 2.6h4l.4-2.6a8 8 0 0 0 2.6-1.5l2.4 1 2-3.4-2-1.5Z"
        stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
    </svg>
    """,
}

def modern_title(icon_name, title, subtitle):
    st.markdown(
        f"""
        <div class="hero-panel">
            <div class="hero-glow"></div>
            <div class="hero-icon">{ICONS[icon_name]}</div>
            <div class="hero-copy">
                <div class="hero-kicker">REAL-TIME STRUCTURAL MONITORING</div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def card_heading(icon_name, text):
    st.markdown(
        f"""
        <div class="card-heading">
            <span class="card-icon">{ICONS[icon_name]}</span>
            <span>{text}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

def status_badge(status, text):
    st.markdown(
        f'<div class="status-badge status-{status}">{text}</div>',
        unsafe_allow_html=True,
    )

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700;800&display=swap');

:root {
    --ink: #17142f;
    --muted: #6b6f88;
    --panel: rgba(255, 255, 255, .78);
    --line: rgba(255, 255, 255, .66);
    --pink: #ff4f8b;
    --orange: #ff8a3d;
    --yellow: #ffd166;
    --cyan: #21d4fd;
    --blue: #3078ff;
    --violet: #8b5cf6;
    --green: #18c98b;
    --red: #ff4d5e;
    --shadow: 0 24px 70px rgba(43, 45, 92, .14);
}

html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
}

.stApp {
    color: var(--ink);
    background:
        radial-gradient(circle at 8% 8%, rgba(255, 79, 139, .22), transparent 30rem),
        radial-gradient(circle at 88% 10%, rgba(33, 212, 253, .28), transparent 34rem),
        radial-gradient(circle at 70% 92%, rgba(255, 209, 102, .26), transparent 30rem),
        linear-gradient(135deg, #fff7fb 0%, #eef7ff 42%, #f7f4ff 100%);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    opacity: .58;
    background-image:
        linear-gradient(rgba(48, 120, 255, .07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(48, 120, 255, .07) 1px, transparent 1px);
    background-size: 42px 42px;
    mask-image: linear-gradient(to bottom, #000 0%, transparent 78%);
}

.main .block-container {
    max-width: 1380px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

@keyframes floatPanel {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}

@keyframes shineMove {
    0% { transform: translateX(-120%) rotate(12deg); }
    100% { transform: translateX(140%) rotate(12deg); }
}

.hero-panel {
    position: relative;
    display: flex;
    align-items: center;
    gap: 22px;
    padding: 30px 32px;
    margin-bottom: 22px;
    border-radius: 30px;
    background:
        linear-gradient(135deg, rgba(255,255,255,.94), rgba(255,255,255,.66)),
        linear-gradient(135deg, rgba(255,79,139,.22), rgba(33,212,253,.20), rgba(139,92,246,.18));
    border: 1px solid rgba(255,255,255,.78);
    box-shadow: var(--shadow);
    backdrop-filter: blur(22px);
    overflow: hidden;
    animation: floatPanel 7s ease-in-out infinite;
}

.hero-panel::before {
    content: "";
    position: absolute;
    inset: 0;
    padding: 1px;
    border-radius: 30px;
    background: linear-gradient(120deg, var(--pink), var(--orange), var(--cyan), var(--violet));
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    pointer-events: none;
}

.hero-panel::after {
    content: "";
    position: absolute;
    top: -35%;
    width: 34%;
    height: 170%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.62), transparent);
    animation: shineMove 5.5s ease-in-out infinite;
}

.hero-glow {
    position: absolute;
    right: 7%;
    width: 180px;
    height: 180px;
    border-radius: 999px;
    background: radial-gradient(circle, rgba(255,79,139,.34), transparent 68%);
    filter: blur(4px);
}

.hero-icon {
    width: 76px;
    height: 76px;
    display: grid;
    place-items: center;
    flex: 0 0 auto;
    border-radius: 24px;
    color: white;
    background: linear-gradient(135deg, var(--pink), var(--orange), var(--blue), var(--violet));
    box-shadow: 0 20px 42px rgba(139, 92, 246, .28);
}

.hero-icon svg {
    width: 38px;
    height: 38px;
}

.hero-kicker {
    width: fit-content;
    margin-bottom: 8px;
    padding: 6px 11px;
    border-radius: 999px;
    color: #ffffff;
    font-size: .74rem;
    font-weight: 800;
    letter-spacing: .03em;
    background: linear-gradient(135deg, var(--pink), var(--blue));
    box-shadow: 0 10px 24px rgba(48, 120, 255, .22);
}

.hero-panel h1 {
    margin: 0;
    font-size: clamp(2.25rem, 4.8vw, 4rem);
    line-height: 1.02;
    font-weight: 800;
    letter-spacing: 0;
    color: #17142f !important;
}

.hero-panel p {
    margin: 10px 0 0;
    color: var(--muted);
    font-size: 1.04rem;
    font-weight: 500;
}

section[data-testid="stSidebar"] {
    background:
        linear-gradient(180deg, rgba(255,255,255,.86), rgba(239,247,255,.74)),
        linear-gradient(145deg, rgba(255,79,139,.10), rgba(33,212,253,.12));
    border-right: 1px solid rgba(255,255,255,.76);
    box-shadow: 14px 0 42px rgba(43, 45, 92, .10);
    backdrop-filter: blur(22px);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
    padding-left: 1.25rem;
    padding-right: 1.25rem;
}

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
    margin-bottom: .85rem;
    padding: 14px 15px;
    border-radius: 18px;
    color: #17142f !important;
    font-size: 1.15rem;
    font-weight: 800;
    background: linear-gradient(135deg, rgba(255,255,255,.84), rgba(255,255,255,.54));
    border: 1px solid rgba(255,255,255,.72);
    box-shadow: 0 14px 30px rgba(43, 45, 92, .08);
}

section[data-testid="stSidebar"] div[data-testid="stSlider"] {
    margin-bottom: .58rem;
    padding: .7rem .82rem .76rem;
    border-radius: 17px;
    background: linear-gradient(135deg, rgba(255,255,255,.82), rgba(255,255,255,.52));
    border: 1px solid rgba(255,255,255,.72);
    box-shadow: 0 12px 28px rgba(43, 45, 92, .07);
}

section[data-testid="stSidebar"] div[data-testid="stSlider"] label {
    margin-bottom: .08rem;
    color: #25213f !important;
    font-weight: 700;
}

section[data-testid="stSidebar"] div[data-baseweb="slider"] {
    padding-top: 0;
    padding-bottom: 0;
}

section[data-testid="stSidebar"] div[data-baseweb="slider"] [role="slider"] {
    background: linear-gradient(135deg, var(--pink), var(--blue)) !important;
    box-shadow: 0 0 0 6px rgba(255,79,139,.13) !important;
}

div[data-testid="stVerticalBlockBorder"] {
    position: relative;
    border: 1px solid rgba(255,255,255,.70) !important;
    border-radius: 24px !important;
    padding: 24px !important;
    background:
        linear-gradient(145deg, rgba(255,255,255,.88), rgba(255,255,255,.60)),
        linear-gradient(135deg, rgba(255,79,139,.08), rgba(33,212,253,.08));
    box-shadow: 0 22px 54px rgba(43, 45, 92, .12);
    backdrop-filter: blur(22px);
    transition: transform .24s ease, box-shadow .24s ease, border-color .24s ease;
    overflow: hidden;
}

div[data-testid="stVerticalBlockBorder"]::before {
    content: "";
    position: absolute;
    inset: 0;
    height: 5px;
    background: linear-gradient(90deg, var(--pink), var(--orange), var(--cyan), var(--violet));
}

div[data-testid="stVerticalBlockBorder"]:hover {
    transform: translateY(-6px) scale(1.008);
    border-color: rgba(255,79,139,.38) !important;
    box-shadow: 0 32px 80px rgba(48, 120, 255, .18);
}

.card-heading {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 15px;
    color: #17142f;
    font-size: 1.08rem;
    font-weight: 800;
}

.card-icon {
    width: 39px;
    height: 39px;
    display: grid;
    place-items: center;
    border-radius: 14px;
    color: white;
    background: linear-gradient(135deg, var(--pink), var(--blue), var(--violet));
    box-shadow: 0 14px 28px rgba(139, 92, 246, .22);
}

.card-icon svg {
    width: 21px;
    height: 21px;
}

div[data-testid="stMetric"] {
    padding: 14px 15px;
    border: 1px solid rgba(255,255,255,.76);
    border-radius: 18px;
    background: linear-gradient(180deg, rgba(255,255,255,.96), rgba(255,255,255,.68));
    box-shadow: inset 0 1px 0 rgba(255,255,255,.9);
}

div[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .83rem !important;
    font-weight: 700 !important;
}

div[data-testid="stMetricValue"] {
    color: #17142f !important;
    font-size: clamp(1.55rem, 2vw, 2.12rem) !important;
    font-weight: 800 !important;
}

div[data-testid="stMetricDelta"] {
    font-weight: 800 !important;
}

.stButton > button {
    min-height: 47px;
    border: 0 !important;
    border-radius: 16px !important;
    color: white !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, var(--pink), var(--orange), var(--blue)) !important;
    box-shadow: 0 16px 34px rgba(255, 79, 139, .23);
    transition: transform .18s ease, box-shadow .18s ease, filter .18s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    filter: brightness(1.06);
    box-shadow: 0 24px 48px rgba(48, 120, 255, .28);
}

div[data-testid="stProgress"] > div {
    height: .72rem;
    border-radius: 999px;
    background: rgba(107, 111, 136, .16);
}

div[data-testid="stProgress"] > div > div > div {
    border-radius: 999px;
    background: linear-gradient(90deg, var(--green), var(--cyan), var(--blue), var(--violet));
}

.status-badge {
    padding: 13px 15px;
    border-radius: 17px;
    font-weight: 800;
    border: 1px solid transparent;
    box-shadow: 0 14px 30px rgba(43,45,92,.08);
}

.status-green {
    color: #047857;
    background: linear-gradient(135deg, rgba(24,201,139,.20), rgba(236,253,245,.92));
    border-color: rgba(24,201,139,.28);
}

.status-yellow {
    color: #9a5b00;
    background: linear-gradient(135deg, rgba(255,209,102,.34), rgba(255,251,235,.94));
    border-color: rgba(255,209,102,.46);
}

.status-red {
    color: #b42335;
    background: linear-gradient(135deg, rgba(255,77,94,.20), rgba(255,241,242,.95));
    border-color: rgba(255,77,94,.32);
}

div[data-testid="stAlert"],
div[data-testid="stExpander"] {
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,.76);
    box-shadow: 0 16px 36px rgba(43,45,92,.09);
}

div[data-testid="stCodeBlock"] {
    border-radius: 16px;
    overflow: hidden;
}

hr {
    margin: 1.15rem 0;
    border-color: rgba(107,111,136,.18);
}

@media (max-width: 768px) {
    .hero-panel {
        align-items: flex-start;
        padding: 22px;
        border-radius: 22px;
    }

    .hero-icon {
        width: 58px;
        height: 58px;
        border-radius: 18px;
    }

    div[data-testid="stVerticalBlockBorder"] {
        padding: 17px !important;
        border-radius: 18px !important;
    }
}
</style>
""", unsafe_allow_html=True)

modern_title(
    "dashboard",
    "SmartVibe",
    "ระบบวิเคราะห์ความสั่นสะเทือนแยกชั้นแบบ Real-time สำหรับตรวจสอบความปลอดภัยของโครงสร้างอาคาร"
)

st_autorefresh(interval=850, limit=None, key="smartvibe_autorefresh")

FIREBASE_URL = "https://smartvibe-52e07-default-rtdb.asia-southeast1.firebasedatabase.app/SmartVibe/History3F.json"
STATE_URL = "https://smartvibe-52e07-default-rtdb.asia-southeast1.firebasedatabase.app/SmartVibe/State3F.json"
AUTH_TOKEN = "NyQ0I22OBiDZhHLxltqTz6Wfi0z9533Iri0mbkRM"
QUERY = f'?auth={AUTH_TOKEN}&orderBy="$key"&limitToLast=500'
STATE_QUERY = f"?auth={AUTH_TOKEN}"
NOMINAL_FS = 50.0
FORCING_FREQ = 8.5
BAND_HZ = 1.5
HISTORY_SIZE = 7
MIN_CONSEC = 2

if "http_session" not in st.session_state:
    st.session_state.http_session = requests.Session()
if "last_uptime" not in st.session_state:
    st.session_state.last_uptime = 0
if "stuck_counter" not in st.session_state:
    st.session_state.stuck_counter = 0

for i in range(3):
    if f"base_amp{i}" not in st.session_state:
        st.session_state[f"base_amp{i}"] = None
    if f"history_a{i}" not in st.session_state:
        st.session_state[f"history_a{i}"] = []
    if f"rms_ch{i}" not in st.session_state:
        st.session_state[f"rms_ch{i}"] = 0.0
    if f"status{i}" not in st.session_state:
        st.session_state[f"status{i}"] = "green"
    if f"consec{i}" not in st.session_state:
        st.session_state[f"consec{i}"] = 0
    if f"consec_dir{i}" not in st.session_state:
        st.session_state[f"consec_dir{i}"] = None

with st.sidebar:
    card_heading("settings", "แผงตั้งค่าเกณฑ์")
    G2Y = st.slider("ปกติ → เฝ้าระวัง", 50, 99, 80, 1)
    Y2R = st.slider("เฝ้าระวัง → อันตราย", 50, 99, 65, 1)
    Y2G = st.slider("เฝ้าระวัง → ปกติ", 50, 99, 87, 1)
    R2Y = st.slider("อันตราย → เฝ้าระวัง", 50, 99, 70, 1)

def fetch_data():
    try:
        res = st.session_state.http_session.get(FIREBASE_URL + QUERY, timeout=3)
        if res.status_code == 200:
            data = res.json()
            if not data:
                return pd.DataFrame()

            flat = {}
            for k, v in data.items():
                if not isinstance(v, dict):
                    continue
                if "uptime_ms" in v:
                    flat[k] = v
                else:
                    for sk, sv in v.items():
                        if isinstance(sv, dict) and "uptime_ms" in sv:
                            flat[sk] = sv

            if not flat:
                return pd.DataFrame()

            df = pd.DataFrame.from_dict(flat, orient="index")
            df["uptime_ms"] = pd.to_numeric(df["uptime_ms"], errors="coerce")
            df = df.dropna(subset=["uptime_ms"])
            return df.sort_values("uptime_ms").reset_index(drop=True)
    except Exception as e:
        st.sidebar.error(f"fetch error: {e}")

    return pd.DataFrame()

def push_baseline_to_firebase(amps):
    payload = {f"base_amp{i}": amps[i] for i in range(3)}
    try:
        res = st.session_state.http_session.patch(STATE_URL + STATE_QUERY, json=payload, timeout=3)
        return res.status_code == 200
    except Exception:
        return False

def fetch_remote_state():
    try:
        res = st.session_state.http_session.get(STATE_URL + STATE_QUERY, timeout=3)
        if res.status_code == 200:
            return res.json() or {}
    except Exception:
        pass

    return {}

def get_band_power(df, col, ch_idx, is_new_data):
    sig = df[col].values.astype(float)
    sig = sig - np.mean(sig)
    st.session_state[f"rms_ch{ch_idx}"] = float(np.sqrt(np.mean(sig**2)))

    fw, psd = welch(sig, fs=NOMINAL_FS, nperseg=min(256, len(sig) // 2), window="hann")
    mask = (fw >= FORCING_FREQ - BAND_HZ) & (fw <= FORCING_FREQ + BAND_HZ)
    band_power = float(np.sum(psd[mask])) if mask.any() else 0.0

    hist = st.session_state[f"history_a{ch_idx}"]
    if is_new_data:
        hist.append(band_power)
        if len(hist) > HISTORY_SIZE:
            hist.pop(0)
        st.session_state[f"history_a{ch_idx}"] = hist

    return float(np.median(hist)) if hist else band_power

def compute_health(amps):
    bases = [st.session_state[f"base_amp{i}"] for i in range(3)]
    if any(b is None for b in bases):
        return [None] * 3

    return [min(amps[i] / bases[i] * 100, 100.0) if bases[i] > 0 else 0.0 for i in range(3)]

def update_status(pct, ch_idx, is_new_data):
    s = st.session_state[f"status{ch_idx}"]
    c = st.session_state[f"consec{ch_idx}"]

    if not is_new_data:
        return s, c

    new_s = s
    if s == "green":
        c = c + 1 if pct < G2Y else 0
        if c >= MIN_CONSEC:
            new_s, c = "yellow", 0
    elif s == "yellow":
        cur_dir = "up" if pct >= Y2G else ("down" if pct < Y2R else None)
        prev_dir = st.session_state[f"consec_dir{ch_idx}"]
        if cur_dir != prev_dir:
            c = 0
        st.session_state[f"consec_dir{ch_idx}"] = cur_dir
        if cur_dir is not None:
            c += 1
            if c >= MIN_CONSEC:
                new_s = "green" if cur_dir == "up" else "red"
                c = 0
        else:
            c = 0
    elif s == "red":
        c = c + 1 if pct >= R2Y else 0
        if c >= MIN_CONSEC:
            new_s, c = "yellow", 0

    st.session_state[f"status{ch_idx}"] = new_s
    st.session_state[f"consec{ch_idx}"] = c
    return new_s, c

def get_fft_graph_data(df):
    result_freqs, result_psds = None, []
    for col in ["AccX_CH0", "AccX_CH1", "AccX_CH2"]:
        sig = df[col].values.astype(float) - df[col].mean()
        if len(sig) < 100:
            return None, None, None, None
        fw, psd = welch(sig, fs=NOMINAL_FS, nperseg=min(256, len(sig) // 2), window="hann")
        valid = fw >= 0.5
        if result_freqs is None:
            result_freqs = fw[valid]
        result_psds.append(psd[valid])

    return result_freqs, result_psds[0], result_psds[1], result_psds[2]

df = fetch_data()

if not df.empty and len(df) > 50:
    cur = df["uptime_ms"].iloc[-1]
    is_new_data = cur != st.session_state.last_uptime

    if is_new_data:
        st.session_state.stuck_counter = 0
        st.session_state.last_uptime = cur
    else:
        st.session_state.stuck_counter += 1

    if st.session_state.stuck_counter >= 10:
        st.error("SYSTEM WARNING: เซ็นเซอร์หยุดนิ่ง ตรวจสอบการเชื่อมต่ออินเทอร์เน็ตหรือบอร์ดฮาร์ดแวร์")

    amps = [get_band_power(df, f"AccX_CH{i}", i, is_new_data) for i in range(3)]
    health = compute_health(amps)

    floor_names = [
        "ชั้น 1 (ฐานรากอาคาร)",
        "ชั้น 2 (กึ่งกลางโครงสร้าง)",
        "ชั้น 3 (ยอดอาคาร)",
    ]

    col_info, col_btn1, col_btn2 = st.columns([2, 1, 1])

    with col_info:
        st.markdown(f"ความถี่กระตุ้นปัจจุบัน: **{FORCING_FREQ} Hz** | ช่วงวิเคราะห์ **±{BAND_HZ} Hz**")

    with col_btn1:
        if st.button("ล็อก Baseline ระบบ", type="primary", use_container_width=True, key="btn_lock"):
            for i in range(3):
                st.session_state[f"base_amp{i}"] = amps[i]
                st.session_state[f"status{i}"] = "green"
                st.session_state[f"consec{i}"] = 0
                st.session_state[f"consec_dir{i}"] = None
            ok = push_baseline_to_firebase(amps)
            if ok:
                st.success("ล็อกค่า Baseline เรียบร้อย")
            st.rerun()

    with col_btn2:
        if st.button("รีเซ็ตค่าการนับทั้งหมด", use_container_width=True, key="btn_reset"):
            for i in range(3):
                st.session_state[f"base_amp{i}"] = None
                st.session_state[f"history_a{i}"] = []
                st.session_state[f"status{i}"] = "green"
                st.session_state[f"consec{i}"] = 0
                st.session_state[f"consec_dir{i}"] = None
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(3)

    for i in range(3):
        with cols[i]:
            with st.container(border=True):
                card_heading("building", floor_names[i])

                rms_now = st.session_state[f"rms_ch{i}"]
                hist = st.session_state[f"history_a{i}"]
                base = st.session_state[f"base_amp{i}"]

                st.metric(label="ค่าความสั่นไหวเฉลี่ย (RMS)", value=f"{rms_now:.4f} g")
                st.progress(min(int(rms_now / 0.15 * 100), 100))

                if base and base > 0:
                    delta_pct = (amps[i] - base) / base * 100
                    st.metric(f"Band Power ({FORCING_FREQ}Hz)", f"{amps[i]:.5f}", delta=f"{delta_pct:+.1f}%")
                else:
                    st.metric(f"Band Power ({FORCING_FREQ}Hz)", f"{amps[i]:.5f}")

                if len(hist) >= 3:
                    cv = np.std(hist) / np.mean(hist) * 100 if np.mean(hist) > 0 else 0
                    status_text = "เสถียร" if cv < 15 else "ควรเฝ้าดู"
                    st.caption(f"เสถียรภาพข้อมูล: Readings {len(hist)}/{HISTORY_SIZE} · CV={cv:.1f}% · {status_text}")

                st.markdown("---")

                if base and base > 0 and health[i] is not None:
                    pct = health[i]
                    status, cnt = update_status(pct, i, is_new_data)
                    st.metric("ดัชนีความสมบูรณ์ (Health)", f"{pct:.1f}%")

                    if status == "green":
                        status_badge("green", f"สถานะปกติ · {pct:.1f}%")
                    elif status == "yellow":
                        status_badge("yellow", f"เฝ้าระวังพิเศษ [{cnt}/{MIN_CONSEC}]")
                    else:
                        status_badge("red", f"ตรวจพบความเสียหายอาคาร [{cnt}/{MIN_CONSEC}]")
                else:
                    status_badge("yellow", "กรุณากดล็อก Baseline ก่อนเริ่มประเมินสถานะ")

    st.markdown("<br><br>", unsafe_allow_html=True)

    with st.container(border=True):
        card_heading("activity", "ผลการวิเคราะห์สเปกตรัมความถี่ (FFT Spectrum Layer Analysis)")
        result = get_fft_graph_data(df)

        if result[0] is not None:
            xf, m0, m1, m2 = result
            chart_df = pd.DataFrame(
                {
                    "ชั้น 1 (ฐาน)": m0,
                    "ชั้น 2 (กลาง)": m1,
                    "ชั้น 3 (ยอด)": m2,
                },
                index=xf,
            )
            st.line_chart(
                chart_df[chart_df.index <= 20],
                x_label="Frequency (Hz)",
                y_label="PSD (Power Spectral Density)",
            )

        with st.expander("ข้อมูลการวินิจฉัยระบบฮาร์ดแวร์ (Advanced Hardware Diagnostics)"):
            dts = df["uptime_ms"].diff().dropna()
            nd = dts[(dts >= 15) & (dts <= 40)]
            st.write("สถิติตัวแปรช่วงเวลา Uptime Differential (ms):")
            st.write(nd.describe())

    st.markdown("<br>", unsafe_allow_html=True)

    with st.container(border=True):
        card_heading("cloud", "สถานะการเชื่อมต่อเครือข่ายคลาวด์และ Telegram บอท")
        remote_state = fetch_remote_state()

        if not remote_state:
            st.caption("กำลังรอสัญญาณข้อมูลขากลับจาก Cloud Function...")
        else:
            cols2 = st.columns(3)
            for i in range(3):
                with cols2[i]:
                    st.caption(floor_names[i])
                    st.code(
                        f"Telegram Alert State: {remote_state.get(f'status{i}', '-').upper()}\n"
                        f"Last Sync Health: {remote_state.get(f'last_pct{i}', '-')}%"
                    )
else:
    st.info("กำลังรอข้อมูลจากระบบ SmartVibe...")
