"""
Script para crear backup completo de la base de datos
Incluye estructura (tablas, columnas, índices) y todos los datos
"""

import json
import logging
import os
from datetime import datetime
from pathlib import Path

from sqlalchemy import inspect, text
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


def backup_database():
    """
    Crea un backup completo de la base de datos.
    """
    try:
        # Obtener URL de la base de datos
        database_url = get_database_url()
        logger.info(f"Conectando a: {database_url}")
        
        # Crear engine
        engine = create_engine(database_url, echo=False)
        
        # Crear directorio de backups
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)
        
        # Nombre del archivo de backup
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"database_backup_{timestamp}.sql"
        report_file = backup_dir / f"database_report_{timestamp}.txt"
        json_file = backup_dir / f"database_data_{timestamp}.json"
        
        logger.info("=" * 80)
        logger.info("INICIANDO BACKUP DE BASE DE DATOS")
        logger.info("=" * 80)
        
        # Inspector para obtener metadatos
        inspector = inspect(engine)
        
        # Obtener todas las tablas
        tables = inspector.get_table_names()
        logger.info(f"📊 Tablas encontradas: {len(tables)}")
        for table in tables:
            logger.info(f"   - {table}")
        
        # Generar backup SQL
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(f"-- Backup de Base de Datos\n")
            f.write(f"-- Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- Base de datos: {database_url}\n")
            f.write(f"\n")
            f.write(f"-- ============================================\n")
            f.write(f"-- ESTRUCTURA DE LA BASE DE DATOS\n")
            f.write(f"-- ============================================\n\n")
            
            # Para cada tabla, obtener estructura y datos
            all_data = {}
            
            with engine.connect() as conn:
                for table_name in tables:
                    logger.info(f"📋 Procesando tabla: {table_name}")
                    
                    # Obtener estructura de la tabla
                    columns = inspector.get_columns(table_name)
                    indexes = inspector.get_indexes(table_name)
                    foreign_keys = inspector.get_foreign_keys(table_name)
                    primary_keys = inspector.get_pk_constraint(table_name)
                    
                    # Escribir estructura
                    f.write(f"\n-- ============================================\n")
                    f.write(f"-- TABLA: {table_name}\n")
                    f.write(f"-- ============================================\n\n")
                    
                    # Crear tabla
                    f.write(f"CREATE TABLE IF NOT EXISTS {table_name} (\n")
                    column_defs = []
                    for col in columns:
                        col_def = f"    {col['name']} {col['type']}"
                        if not col['nullable']:
                            col_def += " NOT NULL"
                        if col.get('default') is not None:
                            col_def += f" DEFAULT {col['default']}"
                        column_defs.append(col_def)
                    f.write(",\n".join(column_defs))
                    
                    # Primary keys
                    if primary_keys['constrained_columns']:
                        pk_cols = ", ".join(primary_keys['constrained_columns'])
                        f.write(f",\n    PRIMARY KEY ({pk_cols})")
                    
                    f.write(f"\n);\n\n")
                    
                    # Foreign keys
                    if foreign_keys:
                        f.write(f"-- Foreign Keys:\n")
                        for fk in foreign_keys:
                            fk_cols = ", ".join(fk['constrained_columns'])
                            ref_table = fk['referred_table']
                            ref_cols = ", ".join(fk['referred_columns'])
                            f.write(f"--   {fk_cols} -> {ref_table}({ref_cols})\n")
                        f.write(f"\n")
                    
                    # Índices
                    if indexes:
                        f.write(f"-- Índices:\n")
                        for idx in indexes:
                            idx_cols = ", ".join(idx['column_names'])
                            unique = "UNIQUE " if idx.get('unique') else ""
                            f.write(f"--   {unique}INDEX {idx['name']} ON {table_name}({idx_cols})\n")
                        f.write(f"\n")
                    
                    # Obtener datos
                    f.write(f"-- Datos de la tabla {table_name}:\n")
                    result = conn.execute(text(f"SELECT * FROM {table_name}"))
                    rows = result.fetchall()
                    column_names = [col['name'] for col in columns]
                    
                    logger.info(f"   📊 Registros: {len(rows)}")
                    
                    # Guardar datos para JSON
                    all_data[table_name] = {
                        'columns': column_names,
                        'row_count': len(rows),
                        'data': []
                    }
                    
                    if rows:
                        # INSERT statements
                        for row in rows:
                            values = []
                            for i, value in enumerate(row):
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
                            
                            f.write(f"INSERT INTO {table_name} ({', '.join(column_names)}) VALUES ({', '.join(values)});\n")
                            
                            # Guardar para JSON
                            row_dict = {}
                            for i, col_name in enumerate(column_names):
                                value = row[i]
                                # Convertir tipos no serializables
                                if hasattr(value, 'isoformat'):  # datetime
                                    value = value.isoformat()
                                row_dict[col_name] = value
                            all_data[table_name]['data'].append(row_dict)
                    else:
                        f.write(f"-- No hay datos en esta tabla\n")
                    
                    f.write(f"\n")
        
        # Generar reporte detallado en texto
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("REPORTE DETALLADO DE BASE DE DATOS\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Base de datos: {database_url}\n\n")
            
            f.write("=" * 80 + "\n")
            f.write("RESUMEN GENERAL\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Total de tablas: {len(tables)}\n\n")
            
            total_records = 0
            for table_name in tables:
                columns = inspector.get_columns(table_name)
                with engine.connect() as conn:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                    count = result.scalar()
                    total_records += count
                    f.write(f"  {table_name}: {count} registros, {len(columns)} columnas\n")
            
            f.write(f"\nTotal de registros: {total_records}\n\n")
            
            # Detalles por tabla
            f.write("=" * 80 + "\n")
            f.write("DETALLES POR TABLA\n")
            f.write("=" * 80 + "\n\n")
            
            for table_name in tables:
                f.write(f"\n{'=' * 80}\n")
                f.write(f"TABLA: {table_name}\n")
                f.write(f"{'=' * 80}\n\n")
                
                # Estructura
                columns = inspector.get_columns(table_name)
                indexes = inspector.get_indexes(table_name)
                foreign_keys = inspector.get_foreign_keys(table_name)
                primary_keys = inspector.get_pk_constraint(table_name)
                
                f.write("COLUMNAS:\n")
                for col in columns:
                    col_info = f"  - {col['name']}: {col['type']}"
                    if not col['nullable']:
                        col_info += " (NOT NULL)"
                    if col.get('default') is not None:
                        col_info += f" DEFAULT {col['default']}"
                    f.write(col_info + "\n")
                
                if primary_keys['constrained_columns']:
                    f.write(f"\nPRIMARY KEY: {', '.join(primary_keys['constrained_columns'])}\n")
                
                if foreign_keys:
                    f.write(f"\nFOREIGN KEYS:\n")
                    for fk in foreign_keys:
                        fk_cols = ", ".join(fk['constrained_columns'])
                        ref_table = fk['referred_table']
                        ref_cols = ", ".join(fk['referred_columns'])
                        f.write(f"  - {fk_cols} -> {ref_table}({ref_cols})\n")
                
                if indexes:
                    f.write(f"\nÍNDICES:\n")
                    for idx in indexes:
                        idx_cols = ", ".join(idx['column_names'])
                        unique = "UNIQUE " if idx.get('unique') else ""
                        f.write(f"  - {unique}{idx['name']}: ({idx_cols})\n")
                
                # Datos
                with engine.connect() as conn:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                    count = result.scalar()
                    f.write(f"\nREGISTROS: {count}\n")
                    
                    if count > 0 and count <= 100:  # Mostrar solo si hay pocos registros
                        f.write(f"\nDATOS (primeros 100 registros):\n")
                        result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 100"))
                        rows = result.fetchall()
                        column_names = [col['name'] for col in columns]
                        
                        # Encabezados
                        f.write("  " + " | ".join(f"{name:20}" for name in column_names) + "\n")
                        f.write("  " + "-" * (len(column_names) * 23) + "\n")
                        
                        # Datos
                        for row in rows:
                            values = []
                            for value in row:
                                if value is None:
                                    values.append("NULL".ljust(20))
                                elif isinstance(value, str) and len(value) > 20:
                                    values.append((value[:17] + "...").ljust(20))
                                else:
                                    values.append(str(value).ljust(20))
                            f.write("  " + " | ".join(values) + "\n")
                    elif count > 100:
                        f.write(f"\n(La tabla tiene {count} registros. Ver archivo SQL para todos los datos)\n")
        
        # Guardar datos en JSON
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info("=" * 80)
        logger.info("✅ BACKUP COMPLETADO EXITOSAMENTE")
        logger.info("=" * 80)
        logger.info(f"📄 Archivos generados:")
        logger.info(f"   - SQL: {backup_file}")
        logger.info(f"   - Reporte: {report_file}")
        logger.info(f"   - JSON: {json_file}")
        logger.info("=" * 80)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al crear backup: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


if __name__ == "__main__":
    success = backup_database()
    if success:
        print("\n✅ Backup completado. Revisa la carpeta 'backups/' para ver los archivos.")
    else:
        print("\n❌ Error al crear backup. Revisa los logs.")
        exit(1)

