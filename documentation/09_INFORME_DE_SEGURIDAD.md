# 09 · Informe de seguridad

| Observación verificable | Implicación para la recuperación |
|---|---|
| El instalador y cinco ejecutables de MobiCore inspeccionados están sin firma Authenticode según Windows. | Se conserva un SHA-256 de referencia local. Para una futura entrega, la firma permite a Windows identificar al editor y comprobar integridad desde su publicación. |
| El servicio Apple Mobile Device, el catálogo Apple USB y la DLL CPython devuelven `Valid` en la comprobación de Windows. | La validación es por archivo. Los componentes de terceros tienen procedencia y condiciones de distribución propias. |
| El cliente incluye un canje de licencias HTTP, va acompañado de Qt Network y contiene importaciones de IPC y sockets. | Se desconoce el protocolo y el alcance real de escucha de los procesos, así como el entorno de la API. No se constató una exposición remota ni una vulnerabilidad explotable. |
| Hay dependencias con diferentes licencias y un aviso de Python que no coincide con la versión binaria. | Se puede crear un inventario de distribución preciso a partir de los hashes, metadatos y licencias extraídos. |

## Shannon

Shannon Lite es AGPL-3.0. Su arquitectura separa la orquestación de análisis, reconocimiento, validación por explotación e informes. La documentación describe ejecución de trabajadores en Docker, acceso al repositorio y conexión a la aplicación web o API durante una evaluación. También describe credenciales de proveedor de IA y distingue la oferta comercial. Se revisó su alcance técnico y documental. No se configuró la ejecución ofensiva ni se usó un proveedor de IA de pago. [README y arquitectura](https://github.com/KeygraphHQ/shannon/blob/main/README.md) · [Licencia](https://github.com/KeygraphHQ/shannon/blob/main/LICENSE)

En MobiCore se identificó un cliente HTTP y mecanismos de comunicación local. La importación de `QLocalServer::listen` no demuestra una API HTTP local. Tampoco apareció un árbol fuente de la API de licencias ni un servicio HTTP propio desplegado para esta investigación. El único servicio explícito en el paquete es de soporte Apple. La evaluación de un PE y sus recursos corresponde a REA, Ghidra e inspección estática. Si se recupera el código de un backend propio, se podrá revisar de forma defensiva su autenticación, validación de entradas, manejo de secretos y dependencias.

Se inspeccionaron archivos locales y documentación oficial. El instalador, ejecutables propios y controladores distribuidos no se ejecutaron. No se hicieron pruebas de intrusión ni llamadas a la API de licencias. No se modificaron las protecciones del sistema.
