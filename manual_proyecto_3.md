# Manual de Usuario: Simulador Avanzado TCP LEO (Proyecto 3)

¡Bienvenido al laboratorio avanzado de protocolos de transmisión de datos a gran escala! Esta herramienta es similar al segundo experimento, pero contiene características más complejas enfocadas en diversos escenarios del  Perú. Esta es tu guía para entender fácilmente cada control.

## ¿Qué vas a descubrir aquí?
Nuestras computadoras envían datos en "paquetes". Al enviarlos por internet satelital (hacia un satélite en el espacio bajo, o LEO), hay interrupciones normales porque la antena física en tierra (ubicada en Lima, por ejemplo) tiene que buscar de forma constante un nuevo satélite que está pasando rápido.
El objetivo aquí es ver **cómo configurar de la mejor forma** el envío para que tu conexión no se ponga lenta de la nada de una manera súper visual y en tiempo real. 

## ¿Cómo configurar el simulador?

### El Panel Principal (Controles en la barra):
Aquí eres el "director de orquesta" y puedes modificar el mundo:
- **Selector de Escenario:** ¿Quieres probar la red bajo techo en *"Cielo Despejado (Lima)"*? ¿O prefieres retarla con una tormenta tropical en *"Lluvia Intensa (Iquitos)"* o incluso poner ruidos de los celulares cerca seleccionando *"Interferencia 5G (Zonas Urbanas)"*? Cada escenario introduce obstáculos diferentes para la conexión.
- **Pérdida de Paquetes (0% a 5%):** Tú decides qué tan grave es la interferencia, de forma manual.
- **Configuración de Hardware:** Te permite cambiar si los satélites usados son los genéricos antiguos (Gen 1.5) o la versión moderna superior (Gen 2). ¡Averigua si el hardware nuevo realmente soluciona las caídas!
- **Protocolos para enfrentar la tormenta:** Escoge probar en la opción (TCP CUBIC) o la mejorada empleada por Google (TCP BBR), o ambas juntas para ver un modo versus (frente a frente).

## Explorando los Gráficos Interactivos
En tu pantalla tienes unos visualizadores coloridos:
- **El gráfico arriba:** Te muestra en tiempo real cuánta información tu computadora es capaz de empujar bajo compresión simultáneamente ("Ventana de congestión"). Si hay picos o la línea cae hasta el piso, ¡algo bloqueó tu envío!
- **El gráfico abajo:** Son las latencias (demoras). Notarás unas señales visuales enormes marcadas en la pantalla; estos resaltan el momento estresante de cambio de satélite en órbita (*handover*).

## ¿Cuál es la lección principal en resumen?
Observa que, si configuras un terreno lluvioso difícil, la línea llamada **TCP BBR no entra en pánico** y sigue operando sin bajar su flujo de velocidad. Por otro lado, la tecnología *TCP Cubic* pensará confusamente que la antena está congestionada tras cada salto de un satélite a otro reduciendo el flujo general drásticamente, cuando de hecho todo estaba bien. Observa los KPI interactivos y trata de maximizar tus tasas de descarga reales en la interfaz.
