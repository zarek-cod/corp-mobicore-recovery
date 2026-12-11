# Corp. MobiCore 1.0.2

La [fase 8](documentation/phase8/README.md) verifica la transmisión USB real desde el iPhone, el arranque del Bridge y del Sidecar y la exportación de un perfil desde el editor original. Incluye el administrador gráfico independiente de licencias.

La [fase 7](documentation/phase7/README.md) verifica la ejecución del cliente original, documenta seis perfiles guardados y recupera dos diálogos QML del flujo de conexión.

La [fase 6](documentation/phase6/README.md) verifica código editable adicional de Bridge, Desktop, el cursor Android y el instalador. Recompila tres unidades QML más con coincidencia de bytecode normalizado.

La [fase 5](documentation/phase5/README.md) recupera cuerpos del motor original de entrada, perfiles, proyección iOS, cursor Android y asistente de instalación. Incluye diez unidades QML adicionales verificadas.

La [fase 4](documentation/phase4/README.md) continúa la recuperación de las fuentes originales con dos instantáneas VSS, 17 unidades QV4 adicionales verificadas tras recompilar y un reensamblado idéntico del Pascal Script del instalador.

La fase 3 investiga y preserva el cliente original 1.0.2. Reúne los [20 informes de fase 3](documentation/phase3/README.md), [la matriz de recuperación](documentation/phase3/19_MATRIZ_DE_RECUPERACION.md) y [tres módulos QML recuperados](recovered-source/phase3-qml).

Primera entrega de investigación técnica, 7 de diciembre de 2026. El paquete se extrajo por completo sin ejecutar el instalador. La aplicación de escritorio es un PE x64 con C++ y Qt Quick/QML 6.8.3. Se recuperaron recursos y unidades compiladas de la interfaz. El proyecto fuente editable y la activación legítima de la versión publicada siguen pendientes.

La fase 2 incorpora un cliente Qt reconstruido, una autoridad propia de desarrollo, pruebas y nuevas evidencias. [Proyecto de reconstrucción](reconstructed-source/README.md) · [Resultados de fase 2](documentation/12_FASE_2_AVANCES.md) · [Descargas para Windows x64](https://github.com/zarek-cod/corp-mobicore-recovery/releases/tag/recovery-v0.2.0)

Esta edición pública reúne los once informes, los scripts, el código descompilado de muestra, las 71 unidades QV4 y los recursos con procedencia comprobada. Incluye los binarios auxiliares seleccionados de la versión 1.0.2 con su [manifiesto SHA-256](artifacts/manifest.json). Su distribución y sus dependencias se detallan en [Alcance de la publicación](PUBLICACION.md).

## Informes

1. [Investigación inicial](documentation/01_INVESTIGACION_INICIAL.md)
2. [Herramientas instaladas](documentation/02_HERRAMIENTAS_INSTALADAS.md)
3. [Análisis del instalador](documentation/03_ANALISIS_DEL_INSTALADOR.md)
4. [Arquitectura original](documentation/04_ARQUITECTURA_ORIGINAL.md)
5. [Sistema de licencias](documentation/05_SISTEMA_DE_LICENCIAS.md)
6. [Repositorios identificados](documentation/06_REPOSITORIOS_IDENTIFICADOS.md)
7. [Código recuperado](documentation/07_CODIGO_RECUPERADO.md)
8. [Funcionalidades iOS y Android](documentation/08_FUNCIONALIDADES_IOS_ANDROID.md)
9. [Informe de seguridad](documentation/09_INFORME_DE_SEGURIDAD.md)
10. [Plan de reconstrucción](documentation/10_PLAN_DE_RECONSTRUCCION.md)
11. [Pruebas y resultados](documentation/11_PRUEBAS_Y_RESULTADOS.md)

## Evidencias

| Ruta | Contenido |
|---|---|
| `laboratory/static-analysis/` | Inventario SHA-256, registro de extracción y manifiestos de recursos |
| `laboratory/rea/` y `laboratory/ghidra/` | Evidencias PE, diagnóstico del proveedor, registros de análisis y pseudocódigo selectivo |
| `recovered-source/` | Recursos originales extraídos y unidades compiladas de Qt |
| `scripts/` | Reproducción del inventario, la extracción Qt y la exportación de evidencia de Ghidra |
| `artifacts/` y `notices/` | Binarios auxiliares verificables y avisos de licencias |

El SHA-256 del instalador es `c40705b6d55dc307cbb3cdce057c8b8344fb554aeedcfee0655615b96abe6383`.

[Captura de recursos recuperados](laboratory/static-analysis/captura-recursos.png).
