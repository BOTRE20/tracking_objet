# main.py
#  BOTRE LARE Aboudou
import cv2
import time
import numpy as np
from datetime import datetime

# Importation des modules personnalisés
from config import *
from models.detector import ObjectDetector
from tracking.tracker import MultiObjectTracker
from zones.zone_manager import ZoneManager
from alert_system import AlertSystem
from utils.visualization import Visualization

class ObjectDetectionSystem:
    """Système principal de détection et tracking d'objets"""
    
    def __init__(self):
        # Initialiser les composants
        self.detector = ObjectDetector()
        self.tracker = MultiObjectTracker()
        self.zone_manager = ZoneManager()
        self.alert_system = AlertSystem()
        self.visualization = Visualization()
        
        # Variables de performance
        self.frame_count = 0
        self.fps = 0
        self.processing_times = []
        
        # Statistiques
        self.stats = {
            'total_frames': 0,
            'total_detections': 0,
            'total_tracks': 0,
            'total_alerts': 0
        }
        
        # Contrôles
        self.paused = False
        self.show_zones = True
        self.show_trajectories = True
        self.show_info = True
        self.show_gps = True  # Afficher les coordonnées GPS
        
        print("=" * 50)
        print("SYSTEME DE DETECTION ET TRACKING D'OBJETS AVEC GEOLOCALISATION")
        print("=" * 50)
        print(f"Modèle: {MODEL_TYPE}")
        print(f"Classes à tracker: {TRACK_CLASSES}")
        print(f"Zones configurées: {len(self.zone_manager.zones)}")
        print("=" * 50)
    
    def process_video(self, video_source=VIDEO_SOURCE):
        """Traite le flux vidéo"""
        
        # Ouvrir la source vidéo
        if isinstance(video_source, int) or video_source.isdigit():
            cap = cv2.VideoCapture(int(video_source))
            print(f"Utilisation de la webcam: {video_source}")
        else:
            cap = cv2.VideoCapture(video_source)
            print(f"Ouverture de la vidéo: {video_source}")
        
        if not cap.isOpened():
            print(f"Erreur: Impossible d'ouvrir la source {video_source}")
            return
        
        # Obtenir les propriétés de la vidéo
        self.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.video_fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        print(f"Résolution: {self.width}x{self.height}")
        print(f"FPS source: {self.video_fps}")
        print("=" * 50)
        print("Commandes:")
        print("  Q: Quitter")
        print("  P: Pause/Reprise")
        print("  Z: Afficher/Cacher les zones")
        print("  T: Afficher/Cacher les trajectoires")
        print("  I: Afficher/Cacher les informations")
        print("  G: Afficher/Cacher les coordonnées GPS")
        print("  S: Sauvegarder une capture")
        print("  R: Générer un rapport")
        print("=" * 50)
        print("NOTE: Google Maps ne s'ouvrira PAS automatiquement")
        print("Les liens sont affichés dans la console pour copier/coller")
        print("=" * 50)
        
        # Mettre à jour les dimensions des zones
        self.zone_manager.update_frame_dimensions(self.width, self.height)
        
        # Préparer l'enregistrement vidéo
        if SAVE_OUTPUT:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(
                VIDEO_OUTPUT, 
                fourcc, 
                self.video_fps, 
                (self.width, self.height)
            )
            print(f"Enregistrement vidéo activé: {VIDEO_OUTPUT}")
        
        # Variables pour le calcul des FPS
        prev_time = time.time()
        
        # Boucle principale de traitement
        while True:
            if not self.paused:
                # Lire la frame
                ret, frame = cap.read()
                if not ret:
                    print("Fin de la vidéo ou erreur de lecture")
                    break
                
                self.frame_count += 1
                self.stats['total_frames'] += 1
                
                # Sauter des frames si configuré
                if SKIP_FRAMES > 0 and self.frame_count % (SKIP_FRAMES + 1) != 0:
                    continue
                
                # Redimensionner si configuré
                if RESIZE_FACTOR != 1.0:
                    new_width = int(self.width * RESIZE_FACTOR)
                    new_height = int(self.height * RESIZE_FACTOR)
                    frame = cv2.resize(frame, (new_width, new_height))
                
                # Détection d'objets
                detections = self.detector.detect(frame)
                self.stats['total_detections'] += len(detections)
                
                # Tracking des objets
                tracked_detections = self.tracker.update(detections, self.frame_count)
                track_stats = self.tracker.get_track_statistics()
                self.stats['total_tracks'] = track_stats['total_tracks']
                
                # Vérification des zones d'alerte
                alerts = self.zone_manager.check_detections(
                    tracked_detections, 
                    time.time(),
                    self.frame_count
                )
                
                # Traiter les alertes
                for alert in alerts:
                    self.alert_system.trigger_alert(alert)
                    self.stats['total_alerts'] += 1
                
                # Dessiner les éléments visuels
                if self.show_zones:
                    frame = self.zone_manager.draw_all_zones(frame)
                
                if self.show_trajectories:
                    frame = self.tracker.draw_tracks(frame, show_trajectory=True)
                else:
                    frame = self.detector.draw_detections(frame, tracked_detections)
                
                # Dessiner les alertes récentes
                if alerts:
                    for alert in alerts[-3:]:  # 3 dernières alertes
                        frame = self.alert_system.draw_alert_on_frame(frame, alert)
                
                # Panneau d'alertes
                frame = self.alert_system.draw_alerts_panel(frame)
                
                # Calcul des FPS
                current_time = time.time()
                self.fps = 1.0 / (current_time - prev_time) if current_time > prev_time else 0
                prev_time = current_time
                
                # Afficher les informations
                if self.show_info:
                    # Informations système
                    info = {
                        'Frame': self.frame_count,
                        'FPS': f"{self.fps:.1f}",
                        'Objets': len(tracked_detections),
                        'Tracks': track_stats['total_tracks'],
                        'Alertes': self.stats['total_alerts']
                    }
                    frame = self.visualization.draw_info_panel(frame, info, "top_left")
                    
                    # Légende
                    legend_classes = {
                        'person': COLORS['person'],
                        'car': COLORS['car'],
                        'handbag': COLORS['handbag'],
                        'cell phone': COLORS['cell phone'],
                        'backpack': COLORS['backpack'],
                        'helmet': COLORS['helmet'],
                        'suitcase': COLORS['suitcase']
                    }
                    frame = self.visualization.draw_legend(frame, legend_classes, "bottom_left")
                    
                    # Afficher l'état de la géolocalisation
                    if self.show_gps:
                        gps_status = {
                            'Geolocalisation': 'ACTIVE',
                     #       'Mode GPS': 'SIMULATION',
                     #       'Base GPS': '6.1760501,1.2143058'
                        }
                        frame = self.visualization.draw_info_panel(frame, gps_status, "top_right")
                
                # Afficher la frame
                if SHOW_DISPLAY:
                    cv2.imshow('Detection et Tracking d\'Objets avec Geolocalisation', frame)
                
                # Enregistrer la frame
                if SAVE_OUTPUT:
                    self.video_writer.write(frame)
            
            # Gestion des touches
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('p'):
                self.paused = not self.paused
                print(f"Pause: {'Activée' if self.paused else 'Désactivée'}")
            elif key == ord('z'):
                self.show_zones = not self.show_zones
                print(f"Zones: {'Affichées' if self.show_zones else 'Cachées'}")
            elif key == ord('t'):
                self.show_trajectories = not self.show_trajectories
                print(f"Trajectoires: {'Affichées' if self.show_trajectories else 'Cachées'}")
            elif key == ord('i'):
                self.show_info = not self.show_info
                print(f"Informations: {'Affichées' if self.show_info else 'Cachées'}")
            elif key == ord('g'):
                self.show_gps = not self.show_gps
                print(f"Coordonnées GPS: {'Affichées' if self.show_gps else 'Cachées'}")
            elif key == ord('s'):
                self.save_snapshot(frame)
            elif key == ord('r'):
                self.generate_report()
        
        # Nettoyage
        cap.release()
        if SAVE_OUTPUT:
            self.video_writer.release()
        cv2.destroyAllWindows()
        
        # Générer le rapport final
        self.final_report()
    
    def save_snapshot(self, frame):
        """Sauvegarde une capture d'écran"""
        if frame is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"output/snapshot_{timestamp}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Capture sauvegardée: {filename}")
    
    def generate_report(self):
        """Génère un rapport du système"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'statistics': self.stats,
            'track_stats': self.tracker.get_track_statistics(),
            'zone_stats': self.zone_manager.get_zone_statistics(),
            'alert_stats': self.alert_system.stats
        }
        
        # Sauvegarder le rapport
        filename = f"output/system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        import json
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"Rapport généré: {filename}")
        
        # Générer également un rapport des alertes avec géolocalisation
        self.alert_system.generate_report()
        
        return report
    
    def final_report(self):
        """Affiche le rapport final"""
        print("\n" + "=" * 50)
        print("RAPPORT FINAL AVEC GEOLOCALISATION")
        print("=" * 50)
        print(f"Frames traitées: {self.stats['total_frames']}")
        print(f"Détections totales: {self.stats['total_detections']}")
        print(f"Tracks créés: {self.stats['total_tracks']}")
        print(f"Alertes déclenchées: {self.stats['total_alerts']}")
        print(f"FPS moyen: {self.fps:.1f}")
        print("=" * 50)
        
        # Afficher quelques coordonnées GPS d'exemple
        print("\nExemples de coordonnées GPS générées:")
        print("Base: 6.1760501, 1.2143058")
        print("Variations: ±0.0001 (~10-50 mètres)")
        print("\nNOTE: Les liens Google Maps sont affichés dans la console")
        print("Copiez-les manuellement si nécessaire")
        print("=" * 50)
        
        # Sauvegarder les alertes
        self.alert_system.save_alerts_to_file()
        
        # Sauvegarder les zones
        self.zone_manager.save_zones_to_file()
        
        # Générer un rapport final
        self.generate_report()

def main():
    """Fonction principale"""
    
    # Créer le système
    system = ObjectDetectionSystem()
    
    try:
        # Traiter la vidéo
        system.process_video(VIDEO_SOURCE)
        
    except KeyboardInterrupt:
        print("\nArrêt demandé par l'utilisateur")
    except Exception as e:
        print(f"\nErreur: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nSystème arrêté")

if __name__ == "__main__":
    main()


"""Ouvre la source vidéo (fichier ou webcam) et récupère ses propriétés (largeur, hauteur, FPS).
  - Met à jour les dimensions des zones en fonction de la résolution de la vidéo.
  - Prépare l'enregistrement vidéo si SAVE_OUTPUT est True.
  - Boucle principale de traitement :
     a. Lecture de la frame.
     b. Mise à jour du compteur de frames.
     c. Saut de frames si configuré (SKIP_FRAMES).
     d. Redimensionnement de la frame si configuré (RESIZE_FACTOR).
     e. Détection d'objets avec le détecteur.
     f. Mise à jour du tracker avec les détections.
     g. Vérification des zones d'alerte pour les détections suivies.
     h. Déclenchement des alertes.
     i. Dessin des éléments visuels (zones, trajectoires, alertes, panneaux d'information, légende, état GPS).
     j. Affichage de la frame (si SHOW_DISPLAY est True).
     k. Enregistrement de la frame (si SAVE_OUTPUT est True).
  - Gestion des touches clavier pour les commandes (pause, affichage/masquage des zones, etc.)."""