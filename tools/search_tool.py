import logging
from typing import List, Dict, Any, Optional
from data.mock_data import GOVERNMENT_OFFICES

logger = logging.getLogger(__name__)

class SearchTool:
    """Tool for searching government offices and services."""
    
    def __init__(self):
        self.name = "search_tool"
        self.description = "Searches for government offices and services"
    
    def search_offices(self, location: str, service_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Search for government offices by location and service type.
        
        Args:
            location: Location to search (city, state, zip)
            service_type: Type of service needed (optional)
            
        Returns:
            List of matching offices
        """
        try:
            results = []
            location_lower = location.lower()
            
            for office in GOVERNMENT_OFFICES:
                # Simple location matching - check if location terms appear in address
                address_lower = office["address"].lower()
                location_match = any(term in address_lower for term in location_lower.split() if len(term) > 2)
                if location_match:
                    if service_type=="" or service_type is None or service_type in office["services"]:
                        results.append(office)
            
            logger.info(f"Found {len(results)} offices for location: {location}, service: {service_type}")
            return results
            
        except Exception as e:
            logger.error(f"Office search failed: {e}")
            return []
    
    def search_services(self, query: str) -> List[str]:
        """
        Search for available government services.
        
        Args:
            query: Search query
            
        Returns:
            List of matching service types
        """
        try:
            services = ["unemployment", "healthcare", "housing", "education", "disability", "veterans"]
            query_lower = query.lower()
            
            matching_services = [
                service for service in services 
                if query_lower in service or service in query_lower
            ]
            
            logger.info(f"Found {len(matching_services)} services for query: {query}")
            return matching_services
            
        except Exception as e:
            logger.error(f"Service search failed: {e}")
            return []
    
    def get_office_details(self, office_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific office.
        
        Args:
            office_name: Name of the office
            
        Returns:
            Office details or None if not found
        """
        try:
            for office in GOVERNMENT_OFFICES:
                if office_name.lower() in office["name"].lower():
                    return office
            
            logger.warning(f"Office not found: {office_name}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get office details: {e}")
            return None