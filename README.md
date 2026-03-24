# TCG Card OCR (OpenCV + Tesseract)

A computer vision project that detects trading cards in real-time and extracts text using OCR.

## Overview
This project uses OpenCV for image processing and Tesseract OCR for text recognition to identify and extract information from trading cards.

Pipeline:
1. Capture webcam frames
2. Detect card contours
3. Apply preprocessing
4. Extract text via OCR

## Key Features
- Real-time webcam input
- Contour-based card detection
- Image preprocessing (thresholding, noise reduction)
- OCR text extraction

## Tech Stack
- Python
- OpenCV
- Tesseract OCR

## Limitations
- OCR accuracy varies with lighting and angles
- Struggles with complex layouts
- Sensitive to noise and blur

## Future Improvements
- ML-based detection
- Improved preprocessing

## Getting Started
```bash
git clone https://github.com/RayLaciste/tcg-ocr.git
cd tcg-ocr
pip install opencv-python pytesseract
python main.py
```
