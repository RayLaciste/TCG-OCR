import cv2
import time
from PIL import Image

from webcam import Webcam
from ocr_engine import CardOCR
from tcgdex import TCGdexMatcher
from visualizer import Visualizer

class CardScanner:
    
    def __init__(self, target_set=None, process_interval=0.5):
        self.webcam = Webcam()
        self.ocr = CardOCR()
        self.matcher = TCGdexMatcher(target_set=target_set)
        self.visualizer = Visualizer()
        
        self.process_interval = process_interval
        self.last_process_time = 0
        
        self.current_card_info = None
        self.current_card_name = None
        self.current_bbox = None  # Store detected card boundary
        
        self.fps_start_time = time.time()
        self.fps_count = 0
        self.current_fps = 0
        
    def process_frame(self, frame):
        """
        Docstring for process_frame
        
        :param self: The instance of the CardScanner class
        :param frame: OpenCV frame
        
        :returns: Card info dict
        """
        
        try:
            # Convert frame to PIL image for OCR
            pil_image = self.webcam.frame_to_pil(frame)
            
            # Extract card name using OCR
            card_name = self.ocr.read_card_name(pil_image)
            
            print(f"Detected card name: {card_name}")
        
            if not card_name or len(card_name) < 3:
                return None
            
            # avoid re-processing the same card
            if card_name == self.current_card_name:
                return self.current_card_info
            
            print(f"Searching for card '{card_name}' in TCGdex")
            
            best_match = self.matcher.find_best_match(card_name, pil_image)
            
            if not best_match:
                print(f"No match found for '{card_name}'")
                return None
            
            card_info = {
                "status": "success",
                "card_name": best_match.name,
                "set_name": best_match.set.name,
                "set_id": best_match.set.id,
                "card_number": best_match.number,
                "hp": best_match.hp,
                "types": best_match.types,
                "rarity": best_match.rarity,
                "hash_distance": best_match.hash_distance,
            }
            
            print(f"Found match: {card_info['card_name']} from set {card_info['set_name']} (#{card_info['card_number']})")
            
            self.current_card_info = card_info
            self.current_card_name = card_name
            
            return card_info
        
        except Exception as e:
            print(f"Error processing frame: {e}")
            return None
        
    def update_fps(self):
        self.fps_count += 1
        
        elapsed = time.time() - self.fps_start_time
        
        if elapsed >= 1.0:
            self.current_fps = self.fps_count / elapsed
            self.fps_start_time = time.time()
            self.fps_count = 0
            
    def run(self):
        print("Starting webcam")
        print("Press 'q' to quit")
        
        if not self.webcam.start():
            print("failed to start webcam")
            return
        
        try:
            while True:
                frame = self.webcam.read_frame()
                
                if frame is None:
                    print("Failed to read frame from webcam")
                    continue
                
                self.update_fps()
                
                current_time = time.time()
                should_process = (current_time - self.last_process_time) > self.process_interval
                
                # Process frame for card detection
                if should_process:
                    self.last_process_time = current_time
                    # Detect card boundary
                    self.current_bbox = self.visualizer.detect_card_contour(frame)
                    # Only process OCR if card is detected
                    if self.current_bbox:
                        self.process_frame(frame)
                    else:
                        # Clear card info if no card detected
                        self.current_card_info = None
                        self.current_card_name = None
                
                # Draw visualization
                annotated = self.visualizer.draw_bounding_box(
                    frame,
                    self.current_card_info,
                    bbox=self.current_bbox
                )
                
                # Add FPS counter
                annotated = self.visualizer.draw_fps(annotated, self.current_fps)
                
                 # Add status
                if should_process:
                    status = "Processing..."
                else:
                    status = "Detecting"
                
                annotated = self.visualizer.draw_status(annotated, status)
                
                # Display
                cv2.imshow("Pokemon Card Detector", annotated)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nQuitting...")
                    break
                
        finally:
            self.webcam.release()
            cv2.destroyAllWindows()
            print("\n✓ Cleanup complete")

if __name__ == "__main__":
    # Configuration
    TARGET_SET = "sv03.5"
    PROCESS_INTERVAL = 0.5  # Process every 0.5 seconds
    
    # Create and run detector
    detector = CardScanner(
        target_set=TARGET_SET,
        process_interval=PROCESS_INTERVAL
    )
    
    detector.run()