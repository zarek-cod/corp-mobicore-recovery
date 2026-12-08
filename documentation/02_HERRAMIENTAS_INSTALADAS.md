# 02 · Herramientas instaladas

| Herramienta | Versión y ubicación | Licencia y función |
|---|---|---|
| REA MCP y CLI | `rea-agents@6.8.0`, registro de Codex existente y paquete en caché npm | MIT. Identidad, importaciones PE, certificados y vínculo con el motor Ghidra. |
| Ghidra | 12.1.4 PUBLIC, `C:\tools\ghidra_12.1.4_PUBLIC` | Apache-2.0, con avisos de terceros. Importación, análisis y pseudocódigo nativo. |
| Java JDK | Microsoft OpenJDK 21.0.13.0.2 x64, `C:\Program Files\Microsoft\jdk-21.0.13.21-hotspot` | GPL-2.0 con Classpath Exception para OpenJDK y avisos de terceros. Ejecuta Ghidra. |
| innoextract para Windows | 1.12-dev + `e561d8c`, `dependencies/tools/innoextract-win-670/` | Zlib. Listado, comprobación y extracción de paquetes hasta Inno 6.7.0. |
| Python | 3.14.7, instalación seleccionada por `python` | Licencia PSF. Scripts de inventario y recuperación de recursos. |
| pefile y Capstone | 2024.8.26 y 5.0.7, `dependencies/tools/python/` | MIT y BSD-3-Clause respectivamente. Parseo de PE y desensamblado limitado a llamadas de registro Qt. |
| Node.js y npm | 26.13.0 y 11.20.0, `C:\Program Files\nodejs` | Node.js MIT y npm Artistic-2.0, con avisos de terceros. Ejecutan y resuelven el paquete REA. |
| Git | 2.55.0.windows.3, `C:\Program Files\Git` | GPL-2.0 y avisos de la distribución. Verificación de referencias de upstream. |
| Visual Studio Community 2026 | 18.11.12306.390, `C:\Program Files\Microsoft Visual Studio\18\Community` | Términos de Microsoft. El componente de herramientas C++ x86/x64 está instalado según `vswhere`. |
| .NET SDK | 10.0.402 y 10.0.404, `C:\Program Files\dotnet\sdk` | Distribución de Microsoft .NET, principalmente MIT, con avisos por componente. Utilizable en una futura reconstrucción del puente. |
| Docker y WSL | Docker ausente del PATH. El lanzador `wsl.exe` informa que el subsistema no está instalado. | La extracción y el análisis estático se hicieron con herramientas nativas de Windows. |

Se contrastó el repositorio del paquete con `npm view rea-agents version repository.url license engines --json`. El proveedor publica la versión 7.0.0 en el registro consultado. Se conservó 6.8.0 porque la sesión y la configuración de Codex ya estaban alineadas con ella. Se reutilizó el JDK existente y se verificó la disponibilidad de Ghidra `12.1.4` desde REA. [Repositorio oficial REA](https://github.com/morluto/rea) · [Ghidra en Windows con REA](https://github.com/morluto/rea/blob/main/docs/providers/windows-ghidra-p0.md)

El primer análisis profundo de Desktop mediante MCP superó el límite de arranque de 330.000 ms. El instalador y Desktop sí se inspeccionaron con los lectores PE de REA. El análisis profundo se acotó a un ejecutable auxiliar y a funciones seleccionadas. Evidencias en [REA](../laboratory/rea/) y [Ghidra](../laboratory/ghidra/).

El ZIP de innoextract se obtuvo del repositorio del port para Windows. Su SHA-256 coincide con el digest publicado por GitHub. El [registro de procedencia](../laboratory/static-analysis/extractor-provenance.json) conserva el valor completo. La versión publicada en la página principal de innoextract declara compatibilidad hasta Inno 6.2.2. [Publicación del port 670](https://github.com/UserUnknownFactor/innoextract_win/releases/tag/670) · [innoextract](https://constexpr.org/innoextract/)
