# Activos originales localizados

El instalador `CorpMobiCore-Setup-1.0.2-x64.exe` tiene 91 748 026 bytes y SHA-256 `c40705b6d55dc307cbb3cdce057c8b8344fb554aeedcfee0655615b96abe6383`. La extracción de referencia identifica 5 564 archivos de aplicación y 30 temporales del instalador. Los 5 564 archivos de aplicación coinciden por SHA-256 con la referencia instalada. Hay seis rutas adicionales en la instalación de referencia, enumeradas por separado en el manifiesto. [Resumen del payload](../../laboratory/static-analysis/payload-summary.json)

| Archivo original | Bytes | SHA-256 |
| --- | ---: | --- |
| `MobiCoreDesktop.exe` | 41 744 896 | `06830236a10b48eb7d560c7817453c57cf465963e708b647be40ceff4a83c4b1` |
| `MobiCoreBenchmark.exe` | 168 960 | `f9d12de11d14a1d1d56122964972a00c8b781247ff1172eafe1d5bcf213719f0` |
| `MobiCoreUsbDriver.exe` | 6 749 696 | `25683a7eb360e0cbe8cc87264a0e50a2c111deb32ab9af75f1566e6f11a62869` |
| `ios/MobiCoreIosBridge.exe` | 3 443 200 | `d3b21665695f67294074358808a5ef24be9faeb05b0219a8585ba821305781ab` |
| `ios/sidecar/MobiCoreIosSidecar.exe` | 332 800 | `de07ef2e80113e0b82048f9cda8ab10ae3d9673b3ffa038ccf7495c1d2f27ca6` |
| `mobicore-cursor.jar` | 62 035 | `a5e1f3ceddd5f8c79a931c52b76db3dc13968697ce02854ec9d394e16b0eb0e3` |

El [manifiesto de hashes](../../laboratory/static-analysis/payload-sha256.csv) relaciona estos módulos con el resto del paquete, incluidas las dependencias Android e iOS. La [recuperación del instalador](16_RECUPERACION_INSTALADOR.md) mantiene la relación entre archivos, script generado de metadatos y bytecode Inno Setup conservado.

## Preferencias y datos históricos

Se identificó `HKCU\Software\MobiCore` con tres espacios de aplicación, once subclaves visitadas y 43 valores. Los tres tipos observados fueron cadenas, DWORD y cadenas múltiples. Los grupos de `Desktop` son coherentes con el almacenamiento nativo de `QSettings` en Windows. La observación de tipos no acredita la semántica de cada valor. [Qt QSettings](https://doc.qt.io/qt-6/qsettings.html)

| Grupo observado | Evidencia |
| --- | --- |
| `Desktop` | Preferencia de idioma y un grupo de ventana con geometría. |
| `Desktop/audio`, `Desktop/picture`, `Desktop/display` | Volumen y conservación de audio en el teléfono, ajustes de imagen y preferencias de presentación. |
| `Desktop/video` | Ocho preferencias, entre ellas `resolution`, `fps`, `bitrateMbps`, `codec` y `autoBitrate`. |
| `MobiCoreDesktop` | Grupos `deviceQuota`, `security` y `sysQuotaMirror`. El inventario registra su estructura y tipos. |
| `MobiCore` | Dos valores de tipo cadena. Su función permanece pendiente de validación. |

Las rutas locales propias de la aplicación contenían un registro de arranque y un registro de instalación del soporte Apple. Sus huellas, fechas y tamaños están en `original-products.json` y `preferences-metadata.json` del laboratorio privado, según el tipo de evidencia. La búsqueda actual no vinculó a 1.0.2 un perfil histórico de usuario, un archivo de mapeos, un historial de dispositivos exportable o una preferencia de conexión independiente. La presencia de controles de perfiles y mapeos en recursos Qt permite dirigir nuevas búsquedas del esquema. [Mapa de recursos Qt](../../laboratory/static-analysis/rcc-desktop.json)

Se exportaron 20 preferencias reconocidas de idioma, audio, presentación, imagen y video a `desktop-preferences.json`. El lector `tools/phase3/forensic_preferences.py` abre el registro en modo lectura, revisa los tipos y emplea una lista de campos observados. El inventario de configuración conserva tipos y grupos. Los datos de identidad del equipo y los registros completos quedan en el equipo de origen.

```powershell
py -3 tools/phase3/forensic_preferences.py --output 'D:/evidencia/mobicore/desktop-preferences.json'
```
