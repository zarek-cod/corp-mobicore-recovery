# 03 · Análisis del instalador

| Campo | Resultado |
|---|---|
| Archivo | `CorpMobiCore-Setup-1.0.2-x64.exe` |
| Tamaño | 91.748.026 bytes |
| SHA-256 | `c40705b6d55dc307cbb3cdce057c8b8344fb554aeedcfee0655615b96abe6383` |
| Cargador | PE32, máquina `0x014c` x86. La aplicación principal contenida sí es PE32+ x64. |
| Metadatos Windows | `Corp. MobiCore Setup`, producto 1.0.2, archivo 1.0.2.0 |
| Firma | PowerShell devuelve `NotSigned`. REA observa un directorio de seguridad PE ausente. |
| Empaquetador | Inno Setup 6.7.0 Unicode. Marcador `Inno Setup Setup Data (6.7.0)` confirmado por lector de cabecera y prueba de extracción. |
| Compilador del cargador | Cadena Delphi for Win32 compiler version 36.0. Traza separada del ejecutable de escritorio. |

`innoextract --list`, `--test` y `--extract` se ejecutaron sobre la copia preservada. El listado contiene destinos `app`, `tmp` y directorios `localappdata\MobiCore` sin archivos. La extracción contiene 5.564 archivos en `app` y 30 en `tmp`. Los temporales son recursos de la interfaz del instalador, incluidos mapas de bits y tipografías.

Se cotejaron los 5.564 archivos de `app` con la instalación encontrada. Todos coinciden por SHA-256. La instalación contiene seis entradas adicionales, incluidos los dos archivos del desinstalador y cuatro archivos pequeños de Python identificados en el resumen. La extracción incluyó los binarios y recursos distribuidos. El listado de carga útil no reconstruye automáticamente las secciones de lógica del instalador ni su código Pascal original.

- [Listado Inno](../laboratory/static-analysis/inno-list.txt), [prueba de integridad](../laboratory/static-analysis/inno-test.txt) y [registro de extracción](../laboratory/static-analysis/inno-extract.txt).
- [Inventario de hashes por archivo](../laboratory/static-analysis/payload-sha256.csv) y [comparación con la instalación](../laboratory/static-analysis/payload-summary.json).
- [Certificados PE](../laboratory/rea/instalador-certificados.json) e [importaciones PE](../laboratory/rea/instalador-importaciones.json).
