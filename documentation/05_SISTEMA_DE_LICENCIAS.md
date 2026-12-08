# 05 · Sistema de licencias

El cliente contiene lógica nativa asociada al canje y al tratamiento de certificados. La evidencia más fuerte es que el código lee referencias a la operación de canje y a mensajes de guardado y firma inválida. No se restauró el emisor ni se completó una activación de la versión publicada.

| Punto | Evidencia y alcance |
|---|---|
| Entrada | La interfaz compilada contiene la máscara `MCORE-XXXX-XXXX-XXXX`. Las tablas de metaobjetos Qt declaran `activateLicenseKey`, `deactivateLicenseKey` y `licenseActivationFinished`. |
| Identidad del equipo | `copyHwidToClipboard` y `deviceHwidShort` aparecen en las tablas de la aplicación. La derivación exacta y sus tolerancias ante cambios de hardware siguen sin comprobarse. |
| Canje inicial | `/api/v1/licenses/redeem` está referenciado por código nativo. Hay importaciones `QNetworkAccessManager::post`, `get` y `put`. Disponibilidad, propiedad del backend y código del emisor pendientes de verificar. |
| Certificado | El código referencia mensajes diferentes para error de firma, expiración y fallo al guardar el certificado local. Se encontraron cadenas `Ed25519` y una referencia nativa a ese nombre. La unión del algoritmo con el verificador del certificado y el esquema exacto todavía requieren rastreo de llamadas. |
| Criptografía | `libcrypto-3-x64.dll` e importaciones EVP están presentes. Varias importaciones corresponden a derivación de claves. Esas importaciones por sí solas no prueban el algoritmo de la licencia. El cliente también importa DPAPI. |
| Persistencia y modo offline | El cliente incluye mensajes específicos sobre el certificado offline y su eliminación. El registro local observado demuestra persistencia de preferencias y estado del producto. No se identificó con certeza la ruta, el esquema ni la protección en disco del certificado, ni se comprobó una apertura offline tras un canje válido. |
| Administración | No apareció un ejecutable emisor ni un proyecto de administración en el paquete y el alcance revisado. El texto sobre revocación administrativa es evidencia del cliente para ese estado. |

Se revisaron nombres de archivo en Desktop, Documents, Downloads, OneDrive, `source` y `ProyectosWeb`, así como ubicaciones locales de la aplicación y nombres de 16 repositorios visibles desde la cuenta GitHub activa. La búsqueda no cubre otras cuentas, organizaciones privadas sin acceso, almacenamiento remoto sin conectar ni copias cifradas. Los valores de licencias y de identificadores de equipo no se volcaron.

## Acceso legítimo

1. **Usar un certificado legítimo existente.** Si aparece una copia válida emitida para el equipo correspondiente, restaurarla mediante el procedimiento autorizado del propietario. Hace falta recuperar el flujo de restauración previsto y comprobar el reinicio sin red con ese certificado.
2. **Recuperar el emisor original.** Buscar el repositorio de la API, la base de datos o respaldos de concesiones y la referencia a su almacén de claves de firma. La viabilidad depende de la continuidad de la clave pública confiada por 1.0.2 y de demostrar control sobre el servicio original.
3. **Emitir para una compilación propia de desarrollo.** Si el emisor original es irrecuperable, definir un comportamiento de desarrollo con claves de prueba de uso exclusivo en esa compilación. Para una futura publicación, disponer de un emisor independiente, migración de concesiones autorizadas y gestión de claves separada. La compilación de desarrollo requiere primero un cliente compilable.

Referencia en el paquete: [anclas estáticas de Desktop](../laboratory/static-analysis/desktop-feature-anchors.json) y [referencias de licencia](../laboratory/static-analysis/license-xrefs.tsv). No se contactó al servicio mencionado por el cliente.
