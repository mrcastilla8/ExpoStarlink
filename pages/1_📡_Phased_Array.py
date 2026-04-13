import streamlit as st
import pathlib

st.set_page_config(
    page_title="Phased Array · Simulador LEO",
    page_icon="📡",
    layout="wide",
)

# ── CSS adicional ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=JetBrains+Mono:wght@400;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #E2E8F0;
}
.stApp { background: #0B0F19; }

section[data-testid="stSidebar"] {
    background: rgba(21, 27, 43, 0.92) !important;
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
    border-right: 1px solid rgba(42, 52, 74, 0.6) !important;
}

.metric-box {
    background: rgba(21, 27, 43, 0.7);
    border: 1px solid rgba(42, 52, 74, 0.5);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
    backdrop-filter: blur(8px);
    transition: box-shadow .2s ease, border-color .2s ease;
}
.metric-box:hover {
    box-shadow: 0 0 0 1px rgba(0,210,255,0.25), 0 10px 24px rgba(0,210,255,0.1);
    border-color: rgba(0, 210, 255, 0.3);
}
.metric-box .label { color: #94A3B8; font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; }
.metric-box .value { color: #00D2FF; font-size: 1.65rem; font-weight: 700; margin-top: .2rem; font-family: 'JetBrains Mono', monospace; }
.metric-box .unit  { color: #3a6080; font-size: .78rem; font-family: 'JetBrains Mono', monospace; }

h1, h2, h3 { color: #E2E8F0 !important; }
p { color: #94A3B8; }

hr { border-color: rgba(42, 52, 74, 0.5) !important; }

.stButton > button {
    background: linear-gradient(135deg, #00D2FF, #3B82F6) !important;
    color: #001f28 !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    transition: all .2s ease-in-out;
}
.stButton > button:hover {
    box-shadow: 0 0 18px rgba(0,210,255,0.45) !important;
    transform: translateY(-2px);
}
</style>
""", unsafe_allow_html=True)


# ── Encabezado ────────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding:1.5rem 0 .5rem;">
    <div style="color:#00b4ff;font-size:.85rem;letter-spacing:.15em;font-weight:600;text-transform:uppercase;">
        PROYECTO 1 — LABORATORIO INTERACTIVO
    </div>
    <h1 style="font-size:2.2rem;font-weight:700;margin:.3rem 0 0;">
        📡 Simulador de Phased Array
    </h1>
    <p style="color:#6a90b0;margin-top:.4rem;">
        Beamforming electrónico para seguimiento de satélites LEO (Starlink).
        Mueve el <strong style="color:#00d4ff">cursor</strong> sobre el canvas para apuntar el haz.
    </p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar: Controles ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1.2rem 0 .8rem;">
        <div style="font-size:2rem;">📡</div>
        <div style="color:#00b4ff;font-weight:700;font-size:1.1rem;">Panel de Control</div>
        <div style="color:#3a6080;font-size:.78rem;margin-top:.3rem;">Phased Array Simulator</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("**Configuración del Array**")

    N = st.slider(
        "Número de Antenas (N)",
        min_value=2, max_value=32, value=8, step=1,
        help="A mayor N, el haz principal es más estrecho (mayor directividad)."
    )
    f = st.slider(
        "Frecuencia (GHz)",
        min_value=10.0, max_value=40.0, value=12.5, step=0.5,
        help="Ku-band: 10–18 GHz · Ka-band: 26.5–40 GHz. Afecta la longitud de onda λ."
    )
    d = st.slider(
        "Espaciado entre antenas (d / λ)",
        min_value=0.25, max_value=1.5, value=0.5, step=0.05,
        help="d > λ/2 introduce lóbulos secundarios (aliasing espacial). El óptimo es d = λ/2."
    )

    st.divider()
    st.markdown("**Resolución del render**")
    canvas_h = st.select_slider(
        "Altura del canvas (px)",
        options=[360, 480, 540, 600],
        value=480,
    )

    st.divider()
    st.markdown("""
    <div style="background:rgba(0,180,255,0.06);border-left:3px solid #00b4ff;
                border-radius:4px;padding:.8rem 1rem;font-size:.78rem;color:#6a9bbf;">
        <strong style="color:#00d4ff;">💡 Observa:</strong><br>
        • A <strong>más antenas</strong> → haz más estrecho<br>
        • <strong>d &gt; 0.5λ</strong> → lóbulos secundarios<br>
        • Bandas <strong>Ka</strong> → mayor resolución espacial
    </div>
    """, unsafe_allow_html=True)

# ── Métricas teóricas ─────────────────────────────────────────────────────────
import numpy as np
lambda_m   = 3e8 / (f * 1e9)       # longitud de onda en metros
d_m        = d * lambda_m           # espaciado real en metros
bw_deg     = np.degrees(0.886 * lambda_m / (N * d_m))  # ancho haz -3dB aprox.
directiv   = round(10 * np.log10(N), 1)                 # directividad aprox. dBi

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""<div class="metric-box">
        <div class="label">Longitud de onda λ</div>
        <div class="value">{lambda_m*100:.1f}</div>
        <div class="unit">cm</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""<div class="metric-box">
        <div class="label">Espaciado d</div>
        <div class="value">{d_m*100:.2f}</div>
        <div class="unit">cm</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""<div class="metric-box">
        <div class="label">Ancho de haz (-3dB)</div>
        <div class="value">{bw_deg:.1f}</div>
        <div class="unit">grados</div>
    </div>""", unsafe_allow_html=True)
with col4:
    st.markdown(f"""<div class="metric-box">
        <div class="label">Directividad aprox.</div>
        <div class="value">{directiv}</div>
        <div class="unit">dBi</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Canvas interactivo (P5.js) ────────────────────────────────────────────────
CANVAS_W = 900
CANVAS_H = canvas_h

html_template_path = pathlib.Path(__file__).parent.parent / "assets" / "phased_array.html"
html_template = html_template_path.read_text(encoding="utf-8")

# Inyectar parámetros de Python → JavaScript
html_rendered = (
    html_template
    .replace("__N__", str(N))
    .replace("__F__", str(round(f, 2)))
    .replace("__D__", str(round(d, 2)))
    .replace("__W__", str(CANVAS_W))
    .replace("__H__", str(CANVAS_H))
)

st.components.v1.html(html_rendered, height=CANVAS_H + 35, scrolling=False)

# ── Teoría de referencia ──────────────────────────────────────────────────────
with st.expander("📐 Fundamento matemático del Beamforming"):
    st.markdown(r"""
    Cada emisor $n$ del array lineal genera una **onda esférica**:

    $$E_n = A \cdot \sin\!\left(\omega t - k r_n + \phi_n\right)$$

    Donde:
    - $A$ = amplitud · $r_n$ = distancia desde antena $n$ hasta el punto de observación
    - $k = \tfrac{2\pi}{\lambda}$ = número de onda · $\phi_n$ = desfase electrónico asignado a la antena $n$

    El campo total en cualquier punto del espacio es la **suma de todas las contribuciones**:

    $$E_{\text{total}}(x, y) = \sum_{n=0}^{N-1} E_n$$

    Para que la interferencia sea **constructiva** en la dirección del satélite $(\theta_s)$, se calcula el desfase óptimo:

    $$\phi_n = k \cdot n \cdot d \cdot \sin(\theta_s)$$

    El simulador calcula este desfase en tiempo real para cada posición del cursor, recreando el comportamiento física de un **terminal Starlink**.
    """)
