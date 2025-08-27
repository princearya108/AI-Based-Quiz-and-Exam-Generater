import os
import logging
from typing import Optional
import pytesseract
from PIL import Image
import PyPDF2
from docx import Document
from pptx import Presentation
import cv2
import numpy as np

logger = logging.getLogger(__name__)

class TextExtractionService:
    """Service for extracting text from various file formats"""
    
    def __init__(self):
        """Initialize the text extraction service"""
        # Set tesseract path if on Windows (adjust path as needed)
        if os.name == 'nt':  # Windows
            pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from various file formats
        
        Args:
            file_path: Path to the file to extract text from
            
        Returns:
            Extracted text as string
        """
        try:
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension == '.docx':
                return self._extract_from_docx(file_path)
            elif file_extension == '.pptx':
                return self._extract_from_pptx(file_path)
            elif file_extension in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff']:
                return self._extract_from_image(file_path)
            elif file_extension == '.txt':
                return self._extract_from_txt(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
                    
        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}")
            # If text extraction fails, try OCR as fallback
            text = self._pdf_to_images_ocr(file_path)
            
        return text.strip()
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
                    
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting from DOCX: {str(e)}")
            raise
    
    def _extract_from_pptx(self, file_path: str) -> str:
        """Extract text from PPTX file"""
        try:
            prs = Presentation(file_path)
            text = ""
            
            for slide_num, slide in enumerate(prs.slides, 1):
                text += f"\n--- Slide {slide_num} ---\n"
                
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
                        
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting from PPTX: {str(e)}")
            raise
    
    def _extract_from_image(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(file_path)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(
                processed_image, 
                config='--psm 3 --oem 3'
            )
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting from image: {str(e)}")
            raise
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
                
        except UnicodeDecodeError:
            # Try different encodings
            encodings = ['latin-1', 'ascii', 'cp1252']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        return file.read().strip()
                except UnicodeDecodeError:
                    continue
            
            raise ValueError("Could not decode text file with any common encoding")
            
        except Exception as e:
            logger.error(f"Error extracting from TXT: {str(e)}")
            raise
    
    def _preprocess_image(self, file_path: str) -> Image.Image:
        """Preprocess image for better OCR results"""
        try:
            # Read image with OpenCV
            img = cv2.imread(file_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply noise reduction
            denoised = cv2.medianBlur(gray, 3)
            
            # Apply thresholding to get better contrast
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert back to PIL Image
            pil_image = Image.fromarray(thresh)
            
            return pil_image
            
        except Exception as e:
            logger.warning(f"Error preprocessing image, using original: {str(e)}")
            return Image.open(file_path)
    
    def _pdf_to_images_ocr(self, file_path: str) -> str:
        """Convert PDF to images and extract text using OCR (fallback method)"""
        try:
            # This is a simplified implementation
            # For production, consider using pdf2image library
            logger.warning("PDF text extraction failed, OCR fallback not fully implemented")
            return ""
            
        except Exception as e:
            logger.error(f"Error in PDF OCR fallback: {str(e)}")
            return ""
    
    def clean_extracted_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        cleaned = " ".join(text.split())
        
        # Remove non-printable characters except newlines and tabs
        cleaned = ''.join(char for char in cleaned if char.isprintable() or char in '\n\t')
        
        # Normalize line breaks
        cleaned = cleaned.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive newlines
        while '\n\n\n' in cleaned:
            cleaned = cleaned.replace('\n\n\n', '\n\n')
        
        return cleaned.strip()
