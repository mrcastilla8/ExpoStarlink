# Propuesta Arquitectónica: Sistema Integrado de Simuladores LEO - UNMSM

Este documento detalla la arquitectura, frameworks y herramientas necesarias para crear un sistema unificado que contenga los 3 proyectos mencionados: el Simulador de Antenas de Fase (Phased Array) y los Simuladores de Protocolos TCP (BBR vs Cubic) sobre enlaces LEO.

## 1. Visión General del Sistema
Dado que los proyectos 2 y 3 requieren específicamente **Python** y **Streamlit** para visualización de datos y simulación numérica, y que el proyecto 1 sugiere la posibilidad de integrarse en Streamlit, la mejor decisión arquitectónica es unificar los tres proyectos utilizando una **Aplicación Web Multi-Página de Streamlit** como plataforma base.

Esto permitirá tener un menú principal o "Dashboard" desde donde los estudiantes o usuarios puedan acceder fácilmente a cada laboratorio dinámico.

## 2. Framework Principal: Streamlit (Python 3.10+)
**Streamlit** es un framework open-source en Python ideal para interfaces de Machine Learning, Ciencia de Datos y Sistemas de Simulación Académicos (como en la UNMSM).
- **Por qué usarlo:** Permite crear la interfaz (sliders, selectores de escenarios, botones) y renderizar gráficas interactivas directamente sin requerir configurar backend/frontend separados ni escribir código pesado en HTML/CSS/JS (salvo cuando sea estrictamente necesario).
- **Estructura Multi-página Sugerida:**
  ```text
  /simulador_starlink
  ├── app.py                  <-- Página Principal (Home/Dashboard central)
  ├── pages/
  │   ├── 1_📡_Phased_Array.py   <-- Proyecto 1 (Beamforming & Emisores LEO)
  │   ├── 2_📊_Simulador_TCP.py  <-- Proyectos 2 y 3 unificados (BBR vs Cubic)
  ├── requirements.txt        <-- Dependencias (Ej: NumPy, Plotly, Streamlit)
  ```

## 3. Stack Tecnológico y Librerías (Herramientas)

Para que el desarrollo fluya, integraremos estas herramientas específicas:

### A. Capa Web y Control de UI (Frontend Python)
- **Streamlit (`streamlit`):** Responsable de recibir las configuraciones en la barra lateral (Ej. porcentaje de lluvia, frecuencia, toggle de protocolos) y re-ejecutar las gráficas.
- **Streamlit Components (`streamlit.components.v1`):** Permite renderizar iframes o fragmentos en código HTML/JS puro directamente dentro del entorno Python. Fundamental para el simulador de óptica física.

### B. Capa de Cálculos y Computación Numérica (Backend)
- **NumPy (`numpy`):** Motor principal para cálculos matemáticos veloces.
  - *Proyecto 1:* Determinar distancias, resolver la ecuación de onda esférica usando senos e interpolación de matrices 2D.
  - *Proyectos 2 y 3:* Modelar el ruido Gaussiano (Jitter atmosférico), arrays de latencias y algoritmos de control de congestión discretizados en milisegundos.
- **Pandas (`pandas`):** Colecciona las matrices de estado para el monitoreo paso a paso. Facilita estructurar las series de tiempo (Ej: t=1s cwnd=100 || t=2s cwnd=200).

### C. Capa Gráfica Interactiva
- **Plotly (`plotly.graph_objects`):** Framework gráfico por excelencia para métricas temporales de red. 
  - *Proyectos 2/3:* Permite renderizar cientos de miles de puntos de datos de RTT (Round Trip Time) y CWND (Congestion Window) y, lo más importante, brinda al usuario capacidades nativas de "zoom-in" y visualización de tooltip de datos al pasar el mouse por encima de un "micro-corte de Handover" (~100ms).
- **P5.js (JavaScript):**
  - *Proyecto 1:* Tratar de mapear interferencia de ondas en vivo moviendo el mouse vía Python/Plotly va a tener latencia. En su lugar, el simulador visual se escribirá en script `P5.js` en una hoja HTML aislada, la cual embeberemos en Streamlit. P5 asegura 60FPS fluidos en la representación del calor de la señal o la rotación electrónica.

## 4. Diseño del Flujo de Eventos

### Proyecto 1: Emulador Óptico-Eléctrico (P5 + Streamlit)
1. Streamlit renderiza la página y pinta sliders que capturan `(frecuencia, N, espacio)`.
2. Estas variables se insertan in-line sobre un template String HTML de `p5.js`.
3. P5 dibuja el Canvas 2D interactivo, que responde al mouse calculando los desfases de fase $\phi_n$ al vuelo.

### Proyectos 2 y 3: Simulación LEO y TPC
A nivel lógico los requerimientos 2 y 3 son el mismo sistema. El Proyecto 3 detalla condiciones específicas geográficas de Lima/Surco. Se integran así:
1. Una función Python procesa un bucle temporal donde cada $X$ milisegundos corre la lógica de evolución del TCP Cubic *vs* BBR de manera silmultánea.
2. Cada bloque de $15$ segundos suma artificialmente picos de $~140ms$ seguidos de un ajuste a $~75ms$ (rutura y conmutación al siguiente satélite).
3. Se recolecta la eficiencia, tiempo total de transferencia y se despliega con `st.plotly_chart` usando dos ejes Y (Tiempo base vs RTT base ms).
4. El "Selector de Escenarios" propuesto en el P3 (Lima despejado, Lluvia Intensa Iquitos) inyecta distintos parámetros de atenuación predefinidos a la tasa de pérdida de paquetes.

## 5. Estrategia de Despliegue en Web (Deployment)

Dado que la aplicación utilizará Streamlit, existen opciones altamente optimizadas para desplegar el proyecto en la web y hacerlo accesible para cualquier usuario (por ejemplo, los estudiantes de la universidad):

- **Streamlit Community Cloud (Opción Recomendada):** Es la plataforma nativa y gratuita. Permite desplegar la aplicación instantáneamente con solo conectar el repositorio de GitHub. 
  - *Ventajas:* Despliegue automático (CI/CD nativo) cada vez que se hace un `git push`. Cero costo adicional y mantenimiento simplificado. Ideal para proyectos académicos.
- **PaaS (Render / Railway / Heroku):** Plataformas como Servicios muy económicas y de fácil configuración que leen automáticamente el archivo `requirements.txt`.
- **Docker + VPS (AWS EC2 / DigitalOcean):** Si a futuro las simulaciones requieren un cómputo más intensivo o se maneja mayor concurrencia, el sistema se puede "dockerizar" en un contenedor y desplegar en una máquina virtual propia.

## 6. Próximos Pasos (Hoja de Ruta)
Si el stack con **Streamlit, NumPy, Plotly y P5.js**, al igual que la estrategia de despliegue, son aprobados:
1. Inicializar el repositorio Git con el archivo `app.py` base de Streamlit y el menú lateral.
2. Desarrollar la lógica del modelo de propagación TCP y graficado en Plotly (`pages/2_📊_Simulador_TCP.py`).
3. Crear el componente canvas de P5 interactivo para el simulador físico (`pages/1_📡_Phased_Array.py`).
4. Configurar el hosting (ej., Streamlit Community Cloud) integrándolo a Git para asegurar el despliegue web automático de todas las actualizaciones.
