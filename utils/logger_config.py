"""
Configuración de logging para el sistema.
"""

import logging
import os
from datetime import datetime

from config import Config


def setup_logging(log_level: str = None, log_file: str = None) -> None:
    """
    Configura el sistema de logging.
    
    Args:
        log_level (str): Nivel de logging (DEBUG, INFO, WARNING, ERROR)
        log_file (str): Archivo de log
    """
    log_level = log_level or Config.LOG_LEVEL
    log_file = log_file or Config.LOG_FILE
    
    # Crear directorio de logs si no existe
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
    
    # Configurar formato de logging
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configurar nivel de logging
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Configurar logging básico
    logging.basicConfig(
        level=numeric_level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()  # También mostrar en consola
        ]
    )
    
    # Configurar logger específico para el sistema
    system_logger = logging.getLogger('attendance_system')
    system_logger.setLevel(numeric_level)
    
    # Crear handler para archivo de log del sistema
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(numeric_level)
        file_formatter = logging.Formatter(log_format, date_format)
        file_handler.setFormatter(file_formatter)
        system_logger.addHandler(file_handler)
    
    # Crear handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setLevel(numeric_level)
    console_formatter = logging.Formatter('%(levelname)s - %(name)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    system_logger.addHandler(console_handler)
    
    # Evitar duplicación de logs
    system_logger.propagate = False
    
    # Log inicial
    system_logger.info("Sistema de logging configurado")
    system_logger.info(f"Nivel de logging: {log_level}")
    system_logger.info(f"Archivo de log: {log_file}")

def get_logger(name: str) -> logging.Logger:
    """
    Obtiene un logger con el nombre especificado.
    
    Args:
        name (str): Nombre del logger
        
    Returns:
        logging.Logger: Logger configurado
    """
    return logging.getLogger(f'attendance_system.{name}')

def log_system_start() -> None:
    """
    Registra el inicio del sistema.
    """
    logger = get_logger('system')
    logger.info("=" * 50)
    logger.info("SISTEMA DE VISIÓN COMPUTACIONAL INICIADO")
    logger.info(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

def log_system_stop() -> None:
    """
    Registra la parada del sistema.
    """
    logger = get_logger('system')
    logger.info("=" * 50)
    logger.info("SISTEMA DE VISIÓN COMPUTACIONAL DETENIDO")
    logger.info(f"Fecha y hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

def log_error(error: Exception, context: str = None) -> None:
    """
    Registra un error con contexto.
    
    Args:
        error (Exception): Error a registrar
        context (str): Contexto del error
    """
    logger = get_logger('error')
    if context:
        logger.error(f"Error en {context}: {str(error)}", exc_info=True)
    else:
        logger.error(f"Error: {str(error)}", exc_info=True)

def log_performance(operation: str, duration: float, details: dict = None) -> None:
    """
    Registra información de rendimiento.
    
    Args:
        operation (str): Operación realizada
        duration (float): Duración en segundos
        details (dict): Detalles adicionales
    """
    logger = get_logger('performance')
    message = f"Operación '{operation}' completada en {duration:.3f} segundos"
    if details:
        message += f" - Detalles: {details}"
    logger.info(message)
