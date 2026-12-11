# Fase 8 · Sesión real iOS y recuperación de Corp. MobiCore 1.0.2

El cliente original abrió el asistente de conexión y después transmitió la pantalla de un iPhone conectado por USB. Se verificaron los SHA-256 de los ocho artefactos originales. El acceso funcional al cliente quedó demostrado en esta sesión. La fecha de vencimiento y el tipo de licencia que indica la cuenta siguen pendientes de lectura. [Matriz](recovery-matrix.json) · [Evidencias técnicas](verification.json) · [Fase 7](../phase7/README.md)

## Sesión original comprobada

| Comprobación | Evidencia |
| --- | --- |
| Emparejamiento iOS | El servicio Apple Mobile Device estaba activo. Windows enumeró el dispositivo compuesto de Apple y su interfaz WINUSB. `usbmux` detectó un teléfono y Lockdown abrió una sesión de confianza con el registro existente. |
| Bridge y Sidecar | El proceso de Desktop lanzó `MobiCoreIosBridge.exe`. Bridge lanzó `MobiCoreIosSidecar.exe`. Los tres ejecutables instalados eran 1.0.2 y coincidieron por SHA-256 con el inventario original. |
| Vídeo en el PC | La ventana mostró la pantalla de Ajustes del iPhone en movimiento. El indicador del cliente mostró entre **50 y 60 fps** en las observaciones y lecturas de **0,1 a 1,2 ms** donde la interfaz etiquetó `Render PC`. Windows midió actividad del motor `VideoDecode` (4 %) y `3D` (5 %) de Desktop en una muestra. Los registros locales aportan referencias a QuickTime. Quedan pendientes la resolución decodificada, los fotogramas perdidos, el códec exacto, el ensayo a 120 fps y la latencia de extremo a extremo. |
| Recursos | Desktop, Bridge y Sidecar usaron aproximadamente **401, 36 y 106 MiB** de memoria residente. En esa muestra usaron **27,55 %, 0 % y 3,52 % de un núcleo lógico**, respectivamente. Son observaciones puntuales. |
| Audio | Desktop tenía una sesión de reproducción WASAPI activa. Dos ensayos de 12 lecturas dieron pico lineal cero. Sigue pendiente demostrar la llegada de un sonido reproducido en el iPhone al dispositivo de salida del PC. |
| Editor | El editor mostró el perfil activo y sus controles sobre el vídeo. Se duplicó un perfil, se exportó mediante **Biblioteca de perfiles → Acciones → Exportar** y se comprobó el mensaje «Perfil exportado». Después se restableció la selección anterior y se cerró el editor. |
| Android | El servidor ADB del cliente respondió. Devolvió cero dispositivos en línea, sin autorizar o desconectados durante las muestras. |

La biblioteca permitió seleccionar perfiles y exportar el duplicado. Durante una prueba de navegación por clic cambió el contenido visible de Ajustes. También se observó un cambio en el valor mostrado por **Apagar pantalla** sin poder atribuirlo a un toque concreto. Siguen pendientes las pruebas controladas de WASD, cámara, atajos, pulsaciones simultáneas, el modo Jugar en el teléfono y la reconexión. El último muestreo conservó Desktop, Bridge y Sidecar activos. [Sonda de Windows](../../tools/phase7/live_session_probe.ps1) · [Medidor WASAPI](../../tools/phase8/audio_render_probe.cpp)

## Perfil exportado y Sidecar

La exportación de prueba tiene 15.954 bytes, `formatVersion = 1`, `profile.schemaVersion = 1` y 18 componentes. Contiene 16 puntos de toque, un componente de cámara y una macro. Se comparó el arreglo de componentes con los seis perfiles de la fase 7. Coincidió con el perfil de origen preservado. Se verificaron también los campos de sensibilidad, teclas rápidas y dimensiones de referencia. El perfil y su SHA-256 están en el laboratorio privado. [Inventario del formato](../../tools/phase7/profile_inventory.py)

Sidecar cargó `python315.dll`, `pywintypes315.dll` y 58 extensiones nativas desde el entorno Python instalado. La observación separó módulos de CPython y terceros, entre ellos `chardet`, `charset_normalizer`, `cryptography` y `win32`. No se observó una extensión PyAV en la lista de módulos nativos, mientras Desktop utilizaba el motor de decodificación de vídeo. Esto documenta la ruta observada. La fuente Python propia de Sidecar sigue pendiente y su carpeta instalada contenía un ejecutable. [Arranque analizado del Sidecar original](../phase3/08_SIDECAR_PYTHON.md)

## Código adicional

| Componente | Trabajo verificado |
| --- | --- |
| C++ de Desktop | Se recuperó del bloque `0x141a9ca60` la decisión de redibujar `CutFrameItem` cuando cambia la posición subpíxel. El desensamblado confirmó `floor`, el umbral `0.0001` y el valor `-1` sin ventana. Se verificaron la visibilidad, las coordenadas negativas y el umbral con CTest. [C++](../../recovered-source/phase6-cpp/CutFramePixels.cpp) |
| NativeAOT iOS | Se transcribieron la rotación del vector unitario y el producto de magnitud y ganancia del `UsbTouchMapper` en `RVA 0xb5f0`. Los valores de ángulo y ganancia de entrada corresponden a los campos observados en `+0x3b8` y `+0x3c0`. Pasaron cinco aserciones nuevas y 22 en total, tanto administradas como NativeAOT. La actualización del estado y su integración en el bucle original permanecen pendientes. [C#](../../tools/phase6/ios-mapper/DirectionalContact.cs) |
| Android | Se recompiló `ControlChannel.f`, que comprueba el tipo y la acción del mensaje y consulta una marca de tiempo. Conservó el orden de llamadas y las nueve ramas del Smali original. El texto completo de instrucciones difiere. El total es **43 de 250 cuerpos concretos** comparados. [Java](../../recovered-source/android-cursor-java/) |
| QML | `PlatformOnlyTag` recupera la disponibilidad según plataforma y el idioma. La fuente pública recompilada con Qt 6.8.3 coincidió con estructura y bytecode normalizado. Son **36 unidades completas de 71**, 34 parciales y una estructural. [QML](../../recovered-source/qml/) |
| Pascal | `ADDLOG` (IFPS 10, 47 instrucciones) conserva ocho líneas y elimina las más antiguas antes de insertar. Inno Setup 6.7.0 compiló el ensayo con la salida desactivada. Se acumulan 23 rutinas editables compiladas de 55 cuerpos. [Pascal](../../recovered-source/installer-pascal/WizardLog.pas) |

Se usaron las evidencias de descompilación anteriores, el SDK de Qt, el compilador NativeAOT, javac, D8, baksmali e Inno Setup. Pasaron 42 pruebas Python. La sesión real complementa esas comparaciones sin verificar aún un proyecto completo del producto original.

## Administración y alternativas aplicadas

De «AYUDA DEL PROFESOR» se aplicaron la comprobación de integridad, la consulta de evidencias históricas, la observación del arranque normal, la recuperación de código y las pruebas de emisión con una autoridad independiente. `git fsck` no encontró objetos inalcanzables en la copia de recuperación consultada. Sigue faltando verificar la lista de repositorios eliminados con la cuenta propietaria. La autoridad del ejecutable original y sus procedimientos de renovación, emisión perpetua y restauración offline siguen sin recuperarse. [Restauración de repositorios de GitHub](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository)

**License Manager Pro** tiene ocho paneles gráficos y un ejecutable Windows x64 autónomo. Reutiliza el núcleo de fase 7. La autoridad independiente está preparada para una compilación que confíe explícitamente en su clave pública. El procedimiento de activación del original 1.0.2 sigue bajo su propio emisor. [Administrador y compilación](LICENSE_MANAGER_PRO.md)

Las evidencias privadas se guardaron en `MI PROYECTO IOS/laboratory/phase8/`. El repositorio conserva código, resultados agregados y hashes técnicos.
