import time
import streamlit as st
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Pomodoro Study Timer",
    page_icon="⏰",
    layout="centered",
)

st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #fff7f8 0%, #f3f6ff 100%); }
    .main-title { text-align:center; color:#29324b; font-size:2.2rem; font-weight:800; }
    .subtitle { text-align:center; color:#69738b; margin-bottom:1.5rem; }
    .timer-card {
        background: white; border: 1px solid #f0dfe4; border-radius: 24px;
        padding: 28px 20px; text-align:center; box-shadow: 0 8px 28px rgba(45,55,80,.07);
    }
    .timer-label { color:#7b8498; font-size:1.05rem; }
    .timer-time { color:#d85b78; font-size:5rem; font-weight:800; line-height:1.2; }
    .timer-note { color:#7b8498; font-size:.95rem; }
    div.stButton > button {
        border-radius: 12px; min-height: 2.8rem; font-weight: 650;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">⏰ Pomodoro Study Timer</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Belajar lebih fokus, istirahat lebih teratur.</div>', unsafe_allow_html=True)

DURATIONS = {
    "Belajar": 25 * 60,
    "Istirahat pendek": 5 * 60,
    "Istirahat panjang": 15 * 60,
}

if "mode" not in st.session_state:
    st.session_state.mode = "Belajar"
if "remaining" not in st.session_state:
    st.session_state.remaining = DURATIONS[st.session_state.mode]
if "running" not in st.session_state:
    st.session_state.running = False
if "end_time" not in st.session_state:
    st.session_state.end_time = None
if "sessions" not in st.session_state:
    st.session_state.sessions = 0
if "task" not in st.session_state:
    st.session_state.task = ""

def select_mode(mode):
    st.session_state.mode = mode
    st.session_state.remaining = DURATIONS[mode]
    st.session_state.running = False
    st.session_state.end_time = None

def start_timer():
    if not st.session_state.running:
        st.session_state.end_time = time.time() + st.session_state.remaining
        st.session_state.running = True

def pause_timer():
    if st.session_state.running and st.session_state.end_time is not None:
        st.session_state.remaining = max(0, int(st.session_state.end_time - time.time()))
        st.session_state.running = False
        st.session_state.end_time = None

def reset_timer():
    st.session_state.running = False
    st.session_state.end_time = None
    st.session_state.remaining = DURATIONS[st.session_state.mode]

st.text_input("Apa yang ingin kamu kerjakan hari ini?", key="task", placeholder="Contoh: Mengerjakan tugas Logika Matematika")

st.markdown("#### Pilih sesi")
mode_cols = st.columns(3)
for col, mode in zip(mode_cols, DURATIONS):
    with col:
        if st.button(mode, use_container_width=True, type="primary" if st.session_state.mode == mode else "secondary"):
            select_mode(mode)
            st.rerun()

if st.session_state.running:
    st_autorefresh(interval=1000, key="pomodoro_refresh")
    st.session_state.remaining = max(0, int(st.session_state.end_time - time.time()))
    if st.session_state.remaining <= 0:
        finished_mode = st.session_state.mode
        st.session_state.running = False
        st.session_state.end_time = None
        if finished_mode == "Belajar":
            st.session_state.sessions += 1
            if st.session_state.sessions % 4 == 0:
                st.session_state.mode = "Istirahat panjang"
            else:
                st.session_state.mode = "Istirahat pendek"
        else:
            st.session_state.mode = "Belajar"
        st.session_state.remaining = DURATIONS[st.session_state.mode]
        st.toast(f"Sesi {finished_mode.lower()} selesai! Lanjut ke {st.session_state.mode}.", icon="🎉")
        st.rerun()

mins, secs = divmod(st.session_state.remaining, 60)
time_text = f"{mins:02d}:{secs:02d}"

st.markdown(f"""
<div class="timer-card">
  <div class="timer-label">{st.session_state.mode}</div>
  <div class="timer-time">{time_text}</div>
  <div class="timer-note">{'Timer sedang berjalan' if st.session_state.running else 'Siap untuk memulai?'}</div>
</div>
""", unsafe_allow_html=True)

st.write("")
control_cols = st.columns(3)
with control_cols[0]:
    st.button("▶ Mulai", use_container_width=True, disabled=st.session_state.running, on_click=start_timer)
with control_cols[1]:
    st.button("⏸ Jeda", use_container_width=True, disabled=not st.session_state.running, on_click=pause_timer)
with control_cols[2]:
    st.button("↻ Ulangi", use_container_width=True, on_click=reset_timer)

st.write("")
metric_cols = st.columns(2)
metric_cols[0].metric("Sesi belajar selesai", st.session_state.sessions)
metric_cols[1].metric("Target per sesi", "25 menit")

st.info("Tips: setelah 4 sesi belajar, kamu akan diarahkan ke istirahat panjang selama 15 menit.")

with st.expander("Cara menggunakan aplikasi"):
    st.markdown("""
    1. Tulis tugas yang ingin diselesaikan.
    2. Pilih **Belajar**, lalu tekan **Mulai**.
    3. Tekan **Jeda** jika ingin menghentikan sementara.
    4. Tekan **Ulangi** untuk mengembalikan timer ke durasi awal.
    5. Setelah sesi belajar selesai, pilih sesi istirahat yang muncul.
    """)
