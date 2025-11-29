import logging
from typing import Dict, Any, List, Optional
from data.mock_data import SERVICE_RULES, DOCUMENT_REQUIREMENTS

logger = logging.getLogger(__name__)

class GovernmentAPITool:
    """Mock tool for government API interactions."""
    
    def __init__(self):
        self.name = "government_api_tool"
        self.description = "Interfaces with government APIs for service information"
    
    def get_service_rules(self, service_type: str) -> Optional[Dict[str, Any]]:
        """
        Get eligibility rules for a government service.
        
        Args:
            service_type: Type of government service
            
        Returns:
            Service rules or None if not found
        """
        try:
            rules = SERVICE_RULES.get(service_type)
            if rules:
                logger.info(f"Retrieved rules for service: {service_type}")
                return rules
            else:
                logger.warning(f"No rules found for service: {service_type}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to get service rules: {e}")
            return None
    
    def get_document_requirements(self, service_type: str, region: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get document requirements for a service.
        
        Args:
            service_type: Type of government service
            region: Geographic region (optional)
            
        Returns:
            List of required documents
        """
        try:
            requirements = DOCUMENT_REQUIREMENTS.get(service_type, [])
            
            # Add region-specific requirements if applicable
            if region and region.lower() == "california":
                requirements.append({
                    "name": "California State ID",
                    "required": False,
                    "alternatives": ["Driver's License", "Real ID"]
                })
            
            logger.info(f"Retrieved {len(requirements)} document requirements for {service_type}")
            return requirements
            
        except Exception as e:
            logger.error(f"Failed to get document requirements: {e}")
            return []
    
    def validate_application(self, service_type: str, application_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate application data against service requirements.
        
        Args:
            service_type: Type of government service
            application_data: Application form data
            
        Returns:
            Validation results
        """
        try:
            rules = self.get_service_rules(service_type)
            if not rules:
                return {"valid": False, "errors": ["Service type not found"]}
            
            errors = []
            warnings = []
            
            # Basic validation logic
            if "income" in application_data and "income_threshold" in rules:
                if application_data["income"] > rules["income_threshold"]:
                    warnings.append(f"Income may exceed threshold of ${rules['income_threshold']}")
            
            if "age" in application_data and "age_min" in rules:
                if application_data["age"] < rules["age_min"]:
                    errors.append(f"Minimum age requirement not met: {rules['age_min']}")
            
            result = {
                "valid": len(errors) == 0,
                "errors": errors,
                "warnings": warnings,
                "service_type": service_type
            }
            
            logger.info(f"Validation completed for {service_type}: {result['valid']}")
            return result
            
        except Exception as e:
            logger.error(f"Application validation failed: {e}")
            return {"valid": False, "errors": ["Validation system error"]}