# Proyecto 3: Simulador Académico Avanzado TCP (Starlink Perú)

## ¿En qué consiste la simulación?
Se trata de un laboratorio interactivo ideado propiamente de manera académica y de divulgación para el curso de Redes de la UNMSM. Demuestra con precisión minuciosa cómo las características dinámicas y físicas de la mega-constelación LEO y los parámetros naturales operacionales afectan a los protocolos de transporte clásico de información (TCP Cubic y BBR). Modela un terminal de tierra hasta el satélite LEO (PoP), infundiendo ciclos realzados de handover con latencias picos asimétricas marcadas, sumado a fluctuaciones ambientales y la emulación de conmutaciones entre satélites Gen 1.5 a Gen 2.

## Parámetros manipulables
- **Selector de Escenario:** Contiene combinaciones precargadas como "Cielo Despejado", "Lluvia Intensa (Iquitos)" e "Interferencia 5G (Zona metropolitana)".
- **Slider de Pérdida de Paquetes:** Graduación porcentual y sutil de pérdida (del 0% al 5%).
- **Toggle de Protocolo y Hardware:** El usuario puede seleccionar qué iteración de hardware satelital desea usar (lo que impacta la severidad de handover) y aislar o unificar protocolos en pantalla.

## Interacción del usuario
El usuario opera principalmente la barra lateral y de controles, seleccionando dinámicamente escenarios ambientales estresantes o parámetros subyacentes, presenciando una renderización interactiva en tiempo real sobre los datos generados de la simulación. En el entorno general, puede acceder a fórmulas matemáticas presentadas limpiamente (mediante expresiones en LaTeX) que explican el contexto matemático detrás del ambiente configurado y explorar a profundidad los gráficos temporales utilizando punteros y el scroll.

## Resultados obtenidos
Al interactuar y variar el panel, el entorno simula y devuelve en formato métrico interactivo:
- **Gráficas Detalladas de Tiempo Real:** Rastreo progresivo del Throughput, RTT, iteraciones de handover y ventanas de congestión generadas de acuerdo al tipo de protocolo de retención de congestión configurado.
- **Rendimiento Efectivo del Protocolo:** Tasas estadísticas sobre las conmutaciones y el ahorro tangible de "Retransmisiones" redundantes propiciadas por las microinterrupciones o ruido de capa física.
- **Divulgación Analítica:** Aparte de variables cuantitativas, se expone de forma directa al usuario una sección de "Conclusiones Técnicas" reactiva y contextual que cambia según los resultados, sintetizando textualmente el porqué de fenómenos detectados en la gráfica (por ejemplo, cómo rinde el sistema para transferir de manera efectiva pese a las interferencias introducidas artificialmente en el laboratorio).
