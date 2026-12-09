# Acceso original y recuperación forense incremental

La instalación registrada de Corp. MobiCore **1.0.2** conserva `MobiCoreDesktop.exe` de 41 744 896 bytes. Su SHA-256, `06830236a10b48eb7d560c7817453c57cf465963e708b647be40ceff4a83c4b1`, coincide con el ejecutable de la distribución original. La evidencia disponible aún no identifica una concesión válida, el emisor ni una copia administrativa que permita restaurar la activación de este ejecutable.

## Fuentes adicionales y cambios desde la fase 4

| Fuente | Resultado del 9 de diciembre de 2026 |
| --- | --- |
| Volúmenes y VSS | Un disco físico y C: como única unidad con letra. El segundo volumen NTFS corresponde a una partición de recuperación oculta de aproximadamente 2 GiB. La enumeración VSS devolvió los mismos dos nombres de dispositivo de la fase 4. Las ubicaciones previstas de Windows Backup y File History siguen ausentes. |
| Imágenes y respaldos | Se contrastaron metadatos de siete raíces propias con el cierre de fase 4. De 264 archivos comprimidos o de respaldo, ninguno tenía una fecha de modificación posterior. Se localizaron dos ISO cuyos nombres corresponden a medios de instalación de sistemas operativos. Las ubicaciones consultadas de discos virtuales estaban ausentes y no hay distribuciones WSL registradas para el usuario actual. |
| Índice de búsqueda de Windows | La consulta de nombres del producto devolvió 161 entradas, 36 fuera del espacio de trabajo. Ninguna de esas 36 era una fuente, PDB o archivo de emisor o despliegue identificado por nombre. Todas las rutas devueltas seguían presentes al comprobarlas. |
| GitHub propio | Se leyeron los 28 árboles de ramas y etiquetas alternativos a los árboles por defecto ya revisados, sin truncamientos. Se consultaron catálogos Actions en 17 repositorios, con 139 fichas en dos páginas y cero nombres asociados al producto. Se revisaron metadatos de siete publicaciones y el listado de gists. Los árboles o publicaciones con nombres del producto corresponden al trabajo de recuperación publicado. |
| Drive conectado | La búsqueda por nombre en la papelera de archivos propios y la búsqueda por tres anclas en el índice de contenido activo devolvieron cero resultados. Las consultas fueron de metadatos. |

La fase anterior comparó el contenido de las dos instantáneas visibles. Esta fase revisó cambios de inventario, fuentes de metadatos adicionales y referencias remotas alternas. Las consultas de nombres tienen alcance limitado a lo accesible e indexado. La lista de repositorios borrados de GitHub queda sin verificar. Su vista requiere una sesión de navegador y esta ejecución devolvió `The browser access host is unavailable`. [VSS y comparación de fase 4](../phase4/01_FORENSE.md), [Artefactos de Actions](https://docs.github.com/en/rest/actions/artifacts), [Repositorios eliminados de GitHub](https://docs.github.com/en/repositories/creating-and-managing-repositories/restoring-a-deleted-repository)

## Comprobación de acceso legítimo

Se inspeccionaron metadatos de ocho ubicaciones específicas de instalación y datos del producto, y nombres y tipos en ramas del registro propias de la aplicación. Los tres archivos de instalación con nombre asociado a licencia corresponden a avisos de distribución. Las rutas de datos y las ramas examinadas carecían de un objeto identificable como certificado de activación. Los contenidos de valores de licencia y almacenes de credenciales quedan fuera de la evidencia consultada.

La condición de aceptación sigue siendo una activación válida del cliente original, acreditada con una licencia o certificado emitido legítimamente para el equipo, o con el respaldo verificable de la infraestructura original bajo control del propietario. Sin uno de esos artefactos, se puede verificar la identidad del ejecutable instalado, pero su acceso permanece sin restablecer. [Evidencia del sistema de licencias](../phase3/10_SISTEMA_DE_LICENCIAS_ORIGINAL.md)

Los informes privados en `laboratory/phase5/forensic` conservan los metadatos, los resultados agregados, la identidad del binario instalado y el manifiesto SHA-256 de la revisión.
