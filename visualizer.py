import cv2
import numpy as np

class Visualizer:
    def __init__(self):
        self.box_color = (0, 255, 0)
        self.text_bg_color = (0, 255, 0)
        self.text_color = (0, 0, 0)
        
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        self.font_scale = 0.7
        self.font_thickness = 2
        
    def detect_card_contour(self, frame):
        """
        Detect card boundaries in the frame using contour detection.
        
        args:
            frame: OpenCV frame (BGR)
        
        Returns:
            Bounding box (x, y, w, h) if card detected, None otherwise
        """
        # Grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # Filter contours by area and aspect ratio (cards are rectangular)
        frame_area = frame.shape[0] * frame.shape[1]
        min_area = frame_area * 0.05  # At least 5% of frame
        max_area = frame_area * 0.8   # At most 80% of frame
        
        card_contours = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            if area < min_area or area > max_area:
                continue
            
            # Get bounding rectangle
            x, y, w, h = cv2.boundingRect(contour)
            
            # Check aspect ratio (Pokemon cards are roughly 2.5:3.5 or 0.71)
            aspect_ratio = w / h if h > 0 else 0
            
            # Accept cards in portrait (0.5-0.8) or landscape (1.25-2.0) orientation
            if (0.5 <= aspect_ratio <= 0.8) or (1.25 <= aspect_ratio <= 2.0):
                card_contours.append((contour, area, (x, y, w, h)))
        
        if not card_contours:
            return None
        
        # Return the largest valid contour
        largest_contour = max(card_contours, key=lambda x: x[1])
        return largest_contour[2]  # Return (x, y, w, h)
    
    def draw_bounding_box(self, frame, card_info, bbox=None):
        """
        Draw bounding box around detected card with info overlay.
        
        Args:
            frame: OpenCV frame
            card_info: Dictionary with card information
            bbox: Optional manual bounding box (x, y, w, h)
        
        Returns:
            Annotated frame
        """
        annotated = frame.copy()
        
        # Auto-detect card if no bbox provided
        if bbox is None:
            bbox = self.detect_card_contour(frame)
        
        # Only draw if we have a bounding box (card detected)
        if bbox is None:
            return annotated
            
        x, y, w, h = bbox
        
        # Draw bounding box
        cv2.rectangle(annotated, (x, y), (x + w, y + h), self.box_color, thickness=3)
        
        # Prepare text lines
        lines = []
        
        if card_info and card_info.get("status") == "success":
            lines.append(card_info["card_name"])
            lines.append(f"Set: {card_info['set_name']} #{card_info['card_number']}")
            
            if card_info.get("price"):
                lines.append(f"Price: ${card_info['price']:.2f}")
                
            # Confidence indicator
            distance = card_info.get("hash_distance", 999)
            if distance < 10:
                lines.append("High confidence")
            elif distance < 20:
                lines.append("Medium confidence")
        else:
            lines = ["Card Detected"]
            
        # Draw text below bbox
        text_y = y + h + 30
        
        # Make sure text doesn't go off screen
        frame_height = frame.shape[0]
        if text_y > frame_height - 100:
            # Draw above the box instead
            text_y = y - 10
            reverse_order = True
        else:
            reverse_order = False
        
        # Reverse order if drawing above
        if reverse_order:
            lines = lines[::-1]
        
        for i, line in enumerate(lines):
            # Get text size
            (text_w, text_h), baseline = cv2.getTextSize(
                line, self.font, self.font_scale, self.font_thickness
            )
            
            if reverse_order:
                # Draw upwards
                current_y = text_y - (i * (text_h + 15))
                bg_y1 = current_y - text_h - 5
                bg_y2 = current_y + 5
            else:
                # Draw downwards
                current_y = text_y + (i * (text_h + 15))
                bg_y1 = current_y - text_h - 5
                bg_y2 = current_y + 5
            
            # Draw background rectangle
            bg_x1 = x
            bg_x2 = x + text_w + 10
            
            cv2.rectangle(annotated, (bg_x1, bg_y1), (bg_x2, bg_y2),
                         self.text_bg_color, thickness=-1)  # Filled
            
            # Draw text
            cv2.putText(annotated, line, (x + 5, current_y),
                       self.font, self.font_scale, self.text_color,
                       self.font_thickness)
        
        return annotated
    
    def draw_fps(self, frame, fps):
        """
        Args:
            frame: OpenCV frame
            fps: Frames per second (float)
        
        Returns:
            Frame with FPS overlay
        """
        fps_text = f"FPS: {fps:.1f}"
        
        # Draw in top-right corner
        cv2.putText(frame, fps_text, (frame.shape[1] - 120, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return frame
    
    def draw_status(self, frame, status_text, color=(0, 255, 255)):
        """        
        Args:
            frame: OpenCV frame
            status_text: Status message
            color: Text color in BGR
        
        Returns:
            Frame with status text
        """
        # Draw in bottom-left corner
        cv2.putText(frame, status_text, (10, frame.shape[0] - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame