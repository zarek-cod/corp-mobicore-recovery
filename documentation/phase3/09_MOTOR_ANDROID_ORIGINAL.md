# Motor Android original de MobiCore 1.0.2

El instalador contiene dos JAR con funciones distintas. El SHA-256 de `scrcpy-server.jar` coincide byte por byte con el archivo `scrcpy-server` que distribuye Genymobile para Windows en la versión 4.1. La revisión incrustada identificada en la fase 2 es `fa57d7c6b47139797a8e103f87719740718887d4`. El tag de distribución apunta a `2926c06c5dc3064ae6d8db706f1a98a37cfcf3f0`. [Lanzamiento v4.1](https://github.com/Genymobile/scrcpy/releases/tag/v4.1) · [Revisión del servidor](https://github.com/Genymobile/scrcpy/commit/fa57d7c6b47139797a8e103f87719740718887d4)

| Artefacto del instalador | SHA-256 del JAR | Clases definidas |
| --- | --- | ---: |
| `scrcpy-server.jar` | `deacb991ed2509715160ffdc7907e47b4160eb30d1566217e9047fd5b8850cae` | 1 246 |
| `mobicore-cursor.jar` | `a5e1f3ceddd5f8c79a931c52b76db3dc13968697ce02854ec9d394e16b0eb0e3` | 41 |

Cada JAR contiene un DEX 035. El análisis verifica el checksum y la firma interna de ambos DEX y cuenta clases a partir de `class_defs`. Los dos artefactos comparten 12 descriptores. Diez difieren en la superclase o en el número de campos y métodos definidos. El JAR de cursor define 29 descriptores ausentes del servidor oficial. Las dos firmas estructurales coincidentes requieren comparar los cuerpos para establecer equivalencia. [Extractor de diferencias DEX](../../tools/phase3/android_dex_diff.py) · [Formato DEX de AOSP](https://source.android.com/docs/core/runtime/dex-format)

| Clase compartida | Campos y métodos directos/virtuales del servidor | Campos y métodos directos/virtuales del cursor |
| --- | --- | --- |
| `ControlChannel` | 2 y 1/2 | 25 y 7/8 |
| `PositionMapper` | 2 y 2/2 | 19 y 7/3 |
| `SurfaceEncoder` | 22 y 8/4 | 38 y 46/12 |

El DEX de `mobicore-cursor.jar` contiene el marcador `MobiCoreCursor` y cadenas de diagnóstico de la superposición. El descompilado local lo sitúa en `com/genymobile/scrcpy/control/g.java` alrededor de la línea 598 como título de una ventana de 48 × 48 y opacidad 0,79. `control/e.java`, líneas 20 a 25, implementa la vista que dibuja el bitmap del cursor. Al actualizarse, el módulo cambia la visibilidad y ajusta la posición de la vista a las coordenadas del cursor, según `control/g.java`, líneas 700 a 718. Esa evidencia permite identificar la superposición propia de MobiCore en el artefacto original.

## Reproducción

```powershell
$project = 'MI PROYECTO IOS'
$app = "$project/laboratory/phase3/installer/{app}"
$official = "$project/dependencies/phase2/scrcpy/scrcpy-win64-v4.1/scrcpy-server"
python corp-mobicore-recovery/tools/phase3/android_dex_diff.py `
  "$app/scrcpy-server.jar" "$app/mobicore-cursor.jar" `
  "$project/laboratory/phase3/android/dex-difference.json" --official $official
```

El informe local conserva las listas de clases, la estructura de métodos y los marcadores. El ensayo es estático. Quedan por comprobar en un Android autorizado la presentación efectiva del cursor, el vídeo, el audio y la latencia.
