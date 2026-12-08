# 17 · Pruebas físicas

## iPhone 16 Pro Max por USB

El 8 de diciembre de 2026 Windows enumeró `Apple iPhone`, `Apple Mobile Device USB Composite Device` y `Apple Mobile Device USB Device`, con estado `OK`. Apple Mobile Device Service estaba activo. El daemon local devolvió un transporte USB y un registro de emparejamiento existente para el dispositivo. Una sesión Lockdown sobre ese transporte leyó `ProductType=iPhone17,2` y `ProductVersion=27.2.1`, y cerró la sesión. El identificador de producto corresponde al iPhone 16 Pro Max. [Correspondencia de modelos](https://developer.apple.com/forums/thread/763477)

| Etapa | Resultado |
|---|---|
| Conexión física, enumeración y usbmux | Verificada con un dispositivo USB. |
| Sesión de confianza Apple | Verificada mediante dos lecturas de propiedades y cierre. |
| Inicio de sesión equivalente en el Desktop de MobiCore | Pendiente de acceso legítimo y arranque autenticado de sus auxiliares. |
| Captura, decodificación, presentación, audio, entrada y reconexión | Pendientes en el original. |

Las lecturas no registraron UDID, material de emparejamiento o datos del teléfono, fuera del modelo y la versión del sistema autorizados para el diagnóstico. La evidencia de USB y Lockdown está en `laboratory/phase3/ios/device-usbmux.json` y `device-lockdown.json` del laboratorio local. La separación entre transporte Apple, transmisión y control se desarrolla en [07 · Motor iOS](07_MOTOR_IOS_ORIGINAL.md).

## Android y Windows

ADB enumeró cero dispositivos durante la inspección inicial. Se verificaron los JAR estáticamente. Queda pendiente una sesión del Desktop original con un Android físico que autorice depuración USB. Windows sí ejecutó el original en AppContainer en la fase anterior, y volvió a ejecutar diagnósticos de arranque de Bridge y Sidecar en fase 3. [09 · Motor Android](09_MOTOR_ANDROID_ORIGINAL.md) · [18 · Rendimiento](18_RENDIMIENTO.md)
