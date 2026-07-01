import os
import shutil
import hashlib
import sys
import re
from datetime import datetime

def obtener_fecha_video(ruta_archivo, nombre_archivo):
    """Intenta extraer la fecha del video, primero buscando en el nombre y luego en la fecha del archivo."""
    # 1. Intentar parsear fechas comunes del nombre del archivo (ej: VID_20230512_...)
    match = re.search(r'(\d{4})(\d{2})(\d{2})', nombre_archivo)
    if match:
        try:
            año, mes, dia = match.groups()
            año_int, mes_int = int(año), int(mes)
            # Validación simple para asegurar que sea una fecha coherente
            if 2000 <= año_int <= datetime.now().year and 1 <= mes_int <= 12:
                return datetime(año_int, mes_int, int(dia))
        except ValueError:
            pass
            
    # 2. Fallback: Fecha de modificación del archivo en el sistema
    try:
        ts = os.path.getmtime(ruta_archivo)
        return datetime.fromtimestamp(ts)
    except Exception:
        return None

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

def organizar_videos(dir_origen, dir_destino=None):
    if not os.path.exists(dir_origen):
        print(f"La ruta de origen '{dir_origen}' no existe.")
        return

    dir_origen = os.path.abspath(dir_origen)
    if not dir_destino:
        dir_destino = dir_origen
    else:
        dir_destino = os.path.abspath(dir_destino)
    
    # Nombres de las categorías y carpetas
    carpeta_duplicados = os.path.join(dir_destino, 'Duplicados')
    carpeta_whatsapp = os.path.join(dir_destino, 'WhatsApp')
    carpeta_dji = os.path.join(dir_destino, 'DJI')
    carpeta_gopro = os.path.join(dir_destino, 'GoPro')
    carpeta_celular = os.path.join(dir_destino, 'Celular')
    carpeta_sin_clasificar = os.path.join(dir_destino, 'revisado_sin_Clasificar')
    
    hashes_vistos = set()
    archivos_procesados = 0
    # Extensiones comunes de video
    extensiones_validas = {'.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.3gp'}

    print(f"\n--- Iniciando organización de VIDEOS ---")
    print(f"Origen:  {dir_origen}")
    print(f"Destino: {dir_destino}\n")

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
        # Nota: En videos grandes esto puede tomar un poco más de tiempo.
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
        if "WA" in nombre_upper or "WHATSAPP" in nombre_upper: 
            os.makedirs(carpeta_whatsapp, exist_ok=True)
            ruta_destino = os.path.join(carpeta_whatsapp, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[WHATSAPP] Movido: {nombre_archivo}")
            continue
            
        # Obtener fecha para los siguientes dispositivos (equivalentes a 'Cámara')
        fecha_vid = obtener_fecha_video(ruta_archivo, nombre_archivo)
        if fecha_vid:
            sub_año_mes = os.path.join(str(fecha_vid.year), f"{fecha_vid.month:02d}")
        else:
            sub_año_mes = "Sin Fecha"

        # 3. Clasificar por 'DJI'
        if "DJI" in nombre_upper:
            carpeta_final = os.path.join(carpeta_dji, sub_año_mes)
            os.makedirs(carpeta_final, exist_ok=True)
            ruta_destino = os.path.join(carpeta_final, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[DJI] Movido a {sub_año_mes}: {nombre_archivo}")
            continue
            
        # 4. Clasificar por 'GoPro'
        if nombre_upper.startswith("GOPR") or nombre_upper.startswith("GH") or nombre_upper.startswith("GX") or "GOPRO" in nombre_upper:
            carpeta_final = os.path.join(carpeta_gopro, sub_año_mes)
            os.makedirs(carpeta_final, exist_ok=True)
            ruta_destino = os.path.join(carpeta_final, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[GOPRO] Movido a {sub_año_mes}: {nombre_archivo}")
            continue
            
        # 5. Clasificar por 'Celular'
        if nombre_upper.startswith("VID_") or nombre_upper.startswith("IMG_") or nombre_upper.startswith("PXL_"):
            carpeta_final = os.path.join(carpeta_celular, sub_año_mes)
            os.makedirs(carpeta_final, exist_ok=True)
            ruta_destino = os.path.join(carpeta_final, nombre_archivo)
            shutil.move(ruta_archivo, ruta_destino)
            print(f"[CELULAR] Movido a {sub_año_mes}: {nombre_archivo}")
            continue

        # 6. Si no cumple ninguna de las anteriores
        carpeta_final = os.path.join(carpeta_sin_clasificar, sub_año_mes)
        os.makedirs(carpeta_final, exist_ok=True)
        ruta_destino = os.path.join(carpeta_final, nombre_archivo)
        shutil.move(ruta_archivo, ruta_destino)
        print(f"[SIN CLASIFICAR] Movido a revisado_sin_Clasificar/{sub_año_mes}: {nombre_archivo}")

    print("\n--- Proceso completado ---")
    print(f"Total de videos únicos procesados en esta pasada: {archivos_procesados}")

if __name__ == "__main__":
    dir_origen = None
    dir_destino = None
    
    if len(sys.argv) > 1:
        dir_origen = sys.argv[1]
        if len(sys.argv) > 2:
            dir_destino = sys.argv[2]
    else:
        dir_origen = input("Ingresa la ruta de la carpeta de origen (ej. C:\\Videos): ").strip()
        if not dir_origen:
            print("No se proporcionó ruta de origen. Saliendo.")
            sys.exit(0)
        
        dir_destino = input("Ingresa la ruta de la carpeta de destino [presiona Enter para usar la de origen]: ").strip()
        if not dir_destino:
            dir_destino = dir_origen
            
    organizar_videos(dir_origen, dir_destino)
