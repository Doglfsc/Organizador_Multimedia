import os
import shutil
import hashlib
from datetime import datetime
import sys

try:
    from PIL import Image, ExifTags
except ImportError:
    print("El módulo Pillow es necesario para leer los metadatos EXIF.")
    print("Instalándolo automáticamente...")
    os.system(f'"{sys.executable}" -m pip install Pillow')
    from PIL import Image, ExifTags

def calcular_md5(ruta_archivo):
    """Calcula el hash MD5 de un archivo por bloques."""
    hash_md5 = hashlib.md5()
    try:
        with open(ruta_archivo, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"Error al leer {ruta_archivo} para MD5: {e}")
        return None

def obtener_fecha_camara(ruta_archivo):
    """Obtiene la fecha de la foto a partir de los metadatos EXIF."""
    try:
        img = Image.open(ruta_archivo)
        exif_data = img._getexif()
        if not exif_data:
            return None
        
        # Buscar la etiqueta DateTimeOriginal o DateTime
        for tag_id, value in exif_data.items():
            tag = ExifTags.TAGS.get(tag_id, tag_id)
            if tag in ('DateTimeOriginal', 'DateTime'):
                # Formato EXIF típico: 'YYYY:MM:DD HH:MM:SS'
                try:
                    return datetime.strptime(str(value), "%Y:%m:%d %H:%M:%S")
                except ValueError:
                    continue
    except Exception:
        pass
    return None

def tiene_metadatos_camara(ruta_archivo):
    """Verifica si la imagen contiene metadatos EXIF que sugieran que fue tomada por una cámara."""
    try:
        img = Image.open(ruta_archivo)
        exif_data = img._getexif()
        if not exif_data:
            return False
            
        # Etiquetas comunes que añaden las cámaras (digitales o de smartphone)
        tags_camara = {'Make', 'Model', 'ISOSpeedRatings', 'FocalLength', 'ExposureTime'}
        for tag_id in exif_data.keys():
            tag = ExifTags.TAGS.get(tag_id, tag_id)
            if tag in tags_camara:
                return True
    except Exception:
        pass
    return False

def organizar_fotos(dir_origen, dir_destino=None):
    if not os.path.exists(dir_origen):
        print(f"La ruta de origen '{dir_origen}' no existe.")
        return

    dir_origen = os.path.abspath(dir_origen)
    if not dir_destino:
        dir_destino = dir_origen
    else:
        dir_destino = os.path.abspath(dir_destino)
    
    # Nombres de las categorías y carpetas en Windows
    carpeta_duplicados = os.path.join(dir_destino, 'Duplicados')
    carpeta_whatsapp = os.path.join(dir_destino, 'WhatsApp')
    carpeta_screenshots = os.path.join(dir_destino, 'Screenshots')
    carpeta_camara = os.path.join(dir_destino, 'Camara')
    carpeta_sin_clasificar = os.path.join(dir_destino, 'revisado_sin_Clasificar')
    
    hashes_vistos = set()
    archivos_procesados = 0
    extensiones_validas = {'.jpg', '.jpeg', '.png', '.heic', '.webp', '.bmp', '.gif'}

    print(f"\n--- Iniciando organización de FOTOS ---")
    print(f"Origen:  {dir_origen}")
    print(f"Destino: {dir_destino}\n")

    # Usar listdir para no meternos en recursión con las subcarpetas que vamos creando
    archivos = [f for f in os.listdir(dir_origen) if os.path.isfile(os.path.join(dir_origen, f))]

    for nombre_archivo in archivos:
        ruta_archivo = os.path.join(dir_origen, nombre_archivo)
        nombre_lower = nombre_archivo.lower()
        nombre_upper = nombre_archivo.upper()
        
        _, extension = os.path.splitext(nombre_lower)
        if extension not in extensiones_validas:
            continue
            
        archivos_procesados += 1

        # 1. Identificar Duplicados exactos (MD5)
        hash_archivo = calcular_md5(ruta_archivo)
        if hash_archivo:
            if hash_archivo in hashes_vistos:
                os.makedirs(carpeta_duplicados, exist_ok=True)
                ruta_destino = os.path.join(carpeta_duplicados, nombre_archivo)
                shutil.move(ruta_archivo, ruta_destino)
                print(f"[DUPLICADO] Movido: {nombre_archivo}")
                continue
            else:
                hashes_vistos.add(hash_archivo)
        
        # 2. Clasificar por origen 'WhatsApp'
        if "WA" in nombre_upper: 
            # El requerimiento especifica "si el nombre contiene WA"
            os.makedirs(carpeta_whatsapp, exist_ok=True)
            ruta_destino = os.path.join(carpeta_whatsapp, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[WHATSAPP] Movido: {nombre_archivo}")
            continue
            
        # 3. Clasificar por 'Screenshots' (capturas de pantalla)
        if "SCREENSHOT" in nombre_upper or "CAPTURA" in nombre_upper:
            os.makedirs(carpeta_screenshots, exist_ok=True)
            ruta_destino = os.path.join(carpeta_screenshots, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[SCREENSHOT] Movido: {nombre_archivo}")
            continue
            
        # 4. Clasificar por 'Camara' usando Metadatos EXIF
        if tiene_metadatos_camara(ruta_archivo):
            fecha_foto = obtener_fecha_camara(ruta_archivo)
            
            if fecha_foto:
                año = str(fecha_foto.year)
                mes = f"{fecha_foto.month:02d}"  # Asegura formato 01, 02, etc.
                subcarpeta_fecha = os.path.join(carpeta_camara, año, mes)
            else:
                # Si es cámara pero no logró rescatar la fecha
                subcarpeta_fecha = os.path.join(carpeta_camara, 'Sin Fecha')
                
            os.makedirs(subcarpeta_fecha, exist_ok=True)
            ruta_destino = os.path.join(subcarpeta_fecha, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            # Para mostrar el log de forma limpia
            carpeta_relativa = os.path.join('Camara', año, mes) if fecha_foto else os.path.join('Camara', 'Sin Fecha')
            print(f"[CAMARA] Movido a {carpeta_relativa}: {nombre_archivo}")
            continue
            
        # Si no cumple ninguna de las anteriores, lo movemos a la carpeta de no clasificados con organización por fecha
        import re
        sub_fecha = None
        # 1. Intentar obtener fecha del nombre
        match = re.search(r'(\d{4})(\d{2})(\d{2})', nombre_archivo)
        if match:
            try:
                a, m, _ = match.groups()
                if 2000 <= int(a) <= datetime.now().year and 1 <= int(m) <= 12:
                    sub_fecha = os.path.join(a, m.zfill(2))
            except Exception:
                pass
        
        # 2. Fallback a fecha del sistema
        if not sub_fecha:
            try:
                ts = os.path.getmtime(ruta_archivo)
                dt = datetime.fromtimestamp(ts)
                sub_fecha = os.path.join(str(dt.year), f"{dt.month:02d}")
            except Exception:
                sub_fecha = "Sin Fecha"

        carpeta_final = os.path.join(carpeta_sin_clasificar, sub_fecha)
        os.makedirs(carpeta_final, exist_ok=True)
        ruta_destino = os.path.join(carpeta_final, nombre_archivo)
        shutil.move(ruta_archivo, ruta_destino)
        print(f"[SIN CLASIFICAR] Movido a revisado_sin_Clasificar/{sub_fecha}: {nombre_archivo}")

    print("\n--- Proceso completado ---")
    print(f"Total de imágenes únicas procesadas en esta pasada: {archivos_procesados}")


if __name__ == "__main__":
    dir_origen = None
    dir_destino = None
    
    if len(sys.argv) > 1:
        dir_origen = sys.argv[1]
        if len(sys.argv) > 2:
            dir_destino = sys.argv[2]
    else:
        dir_origen = input("Ingresa la ruta de la carpeta de origen (ej. C:\\Fotos): ").strip()
        if not dir_origen:
            print("No se proporcionó ruta de origen. Saliendo.")
            sys.exit(0)
        
        dir_destino = input("Ingresa la ruta de la carpeta de destino [presiona Enter para usar la de origen]: ").strip()
        if not dir_destino:
            dir_destino = dir_origen
            
    organizar_fotos(dir_origen, dir_destino)
