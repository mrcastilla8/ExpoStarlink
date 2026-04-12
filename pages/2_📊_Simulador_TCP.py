import streamlit as st

st.set_page_config(
    page_title="Simulador TCP · LEO",
    page_icon="📊",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg, #0a0f1e 0%, #0d1b3e 60%, #0a2040 100%); }
h1, h2, h3 { color: #e8f4ff !important; }
p { color: #8fafc7; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="padding:2rem 0 1rem; text-align:center;">
    <div style="color:#00b4ff;font-size:.85rem;letter-spacing:.15em;font-weight:600;text-transform:uppercase;">
        PROYECTOS 2 & 3 — EN DESARROLLO
    </div>
    <h1 style="font-size:2.2rem;font-weight:700;margin:.3rem 0 0;">📊 Simulador TCP sobre LEO</h1>
    <p style="color:#6a90b0;margin-top:.4rem;max-width:600px;margin-left:auto;margin-right:auto;">
        Comparativa de rendimiento <strong>TCP BBR vs Cubic</strong> sobre enlaces satelitales de baja órbita
        con eventos de Handover y atenuación por lluvia para escenarios de Lima e Iquitos.
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
    <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);
                border-radius:14px;padding:1.8rem;">
        <div style="font-size:2rem;margin-bottom:.8rem;">⚙️</div>
        <h3 style="color:#e8f4ff !important;margin:0 0 .6rem;">Proyecto 2 — Modelo TCP Base</h3>
        <ul style="color:#8fafc7;padding-left:1.2rem;line-height:2;">
            <li>Simulación de TCP <strong style="color:#00d4ff;">BBR vs Cubic</strong> en enlace genérico LEO</li>
            <li>Jitter atmosférico modelado como ruido Gaussiano</li>
            <li>Eventos de Handover cada ~15 seg (pico de 140ms RTT)</li>
            <li>Visualización de CWND y RTT en Plotly con zoom interactivo</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);
                border-radius:14px;padding:1.8rem;">
        <div style="font-size:2rem;margin-bottom:.8rem;">🌎</div>
        <h3 style="color:#e8f4ff !important;margin:0 0 .6rem;">Proyecto 3 — Escenarios Perú</h3>
        <ul style="color:#8fafc7;padding-left:1.2rem;line-height:2;">
            <li>Parámetros geográficos: <strong style="color:#00d4ff;">Lima / Surco, Iquitos</strong></li>
            <li>Selector de escenario climático (despejado · lluvia intensa)</li>
            <li>Modelo ITU-R de atenuación por precipitación</li>
            <li>Comparativa de eficiencia y tiempo total de transferencia</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.info("🚧 **Este módulo está en construcción.** El desarrollo comenzará una vez completado el Proyecto 1 (Phased Array). Vuelve pronto.")
