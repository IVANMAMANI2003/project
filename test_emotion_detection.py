"""
Script de prueba para el modelo de detección de emociones.
Prueba el entrenamiento automático y la detección de emociones.
"""

import logging
import sys

import cv2
import numpy as np

# Configurar logging para ver el progreso
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_emotion_detection():
    """
    Prueba el modelo de detección de emociones.
    """
    print("=" * 60)
    print("🧪 PRUEBA DE DETECCIÓN DE EMOCIONES")
    print("=" * 60)
    print()
    
    try:
        # Importar el modelo
        print("📦 Importando EmotionDetectionModel...")
        from models.emotion_face import EmotionDetectionModel
        print("✅ Importación exitosa")
        print()
        
        # Inicializar el modelo (se entrenará automáticamente si no existe)
        print("🚀 Inicializando modelo...")
        print("   (Esto puede tardar varios minutos si es la primera vez)")
        print()
        
        emotion_model = EmotionDetectionModel()
        print("✅ Modelo inicializado")
        print()
        
        # Verificar si el modelo se cargó o entrenó
        if emotion_model.emotion_model is not None:
            print("✅ Modelo de emociones disponible")
            print(f"   Clases de emociones: {emotion_model.emotion_classes}")
            print()
        else:
            print("⚠️  Modelo no disponible, usando simulación")
            print()
        
        # Probar con una imagen de prueba (si tienes cámara)
        print("📷 Probando detección de emociones...")
        print("   (Presiona 'q' para salir)")
        print()
        
        # Intentar abrir la cámara
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("⚠️  No se pudo abrir la cámara")
            print("   Creando imagen de prueba sintética...")
            
            # Crear una imagen de prueba sintética
            test_image = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(test_image, "Test Image", (200, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            # Probar detección en la imagen sintética
            emotions = emotion_model.detect_emotions_in_frame(test_image)
            
            if emotions:
                print(f"✅ Se detectaron {len(emotions)} cara(s) con emociones:")
                for i, emotion_data in enumerate(emotions):
                    print(f"   Cara {i+1}:")
                    print(f"      Emoción dominante: {emotion_data['dominant_emotion']}")
                    print(f"      Confianza: {emotion_data['emotion_confidence']:.2f}")
            else:
                print("ℹ️  No se detectaron caras en la imagen de prueba")
            
            cap.release()
            return
        
        # Probar con la cámara en vivo
        print("📹 Cámara abierta. Mostrando detección en tiempo real...")
        print()
        
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detectar emociones cada 10 frames (para no sobrecargar)
            if frame_count % 10 == 0:
                emotions = emotion_model.detect_emotions_in_frame(frame)
                
                # Dibujar resultados en el frame
                for emotion_data in emotions:
                    top, right, bottom, left = emotion_data['face_location']
                    
                    # Dibujar rectángulo alrededor de la cara
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    
                    # Mostrar emoción y confianza
                    emotion_text = f"{emotion_data['dominant_emotion']}: {emotion_data['emotion_confidence']:.2f}"
                    cv2.putText(frame, emotion_text, (left, top - 10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Mostrar frame
            cv2.imshow('Detección de Emociones - Presiona Q para salir', frame)
            
            # Salir con 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print()
        print("✅ Prueba completada exitosamente")
        
    except Exception as e:
        logger.error(f"❌ Error en la prueba: {e}", exc_info=True)
        print()
        print(f"❌ Error: {e}")
        print("   Revisa los logs para más detalles")
        return False
    
    return True

if __name__ == "__main__":
    print()
    success = test_emotion_detection()
    print()
    
    if success:
        print("=" * 60)
        print("✅ TODAS LAS PRUEBAS COMPLETADAS")
        print("=" * 60)
    else:
        print("=" * 60)
        print("❌ HUBO ERRORES EN LAS PRUEBAS")
        print("=" * 60)
    
    print()

