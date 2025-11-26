"""
Sistema de entrenamiento para detección de emociones usando dataset real.
"""

import logging
import os
import pickle
from typing import Dict, List, Tuple

import cv2
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

logger = logging.getLogger(__name__)

class EmotionTrainer:
    """
    Entrenador de modelo de detección de emociones.
    """
    
    def __init__(self, dataset_path: str = "data-entrenamiento/dataset-emotions"):
        """
        Inicializa el entrenador de emociones.
        
        Args:
            dataset_path (str): Ruta al dataset de emociones
        """
        self.dataset_path = dataset_path
        self.model = None
        self.label_encoder = None
        self.feature_extractor = None
        self.emotion_classes = ['Angry', 'Happy', 'Neutral', 'Sad', 'Surprise', 'Ahegao']
        
        logger.info(f"Entrenador de emociones inicializado con dataset: {dataset_path}")
    
    def load_dataset(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Carga el dataset de emociones.
        
        Returns:
            Tuple[np.ndarray, np.ndarray]: (X, y) características y etiquetas
        """
        try:
            logger.info("Cargando dataset de emociones...")
            
            # Cargar CSV con rutas y etiquetas
            csv_path = os.path.join(self.dataset_path, "data.csv")
            df = pd.read_csv(csv_path)
            
            X = []  # Características (imágenes)
            y = []  # Etiquetas (emociones)
            
            total_images = len(df)
            logger.info(f"Procesando {total_images} imágenes...")
            
            for idx, row in df.iterrows():
                if idx % 1000 == 0:
                    logger.info(f"Procesando imagen {idx}/{total_images}")
                
                # Ruta completa de la imagen
                image_path = os.path.join(self.dataset_path, row['path'])
                
                # Verificar que la imagen existe
                if not os.path.exists(image_path):
                    continue
                
                try:
                    # Cargar imagen
                    image = cv2.imread(image_path)
                    if image is None:
                        continue
                    
                    # Convertir a escala de grises
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    
                    # Redimensionar a tamaño estándar
                    resized = cv2.resize(gray, (48, 48))
                    
                    # Extraer características (HOG)
                    features = self._extract_hog_features(resized)
                    
                    X.append(features)
                    y.append(row['label'])
                    
                except Exception as e:
                    logger.warning(f"Error al procesar imagen {image_path}: {e}")
                    continue
            
            X = np.array(X)
            y = np.array(y)
            
            logger.info(f"Dataset cargado: {X.shape[0]} imágenes, {X.shape[1]} características")
            logger.info(f"Distribución de clases: {np.unique(y, return_counts=True)}")
            
            return X, y
            
        except Exception as e:
            logger.error(f"Error al cargar dataset: {e}")
            return np.array([]), np.array([])
    
    def _extract_hog_features(self, image: np.ndarray) -> np.ndarray:
        """
        Extrae características HOG de una imagen.
        
        Args:
            image (np.ndarray): Imagen en escala de grises
            
        Returns:
            np.ndarray: Características HOG
        """
        try:
            # Configurar descriptor HOG
            hog = cv2.HOGDescriptor(
                _winSize=(48, 48),
                _blockSize=(16, 16),
                _blockStride=(8, 8),
                _cellSize=(8, 8),
                _nbins=9
            )
            
            # Calcular características HOG
            features = hog.compute(image)
            
            return features.flatten()
            
        except Exception as e:
            logger.error(f"Error al extraer características HOG: {e}")
            return np.array([])
    
    def train_model(self, X: np.ndarray, y: np.ndarray, test_size: float = 0.2) -> Dict:
        """
        Entrena el modelo de detección de emociones.
        
        Args:
            X (np.ndarray): Características
            y (np.ndarray): Etiquetas
            test_size (float): Proporción de datos para test
            
        Returns:
            Dict: Métricas de entrenamiento
        """
        try:
            logger.info("Iniciando entrenamiento del modelo...")
            
            # Dividir datos en entrenamiento y prueba
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42, stratify=y
            )
            
            logger.info(f"Datos de entrenamiento: {X_train.shape[0]} muestras")
            logger.info(f"Datos de prueba: {X_test.shape[0]} muestras")
            
            # Entrenar modelo Random Forest
            logger.info("Entrenando Random Forest...")
            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                n_jobs=-1
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluar modelo
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Generar reporte de clasificación
            report = classification_report(y_test, y_pred, output_dict=True)
            
            metrics = {
                'accuracy': accuracy,
                'classification_report': report,
                'n_train_samples': X_train.shape[0],
                'n_test_samples': X_test.shape[0],
                'n_features': X_train.shape[1]
            }
            
            logger.info(f"Modelo entrenado exitosamente. Precisión: {accuracy:.4f}")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error al entrenar modelo: {e}")
            return {}
    
    def save_model(self, model_path: str = "models/emotion_model.pkl") -> bool:
        """
        Guarda el modelo entrenado.
        
        Args:
            model_path (str): Ruta para guardar el modelo
            
        Returns:
            bool: True si se guardó exitosamente
        """
        try:
            if self.model is None:
                logger.error("No hay modelo entrenado para guardar")
                return False
            
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            
            # Guardar modelo
            joblib.dump(self.model, model_path)
            
            # Guardar metadatos
            metadata = {
                'emotion_classes': self.emotion_classes,
                'model_type': 'RandomForest',
                'feature_type': 'HOG'
            }
            
            metadata_path = model_path.replace('.pkl', '_metadata.pkl')
            with open(metadata_path, 'wb') as f:
                pickle.dump(metadata, f)
            
            logger.info(f"Modelo guardado en: {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error al guardar modelo: {e}")
            return False
    
    def load_model(self, model_path: str = "models/emotion_model.pkl") -> bool:
        """
        Carga un modelo pre-entrenado.
        
        Args:
            model_path (str): Ruta del modelo
            
        Returns:
            bool: True si se cargó exitosamente
        """
        try:
            if not os.path.exists(model_path):
                logger.error(f"Modelo no encontrado: {model_path}")
                return False
            
            # Cargar modelo
            self.model = joblib.load(model_path)
            
            # Cargar metadatos
            metadata_path = model_path.replace('.pkl', '_metadata.pkl')
            if os.path.exists(metadata_path):
                with open(metadata_path, 'rb') as f:
                    metadata = pickle.load(f)
                    self.emotion_classes = metadata.get('emotion_classes', self.emotion_classes)
            
            logger.info(f"Modelo cargado desde: {model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error al cargar modelo: {e}")
            return False
    
    def predict_emotion(self, face_image: np.ndarray) -> Dict:
        """
        Predice la emoción de una imagen de cara.
        
        Args:
            face_image (np.ndarray): Imagen de la cara
            
        Returns:
            Dict: Predicción de emoción con confianza
        """
        try:
            if self.model is None:
                logger.error("Modelo no cargado")
                return {}
            
            # Preprocesar imagen
            if len(face_image.shape) == 3:
                gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            else:
                gray = face_image
            
            # Redimensionar
            resized = cv2.resize(gray, (48, 48))
            
            # Extraer características
            features = self._extract_hog_features(resized)
            
            if len(features) == 0:
                return {}
            
            # Predecir
            features = features.reshape(1, -1)
            prediction = self.model.predict(features)[0]
            probabilities = self.model.predict_proba(features)[0]
            
            # Crear resultado
            result = {
                'emotion': prediction,
                'confidence': float(np.max(probabilities)),
                'all_probabilities': {
                    class_name: float(prob) 
                    for class_name, prob in zip(self.model.classes_, probabilities)
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error al predecir emoción: {e}")
            return {}
    
    def train_full_pipeline(self) -> Dict:
        """
        Ejecuta el pipeline completo de entrenamiento.
        
        Returns:
            Dict: Métricas de entrenamiento
        """
        try:
            logger.info("Iniciando pipeline completo de entrenamiento...")
            
            # 1. Cargar dataset
            X, y = self.load_dataset()
            
            if len(X) == 0:
                logger.error("No se pudieron cargar datos del dataset")
                return {}
            
            # 2. Entrenar modelo
            metrics = self.train_model(X, y)
            
            if not metrics:
                logger.error("Error en el entrenamiento")
                return {}
            
            # 3. Guardar modelo
            if self.save_model():
                logger.info("Pipeline de entrenamiento completado exitosamente")
            else:
                logger.warning("Modelo entrenado pero no se pudo guardar")
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error en pipeline de entrenamiento: {e}")
            return {}

def main():
    """
    Función principal para entrenar el modelo.
    """
    # Configurar logging
    logging.basicConfig(level=logging.INFO)
    
    print("🎭 ENTRENAMIENTO DE MODELO DE EMOCIONES")
    print("=" * 50)
    
    # Crear entrenador
    trainer = EmotionTrainer()
    
    # Ejecutar entrenamiento
    metrics = trainer.train_full_pipeline()
    
    if metrics:
        print(f"\n✅ Entrenamiento completado exitosamente!")
        print(f"📊 Precisión: {metrics['accuracy']:.4f}")
        print(f"📈 Muestras de entrenamiento: {metrics['n_train_samples']}")
        print(f"🧪 Muestras de prueba: {metrics['n_test_samples']}")
        print(f"🔢 Características: {metrics['n_features']}")
        
        print("\n📋 Reporte de clasificación:")
        for emotion, scores in metrics['classification_report'].items():
            if emotion not in ['accuracy', 'macro avg', 'weighted avg']:
                print(f"  {emotion}: {scores['precision']:.3f} precision, {scores['recall']:.3f} recall")
    else:
        print("\n❌ Error en el entrenamiento")

if __name__ == "__main__":
    main()
