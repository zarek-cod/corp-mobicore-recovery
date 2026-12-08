# 08 · Funcionalidades iOS y Android

| Función | Estado observado en el paquete | Límite de la evidencia |
|---|---|---|
| Detección Android por USB | Código y componentes presentes. `adb.exe`, DLL ADB y WinUSB. Hay mensajes de dispositivo offline y autorización. | Sin prueba de detección con un equipo conectado. |
| Pantalla y vídeo Android | Implementación en el servidor DEX de scrcpy. La aplicación Windows contiene referencias al servidor y a componentes de renderizado y vídeo. | No se comprobó negociación, recepción de fotogramas ni recuperación del flujo. |
| Android por Wi-Fi | Indicaciones de conexión ADB en textos y componentes presentes. | No se comprobó si MobiCore configura emparejamiento inalámbrico moderno o se limita a conectar un ADB previamente autorizado. |
| Entrada Android | Controlador scrcpy distribuido y JAR de cursor. La interfaz nativa expone mapeos y propiedades de entrada. | No se verificaron teclado, ratón, inyección en cada modo ni permisos efectivos. |
| Detección y emparejamiento iOS | Se distribuyen servicio Apple, drivers, puente, sidecar y pymobiledevice3. Se observan nombres `usbmuxd` y `lockdown`. | No se ejecutaron flujos de confianza, permisos, detección o emparejamiento con un iPhone. |
| Pantalla iOS | Señales de QuickTime, pila iOS e interfaz dedicada `IosConnectPanel`. La ruta de transporte exacta todavía no está suficientemente trazada. | Captura, audio, reproducción y compatibilidad por versión de iOS pendientes. |
| Entrada iOS | `IosKeymapEditor` y componentes de superposición están en el mapa de interfaz. | El editor no demuestra envío efectivo de eventos a iOS. Alcance de control sin confirmar. |
| Resolución, FPS y latencia | Nombres de preferencias persistidas, selector nativo y un ejecutable de benchmark. La interfaz menciona 2K y 120 FPS. | No hay medidas de latencia, FPS o formato negociado, ni matriz de modelos compatibles. |
| Perfiles y mapeos | La interfaz incluye biblioteca y editor, con señales de abrir, guardar y adaptar mapeos. La referencia instalada tiene claves de preferencias y carpetas de perfiles. | La sincronización y las importaciones/exportaciones no se probaron. |

No se clasificó una función como simulada basándose en su etiqueta. Para las filas parcialmente corroboradas se necesita trazar su invocación nativa o probarla en un dispositivo propio con autorización explícita del sistema operativo. No se ejecutaron herramientas de control contra ningún dispositivo. Véanse [anclas del cliente](../laboratory/static-analysis/desktop-feature-anchors.json) e [inventario](../laboratory/static-analysis/payload-sha256.csv).
