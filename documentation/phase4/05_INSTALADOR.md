# 05 · Pascal del instalador original

`CompiledCode.bin` del instalador contiene 95 154 bytes, 64 tipos declarados, 79 globales y 182 registros de procedimiento. binary-refinery 0.11.3 desensambló 55 cuerpos internos y 11 671 instrucciones. El PE original y el IFPS extraído conservan sus SHA-256 de fase 3. [Inventario de origen](../phase3/16_RECUPERACION_INSTALADOR.md) · [Lector IFPS](https://binref.github.io/units/formats/ifps.html)

## Reensamblado verificado

Se compiló IFPSTools.NET 2.0.5 desde el commit `5c56d48f5d56da8ada888bff08de80058cf9d531` y se obtuvo un archivo de ensamblado editable. El primer reensamblado discrepó en siete bytes, todos en literales `TFONTSTYLES` de `PAINTLABEL` e `InitializeWizard`. El desensamblador escribe los bits de mayor a menor orden y el ensamblador lee el primer carácter como el bit menos significativo. El lector de fase 4 normaliza esos literales declarados como conjuntos y conserva los textos entrecomillados. La segunda comparación dio **0 bytes de diferencia** en los 95 154 bytes. SHA-256 de ambas copias, `2fceb304280ad16200bc1b2adbf784cad097a022a11fc9bbdfead3b8c9d01895`. [IFPSTools.NET 2.0.5](https://github.com/Wack0/IFPSTools.NET/tree/v2.0.5)

```powershell
& $ifpsdasm $copiedBytecode
python tools/phase4/ifps_recovery.py $bytecode $output --ifpstools-listing $listing
& $ifpsasm (Join-Path $output 'roundtrip-normalized.txt')
python tools/phase4/ifps_recovery.py $bytecode $output --reassembled $roundtrip
```

## Pascal editable

Se reconstruyeron la comprobación de caracteres de ruta, la selección de páginas del asistente y la decisión del acceso directo. Los dos últimos se expresan con el estado del asistente como entrada explícita. Los tres procedimientos compilan con el ISCC 6.7.0 oficial en un script de prueba con `/O-`. La prueba comprobó compilación, y la ejecución de la lógica del asistente completo queda pendiente. Se conservan el listado IFPS, el ensamblado byte a byte y los tres fragmentos Pascal. El ISS fuente completo y sus comentarios siguen sin localizar. [InstallerRules.pas](../../recovered-source/phase4-pascal/InstallerRules.pas)

La salida local está en `MI PROYECTO IOS/laboratory/phase4/installer`. El instalador de herramientas de Inno 6.7.0 tiene firma Authenticode válida de Pyrsys B.V. y SHA-256 `f45c7d68d1e660cf13877ec36738a5179ce72a33414f9959d35e99b68c52a697`. Se extrajo ISCC sin instalarlo en el sistema. [Descarga oficial de la versión 6.7.0](https://github.com/jrsoftware/issrc/releases/tag/is-6_7_0)
