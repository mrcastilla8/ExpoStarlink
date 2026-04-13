import streamlit as st

st.set_page_config(
    page_title="Simuladores LEO - UNMSM",
    page_icon="🛰️",
    layout="wide",
)

# ── Estilo global ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #E2E8F0;
}

/* ── Fondo principal Void Blue ──────────────────────────────────────────── */
.stApp {
    background: #0B0F19;
}

/* ── Sidebar con glassmorphism ──────────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: rgba(21, 27, 43, 0.92) !important;
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
    border-right: 1px solid rgba(42, 52, 74, 0.6) !important;
}

/* ── Tarjetas de navegación ─────────────────────────────────────────────── */
.sim-card {
    background: rgba(21, 27, 43, 0.7);
    border: 1px solid rgba(42, 52, 74, 0.5);
    border-radius: 12px;
    padding: 2rem 1.8rem;
    text-align: center;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
    /* Tonal shift sutil top-to-bottom */
    background-image: linear-gradient(180deg, rgba(255,255,255,0.02) 0%, rgba(0,0,0,0.04) 100%);
}
.sim-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 0 0 1px rgba(0,210,255,0.35), 0 20px 48px rgba(0,210,255,0.12);
    border-color: rgba(0, 210, 255, 0.4);
}
.sim-card h2  { color: #E2E8F0 !important; margin-bottom: .5rem; font-size: 1.3rem; font-weight: 700; }
.sim-card p   { color: #94A3B8; font-size: .93rem; line-height: 1.65; }
.sim-icon     { font-size: 3rem; margin-bottom: 1rem; }

/* ── Badge de proyecto ──────────────────────────────────────────────────── */
.badge {
    display: inline-block;
    background: linear-gradient(135deg, #00D2FF, #3B82F6);
    color: #001f28;
    font-size: .7rem;
    font-weight: 700;
    padding: .22rem .75rem;
    border-radius: 999px;
    margin-bottom: 1rem;
    letter-spacing: .08em;
    font-family: 'Inter', sans-serif;
}

/* ── Métricas (KPI cards) ───────────────────────────────────────────────── */
.metric-box {
    background: rgba(21, 27, 43, 0.7);
    border: 1px solid rgba(42, 52, 74, 0.5);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
    backdrop-filter: blur(8px);
    transition: box-shadow .2s ease;
}
.metric-box:hover {
    box-shadow: 0 0 0 1px rgba(0,210,255,0.2), 0 8px 20px rgba(0,210,255,0.08);
}
.metric-box .label { color: #94A3B8; font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; font-family: 'Inter', sans-serif; }
.metric-box .value { color: #00D2FF; font-size: 1.6rem; font-weight: 700; margin-top: .2rem; font-family: 'JetBrains Mono', monospace; }
.metric-box .unit  { color: #3a6080; font-size: .78rem; font-family: 'JetBrains Mono', monospace; }

/* ── Divider / separador ────────────────────────────────────────────────── */
hr { border-color: rgba(42, 52, 74, 0.5) !important; }

/* ── Tipografía global ──────────────────────────────────────────────────── */
h1, h2, h3 { color: #E2E8F0 !important; }
p { color: #94A3B8; }

/* ── Botones Streamlit → cyan pill ─────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #00D2FF, #3B82F6) !important;
    color: #001f28 !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    letter-spacing: .03em;
    transition: all .2s ease-in-out;
}
.stButton > button:hover {
    box-shadow: 0 0 18px rgba(0,210,255,0.45) !important;
    transform: translateY(-2px);
}

/* ── Sliders → acento cyan ──────────────────────────────────────────────── */
.stSlider [data-baseweb="slider"] [data-testid="stSliderThumb"] {
    background: #00D2FF !important;
    box-shadow: 0 0 10px rgba(0,210,255,0.5) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Encabezado ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 2.5rem 0 1.5rem;">
    <div style="font-size:.78rem; color:#00D2FF; letter-spacing:.22em; font-weight:700;
                text-transform:uppercase; font-family:'JetBrains Mono',monospace;
                margin-bottom:.6rem;">
        UNMSM · Laboratorio de Telecomunicaciones
    </div>
    <h1 style="color:#E2E8F0; font-size:2.6rem; font-weight:700; margin:.5rem 0;
               letter-spacing:-.02em;">
        🛰️ Simuladores de Redes LEO
    </h1>
    <p style="color:#94A3B8; font-size:1.05rem; max-width:620px; margin:.6rem auto 0;
              line-height:1.7;">
        Plataforma interactiva de simulación para comunicaciones satelitales Starlink de órbita baja.
        Selecciona un laboratorio para comenzar.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ── Tarjetas de navegación ───────────────────────────────────────────────────
c1, c2, c3 = st.columns(3, gap="large")

with c1:
    st.markdown("""
    <div class="sim-card">
        <div class="sim-icon">📡</div>
        <div class="badge">PROYECTO 1</div>
        <h2>Phased Array</h2>
        <p>
            Simulador visual de <strong>Beamforming</strong> electrónico.
            Controla frecuencia, número de antenas y espaciado para ver
            cómo Starlink apunta su haz sin partes móviles.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/1_📡_Phased_Array.py", label="▶ Abrir Simulador", use_container_width=True)

with c2:
    st.markdown("""
    <div class="sim-card">
        <div class="sim-icon">📊</div>
        <div class="badge">PROYECTO 2</div>
        <h2>Simulador TCP</h2>
        <p>
            Comparativa de rendimiento entre <strong>TCP BBR vs Cubic</strong>
            sobre un enlace genérico satelital con Handover y atenuación pluvial.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/2_📊_Simulador_TCP.py", label="▶ Abrir Simulador", use_container_width=True)

with c3:
    st.markdown("""
    <div class="sim-card">
        <div class="sim-icon">🌧️</div>
        <div class="badge">PROYECTO 3</div>
        <h2>Starlink Perú</h2>
        <p>
            Diseño exhaustivo de <strong>TCP Cubic vs BBR</strong> para el enlace
            San Juan de Miraflores. Incluye modelos por escenario, Gen de equipo y fórmulas.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/3_🇵🇪_Simulador_Starlink.py", label="▶ Abrir Simulador", use_container_width=True)

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div style="text-align:center; font-size:.75rem; padding:1rem 0;
            font-family:'JetBrains Mono',monospace; letter-spacing:.04em;">
    <span style="color:rgba(42,52,74,0.8);">──────────────────────</span>
    &nbsp;
    <span style="color:#2A344A;">Desarrollado en</span>
    <span style="color:#00D2FF;"> Python</span>
    <span style="color:#2A344A;"> · Streamlit · P5.js &nbsp;|&nbsp; UNMSM — Facultad de Ingeniería</span>
    &nbsp;
    <span style="color:rgba(42,52,74,0.8);">──────────────────────</span>
</div>
""", unsafe_allow_html=True)
