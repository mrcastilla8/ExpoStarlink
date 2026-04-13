# Guía de Estilo de UI - Simuladores LEO (Starlink Perú)

Este documento define la **Guía de Estilo** para las interfaces de usuario (UI) del sistema de simuladores, asegurando una estética moderna, premium y consistente. Esta especificación está diseñada para ser interpretada tanto por desarrolladores humanos como por sistemas de generación visual y **Stitch AI** durante la creación del *Design System*.

---

## 1. Tema Principal y Concepto Atractivo
El sistema se centra en la simulación de constelaciones satelitales (Starlink, órbitas LEO) y protocolos de red. Por ello, el diseño adoptará un concepto **"Space Tech"**:
- **Estilo:** Moderno, Analítico, "Glassmorphism" (Efecto cristal) sutil, de alto contraste.
- **Modo Preferido:** Dark Mode (Modo Oscuro) por defecto, para destacar los gráficos de datos luminosos sobre fondos oscuros.

---

## 2. Paleta de Colores (Color Palette)

El esquema de colores utiliza tonos oscuros profundos para el fondo y colores vibrantes o neón para los indicadores y gráficos de datos.

### Fondos y Superficies (Background & Surfaces)
- **Fondo Principal (App Background):** `#0B0F19` (Azul Noche Profundo / Void Blue)
- **Fondo de Componentes/Tarjetas (Surface Colors):** `#151B2B` (Azul Acero Oscuro)
- **Bordes y Divisores (Borders):** `#2A344A` (Gris Pizarra) con 30% de opacidad.

### Colores Primarios y Acentos (Primary & Accents)
- **Color Primario (Action & Brand):** `#00D2FF` (Cyan Eléctrico) — Utilizado para botones primarios, enlaces y líneas de gráficos clave.
- **Acento Secundario (Secondary Accent):** `#3B82F6` (Azul Real) — Usado para estados hover y degradados secundarios.
- **Acento Terciario (Highlights):** `#8B5CF6` (Morado Vívido) — Para resaltar indicadores de "Beamforming" o eventos anómalos.

### Estados y Semántica (Semantic Colors)
- **Éxito (Success/Conexión):** `#10B981` (Verde Esmeralda)
- **Advertencia (Warning/Jitter alto):** `#F59E0B` (Ámbar)
- **Error/Pérdida (Error/Packet Loss):** `#EF4444` (Rojo Carmesí)

---

## 3. Tipografía (Typography)

Para mantener la legibilidad de grandes volúmenes de datos y un aspecto "Tech", se utilizarán las siguientes familias de fuentes:

- **Fuente Principal (Sans-serif):** `Inter` o `Outfit`
  - *Uso:* Empleada en encabezados, botones, párrafos y el menú de navegación.
  - *Estilo:* Limpio, altamente legible en pantallas digitales.
- **Fuente de Datos/Código (Monospace):** `JetBrains Mono` o `Fira Code`
  - *Uso:* Exclusivamente para tablas de datos, etiquetas de ejes en los gráficos (Plotly), métricas exactas (logs de latencia, CWND, rendimientos) y consolas.
  - *Estilo:* Clara distinción de los números para una lectura analítica precisa.

### Escala de Texto (Text Contrast)
- **Texto Principal (Body Text):** `#E2E8F0` (Gris Claro) — Alto contraste sin ser un blanco puro `#FFFFFF` que canse la vista.
- **Texto Secundario (Muted Text):** `#94A3B8` (Gris Medio) — Para etiquetas sutiles, leyendas de gráficas y ayudas.

---

## 4. Estructura y Disposición (Layout Rules)

La disposición de los elementos debe facilitar el análisis de datos sin saturar al usuario, permitiendo a la vez configurar variables en tiempo real.

### Barra Lateral (Sidebar / Control Panel)
- **Propósito:** Alojar de forma exclusiva todos los controles interactivos que modifiquen el estado de la simulación (Sliders, Selectores, Toggles, Botones de acción).
- **Estilo:** Fondo semi-transparente integrado con la ventana principal. Se deben agrupar lógicamente bajo títulos en mayúsculas como `PARÁMETROS AMBIENTALES` o `OPCIONES DE ALGORITMO`.

### Área Principal (Main Dashboard)
- **Sección de Cabecera (Header):** Título descriptivo (ej. "Simulador TCP BBR vs Cubic") acompañado de una breve descripción analítica.
- **Métricas Clave (KPI Cards - Top):** Disposición en cuadrícula (grid) horizontal superior. Tarjetas redondeadas que muestren resúmenes instantáneos (ej. "Rendimiento Promedio", "Max Latencia").
- **Área Gráfica (Charts / Data Visualization):** El centro del layout pertenece a los gráficos interactivos (`Plotly`). Deben aprovechar todo el ancho disponible (`use_container_width=True`) para presentar ejes Y dobles y series de tiempo complejas.

---

## 5. Diseño de Componentes e Interacción (Shape & Appearance)

### Formas (Shapes)
- **Esquinas Redondeadas (Border Radius):** Para dar una sensación "Premium", no utilizaremos cajas completamente cuadradas. 
  - Tarjetas y Contenedores: `12px` de radio (Medium).
  - Botones y Controles pequeños: `8px` de radio o estilo píldora para acciones prominentes.

### Micro-Interacciones (Micro-animations)
Todos los componentes interactivos deben sentirse dinámicos y "vivos":
- **Hover en Botones:** Ligero cambio de opacidad o elevación visual (sombra paralela luminosa del color de acento) y en cursiva sutil.
- **Gráficos (Plotly):** Interacciones rápidas al pasar el cursor (Tooltip unificado que muestre t, CWND y RTT juntos). Puntos o marcadores resaltados de los handovers en el satélite.

---

## Instrucciones para Stitch AI (Design System Metadata)
Para la integración directa en **Stitch MCP**, los atributos fundamentales de este Design System serían los siguientes:

```json
{
  "theme": "dark",
  "colors": {
    "primary": "#00D2FF",
    "background": "#0B0F19",
    "surface": "#151B2B",
    "text_main": "#E2E8F0",
    "text_muted": "#94A3B8"
  },
  "typography": {
    "font_primary": "Inter",
    "font_secondary": "Outfit",
    "font_mono": "JetBrains Mono"
  },
  "shapes": {
    "corner_radius": "12px"
  },
  "aesthetic_cues": [
    "Tech", "Space", "Analytics", "Glassmorphism"
  ]
}
```

> **Nota para la Implementación (Frontend):** Las gráficas deberán adoptar la plantilla `"plotly_dark"`, sobreescribiendo el color del fondo de la gráfica al color de nuestra "Surface" (`#151B2B`) y apagando las cuadrículas secundarias para que el trazado de líneas brille.
