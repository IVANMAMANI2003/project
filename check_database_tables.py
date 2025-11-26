"""
Script para verificar las tablas existentes en la base de datos
sin modificar nada.
"""

import logging

from sqlalchemy import create_engine, inspect, text

from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_database_tables():
    """
    Verifica las tablas existentes en la base de datos.
    """
    try:
        logger.info("=" * 60)
        logger.info("VERIFICACIÓN DE TABLAS EN LA BASE DE DATOS")
        logger.info("=" * 60)
        logger.info(f"URL: {Config.DATABASE_URL}")
        logger.info("")
        
        # Crear engine
        engine = create_engine(Config.DATABASE_URL, echo=False)
        
        # Usar inspector para verificar tablas
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        logger.info(f"Tablas existentes en la base de datos: {len(existing_tables)}")
        logger.info("")
        
        if existing_tables:
            logger.info("Lista de tablas:")
            for table in sorted(existing_tables):
                # Contar registros en cada tabla
                with engine.connect() as conn:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    logger.info(f"  ✅ {table}: {count} registros")
        else:
            logger.info("  ⚠️  No se encontraron tablas en la base de datos")
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("✅ Verificación completada")
        logger.info("=" * 60)
        logger.info("")
        logger.info("NOTA: Este script NO modifica la base de datos.")
        logger.info("      Solo lee información sobre las tablas existentes.")
        logger.info("")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al verificar base de datos: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

if __name__ == "__main__":
    check_database_tables()

