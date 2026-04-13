# Proyecto 2: Simulador de Protocolos TCP sobre Enlaces LEO

## ¿En qué consiste la simulación?
Consiste en la generación de un dashboard analítico que contrasta el rendimiento de los algoritmos de control de congestión TCP Cubic (estándar reaccionario) y TCP BBR (optimizado basado en modelos) sobre transmisiones LEO. El modelo de red simula las características de un canal Starlink en Lima, incorporando un perfil dinámico de latencia base de 30ms, ruido (jitter) e introduce picos considerables de latencia repetitiva por "handovers" cada 15 segundos limitando o alterando el flujo.

## Parámetros manipulables
- **Intensidad de Lluvia:** El usuario puede manipular un slider o interruptor que afecta el modelo de transporte inyectando una tasa de pérdida de paquetes variable en el entorno, graduable en un de rango de entre el 0 al 10%.

## Interacción del usuario
El operario controla la magnitud de los obstáculos (lluvia) desde el panel lateral y visualiza cómo impacta esto al entorno de simulacion de forma iterativa. El usuario tiene libertad para interactuar con los gráficos resultantes de Plotly a través de operaciones como zoom y desplazamiento para poder observar detalles microscópicos temporales de la gráfica (por ejemplo, el instante exacto de un pico handover).

## Resultados obtenidos
El usuario recaba visualizaciones de data generadas al vuelo:
1. **Gráfico de Ventana de Congestión (CWND):** Muestra de forma paralela y temporal el crecimiento de las ventanas, observando la reducción drástica de TCP Cubic comparada con la retención continua del marco de transferencia en BBR.
2. **Gráfico de Latencia (RTT):** Ubica visual y certeramente la presencia e impacto de los puntos periódicos definidos por el handover (conmutaciones de red).
3. **Métricas Consolidables (KPIs):** Rendimiento a través del throughput promedio (en Mbps), tiempo final para descargar un archivo pesado modelo de 1GB y una noción representativa del aprovechamiento u porcentaje de utilización del enlace en general.
