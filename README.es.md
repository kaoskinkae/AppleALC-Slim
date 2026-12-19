# AppleALC Slim · Un códec, un layout

[🇬🇧 English](README.md) · 🇪🇸 Castellano

**Trabajo original** · [Acidanthera — AppleALC](https://github.com/acidanthera/AppleALC), [Lilu](https://github.com/acidanthera/Lilu) & [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK) · **Mirone** — [ALC887 layout 7 & PlatformsM](https://github.com/acidanthera/AppleALC/blob/ff01db21749271916d44605503499ceaa61d94b2/Resources/ALC887/Info.plist)  
**Método y capturas de referencia** · [5T33Z0 — Slimming AppleALC](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · [AppleALC Slim Builder](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC/AppleALC_Slim_Builder)  
**Vídeo y ejemplo práctico** · [Hackintosh España](https://www.youtube.com/watch?v=qc4vENYdiqw) · kaoskinkae

Esta guía sigue las dos modificaciones del vídeo. El [script](slim.py) aplica ambas en una copia nueva del código fuente y compila una versión local para Intel. Comprueba juntos el ID del códec y el layout.

## Empieza con tu propio códec

En macOS con Xcode completo configurado, Python 3, Git, curl, unzip e Internet, abre Terminal y ejecuta estos comandos una vez para descargar el proyecto e iniciar el asistente.

```bash
git clone https://github.com/kaoskinkae/AppleALC-Slim.git
cd AppleALC-Slim
python3 slim.py
```

Comprueba las sugerencias en **Hackintool → Sonido**. Si faltan datos, elige la carpeta de tu códec y el layout que ya te funciona. Cada compilación conserva una combinación. El ALC887 con layout 7 es el ejemplo que hemos medido.

**Para adaptar las imágenes a tu placa**, abre el Info.plist de tu propia carpeta en Resources. Busca tu Id en Layouts y Platforms y conserva los XML indicados por sus campos Path, sin el sufijo de compresión `.zlib`. En HDAConfigDefault usa el ID completo de tu códec y tu LayoutID. Si alguna coincidencia falta o se repite, el asistente se detiene. La compatibilidad depende de los recursos de esta versión de AppleALC. Solo se ha verificado la compilación del ejemplo.

[![Hackintosh España · Sliming AppleALC.kext](https://i.ytimg.com/vi/qc4vENYdiqw/hqdefault.jpg)](https://www.youtube.com/watch?v=qc4vENYdiqw)

## Tamaño medido de AppleALC.kext

**Reducción del 96,30 %** · 2.258.519 bytes ahorrados entre las dos partes.

| Versión | Ejecutable (bytes) | Info.plist (bytes) | Total (KB) | Ahorro en este paso (KB) |
| --- | ---: | ---: | ---: | ---: |
| Completa | 1.905.728 | 439.447 | 2.345,175 | — |
| A · Recursos | 83.008 | 439.447 | 522,455 | 1.822,720 |
| B · Recursos y pines | 83.008 | 3.648 | **86,656** | 435,799 |

Tres compilaciones locales de AppleALC 1.9.9 Release, Xcode 26.5, x86_64. Sumamos los bytes de los archivos sin comprimir (1 KB = 1.000 bytes). Comprueba el tuyo con `python3 report.py ruta/al/AppleALC.kext`. El tamaño por sí solo no permite deducir mejoras de sonido o de tiempo de arranque.

## 1 · Método manual · Ejemplo ALC887

Primero comprueba que funciona el audio con AppleALC completo. Abre [Hackintool](https://github.com/benbaker76/Hackintool) → Sonido y selecciona la fila Realtek integrada. Lee **Códec** y **ALC Layout ID**. El ID del controlador Intel y la lista de layouts disponibles son campos distintos.

| Hackintool | Ejemplo |
| --- | --- |
| Controlador | `0x8086A348` |
| Códec | Realtek ALC887 · `0x10EC0887` |
| ALC Layout ID | **7** |

Trabaja en una copia desechable de [estas fuentes](https://github.com/acidanthera/AppleALC/tree/ff01db21749271916d44605503499ceaa61d94b2). Las capturas de 5T33Z0 muestran las ubicaciones con otro códec. Sigue los valores del ALC887 que aparecen en el texto.

### A · Resources — [04:46](https://www.youtube.com/watch?v=qc4vENYdiqw&t=286s) · [07:02](https://www.youtube.com/watch?v=qc4vENYdiqw&t=422s)

**Para qué sirve** — Reduce el ejecutable al limitar los recursos de audio que se incorporan al compilar. El layout describe las entradas y salidas de audio. La plataforma aporta las rutas de señal que utilizan.

1. Conserva los archivos comunes, PinConfigs.kext y la carpeta ALC887. Elimina las carpetas de los demás códecs de la copia de trabajo.
2. Abre ALC887/Info.plist. Dentro de Files → Layouts y Files → Platforms conserva las entradas con Id 7. Comprueba ambos campos Path antes de quitar los XML sobrantes.
3. Conserva esta estructura. La compilación comprime los XML. El layout 7 utiliza **PlatformsM.xml**.

```text
Resources/
├── Controllers.plist
├── Kexts.plist
├── Vendors.plist
├── PinConfigs.kext/
└── ALC887/
    ├── Info.plist
    ├── layout7.xml
    └── PlatformsM.xml
```

**A1** · Localiza las carpetas de los códecs en Resources. Conserva tu códec y los archivos comunes.

![Resources](https://user-images.githubusercontent.com/76865553/174393266-55d3f7ff-9e97-46a0-bc8a-75c94c39eea5.png)

*Captura de referencia de [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · El códec de la imagen es distinto al del ejemplo.*

**A2** · En Files, comprueba los dos campos Path del Id 7 antes de borrar los XML sobrantes.

![Files · Layouts & Platforms](https://user-images.githubusercontent.com/76865553/174393502-7fe9556e-26f9-4c73-936a-3cc024db4741.png)

*Captura de referencia de [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · El códec de la imagen es distinto al del ejemplo.*

### B · PinConfigs.kext — [09:47](https://www.youtube.com/watch?v=qc4vENYdiqw&t=587s) · [11:11](https://www.youtube.com/watch?v=qc4vENYdiqw&t=671s)

**Para qué sirve** — Reduce el Info.plist final. Las configuraciones de pines contienen instrucciones para configurar las conexiones del códec según el layout de la placa. Varios códecs comparten el número 7. Al filtrar solo por layout quedan 17 entradas en esta revisión. Al cruzar ambos valores queda una.

1. Abre `Resources/PinConfigs.kext → Mostrar contenido del paquete → Contents/Info.plist`.
2. Busca `IOKitPersonalities → as.vit9696.AppleALC → HDAConfigDefault`.
3. Conserva el diccionario completo que coincide, incluidos ConfigData y los ajustes de reactivación. Detente si no hay una coincidencia única.

```text
Codec       Mirone - Realtek ALC887-VD
CodecID     283904135 (0x10EC0887)
LayoutID    7
```

**B1** · Abre el contenido de PinConfigs.kext para localizar Contents/Info.plist.

![PinConfigs.kext](https://user-images.githubusercontent.com/76865553/174393581-d361874f-4539-4407-b208-5eb505ee2d66.png)

*Captura de referencia de [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · El códec de la imagen es distinto al del ejemplo.*

**B2** · En HDAConfigDefault, busca juntos CodecID 283904135 y LayoutID 7.

![HDAConfigDefault](https://user-images.githubusercontent.com/76865553/174393627-6784074e-94fd-4cc7-aabc-6a18bb5bc4e8.png)

*Captura de referencia de [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · El códec de la imagen es distinto al del ejemplo.*

Para compilar a mano coloca MacKernelSDK y Lilu.kext DEBUG en la raíz del código de AppleALC. Desde esa carpeta ejecuta `xcodebuild -configuration Release -arch x86_64 CODE_SIGNING_ALLOWED=NO`. [▶ 12:56](https://www.youtube.com/watch?v=qc4vENYdiqw&t=776s)

## 2 · Compilación automática en Terminal

Para automatizarlo empieza aquí. El script descarga sus propias fuentes y hace las dos modificaciones. Necesitas macOS, Xcode completo ya configurado, Python 3, Git, curl, unzip y conexión a Internet.

Desde la carpeta del proyecto, vuelve a ejecutar `python3 slim.py` para otra combinación.

Contrasta las sugerencias de IORegistry con Hackintool. Pulsa Intro para aceptar cada valor correcto o escribe la carpeta del códec y el layout en decimal. La detección puede ser incompleta o reflejar otro controlador. El script se detiene si faltan recursos o hay varias coincidencias.

**Comando directo para este equipo después de clonar**

```bash
python3 slim.py --codec ALC887 --layout 7
```

```text
ALC887 0x10EC0887 layout 7 | 1 codec, 1 layout, 1 platform, 1 pin configuration
Verified final Info.plist: Mirone - Realtek ALC887-VD layout 7
```

Cada ejecución crea una carpeta nueva con AppleALC.kext y BUILD.txt. El kext conserva su nombre e identificador originales. El script revisa la lista final de pines y deja tu EFI intacta.

**Resultado** — El ZIP de GitHub contiene el código fuente. El comando genera en tu Mac un ZIP personalizado con el kext y BUILD.txt. En Finder, selecciona AppleALC.kext → Mostrar contenido del paquete → Contents → Info.plist y busca `AppleALCSlimDescription`. En este ejemplo indica `Realtek ALC887 only (0x10EC0887) - Layout ID 7 only`. La descripción añade 106 bytes al resultado de la tabla. El kext identificado ocupa 86.762 bytes.

> **Estado de la prueba** — Compilación y metadatos verificados para ALC887 con layout 7. Faltan pruebas de sonido y reactivación. Esta versión sigue necesitando Lilu y una instalación compatible de AppleHDA. No restaura AppleHDA en Tahoe. Prueba en una copia de la EFI con opción de recuperación. Carga una sola versión de AppleALC después de Lilu. Comprueba altavoces, auriculares, micrófono y salida del reposo. Recupera la versión completa si hace falta.

[AppleALC license](https://github.com/acidanthera/AppleALC/blob/ff01db21749271916d44605503499ceaa61d94b2/LICENSE.txt) · [Comparte tus resultados](https://github.com/kaoskinkae/AppleALC-Slim/issues)

[![kaoskinkae · Hackintosh España](https://raw.githubusercontent.com/kaoskinkae/kaoskinkae/main/assets/signature.svg)](https://www.youtube.com/watch?v=qc4vENYdiqw)
