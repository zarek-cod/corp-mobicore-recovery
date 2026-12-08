# 11 · Contratos IPC observados

## Cadena de arranque y transporte

| Enlace | Confirmado en código o datos | Pendiente |
|---|---|---|
| Desktop → Bridge, inicio | Desktop registra el arranque del ejecutable, el PID y el rechazo cuando no dispone del contexto de autorización. Bridge lee `--parent-pid` antes de iniciar el motor y devuelve `0xC0000429` si falla su verificación. | Traza de una invocación válida del Desktop original y duración del ciclo de vida. |
| Bridge → Sidecar, inicio | Bridge construye el comando en `0x140027ae0` con la ruta del Sidecar, `--port`, `--hevc-port 0`, `--hz 500`, `--no-stream` y la ruta de log. `0x140030b80` crea el pipe y escribe la trama. Sidecar recibe un identificador numérico de HANDLE y lee el canal en `0x14000bb80`. | Captura de un inicio válido y confirmación dinámica de la herencia y permisos del HANDLE. |
| Desktop ↔ Bridge, comandos y estado | Desktop abre dos sockets UDP IPv4 en `0x141a78900`. Reserva `127.0.0.1:47811` para estado y conecta el socket de comandos a `127.0.0.1:47810`. Si falla la reserva, omite el inicio de la sesión táctil. Bridge usa estos valores predeterminados para `--listen` y `--status-port`, y `47800` para `--sidecar-port`. | Secuencia y contenidos de los datagramas, cierre y negociación en ejecución. |
| Bridge ↔ Sidecar, sesión | `sidecar-rx` y las tareas de toque y mantenimiento en Bridge, junto con campos como `sidecarAgeMs`, `sidecarErr` y `sidecarErrCode` presentes en los binarios. | Mensajes completos, enmarcado de sesión, IDs y versionado. |
| Windows ↔ iPhone, detección y confianza | Se abrió una sesión `lockdownd` real por USB a través de Apple Mobile Device Service y `usbmux` en `127.0.0.1:27015`. | Transporte original de vídeo, audio y acciones de entrada del producto. |

## Encuadre comprobado del inicio de Sidecar

Bridge recupera el búfer del estado de inicio en `0x140030810`. El escritor `0x140030b80` crea un pipe con `CreatePipe`, prepara la longitud de **cuatro bytes little-endian** seguida del cuerpo transformado y comprueba la escritura completa. Del lado Sidecar, `0x14000bb80` convierte un argumento a HANDLE, recoge esos cuatro bytes en una o varias llamadas a `ReadFile`, valida una longitud de **1–262.144 bytes** y lee el cuerpo. Este encuadre está comprobado estáticamente en ambos extremos del canal de arranque. El formato de los mensajes de control táctil sigue por verificar.

Los diagnósticos preservan los estados `sidecar_missing`, `sidecar_blocked`, `sidecar_exited` y `sidecar_unresponsive`. Bridge contiene las rutas de log `sidecar_stderr.log` y `bridge_trace.log`. Resultados de la observación sin argumentos y con aislamiento de red en [análisis de Bridge](05_ANALISIS_NATIVEAOT.md) y [análisis de Sidecar](08_SIDECAR_PYTHON.md).
