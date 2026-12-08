# 01 · Investigación inicial

**Objeto.** Corp. MobiCore Desktop 1.0.2 para Windows. La entrada preservada es `original/CorpMobiCore-Setup-1.0.2-x64.exe`. La investigación incluye una comparación con la instalación preexistente en `C:\Program Files\Corp. MobiCore\MobiCore`.

| Pregunta | Resultado de la primera etapa |
|---|---|
| Tecnología | C++ nativo x64 y Qt 6.8.3, Qt Quick/QML compilado. iOS incluye un puente con indicios de .NET NativeAOT y un auxiliar con CPython embebido. |
| Extracción | 5.594 archivos, 298.234.301 bytes. Los 5.564 archivos de la sección `app` coinciden por SHA-256 con la instalación local. |
| Herramientas | REA MCP y CLI 6.8.0 activos. Ghidra 12.1.4 reutilizado. Innoextract con soporte para 6.7.0, pefile y Capstone instalados dentro del proyecto. |
| Recuperación | 95 registros RCC y 71 unidades compiladas QV4. El paquete contiene dependencias Python en texto fuente. No se encontró el árbol de compilación propio ni el texto de los 71 archivos QML/JS de escritorio. |
| Licencias | Evidencia estática de canje de licencia, HWID y certificado. La activación, validación offline y persistencia específica del certificado siguen sin una prueba integral. |
| Acceso | Vías disponibles con insumos distintos. Recuperar los activos originales del emisor o crear una compilación de desarrollo con su propia autoridad de firma en la siguiente fase. |
| Repositorios | El servidor incluido coincide por SHA-256 con scrcpy 4.1 oficial. También se identificaron Qt, AOSP, FFmpeg, OpenSSL, libusb, CPython y pymobiledevice3. La búsqueda local y los repositorios visibles en la cuenta GitHub activa no arrojaron el repositorio propio. |
| Android e iOS | Evidencia de componentes de vídeo, entrada, ADB, WinUSB y la pila iOS. La compatibilidad y las métricas en teléfonos requieren pruebas físicas autorizadas. |
| Shannon | Su flujo de pentesting autónomo sobre aplicaciones web y APIs no encaja con la investigación del PE. Hay indicios de red e IPC en el cliente. No se verificó un backend propio local con código disponible. |
| Reconstrucción | Mantener Qt/C++ como referencia inicial. Recuperar interfaces y contratos, compilar con dependencias fijadas y validar los flujos por separado. |

Las afirmaciones sobre elementos presentes se apoyan en hashes, importaciones, metadatos, recursos o código estático. Un menú, un texto de diagnóstico y una biblioteca incluida tienen distinto valor probatorio que una función observada durante una sesión. Véanse las matrices de [arquitectura](04_ARQUITECTURA_ORIGINAL.md), [licencias](05_SISTEMA_DE_LICENCIAS.md) y [funcionalidades](08_FUNCIONALIDADES_IOS_ANDROID.md).
