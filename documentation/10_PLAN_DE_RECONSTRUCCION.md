# 10 · Plan de recuperación y reconstrucción

| Orden | Trabajo | Entrega verificable |
|---|---|---|
| 1 | Agotar fuentes de recuperación originales. Correlacionar referencias de repositorios, respaldos de compilación, PDB, cachés de construcción y activos de CI privados autorizados. Resolver procedencia de imágenes, fuentes y avisos. | Árbol por componente con origen, versión y licencia respaldados. Lista de huecos de código propio. |
| 2 | Recuperar el contrato del cliente. Indexar metadatos QML, puntos de entrada del sistema e intercambios entre Desktop, puente y sidecar. Restaurar tipos de dominio, navegación y preferencias a partir de evidencia. | Diagrama de procesos y contratos, esquema de perfiles, conjunto de recursos y pruebas de compatibilidad de datos. |
| 3 | Levantar una base C++/Qt 6.8.3 sobre el Visual Studio y toolset existentes. Incorporar CMake con presets versionados y dependencias fijadas. Crear primero una compilación mínima que cargue los recursos recuperados. | Proyecto abrible en IDE y compilación desde un checkout limpio. |
| 4 | Recuperar las rutas de dispositivos. Android USB primero con ADB autorizado y el servidor de scrcpy identificado. iOS con el mecanismo de confianza del SO y sus componentes autorizados. Evaluar por separado pantalla, audio y entrada. | Pruebas físicas consentidas y resultados por plataforma, transporte, modelo y versión. |
| 5 | Restaurar acceso de propietario. Recuperar credenciales y emisor bajo control propio si existen. En su defecto desarrollar una autoridad independiente para el cliente recuperado y claves de prueba exclusivas de la compilación de desarrollo. | Pruebas con concesión válida, expirada, modificada y reinicio offline. Flujo de administración y respaldo bajo control del propietario. |
| 6 | Preparar CI y distribución. Ejecutar pruebas automáticas, generar catálogo de dependencias y reproducir el instalador con firma y avisos aplicables. | Artefacto x64 compilado desde cero, instrucciones de IDE, verificación de firma y pruebas de instalación/desinstalación. |

El diseño de la interfaz se mantiene como línea de comparación mediante su mapa de recursos, unidades compiladas y los activos recuperados. El código futuro se anotará con procedencia por módulo. Una ruta que aún dependa de un componente propietario o de archivos binarios históricos deberá tener condiciones y pruebas explícitas antes de redistribuirse.

Los primeros criterios funcionales son carga de la interfaz, detección de un Android autorizado, entrega de un fotograma, persistencia de un perfil, detección de un iPhone con confianza concedida y la activación legítima de una compilación de desarrollo. Las métricas de rendimiento se establecerán a partir de mediciones del laboratorio.
