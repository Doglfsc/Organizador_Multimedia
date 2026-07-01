# Organizador de Fotos y Videos

Este repositorio contiene un conjunto de scripts en Python diseñados para organizar automáticamente tus colecciones de fotos y videos, así como para unificar carpetas de exportaciones de Google Takeout.

## Archivos del Repositorio

### 1. `organizador_fotos.py`
Este script clasifica y organiza archivos de imagen en diferentes categorías:
- **Duplicados**: Identifica fotos duplicadas usando su hash MD5.
- **WhatsApp**: Separa las imágenes enviadas a través de WhatsApp.
- **Screenshots**: Identifica capturas de pantalla.
- **Cámara**: Extrae los metadatos EXIF (usando Pillow) para agrupar las fotos por el año y mes en el que fueron tomadas.
- **Sin Clasificar**: Organiza el resto de las imágenes utilizando patrones de fecha en el nombre de archivo o la fecha de modificación del sistema.

**Uso:**
```bash
python organizador_fotos.py [ruta_origen] [ruta_destino]
```
Si no se proporcionan argumentos, el script te los pedirá interactivamente.

### 2. `organizador_videos.py`
Similar al organizador de fotos, pero enfocado a archivos de video (`.mp4`, `.mov`, `.avi`, etc.):
- **Duplicados**: Usa MD5 para hallar videos idénticos.
- **WhatsApp**: Detecta videos de WhatsApp por su nombre.
- **DJI / GoPro**: Agrupa los videos tomados por drones DJI o cámaras GoPro por año y mes.
- **Celular**: Identifica videos tomados con el móvil (ej. comienzan por `VID_` o `IMG_`).
- **Sin Clasificar**: Organiza videos restantes por año y mes usando fecha del archivo.

**Uso:**
```bash
python organizador_videos.py [ruta_origen] [ruta_destino]
```

### 3. `unificador_takeout.py`
Cuando descargas tus datos de Google Fotos a través de Google Takeout y se dividen en múltiples archivos `.zip`, al descomprimirlos obtienes varias carpetas separadas. Este script te permite unificar todas esas subcarpetas secundarias en un solo directorio base sin perder datos y renombrando en caso de conflicto por nombres idénticos pero diferente tamaño.

**Uso:**
```bash
python unificador_takeout.py [carpeta_base] [carpeta_secundaria_1] [carpeta_secundaria_2] ...
```
Por defecto, si no le pasas argumentos, utiliza unas rutas quemadas en el código que quizás debas adaptar a tu estructura local.

## Requisitos

El proyecto utiliza en su mayoría librerías estándar de Python (`os`, `shutil`, `hashlib`, `datetime`, `sys`, `re`), pero requiere `Pillow` para la lectura de metadatos EXIF de las fotografías.

### Instalación de dependencias

Puedes instalar los requisitos usando el archivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

O puedes instalar la librería manualmente:

```bash
pip install Pillow
```

*(Nota: el script `organizador_fotos.py` también intenta instalar `Pillow` automáticamente si detecta que no se encuentra).*

## Instrucciones de uso recomendadas

1. Asegúrate de tener Python 3 instalado en tu sistema.
2. Abre una terminal (o símbolo del sistema) en el directorio de este repositorio.
3. Instala las dependencias: `pip install -r requirements.txt`
4. Ejecuta el script que necesites según los pasos anteriores. ¡Es recomendable probar con copias de tus archivos o estar seguro de las rutas antes de proceder con tu biblioteca principal de fotos y videos!
