import logging
from typing import Dict, Any, Optional
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
import google.generativeai as genai
from tools.pdf_tool import PDFExtractionTool

logger = logging.getLogger(__name__)

class DocumentExtractionAgent(LlmAgent):
    """Agent that extracts and processes information from PDF documents."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.pdf_tool = PDFExtractionTool()
        self.memory = MemoryBank()
        self.session_service = InMemorySessionService()
        
        super().__init__("DocumentExtractionAgent", "Extracts and processes information from PDF documents")
        self.memory_bank = self.memory
        self.session_service = InMemorySessionService()
    
    def extract_document_info(self, pdf_content: bytes, document_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract structured information from a PDF document.
        
        Args:
            pdf_content: PDF file content as bytes
            document_type: Type of document (optional, helps with extraction)
            
        Returns:
            Extracted document information
        """
        try:
            # Extract raw text from PDF
            raw_text = self.pdf_tool.extract_text(pdf_content)
            
            if not raw_text:
                return {
                    "success": False,
                    "error": "Failed to extract text from PDF",
                    "extracted_text": "",
                    "structured_data": {}
                }
            
            # Use Gemini to structure the extracted information
            structured_data = self._structure_document_data(raw_text, document_type)
            
            # Store in memory for future reference
            extraction_id = f"extraction_{self._get_timestamp()}"
            self.memory_bank.store(extraction_id, {
                "raw_text": raw_text[:1000],  # Store first 1000 chars
                "structured_data": structured_data,
                "document_type": document_type,
                "timestamp": self._get_timestamp()
            })
            
            result = {
                "success": True,
                "extraction_id": extraction_id,
                "extracted_text": raw_text,
                "structured_data": structured_data,
                "document_type": document_type or "unknown"
            }
            
            logger.info(f"Document extraction completed: {len(raw_text)} characters extracted")
            return result
            
        except Exception as e:
            logger.error(f"Document extraction failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "extracted_text": "",
                "structured_data": {}
            }
    
    def extract_form_fields(self, pdf_content: bytes) -> Dict[str, Any]:
        """
        Extract form fields and their values from a PDF document.
        
        Args:
            pdf_content: PDF file content as bytes
            
        Returns:
            Extracted form fields and values
        """
        try:
            # Extract raw text
            raw_text = self.pdf_tool.extract_text(pdf_content)
            
            if not raw_text:
                return {"success": False, "error": "Failed to extract text from PDF"}
            
            # Use Gemini to identify form fields
            prompt = f"""
Analyze the following document text and extract form fields and their values.

DOCUMENT TEXT:
{raw_text}

INSTRUCTIONS:
1. Identify all form fields (labels and their corresponding values)
2. Extract personal information (names, addresses, dates, etc.)
3. Identify any government form numbers or types
4. Note any signatures or certification sections
5. Flag any missing or incomplete fields

Return the results in JSON format:
{{
    "form_type": "identified form type or 'unknown'",
    "form_number": "form number if found",
    "fields": {{
        "field_name": "field_value",
        "another_field": "another_value"
    }},
    "personal_info": {{
        "name": "extracted name",
        "address": "extracted address",
        "phone": "extracted phone",
        "email": "extracted email"
    }},
    "missing_fields": ["list of fields that appear empty"],
    "signatures": ["list of signature sections found"],
    "confidence": 0.0-1.0
}}
"""
            
            response = self.model.generate_content(prompt)
            form_data = self._parse_json_response(response.text)
            
            logger.info(f"Form field extraction completed: {len(form_data.get('fields', {}))} fields found")
            return {"success": True, "form_data": form_data}
            
        except Exception as e:
            logger.error(f"Form field extraction failed: {e}")
            return {"success": False, "error": str(e)}
    
    def validate_document_completeness(self, pdf_content: bytes, required_fields: list) -> Dict[str, Any]:
        """
        Validate if a document contains all required information.
        
        Args:
            pdf_content: PDF file content as bytes
            required_fields: List of required field names
            
        Returns:
            Validation results
        """
        try:
            # Extract form fields
            extraction_result = self.extract_form_fields(pdf_content)
            
            if not extraction_result["success"]:
                return extraction_result
            
            form_data = extraction_result["form_data"]
            found_fields = form_data.get("fields", {})
            
            # Check for required fields
            missing_required = []
            found_required = []
            
            for required_field in required_fields:
                field_found = any(
                    required_field.lower() in field_name.lower() 
                    for field_name in found_fields.keys()
                )
                
                if field_found:
                    found_required.append(required_field)
                else:
                    missing_required.append(required_field)
            
            completeness_score = len(found_required) / len(required_fields) if required_fields else 1.0
            
            validation_result = {
                "success": True,
                "complete": len(missing_required) == 0,
                "completeness_score": completeness_score,
                "found_required": found_required,
                "missing_required": missing_required,
                "total_fields_found": len(found_fields),
                "form_type": form_data.get("form_type", "unknown")
            }
            
            logger.info(f"Document validation completed: {completeness_score:.2f} completeness")
            return validation_result
            
        except Exception as e:
            logger.error(f"Document validation failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _structure_document_data(self, raw_text: str, document_type: Optional[str]) -> Dict[str, Any]:
        """Structure raw text into organized data using Gemini."""
        try:
            document_context = f" (Document type: {document_type})" if document_type else ""
            
            prompt = f"""
Analyze and structure the following document text{document_context}.

DOCUMENT TEXT:
{raw_text}

INSTRUCTIONS:
1. Identify the document type and purpose
2. Extract key information and organize it logically
3. Identify any dates, names, addresses, and important numbers
4. Note any government-related information (form numbers, agency names, etc.)
5. Summarize the main content and purpose

Return structured data in JSON format:
{{
    "document_type": "identified type",
    "summary": "brief summary of document content",
    "key_information": {{
        "dates": ["list of dates found"],
        "names": ["list of names found"],
        "addresses": ["list of addresses found"],
        "phone_numbers": ["list of phone numbers"],
        "government_info": ["form numbers, agency names, etc."]
    }},
    "main_content": "main body content summary",
    "action_items": ["any action items or requirements mentioned"],
    "confidence": 0.0-1.0
}}
"""
            
            response = self.model.generate_content(prompt)
            structured_data = self._parse_json_response(response.text)
            
            return structured_data
            
        except Exception as e:
            logger.error(f"Failed to structure document data: {e}")
            return {"error": str(e), "confidence": 0.0}
    
    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON response from Gemini."""
        try:
            import json
            
            # Extract JSON from response
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                raise ValueError("No JSON found in response")
            
            json_str = response_text[json_start:json_end]
            return json.loads(json_str)
            
        except Exception as e:
            logger.error(f"Failed to parse JSON response: {e}")
            return {"error": "Failed to parse response", "raw_response": response_text[:500]}
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()