import streamlit as st
import pandas as pd
import numpy as np
import requests
from scipy.signal import welch
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="SmartVibe Premium Layer Analysis", layout="wide")

# ==========================================
# 🎨 PREMIUM CSS UI INJECTION
# ==========================================
st.markdown("""
<style>
    /* ปรับพื้นหลังและโทนสีหลักให้ดูโมเดิร์นเข้ม */
    .main {
        background-color: #0d1117;
    }
    
    /* ดีไซน์การ์ดแต่ละชั้นให้มีขอบมน มีเงา และเอฟเฟกต์ตอนเมาส์ชี้ */
    div[data-testid="stVerticalBlockBorder"] {
        background: linear-gradient(145deg, #161b22, #1f242c);
        border: 1px solid #30363d !important;
        border-radius: 16px !important;
        padding: 24px !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    }
    div[data-testid="stVerticalBlockBorder"]:hover {
        transform: translateY(-4px);
        border-color: #58a6ff !important;
        box-shadow: 0 12px 32px rgba(88, 166, 255, 0.15);
    }
    
    /* ปรับแต่งหน้าตาของ Metric ตัวเลข */
    div[data-testid="stMetricValue"] {
        font-family: 'Courier New', monospace;
        font-size: 2.2rem !important;
        font-weight: 700 !important;
        color: #f0f6fc;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.95rem !important;
        color: #8b949e !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* ปรับแต่งปุ่มกดให้ดูเป็นปุ่มซอฟต์แวร์ระดับโปร */
    .stButton>button {
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        transition: all 0.2s;
    }
    
    /* หัวข้อหลัก */
    h1 {
        font-family: 'Inter', sans-serif;
        font-weight: 800 !important;
        background: linear-gradient(45deg, #58a6ff, #1f6feb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        padding-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 SmartVibe: ระบบวิเคราะห์ความสั่นสะเทือนแยกชั้น")
st.markdown("ระบบตรวจสอบความปลอดภัยและวิเคราะห์ความเสียหายเชิงโครงสร้างอาคารแบบ Real-time")

st_autorefresh(interval=850, limit=None, key="smartvibe_autorefresh")

FIREBASE_URL = 'https://smartvibe-52e07-default-rtdb.asia-southeast1.firebasedatabase.app/SmartVibe/History3F.json'
STATE_URL = 'https://smartvibe-52e07-default-rtdb.asia-southeast1.firebasedatabase.app/SmartVibe/State3F.json'
AUTH_TOKEN = 'NyQ0I22OBiDZhHLxltqTz6Wfi0z9533Iri0mbkRM'
QUERY = f'?auth={AUTH_TOKEN}&orderBy="$key"&limitToLast=500'
STATE_QUERY = f'?auth={AUTH_TOKEN}'
NOMINAL_FS = 50.0
FORCING_FREQ = 8.5
BAND_HZ = 1.5
HISTORY_SIZE = 7
MIN_CONSEC = 2

# ===== Session state =====
if 'http_session' not in st.session_state: st.session_state.http_session = requests.Session()
if 'last_uptime' not in st.session_state: st.session_state.last_uptime = 0
if 'stuck_counter' not in st.session_state: st.session_state.stuck_counter = 0
for i in range(3):
    if f'base_amp{i}' not in st.session_state: st.session_state[f'base_amp{i}'] = None
    if f'history_a{i}' not in st.session_state: st.session_state[f'history_a{i}'] = []
    if f'rms_ch{i}' not in st.session_state: st.session_state[f'rms_ch{i}'] = 0.0
    if f'status{i}' not in st.session_state: st.session_state[f'status{i}'] = 'green'
    if f'consec{i}' not in st.session_state: st.session_state[f'consec{i}'] = 0
    if f'consec_dir{i}' not in st.session_state: st.session_state[f'consec_dir{i}'] = None

# ===== Sidebar =====
with st.sidebar:
    st.header("⚙️ ⚡ แผงตั้งค่าเกณฑ์เกณฑ์")
    G2Y = st.slider("🟢 → 🟡 (ขอบเขตปกติ)", 50, 99, 80, 1)
    Y2R = st.slider("🟡 → 🔴 (เกณฑ์อันตราย)", 50, 99, 65, 1)
    Y2G = st.slider("🟡 → 🟢 (เกณฑ์ฟื้นตัว)", 50, 99, 87, 1)
    R2Y = st.slider("🔴 → 🟡 (เกณฑ์บรรเทา)", 50, 99, 70, 1)

def fetch_data():
    try:
        res = st.session_state.http_session.get(FIREBASE_URL + QUERY, timeout=3)
        if res.status_code == 200:
            data = res.json()
            if not data: return pd.DataFrame()
            flat = {}
            for k, v in data.items():
                if not isinstance(v, dict): continue
                if 'uptime_ms' in v: flat[k] = v
                else:
                    for sk, sv in v.items():
                        if isinstance(sv, dict) and 'uptime_ms' in sv:
                            flat[sk] = sv
            if not flat: return pd.DataFrame()
            df = pd.DataFrame.from_dict(flat, orient='index')
            df['uptime_ms'] = pd.to_numeric(df['uptime_ms'], errors='coerce')
            df = df.dropna(subset=['uptime_ms'])
            return df.sort_values('uptime_ms').reset_index(drop=True)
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
        if res.status_code == 200: return res.json() or {}
    except Exception: pass
    return {}

def get_band_power(df, col, ch_idx, is_new_data):
    sig = df[col].values.astype(float)
    sig = sig - np.mean(sig)
    st.session_state[f'rms_ch{ch_idx}'] = float(np.sqrt(np.mean(sig**2)))
    
    fw, psd = welch(sig, fs=NOMINAL_FS, nperseg=min(256, len(sig)//2), window='hann')
    mask = (fw >= FORCING_FREQ - BAND_HZ) & (fw <= FORCING_FREQ + BAND_HZ)
    band_power = float(np.sum(psd[mask])) if mask.any() else 0.0
    
    hist = st.session_state[f'history_a{ch_idx}']
    if is_new_data:
        hist.append(band_power)
        if len(hist) > HISTORY_SIZE: hist.pop(0)
        st.session_state[f'history_a{ch_idx}'] = hist
        
    return float(np.median(hist)) if hist else band_power

def compute_health(amps):
    bases = [st.session_state[f'base_amp{i}'] for i in range(3)]
    if any(b is None for b in bases): return [None]*3
    return [min(amps[i]/bases[i]*100, 100.0) if bases[i] > 0 else 0.0 for i in range(3)]

def update_status(pct, ch_idx, is_new_data):
    s = st.session_state[f'status{ch_idx}']
    c = st.session_state[f'consec{ch_idx}']
    
    if not is_new_data:
        return s, c
        
    new_s = s
    if s == 'green':
        c = c+1 if pct < G2Y else 0
        if c >= MIN_CONSEC: new_s, c = 'yellow', 0
    elif s == 'yellow':
        cur_dir = 'up' if pct >= Y2G else ('down' if pct < Y2R else None)
        prev_dir = st.session_state[f'consec_dir{ch_idx}']
        if cur_dir != prev_dir: c = 0
        st.session_state[f'consec_dir{ch_idx}'] = cur_dir
        if cur_dir is not None:
            c += 1
            if c >= MIN_CONSEC:
                new_s = 'green' if cur_dir == 'up' else 'red'
                c = 0
        else:
            c = 0
    elif s == 'red':
        c = c+1 if pct >= R2Y else 0
        if c >= MIN_CONSEC: new_s, c = 'yellow', 0

    st.session_state[f'status{ch_idx}'] = new_s
    st.session_state[f'consec{ch_idx}'] = c
    return new_s, c

def get_fft_graph_data(df):
    result_freqs, result_psds = None, []
    for col in ['AccX_CH0', 'AccX_CH1', 'AccX_CH2']:
        sig = df[col].values.astype(float) - df[col].mean()
        if len(sig) < 100: return None, None, None, None
        fw, psd = welch(sig, fs=NOMINAL_FS, nperseg=min(256, len(sig)//2), window='hann')
        valid = fw >= 0.5
        if result_freqs is None: result_freqs = fw[valid]
        result_psds.append(psd[valid])
    return result_freqs, result_psds[0], result_psds[1], result_psds[2]

# ==========================================
# Main Execution
# ==========================================
df = fetch_data()

if not df.empty and len(df) > 50:
    cur = df['uptime_ms'].iloc[-1]
    is_new_data = (cur != st.session_state.last_uptime)
    
    if is_new_data:
        st.session_state.stuck_counter = 0
        st.session_state.last_uptime = cur
    else:
        st.session_state.stuck_counter += 1
        
    if st.session_state.stuck_counter >= 10:
        st.error("🚨 SYSTEM WARNING — เซ็นเซอร์หยุดนิ่ง ตรวจสอบการเชื่อมต่ออินเทอร์เน็ตหรือบอร์ดฮาร์ดแวร์")

    amps = [get_band_power(df, f'AccX_CH{i}', i, is_new_data) for i in range(3)]
    health = compute_health(amps)
    floor_names = ["🏢 ชั้น 1 (ฐานรากอาคาร)", "🏢 ชั้น 2 (กึ่งกลางโครงสร้าง)", "🏢 ชั้น 3 (ยอดอาคาร)"]

    # แผงควบคุมและสถานะหลักแบบมินิมอล
    col_info, col_btn1, col_btn2 = st.columns([2, 1, 1])
    with col_info:
        st.markdown(f"📡 ความถี่กระตุ้นปัจจุบัน: **{FORCING_FREQ} Hz** (ช่วงวิเคราะห์ ±{BAND_HZ} Hz)")
    with col_btn1:
        if st.button("🔒 ล็อก Baseline ระบบ", type="primary", use_container_width=True, key="btn_lock"):
            for i in range(3):
                st.session_state[f'base_amp{i}'] = amps[i]
                st.session_state[f'status{i}'] = 'green'
                st.session_state[f'consec{i}'] = 0
                st.session_state[f'consec_dir{i}'] = None
            ok = push_baseline_to_firebase(amps)
            if ok: st.success("ล็อกค่า Baseline เรียบร้อย")
            st.rerun()
    with col_btn2:
        if st.button("🔄 รีเซ็ตค่าการนับทั้งหมด", use_container_width=True, key="btn_reset"):
            for i in range(3):
                st.session_state[f'base_amp{i}'] = None
                st.session_state[f'history_a{i}'] = []
                st.session_state[f'status{i}'] = 'green'
                st.session_state[f'consec{i}'] = 0
                st.session_state[f'consec_dir{i}'] = None
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(3)

    for i in range(3):
        with cols[i]:
            # หุ้มเนื้อหาทั้งหมดด้วยกล่อง container(border=True) เพื่อทำเป็นกล่องการ์ดพรีเมียม
            with st.container(border=True):
                st.subheader(floor_names[i])
                rms_now = st.session_state[f'rms_ch{i}']
                hist = st.session_state[f'history_a{i}']
                base = st.session_state[f'base_amp{i}']

                st.metric(label="ค่าความสั่นไหวเฉลี่ย (RMS)", value=f"{rms_now:.4f} g")
                st.progress(min(int(rms_now / 0.15 * 100), 100))

                if base and base > 0:
                    delta_pct = (amps[i] - base) / base * 100
                    st.metric(f"Band Power ({FORCING_FREQ}Hz)", f"{amps[i]:.5f}", delta=f"{delta_pct:+.1f}%")
                else:
                    st.metric(f"Band Power ({FORCING_FREQ}Hz)", f"{amps[i]:.5f}")

                if len(hist) >= 3:
                    cv = np.std(hist)/np.mean(hist)*100 if np.mean(hist) > 0 else 0
                    st.caption(f"เสถียรภาพข้อมูล: Readings {len(hist)}/{HISTORY_SIZE} · CV={cv:.1f}% {'✅' if cv < 15 else '⚠️'}")

                st.markdown("---")

                if base and base > 0 and health[i] is not None:
                    pct = health[i]
                    status, cnt = update_status(pct, i, is_new_data)
                    st.metric("ดัชนีความสมบูรณ์ (Health)", f"{pct:.1f}%")
                    
                    if status == 'green': 
                        st.success(f"🟢 สถานะปกติ · {pct:.1f}%")
                    elif status == 'yellow': 
                        st.warning(f"🟡 เฝ้าระวังพิเศษ [{cnt}/{MIN_CONSEC}]")
                    else: 
                        st.error(f"🔴 ตรวจพบความเสียหายอาคาร! [{cnt}/{MIN_CONSEC}]")
                else:
                    st.info("💡 กรุณากดระบบล็อก Baseline")

    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # ส่วนแสดงผลกราฟชั้นสูง
    with st.container(border=True):
        st.subheader("📊 ผลการวิเคราะห์สเปกตรัมความถี่ (FFT Spectrum Layer Analysis)")
        result = get_fft_graph_data(df)
        if result[0] is not None:
            xf, m0, m1, m2 = result
            chart_df = pd.DataFrame({"ชั้น 1 (ฐาน)": m0, "ชั้น 2 (กลาง)": m1, "ชั้น 3 (ยอด)": m2}, index=xf)
            st.line_chart(chart_df[chart_df.index <= 20], x_label="Frequency (Hz)", y_label="PSD (Power Spectral Density)")

        with st.expander("🛠️ ข้อมูลการวินิจฉัยระบบฮาร์ดแวร์ (Advanced Hardware Diagnostics)"):
            dts = df['uptime_ms'].diff().dropna()
            nd = dts[(dts >= 15) & (dts <= 40)]
            st.write("สถิติตัวแปรช่วงเวลา Uptime Differential (ms):")
            st.write(nd.describe())

    # บล็อกข้อมูลสถานะ Cloud Function
    st.markdown("<br>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("### 🤖 สถานะการเชื่อมต่อเครือข่ายคลาวด์และ Telegram บอท")
        remote_state = fetch_remote_state()
        if not remote_state:
            st.caption("🔄 กำลังรอสัญญาณข้อมูลขากลับจาก Cloud Function...")
        else:
            cols2 = st.columns(3)
            for i in range(3):
                with cols2[i]:
                    st.caption(floor_names[i])
                    st.code(f"Telegram Alert State: {remote_state.get(f'status{i}', '-').upper()}\nLast Sync Health: {remote_state.get(f'last_pct{i}', '-')}%")
