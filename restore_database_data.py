"""
Script para restaurar solo los datos (INSERT) del backup de la base de datos.
No modifica la estructura de las tablas, solo inserta los datos.
"""

import logging
import re
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import create_engine

from config import Config

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_database_url():
    """Obtiene la URL de la base de datos desde Config"""
    return Config.DATABASE_URL


def extract_insert_statements(sql_file_path: str) -> list:
    """
    Extrae solo los statements INSERT del archivo SQL.
    
    Args:
        sql_file_path: Ruta al archivo SQL de backup
        
    Returns:
        Lista de statements INSERT
    """
    insert_statements = []
    
    with open(sql_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
        current_insert = None
        in_insert = False
        paren_count = 0
        
        for line in lines:
            # Ignorar comentarios y líneas vacías
            line_stripped = line.strip()
            if not line_stripped or line_stripped.startswith('--'):
                continue
            
            # Buscar inicio de INSERT
            if 'INSERT INTO' in line_stripped.upper():
                if current_insert:
                    insert_statements.append(current_insert)
                current_insert = line_stripped
                in_insert = True
                # Contar paréntesis en la línea
                paren_count = line_stripped.count('(') - line_stripped.count(')')
            elif in_insert:
                # Continuar el INSERT actual
                current_insert += ' ' + line_stripped
                paren_count += line_stripped.count('(') - line_stripped.count(')')
                
                # Si los paréntesis están balanceados y hay punto y coma, terminar
                if paren_count == 0 and ';' in line_stripped:
                    insert_statements.append(current_insert)
                    current_insert = None
                    in_insert = False
                    paren_count = 0
        
        # Agregar el último INSERT si existe
        if current_insert:
            insert_statements.append(current_insert)
    
    return insert_statements


def restore_data_from_sql(backup_file: str, clear_existing: bool = False):
    """
    Restaura los datos desde un archivo SQL de backup.
    
    Args:
        backup_file: Ruta al archivo SQL de backup
        clear_existing: Si True, elimina los datos existentes antes de restaurar
    """
    try:
        # Obtener URL de la base de datos
        database_url = get_database_url()
        logger.info(f"Conectando a: {database_url}")
        
        # Crear engine
        engine = create_engine(database_url, echo=False)
        
        # Verificar que el archivo existe
        backup_path = Path(backup_file)
        if not backup_path.exists():
            logger.error(f"❌ Archivo de backup no encontrado: {backup_file}")
            return False
        
        logger.info("=" * 80)
        logger.info("INICIANDO RESTAURACIÓN DE DATOS")
        logger.info("=" * 80)
        logger.info(f"📄 Archivo de backup: {backup_file}")
        
        # Extraer statements INSERT
        logger.info("📋 Extrayendo statements INSERT del archivo SQL...")
        insert_statements = extract_insert_statements(backup_file)
        
        if not insert_statements:
            logger.warning("⚠️ No se encontraron statements INSERT en el archivo.")
            return False
        
        logger.info(f"✅ Se encontraron {len(insert_statements)} statements INSERT")
        
        # Agrupar por tabla
        tables_data = {}
        for stmt in insert_statements:
            # Extraer nombre de tabla
            match = re.search(r'INSERT INTO\s+(\w+)', stmt, re.IGNORECASE)
            if match:
                table_name = match.group(1)
                if table_name not in tables_data:
                    tables_data[table_name] = []
                tables_data[table_name].append(stmt)
        
        logger.info(f"📊 Tablas con datos: {len(tables_data)}")
        for table, statements in tables_data.items():
            logger.info(f"   - {table}: {len(statements)} registros")
        
        # Si se solicita, limpiar datos existentes
        if clear_existing:
            logger.warning("⚠️ ELIMINANDO DATOS EXISTENTES...")
            with engine.connect() as conn:
                for table_name in reversed(tables_data.keys()):  # Reversed para respetar foreign keys
                    try:
                        conn.execute(text(f"TRUNCATE TABLE {table_name} CASCADE"))
                        conn.commit()
                        logger.info(f"   ✅ Tabla {table_name} limpiada")
                    except Exception as e:
                        logger.warning(f"   ⚠️ No se pudo limpiar {table_name}: {e}")
                        conn.rollback()
        
        # Ejecutar INSERT statements
        logger.info("\n📥 Insertando datos...")
        total_inserted = 0
        total_errors = 0
        
        with engine.connect() as conn:
            for table_name, statements in tables_data.items():
                logger.info(f"\n📋 Procesando tabla: {table_name}")
                inserted = 0
                errors = 0
                
                for stmt in statements:
                    try:
                        # Limpiar el statement (eliminar comentarios y espacios extra)
                        clean_stmt = stmt.strip()
                        if clean_stmt and not clean_stmt.startswith('--'):
                            conn.execute(text(clean_stmt))
                            inserted += 1
                    except Exception as e:
                        errors += 1
                        logger.warning(f"   ⚠️ Error insertando en {table_name}: {e}")
                        logger.debug(f"   Statement: {stmt[:100]}...")
                
                # Commit después de cada tabla
                try:
                    conn.commit()
                    logger.info(f"   ✅ {inserted} registros insertados en {table_name}")
                    if errors > 0:
                        logger.warning(f"   ⚠️ {errors} errores en {table_name}")
                    total_inserted += inserted
                    total_errors += errors
                except Exception as e:
                    logger.error(f"   ❌ Error al hacer commit en {table_name}: {e}")
                    conn.rollback()
        
        logger.info("=" * 80)
        logger.info("✅ RESTAURACIÓN COMPLETADA")
        logger.info("=" * 80)
        logger.info(f"📊 Resumen:")
        logger.info(f"   - Total insertados: {total_inserted}")
        logger.info(f"   - Total errores: {total_errors}")
        logger.info("=" * 80)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al restaurar datos: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def restore_data_from_json(json_file: str, clear_existing: bool = False):
    """
    Restaura los datos desde un archivo JSON de backup.
    Alternativa más robusta que el método SQL.
    
    Args:
        json_file: Ruta al archivo JSON de backup
        clear_existing: Si True, elimina los datos existentes antes de restaurar
    """
    import json
    
    try:
        # Obtener URL de la base de datos
        database_url = get_database_url()
        logger.info(f"Conectando a: {database_url}")
        
        # Crear engine
        engine = create_engine(database_url, echo=False)
        
        # Verificar que el archivo existe
        json_path = Path(json_file)
        if not json_path.exists():
            logger.error(f"❌ Archivo de backup no encontrado: {json_file}")
            return False
        
        logger.info("=" * 80)
        logger.info("INICIANDO RESTAURACIÓN DE DATOS (desde JSON)")
        logger.info("=" * 80)
        logger.info(f"📄 Archivo de backup: {json_file}")
        
        # Cargar datos JSON
        logger.info("📋 Cargando datos desde JSON...")
        with open(json_file, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
        
        logger.info(f"✅ Se encontraron {len(all_data)} tablas con datos")
        
        # Si se solicita, limpiar datos existentes
        if clear_existing:
            logger.warning("⚠️ ELIMINANDO DATOS EXISTENTES...")
            with engine.connect() as conn:
                for table_name in reversed(all_data.keys()):  # Reversed para respetar foreign keys
                    try:
                        conn.execute(text(f"TRUNCATE TABLE {table_name} CASCADE"))
                        conn.commit()
                        logger.info(f"   ✅ Tabla {table_name} limpiada")
                    except Exception as e:
                        logger.warning(f"   ⚠️ No se pudo limpiar {table_name}: {e}")
                        conn.rollback()
        
        # Insertar datos
        logger.info("\n📥 Insertando datos...")
        total_inserted = 0
        total_errors = 0
        
        with engine.connect() as conn:
            for table_name, table_info in all_data.items():
                columns = table_info.get('columns', [])
                data = table_info.get('data', [])
                row_count = table_info.get('row_count', 0)
                
                if row_count == 0:
                    logger.info(f"\n📋 Tabla {table_name}: Sin datos")
                    continue
                
                logger.info(f"\n📋 Procesando tabla: {table_name} ({row_count} registros)")
                inserted = 0
                errors = 0
                
                for row in data:
                    try:
                        # Construir INSERT statement
                        values = []
                        for col_name in columns:
                            value = row.get(col_name)
                            if value is None:
                                values.append("NULL")
                            elif isinstance(value, str):
                                # Escapar comillas simples
                                escaped = value.replace("'", "''")
                                values.append(f"'{escaped}'")
                            elif isinstance(value, (int, float)):
                                values.append(str(value))
                            elif isinstance(value, bool):
                                values.append("TRUE" if value else "FALSE")
                            else:
                                values.append(f"'{str(value)}'")
                        
                        columns_str = ", ".join(columns)
                        values_str = ", ".join(values)
                        insert_stmt = f"INSERT INTO {table_name} ({columns_str}) VALUES ({values_str})"
                        
                        conn.execute(text(insert_stmt))
                        inserted += 1
                        
                    except Exception as e:
                        errors += 1
                        if errors <= 5:  # Mostrar solo los primeros 5 errores
                            logger.warning(f"   ⚠️ Error insertando en {table_name}: {e}")
                
                # Commit después de cada tabla
                try:
                    conn.commit()
                    logger.info(f"   ✅ {inserted} registros insertados en {table_name}")
                    if errors > 0:
                        logger.warning(f"   ⚠️ {errors} errores en {table_name}")
                    total_inserted += inserted
                    total_errors += errors
                except Exception as e:
                    logger.error(f"   ❌ Error al hacer commit en {table_name}: {e}")
                    conn.rollback()
        
        logger.info("=" * 80)
        logger.info("✅ RESTAURACIÓN COMPLETADA")
        logger.info("=" * 80)
        logger.info(f"📊 Resumen:")
        logger.info(f"   - Total insertados: {total_inserted}")
        logger.info(f"   - Total errores: {total_errors}")
        logger.info("=" * 80)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al restaurar datos: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


if __name__ == "__main__":
    import sys

    # Archivo de backup por defecto
    default_backup_sql = "backups/database_backup_20251125_233259.sql"
    default_backup_json = "backups/database_data_20251125_233259.json"
    
    # Verificar argumentos
    if len(sys.argv) > 1:
        backup_file = sys.argv[1]
    else:
        # Usar JSON por defecto (más robusto)
        backup_file = default_backup_json
    
    # Verificar si se debe limpiar datos existentes
    clear_existing = "--clear" in sys.argv or "-c" in sys.argv
    
    if clear_existing:
        response = input("⚠️ ¿Estás seguro de que quieres eliminar todos los datos existentes? (sí/no): ")
        if response.lower() not in ['sí', 'si', 'yes', 'y']:
            print("❌ Operación cancelada.")
            sys.exit(0)
    
    # Determinar tipo de archivo y restaurar
    if backup_file.endswith('.json'):
        success = restore_data_from_json(backup_file, clear_existing=clear_existing)
    elif backup_file.endswith('.sql'):
        success = restore_data_from_sql(backup_file, clear_existing=clear_existing)
    else:
        print(f"❌ Formato de archivo no reconocido: {backup_file}")
        print("   Usa un archivo .sql o .json")
        sys.exit(1)
    
    if success:
        print("\n✅ Restauración completada exitosamente.")
    else:
        print("\n❌ Error durante la restauración. Revisa los logs.")
        sys.exit(1)

