# config.py

#  BOTRE LARE Aboudou

import numpy as np  # manipulation de coordonnées (zones, trajectoires, normalisation) , Pour les opérations numériques si nécessaire

#  CONFIGURATION DES CLASSES 
#COCO_CLASSES : Dictionnaire des 81 classes du dataset COCO (Common Objects in Context) que YOLOv8 peut détecter.
# Dictionnaire ID → nom de classe selon le dataset COCO utilisé par YOLO.

# YOLO renvoie un ID numérique, et ce dictionnaire permet d’afficher un nom lisible.

COCO_CLASSES = {
    0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle', 4: 'airplane',
    5: 'bus', 6: 'train', 7: 'truck', 8: 'boat', 9: 'traffic light',
    10: 'fire hydrant', 11: 'stop sign', 12: 'parking meter', 13: 'bench',
    14: 'bird', 15: 'cat', 16: 'dog', 17: 'horse', 18: 'sheep', 19: 'cow',
    20: 'elephant', 21: 'bear', 22: 'zebra', 23: 'giraffe', 24: 'backpack',
    25: 'umbrella', 26: 'handbag', 27: 'tie', 28: 'suitcase', 29: 'frisbee',
    30: 'skis', 31: 'snowboard', 32: 'sports ball', 33: 'kite', 34: 'baseball bat',
    35: 'baseball glove', 36: 'skateboard', 37: 'surfboard', 38: 'tennis racket',
    39: 'bottle', 40: 'wine glass', 41: 'cup', 42: 'fork', 43: 'knife',
    44: 'spoon', 45: 'bowl', 46: 'banana', 47: 'apple', 48: 'sandwich',
    49: 'orange', 50: 'broccoli', 51: 'carrot', 52: 'hot dog', 53: 'pizza',
    54: 'donut', 55: 'cake', 56: 'chair', 57: 'couch', 58: 'potted plant',
    59: 'bed', 60: 'dining table', 61: 'toilet', 62: 'tv', 63: 'laptop',
    64: 'mouse', 65: 'remote', 66: 'keyboard', 67: 'cell phone', 68: 'microwave',
    69: 'oven', 70: 'toaster', 71: 'sink', 72: 'refrigerator', 73: 'book',
    74: 'clock', 75: 'vase', 76: 'scissors', 77: 'teddy bear', 78: 'hair drier',
    79: 'toothbrush', 80: 'helmet'
}

# Classes à tracker (personnes et véhicules pour l'exemple)

# Uniquement ces objets seront trackés (suivi dans le temps).

TRACK_CLASSES = [0, 1, 2, 3, 5, 7,24,26,67,80]  # person, bicycle, car, motorcycle, bus, truck

#Avantage :

#Moins de calcul

#Tracking plus stable

#Focalisé sur ce qui t’intéresse (surveillance)


# CONFIGURATION VIDÉO 

#VIDEO_SOURCE ="dehors.mp4"   chemin vers fichier vidéo

#VIDEO_SOURCE ="couloir.mp4" 

#VIDEO_SOURCE ="0"  # 0 pour webcam

VIDEO_SOURCE ="couloir.mp4" 

#VIDEO_SOURCE ="porte.mp4" 

VIDEO_OUTPUT = "output/video_output_11.mp4"   # Chemin de sortie pour la vidéo traitée

SHOW_DISPLAY = True  # Afficher la fenêtre vidéo en temps réel

SAVE_OUTPUT = True   # Sauvegarder la vidéo traitée

# CONFIGURATION DU MODÈLE 
MODEL_TYPE = "yolov8n.pt"  # yolov8n.pt (nano), yolov8s.pt (small), yolov8m.pt (medium)

CONFIDENCE_THRESHOLD = 0.5  # Seuil de confiance pour les détections

IOU_THRESHOLD = 0.5    # Contrôle la suppression des doublons

DEVICE = "cpu"  # "cpu" ou "cuda" pour GPU



# CONFIGURATION DU TRACKING 

# Une frame  est une image fixe d’une vidéo

# Un track (ou trajectoire) représente un objet détecté que le système suit dans le temps, frame après frame.

# Le tracking permet de suivre les objets détectés à travers plusieurs frames.

TRACK_BUFFER = 30  # Nombre de frames à garder en mémoire pour le tracking ,Historique pour les trajectoires

MAX_AGE = 30  # Nombre max de frames sans mise à jour avant suppression
MIN_HITS = 3  # Nombre min de détections pour créer un track

USE_KALMAN_FILTER = True # Prédiction de mouvement

# CONFIGURATION DES ZONES 
# Définition des zones interdites (coordonnées normalisées 0-1)
ZONES_CONFIG = {    # C’est la définition d’une zone sur la vidéo

    "zone_interdite": {
        "type": "polygon",
        "points": [(0.3, 0.3), (0.7, 0.3), (0.7, 0.7), (0.3, 0.7)],
        "color": (0, 0, 255),  # Rouge en BGR
        "alert_message": "Zone interdite  - Accès non autorisé"
    },
  
} 

# CONFIGURATION DES ALERTES
ALERT_COOLDOWN = 30  #un alerte max toutes les 30 frames par objet
#ALERT_SOUND_ENABLED = False
ALERT_SOUND_ENABLED = True  # Activer le son d'alerte
ALERT_LOG_FILE = "output/alerts.log"
ALERT_HISTORY_FILE = "output/alerts_history.json"

# CONFIGURATION VISUELLE
COLORS = {
    "person": (0, 255, 0),      # Vert
    "car": (255, 0, 0),         # Bleu
    "handbag": (255, 165, 0), 
    "cell phone" :(255, 0, 0)  , # Orange
    'backpack': (255, 165, 0), # Orange
    'helmet': (0, 255, 255), # Jaune 
    'suitcase' : (0, 255, 255), # Jaune
    "default": (255, 255, 255)  # Blanc
}

# Informations affichées à l’écran
DISPLAY_INFO = {
    "show_fps": True,
    "show_frame_count": True,
    "show_object_count": True,
    "show_track_id": True,
    "show_trajectory": True,
    "trajectory_length": 20
}

# CONFIGURATION PERFORMANCE
SKIP_FRAMES = 0  # Toutes les frames sont analysées
RESIZE_FACTOR = 1.0  # Redimensionner les frames (1.0 = taille originale)


