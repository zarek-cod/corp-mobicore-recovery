# Fase 4 · Recuperación del código de Corp. MobiCore 1.0.2

La rama parte de [`recovery/phase-3-original-restoration`](../phase3/README.md). Los hashes de los ejecutables originales coinciden con el inventario previo. Esta fase recuperó contratos, estructuras y código editable a partir de esos artefactos y buscó los proyectos fuente en dos instantáneas VSS.

| Área | Resultado |
|---|---|
| [01 · Forense](01_FORENSE.md) | 346 331 entradas revisadas en dos instantáneas, y 9 de 10 copias históricas idénticas a los artefactos cotejados. |
| [02 · QML](02_QML.md) | 17 unidades adicionales coincidieron en la comparación normalizada. Otras 50 recompilan parcialmente y una conserva evidencia estructural. |
| [03 · C++](03_CPP.md) | 238 métodos y 132 propiedades tipados de seis clases. Se compiló el encabezado de contratos con C++20. |
| [04 · Móvil](04_MOVIL.md) | Nuevos metadatos de Bridge, dependencias Python comparadas con las ruedas originales y 41 clases de cursor Android reensambladas. |
| [05 · Instalador](05_INSTALADOR.md) | 95 154 bytes de IFPS reensamblados con SHA-256 idéntico y tres rutinas Pascal compiladas con Inno Setup 6.7.0. |
| [06 · Dependencias](06_DEPENDENCIAS.md) | 311 artefactos PE con SHA-256 y comparación de versiones. |

Los [20 módulos QML/JS con coincidencia normalizada](../../recovered-source/phase4-qml) mantienen sus rutas de recurso. Los resultados parciales y el manifiesto por unidad se preservan en `MI PROYECTO IOS/laboratory/phase4`. El manifiesto local `evidence-integrity.json` registra y verifica el SHA-256 de 51 archivos de evidencia. La [matriz JSON](recovery-matrix.json) usa denominadores comprobables por artefacto. Los proyectos propietarios completos y sus PDB siguen pendientes. El iPhone se validó por USB en fase 3. La nueva comprobación devolvió cero dispositivos conectados y queda pendiente una sesión física de vídeo, audio y entrada en el cliente original.

Los recuperadores están en [`tools/phase4`](../../tools/phase4). Pasaron 11 pruebas de fase 3 y 11 de fase 4. Con `pefile` y `binary-refinery` instalados, las suites se ejecutan desde la raíz del repositorio.

```powershell
python -m unittest discover -s tests/phase3 -v
python -m unittest discover -s tests/phase4 -v
```
