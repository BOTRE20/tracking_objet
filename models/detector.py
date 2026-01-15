# models/detector.py
import cv2
import numpy as np
from ultralytics import YOLO
import torch
from config import COCO_CLASSES, CONFIDENCE_THRESHOLD, DEVICE, MODEL_TYPE

# Classe pour la détection d'objets utilisant YOLOv8
class ObjectDetector: 
    def __init__(self): # Initialisation du modèle YOLOv8
        print(f"Chargement du modèle {MODEL_TYPE}...")
        self.model = YOLO(MODEL_TYPE)  # Charger le modèle YOLOv8 pré-entraîné
        self.device = DEVICE
        self.class_names = COCO_CLASSES # Dictionnaire des classes
        self.confidence_threshold = CONFIDENCE_THRESHOLD
        
        # Vérifier si CUDA est disponible
        if self.device == "cuda" and torch.cuda.is_available():
            print("Utilisation du GPU CUDA")
            self.model.to('cuda')
        else:
            print("Utilisation du CPU")
            self.device = "cpu"
    
    # Méthode pour effectuer la détection sur une image
    def detect(self, frame):
        """
        Détecte les objets dans une frame
        Retourne une liste de détections avec format:
        [x1, y1, x2, y2, confidence, class_id, class_name]
        """
        if frame is None:
            return []
        
        # Effectuer la détection
        results = self.model(frame, verbose=False)[0]
        
        detections = []
        
        if results.boxes is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            confidences = results.boxes.conf.cpu().numpy()
            class_ids = results.boxes.cls.cpu().numpy().astype(int)
            
            for i in range(len(boxes)):
                confidence = float(confidences[i])
                
                if confidence >= self.confidence_threshold:    # Ignore les détections faibles
                    class_id = class_ids[i]
                    class_name = self.class_names.get(class_id, f"class_{class_id}")
                    
                    detection = {
                        'bbox': boxes[i].tolist(),  # [x1, y1, x2, y2]
                        'confidence': confidence,
                        'class_id': class_id,
                        'class_name': class_name
                    }
                    
                    detections.append(detection)
        
        return detections

# Méthode pour dessiner les détections sur une image
    
    def draw_detections(self, frame, detections, show_confidence=True):
        """
        Dessine les détections sur la frame
        """
        for detection in detections:
            bbox = detection['bbox']
            
            class_name = detection['class_name'] # Nom de la classe
            confidence = detection['confidence'] 
            class_id = detection['class_id'] 
            
            # Couleur basée sur la classe
            color = self._get_color_for_class(class_id)
            
            # Coordonnées de la bounding box
            x1, y1, x2, y2 = map(int, bbox)
            
            # Dessiner  le rectangle autour de l'objet détecté
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Préparer le texte
            text = f"{class_name}"
            if show_confidence:
                text += f" {confidence:.2f}"
            
            # Calculer la taille du texte
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            
            # Dessiner le fond du texte
            cv2.rectangle(frame, (x1, y1 - text_size[1] - 10),
                         (x1 + text_size[0] + 10, y1), color, -1)
            
            # Dessiner le texte
            cv2.putText(frame, text, (x1 + 5, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return frame
    
 # Méthode privée pour obtenir une couleur basée sur l'ID de classe   
    def _get_color_for_class(self, class_id):
        """Retourne une couleur basée sur l'ID de classe"""
        from config import COLORS # Importer les couleurs depuis la configuration
        
        class_name = self.class_names.get(class_id, "default") # recupere le nom de la classe
        
        if class_name in COLORS:
            return COLORS[class_name]
        else:
            # Générer une couleur basée sur l'ID
            np.random.seed(class_id)
            return tuple(map(int, np.random.randint(0, 255, 3))) 
        # il sert a afficher les bounding boxes avec des couleurs cohérentes


#  Cette fonction  compte combien d’objets de chaque type ont été détectés
    def get_detection_statistics(self, detections): 
        """Retourne des statistiques sur les détections"""
        stats = {}
        for detection in detections:
            class_name = detection['class_name']
            if class_name not in stats:
                stats[class_name] = 0
            stats[class_name] += 1
        
        return stats