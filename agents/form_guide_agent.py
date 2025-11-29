import logging
import json
from typing import Dict, Any, Optional
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
import google.generativeai as genai
from data.schemas import FormGuidanceResponse, FormField
from data.mock_data import FORM_TEMPLATES

logger = logging.getLogger(__name__)

class FormGuideAgent(LlmAgent):
    # helps users fill out government forms
    
    def __init__(self, api_key):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.ai = genai.GenerativeModel('gemini-2.0-flash')
        self.memory_bank = MemoryBank()
        self.sessions = InMemorySessionService()
        
        super().__init__("FormGuideAgent", "Form completion helper")
    
    def analyze_form(self, form_text, service_type=None):
        try:
            template = FORM_TEMPLATES.get(service_type) if service_type else None
            prompt = self._build_prompt(form_text, template)
            
            response = self.ai.generate_content(prompt)
            result = self._parse_response(response.text)
            
            # cache the analysis
            self.memory_bank.store(f"form_{service_type or 'unknown'}", {
                "form_text": form_text[:500],
                "guidance": result,
                "timestamp": self._get_timestamp()
            })
            
            logger.info(f"Analyzed form for {service_type}: {len(result['fields'])} fields")
            return FormGuidanceResponse(**result)
            
        except Exception as e:
            logger.error(f"Form analysis failed: {e}")
            # fallback response
            return FormGuidanceResponse(
                fields=[],
                instructions=["Couldn't analyze form - contact support"],
                tips=["Fill required fields", "Double-check info"]
            )
    
    def get_field_help(self, field_name, service_type=None):
        # get help for specific field
        try:
            prompt = f"Help with form field '{field_name}' for {service_type or 'general'} service. What info is needed and where to find it?"
            
            response = self.ai.generate_content(prompt)
            help_text = response.text.strip()
            
            logger.info(f"Helped with field: {field_name}")
            return help_text
            
        except Exception as e:
            logger.error(f"Field help failed: {e}")
            return f"Can't help with '{field_name}' right now - check form instructions"
    
    def _build_prompt(self, form_text, template):
        template_data = f"\nTemplate: {json.dumps(template)}" if template else ""
        
        return f"""
Analyze this government form and extract field info:

{form_text}{template_data}

Return JSON with:
- fields: array of field objects with name, type, required, description
- instructions: step by step guide
- tips: helpful hints

Example:
{{
    "fields": [{{
        "name": "full_name",
        "type": "text",
        "required": true,
        "description": "Your legal name"
    }}],
    "instructions": ["Fill name first", "Add address"],
    "tips": ["Use legal name", "Double check spelling"]
}}
"""
    
    def _parse_response(self, text):
        # extract and validate json response
        start = text.find('{')
        end = text.rfind('}') + 1
        
        if start == -1:
            raise ValueError("No JSON found")
        
        data = json.loads(text[start:end])
        
        # ensure required fields exist
        if "fields" not in data:
            data["fields"] = []
        if "instructions" not in data:
            data["instructions"] = []
        if "tips" not in data:
            data["tips"] = []
        
        # validate field structure
        for field in data["fields"]:
            if not all(k in field for k in ["name", "type", "required", "description"]):
                raise ValueError("Invalid field format")
        
        return data
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()