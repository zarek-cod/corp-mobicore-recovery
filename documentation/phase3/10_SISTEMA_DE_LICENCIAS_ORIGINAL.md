# Sistema de licencias original de Corp. MobiCore 1.0.2

El cliente 1.0.2 incluye su propia interfaz de activación, referencias nativas a canje y tratamiento de certificados. La restauración del acceso sigue pendiente. La evidencia disponible permite describir partes del cliente y buscar su infraestructura legítima.

| Componente | Evidencia del cliente |
| --- | --- |
| Activación | Formulario de licencia y metaobjetos Qt para `activateLicenseKey` y `licenseActivationFinished`. Las referencias nativas incluyen la ruta de canje del cliente. |
| Desactivación | Metaobjeto Qt `deactivateLicenseKey` y textos para retirar el certificado local. Su efecto contra el emisor no se verificó. |
| Identidad local | `deviceHwidShort` y `copyHwidToClipboard` en los metaobjetos. El registro de la instalación incluye grupos de seguridad y cuota. El esquema completo de identidad y sus valores quedan sin validar. |
| Certificado y expiración | Referencias nativas a firma inválida, certificado vencido y error de guardado, además de mensajes para el certificado offline. El esquema, ubicación exacta y comportamiento offline tras un canje válido están pendientes. |
| Dependencias | DPAPI y OpenSSL aparecen en las importaciones. Hay una referencia nativa a Ed25519. Falta demostrar su enlace con el verificador de certificados original y el uso de DPAPI en esa ruta. |

Las referencias y límites del análisis estático se conservan en [Sistema de licencias, evidencia inicial](../05_SISTEMA_DE_LICENCIAS.md) y [referencias nativas de licencia](../../laboratory/static-analysis/license-xrefs.tsv). El [inventario de preferencias](02_ACTIVOS_ORIGINALES_LOCALIZADOS.md#preferencias-y-datos-históricos) preserva la estructura observada de los grupos del registro.

## Infraestructura y condición verificable de restauración

La criba de repositorios, objetos Git no referenciados, copias locales, historial accesible y directorios de instalación no localizó el emisor, su backend, base de datos administrativa, certificados propios de recuperación, respaldo de despliegue o un almacén administrativo atribuible al propietario. Las consultas de infraestructura se limitaron a las fuentes de archivos y repositorios autorizados. [Alcance Git](03_CODIGO_FUENTE_ORIGINAL.md#evidencia-git)

La evidencia necesaria para restaurar acceso es un canje legítimo que el cliente original acepte, con una activación registrada y una segunda apertura offline validada en un entorno controlado. En esta fase no se verificó esa secuencia y no se ha recuperado la capacidad administrativa de emitir licencias para 1.0.2.
