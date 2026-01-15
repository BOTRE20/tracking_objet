# alert_system.py
import cv2
import json
import time
from datetime import datetime
import logging
from config import ALERT_LOG_FILE, ALERT_HISTORY_FILE

class AlertSystem:
    """Système de gestion des alertes"""
    def __init__(self):
        self.alerts = []
        self.alert_history = []
        self.total_alerts = 0
        self.show_google_maps = False  # DÉSACTIVÉ par défaut
        
        # Configuration du logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(ALERT_LOG_FILE),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Statistiques
        self.stats = {
            'total_alerts': 0,
            'alerts_by_zone': {},
            'alerts_by_class': {},
            'alerts_by_hour': {}
        }
    
    def trigger_alert(self, alert_data):
        """
        Déclenche une alerte
        alert_data: dictionnaire contenant les informations d'alerte
        """
        # Ajouter un timestamp
        alert_data['alert_id'] = self.total_alerts + 1
        alert_data['timestamp'] = datetime.now().isoformat()
        alert_data['timestamp_readable'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
       # alert_data['timestamp_readable'] = datetime.now().strftime("%H:%M:%S")
        
        # Ajouter à l'historique
        self.alerts.append(alert_data)
        self.alert_history.append(alert_data)
        self.total_alerts += 1
        
        # Mettre à jour les statistiques
        self._update_statistics(alert_data)
        
        # Journaliser l'alerte
        log_message = self._format_alert_message(alert_data)
        self.logger.warning(log_message)
        
        # Afficher dans la console avec lien Google Maps
        print(f"\n🚨 ALERTE #{alert_data['alert_id']}")
       # print(f"   Zone: {alert_data['zone']}")
        print(f"   Objet: {alert_data['class_name']} (ID: {alert_data['track_id']})  detecté dans la ")
      #  print(f"   Type: {alert_data['type']}")
        print(f"    {alert_data['message']} au" )
        print(f"   {alert_data['timestamp_readable']} à la DERSI  voir le lien Google Maps ci-dessous.")
        #print((f"{alert_data['alert_id']}: {alert_data['class_name']} (ID: {alert_data['track_id']} detecté dans la  {alert_data['message']} à {alert_data['timestamp_readable']} à la DERSI  voir le lien Google Maps ci-dessous."))

        
        # Afficher les informations de géolocalisation
        if 'geolocation' in alert_data:
            geoloc = alert_data['geolocation']
            if geoloc and 'latitude' in geoloc and 'longitude' in geoloc:
                lat = geoloc['latitude']
                lon = geoloc['longitude']
                print(f"   Localisation: {lat:.7f}, {lon:.7f}")
                
                if 'google_maps_link' in geoloc and geoloc['google_maps_link']:
                    print(f"   Google Maps: {geoloc['google_maps_link']}")
                    
                    # Option pour ouvrir automatiquement Google Maps (DÉSACTIVÉ)
                    if self.show_google_maps:
                        try:
                            # Ouvrir dans le navigateur par défaut
                            # webbrowser.open(geoloc['google_maps_link'])
                            # print("    Carte Google Maps ouverte dans le navigateur")
                            pass
                        except:
                            print("   Impossible d'ouvrir Google Maps automatiquement")
        
        # Sauvegarder l'historique
        if self.total_alerts % 10 == 0:  # Sauvegarder tous les 10 alertes
            self.save_alerts_to_file()
        
        return alert_data
    
    def _format_alert_message(self, alert_data):
        """Formate le message d'alerte pour le log"""
        message = (f"ALERTE #{alert_data['alert_id']} - "
                  f"{alert_data['zone']} - "
                  f"{alert_data['class_name']} {alert_data['track_id']} - "
                  f"{alert_data['type']} - {alert_data['message']}")
        
        # Ajouter la géolocalisation au log
        if 'geolocation' in alert_data:
            geoloc = alert_data['geolocation']
            if geoloc and 'latitude' in geoloc and 'longitude' in geoloc:
                message += f" - GPS: {geoloc['latitude']:.7f},{geoloc['longitude']:.7f}"
        
        return message
    
    def _update_statistics(self, alert_data):
        """Met à jour les statistiques des alertes"""
        zone = alert_data['zone']
        class_name = alert_data['class_name']
        hour = datetime.now().hour
        
        # Alertes par zone
        if zone not in self.stats['alerts_by_zone']:
            self.stats['alerts_by_zone'][zone] = 0
        self.stats['alerts_by_zone'][zone] += 1
        
        # Alertes par classe
        if class_name not in self.stats['alerts_by_class']:
            self.stats['alerts_by_class'][class_name] = 0
        self.stats['alerts_by_class'][class_name] += 1
        
        # Alertes par heure
        if hour not in self.stats['alerts_by_hour']:
            self.stats['alerts_by_hour'][hour] = 0
        self.stats['alerts_by_hour'][hour] += 1
        
        self.stats['total_alerts'] = self.total_alerts
    
    def draw_alert_on_frame(self, frame, alert_data, duration=100):
        """Dessine une alerte sur la frame"""
        bbox = alert_data['bbox']
        x1, y1, x2, y2 = map(int, bbox)
        
        # Couleur de l'alerte (rouge clignotant)
        current_time = time.time()
        if int(current_time * 2) % 2 == 0:  # Clignotement toutes les 0.5s
            color = (0, 0, 255)  # Rouge
        else:
            color = (0, 100, 255)  # Rouge foncé
        
        # Dessiner la bounding box en surbrillance
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        
        # Ajouter un fond pour le texte
        alert_text = f"ALERTE: {alert_data['class_name']} dans {alert_data['zone']}"
        text_size = cv2.getTextSize(alert_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        cv2.rectangle(frame, (x1, y1 - text_size[1] - 20),
                     (x1 + text_size[0] + 20, y1), color, -1)
        
        # Ajouter le texte d'alerte
        cv2.putText(frame, alert_text, (x1 + 10, y1 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Ajouter les coordonnées GPS si disponibles
        if 'geolocation' in alert_data and alert_data['geolocation']:
            geoloc = alert_data['geolocation']
            if 'latitude' in geoloc and 'longitude' in geoloc:
                gps_text = f"GPS: {geoloc['latitude']:.7f}, {geoloc['longitude']:.7f}"
                
                # Dessiner un deuxième fond pour les coordonnées GPS
                gps_text_size = cv2.getTextSize(gps_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                cv2.rectangle(frame, (x1, y1 - text_size[1] - 45),
                            (x1 + gps_text_size[0] + 10, y1 - 25), color, -1)
                
                # Ajouter le texte GPS
                cv2.putText(frame, gps_text, (x1 + 5, y1 - 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def draw_alerts_panel(self, frame, max_alerts=5):
        """Dessine un panneau d'alertes sur la frame"""
        height, width = frame.shape[:2]
        
        # Créer un panneau semi-transparent
        panel_width = 500
        panel_height = 220
        panel_x = width - panel_width - 10
        panel_y = 10
        
        # Fond du panneau
        overlay = frame.copy()
        cv2.rectangle(overlay, (panel_x, panel_y),
                     (panel_x + panel_width, panel_y + panel_height),
                     (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)
        
        # Bordure du panneau
        cv2.rectangle(frame, (panel_x, panel_y),
                     (panel_x + panel_width, panel_y + panel_height),
                     (0, 0, 255), 2)
        
        # Titre du panneau
        title = "SYSTEME D'ALERTE"
        cv2.putText(frame, title, (panel_x + 10, panel_y + 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        
        # Compteur d'alertes
        count_text = f"Alertes totales: {self.total_alerts}"
        cv2.putText(frame, count_text, (panel_x + 10, panel_y + 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Afficher les dernières alertes
        recent_alerts = self.alerts[-max_alerts:] if self.alerts else []
        
        for i, alert in enumerate(recent_alerts):
            # Formater le texte de l'alerte
            time_str = alert['timestamp_readable'][11:19] if 'timestamp_readable' in alert else "N/A"
            zone_name = alert['zone'][:15] if len(alert['zone']) > 15 else alert['zone']
            
            alert_text = f"{time_str} - {zone_name}"
            if len(alert_text) > 35:
                alert_text = alert_text[:32] + "..."
            
            y_pos = panel_y + 90 + (i * 25)
            color = (0, 200, 255) if i == len(recent_alerts) - 1 else (255, 255, 255)
            
            cv2.putText(frame, alert_text, (panel_x + 10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            
            # Ajouter un indicateur GPS si disponible
            if 'geolocation' in alert and alert['geolocation']:
                gps_icon = "📍"
                cv2.putText(frame, gps_icon, (panel_x + panel_width - 30, y_pos),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        return frame
    
    def save_alerts_to_file(self, filename=None):
        """Sauvegarde l'historique des alertes dans un fichier"""
        if filename is None:
            filename = ALERT_HISTORY_FILE
        
        try:
            with open(filename, 'w') as f:
                json.dump(self.alert_history, f, indent=2, default=str)
            
            print(f"Historique des alertes sauvegardé dans {filename}")
        except Exception as e:
            print(f"Erreur lors de la sauvegarde des alertes: {e}")
    
    def load_alerts_from_file(self, filename=None):
        """Charge l'historique des alertes depuis un fichier"""
        if filename is None:
            filename = ALERT_HISTORY_FILE
        
        try:
            with open(filename, 'r') as f:
                self.alert_history = json.load(f)
            
            self.total_alerts = len(self.alert_history)
            print(f"Historique des alertes chargé depuis {filename}")
        except FileNotFoundError:
            print(f"Fichier {filename} non trouvé, création d'un nouvel historique")
        except Exception as e:
            print(f"Erreur lors du chargement des alertes: {e}")
    
    def generate_report(self):
        """Génère un rapport des alertes avec géolocalisation"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_alerts': self.total_alerts,
            'alerts_by_zone': self.stats['alerts_by_zone'],
            'alerts_by_class': self.stats['alerts_by_class'],
            'alerts_by_hour': self.stats['alerts_by_hour'],
            'recent_alerts': self.alerts[-10:] if self.alerts else []
        }
        
        # Ajouter les statistiques géographiques
        geolocation_stats = self._get_geolocation_statistics()
        report['geolocation_statistics'] = geolocation_stats
        
        # Sauvegarder le rapport
        report_file = f"output/alert_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"Rapport généré: {report_file}")
        
        # Générer également un rapport CSV avec les coordonnées
        self._generate_geolocation_csv_report()
        
        return report
    
    def _get_geolocation_statistics(self):
        """Calcule des statistiques sur les géolocalisations des alertes"""
        if not self.alert_history:
            return {}
        
        locations = []
        for alert in self.alert_history:
            if 'geolocation' in alert and alert['geolocation']:
                geoloc = alert['geolocation']
                if 'latitude' in geoloc and 'longitude' in geoloc:
                    locations.append({
                        'lat': geoloc['latitude'],
                        'lon': geoloc['longitude'],
                        'class': alert.get('class_name', 'unknown'),
                        'zone': alert.get('zone', 'unknown'),
                        'timestamp': alert.get('timestamp', 'unknown')
                    })
        
        if not locations:
            return {'total_locations': 0}
        
        # Calculer les statistiques
        lats = [loc['lat'] for loc in locations]
        lons = [loc['lon'] for loc in locations]
        
        stats = {
            'total_locations': len(locations),
            'avg_latitude': sum(lats) / len(lats),
            'avg_longitude': sum(lons) / len(lons),
            'min_latitude': min(lats),
            'max_latitude': max(lats),
            'min_longitude': min(lons),
            'max_longitude': max(lons),
            'locations_by_class': {}
        }
        
        # Compter par classe
        for loc in locations:
            class_name = loc['class']
            if class_name not in stats['locations_by_class']:
                stats['locations_by_class'][class_name] = 0
            stats['locations_by_class'][class_name] += 1
        
        return stats
    
    def _generate_geolocation_csv_report(self):
        """Génère un rapport CSV avec toutes les géolocalisations"""
        if not self.alert_history:
            return
        
        csv_file = f"output/geolocations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(csv_file, 'w', encoding='utf-8') as f:
            # En-tête
            f.write("alert_id,timestamp,zone,class_name,track_id,latitude,longitude,google_maps_link\n")
            
            # Données
            for alert in self.alert_history:
                alert_id = alert.get('alert_id', 'N/A')
                timestamp = alert.get('timestamp', 'N/A')
                zone = alert.get('zone', 'N/A')
                class_name = alert.get('class_name', 'N/A')
                track_id = alert.get('track_id', 'N/A')
                
                latitude = 'N/A'
                longitude = 'N/A'
                google_maps_link = 'N/A'
                
                if 'geolocation' in alert and alert['geolocation']:
                    geoloc = alert['geolocation']
                    latitude = geoloc.get('latitude', 'N/A')
                    longitude = geoloc.get('longitude', 'N/A')
                    google_maps_link = geoloc.get('google_maps_link', 'N/A')
                
                f.write(f"{alert_id},{timestamp},{zone},{class_name},{track_id},{latitude},{longitude},{google_maps_link}\n")
        
        print(f"Rapport CSV des géolocalisations généré: {csv_file}")
    
    def clear_old_alerts(self, max_age_hours=24):
        """Efface les alertes trop anciennes"""
        if not self.alert_history:
            return
        
        current_time = datetime.now()
        kept_alerts = []
        
        for alert in self.alert_history:
            alert_time = datetime.fromisoformat(alert['timestamp'])
            age_hours = (current_time - alert_time).total_seconds() / 3600
            
            if age_hours <= max_age_hours:
                kept_alerts.append(alert)
        
        removed_count = len(self.alert_history) - len(kept_alerts)
        self.alert_history = kept_alerts
        self.total_alerts = len(self.alert_history)
        
        if removed_count > 0:
            print(f"{removed_count} alertes trop anciennes effacées")
            self.save_alerts_to_file()