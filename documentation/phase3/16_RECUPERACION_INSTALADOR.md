# 16 · Instalador original 1.0.2

Las dos copias `CorpMobiCore-Setup-1.0.2-x64.exe` tienen 91 748 026 bytes y SHA-256 `c40705b6d55dc307cbb3cdce057c8b8344fb554aeedcfee0655615b96abe6383`. Se extrajo una copia de solo lectura con innounp 2.71.4. El lector identificó Inno Setup 6.7.0 Unicode, LZMA2, ruta `{autopf}\Corp. MobiCore`, modo x64 compatible y mínimo registrado de Windows 7 SP1. Este último dato viene del instalador y nunca se probó como requisito suficiente para el Desktop. [Historial Inno Setup 6](https://jrsoftware.org/files/is6-whatsnew.htm) · [innounp 2.71.4](https://github.com/jrathlev/InnoUnpacker-Windows-GUI/releases/tag/ui_2_2_14)

| Artefacto preservado | Evidencia |
|---|---|
| Payload | 5 598 archivos en `{app}` y `{tmp}`. Coincidencia de SHA-256 y tamaño para los 5 594 anteriores. Aparecieron cuatro archivos de dependencias Python adicionales. Se extrajeron 5 568 archivos de aplicación y 30 temporales. |
| `install_script.iss` generado | 945 223 bytes y SHA-256 `98cb10365b340d45dbe42d00fbb26905a805b65e9b2d5d4dc48343f5322c2d1e`. Conserva las tablas de alta y baja del encabezado y marca la generación por innounp. |
| `[Code]` compilado, `embedded/CompiledCode.bin` | 95 154 bytes y SHA-256 `2fceb304280ad16200bc1b2adbf784cad097a022a11fc9bbdfead3b8c9d01895`. El encabezado IFPS build 23 declara 64 tipos, 182 procedimientos y 79 globales. [Estructura TPSHeader](https://docs.rs/pascalscript/latest/pascalscript/header/index.html) |
| Recursos de instalación | Imágenes de asistente, stub `english.isl`, mapa de iconos PE y 30 temporales de la interfaz, incluidas imágenes y tipografías. |
| Referencia de desinstalación | `unins000.exe` de 4 457 218 bytes y `unins000.dat` de 2 769 624 bytes. La cabecera indica `Inno Setup Uninstall Log (b) 64-bit`. SHA-256 del DAT `990216a6cf3db49bb6fc0ae0e6a1792ac0806d969915144c175788d64b345146`. |

El recuento 5 603 de innounp incluye 5 598 archivos del payload, cuatro internos y el ISS que genera. Las tablas del ISS contienen 19 entradas `[Dirs]`, 10 `[Registry]`, cinco `[Icons]`, una `[Tasks]`, 20 `[InstallDelete]` y dos `[UninstallDelete]`. Hay accesos al Desktop, al asistente USB y al desinstalador. El acceso de escritorio depende de `ShouldCreateDesktopShortcut`. La actualización tiene reglas de limpieza para archivos antiguos del stack iOS y Android. La desinstalación incluye limpieza de caché y logs en el perfil. La presencia de estos artefactos no verifica la instalación de servicios o controladores en tiempo de ejecución.

El compilado IFPS se conserva íntegro. El ISS que falta incluye la fuente editable de `[Code]`, macros y cualquier lógica que el extractor no pueda representar. Esta fase no ejecutó ni desinstaló el programa en el host, y la recompilación equivalente queda pendiente.

```powershell
& $innounp -x -b -n -m -q -o -u "-d$extraction" $installer
python tools/phase3/installer_inventory.py $installer $firstExtraction $extraction $inventory
```

El ZIP oficial de innounp usado tiene SHA-256 `078ddb005aa17e669f0b5545980bff92200f7401418174172dca0d75f9e5d8f0`. Los archivos, comandos y hashes por entrada están en `laboratory/phase3/installer` local. El archivo de código compilado y la tabla extraída permanecen junto a esa evidencia.
