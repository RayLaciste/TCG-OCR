import pytesseract
import numpy as np
import cv2
import re
from PIL import Image, ImageEnhance, ImageFilter

class CardOCR:
    
    def __init__(self, crop_percent=0.09):
        self.crop_percent = crop_percent
        
    def preprocess_image(self, pil_image):
        # Resize to standard width
        target_width = 1000
        width_percent = target_width / float(pil_image.size[0])
        new_height = int((pil_image.size[1] * width_percent))
        img = pil_image.resize((target_width, new_height), Image.LANCZOS)
        
        # Enhance brightness and contrast
        img = ImageEnhance.Brightness(img).enhance(1.75)
        img = ImageEnhance.Contrast(img).enhance(2.25)
        
        # Grayscale
        img = img.convert("L")
        
        # Denoise
        img = img.filter(ImageFilter.GaussianBlur(radius=1))
        
         # Crop to title region (left 75%, top 9%)
        width, height = img.size
        title_region = img.crop((0, 0, int(width*0.75), int(height * self.crop_percent)))
        
        # Binarization
        img_array = np.array(title_region)
        _, thresh = cv2.threshold(img_array, 170, 255, cv2.THRESH_BINARY_INV)
        
        return Image.fromarray(thresh)
    
    def extract_text(self, pil_image):
        preprocessed_image = self.preprocess_image(pil_image)
        custom_config = '--psm 6 --oem 3'   
        raw_text = pytesseract.image_to_string(preprocessed_image, config=custom_config)
        
        return raw_text
    
    def clean_text(self, text):
        # Remove non-alphabetic characters (keep spaces)
        text = re.sub(r"[^a-zA-Z\s]", "", text)
        
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Title case (capitalize each word)
        text = text.title()
        
        return text
    
    def read_card_name(self, pil_image):
        raw_text = self.extract_text(pil_image)
        cleaned = self.clean_text(raw_text)
        
        return cleaned
    
if __name__ == "__main__":
    ocr = CardOCR()
    
    # Test with image
    test_image = Image.open("./images/squirtle.webp")
    name = ocr.read_card_name(test_image)
    
    print(f"Detected name: {name}")