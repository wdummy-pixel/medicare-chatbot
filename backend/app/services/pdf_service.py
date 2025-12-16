"""
PDF Processing Service
Extract text from PDF files for medical report analysis
"""
import io
import logging
from typing import Optional
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class PDFService:
    """Service for PDF text extraction"""
    
    MAX_PAGES = 20
    MAX_CHARS = 10000
    
    @staticmethod
    async def extract_text_from_pdf(file_bytes: bytes) -> Optional[str]:
        """
        Extract text from PDF file bytes
        
        Args:
            file_bytes: PDF file content as bytes
        
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            stream = io.BytesIO(file_bytes)
            reader = PdfReader(stream)
            
            pages_text = []
            page_count = min(len(reader.pages), PDFService.MAX_PAGES)
            
            for i in range(page_count):
                try:
                    page = reader.pages[i]
                    page_text = page.extract_text() or ""
                    pages_text.append(page_text)
                except Exception as e:
                    logger.warning(f"Failed to extract text from page {i}: {e}")
            
            extracted = "\n\n".join(pages_text).strip()
            
            if not extracted:
                return "[PDF parsing succeeded but returned no text]"
            
            # Truncate to safe length
            if len(extracted) > PDFService.MAX_CHARS:
                extracted_text = extracted[:PDFService.MAX_CHARS].rstrip() + "\n\n[PDF_EXTRACT_TRUNCATED]"
            else:
                extracted_text = extracted
            
            logger.info(f"✓ Extracted ~{len(extracted_text)} chars from PDF")
            return extracted_text
        
        except Exception as e:
            logger.error(f"Failed to process PDF: {e}")
            return "[Error extracting PDF text]"
