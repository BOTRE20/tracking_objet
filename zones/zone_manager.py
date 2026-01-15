# zones/zone_manager.py
import cv2
import numpy as np
import json
from shapely.geometry import Polygon, Point, box
from config import ZONES_CONFIG

class AlertZone:
    """Représente une zone d'alerte"""
    def __init__(self, name, zone_type, points, color, alert_message):
        self.name = name
        self.zone_type = zone_type
        self.points = points
        self.color = color
        self.alert_message = alert_message
        
        # Géométrie Shapely pour les calculs
        self.polygon = self._create_polygon()
        
        # Suivi des objets dans la zone
        self.objects_in_zone = set()
        self.entry_times = {}
        self.total_entries = 0
    
    def _create_polygon(self):
        """Crée un objet Polygon Shapely"""
        if self.zone_type == "polygon":
            return Polygon(self.points)
        elif self.zone_type == "rectangle" and len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]
            return box(x1, y1, x2, y2)
        else:
            return None
    
    def update_dimensions(self, frame_width, frame_height):
        """Met à jour les dimensions de la zone selon la taille de la frame"""
        updated_points = []
        for point in self.points:
            if isinstance(point[0], float):  # Coordonnées normalisées
                x = int(point[0] * frame_width)
                y = int(point[1] * frame_height)
            else:  # Coordonnées absolues
                x, y = point
            updated_points.append((x, y))
        
        self.points = updated_points
        self.polygon = self._create_polygon()
    
    def is_bbox_in_zone(self, bbox):
        """Vérifie si une bounding box est dans la zone"""
        if self.polygon is None:
            return False
        
        x1, y1, x2, y2 = bbox
        
        # Vérifier si le centre est dans la zone
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        center_point = Point(center_x, center_y)
        
        # Vérifier si la bounding box intersecte la zone
        bbox_polygon = box(x1, y1, x2, y2)
        
        return (self.polygon.contains(center_point) or 
                self.polygon.intersects(bbox_polygon))
    
    def check_object(self, track_id, bbox, frame_id):
        """
        Vérifie si un objet entre/sort de la zone
        Retourne: (is_entry, is_exit)
        """
        is_in_zone = self.is_bbox_in_zone(bbox)
        was_in_zone = track_id in self.objects_in_zone
        
        if is_in_zone and not was_in_zone:
            # Entrée dans la zone
            self.objects_in_zone.add(track_id)
            self.entry_times[track_id] = frame_id
            self.total_entries += 1
            return True, False
        
        elif not is_in_zone and was_in_zone:
            # Sortie de la zone
            self.objects_in_zone.remove(track_id)
            if track_id in self.entry_times:
                del self.entry_times[track_id]
            return False, True
        
        return False, False
    
    def draw(self, frame, alpha=0.3):
        """Dessine la zone sur la frame"""
        if not self.points:
            return frame
        
        # Créer une copie pour l'overlay
        overlay = frame.copy()
        
        if self.zone_type == "polygon":
            points_array = np.array(self.points, dtype=np.int32)
            cv2.fillPoly(overlay, [points_array], self.color)
            cv2.polylines(frame, [points_array], True, self.color, 2)
            
        elif self.zone_type == "rectangle" and len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]
            cv2.rectangle(overlay, (x1, y1), (x2, y2), self.color, -1)
            cv2.rectangle(frame, (x1, y1), (x2, y2), self.color, 2)
        
        # Appliquer l'overlay transparent
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
        
        # Ajouter le nom de la zone
        if self.points:
            label_pos = self.points[0]
            cv2.putText(frame, self.name, 
                       (label_pos[0], label_pos[1] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.color, 2)
        
        return frame
    
    def get_statistics(self):
        """Retourne des statistiques sur la zone"""
        return {
            'name': self.name,
            'objects_count': len(self.objects_in_zone),
            'total_entries': self.total_entries,
            'active_objects': list(self.objects_in_zone)
        }

class ZoneManager:
    """Gestionnaire de toutes les zones d'alerte"""
    def __init__(self):
        self.zones = {}
        self.alert_cooldown = {}  # track_id -> dernière alerte
        self.load_zones_from_config()
    
    def load_zones_from_config(self):
        """Charge les zones depuis la configuration"""
        for zone_name, zone_config in ZONES_CONFIG.items():
            zone = AlertZone(
                name=zone_name,
                zone_type=zone_config['type'],
                points=zone_config['points'],
                color=zone_config['color'],
                alert_message=zone_config['alert_message']
            )
            self.zones[zone_name] = zone
    
    def update_frame_dimensions(self, frame_width, frame_height):
        """Met à jour toutes les zones avec les dimensions de la frame"""
        for zone in self.zones.values():
            zone.update_dimensions(frame_width, frame_height)
    
    def check_detections(self, detections, frame_id, frame_num):
        """
        Vérifie toutes les détections contre toutes les zones
        Retourne la liste des alertes déclenchées
        """
        alerts = []
        
        for detection in detections:
            track_id = detection.get('track_id')
            bbox = detection.get('bbox')
            class_name = detection.get('class_name')
            geolocation = detection.get('geolocation', {})
            
            if track_id is None or bbox is None:
                continue
            
            for zone_name, zone in self.zones.items():
                is_entry, is_exit = zone.check_object(track_id, bbox, frame_id)
                
                if is_entry:
                    # Vérifier le cooldown
                    last_alert = self.alert_cooldown.get(track_id, -1000)
                    if frame_num - last_alert > 30:  # 30 frames de cooldown
                        alert = {
                            'zone': zone_name,
                            'track_id': track_id,
                            'class_name': class_name,
                            'bbox': bbox,
                            'geolocation': geolocation,  # Ajout de la géolocalisation
                            'type': 'ENTRY',
                            'frame': frame_num,
                            'message': zone.alert_message,
                            'timestamp': frame_id
                        }
                        alerts.append(alert)
                        self.alert_cooldown[track_id] = frame_num
                
                elif is_exit:
                    alert = {
                        'zone': zone_name,
                        'track_id': track_id,
                        'class_name': class_name,
                        'bbox': bbox,
                        'geolocation': geolocation,  # Ajout de la géolocalisation
                        'type': 'EXIT',
                        'frame': frame_num,
                        'message': f"Sortie de {zone_name}",
                        'timestamp': frame_id
                    }
                    alerts.append(alert)
        
        return alerts
    
    def draw_all_zones(self, frame):
        """Dessine toutes les zones sur la frame"""
        for zone in self.zones.values():
            frame = zone.draw(frame)
        return frame
    
    def get_zone_statistics(self):
        """Retourne les statistiques de toutes les zones"""
        stats = {}
        for zone_name, zone in self.zones.items():
            stats[zone_name] = zone.get_statistics()
        return stats
    
    def save_zones_to_file(self, filename="zones_saved.json"):
        """Sauvegarde les zones dans un fichier"""
        zones_data = {}
        for zone_name, zone in self.zones.items():
            zones_data[zone_name] = {
                'type': zone.zone_type,
                'points': zone.points,
                'color': zone.color,
                'alert_message': zone.alert_message
            }
        
        with open(filename, 'w') as f:
            json.dump(zones_data, f, indent=2)
        
        print(f"Zones sauvegardées dans {filename}")
    
    def load_zones_from_file(self, filename="zones_saved.json"):
        """Charge les zones depuis un fichier"""
        try:
            with open(filename, 'r') as f:
                zones_data = json.load(f)
            
            self.zones = {}
            for zone_name, zone_config in zones_data.items():
                zone = AlertZone(
                    name=zone_name,
                    zone_type=zone_config['type'],
                    points=zone_config['points'],
                    color=tuple(zone_config['color']),
                    alert_message=zone_config['alert_message']
                )
                self.zones[zone_name] = zone
            
            print(f"Zones chargées depuis {filename}")
        except FileNotFoundError:
            print(f"Fichier {filename} non trouvé, utilisation des zones par défaut")