# 02 · Bridge, mapeo iOS y Sidecar

La fase 5 vinculó el metadato de MobiCoreIosBridge 1.0.2 al código máquina que inicializa perfiles, construye el mapper y procesa contactos. Se recuperaron los valores iniciales de cuatro clases de perfil y se transcribió la proyección de coordenadas a C# editable. El ensayo comprobó esas funciones en .NET y consultó las dependencias usando el CPython distribuido. El daemon USB no detectó un iPhone durante esta fase.

REA volvió a comprobar el Sidecar con cobertura completa de 105 importaciones estándar y 18 diferidas en `python315.dll`. El resultado está identificado por `ev_89355d156bbfef1ac595778a88a703fcb905f1d413f004bf1837f110f7fb8e1a`.

## Correspondencia entre NativeFormat y código máquina

El lector correlaciona tres secciones. `TypeMap` (301) contiene **1.197 entradas** y asigna a MethodTables **42 de los 45 tipos** del ensamblado de fase 4. `InvokeMap` (306) resuelve **61 entradas ejecutables** de esos tipos mediante la tabla de referencias comunes (308). Incluyen `Main` y **60 métodos del perfil**, desglosados en 56 accesores y cuatro constructores. Se comprobó en Ghidra el destino de constructores, los accesos a campos y los saltos que comparten una implementación nativa. [Lector reproducible](../../tools/phase5/bridge_type_map.py) · [TypeMap de .NET](https://source.dot.net/ILCompiler.Compiler/Compiler/DependencyAnalysis/TypeMetadataMapNode.cs.html) · [InvokeMap de .NET](https://source.dot.net/ILCompiler.Compiler/Compiler/DependencyAnalysis/ReflectionInvokeMapNode.cs.html)

| Tipo original | RVA MethodTable | Cuerpo o papel observado |
| --- | --- | --- |
| `MobiCoreIosBridge.BridgeOptions` | `0x366040` | Se asigna en el arranque y la misma rutina copia las opciones antes de construir el motor. |
| `MobiCoreIosBridge.BridgeEngine` | `0x366090` | `0x20140` registra los hilos de recepción, tick táctil y mantenimiento. |
| `UsbTouch.UsbTouchMapper` | `0x365e28` | `0x1fc60` lee el perfil del motor, construye el mapper llamando `0x45f0` y ajusta sus parámetros iniciales. |
| `UsbTouch.UsbTouchMapper.Contact` | `0x366130` | El MethodTable rehidratado del array en `0x3b8b10` apunta a este tipo y declara un tamaño de elemento de 24 bytes. |
| `BleHid.Core.TouchGameProfile` | `0x365fb8` | Constructor `0x1d980`, siete propiedades y sus accesores. |
| `JoystickZone` / `LookZone` / `TouchButton` | `0x3666f8` / `0x366730` / `0x366780` | Constructores `0x3a650` / `0x3a760` / `0x3a7e0` y 21 propiedades entre los tres tipos. |

## Mapeo y ciclo de vida

- **Configuración.** `TouchGameProfile` empieza en `landscape-a`, con aspecto `2.163551401869159` y acento grave como `ToggleKey`. Crea joystick, zona de cámara y lista de botones vacía. `DragShot` arranca nulo. En joystick, X/Y son `0.129`/`0.803`, radio `0.11` y teclas iniciales W, A, S, D. Ambos multiplicadores iniciales son `1.0`. En cámara, X/Y son `0.62`/`0.45`, radio `0.3` y sensibilidad `0.0006`. Cada botón empieza con tecla vacía, coordenadas cero y opciones `Hold`/`Aim` nulas.
- **Tick.** `bridge-touch-tick` (`0x247c0`) calcula un intervalo nominal de 2 ms mediante `QueryPerformanceCounter`, prepara un array de cinco contactos y llama al procesamiento en `0x7000` sobre el mapper de `BridgeEngine+0x78`. El intervalo corresponde al código y la frecuencia efectiva en un teléfono queda sin medir.
- **Contactos.** `0x25820` recorre elementos de 24 bytes, lee el indicador activo en `+0` y X/Y en `+8`/`+16`. Llama a `0x15ed0`, que acota las coordenadas a `0..1`, elige la rotación y obtiene dos enteros de 16 bits con factor `65535` y redondeo al par. La misma rutina registra cambios del contacto de disparo y un aviso si sigue activo más de 300 ms después de soltar el botón.
- **Orientación.** `portrait` produce `(x, y)`, `landscape-b` produce `(y, 1-x)` y `portrait-upside-down` produce `(1-x, 1-y)`. La rama restante, incluido `landscape-a`, produce `(1-y, x)`.
- **Estado de sesión.** Las rutinas `sidecar-rx` (`0x231c0`) y `bridge-housekeeping` (`0x26460`) distinguen salida del auxiliar, falta de respuesta y solicitud de relanzamiento. `BridgeEngine+0x169` detiene los bucles observados. `BridgeEngine+0x173` solicita publicación inmediata de estado. Mantenimiento también refresca el estado con intervalo de 1 s.
- **Operaciones.** NativeFormat preserva los valores de `ToolRunner.Op` como `Down=0`, `Move=1`, `Up=2`, `Wait=3`, `KeyDown=4`, `KeyUp=5`, `LoopStart=6`, `LoopEnd=7` y `WaitRelease=8`. Aún quedan por trazar completamente el movimiento de cámara, apuntado, arrastre, gestos, transición de botones y ejecución de secuencias bajo entrada real.

[TouchGameProfile.cs](../../tools/phase5/ios-profile/TouchGameProfile.cs) conserva las declaraciones y transcribe semánticamente los constructores y accesores comprobados. [TouchCoordinateProjection.cs](../../tools/phase5/ios-profile/TouchCoordinateProjection.cs) transcribe la función geométrica del PE. Se verificaron **21 aserciones de perfil** y **8 de proyección** con .NET 10, incluidos los patrones IEEE 754 de los valores iniciales, orientaciones, límites, redondeo al par y el manejo observado de NaN. El proyecto fuente C# de MobiCore y el resto de la implementación del motor siguen pendientes.

## CPython de Sidecar y PyAV

`0x14000a720` de Sidecar resuelve cuatro exportaciones comprobadas en `python315.dll`: `PyMarshal_ReadObjectFromString`, `PyBytes_FromStringAndSize`, `PyBytes_AsStringAndSize` y `PyObject_CallOneArg`. Junto a `zlib.decompress` y `PyImport_ExecCodeModuleEx`/`PyEval_EvalCode`, esos símbolos identifican la secuencia de desempaquetado y evaluación de objetos Python procedentes del búfer de inicio. Los módulos propios siguen sin estar disponibles como archivos de proyecto. [Verificador de enlace](../../tools/phase5/sidecar_cpython_linkage.py)

El ejecutable distribuido de CPython **3.15.2** encontró `pymobiledevice3 11.63.1` y `pywin32 312` desde su propia ruta. La misma prueba devolvió metadatos `av 19.0.2` y `find_spec("av")` sin módulo. La sonda consulta metadatos y rutas de búsqueda sin importar esos paquetes. [Sonda de disponibilidad](../../tools/phase5/inspect_embedded_python.py) · [Referencia de importlib](https://docs.python.org/3.15/library/importlib.html)

El upstream empaquetado declara PyAV para plataformas distintas de Darwin. El archivo que importa `av` es `remote/core_device/hevc_av.py`, que la ruta VNC importa al elegir el decodificador HEVC/libav. PyAV es requisito de esa ruta upstream en Windows. Para el producto, Bridge configura el Sidecar de entrada con `--no-stream` y Desktop contiene una ruta de vídeo QuickTime/H.264. No hay evidencia de que el Sidecar del producto importe el backend de VNC. El motivo histórico por el que la distribución conservó solo los metadatos de PyAV permanece sin verificar. No se instaló PyAV. [pymobiledevice3 11.63.1](https://pypi.org/project/pymobiledevice3/11.63.1/)

## Verificación y límites

```powershell
dotnet run --project tools/phase5/ios-profile/ProfileEvidence.csproj --artifacts-path .phase5-local/profile-test
```

La evidencia privada incluye `type-map.json`, `bridge-mapper-references.txt`, `bridge-model-accessors.txt`, `bridge-coordinate.txt`, `profile-tests.log` y `python-module-discovery.json` en `laboratory/phase5/ios/`.

La prueba física de fase 3 abrió Lockdown con el iPhone 16 Pro Max. La nueva consulta local devolvió **0 dispositivos USB** con Apple Mobile Device Service activo. Sigue pendiente observar una sesión normal autorizada de Desktop, Bridge y Sidecar, incluida la captura, decodificación, entrada y reconexión. El retorno de arranque `0xC0000429` ya trazado antes de inicializar CPython se documenta en [Bridge](../phase3/05_ANALISIS_NATIVEAOT.md) y [Sidecar](../phase3/08_SIDECAR_PYTHON.md).
