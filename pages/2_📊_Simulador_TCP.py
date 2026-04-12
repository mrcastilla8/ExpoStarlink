import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Simulador TCP · LEO",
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

/* Info boxes */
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
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# SIMULATION ENGINE — pre-generates full dataset once per param set
# ─────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def generate_dataset(
    sim_duration_s: int = 120,
    dt_ms: int = 10,
    rain_intensity: float = 0.0,
    base_rtt_ms: float = 30.0,
    handover_interval_s: int = 15,
    handover_spike_ms: float = 100.0,
    handover_duration_ms: int = 200,
    jitter_std_ms: float = 5.0,
    link_bandwidth_mbps: float = 150.0,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Pre-generate the full simulation dataset for a given parameter set.
    Cached by Streamlit so re-renders don't recompute.
    """
    rng = np.random.default_rng(seed)
    n_steps = int((sim_duration_s * 1000) / dt_ms)
    t_ms = np.arange(n_steps) * dt_ms          # time axis in ms
    t_s  = t_ms / 1000.0

    # ── 1. RTT Profile ────────────────────────────────────────────
    jitter = rng.normal(0, jitter_std_ms, n_steps)
    rtt = np.full(n_steps, base_rtt_ms) + jitter

    # Handover spikes
    handover_steps = int((handover_interval_s * 1000) / dt_ms)
    spike_steps    = int(handover_duration_ms / dt_ms)
    for start in range(handover_steps, n_steps, handover_steps):
        end = min(start + spike_steps, n_steps)
        # Smooth spike using a half-sine envelope
        spike_len = end - start
        envelope  = np.sin(np.linspace(0, np.pi, spike_len))
        rtt[start:end] += handover_spike_ms * envelope

    # Rain loss → extra RTT penalty (congestion-like queuing delay)
    rain_rtt_penalty = rain_intensity * 60.0   # up to +6ms additional mean RTT at 10%
    rtt += rng.exponential(rain_rtt_penalty + 0.01, n_steps)
    rtt = np.clip(rtt, base_rtt_ms * 0.6, 500.0)

    # ── 2. Loss Events ────────────────────────────────────────────
    base_loss_prob   = 0.001              # 0.1% baseline
    rain_loss_prob   = rain_intensity * 0.10
    total_loss_prob  = np.clip(base_loss_prob + rain_loss_prob, 0, 1)

    # Mark loss events (also trigger on handover spike peaks)
    loss_events = rng.random(n_steps) < total_loss_prob
    # Force a loss event near the peak of each handover spike
    for start in range(handover_steps, n_steps, handover_steps):
        peak = start + spike_steps // 2
        if peak < n_steps:
            loss_events[peak] = True

    # ── 3. TCP Cubic CWND ─────────────────────────────────────────
    # Cubic growth: W(t) = C*(t - K)^3 + W_max
    C = 0.4
    beta_cubic = 0.7
    mss = 1460 * 8 / 1e6     # one MSS in Mb

    cwnd_cubic = np.zeros(n_steps)
    cwnd_c     = 10.0          # initial cwnd (in MSS units)
    w_max_c    = 80.0
    t_since_last_loss_c = 0.0
    K_c        = (w_max_c * (1 - beta_cubic) / C) ** (1/3)

    for i in range(n_steps):
        if loss_events[i]:
            w_max_c = cwnd_c
            cwnd_c  = max(cwnd_c * beta_cubic, 2.0)
            K_c     = (w_max_c * (1 - beta_cubic) / C) ** (1/3)
            t_since_last_loss_c = 0.0
        else:
            t_since_last_loss_c += dt_ms / 1000.0
            cubic_w = C * (t_since_last_loss_c - K_c) ** 3 + w_max_c
            cwnd_c = max(cubic_w, 2.0)
        cwnd_cubic[i] = cwnd_c

    # ── 4. TCP BBR CWND ───────────────────────────────────────────
    # BBR tracks min-RTT and BDP; resilient to RTT spikes (no cwnd cut on RTT rise alone)
    cwnd_bbr = np.zeros(n_steps)
    min_rtt_window = int(10_000 / dt_ms)   # 10-second min-RTT window

    # BBR BDP target = BW_est * min_RTT
    bw_est_mbps = link_bandwidth_mbps * 0.9   # start near capacity
    cwnd_b      = 10.0
    gain        = 1.25                        # probe_bw gain factor

    for i in range(n_steps):
        window_start = max(0, i - min_rtt_window)
        min_rtt      = np.min(rtt[window_start : i + 1]) / 1000.0   # seconds
        bdp_mss      = (bw_est_mbps * min_rtt) / mss

        if loss_events[i]:
            # BBR: only mild reaction (startup → drain phase, ~brief cwnd reduction)
            cwnd_b = max(cwnd_b * 0.92, bdp_mss * 0.75)
        else:
            # Steady growth toward BDP target
            target = bdp_mss * gain
            if cwnd_b < target:
                cwnd_b += (target - cwnd_b) * 0.05   # smooth convergence
            else:
                cwnd_b = target
        cwnd_bbr[i] = max(cwnd_b, 2.0)

    # ── 5. Throughput derivation ──────────────────────────────────
    # Throughput ≈ min(cwnd * MSS / RTT,  link_bandwidth)
    rtt_s = rtt / 1000.0
    tp_cubic = np.minimum((cwnd_cubic * mss) / rtt_s, link_bandwidth_mbps)
    tp_bbr   = np.minimum((cwnd_bbr   * mss) / rtt_s, link_bandwidth_mbps)

    df = pd.DataFrame({
        "t_s"        : t_s,
        "t_ms"       : t_ms,
        "rtt_ms"     : rtt,
        "loss"       : loss_events.astype(int),
        "cwnd_cubic" : cwnd_cubic,
        "cwnd_bbr"   : cwnd_bbr,
        "tp_cubic"   : tp_cubic,
        "tp_bbr"     : tp_bbr,
    })
    return df


# ─────────────────────────────────────────────────────────────────
# KPI HELPER
# ─────────────────────────────────────────────────────────────────
def compute_kpis(df: pd.DataFrame):
    dt_s = (df["t_s"].iloc[1] - df["t_s"].iloc[0])
    file_mb = 1024           # 1 GB in MB

    avg_tp_cubic = df["tp_cubic"].mean()
    avg_tp_bbr   = df["tp_bbr"].mean()

    # transfer time in seconds for 1 GB
    file_bits = file_mb * 8 * 1e3   # Mb
    time_cubic = file_bits / avg_tp_cubic if avg_tp_cubic > 0 else float("inf")
    time_bbr   = file_bits / avg_tp_bbr   if avg_tp_bbr   > 0 else float("inf")

    max_bw = df["tp_bbr"].max()
    util_cubic = (avg_tp_cubic / max_bw * 100) if max_bw > 0 else 0
    util_bbr   = (avg_tp_bbr   / max_bw * 100) if max_bw > 0 else 0

    return {
        "avg_tp_cubic": avg_tp_cubic,
        "avg_tp_bbr"  : avg_tp_bbr,
        "time_cubic"  : time_cubic,
        "time_bbr"    : time_bbr,
        "util_cubic"  : util_cubic,
        "util_bbr"    : util_bbr,
        "loss_events" : int(df["loss"].sum()),
    }


# ─────────────────────────────────────────────────────────────────
# SIDEBAR — PARAMETERS
# ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Parámetros de Simulación")
    st.markdown("---")

    st.markdown("**🌧️ Condiciones Atmosféricas**")
    # Slider shows 0-100%, internally 0.0-1.0
    rain_intensity = st.slider(
        "Intensidad de Lluvia (%)",
        min_value=0, max_value=100, value=0, step=5,
        help="Escala la tasa de pérdida de paquetes (0% → 10%) y añade jitter extra"
    ) / 100.0

    st.markdown("**🛰️ Perfil del Enlace LEO**")
    base_rtt = st.slider("RTT Base (ms)", min_value=20, max_value=80, value=30, step=5)
    handover_interval = st.slider("Intervalo de Handover (s)", min_value=10, max_value=30, value=15, step=5)
    link_bw = st.slider("Ancho de Banda del Enlace (Mbps)", min_value=50, max_value=300, value=150, step=25)

    st.markdown("**⏱️ Simulación**")
    sim_duration = st.select_slider(
        "Duración de la Simulación",
        options=[30, 60, 120, 180, 300],
        value=120,
        format_func=lambda x: f"{x} s"
    )

    st.markdown("---")
    st.markdown(
        "<div style='font-size:.78rem;color:#4a7090;text-align:center;'>LEO Starlink · Lima-Surco PoP<br>UNMSM — Lab. de Redes</div>",
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:1.8rem 0 1rem; text-align:center;">
    <div style="color:#00b4ff;font-size:.82rem;letter-spacing:.15em;font-weight:600;text-transform:uppercase;">
        PROYECTO 2 — SIMULADOR DE REDES LEO
    </div>
    <h1 style="font-size:2.4rem;font-weight:700;margin:.3rem 0 0;">
        📊 TCP BBR <span style="color:#4a7090;font-weight:300;">vs</span> TCP Cubic
    </h1>
    <p style="color:#6a90b0;margin-top:.4rem;max-width:620px;margin-left:auto;margin-right:auto;">
        Comparación de protocolos de control de congestión sobre un enlace satelital 
        Starlink <strong>(Lima-Surco PoP)</strong> con eventos de Handover y atenuación pluvial.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ─────────────────────────────────────────────────────────────────
# GENERATE DATASET (cached)
# ─────────────────────────────────────────────────────────────────
with st.spinner("Generando simulación…"):
    df = generate_dataset(
        sim_duration_s=sim_duration,
        rain_intensity=rain_intensity,
        base_rtt_ms=float(base_rtt),
        handover_interval_s=handover_interval,
        link_bandwidth_mbps=float(link_bw),
    )

kpis = compute_kpis(df)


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

kpi(k1, "Throughput BBR",   f"{kpis['avg_tp_bbr']:.1f}",   "Mbps promedio", "#00d4ff")
kpi(k2, "Throughput Cubic", f"{kpis['avg_tp_cubic']:.1f}", "Mbps promedio", "#ff8040")
kpi(k3, "Descarga 1GB · BBR",   f"{kpis['time_bbr']:.0f}",   "segundos",  "#00d4ff")
kpi(k4, "Descarga 1GB · Cubic", f"{kpis['time_cubic']:.0f}", "segundos",  "#ff8040")
kpi(k5, "Utilización BBR",   f"{kpis['util_bbr']:.1f}",   "% del enlace", "#00d4ff")
kpi(k6, "Eventos de Pérdida", str(kpis['loss_events']), f"en {sim_duration}s", "#ff4070")

st.markdown("<br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# CHART 1 — RTT / Latencia
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">📡 Perfil de Latencia (RTT)</div>', unsafe_allow_html=True)

fig_rtt = go.Figure()

fig_rtt.add_trace(go.Scatter(
    x=df["t_s"], y=df["rtt_ms"],
    name="RTT Medido",
    line=dict(color="#00b4ff", width=1.2),
    fill="tozeroy",
    fillcolor="rgba(0,150,255,0.08)",
    hovertemplate="t=%{x:.2f}s<br>RTT=%{y:.1f}ms<extra>RTT</extra>",
))

# Mark handover events
ho_times = np.arange(handover_interval, sim_duration, handover_interval)
for t_ho in ho_times:
    fig_rtt.add_vline(
        x=t_ho, line_width=1, line_dash="dot",
        line_color="rgba(255,100,100,0.4)",
        annotation_text="HO" if t_ho == ho_times[0] else "",
        annotation_font_color="#ff6464",
        annotation_font_size=10,
    )

# Mark loss events
loss_df = df[df["loss"] == 1]
fig_rtt.add_trace(go.Scatter(
    x=loss_df["t_s"], y=loss_df["rtt_ms"],
    mode="markers",
    name="Pérdida de Paquete",
    marker=dict(color="#ff4070", size=6, symbol="x"),
    hovertemplate="t=%{x:.2f}s · Pérdida<extra></extra>",
))

fig_rtt.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)", gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(title="RTT (ms)", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=320,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_rtt, use_container_width=True)

st.markdown("""
<div class="info-box">
    💡 <strong>Handover LEO:</strong> Cada <em>~{interval}s</em>, el terminal Starlink conmuta de un satélite a otro 
    (líneas rojas punteadas). El pico de latencia <strong>≈+100ms</strong> dura ~200ms y es inevitable 
    en órbitas LEO con separación orbital estándar de Starlink v2. El jitter de ±5ms representa 
    la variabilidad atmosférica típica en Lima-Surco.
</div>
""".format(interval=handover_interval), unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# CHART 2 — CWND Comparativa
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">📐 Ventana de Congestión (CWND)</div>', unsafe_allow_html=True)

fig_cwnd = go.Figure()

fig_cwnd.add_trace(go.Scatter(
    x=df["t_s"], y=df["cwnd_bbr"],
    name="TCP BBR",
    line=dict(color="#00d4ff", width=2),
    hovertemplate="t=%{x:.2f}s<br>CWND=%{y:.1f} MSS<extra>BBR</extra>",
))

fig_cwnd.add_trace(go.Scatter(
    x=df["t_s"], y=df["cwnd_cubic"],
    name="TCP Cubic",
    line=dict(color="#ff8040", width=2),
    hovertemplate="t=%{x:.2f}s<br>CWND=%{y:.1f} MSS<extra>Cubic</extra>",
))

for t_ho in ho_times:
    fig_cwnd.add_vline(
        x=t_ho, line_width=1, line_dash="dot",
        line_color="rgba(255,100,100,0.3)",
    )

fig_cwnd.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)", gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.1)"),
    yaxis=dict(title="CWND (MSS)", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=360,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_cwnd, use_container_width=True)


# ─────────────────────────────────────────────────────────────────
# CHART 3 — Throughput comparativo
# ─────────────────────────────────────────────────────────────────
st.markdown('<div class="section-chip">⚡ Throughput Instantáneo</div>', unsafe_allow_html=True)

# Downsample for clarity (every 5th point for dense series)
ds = df.iloc[::2]

fig_tp = make_subplots(specs=[[{"secondary_y": False}]])

fig_tp.add_trace(go.Scatter(
    x=ds["t_s"], y=ds["tp_bbr"],
    name="Throughput BBR",
    line=dict(color="#00d4ff", width=1.5),
    fill="tozeroy",
    fillcolor="rgba(0,180,255,0.06)",
    hovertemplate="t=%{x:.2f}s<br>%{y:.1f} Mbps<extra>BBR</extra>",
))

fig_tp.add_trace(go.Scatter(
    x=ds["t_s"], y=ds["tp_cubic"],
    name="Throughput Cubic",
    line=dict(color="#ff8040", width=1.5),
    hovertemplate="t=%{x:.2f}s<br>%{y:.1f} Mbps<extra>Cubic</extra>",
))

fig_tp.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter", color="#8fafc7"),
    xaxis=dict(title="Tiempo (s)", gridcolor="rgba(255,255,255,0.05)"),
    yaxis=dict(title="Throughput (Mbps)", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(bgcolor="rgba(0,0,0,0.3)", bordercolor="rgba(255,255,255,0.1)", borderwidth=1),
    hovermode="x unified",
    height=300,
    margin=dict(l=0, r=0, t=20, b=0),
)

st.plotly_chart(fig_tp, use_container_width=True)


# ─────────────────────────────────────────────────────────────────
# EXPLICACIÓN TÉCNICA
# ─────────────────────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-chip">🎓 ¿Por qué BBR es Superior en Redes LEO?</div>', unsafe_allow_html=True)

col_a, col_b = st.columns(2, gap="large")

with col_a:
    st.markdown("""
    <div class="warn-box">
        <strong>⚠️ TCP Cubic — Problema en LEO</strong><br><br>
        TCP Cubic fue diseñado asumiendo que la <em>pérdida de paquetes</em> equivale a 
        <em>congestión</em>. En Starlink, los paquetes se pierden por causas físicas 
        (conmutación de satélite, lluvia), <strong>no por congestión</strong>.<br><br>
        Ante cada Handover Spike, Cubic reduce agresivamente su CWND en un 
        <strong>factor β=0.7</strong>, desperdiciando la capacidad del enlace durante 
        decenas de segundos de recuperación (<em>patrón diente de sierra</em> muy marcado).
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown("""
    <div class="info-box">
        <strong>✅ TCP BBR — Resiliencia por Diseño</strong><br><br>
        BBR (Bottleneck Bandwidth and Round-trip propagation time) no usa la pérdida de 
        paquetes como señal de congestión. En cambio, estima directamente el 
        <strong>BDP (Bandwidth-Delay Product)</strong> usando el RTT mínimo observado 
        y el ancho de banda disponible.<br><br>
        Durante un Handover, BBR detecta el pico de RTT pero <em>no colapsa su ventana</em>, 
        manteniendo una utilización del enlace mucho más estable. Esto se traduce en 
        <strong>tiempos de descarga significativamente menores</strong> en redes LEO.
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);
            border-radius:14px;padding:1.5rem;margin-top:1rem;">
    <h3 style="color:#e8f4ff !important;margin:0 0 .8rem;font-size:1rem;">
        📚 Referencias del Modelo de Simulación
    </h3>
    <ul style="color:#6a90b0;margin:0;padding-left:1.4rem;line-height:2.2;font-size:.875rem;">
        <li><strong style="color:#8fafc7;">Perfil RTT Starlink:</strong> 
            Base 30ms · Handover +100ms / 200ms · Jitter Gaussiano σ=5ms</li>
        <li><strong style="color:#8fafc7;">Lima-Surco PoP:</strong> 
            Punto de presencia de Starlink más cercano a la UNMSM</li>
        <li><strong style="color:#8fafc7;">TCP Cubic RFC 8312:</strong> 
            C=0.4, β=0.7, crecimiento cúbico post-pérdida</li>
        <li><strong style="color:#8fafc7;">TCP BBR v1 (Google 2016):</strong> 
            Control basado en BDP=BW×RTT_min, gain=1.25 en probe_bw</li>
        <li><strong style="color:#8fafc7;">Atenuación por Lluvia:</strong> 
            Pérdida escalada 0–10% conforme a intensidad ingresada (modelo simplificado)</li>
    </ul>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
