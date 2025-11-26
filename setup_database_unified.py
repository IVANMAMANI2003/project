"""
Script unificado para crear todas las tablas de la base de datos.
Este script reemplaza los scripts SQL individuales y usa database_manager.py
para crear todas las tablas de forma consistente.
"""

import logging
import sys

from config import Config
from database.database_manager import DatabaseManager

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_database():
    """
    Crea todas las tablas de la base de datos usando database_manager.
    NO elimina tablas ni datos existentes - solo crea las que faltan.
    """
    try:
        logger.info("=" * 60)
        logger.info("Inicializando base de datos unificada")
        logger.info("=" * 60)
        logger.info("")
        logger.info("⚠️  IMPORTANTE: Este script NO elimina tablas ni datos existentes.")
        logger.info("                Solo crea las tablas que no existen.")
        logger.info("")
        
        # Inicializar database manager (esto crea todas las tablas automáticamente)
        logger.info("Creando gestor de base de datos...")
        db_manager = DatabaseManager()
        
        logger.info("✅ Base de datos inicializada exitosamente")
        logger.info(f"   URL: {Config.DATABASE_URL}")
        logger.info("")
        logger.info("Tablas disponibles:")
        logger.info("  ✅ students")
        logger.info("  ✅ class_sessions")
        logger.info("  ✅ attendances")
        logger.info("  ✅ emotion_records")
        logger.info("  ✅ facial_emotion_records")
        logger.info("  ✅ system_logs")
        logger.info("  ✅ system_configurations")
        logger.info("  ✅ conversations")
        logger.info("  ✅ conversation_turns")
        logger.info("")
        logger.info("NOTA: Este script NO elimina tablas ni datos existentes.")
        logger.info("      Solo crea las tablas que no existen.")
        logger.info("")
        logger.info("=" * 60)
        logger.info("✅ Setup completado exitosamente")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error al inicializar base de datos: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)

