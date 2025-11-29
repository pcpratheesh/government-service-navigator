import logging
from typing import Dict, Any, List, Optional
from agents.base_agent import LlmAgent, MemoryBank, InMemorySessionService
import google.generativeai as genai
from data.schemas import LocalOfficeResponse, OfficeInfo
from tools.search_tool import SearchTool

logger = logging.getLogger(__name__)

class LocalOfficeFinderAgent(LlmAgent):
    """Agent that finds local government offices using search tools."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
        self.search_tool = SearchTool()
        self.memory_bank = MemoryBank()
        self.session_service = InMemorySessionService()
        
        super().__init__("LocalOfficeFinderAgent", "Finds local government offices and service locations")
    
    def find_offices(self, location: str, service_type: Optional[str] = None, max_results: int = 10) -> LocalOfficeResponse:
        """
        Find local government offices for a specific location and service.
        
        Args:
            location: Location to search (city, state, zip code)
            service_type: Type of service needed (optional)
            max_results: Maximum number of results to return
            
        Returns:
            Structured local office response
        """
        try:
            # Search for offices using the search tool
            office_results = self.search_tool.search_offices(location, service_type)
            
            # Limit results
            office_results = office_results[:max_results]
            
            # Convert to structured format
            offices = []
            for office_data in office_results:
                office_info = OfficeInfo(
                    name=office_data["name"],
                    address=office_data["address"],
                    phone=office_data["phone"],
                    hours=office_data["hours"],
                    services=office_data["services"]
                )
                offices.append(office_info)
            
            # Enhance results with AI-generated insights
            enhanced_offices = self._enhance_office_results(offices, location, service_type)
            
            # Store in memory for future reference
            self.memory_bank.store(f"office_search_{location}_{service_type or 'all'}", {
                "location": location,
                "service_type": service_type,
                "results": [office.dict() for office in enhanced_offices],
                "timestamp": self._get_timestamp()
            })
            
            response = LocalOfficeResponse(
                offices=enhanced_offices,
                total_found=len(enhanced_offices)
            )
            
            logger.info(f"Found {len(enhanced_offices)} offices for location: {location}, service: {service_type}")
            return response
            
        except Exception as e:
            logger.error(f"Office search failed: {e}")
            return LocalOfficeResponse(offices=[], total_found=0)
    
    def get_office_directions(self, office_name: str, from_location: str) -> str:
        """
        Get directions to a specific government office.
        
        Args:
            office_name: Name of the government office
            from_location: Starting location
            
        Returns:
            Directions text
        """
        try:
            office_details = self.search_tool.get_office_details(office_name)
            if not office_details:
                return f"Office '{office_name}' not found."
            
            prompt = f"""
Provide clear, step-by-step directions from {from_location} to {office_details['name']} at {office_details['address']}.

Include:
1. Transportation options (driving, public transit, walking)
2. Estimated travel time
3. Parking information if driving
4. Nearby landmarks
5. Best times to visit based on office hours: {office_details['hours']}

Keep directions practical and easy to follow.
"""
            
            response = self.model.generate_content(prompt)
            directions = response.text.strip()
            
            logger.info(f"Directions provided for {office_name}")
            return directions
            
        except Exception as e:
            logger.error(f"Failed to get directions: {e}")
            return f"Unable to provide directions to {office_name}. Please use a mapping service."
    
    def check_office_availability(self, office_name: str, service_type: str) -> Dict[str, Any]:
        """
        Check if an office provides a specific service.
        
        Args:
            office_name: Name of the government office
            service_type: Type of service needed
            
        Returns:
            Availability information
        """
        try:
            office_details = self.search_tool.get_office_details(office_name)
            if not office_details:
                return {"available": False, "reason": "Office not found"}
            
            service_available = service_type in office_details.get("services", [])
            
            result = {
                "available": service_available,
                "office_name": office_details["name"],
                "services": office_details["services"],
                "hours": office_details["hours"],
                "phone": office_details["phone"]
            }
            
            if not service_available:
                result["reason"] = f"Office does not provide {service_type} services"
                # Suggest alternative offices
                alternative_offices = self.search_tool.search_offices("", service_type)
                result["alternatives"] = [office["name"] for office in alternative_offices[:3]]
            
            logger.info(f"Availability check for {office_name}, {service_type}: {service_available}")
            return result
            
        except Exception as e:
            logger.error(f"Availability check failed: {e}")
            return {"available": False, "reason": f"Error checking availability: {str(e)}"}
    
    def _enhance_office_results(self, offices: List[OfficeInfo], location: str, service_type: Optional[str]) -> List[OfficeInfo]:
        """
        Enhance office results with AI-generated insights.
        
        Args:
            offices: List of office information
            location: Search location
            service_type: Service type searched for
            
        Returns:
            Enhanced office list
        """
        try:
            if not offices:
                return offices
            
            # For now, return offices as-is
            # In a production system, this could add wait times, ratings, etc.
            return offices
            
        except Exception as e:
            logger.error(f"Failed to enhance office results: {e}")
            return offices
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()