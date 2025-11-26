"""
Procesador de datos para el modelo CNN-VGG16
Maneja la carga y preprocesamiento de datasets
"""
import os
import torch
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import numpy as np
import json
import logging

logger = logging.getLogger(__name__)

class EmotionDataset(Dataset):
    """Dataset personalizado para emociones"""
    
    def __init__(self, data_dir, split='train', transform=None, emotions=None):
        """
        Args:
            data_dir: Directorio base de datos
            split: 'train', 'test' o 'validation'
            transform: Transformaciones a aplicar
            emotions: Lista de emociones (si None, se detectan automáticamente)
        """
        self.data_dir = data_dir
        self.split = split
        self.transform = transform
        
        # Directorio del split
        self.split_dir = os.path.join(data_dir, split)
        
        if not os.path.exists(self.split_dir):
            raise ValueError(f"Directorio no encontrado: {self.split_dir}")
        
        # Detectar emociones automáticamente si no se proporcionan
        if emotions is None:
            self.emotions = sorted([d for d in os.listdir(self.split_dir) 
                                  if os.path.isdir(os.path.join(self.split_dir, d))])
        else:
            self.emotions = emotions
        
        # Crear mapeo de emociones a índices
        self.emotion_to_idx = {emotion: idx for idx, emotion in enumerate(self.emotions)}
        self.idx_to_emotion = {idx: emotion for emotion, idx in self.emotion_to_idx.items()}
        
        # Cargar rutas de archivos y etiquetas
        self.samples = []
        self._load_samples()
        
        logger.info(f"📊 Dataset {split}: {len(self.samples)} imágenes, {len(self.emotions)} emociones")
    
    def _load_samples(self):
        """Carga las rutas de archivos y etiquetas"""
        for emotion in self.emotions:
            emotion_dir = os.path.join(self.split_dir, emotion)
            
            if not os.path.exists(emotion_dir):
                logger.warning(f"⚠️ Directorio no encontrado: {emotion_dir}")
                continue
            
            # Obtener archivos de imagen
            image_files = [f for f in os.listdir(emotion_dir) 
                          if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
            
            for image_file in image_files:
                image_path = os.path.join(emotion_dir, image_file)
                label = self.emotion_to_idx[emotion]
                self.samples.append((image_path, label))
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        image_path, label = self.samples[idx]
        
        try:
            # Cargar imagen
            image = Image.open(image_path).convert('RGB')
            
            # Aplicar transformaciones
            if self.transform:
                image = self.transform(image)
            
            return image, label
            
        except Exception as e:
            logger.error(f"❌ Error cargando imagen {image_path}: {e}")
            # Retornar imagen en blanco en caso de error
            if self.transform:
                blank_image = self.transform(Image.new('RGB', (48, 48), 0))
            else:
                blank_image = torch.zeros(3, 48, 48)
            return blank_image, label
    
    def get_class_distribution(self):
        """Retorna la distribución de clases"""
        distribution = {}
        for _, label in self.samples:
            emotion = self.idx_to_emotion[label]
            distribution[emotion] = distribution.get(emotion, 0) + 1
        return distribution

class DataProcessor:
    """Procesador principal de datos para CNN-VGG16"""
    
    def __init__(self, data_dir, img_size=(48, 48), batch_size=32):
        """
        Args:
            data_dir: Directorio base de datos
            img_size: Tamaño de imagen (height, width)
            batch_size: Tamaño del lote
        """
        self.data_dir = data_dir
        self.img_size = img_size
        self.batch_size = batch_size
        self.emotions = None
        
        # Transformaciones por defecto
        self.train_transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=1),
            transforms.Resize(img_size),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=10),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5])
        ])
        
        self.val_transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=1),
            transforms.Resize(img_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.5], std=[0.5])
        ])
    
    def create_datasets(self):
        """Crea los datasets de entrenamiento, validación y prueba"""
        datasets = {}
        
        # Detectar emociones del directorio de entrenamiento
        train_dir = os.path.join(self.data_dir, 'train')
        if os.path.exists(train_dir):
            self.emotions = sorted([d for d in os.listdir(train_dir) 
                                  if os.path.isdir(os.path.join(train_dir, d))])
        
        # Crear datasets para cada split
        splits = ['train', 'validation', 'test']
        
        for split in splits:
            split_dir = os.path.join(self.data_dir, split)
            
            if os.path.exists(split_dir):
                transform = self.train_transform if split == 'train' else self.val_transform
                
                try:
                    dataset = EmotionDataset(
                        data_dir=self.data_dir,
                        split=split,
                        transform=transform,
                        emotions=self.emotions
                    )
                    datasets[split] = dataset
                    
                except Exception as e:
                    logger.error(f"❌ Error creando dataset {split}: {e}")
        
        return datasets
    
    def create_dataloaders(self, datasets=None):
        """Crea los DataLoaders"""
        if datasets is None:
            datasets = self.create_datasets()
        
        dataloaders = {}
        
        for split, dataset in datasets.items():
            shuffle = (split == 'train')
            
            dataloader = DataLoader(
                dataset,
                batch_size=self.batch_size,
                shuffle=shuffle,
                num_workers=0,  # Usar 0 para evitar problemas en Windows
                pin_memory=torch.cuda.is_available()
            )
            
            dataloaders[split] = dataloader
        
        return dataloaders
    
    def get_data_info(self):
        """Retorna información sobre los datos"""
        datasets = self.create_datasets()
        
        info = {
            'data_dir': self.data_dir,
            'img_size': self.img_size,
            'batch_size': self.batch_size,
            'emotions': self.emotions,
            'num_classes': len(self.emotions) if self.emotions else 0,
            'splits': {}
        }
        
        for split, dataset in datasets.items():
            distribution = dataset.get_class_distribution()
            info['splits'][split] = {
                'total_samples': len(dataset),
                'class_distribution': distribution
            }
        
        return info
    
    def save_data_info(self, save_path):
        """Guarda información de los datos en un archivo JSON"""
        info = self.get_data_info()
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(info, f, indent=2, ensure_ascii=False)
            logger.info(f"💾 Información de datos guardada en: {save_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Error guardando información: {e}")
            return False
    
    def load_data_info(self, info_path):
        """Carga información de los datos desde un archivo JSON"""
        try:
            with open(info_path, 'r', encoding='utf-8') as f:
                info = json.load(f)
            
            # Actualizar configuración
            self.emotions = info.get('emotions', [])
            self.img_size = tuple(info.get('img_size', (48, 48)))
            
            logger.info(f"📥 Información de datos cargada desde: {info_path}")
            return info
        except Exception as e:
            logger.error(f"❌ Error cargando información: {e}")
            return None
    
    def validate_data_structure(self):
        """Valida la estructura del directorio de datos"""
        issues = []
        
        # Verificar directorio base
        if not os.path.exists(self.data_dir):
            issues.append(f"Directorio base no existe: {self.data_dir}")
            return issues
        
        # Verificar splits
        required_splits = ['train', 'test']
        for split in required_splits:
            split_dir = os.path.join(self.data_dir, split)
            if not os.path.exists(split_dir):
                issues.append(f"Directorio {split} no existe: {split_dir}")
                continue
            
            # Verificar emociones en cada split
            emotions_in_split = [d for d in os.listdir(split_dir) 
                               if os.path.isdir(os.path.join(split_dir, d))]
            
            if not emotions_in_split:
                issues.append(f"No hay carpetas de emociones en {split_dir}")
            
            # Verificar imágenes en cada emoción
            for emotion in emotions_in_split:
                emotion_dir = os.path.join(split_dir, emotion)
                images = [f for f in os.listdir(emotion_dir) 
                         if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
                
                if not images:
                    issues.append(f"No hay imágenes en {emotion_dir}")
        
        if not issues:
            logger.info("✅ Estructura de datos válida")
        else:
            for issue in issues:
                logger.warning(f"⚠️ {issue}")
        
        return issues
