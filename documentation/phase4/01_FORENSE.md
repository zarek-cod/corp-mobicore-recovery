# Recuperación forense incremental de Corp. MobiCore 1.0.2

Se localizaron dos instantáneas VSS accesibles en lectura con la cuenta actual. Ambas conservan el instalador original y tres ejecutables de referencia con los mismos SHA-256 que las copias activas. Una instantánea también conserva el JAR de cursor íntegro. La otra presenta una copia dañada de ese JAR. El examen de las dos instantáneas no recuperó fuentes propias ni símbolos de compilación.

## Instantáneas y catálogos

| Consulta | Resultado observado |
| --- | --- |
| `vssadmin list shadows /for=C:` y CIM | La primera consulta terminó con código 2 por privilegios. La segunda devolvió `0x80041014` al consultar `Win32_ShadowCopy`. |
| Enumeración de dispositivos visibles | `NtQueryDirectoryObject` leyó los nombres disponibles en `\Device` y `\GLOBAL??`. Ambas consultas devolvieron los mismos dos dispositivos. La lectura de rutas autorizadas del perfil, del instalador y de la extracción funcionó en ambos. |
| Cronología | Las dos vistas contienen el manifiesto de evidencia de fase 3 y carecen del primer informe de fase 4. La fecha exacta de creación sigue pendiente de un catálogo VSS accesible. |
| Registro `volsnap` | Los 20 eventos ID 33 más recientes consultados documentan expulsión de la copia más antigua para C:, del 23 de noviembre al 8 de diciembre de 2026 en UTC. |
| Windows Backup y File History | `wbadmin get versions` devolvió código −2. Las rutas locales previstas de imágenes y configuración de File History estaban ausentes. Los canales consultados de esos dos mecanismos no devolvieron eventos. |
| Diario NTFS | `fsutil usn queryjournal C:` confirmó un diario USN activo. `readjournal` devolvió acceso denegado. La búsqueda de registros eliminados y de contenido sectorial sigue pendiente. |

Las vistas VSS se leyeron por su nombre ya visible, mediante rutas `GLOBALROOT`. Las pruebas respetaron los permisos existentes de cada ruta. No se montaron volúmenes, cambiaron privilegios ni restauraron archivos sobre el disco. Un registro visible confirma que esa copia era accesible en la captura. La política observada de retención puede retirarla. [Comando VSS](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/vssadmin-list-shadows), [Catálogo Windows Backup](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-get-versions), [Diario USN](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/fsutil-usn)

## Archivos históricos comparados

Se contrastaron seis raíces del perfil en cada instantánea. Se enumeraron 346 331 entradas y se compararon tamaño y fecha de modificación antes de abrir los artefactos de texto y compilación que diferían o faltaban en el disco activo. Se examinaron 29 archivos de contenido y ocho directorios ZIP en ese diferencial. Un archivo superó el límite de lectura de 6 MiB. La búsqueda de nombres y anclas del producto produjo cuatro registros, dos copias de la misma publicación Recovery 0.2.0, un log reciente de ADB y el acceso directo de la aplicación. El acceso directo de la segunda instantánea es idéntico al activo por SHA-256. Su destino tiene el nombre `MobiCoreDesktop.exe` y carece de argumentos.

La comparación por SHA-256 de cinco artefactos conocidos en cada instantánea obtuvo nueve coincidencias. Las dos copias del instalador tienen SHA-256 `c40705b6d55dc307cbb3cdce057c8b8344fb554aeedcfee0655615b96abe6383`. En la instantánea 3, `mobicore-cursor.jar` conserva sus 62 035 bytes y tiene SHA-256 `69052c4ccd094ede63b9ade4084021ab90929814226a6b1e6898549b4e835736`. El lector ZIP rechazó el archivo completo. Diez bloques de 4 KiB contienen ceros donde la copia de referencia contiene datos. La extracción del prefijo recuperó 38 992 bytes DEX idénticos al canónico. Las copias íntegras validan ZIP y DEX, con SHA-256 del JAR `a5e1f3ceddd5f8c79a931c52b76db3dc13968697ce02854ec9d394e16b0eb0e3`. La copia dañada se preservó con su huella para mantener la trazabilidad.

## Procedencia de compilación

| Lenguaje | Evidencia contrastada |
| --- | --- |
| C++ | El diferencial no identificó PDB, OBJ, LIB, proyecto CMake ni fuentes propios. Se mantiene la relación por hash con los binarios originales de la distribución. |
| C# | Los ejecutables del Bridge en ambas instantáneas coinciden con el original NativeAOT. El catálogo PE de fase 3 carece de CodeView propio y conserva las entradas de depuración nativas tipo 13 y 20 en el Bridge. No apareció un proyecto `.csproj` ni un símbolo atribuible al Bridge en las raíces históricas. |
| Python | En el paquete original, los 3 129 archivos `.py` de `ios/python/sp` están indexados en 87 `RECORD` de distribuciones. Los otros 590 `.py` pertenecen al árbol `Lib`. El diferencial no localizó un módulo fuente atribuible al Sidecar. |
| Java | El JAR de cursor íntegro define 41 clases. Trece llevan el mismo identificador `r8-map-id-f1c6759…` en el campo `SourceFile`. Se contrastó ese identificador con los encabezados de 59 candidatos de mapping en cada vista, 177 lecturas entre el volumen activo y las dos instantáneas. El mapping correspondiente sigue sin localizarse. |

El [inventario de símbolos de la fase 3](../phase3/03_CODIGO_FUENTE_ORIGINAL.md) aporta el catálogo de PE, y el [análisis del DEX](../phase3/09_MOTOR_ANDROID_ORIGINAL.md) documenta la diferencia entre el transportador upstream y el JAR de cursor.

## Reproducción y evidencia

```powershell
$Evidence = 'D:/evidencia/mobicore/fase4'
py -3 tools/phase4/forensic_snapshot_inventory.py --output "$Evidence/vss.json"
py -3 tools/phase4/forensic_shadow_versions.py --inventory "$Evidence/vss.json" --root Desktop --root Documents --root Downloads --root source --exclude 'Desktop/PROYECTO IOS' --output "$Evidence/source-diff.json"
```

La ejecución real añadió el historial de VS Code y el directorio temporal del perfil. Los nombres de dispositivos dependen de la sesión. El lector diferencial omite archivos desconectados, puntos de reanálisis y rutas excluidas. Las discrepancias de tamaño y fecha son una criba. Los hashes de los artefactos conocidos son comprobaciones completas. Los resultados detallados están en `laboratory/phase4/forensic` del laboratorio privado, junto con `evidence-sha256.json`.
