#!/usr/bin/env python3
"""
Script para registrar estudiantes del dataset LFW clasificado en la base de datos
"""

import os
import random
import sys
import uuid
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_manager import DatabaseManager


def register_lfw_students():
    """Registrar estudiantes del dataset LFW clasificado"""
    try:
        print("🚀 Registrando estudiantes del dataset LFW clasificado...")
        
        # Inicializar base de datos
        db_manager = DatabaseManager()
        print("✅ Base de datos conectada")
        
        # Ruta del dataset clasificado
        lfw_classified_path = "data-entrenamiento/dataset-asistencia/lfw-classified"
        
        if not os.path.exists(lfw_classified_path):
            print(f"❌ No se encontró el dataset clasificado en: {lfw_classified_path}")
            return False
        
        # Obtener carpetas de personas
        person_folders = [f for f in os.listdir(lfw_classified_path) 
                         if os.path.isdir(os.path.join(lfw_classified_path, f))]
        
        print(f"📁 Carpetas de personas encontradas: {len(person_folders)}")
        
        # Lista de ciclos de estudio simulados
        semesters = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        
        registered_count = 0
        
        for i, person_folder in enumerate(person_folders):
            try:
                # Extraer nombre y apellido del nombre de la carpeta
                name_parts = person_folder.replace('_', ' ').split()
                
                if len(name_parts) >= 2:
                    first_name = name_parts[0]
                    last_name = ' '.join(name_parts[1:])
                else:
                    first_name = name_parts[0]
                    last_name = "Unknown"
                
                # Generar datos del estudiante
                student_id = str(uuid.uuid4())
                student_code = f"UPEU{str(i+1).zfill(4)}"
                email = f"{first_name.lower()}.{last_name.lower().replace(' ', '')}@upeu.edu.pe"
                phone = f"9{random.randint(10000000, 99999999)}"
                semester = random.choice(semesters)
                
                # Crear estudiante
                student_data = {
                    'id': student_id,
                    'student_code': student_code,
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': email,
                    'phone': phone,
                    'semester': semester
                }
                
                # Registrar en la base de datos
                success = db_manager.register_student(student_data)
                
                if success:
                    registered_count += 1
                    if registered_count % 50 == 0:
                        print(f"✅ Registrados: {registered_count} estudiantes...")
                else:
                    print(f"❌ Error registrando: {first_name} {last_name}")
                
            except Exception as e:
                print(f"❌ Error procesando {person_folder}: {e}")
                continue
        
        print(f"\n🎉 Registro completado!")
        print(f"✅ Estudiantes registrados: {registered_count}/{len(person_folders)}")
        
        # Verificar registros en la base de datos
        students = db_manager.get_all_students()
        print(f"📊 Total de estudiantes en BD: {len(students)}")
        
        return registered_count > 0
        
    except Exception as e:
        print(f"❌ Error en el registro: {e}")
        return False

if __name__ == "__main__":
    success = register_lfw_students()
    if success:
        print("\n🚀 Estudiantes registrados exitosamente!")
    else:
        print("\n❌ Error en el registro de estudiantes")
