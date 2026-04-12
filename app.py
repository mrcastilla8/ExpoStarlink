import streamlit as st

st.set_page_config(
    page_title="Simuladores LEO - UNMSM",
    page_icon="🛰️",
    layout="wide",
)

# ── Estilo global ────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Fondo oscuro personalizado */
.stApp { background: linear-gradient(135deg, #0a0f1e 0%, #0d1b3e 60%, #0a2040 100%); }

/* Tarjetas de simuladores */
.sim-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
    transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
    backdrop-filter: blur(8px);
}
.sim-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 20px 40px rgba(0,180,255,0.15);
    border-color: rgba(0,180,255,0.5);
}
.sim-card h2 { color: #e8f4ff; margin-bottom: .5rem; }
.sim-card p  { color: #8fafc7; font-size: .95rem; line-height: 1.6; }
.sim-icon    { font-size: 3.5rem; margin-bottom: 1rem; }
.badge {
    display: inline-block;
    background: linear-gradient(90deg, #0077cc, #00b4ff);
    color: white;
    font-size: .75rem;
    font-weight: 600;
    padding: .25rem .75rem;
    border-radius: 999px;
    margin-bottom: 1rem;
    letter-spacing: .05em;
}
</style>
""", unsafe_allow_html=True)

# ── Encabezado ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 2.5rem 0 1.5rem;">
    <div style="font-size:1rem; color:#00b4ff; letter-spacing:.2em; font-weight:600; text-transform:uppercase;">
        UNMSM · Laboratorio de Telecomunicaciones
    </div>
    <h1 style="color:#e8f4ff; font-size:2.8rem; font-weight:700; margin:.5rem 0;">
        🛰️ Simuladores de Redes LEO
    </h1>
    <p style="color:#6a90b0; font-size:1.1rem; max-width:650px; margin:0 auto;">
        Plataforma interactiva de simulación para comunicaciones satelitales de órbita baja.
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
        <div class="badge">PROYECTOS 2 & 3</div>
        <h2>Simulador TCP</h2>
        <p>
            Comparativa de rendimiento entre <strong>TCP BBR vs Cubic</strong>
            sobre enlaces LEO con Handover satelital.
            Incluye escenarios climáticos de Lima e Iquitos.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.page_link("pages/2_📊_Simulador_TCP.py", label="▶ Abrir Simulador", use_container_width=True)

with c3:
    st.markdown("""
    <div class="sim-card">
        <div class="sim-icon">🌦️</div>
        <div class="badge">PRÓXIMAMENTE</div>
        <h2>Atenuación por Lluvia</h2>
        <p>
            Modelo ITU-R de atenuación atmosférica para distintas regiones
            geográficas del Perú. Visualización de la degradación de señal
            en bandas Ku y Ka.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.button("🔒 En desarrollo", disabled=True, use_container_width=True)

# ── Footer ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""
<div style="text-align:center; color:#3a5070; font-size:.85rem; padding:1rem 0;">
    Desarrollado con ❤️ en Python · Streamlit · P5.js &nbsp;|&nbsp; UNMSM — Facultad de Ingeniería
</div>
""", unsafe_allow_html=True)
