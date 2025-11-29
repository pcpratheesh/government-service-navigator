import PyPDF2
import io
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class PDFExtractionTool:
    # handles PDF text extraction
    
    def __init__(self):
        self.name = "pdf_tool"
        self.description = "PDF text extractor"
    
    def extract_text(self, pdf_bytes):
        # main extraction method
        try:
            stream = io.BytesIO(pdf_bytes)
            reader = PyPDF2.PdfReader(stream)
            
            pages = []
            for i, page in enumerate(reader.pages):
                try:
                    text = page.extract_text()
                    if text.strip():
                        pages.append(f"Page {i + 1}:\n{text}")
                except Exception as e:
                    logger.warning(f"Page {i + 1} failed: {e}")
                    continue
            
            if not pages:
                return None
                
            result = "\n\n".join(pages)
            logger.info(f"Extracted {len(result)} chars")
            return result
            
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            return None
    
    def extract_from_file(self, path):
        # read file and extract
        try:
            with open(path, 'rb') as f:
                return self.extract_text(f.read())
        except Exception as e:
            logger.error(f"File read failed {path}: {e}")
            return None