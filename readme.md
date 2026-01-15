
BOTRE LARE Aboudou

Vue d'ensemble

AVIA (Advanced Video Intelligence & Analytics) est un système de surveillance vidéo intelligent qui combine la détection d'objets en temps réel (YOLOv8), le tracking multi-objets, la géolocalisation simulée et un système d'alertes automatisé.


AVIA_SYSTEM/
│
├── 📁 config/
│   └── config.py             
│
├── 📁 models/
│   └── detector.py        
│
├── 📁 tracking/
│   └── tracker.py          
│
├── 📁 zones/
│   └── zone_manager.py     
│
├── 📁 alerts/
│   └── alert_system.py        
│
├── 📁 output/             
│   ├── video_output.mp4
│   ├── alerts.log
│   ├── alerts_history.json
│   └── rapports/
│
├── main.py               
├── requirements.txt          
└── README.md                


au niveau de config.py 
 vous pouvez changé le nom ou le lien  de la video ici :

 VIDEO_SOURCE ="couloir.mp4" 


Pour executer on fait   python main.py




81 classes COCO 
  et 

10 classes retenu au finale  : 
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
TRACK_CLASSES = [0, 1, 2, 3, 5, 7,24,26,67,80]

- la classe des personnes (car) : 0
- la classe des cars (car) : 2
- la classe  sac à main (handbag) : 26
- la classe des sac au dos (backpack) :24
- la classe des phone (cell phone) : 67
- la classe des casque(helmet) :80
- la classe des bus (bus) :5
- la classe des motorcycle : 3


 Points Forts
 Détection en temps réel (30 FPS sur CPU)

Tracking multi-objets avec ID unique

 Géolocalisation GPS simulée + liens Google Maps

 Système d'alertes intelligent avec cooldown

Zones personnalisables (polygones, rectangles)

 Rapports automatiques (JSON, CSV, logs)

 Fonctionnalités
 Détection Intelligente


YOLOv8 : Modèle state-of-the-art pour la détection

Filtrage intelligent : Seuil de confiance ajustable

Classes ciblées : Focus sur sécurité (personnes, véhicules, sacs)

 Tracking Avancé
ID unique par objet détecté

Trajectoires : Historique des déplacements

Prédiction : Estimation de position future

Buffer mémoire : 30 frames d'historique

 Géolocalisation
GPS simulé : Coordonnées réalistes

Mouvement : Simulation de déplacement

Google Maps : Liens cliquables pour chaque alerte

Export : Fichiers CSV avec toutes les positions

 Système d'Alertes
Détection d'intrusion : Zones interdites/surveillées

Cooldown intelligent : Évite les alertes répétitives

Multi-formats : Console, logs, fichiers, panneau visuel

Statistiques : Analytics par zone/classe/heure

 Visualisation
Overlay temps réel : Bounding boxes colorées

Trajectoires : Lignes de déplacement

Zones transparentes : Visualisation claire

Panneau d'alertes : Dashboard intégré

 
 resultats d'alertes

 
🚨 ALERTE #1
   Objet: person (ID: 0)  detecté dans la
    Zone interdite  - Accès non autorisé au
   2026-01-15 17:07:36 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1760064, 1.2140865
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.176006413194181,1.2140865116812172
2026-01-15 17:07:55,074 - WARNING - ALERTE #2 - zone_interdite - person 2 - ENTRY - Zone interdite  - Accès non autorisé - GPS: 6.1759933,1.2140988

🚨 ALERTE #2
   Objet: person (ID: 2)  detecté dans la
    Zone interdite  - Accès non autorisé au
   2026-01-15 17:07:55 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1759933, 1.2140988
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.175993284496177,1.21409879249423
2026-01-15 17:08:04,660 - WARNING - ALERTE #3 - zone_interdite - person 1 - ENTRY - Zone interdite  - Accès non autorisé - GPS: 6.1759818,1.2141200

🚨 ALERTE #3
   Objet: person (ID: 1)  detecté dans la
    Zone interdite  - Accès non autorisé au
   2026-01-15 17:08:04 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1759818, 1.2141200
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.175981817455601,1.214120030138582
2026-01-15 17:08:06,925 - WARNING - ALERTE #4 - zone_interdite - person 1 - EXIT - Sortie de zone_interdite - GPS: 6.1759592,1.2141191

🚨 ALERTE #4
   Objet: person (ID: 1)  detecté dans la
    Sortie de zone_interdite au
   2026-01-15 17:08:06 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1759592, 1.2141191
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.175959219122743,1.2141191415343537
2026-01-15 17:08:12,225 - WARNING - ALERTE #5 - zone_interdite - backpack 4 - ENTRY - Zone interdite  - Accès non autorisé - GPS: 6.1759962,1.2140887

🚨 ALERTE #5
   Objet: backpack (ID: 4)  detecté dans la
    Zone interdite  - Accès non autorisé au
   2026-01-15 17:08:12 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1759962, 1.2140887
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.175996195968898,1.214088700474297
2026-01-15 17:08:14,829 - WARNING - ALERTE #6 - zone_interdite - person 5 - ENTRY - Zone interdite  - Accès non autorisé - GPS: 6.1760054,1.2140840

🚨 ALERTE #6
   Objet: person (ID: 5)  detecté dans la
    Zone interdite  - Accès non autorisé au
   2026-01-15 17:08:14 à la DERSI  voir le lien Google Maps ci-dessous.
   Localisation: 6.1760054, 1.2140840
   Google Maps: https://www.google.com/maps/search/?api=1&query=6.1760053878104575,1.21408402862336
