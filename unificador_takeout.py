import os
import shutil
import sys

def unificar_directorios(dir_base, dirs_secundarios):
    if not os.path.exists(dir_base):
        print(f"Error: La carpeta base '{dir_base}' no existe.")
        print("Asegúrate de ejecutar el script en el mismo directorio donde se encuentran las carpetas o proporciona la ruta completa.")
        return

    dir_base = os.path.abspath(dir_base)
    
    archivos_movidos = 0
    archivos_existentes = 0
    errores = 0

    print(f"--- Iniciando unificación de directorios Takeout ---")
    print(f"Directorio Base: {dir_base}")

    for dir_sec in dirs_secundarios:
        if not os.path.exists(dir_sec):
            print(f"Advertencia: La carpeta secundaria '{dir_sec}' no existe. Saltando...")
            continue
            
        dir_sec = os.path.abspath(dir_sec)
        print(f"\nProcesando carpeta secundaria: {dir_sec}")
        
        for root, dirs, files in os.walk(dir_sec):
            # Ruta relativa desde la carpeta secundaria
            ruta_relativa = os.path.relpath(root, dir_sec)
            
            # Ruta de destino correspondiente en la carpeta base
            if ruta_relativa == '.':
                dir_destino = dir_base
            else:
                dir_destino = os.path.join(dir_base, ruta_relativa)
                
            # Crear los directorios en el destino si no existen
            os.makedirs(dir_destino, exist_ok=True)
            
            for file in files:
                ruta_origen_archivo = os.path.join(root, file)
                ruta_destino_archivo = os.path.join(dir_destino, file)
                
                # Mover el archivo si no existe en el destino
                if not os.path.exists(ruta_destino_archivo):
                    try:
                        shutil.move(ruta_origen_archivo, ruta_destino_archivo)
                        archivos_movidos += 1
                        print(f"Movido: {os.path.join(ruta_relativa, file)}")
                    except Exception as e:
                        print(f"Error al mover {ruta_origen_archivo}: {e}")
                        errores += 1
                else:
                    # El archivo ya existe, comprobamos si son de diferente tamaño para no perder datos
                    if os.path.getsize(ruta_origen_archivo) != os.path.getsize(ruta_destino_archivo):
                        # Si tienen distinto tamaño, le cambiamos el nombre para conservarlo
                        nombre, ext = os.path.splitext(file)
                        nuevo_nombre = f"{nombre}_copia{ext}"
                        nueva_ruta_destino = os.path.join(dir_destino, nuevo_nombre)
                        try:
                            shutil.move(ruta_origen_archivo, nueva_ruta_destino)
                            archivos_movidos += 1
                            print(f"Movido con nuevo nombre (diferente tamaño): {os.path.join(ruta_relativa, nuevo_nombre)}")
                        except Exception as e:
                            print(f"Error al mover {ruta_origen_archivo}: {e}")
                            errores += 1
                    else:
                        print(f"Saltado (ya existe idéntico): {os.path.join(ruta_relativa, file)}")
                        archivos_existentes += 1
                    
    print("\n--- Proceso de unificación completado ---")
    print(f"Archivos movidos con éxito: {archivos_movidos}")
    print(f"Archivos saltados (ya existían en la base): {archivos_existentes}")
    print(f"Errores encontrados: {errores}")


if __name__ == "__main__":
    # Nombres de las carpetas según lo solicitado
    carpeta_base = "F:\\Google Fotos\\takeout-20260609T021638Z-3-001\\Takeout\\Google\xa0Fotos"
    carpetas_secundarias = [
        "F:\\Google Fotos\\takeout-20260609T021638Z-3-002\\Takeout\\Google\xa0Fotos",
        "F:\\Google Fotos\\takeout-20260609T021638Z-3-003\\Takeout\\Google\xa0Fotos"
    ]
    
    # Comprobar si se proporcionan por argumento de línea de comandos
    if len(sys.argv) > 1:
        carpeta_base = sys.argv[1]
        carpetas_secundarias = sys.argv[2:]
        print("Usando carpetas proporcionadas por línea de comandos.")
    else:
        print("Usando carpetas predeterminadas (Takeout...).")
        
    unificar_directorios(carpeta_base, carpetas_secundarias)
