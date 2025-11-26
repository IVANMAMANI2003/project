#!/usr/bin/env python3
"""
Script para migrar las tablas de conversaciones a PostgreSQL
============================================================

Este script ejecuta el SQL necesario para crear las tablas
conversations y conversation_turns en la base de datos.
"""

from pathlib import Path

import psycopg2


def migrate_conversations_tables():
    """
    Ejecuta la migración de las tablas de conversaciones.
    """
    print("=" * 60)
    print("🔄 MIGRACIÓN DE TABLAS DE CONVERSACIONES")
    print("=" * 60)
    print()
    
    # Leer el script SQL
    sql_file = Path("backend/src/main/resources/db/migration/create_conversations_tables.sql")
    
    if not sql_file.exists():
        print(f"❌ No se encontró el archivo SQL: {sql_file}")
        return False
    
    try:
        # Conectar a PostgreSQL
        print("📋 Paso 1: Conectando a PostgreSQL...")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='attendance_system',
            user='postgres',
            password='123456'
        )
        conn.autocommit = True
        cur = conn.cursor()
        print("✅ Conexión exitosa")
        print()
        
        # Leer y ejecutar el script SQL
        print("📋 Paso 2: Leyendo script SQL...")
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        print("✅ Script leído")
        print()
        
        # Ejecutar el script
        print("📋 Paso 3: Ejecutando migración...")
        cur.execute(sql_script)
        print("✅ Migración ejecutada")
        print()
        
        # Verificar que las tablas se crearon
        print("📋 Paso 4: Verificando tablas creadas...")
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('conversations', 'conversation_turns')
            ORDER BY table_name
        """)
        
        tables = cur.fetchall()
        if len(tables) == 2:
            print("✅ Tablas creadas correctamente:")
            for table in tables:
                print(f"   - {table[0]}")
        else:
            print(f"⚠️  Se encontraron {len(tables)} tablas (esperadas: 2)")
            for table in tables:
                print(f"   - {table[0]}")
        print()
        
        # Verificar estructura de las tablas
        print("📋 Paso 5: Verificando estructura de las tablas...")
        
        # Verificar conversations
        cur.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'conversations'
            ORDER BY ordinal_position
        """)
        print("📊 Estructura de 'conversations':")
        for col in cur.fetchall():
            nullable = "NULL" if col[2] == 'YES' else "NOT NULL"
            print(f"   {col[0]:<20} {col[1]:<20} {nullable}")
        print()
        
        # Verificar conversation_turns
        cur.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'conversation_turns'
            ORDER BY ordinal_position
        """)
        print("📊 Estructura de 'conversation_turns':")
        for col in cur.fetchall():
            nullable = "NULL" if col[2] == 'YES' else "NOT NULL"
            print(f"   {col[0]:<20} {col[1]:<20} {nullable}")
        print()
        
        # Verificar índices
        print("📋 Paso 6: Verificando índices...")
        cur.execute("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE tablename IN ('conversations', 'conversation_turns')
            ORDER BY tablename, indexname
        """)
        indexes = cur.fetchall()
        print(f"✅ {len(indexes)} índices creados:")
        for idx in indexes:
            print(f"   - {idx[0]}")
        print()
        
        cur.close()
        conn.close()
        
        print("=" * 60)
        print("✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 60)
        print()
        print("Las tablas 'conversations' y 'conversation_turns' están listas para usar.")
        print()
        
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error de PostgreSQL: {e}")
        return False
    except FileNotFoundError as e:
        print(f"❌ Archivo no encontrado: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = migrate_conversations_tables()
    exit(0 if success else 1)
