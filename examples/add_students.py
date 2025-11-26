"""
Ejemplo de script para añadir estudiantes al sistema.
"""

import logging
import os
import sys
from datetime import datetime

# Añadir el directorio raíz al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import AttendanceEmotionSystem
from utils.logger_config import setup_logging


def add_sample_students():
    """
    Añade estudiantes de ejemplo al sistema.
    """
    # Configurar logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Crear sistema
        system = AttendanceEmotionSystem()
        
        # Lista de estudiantes de ejemplo
        students = [
            {
                'code': 'EST001',
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'email': 'juan.perez@universidad.edu',
                'phone': '+1234567890',
                'career': 'Ingeniería de Sistemas',
                'semester': 5,
                'image_path': 'examples/images/juan_perez.jpg'
            },
            {
                'code': 'EST002',
                'first_name': 'María',
                'last_name': 'González',
                'email': 'maria.gonzalez@universidad.edu',
                'phone': '+1234567891',
                'career': 'Ingeniería de Sistemas',
                'semester': 3,
                'image_path': 'examples/images/maria_gonzalez.jpg'
            },
            {
                'code': 'EST003',
                'first_name': 'Carlos',
                'last_name': 'Rodríguez',
                'email': 'carlos.rodriguez@universidad.edu',
                'phone': '+1234567892',
                'career': 'Ingeniería de Sistemas',
                'semester': 7,
                'image_path': 'examples/images/carlos_rodriguez.jpg'
            },
            {
                'code': 'EST004',
                'first_name': 'Ana',
                'last_name': 'Martínez',
                'email': 'ana.martinez@universidad.edu',
                'phone': '+1234567893',
                'career': 'Ingeniería de Sistemas',
                'semester': 4,
                'image_path': 'examples/images/ana_martinez.jpg'
            },
            {
                'code': 'EST005',
                'first_name': 'Luis',
                'last_name': 'Hernández',
                'email': 'luis.hernandez@universidad.edu',
                'phone': '+1234567894',
                'career': 'Ingeniería de Sistemas',
                'semester': 6,
                'image_path': 'examples/images/luis_hernandez.jpg'
            }
        ]
        
        logger.info("Iniciando proceso de añadir estudiantes...")
        
        # Crear directorio de imágenes si no existe
        os.makedirs('examples/images', exist_ok=True)
        
        success_count = 0
        for student in students:
            try:
                # Verificar si la imagen existe
                image_path = student['image_path']
                if not os.path.exists(image_path):
                    logger.warning(f"Imagen no encontrada para {student['code']}: {image_path}")
                    # Continuar sin imagen
                    image_path = None
                
                # Añadir estudiante
                success = system.add_student(
                    student_code=student['code'],
                    first_name=student['first_name'],
                    last_name=student['last_name'],
                    email=student['email'],
                    phone=student['phone'],
                    career=student['career'],
                    semester=student['semester'],
                    image_path=image_path
                )
                
                if success:
                    success_count += 1
                    logger.info(f"Estudiante {student['code']} añadido exitosamente")
                else:
                    logger.error(f"Error al añadir estudiante {student['code']}")
                    
            except Exception as e:
                logger.error(f"Error al procesar estudiante {student['code']}: {e}")
        
        logger.info(f"Proceso completado. {success_count}/{len(students)} estudiantes añadidos exitosamente")
        
        # Mostrar lista de estudiantes registrados
        if hasattr(system, 'face_recognition') and system.face_recognition:
            students_list = system.face_recognition.get_student_list()
            logger.info(f"Total de estudiantes en el sistema: {len(students_list)}")
            for student in students_list:
                logger.info(f"  - {student['name']} ({student['id']})")
        
    except Exception as e:
        logger.error(f"Error en el proceso: {e}")
        return False
    
    return True

def create_sample_images():
    """
    Crea imágenes de ejemplo para los estudiantes.
    Nota: En un entorno real, estas serían fotos reales de los estudiantes.
    """
    try:
        import cv2
        import numpy as np

        # Crear directorio de imágenes
        os.makedirs('examples/images', exist_ok=True)
        
        # Lista de nombres para las imágenes
        image_names = [
            'juan_perez.jpg',
            'maria_gonzalez.jpg',
            'carlos_rodriguez.jpg',
            'ana_martinez.jpg',
            'luis_hernandez.jpg'
        ]
        
        logger = logging.getLogger(__name__)
        logger.info("Creando imágenes de ejemplo...")
        
        for i, image_name in enumerate(image_names):
            # Crear imagen de ejemplo (rectángulo con color)
            colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255)]
            color = colors[i % len(colors)]
            
            # Crear imagen de 200x200 píxeles
            image = np.full((200, 200, 3), color, dtype=np.uint8)
            
            # Añadir texto
            cv2.putText(image, f"Student {i+1}", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Guardar imagen
            image_path = f'examples/images/{image_name}'
            cv2.imwrite(image_path, image)
            logger.info(f"Imagen de ejemplo creada: {image_path}")
        
        logger.info("Imágenes de ejemplo creadas exitosamente")
        return True
        
    except Exception as e:
        logger.error(f"Error al crear imágenes de ejemplo: {e}")
        return False

if __name__ == "__main__":
    print("=== Script para Añadir Estudiantes al Sistema ===")
    print()
    
    # Crear imágenes de ejemplo si no existen
    if not os.path.exists('examples/images'):
        print("Creando imágenes de ejemplo...")
        create_sample_images()
        print()
    
    # Añadir estudiantes
    print("Añadiendo estudiantes al sistema...")
    success = add_sample_students()
    
    if success:
        print("\n✅ Proceso completado exitosamente")
        print("\nLos estudiantes han sido añadidos al sistema.")
        print("Puedes ejecutar el sistema principal con: python main.py")
    else:
        print("\n❌ Error en el proceso")
        print("Revisa los logs para más detalles.")
