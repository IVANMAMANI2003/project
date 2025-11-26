#!/usr/bin/env python3
"""
Script para verificar el estado de la base de datos PostgreSQL
"""

import sys

import psycopg2


def check_database():
    """Verificar conexión y datos en PostgreSQL"""
    try:
        # Conectar a PostgreSQL
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='attendance_system',
            user='postgres',
            password='123456'
        )
        
        cur = conn.cursor()
        
        # Verificar conexión
        print("✅ Conexión a PostgreSQL exitosa")
        
        # Contar estudiantes
        cur.execute("SELECT COUNT(*) FROM students")
        student_count = cur.fetchone()[0]
        print(f"📊 Total de estudiantes: {student_count}")
        
        if student_count > 0:
            # Mostrar algunos estudiantes
            cur.execute("SELECT student_code, first_name, last_name, career, semester FROM students LIMIT 5")
            students = cur.fetchall()
            print("\n👥 Primeros 5 estudiantes:")
            for student in students:
                print(f"  - {student[0]}: {student[1]} {student[2]} ({student[3]} - Semestre {student[4]})")
        else:
            print("⚠️  No hay estudiantes en la base de datos")
            
        # Verificar tablas
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cur.fetchall()
        print(f"\n📋 Tablas en la base de datos: {[t[0] for t in tables]}")
        
        conn.close()
        return student_count > 0
        
    except Exception as e:
        print(f"❌ Error conectando a PostgreSQL: {e}")
        return False

if __name__ == "__main__":
    has_data = check_database()
    if not has_data:
        print("\n🔧 Necesitamos cargar datos de estudiantes...")
        sys.exit(1)
    else:
        print("\n✅ Base de datos tiene datos de estudiantes")
        sys.exit(0)