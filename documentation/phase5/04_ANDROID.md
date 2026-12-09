# Java editable del cursor Android

La fase 5 volvió a desensamblar el DEX de `mobicore-cursor.jar` extraído del instalador. Sus 41 archivos Smali coincidieron por SHA-256 con los preservados en la fase 4. El DEX original tiene SHA-256 `a6b3dca7ccbcb0ad8099cc1b3d6d6222e5d1c6eb244cd92004d7b53876cd097b`. Se conserva el DEX del instalador como referencia para la comparación de los métodos reconstruidos. [Motor Android original](../phase3/09_MOTOR_ANDROID_ORIGINAL.md) · [Análisis móvil de fase 4](../phase4/04_MOVIL.md)

| Resultado de comparación | Cantidad |
| --- | ---: |
| Clases Smali originales comprobadas contra el JAR | 41 |
| Declaraciones de método inventariadas en el original | 252 |
| Clases con cuerpos Java recompilados y comparados | 11 |
| Cuerpos Java comparados con su método original | 34 |
| Cuerpos con el mismo texto de instrucciones Smali | 14 |
| Cuerpos con la misma secuencia de invocaciones | 28 |

El compilador Java recuperó cuerpos editables para la vista, el rasterizador, la tarea de actualización del cursor, el canal de control, el mapeo de coordenadas y funciones del flujo de codificación y redimensionamiento. D8 convirtió los candidatos en DEX y baksmali exportó sus métodos por clase, nombre y descriptor. Las cifras de coincidencia de instrucciones omiten las posiciones de depuración. La comparación registra las regiones de captura y ramas por separado. El recuento de invocaciones incluye métodos que carecen de llamadas. [Herramienta de comparación](../../tools/phase5/android_cursor_java.py) · [Compilador D8](https://developer.android.com/tools/d8)

| Evidencia | Resultado |
| --- | --- |
| `control/e` | Constructor y `onDraw` con el mismo texto de instrucciones. |
| `control/g` | Rasterizador y construcción de caminos con la misma secuencia de llamadas y el mismo número de ramas. |
| `control/c.run` | Cuerpo editable recuperado del Smali, con las mismas llamadas por cantidad, 12 ramas y 5 regiones de captura. La secuencia lineal de invocaciones difiere por la colocación de las rutas en el DEX. |
| `ControlChannel` | Cuatro métodos con la misma secuencia de invocaciones. El normalizador de coordenadas tiene seis ramas en ambas versiones. Queda abierto el bucle receptor y los miembros restantes. |
| `PositionMapper` | Dos accesores con instrucciones idénticas. El cuerpo de `map` recupera la ruta del Smali que redimensiona coordenadas y continúa su transformación. Conserva el orden de llamadas, con 29 ramas en el original y 27 en el candidato. |
| `Streamer` y `DisplayResizeDebouncer` | Se repararon la declaración de tipo del códec y la referencia al callback sintético en los candidatos Java. La comparación posterior está registrada por método. |

El código de apoyo para compilar se conserva por separado del árbol Java candidato. La comparación usa las clases compiladas de referencia de scrcpy como dependencia de tipos. Las clases del cursor proceden del JAR original o de la reconstrucción comprobada contra su Smali. La prueba es estática. Quedan pendientes el comportamiento en dispositivo, parte del motor de vídeo y el resto de los cuerpos de Java.

## Reproducción local

```powershell
$project = 'MI PROYECTO IOS'
$sdk = "$env:LOCALAPPDATA/Android/Sdk"
python corp-mobicore-recovery/tools/phase5/android_cursor_java.py `
  "$project/laboratory/phase2/jadx-cursor/sources" `
  "$project/laboratory/phase4/movil/cursor-smali/original" `
  "$sdk/platforms/android-36.1/android.jar" `
  "$project/laboratory/phase4/movil/scrcpy-manual-reference/reference-classes.jar" `
  "$sdk/build-tools/36.0.0/lib/d8.jar" `
  "$project/dependencies/phase2/jadx/lib/jadx-1.5.7-all.jar" `
  "$project/laboratory/phase5/android" `
  --original-jar "$project/laboratory/phase3/installer/{app}/mobicore-cursor.jar"
```

El manifiesto del laboratorio `laboratory/phase5/android/manifest.json` identifica cada método contrastado, la cobertura pendiente y el hash del DEX original. Las fuentes editables están en `java/` y las evidencias de recompilación en `comparison-dex/` y `comparison-smali/`.
