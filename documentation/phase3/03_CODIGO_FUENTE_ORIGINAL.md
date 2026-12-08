# Código fuente original de Corp. MobiCore 1.0.2

No se localizó una copia verificable del código original C++, C#, del script fuente del sidecar, ni del proyecto Inno Setup. El laboratorio conserva ejecutables, recursos Qt, bytecode y dependencias para continuar la recuperación. Estos materiales permiten recuperar nombres, contratos y comportamiento de partes concretas. Una compilación del proyecto original sigue pendiente.

## Evidencia Git

| Verificación | Resultado |
| --- | --- |
| Repositorio Recovery local | Cinco refs y cinco commits visibles mediante refs y reflogs al momento de la captura, un worktree, cero stashes y cero objetos no referenciados. El historial visible empieza con la publicación del trabajo de recuperación. |
| Otros repositorios locales | Se revisaron doce clones de directorios de desarrollo, con 1 970 commits alcanzables desde refs o reflogs. Cero coincidencias en rutas históricas, en diffs de código o configuración y en 727 blobs no referenciados de hasta 2 MiB. |
| GitHub autorizado | La API enumeró 17 repositorios propios. Se inspeccionaron 16 árboles por defecto completos y uno no estuvo disponible. La API informa tamaño cero para ese repositorio. Solo el repositorio de Recovery presentó rutas asociadas al producto. Tres búsquedas de anclas en el índice no devolvieron coincidencias. |
| CI y publicaciones | El repositorio Recovery tenía cero ejecuciones y cero artefactos de Actions. El tag y la publicación encontrados documentan Recovery 0.2.0. |
| Google Drive y OneDrive | La búsqueda de nombres en la cuenta de Drive conectada devolvió cero resultados para el producto. Se incluyó el directorio OneDrive visible en la búsqueda local. |

Se usaron `git rev-list --all --reflog`, `git log --all --reflog --name-only`, `git stash list`, `git worktree list --porcelain` y `git fsck --full --no-reflogs --unreachable`. La criba de cambios de contenido empleó `git log --all --reflog --no-ext-diff --no-textconv -G` con las anclas y extensiones de código, configuración y compilación. Los árboles remotos y el índice de código solo cubren el alcance accesible de esas consultas. El historial de otras cuentas, ramas remotas fuera del índice, respaldos previos y objetos Git eliminados permanecen sin verificar. [Git fsck](https://git-scm.com/docs/git-fsck), [REST API de árboles GitHub](https://docs.github.com/en/rest/git/trees)

## Símbolos de la distribución

Se leyeron con `pefile` los directorios de depuración de los 311 EXE, DLL y PYD del payload, con cero errores de lectura. Se contabilizaron 195 entradas CodeView en dependencias y 182 nombres PDB RSDS distintos. Los cinco ejecutables propios inspeccionados carecen de registros CodeView, RSDS y símbolos COFF. `MobiCoreIosBridge.exe` conserva entradas de tipo 13 y 20, de 1 156 y cuatro bytes respectivamente. La inspección no obtuvo una ruta de compilación ni un GUID de PDB propio de estos ejecutables. [Especificación PE/COFF](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)

El catálogo privado `pe-symbol-catalog.json` permite comparar nombres e identificadores de depuración de dependencias. Para asociar futuros símbolos con la distribución se requiere coincidencia de identidad y versión del artefacto. Los componentes externos recuperados con su propia procedencia están en [Repositorios originales](14_REPOSITORIOS_ORIGINALES.md).

```powershell
py -3 tools/phase3/forensic_pe_symbols.py $OriginalPayload --output 'D:/evidencia/mobicore/pe-symbol-catalog.json'
```

El comando usa el módulo `pefile` y recibe en `$OriginalPayload` la ruta a la extracción de referencia.
