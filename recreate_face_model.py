#!/usr/bin/env python3
"""
Script para recrear el modelo de reconocimiento facial
"""

import os
import pickle
import sys

import cv2
import numpy as np

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.database_manager import DatabaseManager


def recreate_face_model():
    """Recrear el modelo de reconocimiento facial"""
    try:
        print("🔄 Recreando modelo de reconocimiento facial...")
        
        # Inicializar base de datos
        db_manager = DatabaseManager()
        print("✅ Base de datos conectada")
        
        # Obtener algunos estudiantes de la base de datos
        students = db_manager.get_all_students()
        print(f"📊 Total de estudiantes en BD: {len(students)}")
        
        if len(students) == 0:
            print("❌ No hay estudiantes en la base de datos")
            return False
        
        # Ruta del dataset clasificado
        lfw_classified_path = "data-entrenamiento/dataset-asistencia/lfw-classified"
        
        if not os.path.exists(lfw_classified_path):
            print(f"❌ No se encontró el dataset clasificado en: {lfw_classified_path}")
            return False
        
        # Obtener carpetas de personas
        person_folders = [f for f in os.listdir(lfw_classified_path) 
                         if os.path.isdir(os.path.join(lfw_classified_path, f))]
        
        print(f"📁 Carpetas de personas encontradas: {len(person_folders)}")
        
        # Inicializar listas para el modelo
        known_face_encodings = []
        known_face_names = []
        known_face_ids = []
        
        # Cargar clasificador de Haar para detección de caras
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Procesar TODOS los estudiantes
        students_to_process = students
        processed_count = 0
        
        for i, student in enumerate(students_to_process):
            try:
                if i >= len(person_folders):
                    break
                    
                person_folder = person_folders[i]
                person_path = os.path.join(lfw_classified_path, person_folder)
                
                print(f"\n👤 Procesando estudiante {i+1}/{len(students_to_process)}: {student.first_name} {student.last_name}")
                print(f"📁 Usando carpeta: {person_folder}")
                
                # Buscar la primera imagen válida en la carpeta
                image_files = [f for f in os.listdir(person_path) 
                              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                
                if not image_files:
                    print(f"  ❌ No se encontraron imágenes en {person_folder}")
                    continue
                
                # Usar la primera imagen
                image_file = image_files[0]
                image_path = os.path.join(person_path, image_file)
                
                print(f"  📷 Usando imagen: {image_file}")
                
                # Cargar imagen
                image = cv2.imread(image_path)
                if image is None:
                    print(f"  ❌ Error cargando imagen: {image_path}")
                    continue
                
                # Convertir a escala de grises
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                
                # Detectar caras
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) == 0:
                    print(f"  ❌ No se detectaron caras en {image_file}")
                    continue
                
                # Usar la primera cara detectada
                (x, y, w, h) = faces[0]
                face_region = gray[y:y+h, x:x+w]
                
                # Redimensionar a un tamaño estándar
                face_region = cv2.resize(face_region, (100, 100))
                
                # Crear un encoding simple (usando la imagen redimensionada como encoding)
                face_encoding = face_region.flatten()
                
                # Agregar al modelo
                known_face_encodings.append(face_encoding)
                known_face_names.append(f"{student.first_name} {student.last_name}")
                known_face_ids.append(str(student.id))
                
                processed_count += 1
                print(f"  ✅ Cara procesada exitosamente")
                
            except Exception as e:
                print(f"  ❌ Error procesando estudiante {student.first_name}: {e}")
                continue
        
        # Guardar el modelo
        model_data = {
            'encodings': known_face_encodings,
            'names': known_face_names,
            'ids': known_face_ids
        }
        
        model_path = "models/face_encodings.pkl"
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"\n🎉 Modelo recreado exitosamente!")
        print(f"✅ Caras procesadas: {processed_count}")
        print(f"✅ Modelo guardado en: {model_path}")
        
        # Verificar el modelo guardado
        file_size = os.path.getsize(model_path)
        print(f"✅ Archivo del modelo: {file_size} bytes")
        
        return processed_count > 0
        
    except Exception as e:
        print(f"❌ Error recreando modelo: {e}")
        return False

if __name__ == "__main__":
    success = recreate_face_model()
    if success:
        print("\n🚀 Modelo recreado y listo para usar!")
    else:
        print("\n❌ Error recreando el modelo")
