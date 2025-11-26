"""
Script de entrenamiento para modelo de reconocimiento de emociones faciales usando ResNet50.
Entrena un modelo CNN basado en ResNet50 preentrenada en ImageNet.
"""

import logging
import os
import sys
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Verificar GPU
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import callbacks, layers, models, optimizers
    from tensorflow.keras.applications import ResNet50
    from tensorflow.keras.preprocessing.image import ImageDataGenerator

    # Configurar GPU si está disponible
    physical_devices = tf.config.list_physical_devices('GPU')
    if physical_devices:
        logger.info(f"✅ GPU detectada: {physical_devices[0]}")
        try:
            tf.config.experimental.set_memory_growth(physical_devices[0], True)
        except:
            pass
    else:
        logger.info("ℹ️  Usando CPU (GPU no disponible)")
except ImportError as e:
    logger.error(f"❌ Error al importar TensorFlow: {e}")
    logger.error("Instala TensorFlow con: pip install tensorflow")
    sys.exit(1)

try:
    from mtcnn import MTCNN
    logger.info("✅ MTCNN disponible")
except ImportError:
    logger.error("❌ MTCNN no está instalado. Instala con: pip install mtcnn")
    sys.exit(1)

import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import train_test_split

# Configuración
DATASET_PATH = "data-entrenamiento/dataset-emotions"
MODEL_SAVE_PATH = "models/cnn_emotion_detection/emotion_model_resnet50.h5"
IMAGE_SIZE = (183, 183)
BATCH_SIZE = 32
EPOCHS_INITIAL = 10  # Entrenar solo clasificador
EPOCHS_FULL = 20     # Entrenar todo el modelo
LEARNING_RATE = 0.001
VALIDATION_SPLIT = 0.15
TEST_SPLIT = 0.15

class EmotionDatasetLoader:
    """Carga y preprocesa el dataset de emociones."""
    
    def __init__(self, dataset_path: str, image_size: Tuple[int, int] = (183, 183)):
        self.dataset_path = Path(dataset_path)
        self.image_size = image_size
        self.mtcnn = MTCNN()
        self.emotion_folders = []
        self.emotion_labels = []
        
    def load_emotion_folders(self) -> List[str]:
        """Detecta las carpetas de emociones en el dataset."""
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset no encontrado en: {self.dataset_path}")
        
        # Buscar carpetas (excluir archivos como data.csv)
        folders = [f.name for f in self.dataset_path.iterdir() 
                  if f.is_dir() and not f.name.startswith('.')]
        
        folders.sort()
        logger.info(f"📁 Carpetas de emociones encontradas: {folders}")
        return folders
    
    def detect_and_align_face(self, image: np.ndarray) -> np.ndarray:
        """Detecta y alinea una cara usando MTCNN."""
        try:
            # MTCNN espera RGB
            if len(image.shape) == 2:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
            else:
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detectar cara
            faces = self.mtcnn.detect_faces(image_rgb)
            
            if not faces:
                # Si no se detecta cara, usar la imagen completa
                return cv2.resize(image, self.image_size)
            
            # Obtener la cara con mayor confianza
            face = max(faces, key=lambda x: x['confidence'])
            x, y, w, h = face['box']
            
            # Añadir margen
            margin = 0.2
            x = max(0, int(x - w * margin))
            y = max(0, int(y - h * margin))
            w = int(w * (1 + 2 * margin))
            h = int(h * (1 + 2 * margin))
            
            # Extraer y redimensionar
            face_region = image_rgb[y:y+h, x:x+w]
            if face_region.size == 0:
                return cv2.resize(image, self.image_size)
            
            face_resized = cv2.resize(face_region, self.image_size)
            return face_resized
            
        except Exception as e:
            logger.warning(f"Error al detectar cara: {e}. Usando imagen completa.")
            return cv2.resize(image, self.image_size)
    
    def load_images_from_folder(self, folder_path: Path, emotion_label: int) -> Tuple[np.ndarray, np.ndarray]:
        """Carga imágenes de una carpeta y las preprocesa."""
        images = []
        labels = []
        
        # Extensiones soportadas
        extensions = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
        
        image_files = [f for f in folder_path.iterdir() 
                      if f.suffix in extensions]
        
        logger.info(f"📸 Cargando {len(image_files)} imágenes de {folder_path.name}...")
        
        for img_file in image_files:
            try:
                # Leer imagen
                image = cv2.imread(str(img_file))
                if image is None:
                    continue
                
                # Detectar y alinear cara
                face_image = self.detect_and_align_face(image)
                
                # Convertir a RGB si es necesario
                if len(face_image.shape) == 2:
                    face_image = cv2.cvtColor(face_image, cv2.COLOR_GRAY2RGB)
                elif face_image.shape[2] == 4:  # RGBA
                    face_image = cv2.cvtColor(face_image, cv2.COLOR_RGBA2RGB)
                
                # Normalizar a [0, 1]
                face_image = face_image.astype(np.float32) / 255.0
                
                images.append(face_image)
                labels.append(emotion_label)
                
            except Exception as e:
                logger.warning(f"Error al procesar {img_file}: {e}")
                continue
        
        logger.info(f"✅ {len(images)} imágenes cargadas de {folder_path.name}")
        return np.array(images), np.array(labels)
    
    def load_dataset(self) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """Carga todo el dataset."""
        emotion_folders = self.load_emotion_folders()
        self.emotion_folders = emotion_folders
        
        all_images = []
        all_labels = []
        
        for idx, folder_name in enumerate(emotion_folders):
            folder_path = self.dataset_path / folder_name
            images, labels = self.load_images_from_folder(folder_path, idx)
            
            if len(images) > 0:
                all_images.append(images)
                all_labels.append(labels)
        
        # Concatenar todo
        X = np.concatenate(all_images, axis=0)
        y = np.concatenate(all_labels, axis=0)
        
        logger.info(f"📊 Dataset completo: {len(X)} imágenes, {len(emotion_folders)} clases")
        logger.info(f"📊 Distribución: {np.bincount(y)}")
        
        return X, y, emotion_folders

def create_resnet50_model(num_classes: int, image_size: Tuple[int, int]) -> models.Model:
    """Crea el modelo ResNet50 con clasificador personalizado."""
    
    # Base ResNet50 preentrenada (sin top)
    base_model = ResNet50(
        weights='imagenet',
        include_top=False,
        input_shape=(*image_size, 3)
    )
    
    # Congelar capas base inicialmente
    base_model.trainable = False
    
    # Construir modelo completo
    inputs = keras.Input(shape=(*image_size, 3))
    
    # Aplicar ResNet50
    x = base_model(inputs, training=False)
    
    # Global Average Pooling
    x = layers.GlobalAveragePooling2D()(x)
    
    # Dropout para regularización
    x = layers.Dropout(0.5)(x)
    
    # Clasificador Dense
    x = layers.Dense(512, activation='relu')(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    
    # Capa de salida
    outputs = layers.Dense(num_classes, activation='softmax')(x)
    
    model = models.Model(inputs, outputs)
    
    return model, base_model

def create_data_generators(X_train, y_train, X_val, y_val, X_test, y_test, 
                          batch_size: int = 32):
    """Crea generadores de datos con data augmentation."""
    
    # Data augmentation para entrenamiento
    train_datagen = ImageDataGenerator(
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        horizontal_flip=True,
        brightness_range=[0.8, 1.2],
        zoom_range=0.1,
        fill_mode='nearest'
    )
    
    # Sin augmentation para validación y test
    val_test_datagen = ImageDataGenerator()
    
    # Convertir labels a categorical
    from tensorflow.keras.utils import to_categorical
    y_train_cat = to_categorical(y_train)
    y_val_cat = to_categorical(y_val)
    y_test_cat = to_categorical(y_test)
    
    train_generator = train_datagen.flow(
        X_train, y_train_cat,
        batch_size=batch_size,
        shuffle=True
    )
    
    val_generator = val_test_datagen.flow(
        X_val, y_val_cat,
        batch_size=batch_size,
        shuffle=False
    )
    
    test_generator = val_test_datagen.flow(
        X_test, y_test_cat,
        batch_size=batch_size,
        shuffle=False
    )
    
    return train_generator, val_generator, test_generator

def train_model():
    """Función principal de entrenamiento."""
    
    logger.info("=" * 60)
    logger.info("🚀 ENTRENAMIENTO DE MODELO RESNET50 PARA EMOCIONES")
    logger.info("=" * 60)
    
    # 1. Cargar dataset
    logger.info("\n📦 Paso 1: Cargando dataset...")
    loader = EmotionDatasetLoader(DATASET_PATH, IMAGE_SIZE)
    X, y, emotion_classes = loader.load_dataset()
    
    if len(X) == 0:
        logger.error("❌ No se encontraron imágenes en el dataset")
        return
    
    logger.info(f"✅ Dataset cargado: {X.shape}")
    logger.info(f"✅ Clases: {emotion_classes}")
    
    # 2. Dividir dataset (70/15/15)
    logger.info("\n📊 Paso 2: Dividiendo dataset (70/15/15)...")
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=TEST_SPLIT, random_state=42, stratify=y
    )
    
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=VALIDATION_SPLIT / (1 - TEST_SPLIT), 
        random_state=42, stratify=y_temp
    )
    
    logger.info(f"✅ Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
    
    # 3. Crear modelo
    logger.info("\n🏗️  Paso 3: Creando modelo ResNet50...")
    model, base_model = create_resnet50_model(len(emotion_classes), IMAGE_SIZE)
    
    # Compilar modelo
    model.compile(
        optimizer=optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    logger.info("✅ Modelo creado")
    model.summary()
    
    # 4. Crear generadores de datos
    logger.info("\n🔄 Paso 4: Creando generadores de datos con augmentation...")
    train_gen, val_gen, test_gen = create_data_generators(
        X_train, y_train, X_val, y_val, X_test, y_test, BATCH_SIZE
    )
    
    # 5. Callbacks
    callbacks_list = [
        callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        ),
        callbacks.ModelCheckpoint(
            MODEL_SAVE_PATH,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        )
    ]
    
    # 6. Entrenar solo clasificador (Fase 1)
    logger.info("\n🎓 Paso 5: Fase 1 - Entrenando solo clasificador (capas congeladas)...")
    logger.info(f"   Épocas: {EPOCHS_INITIAL}")
    
    history_phase1 = model.fit(
        train_gen,
        epochs=EPOCHS_INITIAL,
        validation_data=val_gen,
        callbacks=callbacks_list,
        verbose=1
    )
    
    # 7. Descongelar y entrenar todo (Fase 2)
    logger.info("\n🎓 Paso 6: Fase 2 - Descongelando ResNet50 y entrenando todo...")
    
    # Descongelar últimas capas de ResNet50
    base_model.trainable = True
    for layer in base_model.layers[:-30]:  # Congelar primeras capas
        layer.trainable = False
    
    # Recompilar con learning rate más bajo
    model.compile(
        optimizer=optimizers.Adam(learning_rate=LEARNING_RATE / 10),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    logger.info(f"   Épocas: {EPOCHS_FULL}")
    
    history_phase2 = model.fit(
        train_gen,
        epochs=EPOCHS_FULL,
        validation_data=val_gen,
        callbacks=callbacks_list,
        verbose=1,
        initial_epoch=EPOCHS_INITIAL
    )
    
    # 8. Evaluar en test
    logger.info("\n📊 Paso 7: Evaluando en conjunto de test...")
    test_loss, test_accuracy = model.evaluate(test_gen, verbose=1)
    logger.info(f"✅ Test Accuracy: {test_accuracy:.4f}")
    
    # 9. Predicciones y métricas detalladas
    logger.info("\n📈 Paso 8: Calculando métricas detalladas...")
    
    # Obtener predicciones
    y_pred_proba = model.predict(X_test, verbose=0)
    y_pred = np.argmax(y_pred_proba, axis=1)
    
    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)
    logger.info(f"✅ Test Accuracy: {accuracy:.4f}")
    
    # F1-score por clase
    f1_scores = f1_score(y_test, y_pred, average=None)
    logger.info("\n📊 F1-Score por emoción:")
    for i, emotion in enumerate(emotion_classes):
        logger.info(f"   {emotion}: {f1_scores[i]:.4f}")
    
    # F1-score promedio
    f1_macro = f1_score(y_test, y_pred, average='macro')
    f1_weighted = f1_score(y_test, y_pred, average='weighted')
    logger.info(f"\n✅ F1-Score Macro: {f1_macro:.4f}")
    logger.info(f"✅ F1-Score Weighted: {f1_weighted:.4f}")
    
    # Classification report
    logger.info("\n📋 Classification Report:")
    report = classification_report(y_test, y_pred, target_names=emotion_classes)
    logger.info(f"\n{report}")
    
    # Matriz de confusión
    cm = confusion_matrix(y_test, y_pred)
    
    # Guardar matriz de confusión
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=emotion_classes, yticklabels=emotion_classes)
    plt.title('Matriz de Confusión - ResNet50 Emotion Model')
    plt.ylabel('Etiqueta Real')
    plt.xlabel('Etiqueta Predicha')
    plt.tight_layout()
    plt.savefig('models/cnn_emotion_detection/confusion_matrix.png')
    logger.info("✅ Matriz de confusión guardada en: models/cnn_emotion_detection/confusion_matrix.png")
    plt.close()
    
    # Guardar historial de entrenamiento
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history_phase1.history['accuracy'] + history_phase2.history['accuracy'], label='Train')
    plt.plot(history_phase1.history['val_accuracy'] + history_phase2.history['val_accuracy'], label='Val')
    plt.title('Model Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(history_phase1.history['loss'] + history_phase2.history['loss'], label='Train')
    plt.plot(history_phase1.history['val_loss'] + history_phase2.history['val_loss'], label='Val')
    plt.title('Model Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('models/cnn_emotion_detection/training_history.png')
    logger.info("✅ Historial de entrenamiento guardado en: models/cnn_emotion_detection/training_history.png")
    plt.close()
    
    # Guardar información del modelo
    import json
    model_info = {
        'emotion_classes': emotion_classes,
        'image_size': IMAGE_SIZE,
        'test_accuracy': float(accuracy),
        'f1_macro': float(f1_macro),
        'f1_weighted': float(f1_weighted),
        'f1_per_class': {emotion: float(score) for emotion, score in zip(emotion_classes, f1_scores)}
    }
    
    with open('models/cnn_emotion_detection/model_info.json', 'w') as f:
        json.dump(model_info, f, indent=2)
    
    logger.info("\n" + "=" * 60)
    logger.info("✅ ENTRENAMIENTO COMPLETADO")
    logger.info("=" * 60)
    logger.info(f"📁 Modelo guardado en: {MODEL_SAVE_PATH}")
    logger.info(f"📊 Test Accuracy: {accuracy:.4f}")
    logger.info(f"📊 F1-Score Macro: {f1_macro:.4f}")

if __name__ == "__main__":
    # Crear directorio si no existe
    os.makedirs("models/cnn_emotion_detection", exist_ok=True)
    
    try:
        train_model()
    except KeyboardInterrupt:
        logger.info("\n⚠️  Entrenamiento interrumpido por el usuario")
    except Exception as e:
        logger.error(f"\n❌ Error durante el entrenamiento: {e}", exc_info=True)
        sys.exit(1)

