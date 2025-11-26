"""
Predictor de emociones usando el modelo CNN-VGG16
Maneja la carga del modelo y predicciones
"""
import os
import torch
import numpy as np
from PIL import Image
import cv2
from torchvision import transforms
import logging

from .emotion_cnn import EmotionCNN, EmotionVGG16, EmotionCustomCNN

logger = logging.getLogger(__name__)

class EmotionPredictor:
    """
    Clase principal para realizar predicciones de emociones
    """
    
    def __init__(self, model_path=None, model_type='custom', device='auto'):
        """
        Inicializa el predictor
        
        Args:
            model_path: Ruta al modelo entrenado (.pth)
            model_type: Tipo de modelo ('custom' o 'vgg16')
            device: Dispositivo a usar ('auto', 'cpu', 'cuda')
        """
        self.model_path = model_path
        self.model_type = model_type
        self.device = self._setup_device(device)
        self.model = None
        self.emotions = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
        self.emotion_emojis = {
            'angry': '😠',
            'disgust': '🤢', 
            'fear': '😨',
            'happy': '😊',
            'neutral': '😐',
            'sad': '😢',
            'surprise': '😲'
        }
        
        # Transformaciones para preprocesamiento
        self.transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=1),
            transforms.Resize((48, 48)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5])
        ])
        
        if model_path and os.path.exists(model_path):
            self.load_model()
    
    def _setup_device(self, device):
        """Configura el dispositivo de cómputo"""
        if device == 'auto':
            if torch.cuda.is_available():
                device = 'cuda'
                logger.info(f"🚀 Usando GPU: {torch.cuda.get_device_name(0)}")
            else:
                device = 'cpu'
                logger.info("💻 Usando CPU")
        
        return torch.device(device)
    
    def load_model(self):
        """Carga el modelo entrenado"""
        try:
            logger.info(f"📥 Cargando modelo desde: {self.model_path}")
            
            # Cargar checkpoint
            checkpoint = torch.load(self.model_path, map_location=self.device)
            
            # Crear modelo según el tipo
            if self.model_type == 'vgg16':
                self.model = EmotionVGG16(num_classes=7)
            else:
                self.model = EmotionCustomCNN(num_classes=7)
            
            # Cargar pesos
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.model.to(self.device)
            self.model.eval()
            
            # Actualizar emociones si están en el checkpoint
            if 'emotions' in checkpoint:
                self.emotions = checkpoint['emotions']
            
            logger.info(f"✅ Modelo {self.model_type} cargado exitosamente")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error cargando modelo: {e}")
            return False
    
    def preprocess_image(self, image):
        """
        Preprocesa una imagen para el modelo
        
        Args:
            image: PIL Image, numpy array o ruta de archivo
            
        Returns:
            torch.Tensor: Imagen preprocesada
        """
        # Convertir a PIL Image si es necesario
        if isinstance(image, str):
            image = Image.open(image)
        elif isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        
        # Aplicar transformaciones
        image_tensor = self.transform(image).unsqueeze(0)
        return image_tensor
    
    def detect_faces(self, image):
        """
        Detecta rostros en una imagen usando OpenCV
        
        Args:
            image: PIL Image o numpy array
            
        Returns:
            list: Lista de rostros detectados como PIL Images
        """
        # Convertir a numpy array si es necesario
        if isinstance(image, Image.Image):
            image_np = np.array(image)
        else:
            image_np = image.copy()
        
        # Convertir a escala de grises para detección
        if len(image_np.shape) == 3:
            gray = cv2.cvtColor(image_np, cv2.COLOR_RGB2GRAY)
        else:
            gray = image_np
        
        # Cargar clasificador de rostros
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Detectar rostros
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        face_images = []
        for (x, y, w, h) in faces:
            # Extraer región del rostro
            face_region = image_np[y:y+h, x:x+w]
            face_pil = Image.fromarray(face_region)
            face_images.append({
                'image': face_pil,
                'bbox': (x, y, w, h)
            })
        
        return face_images
    
    def predict_emotion(self, image, detect_faces=True):
        """
        Predice la emoción en una imagen
        
        Args:
            image: Imagen de entrada
            detect_faces: Si detectar rostros automáticamente
            
        Returns:
            dict: Resultados de la predicción
        """
        if self.model is None:
            return {
                'error': 'Modelo no cargado',
                'success': False
            }
        
        try:
            results = []
            
            if detect_faces:
                # Detectar rostros
                faces = self.detect_faces(image)
                
                if not faces:
                    # Si no se detectan rostros, usar imagen completa
                    faces = [{'image': image, 'bbox': None}]
                
                for i, face_data in enumerate(faces):
                    face_image = face_data['image']
                    bbox = face_data['bbox']
                    
                    # Preprocesar y predecir
                    image_tensor = self.preprocess_image(face_image)
                    prediction = self.model.predict_emotion(image_tensor, self.device)
                    
                    # Agregar información adicional
                    prediction['face_id'] = i
                    prediction['bbox'] = bbox
                    prediction['emoji'] = self.emotion_emojis.get(prediction['predicted_emotion'], '😐')
                    
                    results.append(prediction)
            else:
                # Usar imagen completa sin detección de rostros
                image_tensor = self.preprocess_image(image)
                prediction = self.model.predict_emotion(image_tensor, self.device)
                prediction['face_id'] = 0
                prediction['bbox'] = None
                prediction['emoji'] = self.emotion_emojis.get(prediction['predicted_emotion'], '😐')
                results.append(prediction)
            
            return {
                'success': True,
                'faces_detected': len(results),
                'predictions': results,
                'model_info': {
                    'type': self.model_type,
                    'device': str(self.device),
                    'emotions': self.emotions
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error en predicción: {e}")
            return {
                'error': str(e),
                'success': False
            }
    
    def predict_from_file(self, file_path):
        """Predice emoción desde un archivo de imagen"""
        try:
            image = Image.open(file_path)
            return self.predict_emotion(image)
        except Exception as e:
            return {
                'error': f'Error cargando imagen: {e}',
                'success': False
            }
    
    def predict_from_base64(self, base64_data):
        """Predice emoción desde datos base64"""
        try:
            import base64
            from io import BytesIO
            
            # Decodificar base64
            image_data = base64.b64decode(base64_data)
            image = Image.open(BytesIO(image_data))
            
            return self.predict_emotion(image)
        except Exception as e:
            return {
                'error': f'Error procesando base64: {e}',
                'success': False
            }
    
    def get_model_summary(self):
        """Retorna resumen del modelo"""
        if self.model is None:
            return {'error': 'Modelo no cargado'}
        
        info = self.model.get_model_info()
        info.update({
            'device': str(self.device),
            'model_path': self.model_path,
            'emotions_supported': self.emotions,
            'emojis': self.emotion_emojis
        })
        
        return info
