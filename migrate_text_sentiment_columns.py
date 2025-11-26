"""
Script para agregar columnas de análisis de texto a conversation_turns
======================================================================

Este script ejecuta la migración SQL para agregar las nuevas columnas
de análisis de sentimiento de texto a la tabla conversation_turns.
"""

import os
from pathlib import Path

import psycopg2

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'attendance_system',
    'user': 'postgres',
    'password': '123456'
}

def execute_migration():
    """Ejecuta la migración SQL"""
    try:
        # Conectar a la base de datos
        print("🔄 Conectando a la base de datos...")
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        print("✅ Conectado exitosamente")
        
        # Leer el script SQL
        script_path = Path(__file__).parent / 'backend' / 'src' / 'main' / 'resources' / 'db' / 'migration' / 'add_text_sentiment_columns.sql'
        
        if not script_path.exists():
            print(f"❌ Error: No se encontró el archivo SQL en {script_path}")
            return False
        
        print(f"📄 Leyendo script SQL: {script_path}")
        with open(script_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        # Ejecutar el script
        print("🔄 Ejecutando migración...")
        cur.execute(sql_script)
        conn.commit()
        print("✅ Migración ejecutada exitosamente")
        
        # Verificar que las columnas se agregaron
        print("\n🔍 Verificando columnas agregadas...")
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'conversation_turns' 
            AND column_name IN ('text_sentiment', 'text_sentiment_score', 'text_emotion', 
                               'text_emotion_score', 'text_polarity', 'all_text_sentiment_scores')
            ORDER BY column_name;
        """)
        
        columns = cur.fetchall()
        if columns:
            print("\n✅ Columnas encontradas:")
            for col_name, col_type in columns:
                print(f"   - {col_name}: {col_type}")
        else:
            print("⚠️  No se encontraron las nuevas columnas")
        
        # Cerrar conexión
        cur.close()
        conn.close()
        print("\n✅ Migración completada exitosamente")
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error de base de datos: {e}")
        if conn:
            conn.rollback()
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("MIGRACIÓN: Agregar columnas de análisis de texto")
    print("=" * 60)
    print()
    
    success = execute_migration()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ MIGRACIÓN COMPLETADA")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ MIGRACIÓN FALLIDA")
        print("=" * 60)
        exit(1)

