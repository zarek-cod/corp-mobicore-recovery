# 12 · Motores de vídeo y audio

Los binarios originales preservados incluyen el Desktop, el Benchmark, FFmpeg, los módulos Qt y los JAR de Android. Los rótulos de interfaz y la presencia de dependencias tienen un alcance diferente al de un recorrido comprobado en el código. El catálogo `laboratory/phase3/native/desktop.json` conserva las referencias con RVA y las tablas RTTI y moc. Los extractos descompilados se guardaron en el mismo directorio local.

## Vídeo en Windows

| Evidencia del Desktop | Comportamiento observado estáticamente |
|---|---|
| `MobiCoreDesktop.exe` RVA `0x1b145d0`, `d3d-mf-init.c` | Emite llamadas a `D3D11CreateDevice` por el thunk de RVA `0x1ff000c`. La rutina prueba adaptador explícito y predeterminado, repite la creación con otros flags y alcanza `MFCreateDXGIDeviceManager` por el thunk de RVA `0x1ff00a0`. |
| RTTI `VideoDecoder`, `VideoStream` y `VideoD3D11RenderNode` | Los tipos y lambdas preservados anclan la conversión `convertNv12ToRgba`, el objeto de stream y un nodo D3D11. |
| `VideoCanvasItem` y llamadas Qt Quick | 13 propiedades y 19 métodos. Conserva `hasFrame`, `videoWidth`, `videoHeight` y `videoRect`. Referencias a `QSGD3D11Texture::fromNative` y `QQuickWindow::createTextureFromImage` muestran rutas de textura nativa y de imagen. |
| `MobiCoreBenchmark.exe` | Sus propios cruces con D3D11, DXGI y Media Foundation corresponden al binario de benchmark. |

Las DLL de FFmpeg empaquetadas conservan el marcador `n8.1.2-114db953a4`. No se atribuyó una rama concreta de decodificación FFmpeg por el mero empaquetado. Para Android, la evidencia del servidor y la variante de cursor está en [09 · Motor Android](09_MOTOR_ANDROID_ORIGINAL.md). Para iOS, los registros históricos de Desktop distinguen QuickTime USB del canal de entrada del Bridge. La captura actual del iPhone sigue pendiente. [07 · Motor iOS](07_MOTOR_IOS_ORIGINAL.md)

## Audio

`MobiCoreDesktop.exe` RVA `0x1a82da0`, `audio-endpoints.c`, usa `CoCreateInstance` con los GUID de `MMDeviceEnumerator` y `IMMDeviceEnumerator`. Su ruta de enumeración incorpora `waveOutGetNumDevs` y `waveOutGetDevCapsW`. El RTTI conserva `EndpointNotificationClient@WasapiAudioRenderer`, `AudioRecoveryBudget` y `DualAudioNoticeState`. `AppController` expone `audioStatus` y el registro histórico contiene preferencias bajo audio. Estas evidencias recuperan la selección de endpoints y el contexto de renderizado. Siguen pendientes la selección efectiva en una sesión conectada, el códec negociado, la recuperación ante fallos y la latencia de audio. [API MMDevice de Windows](https://learn.microsoft.com/windows/win32/coreaudio/mmdevice-api)

El instalador original conserva los motores compilados. La evidencia actual permite inspeccionar partes de inicialización, presentación y enumeración. La compilación desde fuentes y la equivalencia en funcionamiento quedan pendientes de una sesión autorizada del cliente y del código primario.
