"""
Script de demostración del sistema de asistencia y emociones.
"""

import logging
import os
import sys
import time
from datetime import datetime

# Añadir el directorio raíz al path para importar módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import AttendanceEmotionSystem
from utils.logger_config import setup_logging


def run_demo():
    """
    Ejecuta una demostración del sistema.
    """
    # Configurar logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        print("=== DEMOSTRACIÓN DEL SISTEMA DE ASISTENCIA Y EMOCIONES ===")
        print()
        
        # Crear sistema
        system = AttendanceEmotionSystem()
        
        print("1. Inicializando componentes del sistema...")
        if not system.initialize_components():
            print("❌ Error al inicializar componentes")
            return False
        print("✅ Componentes inicializados exitosamente")
        print()
        
        print("2. Creando sesión de clase de demostración...")
        session_id = system.create_class_session(
            session_name="Demostración del Sistema",
            course_code="CS101",
            instructor_name="Dr. Demostración",
            classroom="Aula Virtual"
        )
        
        if not session_id:
            print("❌ Error al crear sesión de clase")
            return False
        print(f"✅ Sesión creada: {session_id}")
        print()
        
        print("3. Información del sistema:")
        camera_info = system.camera_manager.get_camera_info()
        print(f"   - Cámara: {camera_info.get('width', 'N/A')}x{camera_info.get('height', 'N/A')}")
        print(f"   - FPS: {camera_info.get('fps', 'N/A')}")
        
        student_count = system.face_recognition.get_student_count()
        print(f"   - Estudiantes registrados: {student_count}")
        print()
        
        if student_count == 0:
            print("⚠️  No hay estudiantes registrados en el sistema.")
            print("   Ejecuta 'python examples/add_students.py' para añadir estudiantes de ejemplo.")
            print()
        
        print("4. Iniciando captura de video...")
        print("   Presiona 'q' para salir, 'r' para generar reportes")
        print("   Presiona 's' para detener la sesión, 'n' para nueva sesión")
        print()
        
        # Ejecutar sistema
        system.run_interactive_mode()
        
        print("5. Generando reportes finales...")
        system.generate_reports()
        print("✅ Reportes generados")
        print()
        
        print("6. Deteniendo sesión...")
        system.stop_session()
        print("✅ Sesión detenida")
        print()
        
        print("=== DEMOSTRACIÓN COMPLETADA ===")
        return True
        
    except Exception as e:
        logger.error(f"Error en la demostración: {e}")
        print(f"❌ Error en la demostración: {e}")
        return False

def show_system_info():
    """
    Muestra información del sistema.
    """
    print("=== INFORMACIÓN DEL SISTEMA ===")
    print()
    
    try:
        from config import Config
        
        print("Configuración del sistema:")
        print(f"  - Base de datos: {Config.DATABASE_URL}")
        print(f"  - Cámara: {Config.CAMERA_INDEX}")
        print(f"  - Resolución: {Config.CAMERA_WIDTH}x{Config.CAMERA_HEIGHT}")
        print(f"  - Tolerancia facial: {Config.FACE_RECOGNITION_TOLERANCE}")
        print(f"  - Modelo de emociones: {Config.EMOTION_MODEL}")
        print(f"  - Formato de reportes: {Config.REPORT_FORMAT}")
        print()
        
        # Verificar dependencias
        print("Verificando dependencias:")
        dependencies = [
            'cv2', 'numpy', 'deepface', 'tensorflow', 'face_recognition',
            'sqlalchemy', 'psycopg2', 'reportlab', 'pandas'
        ]
        
        for dep in dependencies:
            try:
                __import__(dep)
                print(f"  ✅ {dep}")
            except ImportError:
                print(f"  ❌ {dep} - No instalado")
        
        print()
        
    except Exception as e:
        print(f"Error al obtener información del sistema: {e}")

def main():
    """
    Función principal del script de demostración.
    """
    print("Sistema de Visión Computacional - Demostración")
    print("=" * 50)
    print()
    
    while True:
        print("Opciones disponibles:")
        print("1. Ejecutar demostración completa")
        print("2. Mostrar información del sistema")
        print("3. Añadir estudiantes de ejemplo")
        print("4. Salir")
        print()
        
        choice = input("Selecciona una opción (1-4): ").strip()
        
        if choice == '1':
            print()
            run_demo()
            print()
        elif choice == '2':
            print()
            show_system_info()
            print()
        elif choice == '3':
            print()
            print("Ejecutando script para añadir estudiantes...")
            os.system("python examples/add_students.py")
            print()
        elif choice == '4':
            print("¡Hasta luego!")
            break
        else:
            print("Opción inválida. Por favor, selecciona 1-4.")
            print()

if __name__ == "__main__":
    main()
