"""
Script para configurar la base de datos PostgreSQL.
"""

import logging
import os
import sys

from sqlalchemy import create_engine, text

from config_laptop import Config


def setup_postgresql():
    """
    Configura la base de datos PostgreSQL.
    """
    print("🗄️  CONFIGURACIÓN DE BASE DE DATOS POSTGRESQL")
    print("=" * 50)
    
    try:
        # Verificar conexión
        print("1. Verificando conexión a PostgreSQL...")
        engine = create_engine(Config.DATABASE_URL)
        
        with engine.connect() as conn:
            # Verificar que la base de datos existe
            result = conn.execute(text("SELECT 1"))
            print("✅ Conexión a PostgreSQL exitosa")
            
            # Crear tablas si no existen
            print("2. Creando tablas...")
            from database.models import Base
            Base.metadata.create_all(bind=engine)
            print("✅ Tablas creadas exitosamente")
            
            # Verificar tablas creadas
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            
            tables = [row[0] for row in result]
            print(f"✅ Tablas disponibles: {', '.join(tables)}")
            
        print("\n🎉 Base de datos PostgreSQL configurada correctamente!")
        return True
        
    except Exception as e:
        print(f"❌ Error al configurar PostgreSQL: {e}")
        print("\n📋 INSTRUCCIONES PARA INSTALAR POSTGRESQL:")
        print("1. Descargar PostgreSQL desde: https://www.postgresql.org/download/")
        print("2. Instalar con usuario 'postgres' y contraseña '123456'")
        print("3. Crear base de datos 'attendance_system'")
        print("4. Ejecutar este script nuevamente")
        return False

def create_database():
    """
    Crea la base de datos si no existe.
    """
    try:
        # Conectar a PostgreSQL sin especificar base de datos
        admin_url = "postgresql://postgres:123456@localhost:5432/postgres"
        engine = create_engine(admin_url)
        
        with engine.connect() as conn:
            # Crear base de datos si no existe
            conn.execute(text("COMMIT"))  # Terminar transacción actual
            conn.execute(text("CREATE DATABASE attendance_system"))
            print("✅ Base de datos 'attendance_system' creada")
            
    except Exception as e:
        if "already exists" in str(e):
            print("✅ Base de datos 'attendance_system' ya existe")
        else:
            print(f"❌ Error al crear base de datos: {e}")

def main():
    """
    Función principal para configurar la base de datos.
    """
    print("Sistema de Visión Computacional - Configuración de Base de Datos")
    print("=" * 60)
    
    # Intentar crear la base de datos primero
    print("Paso 1: Creando base de datos...")
    create_database()
    
    # Configurar PostgreSQL
    print("\nPaso 2: Configurando PostgreSQL...")
    success = setup_postgresql()
    
    if success:
        print("\n✅ ¡Base de datos lista para usar!")
        print("Ahora puedes ejecutar: python main_laptop.py --demo")
    else:
        print("\n❌ Configuración incompleta")
        print("Revisa las instrucciones arriba para instalar PostgreSQL")

if __name__ == "__main__":
    main()
