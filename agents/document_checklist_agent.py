import logging
import json
from typing import Dict, Any, Optional
import google.generativeai as genai
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
from data.schemas import DocumentChecklistResponse, DocumentItem
from tools.gov_api_tool import GovernmentAPITool

logger = logging.getLogger(__name__)

class DocumentChecklistAgent(LlmAgent):
    # generates document checklists for different services
    
    def __init__(self, api_key):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.ai_model = genai.GenerativeModel('gemini-2.0-flash')
        self.gov_api = GovernmentAPITool()
        self.memory_bank = MemoryBank()
        self.sessions = InMemorySessionService()
        
        super().__init__("DocumentChecklistAgent", "Creates document checklists")
    
    def create_checklist(self, service_type, user_profile=None, region=None):
        try:
            base_docs = self.gov_api.get_document_requirements(service_type, region)
            prompt = self._build_checklist_prompt(service_type, base_docs, user_profile, region)
            
            response = self.ai_model.generate_content(prompt)
            checklist = self._parse_response(response.text)
            
            # cache it
            cache_key = f"checklist_{service_type}_{region or 'general'}"
            self.memory_bank.store(cache_key, {
                "service_type": service_type,
                "user_profile": user_profile,
                "region": region,
                "checklist": checklist,
                "timestamp": self._get_timestamp()
            })
            
            logger.info(f"Created checklist for {service_type}: {len(checklist['documents'])} docs")
            return DocumentChecklistResponse(**checklist)
            
        except Exception as e:
            logger.error(f"Checklist creation failed: {e}")
            # return basic fallback
            return DocumentChecklistResponse(
                documents=[
                    DocumentItem(
                        name="Government ID",
                        description="Photo ID",
                        required=True,
                        alternatives=["Driver's License", "Passport", "State ID"]
                    )
                ],
                region_specific={}
            )
    
    def validate_documents(self, service_type, submitted_docs):
        # check if user has all required docs
        try:
            checklist = self.create_checklist(service_type)
            missing_required = []
            missing_optional = []
            
            for doc in checklist.documents:
                # check if any submitted doc matches this requirement
                found = False
                for submitted in submitted_docs:
                    if (doc.name.lower() in submitted.lower() or 
                        submitted.lower() in doc.name.lower() or
                        any(alt.lower() in submitted.lower() for alt in doc.alternatives)):
                        found = True
                        break
                
                if not found:
                    if doc.required:
                        missing_required.append(doc.name)
                    else:
                        missing_optional.append(doc.name)
            
            result = {
                "complete": len(missing_required) == 0,
                "missing_required": missing_required,
                "missing_optional": missing_optional,
                "submitted_count": len(submitted_docs),
                "required_count": len([d for d in checklist.documents if d.required])
            }
            
            logger.info(f"Validation for {service_type}: {result['complete']}")
            return result
            
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return {"complete": False, "error": str(e)}
    
    def _build_checklist_prompt(self, service_type, base_reqs, user_profile, region):
        user_data = ""
        if user_profile:
            user_data = f"\nUser info: {json.dumps(user_profile)}"
        
        region_data = f"\nRegion: {region}" if region else ""
        
        return f"""
Create document checklist for {service_type}.

Base requirements: {json.dumps(base_reqs)}{user_data}{region_data}

Return JSON format:
{{
    "documents": [
        {{
            "name": "doc name",
            "description": "what it's for",
            "required": true/false,
            "alternatives": ["alt1", "alt2"]
        }}
    ],
    "region_specific": {{
        "region_name": ["extra req 1", "extra req 2"]
    }}
}}

Make it comprehensive but practical.
"""
    
    def _parse_response(self, text):
        # extract json from AI response
        start = text.find('{')
        end = text.rfind('}') + 1
        
        if start == -1:
            raise ValueError("No JSON found")
        
        data = json.loads(text[start:end])
        
        # basic validation
        if "documents" not in data or not isinstance(data["documents"], list):
            raise ValueError("Invalid documents field")
        
        # check each document has required fields
        for doc in data["documents"]:
            if not all(field in doc for field in ["name", "description", "required", "alternatives"]):
                raise ValueError("Missing document fields")
        
        # add region_specific if missing
        if "region_specific" not in data:
            data["region_specific"] = {}
        
        return data
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()