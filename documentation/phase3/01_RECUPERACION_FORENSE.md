# Recuperación forense del original 1.0.2

El examen del 8 de diciembre de 2026 conservó el instalador, la referencia instalada y los datos locales mediante lecturas y registros de metadatos. Se localizaron archivos del instalador, preferencias del cliente y dos registros de instalación y arranque. La búsqueda no localizó el proyecto fuente, PDB propios ni una copia de la infraestructura de licencias.

## Búsqueda ejecutada

| Área | Cobertura y resultado |
| --- | --- |
| Sistema de archivos | 16 raíces accesibles y cinco rutas previstas ausentes. Incluye Escritorio, Documentos, Descargas, carpetas de desarrollo, OneDrive montado, temporales, VS Code y Visual Studio. Se enumeraron 220 476 entradas de archivo y se contrastaron 98 791 textos con cadenas del propio binario, en ASCII compatible y UTF-16LE. Se registraron 100 textos por encima del límite de 6 MiB. |
| Artefactos de compilación | El inventario clasificó 886 archivos por extensión PDB, 121 OBJ y 505 LIB en las raíces externas. La criba por nombre, texto y referencias de depuración no vinculó ninguno al proyecto original. |
| Comprimidos | Se leyeron 172 directorios ZIP y se listaron 102 RAR/7z, de estos 98 completamente y cuatro parcialmente. La única coincidencia de nombre y contenido de directorio fue el ZIP público de Recovery 0.2.0. |
| Historial de editores | El historial local y almacenamiento de VS Code, junto con datos disponibles de Visual Studio, entraron en el inventario. Las rutas previstas de historial de Cursor, VS Code Insiders y QtProject no estaban presentes en este equipo. |
| Historial de asistentes | Se inspeccionaron ocho registros accesibles de sesiones de herramientas de desarrollo. Cuatro contenían menciones del producto, todas dentro del período de recuperación. |
| Papelera | Se leyeron cuatro índices de la papelera de la cuenta actual. Sus rutas originales carecían de coincidencias con el producto. |
| Git y nube | Los resultados de repositorios, objetos Git y búsquedas conectadas están en [Código fuente original](03_CODIGO_FUENTE_ORIGINAL.md). |

Las tres coincidencias de la criba externa correspondieron a dos registros del mismo ZIP de Recovery 0.2.0, por nombre y entradas, y un `adb.log` reciente. El log registra actividad de ejecución y carece de fuente del producto. La segunda pasada cruzó tamaños con el instalador y los binarios propios para identificar posibles copias renombradas. Se calcularon SHA-256 para 60 candidatos de igual tamaño, sin coincidencias. Se excluyó de estas cribas la carpeta actual del laboratorio para evitar contar nuevamente copias extraídas, código reconstruido y notas de investigación.

## Disco y copias

La sesión expuso un solo volumen montado y un solo dispositivo físico. `vssadmin list shadows /for=C:` requirió privilegios elevados y la consulta CIM devolvió `0x80041014`. La disponibilidad de instantáneas y de versiones anteriores permanece indeterminada. La ruta examinada de File History estaba ausente. [Referencia de VSS](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/vssadmin-list-shadows)

Windows permite notificaciones TRIM en NTFS según `fsutil behavior query DisableDeleteNotify`. Ese ajuste describe el sistema y no establece si un bloque concreto fue descartado. Esta sesión carecía de una imagen forense verificada y un destino físico independiente. La adquisición sectorial, el análisis de MFT sin asignar y la búsqueda de archivos eliminados quedaron pendientes. El descarte, sobrescritura, cifrado y pérdida de metadatos solo se pueden evaluar para una fuente concreta una vez identificada. [Windows File Recovery](https://support.microsoft.com/en-us/windows/experience/backup-recovery/windows-file-recovery)

## Reproducción

```powershell
$Tool = 'tools/phase3/forensic_inventory.py'
$Evidence = 'D:/evidencia/mobicore'
py -3 $Tool --root "$env:USERPROFILE/Documents" --root "$env:USERPROFILE/Downloads" --git-root . --output "$Evidence/inventory.json"
py -3 $Tool --archives-from "$Evidence/inventory.json" --output "$Evidence/archive-listings.json"
git fsck --full --no-reflogs --unreachable
```

El inventario lee archivos existentes, omite puntos de reanálisis y directorios de dependencias, y guarda nombres de anclas, hashes cuando hay coincidencia textual y metadatos de artefactos. La clasificación de archivos poco específicos requiere revisar procedencia, formato y correspondencia con el ejecutable. Las ejecuciones de esta fase guardaron los informes de sistema de archivos, comprimidos, papelera, repositorios, historial y huellas en `laboratory/phase3/forensic` del laboratorio privado. `evidence-sha256.json` registra las huellas de los 14 informes. Las rutas de evidencia del comando son parámetros de ejemplo. [Git fsck](https://git-scm.com/docs/git-fsck)
