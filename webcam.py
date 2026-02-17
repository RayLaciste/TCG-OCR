import cv2
import numpy as np
from PIL import Image

class Webcam:
    def __init__(self, camera_id=0, frame_width=1280, frame_height=720):
        self.camera_id = camera_id
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.cap = None
        
    def start(self):
        """
        Start capture
        
        Returns:
        True if the webcam is successfully started, False otherwise.
        """
        
        self.cap = cv2.VideoCapture(self.camera_id)
        
        if not self.cap.isOpened():
            print("Error: Could not open webcam.")
            return False
        
        # Set Resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
        
        # Get Actual Resolution
        actual_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        actual_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        
        print(f"Webcam started with resolution: {int(actual_width)}x{int(actual_height)}")
        return True
    
    def read_frame(self):
        """
        Read a frame from the webcam
        
        Returns:
        Frame as NumPy array (BGR) or None
        """
        
        if self.cap is None or not self.cap.isOpened():
            return None
    
        ret, frame = self.cap.read()
        
        if not ret:
            return None

        return frame
    
    def frame_to_pil(self, frame):
        """
        Convert OpenCV frame (BGR) to PIL Image (RGB)
        
        ARgs:
        frame: OpenCV frame NumPy array (BGR)
        
        returns:
        PIL Image in RGB
        """
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(rgb_frame)
    
    def release(self):
        """
        Release the webcam resource
        """
        if self.cap is not None:
            self.cap.release()
            print("Webcam released.")
            
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_value, traceback):
        self.release()

if __name__ == "__main__":
    with Webcam() as webcam:
        while True:
            frame = webcam.read_frame()
            
            if frame is None:
                break
            
            # Display frame
            cv2.imshow("Webcam", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    cv2.destroyAllWindows()