# utils/visualization.py
import cv2
import numpy as np
from datetime import datetime

class Visualization:
    """Classe utilitaire pour la visualisation"""
    
    @staticmethod
    def draw_info_panel(frame, info_dict, position="top_left"):
        """
        Dessine un panneau d'informations sur la frame
        info_dict: dictionnaire d'informations à afficher
        position: "top_left", "top_right", "bottom_left", "bottom_right"
        """
        height, width = frame.shape[:2]
        
        # Déterminer la position
        if position == "top_left":
            x, y = 10, 30
            text_align = "left"
        elif position == "top_right":
            x, y = width - 200, 30
            text_align = "left"
        elif position == "bottom_left":
            x, y = 10, height - 10
            text_align = "left"
        elif position == "bottom_right":
            x, y = width - 200, height - 10
            text_align = "left"
        else:
            x, y = 10, 30
            text_align = "left"
        
        # Créer un fond semi-transparent
        overlay = frame.copy()
        cv2.rectangle(overlay, (x-5, y-25), (x+250, y+len(info_dict)*25), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.5, frame, 0.5, 0)
        
        # Afficher chaque information
        for i, (key, value) in enumerate(info_dict.items()):
            text = f"{key}: {value}"
            cv2.putText(frame, text, (x, y + i*25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    @staticmethod
    def draw_fps(frame, fps, position=(10, 30)):
        """Dessine les FPS sur la frame"""
        fps_text = f"FPS: {fps:.1f}"
        cv2.putText(frame, fps_text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        return frame
    
    @staticmethod
    def draw_timestamp(frame, position=(10, 60)):
        """Dessine l'heure actuelle sur la frame"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, position,
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        return frame
    
    @staticmethod
    def draw_object_counter(frame, object_count, position=(10, 90)):
        """Dessine le compteur d'objets sur la frame"""
        count_text = f"Objets: {object_count}"
        cv2.putText(frame, count_text, position,
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        return frame
    
    @staticmethod
    def draw_legend(frame, classes_colors, position="bottom_left"):
        """Dessine une légende des classes"""
        height, width = frame.shape[:2]
        
        if position == "bottom_left":
            start_x, start_y = 10, height - 10
        elif position == "bottom_right":
            start_x, start_y = width - 150, height - 10
        else:
            start_x, start_y = 10, height - 10
        
        # Calculer la hauteur de la légende
        legend_height = len(classes_colors) * 25 + 10
        
        # Fond de la légende
        overlay = frame.copy()
        cv2.rectangle(overlay, (start_x-5, start_y-legend_height),
                     (start_x+145, start_y), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
        
        # Titre de la légende
        cv2.putText(frame, "LEGENDE:", (start_x, start_y-legend_height+20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Éléments de la légende
        for i, (class_name, color) in enumerate(classes_colors.items()):
            y_pos = start_y - legend_height + 40 + i*25
            
            # Carré de couleur
            cv2.rectangle(frame, (start_x, y_pos-10),
                         (start_x+20, y_pos+5), color, -1)
            
            # Nom de la classe
            cv2.putText(frame, class_name, (start_x+30, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    @staticmethod
    def create_heatmap(frame, detections, alpha=0.5):
        """Crée une heatmap des détections"""
        heatmap = np.zeros(frame.shape[:2], dtype=np.float32)
        
        for detection in detections:
            bbox = detection['bbox']
            x1, y1, x2, y2 = map(int, bbox)
            
            # Ajouter du poids au centre de la bounding box
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            
            # Créer un noyau gaussien
            kernel_size = min(x2-x1, y2-y1) // 2
            if kernel_size > 0:
                kernel = cv2.getGaussianKernel(kernel_size*2+1, kernel_size//2)
                kernel_2d = kernel * kernel.T
                
                # Positionner le noyau
                y_start = max(0, center_y - kernel_size)
                y_end = min(frame.shape[0], center_y + kernel_size + 1)
                x_start = max(0, center_x - kernel_size)
                x_end = min(frame.shape[1], center_x + kernel_size + 1)
                
                k_y_start = max(0, kernel_size - center_y)
                k_y_end = kernel_size*2+1 - max(0, center_y + kernel_size + 1 - frame.shape[0])
                k_x_start = max(0, kernel_size - center_x)
                k_x_end = kernel_size*2+1 - max(0, center_x + kernel_size + 1 - frame.shape[1])
                
                if y_end > y_start and x_end > x_start:
                    heatmap[y_start:y_end, x_start:x_end] += \
                        kernel_2d[k_y_start:k_y_end, k_x_start:k_x_end]
        
        # Normaliser la heatmap
        if heatmap.max() > 0:
            heatmap = heatmap / heatmap.max()
        
        # Convertir en couleur
        heatmap_color = cv2.applyColorMap((heatmap * 255).astype(np.uint8), cv2.COLORMAP_JET)
        
        # Superposer à la frame originale
        combined = cv2.addWeighted(frame, 1-alpha, heatmap_color, alpha, 0)
        
        return combined
    
    @staticmethod
    def draw_grid(frame, grid_size=50):
        """Dessine une grille sur la frame"""
        height, width = frame.shape[:2]
        
        # Lignes verticales
        for x in range(0, width, grid_size):
            cv2.line(frame, (x, 0), (x, height), (50, 50, 50), 1)
        
        # Lignes horizontales
        for y in range(0, height, grid_size):
            cv2.line(frame, (0, y), (width, y), (50, 50, 50), 1)
        
        # Ajouter les coordonnées
        for x in range(0, width, grid_size):
            for y in range(0, height, grid_size):
                cv2.putText(frame, f"{x},{y}", (x+2, y+12),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (100, 100, 100), 1)
        
        return frame