#!/usr/bin/env python3
"""
Script para clasificar carpetas del dataset LFW con más de 3 imágenes
"""

import logging
import os
import shutil
from pathlib import Path

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def count_images_in_folder(folder_path):
    """Cuenta las imágenes en una carpeta"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif'}
    count = 0
    
    try:
        for file in os.listdir(folder_path):
            if any(file.lower().endswith(ext) for ext in image_extensions):
                count += 1
    except Exception as e:
        logger.error(f"Error al contar imágenes en {folder_path}: {e}")
        return 0
    
    return count

def classify_dataset(source_dir, output_dir, min_images=3):
    """
    Clasifica carpetas con más de min_images imágenes
    
    Args:
        source_dir: Directorio fuente (lfw-deepfunneled)
        output_dir: Directorio de salida para carpetas clasificadas
        min_images: Número mínimo de imágenes requeridas
    """
    
    source_path = Path(source_dir)
    output_path = Path(output_dir)
    
    # Crear directorio de salida si no existe
    output_path.mkdir(parents=True, exist_ok=True)
    
    if not source_path.exists():
        logger.error(f"El directorio fuente {source_dir} no existe")
        return
    
    logger.info(f"🔍 Analizando dataset en: {source_path}")
    logger.info(f"📁 Carpeta de salida: {output_path}")
    logger.info(f"📊 Mínimo de imágenes requeridas: {min_images}")
    
    classified_folders = []
    total_folders = 0
    total_images = 0
    
    # Recorrer todas las carpetas de personas
    for person_folder in source_path.iterdir():
        if person_folder.is_dir():
            total_folders += 1
            image_count = count_images_in_folder(person_folder)
            
            if image_count >= min_images:
                # Copiar carpeta a directorio clasificado
                dest_folder = output_path / person_folder.name
                
                try:
                    shutil.copytree(person_folder, dest_folder)
                    classified_folders.append({
                        'name': person_folder.name,
                        'images': image_count,
                        'source': str(person_folder),
                        'destination': str(dest_folder)
                    })
                    total_images += image_count
                    logger.info(f"✅ {person_folder.name}: {image_count} imágenes")
                    
                except Exception as e:
                    logger.error(f"❌ Error copiando {person_folder.name}: {e}")
            else:
                logger.debug(f"⏭️  {person_folder.name}: {image_count} imágenes (insuficientes)")
    
    # Generar reporte
    logger.info("\n" + "="*60)
    logger.info("📊 REPORTE DE CLASIFICACIÓN")
    logger.info("="*60)
    logger.info(f"📁 Total de carpetas analizadas: {total_folders}")
    logger.info(f"✅ Carpetas clasificadas (≥{min_images} imágenes): {len(classified_folders)}")
    logger.info(f"📸 Total de imágenes clasificadas: {total_images}")
    logger.info(f"📂 Carpeta de salida: {output_path}")
    
    # Guardar lista de carpetas clasificadas
    report_file = output_path / "classified_folders_report.txt"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("REPORTE DE CARPETAS CLASIFICADAS\n")
        f.write("="*50 + "\n\n")
        f.write(f"Total de carpetas analizadas: {total_folders}\n")
        f.write(f"Carpetas clasificadas (≥{min_images} imágenes): {len(classified_folders)}\n")
        f.write(f"Total de imágenes clasificadas: {total_images}\n\n")
        f.write("DETALLE DE CARPETAS CLASIFICADAS:\n")
        f.write("-" * 50 + "\n")
        
        for folder in sorted(classified_folders, key=lambda x: x['images'], reverse=True):
            f.write(f"{folder['name']:<30} | {folder['images']:>3} imágenes\n")
    
    logger.info(f"📄 Reporte guardado en: {report_file}")
    
    return classified_folders

def main():
    """Función principal"""
    
    # Rutas del dataset
    dataset_base = "data-entrenamiento/dataset-asistencia"
    source_dir = os.path.join(dataset_base, "lfw-deepfunneled")
    output_dir = os.path.join(dataset_base, "lfw-classified")
    
    print("🎭 CLASIFICADOR DE DATASET LFW")
    print("="*50)
    print(f"📂 Dataset fuente: {source_dir}")
    print(f"📁 Carpeta clasificada: {output_dir}")
    print(f"📊 Mínimo de imágenes: 3")
    print("="*50)
    
    # Verificar que existe el dataset
    if not os.path.exists(source_dir):
        print(f"❌ Error: No se encuentra el dataset en {source_dir}")
        return
    
    # Clasificar dataset
    classified = classify_dataset(source_dir, output_dir, min_images=3)
    
    if classified:
        print(f"\n🎉 ¡Clasificación completada!")
        print(f"✅ {len(classified)} carpetas clasificadas")
        print(f"📁 Guardadas en: {output_dir}")
    else:
        print("\n⚠️  No se encontraron carpetas con suficientes imágenes")

if __name__ == "__main__":
    main()
