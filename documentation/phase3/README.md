# Fase 3 · Recuperación de Corp. MobiCore 1.0.2

El [resultado de la fase](20_RESULTADOS_FINALES.md) y la [matriz de recuperación](19_MATRIZ_DE_RECUPERACION.md) resumen qué se preservó, qué se verificó y qué queda pendiente. La rama parte de `recovery/phase-2-advanced` y conserva su historial.

| Área | Informes |
|---|---|
| Forense, originales y licenciamiento | [01 · Forense](01_RECUPERACION_FORENSE.md), [02 · Activos](02_ACTIVOS_ORIGINALES_LOCALIZADOS.md), [03 · Fuentes](03_CODIGO_FUENTE_ORIGINAL.md), [10 · Licencias](10_SISTEMA_DE_LICENCIAS_ORIGINAL.md) |
| Cliente Windows | [04 · C++](04_ANALISIS_CPP.md), [06 · QML](06_RECUPERACION_QML.md), [12 · Vídeo y audio](12_MOTOR_VIDEO.md), [13 · Entrada](13_MOTOR_ENTRADA.md), [15 · Visual](15_RECUPERACION_VISUAL.md) |
| Componentes móviles | [05 · NativeAOT](05_ANALISIS_NATIVEAOT.md), [07 · iOS](07_MOTOR_IOS_ORIGINAL.md), [08 · Sidecar](08_SIDECAR_PYTHON.md), [09 · Android](09_MOTOR_ANDROID_ORIGINAL.md), [11 · IPC](11_CONTRATOS_IPC.md) |
| Dependencias e instalador | [14 · Repositorios](14_REPOSITORIOS_ORIGINALES.md), [16 · Instalador](16_RECUPERACION_INSTALADOR.md) |
| Validación | [17 · Pruebas físicas](17_PRUEBAS_FISICAS.md), [18 · Rendimiento](18_RENDIMIENTO.md), [19 · Matriz](19_MATRIZ_DE_RECUPERACION.md), [20 · Resultado](20_RESULTADOS_FINALES.md) |

En el equipo del propietario, `MI PROYECTO IOS/original` conserva el instalador verificado. `laboratory/extracted` y `laboratory/installed-reference` son las referencias de aplicación. `laboratory/phase3` contiene los inventarios, exportaciones nativas, estructura QV4, análisis del DEX, extracción del instalador y trazas de iOS. `laboratory/phase3/forensic` contiene el inventario histórico y sus informes privados. Las dependencias de laboratorio están bajo `dependencies`. Los datos del equipo, preferencias y registros sensibles se conservan en esas ubicaciones locales.

Los lectores y comparadores de fase 3 se encuentran en [`tools/phase3`](../../tools/phase3). Los detalles de ejecución contra los originales están en los informes respectivos. En el entorno Python del laboratorio con `pefile` instalado se ejecutan las 11 pruebas de esta rama desde la raíz del repositorio.

```powershell
python -m unittest discover -s tests/phase3 -v
```
