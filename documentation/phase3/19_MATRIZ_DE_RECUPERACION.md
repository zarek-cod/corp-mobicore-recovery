# 19 · Matriz de recuperación medida

El [manifiesto JSON](recovery-matrix.json) registra responsabilidad, binario, dependencias, fuentes, descompilación, reconstrucción, símbolos, artefactos, compilación, ejecución, equivalencias, pruebas y bloqueos por componente.

| Medición | Resultado | Denominador |
|---|---:|---|
| Archivos del inventario anterior que se confirman por SHA-256 | 5 594 / 5 594 (100 %) | Primera extracción. El segundo lector obtuvo 5 598 archivos. |
| Funciones nativas con fila en el índice actual | 34 925 / 34 925 (100 %) | Funciones que enumeró Ghidra en Desktop y Bridge. REA había reconocido 232 adicionales en el Bridge sin correspondencia individual. |
| Filas nativas con evidencia nominal o estructural específica | 1 057 / 34 925 (3,03 %) | Unión disjunta de meta-despacho Qt, entradas RTTI y nombres no genéricos del analizador. La categoría indica evidencia parcial. |
| Unidades compiladas de interfaz e idiomas identificadas | 71 / 71 (100 %) | Unidades QV4 del RCC de la aplicación. |
| Unidades con reconstrucción editable y recompilación verificada | 3 / 71 (4,23 %) | Tres módulos de diseño de la carga QV4. Se verificaron 146 propiedades. |
| DLL Qt 6.8.3 comparadas con el SDK | 21 / 21 (100 %) | DLL `Qt6*.dll` de nivel superior con contrapartida exacta. |
| Motor original verificado en ejecución con teléfono físico | 0 / 6 (0 %) | Tres recorridos, vídeo, audio e input, en cada plataforma móvil. La sesión Lockdown del iPhone verifica el transporte del host. |

La fracción de fuente original del producto queda indeterminada porque falta el universo original de proyectos y archivos. La integridad del instalador, la cobertura del índice y la verificación funcional miden resultados diferentes. La fase no asigna un porcentaje global.
