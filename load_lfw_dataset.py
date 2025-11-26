"""
Script para cargar el dataset LFW a la base de datos PostgreSQL
"""

import logging
import os
import sys
from datetime import datetime

import pandas as pd

# Añadir el directorio del proyecto al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config_laptop import Config
from database.database_manager import DatabaseManager

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_lfw_dataset():
    """
    Carga el dataset LFW a la base de datos PostgreSQL
    """
    try:
        logger.info("🔄 Iniciando carga del dataset LFW...")
        
        # Inicializar gestor de base de datos
        db_manager = DatabaseManager()
        
        # Cargar archivo CSV de personas
        csv_path = "data-entrenamiento/dataset-asistencia/people.csv"
        if not os.path.exists(csv_path):
            logger.error(f"❌ Archivo no encontrado: {csv_path}")
            return False
        
        logger.info(f"📁 Cargando archivo: {csv_path}")
        df = pd.read_csv(csv_path)
        
        logger.info(f"📊 Dataset cargado: {len(df)} registros")
        logger.info(f"📋 Columnas: {list(df.columns)}")
        
        # Procesar cada persona
        success_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                if index % 100 == 0:
                    logger.info(f"🔄 Procesando registro {index}/{len(df)}")
                
                # Extraer datos de la persona
                name = row['name']
                image_count = row['images']
                
                # Dividir nombre en partes
                name_parts = name.split('_')
                if len(name_parts) >= 2:
                    first_name = name_parts[0].title()
                    last_name = ' '.join(name_parts[1:]).title()
                else:
                    first_name = name.title()
                    last_name = ""
                
                # Generar código de estudiante
                student_code = f"UPEU{index+1:06d}"
                
                # Simular datos universitarios
                careers = [
                    "Ingeniería de Sistemas",
                    "Ingeniería Industrial", 
                    "Administración",
                    "Contabilidad",
                    "Psicología",
                    "Medicina",
                    "Enfermería",
                    "Derecho",
                    "Educación",
                    "Arquitectura"
                ]
                
                faculties = [
                    "Facultad de Ingeniería",
                    "Facultad de Ciencias Empresariales",
                    "Facultad de Ciencias de la Salud",
                    "Facultad de Ciencias Humanas",
                    "Facultad de Arquitectura"
                ]
                
                # Asignar carrera y facultad basado en el índice
                career = careers[index % len(careers)]
                faculty = faculties[index % len(faculties)]
                
                # Simular ciclo de estudio (1-10)
                study_cycle = (index % 10) + 1
                
                # Generar email
                email = f"{first_name.lower()}.{last_name.lower().replace(' ', '')}@upeu.edu.pe"
                
                # Crear estudiante
                student_data = {
                    'student_code': student_code,
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'phone': f"9{index:08d}",
                    'semester': study_cycle,  # Usar 'semester' en lugar de 'study_cycle'
                    'career': career,
                    'is_active': True
                }
                
                # Insertar en base de datos
                student_id = db_manager.create_student(student_data)
                
                if student_id:
                    success_count += 1
                    
                    # Nota: El modelo actual no tiene campo para imagen de perfil
                    # Las imágenes se manejan en el sistema de reconocimiento facial
                else:
                    error_count += 1
                
            except Exception as e:
                logger.warning(f"⚠️ Error al procesar registro {index}: {e}")
                error_count += 1
                continue
        
        logger.info(f"✅ Carga completada:")
        logger.info(f"   📊 Exitosos: {success_count}")
        logger.info(f"   ❌ Errores: {error_count}")
        logger.info(f"   📈 Total procesados: {success_count + error_count}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error en la carga del dataset: {e}")
        return False

def main():
    """
    Función principal
    """
    print("🎓 CARGADOR DE DATASET LFW - UPeU")
    print("=" * 50)
    
    # Verificar que existe el dataset
    dataset_path = "data-entrenamiento/dataset-asistencia"
    if not os.path.exists(dataset_path):
        print(f"❌ Dataset no encontrado en: {dataset_path}")
        return
    
    print(f"✅ Dataset encontrado: {dataset_path}")
    
    # Preguntar confirmación
    response = input("\n¿Continuar con la carga del dataset? (s/n): ").lower().strip()
    
    if response in ['s', 'si', 'sí', 'y', 'yes']:
        if load_lfw_dataset():
            print("\n🎉 ¡Dataset cargado exitosamente!")
            print("Ahora puedes usar el sistema completo con Spring Boot + Angular")
        else:
            print("\n❌ Error en la carga del dataset")
    else:
        print("Carga cancelada")

if __name__ == "__main__":
    main()
