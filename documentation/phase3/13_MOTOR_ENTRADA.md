# 13 · Motor de entrada original

| Recorrido | Evidencia |
|---|---|
| Registro de dispositivos Windows | `MobiCoreDesktop.exe` RVA `0x1afd5b0`, `raw-input-register.c`. La rutina crea un destino de ventana y registra dos entradas HID de la página de uso `0x01`, ratón `0x02` y teclado `0x06`, con la misma ventana de destino. Comprueba el retorno de `RegisterRawInputDevices`. |
| Despacho en Windows | RVA `0x1afcb10`, `raw-input-dispatch.c`. Recibe `WM_INPUT`, lee `RID_INPUT` mediante `GetRawInputData`, valida el tamaño y deriva a RVA `0x1afdf10`. Hay referencias a `SetCursorPos` y `VideoCanvasItem` expone `mouseCaptured`, `mouseInsideVideo` y `videoRect`. |
| Perfiles y salida Android | RTTI de `Keymap` y callback de `ScrcpyTouchAction` en el Desktop. El JAR personalizado implementa y dibuja el cursor en el lado Android. [09 · Motor Android](09_MOTOR_ANDROID_ORIGINAL.md) |
| Salida iOS | Metaobjeto `mobicore::ios::IosTouchClient` con cuatro propiedades y once métodos, junto al `DeviceRouter`. El host físico abrió una sesión USB Apple de confianza. La entrega de eventos desde el cliente queda pendiente. [07 · Motor iOS](07_MOTOR_IOS_ORIGINAL.md) · [11 · Contratos IPC](11_CONTRATOS_IPC.md) |

La codificación de las referencias y los cuerpos descompilados se conservan en `laboratory/phase3/native` local. Los valores de página y uso se leen de las dos estructuras pasadas a la API; el límite que Ghidra infiere para lectura se contrastó con el flujo de la rutina. [Raw Input en Windows](https://learn.microsoft.com/windows/win32/inputdev/about-raw-input)

Los perfiles exactos y sus valores dependen de los respaldos inspeccionados y de la referencia instalada. Los ensayos USB no enviaron teclas ni toques. La medición de latencia de entrada y la equivalencia de los perfiles quedan pendientes.
