"""
Script de prueba simple para el modelo de detección de emociones.
Solo verifica que el modelo se inicialice correctamente.
"""

import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("=" * 60)
print("🧪 PRUEBA SIMPLE DE DETECCIÓN DE EMOCIONES")
print("=" * 60)
print()

try:
    print("📦 Importando EmotionDetectionModel...")
    from models.emotion_face import EmotionDetectionModel
    print("✅ Importación exitosa")
    print()
    
    print("🚀 Inicializando modelo...")
    print("   (Si es la primera vez, esto entrenará el modelo automáticamente)")
    print("   (Esto puede tardar varios minutos...)")
    print()
    
    emotion_model = EmotionDetectionModel()
    
    print()
    print("✅ Modelo inicializado correctamente")
    print()
    
    if emotion_model.emotion_model is not None:
        print("✅ Modelo de emociones cargado/entrenado exitosamente")
        print(f"   Clases de emociones: {emotion_model.emotion_classes}")
        print(f"   Ruta del modelo: {emotion_model.model_path}")
        print()
        print("🎉 ¡Todo funciona correctamente!")
    else:
        print("⚠️  Modelo no disponible")
        print("   El modelo debería haberse entrenado automáticamente")
        print("   Revisa los logs para ver qué pasó")
    
    print()
    print("=" * 60)
    print("✅ PRUEBA COMPLETADA")
    print("=" * 60)
    
except Exception as e:
    print()
    print("❌ Error durante la prueba:")
    print(f"   {e}")
    print()
    import traceback
    traceback.print_exc()
    print()
    print("=" * 60)
    print("❌ PRUEBA FALLIDA")
    print("=" * 60)

