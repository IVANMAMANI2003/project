"""
Script de prueba para el modelo ResNet50 de emociones faciales usando cámara web.
"""

import logging
import os
import sys
from pathlib import Path

import cv2
import numpy as np

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    import tensorflow as tf
    from tensorflow import keras
    logger.info("✅ TensorFlow importado correctamente")
except ImportError:
    logger.error("❌ TensorFlow no está instalado. Instala con: pip install tensorflow")
    sys.exit(1)

try:
    from mtcnn import MTCNN
    logger.info("✅ MTCNN importado correctamente")
except ImportError:
    logger.error("❌ MTCNN no está instalado. Instala con: pip install mtcnn")
    sys.exit(1)

# Importar el módulo de inferencia
sys.path.insert(0, str(Path(__file__).parent))
from resnet50_emotion_model import ResNet50EmotionModel


def test_camera():
    """Prueba el modelo con la cámara web."""
    
    logger.info("=" * 60)
    logger.info("📷 PRUEBA DE MODELO RESNET50 CON CÁMARA")
    logger.info("=" * 60)
    
    # Inicializar modelo
    logger.info("\n📦 Cargando modelo...")
    try:
        model = ResNet50EmotionModel()
        logger.info("✅ Modelo cargado correctamente")
        logger.info(f"✅ Clases de emociones: {model.emotion_classes}")
    except Exception as e:
        logger.error(f"❌ Error al cargar el modelo: {e}")
        logger.error("💡 Asegúrate de haber entrenado el modelo primero:")
        logger.error("   python models/cnn_emotion_detection/train_resnet50_emotion.py")
        return False
    
    # Inicializar cámara
    logger.info("\n📹 Iniciando cámara web...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        logger.error("❌ No se pudo abrir la cámara")
        return False
    
    # Configurar resolución
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    logger.info("✅ Cámara iniciada")
    logger.info("\n" + "=" * 60)
    logger.info("CONTROLES:")
    logger.info("  - Presiona 'q' para salir")
    logger.info("  - Presiona 's' para guardar captura")
    logger.info("=" * 60 + "\n")
    
    frame_count = 0
    save_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("⚠️  No se pudo leer frame de la cámara")
                break
            
            frame_count += 1
            
            # Procesar cada 5 frames (para mejor rendimiento)
            if frame_count % 5 == 0:
                # Detectar emociones
                results = model.detect_emotions_in_frame(frame)
                
                # Dibujar resultados
                for result in results:
                    # Obtener coordenadas de la cara
                    x, y, w, h = result['face_box']
                    
                    # Dibujar rectángulo alrededor de la cara
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    
                    # Obtener emoción y confianza
                    emotion = result['dominant_emotion']
                    confidence = result['confidence']
                    
                    # Texto de emoción
                    emotion_text = f"{emotion}: {confidence:.2f}"
                    
                    # Color según confianza
                    if confidence > 0.7:
                        color = (0, 255, 0)  # Verde
                    elif confidence > 0.5:
                        color = (0, 165, 255)  # Naranja
                    else:
                        color = (0, 0, 255)  # Rojo
                    
                    # Dibujar texto de emoción
                    cv2.putText(frame, emotion_text, (x, y - 10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                    
                    # Mostrar todas las emociones con sus probabilidades
                    y_offset = y + h + 20
                    for i, (emo, prob) in enumerate(result['all_emotions'].items()):
                        text = f"{emo}: {prob:.2f}"
                        cv2.putText(frame, text, (x, y_offset + i * 20),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Mostrar FPS
            fps_text = f"FPS: {int(cap.get(cv2.CAP_PROP_FPS))}"
            cv2.putText(frame, fps_text, (10, 30),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Mostrar frame
            cv2.imshow('ResNet50 Emotion Detection - Presiona Q para salir', frame)
            
            # Manejar teclas
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                logger.info("\n👋 Cerrando aplicación...")
                break
            elif key == ord('s'):
                # Guardar captura
                save_path = f"models/cnn_emotion_detection/capture_{save_count:04d}.jpg"
                cv2.imwrite(save_path, frame)
                save_count += 1
                logger.info(f"📸 Captura guardada: {save_path}")
    
    except KeyboardInterrupt:
        logger.info("\n⚠️  Interrumpido por el usuario")
    except Exception as e:
        logger.error(f"\n❌ Error durante la ejecución: {e}", exc_info=True)
    finally:
        # Limpiar
        cap.release()
        cv2.destroyAllWindows()
        logger.info("✅ Cámara cerrada")
    
    return True

if __name__ == "__main__":
    try:
        success = test_camera()
        if success:
            logger.info("\n✅ Prueba completada exitosamente")
        else:
            logger.error("\n❌ Prueba falló")
            sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Error fatal: {e}", exc_info=True)
        sys.exit(1)

