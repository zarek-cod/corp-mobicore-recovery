# 06 · Dependencias y procedencia

El inventario de la extracción ampliada incluye 311 PE de tipo `.exe`, `.dll` y `.pyd`, de los cuales 195 tienen `FileVersion` declarado por Windows. Cada fila conserva ruta relativa, tamaño y SHA-256. Las 21 DLL Qt de nivel superior coinciden por hash con el SDK Qt `6.8.3/msvc2022_64`. [Repositorios de fase 3](../phase3/14_REPOSITORIOS_ORIGINALES.md)

| Componente | Identidad medida |
|---|---|
| Qt Base, Declarative y SVG | 6.8.3, coincidencia exacta del SDK para 21 DLL. |
| MSVC de aplicación | `msvcp140.dll`, `vcruntime140.dll` y variantes de nivel superior 14.44.35211.0. |
| MSVC del entorno iOS | `vcruntime140.dll` y `vcruntime140_1.dll` de `ios/python` 14.51.36247.0. |
| OpenSSL y libusb | OpenSSL 3.6.5 y libusb 1.0.30.12037, según metadatos PE. |
| FFmpeg | Marcador `n8.1.2-114db953a4` en los cuatro módulos. La procedencia exacta del compilador y de su configuración sigue pendiente. |
| CPython | `python315.dll` 3.15.2, SHA-256 `9862572fd449f32a62c1eaec2c6750a9c9fa512f4c9c2ea0e66776cf9212b7c2`. |
| Python iOS | pymobiledevice3 11.63.1 tiene módulos idénticos a la rueda oficial. PyAV 19.0.2 conserva metadatos en la distribución. Falta su código ejecutable de la rueda. [Comparación móvil](04_MOVIL.md) |
| scrcpy | 4.1, JAR del servidor original idéntico a la distribución oficial. Revisión embebida `fa57d7c6b47139797a8e103f87719740718887d4`. [Versión oficial](https://github.com/Genymobile/scrcpy/releases/tag/v4.1) |
| NativeAOT de Bridge | Formato y tablas nativas identificados. SDK y revisión de compilación exactos pendientes. [NativeAOT fase 3](../phase3/05_ANALISIS_NATIVEAOT.md) |
| Inno Setup | Instalador Unicode 6.7.0 y Pascal Script build 23. [Recuperación del instalador](05_INSTALADOR.md) |

El manifiesto `windows-dependencies.json` y los manifiestos móviles se conservan en `MI PROYECTO IOS/laboratory/phase4`, localmente. Se reutilizaron Java 21, Ghidra 12.1.4 y Qt 6.8.3. El análisis Pascal añadió IFPSTools.NET 2.0.5 (MIT) y binary-refinery 0.11.3 (BSD-3-Clause). El registro de integridad conserva hashes y versiones de las herramientas empleadas. [Fuente IFPSTools.NET](https://github.com/Wack0/IFPSTools.NET/tree/v2.0.5) · [binary-refinery 0.11.3](https://pypi.org/project/binary-refinery/0.11.3/)

```powershell
./tools/phase4/windows_dependencies.ps1 -Payload $payload -QtSdkBin $qtBin -Output $inventory
```
