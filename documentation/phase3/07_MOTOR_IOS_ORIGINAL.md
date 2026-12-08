# 07 · Motor iOS original

## Reparto de funciones

| Componente | Evidencia del original | Validación pendiente |
|---|---|---|
| Desktop | Las referencias `[IosQuickTime]` y `[IosMirror]` identifican captura QuickTime USB y un decodificador H.264. La ruta `[IosAudio]` registra salida del PC, descarte de audio atrasado y dispositivo predeterminado de Windows. | Primer cuadro, reproducción, sincronización, latencia y reconexión en una sesión original. |
| Bridge | El arranque comprueba el contexto del proceso padre. Dentro del motor aparecen el lector `sidecar-rx` y las tareas `bridge-touch-tick` y `bridge-housekeeping`. El lanzamiento de Sidecar prepara `--hevc-port 0` y `--no-stream` para la ruta táctil. | Sesión autorizada de Bridge y recepción de eventos del Sidecar. |
| Sidecar | El lanzador nativo verifica los parámetros de inicio y prepara CPython 3.15. La distribución incluye pymobiledevice3 11.63.1 y PyAV 19.0.2. | Observación de los manejadores originales y prueba de un evento táctil autorizado. |

Las rutas de vídeo y audio tienen diagnósticos propios en Desktop. El hecho de que Bridge inicie Sidecar con `--no-stream` delimita la sesión táctil que se pudo identificar estáticamente. La presencia de dependencias multimedia por sí sola no demuestra una sesión de vídeo mediante Sidecar.

## Prueba con el iPhone

El 8 de diciembre de 2026, Windows enumeró el dispositivo portátil `Apple iPhone` y sus interfaces USB de Apple con estado `OK`. Apple Mobile Device Service estaba activo. El daemon local `usbmux` devolvió un dispositivo por USB y encontró un registro de emparejamiento existente. La lectura mínima de `lockdownd` abrió una sesión de confianza con ese registro, consultó `ProductType` y `ProductVersion` y cerró la sesión. El teléfono reportó **`iPhone17,2`**, iPhone 16 Pro Max, e **iOS `27.2.1`**. No se emitieron identificadores únicos, claves ni registros de emparejamiento. [Confianza USB de Apple](https://support.apple.com/en-us/109054), [Correspondencia del identificador de modelo](https://ipsw.me/iPhone17%2C2/info/)

Se verificaron detección USB y confianza de Windows con el dispositivo. La captura QuickTime, el audio del original y el control táctil quedan sin validar. Sus vías de inicialización dependen del contexto completo de Desktop 1.0.2, incluido su inicio autorizado.

La sonda de solo lectura se encuentra en `tools/phase3/ios_usb_inventory.py`. La opción `--lockdown` consulta únicamente el tipo y la versión con un emparejamiento ya presente. La evidencia agregada se guardó en `laboratory/phase3/ios/device-lockdown.json`.
