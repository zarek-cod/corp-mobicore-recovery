# 18 · Rendimiento medido

| Ensayo | Métrica | Resultado |
|---|---|---|
| Desktop original en AppContainer, referencia de fase 2 | Ventana de observación y muestras | 8 093 ms, 30 muestras del proceso. |
| Desktop original en AppContainer, referencia de fase 2 | Pico de working set | 86 724 608 bytes, 82,70 MiB. |
| Desktop original en AppContainer, referencia de fase 2 | CPU acumulada | 390,625 ms a la última muestra, tomada a 7 923 ms. Valor del proceso en tiempo de CPU. |
| Bridge original sin argumentos y en AppContainer, fase 3 | Retorno del diagnóstico | `0xC0000429` en 29 ms. |
| Sidecar original sin argumentos y en AppContainer, fase 3 | Retorno del diagnóstico | `0xC0000429` en 28 ms. |
| iPhone físico por USB, fase 3 | Sesión Lockdown | Lectura autenticada comprobada. Ese ensayo no midió arranque ni latencia de MobiCore. |

Los auxiliares rechazaron los parámetros ausentes antes de alcanzar el flujo normal. Su tiempo de salida es una medición de diagnóstico. Los métodos, archivos JSON y límites de las pruebas se describen en [05 · NativeAOT](05_ANALISIS_NATIVEAOT.md), [07 · Motor iOS](07_MOTOR_IOS_ORIGINAL.md) y [17 · Pruebas físicas](17_PRUEBAS_FISICAS.md).

Pendientes para una sesión original de transferencia con video y control: tiempo de conexión y reconexión, latencias de video, audio e input, FPS, resolución efectiva, CPU, GPU, working set durante captura, fotogramas perdidos y estabilidad. El Benchmark original está preservado y su ruta D3D11 está indexada. Sigue pendiente obtener una medición que represente la carga real del cliente.
