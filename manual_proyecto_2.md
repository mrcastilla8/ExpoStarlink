# Manual de Usuario: Simulador de Protocolos TCP (Proyecto 2)

¡Bienvenido al simulador de protocolos de internet en redes Starlink! Este manual te explicará cómo usar la aplicación y qué significan los gráficos, explicado de forma muy sencilla.

## ¿De qué trata este experimento?
Cuando usas internet para descargar un archivo (como un video o una imagen grande), la red utiliza ciertas "reglas" para enviar esa información empaquetada. A estas reglas las llamamos **protocolos** (como TCP Cubic y TCP BBR).
En el internet por satélite de Starlink, los satélites se mueven tan rápido que tu antena física tiene que cambiar de un satélite a otro cada cierto tiempo (a esto se le llama "Handover"). Esto causa pequeñitas pausas y demoras en tu conexión.

Este laboratorio visual compara cómo **dos protocolos diferentes** se comportan frente a las lluvias y esos cambios de satélites rápidos en Perú. 

## ¿Cómo interactuar con la aplicación?

### Panel Lateral de Controles
A la izquierda, encontrarás las opciones que controlan el entorno:
- **Intensidad de Lluvia:** Puedes ajustarlo desde el 0% al 10%. En la vida real, una tormenta fuerte puede hacer que algunos pedacitos de tus archivos "se pierdan en el camino" (pérdida de paquetes) y deban ser enviados de nuevo. Usa esta barra para ver qué sucede en la tormenta.
- **RTT Base (ms):** Representa el tiempo mínimo de viaje de la señal o latencia. Un RTT mayor simula que te estás comunicando con un servidor muy lejano.
- **Intervalo de Handover (s):** Controla la frecuencia con la que la antena cambia de un satélite a otro. Al reducirlo, verás en el gráfico latencias más repetitivas debido a que la red cambia de satélite más rápido.
- **Ancho de Banda del Enlace (Mbps):** Es la capacidad principal de tu conexión (el tamaño de la "tubería" de internet). Puedes variarlo para ver cómo los protocolos se comportan tratando de maximizar ese ancho disponible.

### Gráficos Principales
Al centro verás unos gráficos coloridos e interactivos:
1. **Gráfico de Ventana de Congestión (CWND):** Piensa en la "ventana" como *la cantidad de cajas de datos que el servidor manda al mismo tiempo*. Si hay errores o lluvia, el protocolo clásico (TCP Cubic) colapsa asustado y empieza de nuevo enviando lento. Pero el nuevo protocolo (TCP BBR) es más inteligente.
2. **Gráfico de Latencia:** Muestra los "saltos" en el tiempo (milisegundos) que tarda la información en llegar a Lima. Verás "picos" repetidos; esos representan el momento exacto en el que cambias de un satélite al otro.

### ¡Usa el Zoom!
Puedes interactuar con los gráficos usando tu ratón:
- Dibuja un rectángulo en los gráficos para hacer **Zoom** en los momentos exactos donde ocurren los picos de latencia. Si quieres ver de cerca el caos que causa cambiar de satélite, acércate.

## Lo que debes observar a conclusiones
1. Aumenta la intensidad de la lluvia y observa ambos gráficos. 
2. Te darás cuenta de que **TCP Cubic** se tropieza mucho y tarda mucho más tiempo en descargar archivos, mientras que **TCP BBR** (la línea más estable) mantiene la velocidad, ignorando las fallas temporales.
3. Al fondo hay unas tarjetas con KPIs (Indicadores): Fíjate cómo la velocidad promedio y el porcentaje de uso mejoran notablemente usando BBR.
