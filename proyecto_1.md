# Proyecto 1: Simulador de Antenas de Fase (Phased Array)

## ¿En qué consiste la simulación?
Es una aplicación web interactiva que ilustra el concepto de "Beamforming" (formación de haces) utilizado por los terminales de Starlink para seguir satélites LEO en diferentes órbitas sin necesidad de partes móviles mecánicas. Modela matemáticamente una matriz lineal de emisores para calcular la interferencia (constructiva y destructiva) de ondas esféricas.

## Parámetros manipulables
- **Frecuencia (f):** Para observar los cambios en la resolución del haz al variar entre bandas de comunicaciones (ej. Ku vs Ka).
- **Número de Elementos (N):** Para demostrar cómo la cantidad de antenas afecta la directividad (haces más estrechos a mayor número de elementos).
- **Espaciado entre Antenas (d):** Permite explorar la aparición de lóbulos secundarios (aliasing espacial).

## Interacción del usuario
El usuario interactúa principalmente moviendo el cursor del mouse sobre el área visual (satélite simulado), lo que provoca que el haz principal de energía de la antena se dirija ("rote" electrónicamente) hacia dicha posición en tiempo real. Adicionalmente, manipula medidores deslizables (sliders) para alterar las propiedades y configuración de la matriz.

## Resultados obtenidos
El usuario obtiene una visualización gráfica 2D (a través de un mapa de calor o líneas de contorno) del campo electromagnético, indicando la intensidad de la señal en diferentes puntos (ej. colores cálidos ilustran máxima energía). Esto demuestra el efecto visual de un Phased Array, permitiendo comprender la lógica subyacente para dirigir ondas en el espacio.
