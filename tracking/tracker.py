# tracking/tracker.py
#donner un ID unique à chaque objet détecté

#suivre cet objet dans le temps (frame après frame)

#garder sa trajectoire

#prédire sa position

#simuler une géolocalisation GPS




import numpy as np
import cv2
import random
from collections import defaultdict, deque
from scipy.spatial.distance import cdist
from config import TRACK_BUFFER, MAX_AGE, MIN_HITS

# Classe pour représenter un objet suivi
class Track:
    """Représente un objet tracké"""
    def __init__(self, track_id, bbox, class_id, class_name, frame_id):
        self.track_id = track_id  # ID unique du track
        self.class_id = class_id # ID de la classe de l'objet
        self.class_name = class_name
        self.history = deque(maxlen=TRACK_BUFFER) # Historique des positions(dessiner la trajectoire)
        self.predicted_bbox = None
        
        # Initialiser la géolocalisation avec des coordonnées aléatoires autour d'un point de référence
        self.latitude = None
        self.longitude = None
        self._initialize_geolocation() # Initialisation des coordonnées GPS
        
        # Statistiques

    #  Sert à savoir :

    #depuis quand l’objet existe

    #s’il a disparu
        self.total_updates = 0  # Nombre total de mises à jour
        self.frames_since_update = 0
        self.first_seen = frame_id 
        self.last_seen = frame_id
        
        # Initialisation
        self.update(bbox, frame_id)
    
    def _initialize_geolocation(self):
        """Initialise une position GPS autour d’un point réel"""
        # Point de référence de base
        # 1 entrée bâtiment
      #  base_lat = 6.1760501
     #   base_lon = 1.2143058
        # 2 dehors
      #  base_lat = 6.1759969
      #  base_lon = 1.2143306
         # 3 couloir
        base_lat = 6.1760061
        base_lon = 1.2140907
        # 4 arbre
        #base_lat = 6.1759969
        #base_lon = 1.2143306
        # 5 escalier
        #base_lat = 6.1760061
        #base_lon = 1.2140907
        
        
        # Ajouter des variations aléatoires environ 1 mètre
        lat_variation = random.uniform(-0.00001, 0.00001) 
        lon_variation = random.uniform(-0.00001, 0.00001)  
        
        self.latitude = base_lat + lat_variation
        self.longitude = base_lon + lon_variation

# À chaque frame : on bouge légèrement la position GPS pour simuler un déplacement réel
    def update_geolocation(self):
        """Met à jour légèrement la géolocalisation pour simuler le mouvement"""
        if self.latitude and self.longitude:
            # Petites variations pour simuler le mouvement
            self.latitude += random.uniform(-0.00001, 0.00001)
            self.longitude += random.uniform(-0.00001, 0.00001)

    # Génère un lien Google Maps pour la position actuelle   
    def get_google_maps_link(self):
        """Retourne le lien Google Maps pour la position actuelle"""
        if self.latitude and self.longitude:
            return f"https://www.google.com/maps/search/?api=1&query={self.latitude},{self.longitude}"
        return None
    


# ajoute la nouvelle bbox à l’historique

# met à jour la frame courante

# calcule la vitesse

    def update(self, bbox, frame_id):   
        """Met à jour la position du track"""
        self.history.append(bbox)  # Ajouter la bbox à l'historique
        self.last_seen = frame_id # Met à jour la dernière frame vue
        self.total_updates += 1    # Incrémente le nombre total de mises à jour
        self.frames_since_update = 0
        
        # Mettre à jour la géolocalisation
        self.update_geolocation()
        
        # Calculer la vitesse (mouvement moyen)
        if len(self.history) > 1:
            current = np.array(bbox[:2])
            previous = np.array(list(self.history)[-2][:2])
            self.velocity = current - previous
        else:
            self.velocity = np.array([0, 0])

    # predit la prochaine position basée sur la vitesse moyenne
    def predict(self):
        """Prédit la prochaine position"""
        if len(self.history) < 2:
            return self.history[-1] if self.history else None
        
        # Simple prédiction linéaire basée sur la vitesse moyenne
        last_bbox = np.array(self.history[-1])
        velocities = []
        
        for i in range(1, min(5, len(self.history))):
            current = np.array(self.history[-i][:2])
            previous = np.array(self.history[-i-1][:2])
            velocities.append(current - previous)
        
        if velocities:
            avg_velocity = np.mean(velocities, axis=0)
            predicted = last_bbox.copy()
            predicted[:2] += avg_velocity
            predicted[2:] += avg_velocity
            self.predicted_bbox = predicted.tolist()
        
        return self.predicted_bbox
    
    # Retourne la trajectoire sous forme de points
    def get_trajectory(self):
        """Retourne la trajectoire sous forme de points"""
        trajectory = []
        for bbox in self.history:
            x1, y1, x2, y2 = bbox
            center_x = (x1 + x2) / 2
            center_y = (y1 + y2) / 2
            trajectory.append((int(center_x), int(center_y)))
        return trajectory
    # Retourne la position actuelle
    def get_current_position(self):
        """Retourne la position actuelle"""
        if self.history:
            return self.history[-1]
        return None
    
    def get_geolocation_info(self):
        """Retourne les informations de géolocalisation"""
        return {
            'latitude': self.latitude,
            'longitude': self.longitude,
            'google_maps_link': self.get_google_maps_link()
        }

class MultiObjectTracker:
    """Système de tracking multi-objets"""
    def __init__(self):
        self.tracks = {}  # track_id -> Track object
        self.next_id = 0
        self.max_age = MAX_AGE
        self.min_hits = MIN_HITS
        
    def update(self, detections, frame_id):
        """
        Met à jour les tracks avec les nouvelles détections
        Retourne les tracks mis à jour avec leurs IDs
        """
        # Prédire la position des tracks existants
        for track in self.tracks.values():
            track.predict()
            track.frames_since_update += 1
        
        # Associer détections aux tracks existants
        matched_pairs = self._match_detections_to_tracks(detections)
        
        # Mettre à jour les tracks correspondants
        updated_detections = []
        for det_idx, track_id in matched_pairs.items():
            detection = detections[det_idx]
            track = self.tracks[track_id]
            track.update(detection['bbox'], frame_id)
            
            # Ajouter l'ID de track et la géolocalisation à la détection
            detection['track_id'] = track_id
            detection['geolocation'] = track.get_geolocation_info()
            updated_detections.append(detection)
        
        # Créer de nouveaux tracks pour les détections non associées
        for i, detection in enumerate(detections):
            if i not in matched_pairs:
                track_id = self.next_id
                new_track = Track(
                    track_id, 
                    detection['bbox'], 
                    detection['class_id'],
                    detection['class_name'],
                    frame_id
                )
                self.tracks[track_id] = new_track
                self.next_id += 1
                
                detection['track_id'] = track_id
                detection['geolocation'] = new_track.get_geolocation_info()
                updated_detections.append(detection)
        
        # Supprimer les tracks trop anciens
        self._remove_old_tracks()
        
        return updated_detections
    
    def _match_detections_to_tracks(self, detections):
        """Associe les détections aux tracks existants"""
        matched_pairs = {}
        
        if not self.tracks or not detections:
            return matched_pairs
        
        # Calculer la matrice de distance (IoU) entre détections et tracks
        iou_matrix = np.zeros((len(detections), len(self.tracks)))
        
        det_bboxes = [det['bbox'] for det in detections]
        track_ids = list(self.tracks.keys())
        
        for i, det_bbox in enumerate(det_bboxes):
            for j, track_id in enumerate(track_ids):
                track = self.tracks[track_id]
                track_bbox = track.get_current_position() or track.predicted_bbox
                
                if track_bbox:
                    iou_matrix[i, j] = self._calculate_iou(det_bbox, track_bbox)
        
        # Associer basé sur IoU (seuil 0.3)
        for i in range(len(detections)):
            max_iou = 0.3
            best_track_idx = -1
            
            for j in range(len(track_ids)):
                if iou_matrix[i, j] > max_iou:
                    max_iou = iou_matrix[i, j]
                    best_track_idx = j
            
            if best_track_idx != -1 and track_ids[best_track_idx] not in matched_pairs.values():
                matched_pairs[i] = track_ids[best_track_idx]
        
        return matched_pairs
    
    def _calculate_iou(self, bbox1, bbox2):
        """Calcule l'IoU entre deux bounding boxes"""
        # Coordonnées de l'intersection
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        
        # Aire de l'intersection
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        
        # Aires des bounding boxes
        area1 = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        area2 = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        
        # Aire de l'union
        union = area1 + area2 - intersection
        
        # Éviter la division par zéro
        return intersection / union if union > 0 else 0
    
    def _remove_old_tracks(self):
        """Supprime les tracks qui n'ont pas été mis à jour depuis longtemps"""
        to_remove = []
        for track_id, track in self.tracks.items():
            if track.frames_since_update > self.max_age:
                to_remove.append(track_id)
        
        for track_id in to_remove:
            del self.tracks[track_id]
    
    def draw_tracks(self, frame, show_trajectory=True):
        """Dessine les tracks sur la frame"""
        for track in self.tracks.values():
            if track.total_updates < self.min_hits:
                continue
            
            bbox = track.get_current_position()
            if bbox is None:
                continue
            
            x1, y1, x2, y2 = map(int, bbox)
            
            # Couleur basée sur l'ID du track
            color = self._get_track_color(track.track_id)
            
            # Dessiner la bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Dessiner le label avec coordonnées GPS
            gps_info = f"{track.latitude:.7f},{track.longitude:.7f}"
            label = f"ID:{track.track_id} {track.class_name}"
            cv2.putText(frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            cv2.putText(frame, gps_info, (x1, y1 - 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            
            # Dessiner la trajectoire
            if show_trajectory:
                trajectory = track.get_trajectory()
                for i in range(1, len(trajectory)):
                    cv2.line(frame, trajectory[i-1], trajectory[i], color, 2)
        
        return frame
    
    def _get_track_color(self, track_id):
        """Génère une couleur unique pour chaque track"""
        np.random.seed(track_id * 10)
        return tuple(map(int, np.random.randint(0, 255, 3)))
    
    def get_track_statistics(self):
        """Retourne des statistiques sur les tracks"""
        stats = {
            'total_tracks': len(self.tracks),
            'active_tracks': sum(1 for t in self.tracks.values() if t.frames_since_update < 5),
            'tracks_by_class': defaultdict(int)
        }        
        for track in self.tracks.values():
            stats['tracks_by_class'][track.class_name] += 1
        
        return stats