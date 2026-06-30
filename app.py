import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.signal import welch
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="SmartVibe Premium Layer Analysis",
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
        <div class="top-nav">
            <div class="brand-mark">{ICONS[icon_name]}</div>
            <div class="brand-name">SmartVibe</div>
            <div class="nav-spacer"></div>
            <div class="nav-link">Dashboard</div>
            <div class="nav-link">Layer Analysis</div>
            <div class="nav-button">Real-time</div>
        </div>

        <section class="hero-panel">
            <div class="hero-pill">ระบบวิเคราะห์ความสั่นสะเทือนอาคารแบบ Real-time</div>
            <h1>
                ให้การตรวจสอบโครงสร้าง<br>
                <span>ง่ายขึ้น ชัดขึ้น ทันสมัยขึ้น</span>
            </h1>
            <p>{subtitle}</p>
            <div class="hero-actions">
                <div class="hero-outline">SmartVibe Monitor</div>
                <div class="hero-primary">เริ่มวิเคราะห์</div>
            </div>
        </section>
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
    --ink: #172033;
    --muted: #667085;
    --blue: #3b82f6;
    --blue-2: #2563eb;
    --violet: #7c3aed;
    --green: #10b981;
    --yellow: #f59e0b;
    --red: #ef4444;
    --card: #f8fafc;
    --line: #e6ebf2;
}

html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
}

.stApp {
    color: var(--ink);
    background:
        radial-gradient(circle at 50% 0%, rgba(59,130,246,.08), transparent 34rem),
        linear-gradient(#ffffff, #ffffff);
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image: radial-gradient(rgba(37,99,235,.16) 1px, transparent 1px);
    background-size: 18px 18px;
    mask-image: linear-gradient(to bottom, #000 0%, transparent 68%);
    opacity: .75;
}

.main .block-container {
    max-width: 1240px;
    padding-top: .35rem;
    padding-bottom: 3rem;
}

.top-nav {
    height: 48px;
    display: flex;
    align-items: center;
    gap: 10px;
    margin: -8px auto 54px;
    padding: 0 8px;
    border-bottom: 1px solid rgba(230,235,242,.9);
}

.brand-mark {
    width: 24px;
    height: 24px;
    display: grid;
    place-items: center;
    color: var(--blue-2);
}

.brand-mark svg {
    width: 21px;
    height: 21px;
}

.brand-name {
    font-size: 1.08rem;
    font-weight: 800;
    color: var(--ink);
}

.nav-spacer {
    flex: 1;
}

.nav-link {
    color: #475467;
    font-size: .86rem;
    font-weight: 500;
    padding: 8px 12px;
}

.nav-button {
    color: #ffffff;
    font-size: .84rem;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 999px;
    background: linear-gradient(135deg, var(--blue), var(--blue-2));
    box-shadow: 0 10px 22px rgba(37,99,235,.22);
}

.hero-panel {
    max-width: 780px;
    margin: 0 auto 92px;
    text-align: center;
    background: transparent;
    border: 0;
    box-shadow: none;
}

.hero-pill {
    width: fit-content;
    margin: 0 auto 16px;
    padding: 7px 16px;
    border-radius: 999px;
    color: var(--blue-2);
    font-size: .82rem;
    font-weight: 700;
    background: #eaf2ff;
    border: 1px solid #cfe0ff;
}

.hero-panel h1 {
    margin: 0;
    color: #111827 !important;
    font-size: clamp(2.2rem, 5vw, 4.4rem);
    line-height: 1.06;
    font-weight: 800;
    letter-spacing: 0;
}

.hero-panel h1 span {
    color: transparent;
    background: linear-gradient(90deg, var(--blue), var(--violet));
    -webkit-background-clip: text;
    background-clip: text;
}

.hero-panel p {
    max-width: 680px;
    margin: 18px auto 0;
    color: var(--muted);
    font-size: 1rem;
    line-height: 1.8;
}

.hero-actions {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-top: 28px;
}

.hero-outline,
.hero-primary {
    min-width: 138px;
    padding: 11px 18px;
    border-radius: 999px;
    font-size: .92rem;
    font-weight: 700;
}

.hero-outline {
    color: #111827;
    background: #ffffff;
    border: 1px solid var(--line);
}

.hero-primary {
    color: #ffffff;
    background: linear-gradient(135deg, var(--blue), var(--blue-2));
    box-shadow: 0 14px 26px rgba(37,99,235,.24);
}

section[data-testid="stSidebar"] {
    background: #f8fbff;
    border-right: 1px solid var(--line);
}

section[data-testid="stSidebar"] .block-container {
    padding: 1.5rem 1.15rem;
}

section[data-testid="stSidebar"] .card-heading {
    padding: 12px;
    margin-bottom: 12px;
    border-radius: 16px;
    background: #ffffff;
    border: 1px solid var(--line);
}

section[data-testid="stSidebar"] div[data-testid="stSlider"] {
    margin-bottom: .58rem;
    padding: .72rem .85rem .8rem;
    border-radius: 16px;
    background: #ffffff;
    border: 1px solid var(--line);
    box-shadow: 0 8px 20px rgba(17,24,39,.04);
}

section[data-testid="stSidebar"] label {
    color: #172033 !important;
    font-weight: 700;
}

section[data-testid="stSidebar"] div[data-baseweb="slider"] [role="slider"] {
    background: var(--blue) !important;
    box-shadow: 0 0 0 5px rgba(59,130,246,.14) !important;
}

div[data-testid="stVerticalBlockBorder"] {
    border: 1px solid var(--line) !important;
    border-radius: 18px !important;
    padding: 24px !important;
    background: #f8fafc;
    box-shadow: none;
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}

div[data-testid="stVerticalBlockBorder"]:hover {
    transform: translateY(-3px);
    border-color: #cfd9e8 !important;
    box-shadow: 0 16px 34px rgba(17,24,39,.08);
}

.card-heading {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 18px;
    color: #111827;
    font-size: 1.08rem;
    font-weight: 800;
}

.card-icon {
    width: 42px;
    height: 42px;
    display: grid;
    place-items: center;
    border-radius: 12px;
    color: var(--blue-2);
    background: #eaf2ff;
}

.card-icon svg {
    width: 22px;
    height: 22px;
}

div[data-testid="stMetric"] {
    padding: 13px 14px;
    border: 1px solid var(--line);
    border-radius: 14px;
    background: #ffffff;
}

div[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .82rem !important;
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"] {
    color: #111827 !important;
    font-size: clamp(1.5rem, 2vw, 2.05rem) !important;
    font-weight: 800 !important;
}

.stButton > button {
    min-height: 44px;
    border: 0 !important;
    border-radius: 999px !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, var(--blue), var(--blue-2)) !important;
    box-shadow: 0 12px 24px rgba(37,99,235,.22);
    transition: transform .16s ease, box-shadow .16s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 16px 30px rgba(37,99,235,.28);
}

div[data-testid="stProgress"] > div {
    height: .58rem;
    border-radius: 999px;
    background: #e9eef5;
}

div[data-testid="stProgress"] > div > div > div {
    border-radius: 999px;
    background: linear-gradient(90deg, var(--blue), var(--violet));
}

.status-badge {
    padding: 12px 14px;
    border-radius: 14px;
    font-weight: 700;
    border: 1px solid transparent;
}

.status-green {
    color: #047857;
    background: #ecfdf5;
    border-color: #bbf7d0;
}

.status-yellow {
    color: #92400e;
    background: #fffbeb;
    border-color: #fde68a;
}

.status-red {
    color: #b91c1c;
    background: #fef2f2;
    border-color: #fecaca;
}

div[data-testid="stAlert"],
div[data-testid="stExpander"] {
    border-radius: 16px;
    border: 1px solid var(--line);
}

div[data-testid="stCodeBlock"] {
    border-radius: 14px;
    overflow: hidden;
}

hr {
    margin: 1.1rem 0;
    border-color: var(--line);
}

@media (max-width: 768px) {
    .top-nav {
        margin-bottom: 34px;
    }

    .nav-link {
        display: none;
    }

    .hero-panel {
        margin-bottom: 52px;
    }

    .hero-actions {
        flex-direction: column;
        align-items: stretch;
    }

    div[data-testid="stVerticalBlockBorder"] {
        padding: 18px !important;
        border-radius: 16px !important;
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
