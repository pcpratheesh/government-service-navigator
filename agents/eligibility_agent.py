import logging
import json
from typing import Dict, Any
import google.generativeai as genai
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
from data.schemas import EligibilityResponse, UserProfile, ServiceType
from tools.gov_api_tool import GovernmentAPITool

logger = logging.getLogger(__name__)

class EligibilityAgent(LlmAgent):
    # Handles eligibility checks for gov services
    
    def __init__(self, api_key):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.llm = genai.GenerativeModel('gemini-2.0-flash')  # using gemini for now
        self.gov_api = GovernmentAPITool()
        self.memory_bank = MemoryBank()
        self.sessions = InMemorySessionService()
        
        super().__init__("EligibilityAgent", "Determines eligibility for government services")
    
    def check_eligibility(self, user_profile: UserProfile, service_type: ServiceType):
        # Main eligibility check - returns whether user qualifies
        try:
            rules = self.gov_api.get_service_rules(service_type.value)
            prompt = self._build_prompt(user_profile, service_type, rules)
            
            response = self.llm.generate_content(prompt)
            result = self._parse_response(response.text)
            
            # cache the result
            self.memory_bank.store(f"eligibility_{service_type.value}", {
                "user_profile": user_profile.dict(),
                "result": result,
                "timestamp": self._get_timestamp()
            })
            
            logger.info(f"Checked eligibility for {service_type.value}: {result['eligible']}")
            return EligibilityResponse(**result)
            
        except Exception as e:
            logger.error(f"Eligibility check failed: {e}")
            # fallback response
            return EligibilityResponse(
                eligible=False,
                reason=f"Unable to determine eligibility: {str(e)}",
                required_actions=["Contact the government office for help"],
                confidence=0.0
            )
    
    def _build_prompt(self, user_profile, service_type, rules):
        # TODO: maybe make this more flexible later
        user_data = json.dumps(user_profile.dict(), indent=2)
        rules_data = json.dumps(rules, indent=2) if rules else "No rules found"
        
        return f"""
Analyze this user for {service_type.value} eligibility:

User Info:
{user_data}

Rules:
{rules_data}

Return JSON with:
- eligible: true/false (boolean!)
- reason: why eligible or not
- required_actions: list of next steps
- confidence: 0.0 to 1.0

Example:
{{
    "eligible": true,
    "reason": "meets income requirements",
    "required_actions": ["submit application", "provide documents"],
    "confidence": 0.9
}}
"""
    
    def _parse_response(self, text):
        # extract json from llm response - sometimes it adds extra text
        start = text.find('{')
        end = text.rfind('}') + 1
        
        if start == -1 or end == 0:
            raise ValueError("No JSON in response")
        
        data = json.loads(text[start:end])
        
        # fix common issues
        if "eligible" not in data:
            data["eligible"] = False
        elif not isinstance(data["eligible"], bool):
            # sometimes AI returns "true" as string
            val = str(data["eligible"]).lower()
            data["eligible"] = val in ['true', 'yes', '1', 'eligible']
        
        if "reason" not in data:
            data["reason"] = "Could not determine eligibility"
        
        if "required_actions" not in data or not isinstance(data["required_actions"], list):
            data["required_actions"] = ["Contact government office"]
        
        # confidence score validation
        if "confidence" not in data or not isinstance(data["confidence"], (int, float)):
            data["confidence"] = 0.5
        else:
            data["confidence"] = max(0.0, min(1.0, float(data["confidence"])))
        
        return data
    
    def _get_timestamp(self):
        from datetime import datetime
        return datetime.now().isoformat()