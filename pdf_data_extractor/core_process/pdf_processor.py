import os
import tempfile
from typing import Dict, List, Optional, Tuple
import PyPDF2
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Handles PDF file processing and text extraction."""
    
    def __init__(self, max_file_size_mb: int = 50):
        self.max_file_size_mb = max_file_size_mb
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024
    
    def validate_pdf_file(self, file_path: str) -> Tuple[bool, str]:
        """Validate PDF file for size and format."""
        try:
            file_size = os.path.getsize(file_path)
            
            if file_size > self.max_file_size_bytes:
                return False, f"File size ({file_size / (1024*1024):.2f}MB) exceeds maximum allowed size ({self.max_file_size_mb}MB)"
            
            # Check if file is a valid PDF
            with open(file_path, 'rb') as file:
                try:
                    PyPDF2.PdfReader(file)
                except Exception as e:
                    return False, f"Invalid PDF file: {str(e)}"
            
            return True, "File is valid"
            
        except Exception as e:
            return False, f"Error validating file: {str(e)}"
    
    def extract_text_from_pdf(self, file_path: str) -> Dict[str, any]:
        """Extract text content from PDF file."""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract metadata
                metadata = {
                    'num_pages': len(pdf_reader.pages),
                    'title': pdf_reader.metadata.get('/Title', ''),
                    'author': pdf_reader.metadata.get('/Author', ''),
                    'subject': pdf_reader.metadata.get('/Subject', ''),
                    'creator': pdf_reader.metadata.get('/Creator', ''),
                    'producer': pdf_reader.metadata.get('/Producer', ''),
                }
                
                # Extract text from each page
                pages_text = []
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    pages_text.append({
                        'page_number': page_num + 1,
                        'text': text,
                        'text_length': len(text)
                    })
                
                # Combine all text
                full_text = '\n\n'.join([page['text'] for page in pages_text])
                
                return {
                    'metadata': metadata,
                    'pages': pages_text,
                    'full_text': full_text,
                    'total_text_length': len(full_text),
                    'file_path': file_path,
                    'file_name': os.path.basename(file_path)
                }
                
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def save_uploaded_file(self, uploaded_file, upload_folder: str) -> str:
        """Save uploaded file to disk."""
        try:
            # Create upload directory if it doesn't exist
            os.makedirs(upload_folder, exist_ok=True)
            
            # Generate unique filename
            file_extension = Path(uploaded_file.name).suffix
            temp_file_path = os.path.join(upload_folder, f"upload_{os.getpid()}_{uploaded_file.name}")
            
            # Save file
            with open(temp_file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            return temp_file_path
            
        except Exception as e:
            logger.error(f"Error saving uploaded file: {str(e)}")
            raise Exception(f"Failed to save uploaded file: {str(e)}")
    
    def cleanup_file(self, file_path: str) -> None:
        """Clean up temporary files."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup file {file_path}: {str(e)}") 