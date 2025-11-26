#!/usr/bin/env python3
"""
Script para limpiar y resetear la base de datos
"""

import sys
from datetime import datetime

import psycopg2


def reset_database():
    """Limpiar todas las tablas de la base de datos"""
    try:
        print("🧹 Limpiando base de datos...")
        
        # Conectar a PostgreSQL
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='attendance_system',
            user='postgres',
            password='123456'
        )
        cur = conn.cursor()
        
        print("✅ Conectado a PostgreSQL")
        
        # Limpiar todas las tablas
        tables_to_clear = [
            'emotion_records',
            'attendances', 
            'students'
        ]
        
        for table in tables_to_clear:
            try:
                cur.execute(f"DELETE FROM {table}")
                print(f"✅ Tabla {table} limpiada")
            except Exception as e:
                print(f"⚠️  Error limpiando {table}: {e}")
        
        # Confirmar cambios
        conn.commit()
        
        # Verificar que estén vacías
        for table in tables_to_clear:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            count = cur.fetchone()[0]
            print(f"📊 {table}: {count} registros")
        
        cur.close()
        conn.close()
        
        print("🎉 Base de datos limpiada exitosamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error limpiando base de datos: {e}")
        return False

if __name__ == "__main__":
    success = reset_database()
    if success:
        print("\n✅ Base de datos lista para nuevos registros")
    else:
        print("\n❌ Error en la limpieza")
