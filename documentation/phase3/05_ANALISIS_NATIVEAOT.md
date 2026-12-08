# 05 · Bridge iOS NativeAOT

El PE original `MobiCoreIosBridge.exe` es AMD64, tiene entrada en RVA `0x238e28` y carece de cabecera CLI. El directorio `RTR` versión `10.1` contiene 34 entradas, entre ellas `FrozenObjectRegion` (206), `DehydratedData` (207) y el inicializador de módulo (213). El SHA-256 del artefacto examinado es `d3b21665695f67294074358808a5ef24be9faeb05b0219a8585ba821305781ab`. [Definiciones de las secciones de NativeAOT](https://source.dot.net/System.Private.CoreLib/src/runtime/src/coreclr/tools/Common/Internal/Runtime/ModuleHeaders.cs.html)

## Objetos y argumentos recuperados

La tabla 207 contiene comandos, datos y referencias relativas. La fase 3 reconstruyó en memoria **567.616 bytes** a partir de RVA `0x33b530` con el formato usado por el inicializador de .NET v10. En la región congelada de **127.264 bytes** se identificaron **1.765 objetos de cadena** por su puntero MethodTable común, longitud UTF-16 y terminador. Esto permitió relacionar referencias del código con cadenas completas, incluso donde una búsqueda lineal sobre el PE producía cadenas truncadas. Los objetos son datos originales del binario. Los nombres `BridgeOptions` y `BridgeEngine` son evidencia de metadatos y quedan pendientes la asignación completa de métodos y la recuperación de su fuente C#. [Inicializador de NativeAOT v10](https://github.com/dotnet/runtime/blob/v10.0.0/src/coreclr/nativeaot/Common/src/Internal/Runtime/CompilerHelpers/StartupCodeHelpers.cs), [Codificación de los comandos](https://github.com/dotnet/runtime/blob/v10.0.0/src/coreclr/tools/Common/Internal/Runtime/DehydratedData.cs)

| RVA de la cadena | Texto | Referencia nativa |
|---|---|---|
| `0x341078` | `--data` | Rutina de inicio `0x14001da50` |
| `0x3410a0` | `--listen` | Opción numérica en la rutina de inicio |
| `0x3410c8` | `--parent-pid` | Opción numérica consultada antes de arrancar BridgeEngine, valor predeterminado `0` |
| `0x3410f8` | `--port ` | Construcción de los argumentos del Sidecar en `0x140027ae0`. El espacio final es parte del objeto. |
| `0x341120` | `--sidecar-port` | Opción numérica copiada a los argumentos del Sidecar |
| `0x341158` | `--status-port` | Opción numérica de estado en la rutina de inicio |

## Retorno de arranque

En `0x14001da50` el puente lee `--parent-pid`, interpreta el número y llama al verificador de inicio en `0x140030fc0`. Si la verificación falla, la instrucción en `0x14001dd82` carga `0xC0000429` como retorno antes de construir opciones y arrancar el motor. El PE original dio ese mismo valor en **29 ms** al volver a lanzarlo sin argumentos en AppContainer. El camino identificado es código del puente. La observación no aporta evidencia de incompatibilidad con Windows ni de una DLL faltante en ese ensayo. [Nombre oficial del código NTSTATUS](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55)

## Reproducción local

`tools/phase3/ios_nativeaot_strings.py` recibe el PE y un destino JSON. Usa LIEF 0.17.5 y reutiliza el lector de directorios PE de la fase 2. Desde la raíz del repositorio, con un directorio local de evidencia ya creado, se pueden extraer las opciones de inicio.

```powershell
python tools/phase3/ios_nativeaot_strings.py artifacts/ios/MobiCoreIosBridge.exe .phase3-local/bridge-options.json --match '^--[a-z]'
```

`tools/phase3/IosFunctionEvidence.java` exporta contexto de instrucción, referencias, llamadas y pseudocódigo desde Ghidra. La primera pasada Headless 12.1.4 agotó 120 s en el análisis completo. La exportación dirigida completó las funciones de interés y permitió contrastar los operandos de las instrucciones con los objetos rehidratados. El inventario total de funciones y sus tipos sigue abierto.

Evidencia local en `laboratory/phase3/ios/` con `bridge-hydrated-strings.json`, `bridge-gates.txt`, `bridge-options-ipc.txt` y `bridge-no-args-appcontainer.json`.
