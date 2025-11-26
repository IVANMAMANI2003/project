#!/usr/bin/env python3
"""
Script rápido para probar registro de estudiantes
"""

import random
from datetime import date

import psycopg2


def test_quick_registration():
    """Prueba rápida de registro"""
    
    # Conectar a PostgreSQL
    try:
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='attendance_system',
            user='postgres',
            password='123456'
        )
        print("✅ Conectado a PostgreSQL")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return
    
    try:
        with conn.cursor() as cur:
            # Datos de prueba
            test_data = {
                'student_id': f"UPEU{random.randint(100000, 999999)}_TEST",
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'email': 'juan.perez@upeu.edu.pe',
                'phone': '+51987654321',
                'career': 'Ingeniería de Sistemas',
                'semester': 5,
                'gender': 'M',
                'birth_date': date(2000, 5, 15),
                'blood_type': 'O+',
                'address': 'Av. Universitaria 123',
                'city': 'Lima',
                'enrollment_date': date(2020, 3, 1),
                'is_active': True
            }
            
            # Insertar
            insert_query = """
            INSERT INTO students (
                student_id, first_name, last_name, email, phone, career, 
                semester, gender, birth_date, blood_type, address, city, 
                enrollment_date, is_active
            ) VALUES (
                %(student_id)s, %(first_name)s, %(last_name)s, %(email)s, 
                %(phone)s, %(career)s, %(semester)s, %(gender)s, %(birth_date)s, 
                %(blood_type)s, %(address)s, %(city)s, %(enrollment_date)s, %(is_active)s
            )
            """
            
            cur.execute(insert_query, test_data)
            conn.commit()
            
            print("✅ Estudiante insertado correctamente")
            
            # Verificar
            cur.execute("SELECT COUNT(*) FROM students")
            total = cur.fetchone()[0]
            print(f"📊 Total de estudiantes: {total}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    test_quick_registration()
