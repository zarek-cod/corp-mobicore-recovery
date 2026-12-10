# Fase 7 · Sesión y recuperación de Corp. MobiCore 1.0.2

El propietario informó que la aplicación aceptó una licencia temporal recuperada. Su captura muestra el asistente Android en el primer paso de tres y el enlace USB pendiente de la autorización de depuración. En el equipo de laboratorio, el ejecutable instalado coincidió por SHA-256 con el original. El proceso abrió una ventana que respondía y quedó en ejecución. La captura del entorno de Windows devolvió un error de conexión durante la comprobación, por lo que siguen pendientes la lectura directa del estado de activación y su fecha de vencimiento. [Matriz de fase 7](recovery-matrix.json) · [Fase 6](../phase6/README.md)

## Pruebas del cliente original

| Comprobación | Resultado |
| --- | --- |
| Identidad del ejecutable | `MobiCoreDesktop.exe` muestra versión de archivo `1.0.2.0` y versión de producto `1.0.2`. Coinciden el instalador y los ejecutables instalados de Desktop, Bridge y Sidecar con el inventario anterior. |
| Arranque y mediciones | Durante dos muestras sin teléfonos, Desktop usó entre 258,73 y 283,04 MiB de memoria residente y entre 16,75 % y 26,48 % de un núcleo lógico. Son medidas de la ventana abierta y sirven como línea base. |
| Dependencias cargadas | La ventana cargó Qt Quick/QML, D3D11, DXGI, Media Foundation (`MFPlat.DLL`), audio de Windows (`MMDevApi.dll`, `AudioSes.dll`) y WinUSB. REA contrastó 1.835 importaciones estándar de 72 bibliotecas del PE original. Cargar estas DLL deja pendiente comprobar la reproducción o decodificación en una sesión de transmisión. |
| Android | El ADB incluido respondió con 0 dispositivos en línea, 0 sin autorizar y 0 desconectados en las muestras. La captura del propietario muestra detección USB previa y el paso de depuración pendiente. |
| iOS | Apple Mobile Device Service estaba en ejecución. La consulta local a `usbmux` devolvió cero dispositivos USB. Bridge y Sidecar carecían de un proceso activo en las muestras. |
| Registros | Se leyeron 12 registros locales sin copiar sus líneas. Dos coincidencias con la frase `bridge started` quedaron en el índice histórico. Falta una sesión observada para verificar el arranque normal de Bridge, Sidecar y los módulos Python propios. |

Para Android, conectar el teléfono desbloqueado por un cable de datos USB, habilitar **Depuración USB** si está desactivada y aceptar el aviso de depuración en el teléfono. La consulta debe pasar a `device` para continuar. Para el iPhone 16 Pro Max, conectar por USB, desbloquear y aceptar **Confiar en este ordenador** cuando aparezca. La captura y las consultas provienen de momentos distintos y quedan registradas por separado. [Android Debug Bridge](https://developer.android.com/tools/adb) · [Aviso de confianza de Apple](https://support.apple.com/en-ie/109054)

Quedan sin prueba física el teclado, el ratón, el joystick, el movimiento de cámara, la introducción de datos, el vídeo, el audio, la reconexión y ambos modos de juego. Tampoco se midieron FPS, latencia ni consumo durante transmisión.

## Perfiles y código recuperado

Se copiaron seis archivos `.mobicore` guardados en el almacenamiento de perfiles y se comprobó cada SHA-256 contra su archivo de origen. Los seis tienen `formatVersion = 1` y `profile.schemaVersion = 1`. El contenedor JSON incluye `exportedBy`, `format`, `formatVersion` y `profile`. Los perfiles conservan la lista de componentes, las teclas rápidas, la sensibilidad y las dimensiones de referencia. Hay ejemplos de 0 a 22 componentes. La sesión de fase 7 deja pendiente crear y exportar un perfil de prueba desde el editor. [Sonda de formato](../../tools/phase7/profile_inventory.py) · [Código del exportador analizado en fase 5](../../recovered-source/phase5-cpp/DesktopProfiles.cpp)

`DeviceChooserDialog.qml` recupera la selección del iPhone principal y la composición de modelo y versión. `ConnectionErrorDialog.qml` recupera las transiciones de presentación y acción del diálogo. Ambas unidades se recompilaron con Qt 6.8.3 y coincidieron en estructura y bytecode normalizado. Se acumulan 35 unidades completas de 71, 35 parciales y una estructural. [Fuentes QML](../../recovered-source/phase7-qml/) · [Exportador reproducible](../../tools/phase7/qml_device.py)

## Licenciamiento

La licencia temporal informada por el propietario queda bajo su control. El emisor histórico, el procedimiento de renovación, la posibilidad de emisión perpetua en 1.0.2 y la persistencia después de una reapertura sin red siguen sin confirmar. Se mantuvo la sesión abierta durante el diagnóstico. [Evidencia administrativa previa](../phase3/10_SISTEMA_DE_LICENCIAS_ORIGINAL.md)

**CORP. MOBICORE LICENSE MANAGER PRO** es una herramienta local con SQLite y claves Ed25519 cifradas. Los ensayos usan identidades sintéticas. Su verificador está disponible para una futura compilación que configure explícitamente la confianza en la nueva autoridad. Aún falta recuperar el código fuente del cliente para efectuar esa integración. [Uso de License Manager Pro](LICENSE_MANAGER_PRO.md)

## Reproducción y evidencias

```powershell
./tools/phase7/live_session_probe.ps1 -InstallRoot 'C:/Program Files/Corp. MobiCore/MobiCore'
python -m unittest discover -s tests/phase7
```

Para regenerar las unidades con `tools/phase7/qml_device.py`, usar las entradas y `qmlcachegen` de la fase 6. El laboratorio privado conserva los seis perfiles, los hashes, las salidas de diagnóstico y los manifiestos completos bajo `MI PROYECTO IOS/laboratory/phase7/`. El resumen público contiene sólo datos técnicos agregados. [Verificación por artefacto](verification.json) · [Reproducción de la fase 6](../phase6/README.md#reproducción)
