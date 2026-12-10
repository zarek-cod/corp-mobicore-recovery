# CORP. MOBICORE LICENSE MANAGER PRO

Administrador local por línea de comandos, con SQLite y firmas Ed25519. Los certificados tienen audiencia `corp-mobicore-license-manager-pro/v1`. Una futura compilación debe incorporar la clave pública de su propia autoridad y llamar al verificador. La activación del ejecutable distribuido de MobiCore 1.0.2 queda bajo su emisor original.

## Operación local

Desde la raíz del repositorio, con Python 3.12 y `cryptography` 46.0.5, elegir una ruta privada para el almacén. La frase de paso se recoge interactivamente y el almacén conserva la clave privada cifrada.

```powershell
$manager = 'tools/phase7/license_manager_pro.py'
$db = "$env:LOCALAPPDATA/CorpMobiCoreLicenseManagerPro/authority.db"
python $manager --store $db --help
python $manager --store $db new-authority 'Autoridad de desarrollo'
python $manager --store $db add-client 'Cliente de prueba'
python $manager --store $db inventory
```

`add-device` registra el identificador SHA-256 generado para el dispositivo por la futura compilación. `issue` admite `--preset day`, `week`, `month` (30 días), `year` (365 días) o `perpetual`, y `--days` acepta duración personalizada. `renew` emite un certificado nuevo y revoca el anterior en la misma transacción. `revoke` registra la revocación local.

`export` e `import` intercambian certificados de autoridades conocidas por el almacén. `verify` verifica audiencia, firma, dispositivo, vigencia y revocación local. `trust-key` exporta la clave pública. `history` muestra la auditoría e `inventory` lista autoridades, clientes y dispositivos. `backup` genera una copia coherente de SQLite en un volumen con enlaces duros, como NTFS. Para restaurar el almacén, usar la copia con `--store` y la frase de paso correspondiente.

La verificación offline puede comprobar la firma, la vigencia y las revocaciones que la futura compilación ya tenga disponibles. Sigue pendiente definir su distribución a los clientes. Las pruebas automatizadas cubren emisión, renovación, expiración, firma alterada, dispositivo incorrecto, revocación y restauración del respaldo. [Herramienta](../../tools/phase7/license_manager_pro.py) · [Pruebas](../../tests/phase7/test_authority_and_profiles.py)
