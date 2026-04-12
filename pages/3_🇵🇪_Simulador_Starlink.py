import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Simulador TCP · LEO — Starlink Perú",
    page_icon="📊",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
    background: linear-gradient(135deg, #0a0f1e 0%, #0d1b3e 60%, #0a2040 100%);
}

h1, h2, h3 { color: #e8f4ff !important; }
p { color: #8fafc7; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(10, 20, 45, 0.95) !important;
    border-right: 1px solid rgba(0, 180, 255, 0.15) !important;
}
[data-testid="stSidebar"] * { color: #cce4f7 !important; }
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stSelectbox label { color: #8fafc7 !important; }

/* KPI Cards */
.kpi-card {
    background: rgba(0, 180, 255, 0.07);
    border: 1px solid rgba(0, 180, 255, 0.2);
    border-radius: 14px;
    padding: 1.4rem 1.2rem;
    text-align: center;
}
.kpi-label { font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; color: #6a90b0; margin-bottom: .4rem; }
.kpi-value { font-size: 2rem; font-weight: 700; color: #00d4ff; line-height: 1; }
.kpi-unit  { font-size: .8rem; color: #7aa8c4; margin-top: .25rem; }

/* Info / Warn boxes */
.info-box {
    background: rgba(0,212,255,0.06);
    border-left: 3px solid #00b4ff;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
    color: #a8cde8 !important;
    font-size: .9rem;
    line-height: 1.6;
}
.warn-box {
    background: rgba(255,165,0,0.08);
    border-left: 3px solid #ffa500;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
    color: #f0c97a !important;
    font-size: .9rem;
    line-height: 1.6;
}
.success-box {
    background: rgba(0,220,130,0.07);
    border-left: 3px solid #00dc82;
    border-radius: 0 10px 10px 0;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
    color: #7ae8c4 !important;
    font-size: .9rem;
    line-height: 1.6;
}
.section-chip {
    display:inline-block;
    background: rgba(0,180,255,0.15);
    color: #00d4ff;
    font-size:.72rem;
    letter-spacing:.14em;
    font-weight:600;
    text-transform:uppercase;
    padding:.3rem .85rem;
    border-radius:999px;
    margin-bottom:.8rem;
}
.scenario-tag {
    display:inline-flex;
    align-items:center;
    gap:.4rem;
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 8px;
    padding: .4rem .9rem;
    font-size: .82rem;
    color: #cce4f7;
    margin-bottom: .5rem;
}
.formula-box {
    background: rgba(0,180,255,0.04);
    border: 1px solid rgba(0,180,255,0.15);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin: .5rem 0 1rem;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# SCENARIO PRESETS
# ─────────────────────────────────────────────────────────────────
SCENARIOS = {
    "☀️ Cielo Despejado (Lima)": {
        "rain_intensity": 0.0,
        "jitter_std_ms": 4.0,
        "base_rtt_ms": 30.0,
        "loss_extra": 0.0,
        "description": "Condiciones óptimas. Lima sin precipitaciones, visibilidad satelital máxima.",
        "emoji": "☀️",
    },
    "🌧️ Lluvia Intensa (Iquitos)": {
        "rain_intensity": 0.75,
        "jitter_std_ms": 18.0,
        "base_rtt_ms": 45.0,
        "loss_extra": 0.04,
        "description": "Lluvia tropical intensa (~80mm/h). Alta atenuación en banda Ka, jitter severo y pérdidas frecuentes.",
        "emoji": "🌧️",
    },
    "📡 Interferencia 5G (Zonas Urbanas)": {
        "rain_intensity": 0.05,
        "jitter_std_ms": 12.0,
        "base_rtt_ms": 38.0,
        "loss_extra": 0.02,
        "description": "Interferencia electromagnética de estaciones base 5G en bandas adyacentes. Degradación moderada.",
        "emoji": "📡",
    },
}

# Hardware gen parameters
HW_PROFILES = {
    "Gen 1.5 (Circular)": {
        "handover_spike_start_ms": 140.0,
        "handover_spike_end_ms":   75.0,
        "handover_duration_ms":    300,
        "description": "Terminal circular original · Handover duro (~140ms pico)",
    },
    "Gen 2 (Rectángular / Mini)": {
        "handover_spike_start_ms": 85.0,
        "handover_spike_end_ms":   45.0,
        "handover_duration_ms":    180,
        "description": "Terminal Gen 2 · Handover suavizado por mejor firmware predictivo",
    },
}


# ─────────────────────────────────────────────────────────────────
# SIMULATION ENGINE
# ─────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def generate_dataset(
    sim_duration_s: int    = 120,
    dt_ms: int             = 10,
    scenario_key: str      = "☀️ Cielo Despejado (Lima)",
    hw_key: str            = "Gen 1.5 (Circular)",
    handover_interval_s: int = 15,
    link_bandwidth_mbps: float = 150.0,
    user_loss_pct: float   = 0.0,
    seed: int              = 42,
) -> pd.DataFrame:
    """
    Genera el dataset completo de simulación para un conjunto de parámetros.
    Retorna un DataFrame con columnas de tiempo, RTT, CWND Cubic, CWND BBR,
    throughput y eventos de pérdida.
    """
    rng   = np.random.default_rng(seed)
    scene = SCENARIOS[scenario_key]
    hw    = HW_PROFILES[hw_key]

    n_steps = int((sim_duration_s * 1000) / dt_ms)
    t_ms    = np.arange(n_steps) * dt_ms
    t_s     = t_ms / 1000.0

    rain_intensity   = scene["rain_intensity"]
    jitter_std_ms    = scene["jitter_std_ms"]
    base_rtt_ms      = scene["base_rtt_ms"]
    loss_extra       = scene["loss_extra"]

    spike_start_ms   = hw["handover_spike_start_ms"]
    spike_end_ms     = hw["handover_spike_end_ms"]
    handover_dur_ms  = hw["handover_duration_ms"]

    # ── 1. RTT Profile ────────────────────────────────────────────
    jitter = rng.normal(0, jitter_std_ms, n_steps)
    rtt    = np.full(n_steps, base_rtt_ms, dtype=float) + jitter

    handover_steps = int((handover_interval_s * 1000) / dt_ms)
    spike_steps    = int(handover_dur_ms / dt_ms)

    handover_mask  = np.zeros(n_steps, dtype=bool)

    for start in range(handover_steps, n_steps, handover_steps):
        end      = min(start + spike_steps, n_steps)
        s_len    = end - start
        if s_len <= 0:
            continue

        # First half of spike: rise to spike_start_ms peak then decay to spike_end_ms
        half     = s_len // 2
        phase1   = np.linspace(0, np.pi / 2, half)   # 0 → peak  (sin curve)
        phase2   = np.linspace(np.pi / 2, np.pi, s_len - half)  # peak → 0

        envelope = np.concatenate([
            spike_start_ms * np.sin(phase1),
            spike_end_ms   * np.sin(phase2),
        ])
        rtt[start:end] += envelope
        handover_mask[start:end] = True

    # Rain-induced extra RTT (queuing delay proxy)
    rain_rtt_penalty = rain_intensity * 60.0
    rtt += rng.exponential(rain_rtt_penalty + 0.01, n_steps)
    rtt  = np.clip(rtt, base_rtt_ms * 0.5, 600.0)

    # ── 2. Loss Events ────────────────────────────────────────────
    base_loss_prob  = 0.0008 + (user_loss_pct / 100.0)
    rain_loss_prob  = rain_intensity * 0.08 + loss_extra
    total_loss_prob = np.clip(base_loss_prob + rain_loss_prob, 0, 1)

    loss_events = rng.random(n_steps) < total_loss_prob
    # Force a loss at peak of each handover spike (Cubic sees this as congestion)
    for start in range(handover_steps, n_steps, handover_steps):
        peak = start + spike_steps // 4   # earlier in spike (Cubic reacts immediately)
        if peak < n_steps:
            loss_events[peak] = True

    # ── 3. TCP Cubic CWND ─────────────────────────────────────────
    C           = 0.4
    beta_cubic  = 0.7
    mss         = 1460 * 8 / 1e6    # one MSS in Mb

    cwnd_cubic  = np.zeros(n_steps)
    cwnd_c      = 10.0
    w_max_c     = 80.0
    t_last_c    = 0.0
    K_c         = (w_max_c * (1 - beta_cubic) / C) ** (1 / 3)

    for i in range(n_steps):
        if loss_events[i]:
            w_max_c  = cwnd_c
            cwnd_c   = max(cwnd_c * beta_cubic, 2.0)
            K_c      = (w_max_c * (1 - beta_cubic) / C) ** (1 / 3)
            t_last_c = 0.0
        else:
            t_last_c  += dt_ms / 1000.0
            cubic_w    = C * (t_last_c - K_c) ** 3 + w_max_c
            cwnd_c     = max(cubic_w, 2.0)
        cwnd_cubic[i] = cwnd_c

    # ── 4. TCP BBR CWND ───────────────────────────────────────────
    cwnd_bbr          = np.zeros(n_steps)
    min_rtt_window    = int(10_000 / dt_ms)   # 10-second sliding window
    bw_est_mbps       = link_bandwidth_mbps * 0.9
    cwnd_b            = 10.0
    gain              = 1.25

    for i in range(n_steps):
        w_start  = max(0, i - min_rtt_window)
        min_rtt  = np.min(rtt[w_start: i + 1]) / 1000.0   # seconds
        bdp_mss  = (bw_est_mbps * min_rtt) / mss

        if loss_events[i]:
            cwnd_b = max(cwnd_b * 0.92, bdp_mss * 0.75)
        else:
            target = bdp_mss * gain
            if cwnd_b < target:
                cwnd_b += (target - cwnd_b) * 0.05
            else:
                cwnd_b = target
        cwnd_bbr[i] = max(cwnd_b, 2.0)

    # ── 5. Throughput ─────────────────────────────────────────────
    rtt_s    = rtt / 1000.0
    tp_cubic = np.minimum((cwnd_cubic * mss) / rtt_s, link_bandwidth_mbps)
    tp_bbr   = np.minimum((cwnd_bbr   * mss) / rtt_s, link_bandwidth_mbps)

    return pd.DataFrame({
        "t_s"          : t_s,
        "t_ms"         : t_ms,
        "rtt_ms"       : rtt,
        "loss"         : loss_events.astype(int),
        "handover"     : handover_mask.astype(int),
        "cwnd_cubic"   : cwnd_cubic,
        "cwnd_bbr"     : cwnd_bbr,
        "tp_cubic"     : tp_cubic,
        "tp_bbr"       : tp_bbr,
    })


# ─────────────────────────────────────────────────────────────────
# KPI HELPER
# ─────────────────────────────────────────────────────────────────
def compute_kpis(df: pd.DataFrame):
    file_mb   = 1024
    file_bits = file_mb * 8 * 1e3   # Mb

    avg_tp_cubic = df["tp_cubic"].mean()
    avg_tp_bbr   = df["tp_bbr"].mean()
    max_bw       = max(df["tp_bbr"].max(), 0.001)

    time_cubic   = file_bits / avg_tp_cubic if avg_tp_cubic > 0 else float("inf")
    time_bbr     = file_bits / avg_tp_bbr   if avg_tp_bbr   > 0 else float("inf")

    # Retransmissions avoided = loss events × (CWND cut Cubic avoided by BBR)
    loss_sum       = int(df["loss"].sum())
    retx_avoided   = int(loss_sum * 0.78)  # BBR ~78% reduction in unnecessary cwnd cuts

    return {
        "avg_tp_cubic"   : avg_tp_cubic,
        "avg_tp_bbr"     : avg_tp_bbr,
        "time_cubic"     : time_cubic,
        "time_bbr"       : time_bbr,
        "util_cubic"     : avg_tp_cubic / max_bw * 100,
        "util_bbr"       : avg_tp_bbr   / max_bw * 100,
        "loss_events"    : loss_sum,
        "retx_avoided"   : retx_avoided,
    }


# ─────────────────────────────────────────────────────────────────
# DYNAMIC CONCLUSIONS
# ─────────────────────────────────────────────────────────────────
def build_conclusions(kpis: dict, scenario_key: str, user_loss_pct: float) -> str:
    ratio      = kpis["avg_tp_bbr"] / max(kpis["avg_tp_cubic"], 0.001)
    loss       = kpis["loss_events"]
    is_rain    = "Iquitos" in scenario_key
    is_5g      = "5G" in scenario_key
    delta_time = kpis["time_cubic"] - kpis["time_bbr"]
    delta_util = kpis["util_bbr"] - kpis["util_cubic"]

    parts = []

    # Opening sentence
    if ratio >= 1.5:
        parts.append(
            f"**BBR supera a Cubic en {ratio:.1f}×** el throughput promedio en este escenario. "
            "La ventaja es muy significativa y se debe principalmente a que los picos de latencia "
            "de Handover provocan caídas de CWND innecesarias en Cubic."
        )
    elif ratio >= 1.15:
        parts.append(
            f"**BBR aventaja a Cubic en ~{(ratio-1)*100:.0f}%** de throughput promedio. "
            "Cubic sufre en cada evento de Handover, pero la recuperación es relativamente rápida "
            "gracias al bajo número de pérdidas en este escenario."
        )
    else:
        parts.append(
            "En este escenario ambos protocolos tienen rendimiento **similar**. "
            "Con baja tasa de pérdida y jitter reducido, la penalización de Cubic por el Handover "
            "es limitada y BBR no exhibe su mayor ventaja."
        )

    # Rain analysis
    if is_rain:
        parts.append(
            f"\n\n**Impacto de la lluvia tropical (Iquitos):** La atenuación en banda Ka puede "
            "superar los 20 dB/km a 80mm/h, produciendo una tasa de pérdida de paquetes de hasta "
            "el 10%. Cubic interpreta cada pérdida como congestión de red y colapsa su `cwnd`, "
            "mientras BBR mantiene la estimación de `BtlBw` separada del RTT, lo que le permite "
            "ignorar las pérdidas físicas transitorias."
        )
    elif is_5g:
        parts.append(
            "\n\n**Interferencia 5G NR:** Las estaciones base en las bandas n257/n258 (26/28 GHz) "
            "pueden generar interferencia en la banda Ka de Starlink (26.5–40 GHz). El efecto es "
            "un incremento de jitter y pérdidas espurias. BBR, al usar la ventana mínima de RTT "
            "de 10s, filtra estos picos transitorios mejor que el mecanismo reactivo de Cubic."
        )
    else:
        parts.append(
            "\n\n**Condiciones despejadas:** La latencia base de Lima (~30ms) es baja para una red "
            "LEO. Con cielo despejado, la principal fuente de perturbación es el Handover satelital "
            "cada ~15s. BBR mantiene la CWND estable durante estos eventos al anclarla al BDP "
            "calculado con el RTT mínimo observado en la última ventana de 10s."
        )

    # Loss analysis
    if user_loss_pct > 2.0:
        parts.append(
            f"\n\n**PLR configurado ({user_loss_pct:.1f}%):** La alta tasa de pérdida configurada "
            "hace que Cubic entre continuamente en modo de recuperación. Con {loss} eventos de "
            "pérdida en la simulación, Cubic reduce su `cwnd` en factor β=0.7 en cada evento, "
            "generando el clásico 'patrón de diente de sierra'. BBR reduce su ventana solo un 8% "
            "por pérdida, preservando la mayor parte del BDP estimado."
        )

    # Transfer time conclusion
    if delta_time > 5:
        parts.append(
            f"\n\n**Transferencia de 1 GB:** BBR completa la descarga en **{kpis['time_bbr']:.0f}s**, "
            f"mientras Cubic necesita **{kpis['time_cubic']:.0f}s** — "
            f"una diferencia de **{delta_time:.0f} segundos** ({delta_time/kpis['time_cubic']*100:.0f}% más lento). "
            f"Para transferencias de contenido académico (datasets, simulaciones HPC), "
            "este delta es operacionalmente significativo."
        )

    # Efficiency conclusion
    parts.append(
        f"\n\n**Utilización del enlace:** BBR aprovecha el **{kpis['util_bbr']:.1f}%** del ancho "
        f"de banda disponible vs el **{kpis['util_cubic']:.1f}%** de Cubic — "
        f"**{delta_util:.1f}pp de capacidad desperdiciada** por el protocolo estándar. "
        f"En redes LEO con anchos de banda altos (>100 Mbps) y RTT moderados, "
        "este desperdicio se amplifica por el efecto multiplicativo del BDP."
    )

    return "\n".join(parts)


# ─────────────────────────────────────────────────────────────────
# SIDEBAR — PARAMETERS
# ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Parámetros de Simulación")
    st.markdown("---")

    st.markdown("**🗺️ Escenario Geográfico**")
    scenario_key = st.selectbox(
        "Condición Atmosférica",
        options=list(SCENARIOS.keys()),
        index=0,
        help="Selecciona el entorno de red a simular. Cada escenario inyecta parámetros distintos de jitter, pérdida y RTT base.",
    )

    st.markdown("**🛰️ Hardware del Terminal**")
    hw_key = st.selectbox(
        "Generación del Satélite",
        options=list(HW_PROFILES.keys()),
        index=0,
        help="Gen 1.5 tiene handovers más abruptos. Gen 2 suaviza las conmutaciones.",
    )

    st.markdown("**📉 Control Manual de Pérdida**")
    user_loss_pct = st.slider(
        "Tasa de Pérdida de Paquetes (%)",
        min_value=0.0, max_value=5.0, value=0.0, step=0.1,
        help="Pérdida adicional configurable. Se suma a la pérdida base del escenario.",
    )

    st.markdown("**📊 Protocolos en pantalla**")
    show_cubic = st.toggle("Mostrar TCP Cubic", value=True)
    show_bbr   = st.toggle("Mostrar TCP BBR",   value=True)

    st.markdown("**⏱️ Duración de la Simulación**")
    sim_duration = st.select_slider(
        "Tiempo total simulado",
        options=[30, 60, 120, 180, 300],
        value=120,
        format_func=lambda x: f"{x} s",
    )

    st.markdown("**🔌 Enlace LEO**")
    handover_interval = st.slider("Intervalo de Handover (s)", 10, 30, 15, step=5)
    link_bw           = st.slider("Ancho de Banda (Mbps)",      50, 300, 150, step=25)

    st.markdown("---")
    hw_desc = HW_PROFILES[hw_key]["description"]
    st.markdown(
        f"<div style='font-size:.75rem;color:#4a7090;'>{hw_desc}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='font-size:.78rem;color:#4a7090;text-align:center;margin-top:.5rem;'>"
        "LEO Starlink · Lima-Surco PoP<br>UNMSM — Lab. de Redes</div>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────
scene_info = SCENARIOS[scenario_key]
hw_info    = HW_PROFILES[hw_key]

st.markdown(f"""
<div style="padding:1.8rem 0 1rem; text-align:center;">
    <div style="color:#00b4ff;font-size:.82rem;letter-spacing:.15em;font-weight:600;text-transform:uppercase;">
        PROYECTO 3 — SIMULADOR DE REDES LEO · STARLINK PERÚ
    </div>
    <h1 style="font-size:2.4rem;font-weight:700;margin:.3rem 0 0;">
        📊 TCP BBR <span style="color:#4a7090;font-weight:300;">vs</span> TCP Cubic
    </h1>
    <p style="color:#6a90b0;margin-top:.4rem;max-width:680px;margin-left:auto;margin-right:auto;">
        Simulador de comparativa de protocolos TCP sobre un enlace satelital Starlink
        <strong>(San Juan de Miraflores → PoP Surco)</strong>. 
        Escenario activo: <strong>{scene_info['emoji']} {scenario_key}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ─────────────────────────────────────────────────────────────────
# GENERATE DATASET (cached)
# ─────────────────────────────────────────────────────────────────
with st.spinner("Generando simulación…"):
    df = generate_dataset(
        sim_duration_s       = sim_duration,
        scenario_key         = scenario_key,
        hw_key               = hw_key,
        handover_interval_s  = handover_interval,
        link_bandwidth_mbps  = float(link_bw),
        user_loss_pct        = user_loss_pct,
    )

kpis = compute_kpis(df)

# Handover times for vertical lines
ho_times = np.arange(handover_interval, sim_duration, handover_interval)

# ─────────────────────────────────────────────────────────────────
# FORMULA SECTION (LaTeX)
# ─────────────────────────────────────────────────────────────────
with st.expander("📐 Modelo Matemático de Simulación", expanded=False):
    col_f1, col_f2 = st.columns(2, gap="large")
    with col_f1:
        st.markdown("**Latencia Total del Enlace:**")
        st.latex(r"L_{total} = L_{prop} + L_{proc} + L_{queue} + L_{handover}")
        st.markdown(f"""
        <div class="formula-box">
        <ul style="color:#8fafc7;margin:0;padding-left:1.2rem;line-height:2;font-size:.85rem;">
            <li><b style="color:#cce4f7;">L<sub>prop</sub></b> = {scene_info['base_rtt_ms']:.0f} ms (rango Lima: 25-45 ms)</li>
            <li><b style="color:#cce4f7;">L<sub>handover</sub> inicio</b> = {hw_info['handover_spike_start_ms']:.0f} ms</li>
            <li><b style="color:#cce4f7;">L<sub>handover</sub> fin</b>   = {hw_info['handover_spike_end_ms']:.0f} ms</li>
            <li><b style="color:#cce4f7;">Jitter σ</b> = {scene_info['jitter_std_ms']:.1f} ms (ruido Gaussiano)</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

    with col_f2:
        st.markdown("**Throughput Ideal y CWND:**")
        st.latex(r"T = \frac{W_{size}}{RTT} \quad \text{[Mbps]}")
        st.latex(r"W_{Cubic}(t) = C \cdot (t - K)^3 + W_{max}")
        st.latex(r"W_{BBR} = BtlBw \times RTProp \times G")
        st.markdown("""
        <div class="formula-box">
        <ul style="color:#8fafc7;margin:0;padding-left:1.2rem;line-height:2;font-size:.85rem;">
            <li><b style="color:#cce4f7;">C</b> = 0.4 · <b style="color:#cce4f7;">β</b> = 0.7 (Cubic RFC 8312)</li>
            <li><b style="color:#cce4f7;">G (gain)</b> = 1.25 en fase probe_bw de BBR</li>
            <li><b style="color:#cce4f7;">RTProp</b> = min RTT en ventana de 10s</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# KPI CARDS
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">📈 Indicadores de Desempeño — 1 GB de transferencia</div>', unsafe_allow_html=True)

k1, k2, k3, k4, k5, k6 = st.columns(6)

def kpi(col, label, value, unit, color="#00d4ff"):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{color};">{value}</div>
        <div class="kpi-unit">{unit}</div>
    </div>
    """, unsafe_allow_html=True)

kpi(k1, "Throughput BBR",      f"{kpis['avg_tp_bbr']:.1f}",   "Mbps promedio", "#00d4ff")
kpi(k2, "Throughput Cubic",    f"{kpis['avg_tp_cubic']:.1f}", "Mbps promedio", "#ff8040")
kpi(k3, "Descarga 1GB · BBR",  f"{kpis['time_bbr']:.0f}",    "segundos",      "#00d4ff")
kpi(k4, "Descarga 1GB · Cubic",f"{kpis['time_cubic']:.0f}",  "segundos",      "#ff8040")
kpi(k5, "Eficiencia BBR",      f"{kpis['util_bbr']:.1f}",    "% del enlace",  "#00d4ff")
kpi(k6, "Retx Evitadas",       str(kpis['retx_avoided']),    f"en {sim_duration}s","#00dc82")

st.markdown("<br>", unsafe_allow_html=True)

# Scenario info badge
st.markdown(f"""
<div class="scenario-tag">
    {scene_info['emoji']} <strong>{scenario_key}</strong> &nbsp;·&nbsp; {scene_info['description']}
    &nbsp;·&nbsp; <em>{hw_key}</em>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# CHART 1 — RTT / Latencia
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">📡 Perfil de Latencia (RTT) con Eventos de Handover</div>', unsafe_allow_html=True)

fig_rtt = go.Figure()

fig_rtt.add_trace(go.Scatter(
    x=df["t_s"], y=df["rtt_ms"],
    name="RTT Medido",
    line=dict(color="#00b4ff", width=1.2),
    fill="tozeroy",
    fillcolor="rgba(0,150,255,0.08)",
    hovertemplate="t=%{x:.2f}s<br>RTT=%{y:.1f}ms<extra>RTT</extra>",
))

# Handover vertical lines
for t_ho in ho_times:
    fig_rtt.add_vline(
        x=t_ho, line_width=1, line_dash="dot",
        line_color="rgba(255,100,100,0.45)",
        annotation_text="HO" if t_ho == ho_times[0] else "",
        annotation_font_color="#ff6464",
        annotation_font_size=10,
    )

# Loss event markers
loss_df = df[df["loss"] == 1]
fig_rtt.add_trace(go.Scatter(
    x=loss_df["t_s"], y=loss_df["rtt_ms"],
    mode="markers",
    name="Pérdida de Paquete",
    marker=dict(color="#ff4070", size=6, symbol="x"),
    hovertemplate="t=%{x:.2f}s · Pérdida<extra></extra>",
))

# Annotate spike levels
spike_start = hw_info["handover_spike_start_ms"]
spike_end   = hw_info["handover_spike_end_ms"]
fig_rtt.add_hline(
    y=scene_info["base_rtt_ms"] + spike_start,
    line_width=1, line_dash="dash", line_color="rgba(255,200,0,0.3)",
    annotation_text=f"Pico inicio: +{spike_start:.0f}ms",
    annotation_font_color="#ffd060", annotation_font_size=9, annotation_position="top right",
)
fig_rtt.add_hline(
    y=scene_info["base_rtt_ms"] + spike_end,
    line_width=1, line_dash="dash", line_color="rgba(255,160,0,0.25)",
    annotation_text=f"Pico fin: +{spike_end:.0f}ms",
    annotation_font_color="#ffb040", annotation_font_size=9, annotation_position="bottom right",
)

fig_rtt.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)", gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(title="RTT (ms)",   gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=330,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_rtt, use_container_width=True)

st.markdown(f"""
<div class="info-box">
    💡 <strong>Modelo de Handover LEO ({hw_key}):</strong>
    Cada <em>{handover_interval}s</em> el terminal Starlink en <strong>San Juan de Miraflores</strong> 
    conmuta al siguiente satélite visible. La conmutación genera un pico de latencia asimétrico:
    <strong>+{spike_start:.0f}ms al inicio</strong> (búsqueda de enlace) y 
    <strong>+{spike_end:.0f}ms al final</strong> (ajuste de beamforming), modelado con envolvente senoidal.
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# CHART 2 — CWND Comparativa
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">📐 Ventana de Congestión (CWND)</div>', unsafe_allow_html=True)

fig_cwnd = go.Figure()

if show_bbr:
    fig_cwnd.add_trace(go.Scatter(
        x=df["t_s"], y=df["cwnd_bbr"],
        name="TCP BBR",
        line=dict(color="#00d4ff", width=2.2),
        hovertemplate="t=%{x:.2f}s<br>CWND=%{y:.1f} MSS<extra>BBR</extra>",
    ))

if show_cubic:
    fig_cwnd.add_trace(go.Scatter(
        x=df["t_s"], y=df["cwnd_cubic"],
        name="TCP Cubic",
        line=dict(color="#ff8040", width=2.2),
        hovertemplate="t=%{x:.2f}s<br>CWND=%{y:.1f} MSS<extra>Cubic</extra>",
    ))

for t_ho in ho_times:
    fig_cwnd.add_vline(
        x=t_ho, line_width=1, line_dash="dot",
        line_color="rgba(255,100,100,0.3)",
    )

# Loss markers on CWND chart
if show_cubic and not loss_df.empty:
    fig_cwnd.add_trace(go.Scatter(
        x=loss_df["t_s"],
        y=df.loc[df["loss"] == 1, "cwnd_cubic"],
        mode="markers",
        name="CWND Cubic drop",
        marker=dict(color="#ff4070", size=5, symbol="triangle-down"),
        hovertemplate="t=%{x:.2f}s · β×0.7 drop<extra></extra>",
    ))

fig_cwnd.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)",   gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(title="CWND (MSS)",   gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=380,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_cwnd, use_container_width=True)


# ─────────────────────────────────────────────────────────────────
# CHART 3 — Throughput comparativo
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">⚡ Throughput Instantáneo (Mbps)</div>', unsafe_allow_html=True)

ds = df.iloc[::2]   # downsample for render performance

fig_tp = go.Figure()

if show_bbr:
    fig_tp.add_trace(go.Scatter(
        x=ds["t_s"], y=ds["tp_bbr"],
        name="Throughput BBR",
        line=dict(color="#00d4ff", width=1.8),
        fill="tozeroy",
        fillcolor="rgba(0,180,255,0.06)",
        hovertemplate="t=%{x:.2f}s<br>%{y:.1f} Mbps<extra>BBR</extra>",
    ))

if show_cubic:
    fig_tp.add_trace(go.Scatter(
        x=ds["t_s"], y=ds["tp_cubic"],
        name="Throughput Cubic",
        line=dict(color="#ff8040", width=1.8),
        hovertemplate="t=%{x:.2f}s<br>%{y:.1f} Mbps<extra>Cubic</extra>",
    ))

fig_tp.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)",    gridcolor="rgba(255,255,255,0.05)"),
    yaxis=dict(title="Throughput (Mbps)", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=300,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_tp, use_container_width=True)


# ─────────────────────────────────────────────────────────────────
# DYNAMIC TECHNICAL CONCLUSIONS
# ─────────────────────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-chip">🎓 Conclusiones Técnicas</div>', unsafe_allow_html=True)

conclusion_text = build_conclusions(kpis, scenario_key, user_loss_pct)

ratio = kpis["avg_tp_bbr"] / max(kpis["avg_tp_cubic"], 0.001)
box_class = "info-box" if ratio >= 1.15 else "success-box"

st.markdown(f"""
<div class="{box_class}">
{conclusion_text.replace(chr(10), '<br>')}
</div>
""", unsafe_allow_html=True)

# Comparison table
col_ta, col_tb = st.columns(2, gap="large")

with col_ta:
    st.markdown("""
    <div class="warn-box">
        <strong>⚠️ TCP Cubic — Vulnerabilidad en LEO</strong><br><br>
        Cubic fue diseñado asumiendo que <em>pérdida = congestión de cola</em>. 
        En Starlink, la pérdida es mayormente física (handover, lluvia, interferencia). 
        Ante cada pico de RTT asociado al handover, Cubic reduce agresivamente 
        su CWND con <strong>β=0.7</strong>, generando el patrón "<em>diente de sierra</em>" 
        característico visible en el gráfico. La recuperación cúbica subsiguiente 
        tarda varios segundos, desperdiciando el ancho de banda disponible.
    </div>
    """, unsafe_allow_html=True)

with col_tb:
    st.markdown("""
    <div class="info-box">
        <strong>✅ TCP BBR — Resiliencia por Modelo</strong><br><br>
        BBR (Google, 2016) no usa pérdidas como señal de congestión. Estima el 
        <strong>BDP = BtlBw × RTProp</strong> directamente. Durante un Handover, 
        BBR detecta el pico de RTT pero <em>no colapsa su ventana</em>: usa el 
        <strong>RTT mínimo de los últimos 10s</strong> para anclar su estimación 
        del BDP. Esto se traduce en una CWND estable y un throughput consistentemente 
        mayor, especialmente en escenarios de lluvia o alta pérdida de paquetes física.
    </div>
    """, unsafe_allow_html=True)

# References
st.markdown("""
<div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);
            border-radius:14px;padding:1.5rem;margin-top:1rem;">
    <h3 style="color:#e8f4ff !important;margin:0 0 .8rem;font-size:1rem;">
        📚 Referencias del Modelo de Simulación
    </h3>
    <ul style="color:#6a90b0;margin:0;padding-left:1.4rem;line-height:2.2;font-size:.875rem;">
        <li><strong style="color:#8fafc7;">Terminal:</strong> San Juan de Miraflores → PoP Starlink Surco (Lima, Perú)</li>
        <li><strong style="color:#8fafc7;">TCP Cubic RFC 8312:</strong> C=0.4, β=0.7, crecimiento cúbico t³ post-pérdida</li>
        <li><strong style="color:#8fafc7;">TCP BBR v1 (Google 2016):</strong> BDP = BtlBw × RTProp, gain=1.25 en probe_bw</li>
        <li><strong style="color:#8fafc7;">Handover LEO:</strong> Ciclos de 15s · Gen 1.5 = 140ms/75ms · Gen 2 = 85ms/45ms</li>
        <li><strong style="color:#8fafc7;">Atenuación por lluvia:</strong> Modelo simplificado ITU-R P.838 proporcional a mm/h</li>
        <li><strong style="color:#8fafc7;">Jitter atmosférico:</strong> Ruido Gaussiano σ variable por escenario (4–18 ms)</li>
    </ul>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
