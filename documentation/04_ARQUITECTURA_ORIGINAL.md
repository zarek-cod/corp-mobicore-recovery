# 04 · Arquitectura original

```mermaid
flowchart TD
    Setup["Instalador Windows · Inno Setup 6.7.0 x86"] --> Desktop["MobiCoreDesktop.exe · Windows x64, C++ y Qt 6.8.3"]
    Desktop --> UI["Qt Quick/QML · recursos RCC y unidades QV4"]
    Desktop --> Win["Windows · D3D11, DXGI, Media Foundation, WinUSB"]
    Desktop --> And["Android · ADB, servidor scrcpy y JAR de cursor"]
    Desktop --> Ios["iOS · puente, sidecar, Python y soporte Apple empaquetados"]
    Desktop --> State["Perfiles y preferencias locales · red e IPC"]
    Ios --> Py["CPython 3.15.2 + pymobiledevice3 11.63.1"]
    Ios --> Apple["Apple Mobile Device Service y controladores Apple USB"]
    Setup --> Tools["MobiCoreUsbDriver.exe y MobiCoreBenchmark.exe"]
```

Las flechas muestran la organización funcional a partir del paquete y sus referencias estáticas. El orden de lanzamiento, el protocolo de cada proceso y la disponibilidad de cada ruta de respaldo requieren validación.

| Componente | Evidencia técnica |
|---|---|
| Escritorio | PE32+ x64, DLL `Qt6Quick`, `Qt6Qml`, `Qt6Network`, `Qt6Core`, runtime MSVC y símbolos C++ decorados en importaciones. `qmldir` y recursos `:/MobiCore`. Secciones `.qtversi` y `.rsrc`. |
| Vídeo y transporte | Importaciones D3D11, DXGI, MFPlat, Winsock y WinUSB. El paquete aporta FFmpeg y `libusb-1.0.dll`. La presencia en distribución y el uso estático enlazado se distinguen en el inventario. |
| Android | `adb.exe`, DLL ADB, `scrcpy-server.jar` y `mobicore-cursor.jar`. Ambos JAR incluyen DEX, y el servidor incluye `com.genymobile.scrcpy.Server`, `Controller` y `SurfaceEncoder`. |
| Puente iOS | `ios/MobiCoreIosBridge.exe`, PE32+ x64, sin directorio CLR. Cadenas `DotNetRuntime` y `System.Text.Json` apuntan a .NET NativeAOT. Lenguaje original y proyecto todavía sin verificar. |
| Sidecar iOS | `ios/sidecar/MobiCoreIosSidecar.exe`, PE x64 con runtime MSVC e importación diferida desde `python315.dll`, con `Py_InitializeEx`, `PyImport_ImportModule` y `PyEval_EvalCode`. El árbol adyacente incluye CPython 3.15.2, la biblioteca estándar y paquetes de terceros. |
| Soporte Apple | `ios/apple_support/` contiene el servicio Apple Mobile Device, `MobileDevice.dll`, ficheros INF/SYS y catálogo USB. |
| Auxiliares propios | `MobiCoreUsbDriver.exe` importa SetupAPI. `MobiCoreBenchmark.exe` importa Winsock, D3D11, DXGI y Media Foundation. |
| Estado e IPC | La referencia instalada tiene preferencias de perfiles, pantalla, vídeo y audio. Desktop importa `QLocalServer::listen` y Winsock. Se distingue IPC Windows de un servidor HTTP pendiente de identificar. |

El escritorio identificado es Qt nativo. El inventario y sus importaciones no sostienen Electron/ASAR, Tauri, React, Vue, Angular, Flutter, WebView2, WPF, WinForms ni PyInstaller como tecnología del escritorio. Java/Kotlin aparecen en los DEX de Android. Python aparece como runtime auxiliar. El binario `cryptography` empaquetado contiene bindings Rust según su estructura, lo que no identifica el lenguaje del escritorio. No se recuperaron manifiestos de compilación propios.

Evidencias principales: [importaciones Desktop](../laboratory/rea/desktop-importaciones.json), [recursos Qt](../laboratory/static-analysis/rcc-desktop.json) y [unidades QV4](../laboratory/static-analysis/qv4-desktop.json).
