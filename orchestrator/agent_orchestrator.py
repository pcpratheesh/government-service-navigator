import logging
import asyncio
from typing import Dict, Any, Optional, List
from agents.base_agent import MemoryBank, InMemorySessionService
from agents.eligibility_agent import EligibilityAgent
from agents.form_guide_agent import FormGuideAgent
from agents.document_checklist_agent import DocumentChecklistAgent
from agents.local_office_finder_agent import LocalOfficeFinderAgent
from agents.deadline_reminder_agent import DeadlineReminderAgent
from agents.document_extraction_agent import DocumentExtractionAgent
from data.schemas import UserProfile, ServiceType, ReminderRequest

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Orchestrates multiple agents to provide comprehensive government service assistance."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Initialize all agents
        self.eligibility_agent = EligibilityAgent(api_key)
        self.form_guide_agent = FormGuideAgent(api_key)
        self.document_checklist_agent = DocumentChecklistAgent(api_key)
        self.local_office_finder_agent = LocalOfficeFinderAgent(api_key)
        self.deadline_reminder_agent = DeadlineReminderAgent(api_key)
        self.document_extraction_agent = DocumentExtractionAgent(api_key)
        
        # Shared memory and session management
        self.memory = MemoryBank()
        self.session_service = InMemorySessionService()
        
        # Start the deadline reminder loop
        self._start_reminder_loop()
        
        logger.info("Agent orchestrator initialized with all agents")
    
    def process_service_inquiry(self, user_profile: UserProfile, service_type: ServiceType, location: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a complete service inquiry through multiple agents.
        
        Args:
            user_profile: User's demographic and financial information
            service_type: Type of government service
            location: User's location (optional)
            
        Returns:
            Comprehensive service information
        """
        try:
            session_id = f"inquiry_{service_type.value}_{self._get_timestamp()}"
            
            # Step 1: Check eligibility
            logger.info(f"Step 1: Checking eligibility for {service_type.value}")
            eligibility_result = self.eligibility_agent.check_eligibility(user_profile, service_type)
            
            # Step 2: Get document checklist
            logger.info(f"Step 2: Creating document checklist")
            document_checklist = self.document_checklist_agent.create_checklist(
                service_type.value, 
                user_profile.dict(), 
                location
            )
            
            # Step 3: Find local offices (if location provided)
            local_offices = None
            if location:
                logger.info(f"Step 3: Finding local offices")
                local_offices = self.local_office_finder_agent.find_offices(location, service_type.value)
            
            # Step 4: Get form guidance (using mock form for the service type)
            logger.info(f"Step 4: Generating form guidance")
            form_guidance = self.form_guide_agent.analyze_form(
                f"Mock {service_type.value} application form", 
                service_type.value
            )
            
            # Compile comprehensive response
            response = {
                "session_id": session_id,
                "service_type": service_type.value,
                "eligibility": {
                    "eligible": eligibility_result.eligible,
                    "reason": eligibility_result.reason,
                    "required_actions": eligibility_result.required_actions,
                    "confidence": eligibility_result.confidence
                },
                "documents": {
                    "required_documents": [doc.dict() for doc in document_checklist.documents],
                    "region_specific": document_checklist.region_specific
                },
                "form_guidance": {
                    "fields": [field.dict() for field in form_guidance.fields],
                    "instructions": form_guidance.instructions,
                    "tips": form_guidance.tips
                },
                "local_offices": {
                    "offices": [office.dict() for office in local_offices.offices] if local_offices else [],
                    "total_found": local_offices.total_found if local_offices else 0
                },
                "next_steps": self._generate_next_steps(eligibility_result, service_type.value),
                "timestamp": self._get_timestamp()
            }
            
            # Store session data
            self.memory.store(session_id, response)
            
            logger.info(f"Service inquiry processed successfully: {session_id}")
            return response
            
        except Exception as e:
            logger.error(f"Service inquiry processing failed: {e}")
            return {
                "error": str(e),
                "service_type": service_type.value,
                "timestamp": self._get_timestamp()
            }
    
    def process_document(self, pdf_content: bytes, document_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a PDF document through the document extraction agent.
        
        Args:
            pdf_content: PDF file content as bytes
            document_type: Type of document (optional)
            
        Returns:
            Document processing results
        """
        try:
            logger.info(f"Processing document: {document_type or 'unknown type'}")
            
            # Extract document information
            extraction_result = self.document_extraction_agent.extract_document_info(
                pdf_content, document_type
            )
            
            if extraction_result["success"]:
                # If it's a form, also get form guidance
                if "form" in extraction_result.get("structured_data", {}).get("document_type", "").lower():
                    form_guidance = self.form_guide_agent.analyze_form(
                        extraction_result["extracted_text"][:2000]  # First 2000 chars
                    )
                    extraction_result["form_guidance"] = {
                        "fields": [field.dict() for field in form_guidance.fields],
                        "instructions": form_guidance.instructions,
                        "tips": form_guidance.tips
                    }
            
            logger.info(f"Document processing completed: {extraction_result['success']}")
            return extraction_result
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return {"success": False, "error": str(e)}
    
    def set_deadline_reminder(self, reminder_request: ReminderRequest) -> Dict[str, Any]:
        """
        Set a deadline reminder through the deadline reminder agent.
        
        Args:
            reminder_request: Reminder configuration
            
        Returns:
            Reminder setup results
        """
        try:
            logger.info(f"Setting deadline reminder for {reminder_request.service_type.value}")
            return self.deadline_reminder_agent.set_reminder(reminder_request)
            
        except Exception as e:
            logger.error(f"Failed to set deadline reminder: {e}")
            return {"success": False, "error": str(e)}
    
    def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data from memory.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data or None if not found
        """
        try:
            return self.memory.retrieve(session_id)
        except Exception as e:
            logger.error(f"Failed to retrieve session data: {e}")
            return None
    
    def get_agent_status(self) -> Dict[str, Any]:
        """
        Get status information for all agents.
        
        Returns:
            Agent status information
        """
        try:
            return {
                "orchestrator_status": "active",
                "agents": {
                    "eligibility_agent": {"status": "active", "name": self.eligibility_agent.name},
                    "form_guide_agent": {"status": "active", "name": self.form_guide_agent.name},
                    "document_checklist_agent": {"status": "active", "name": self.document_checklist_agent.name},
                    "local_office_finder_agent": {"status": "active", "name": self.local_office_finder_agent.name},
                    "deadline_reminder_agent": {
                        "status": "active" if self.deadline_reminder_agent.is_running else "inactive",
                        "name": self.deadline_reminder_agent.name,
                        "active_reminders": len(self.deadline_reminder_agent.active_reminders)
                    },
                    "document_extraction_agent": {"status": "active", "name": self.document_extraction_agent.name}
                },
                "memory_entries": len(self.memory._storage) if hasattr(self.memory, '_storage') else 0,
                "timestamp": self._get_timestamp()
            }
            
        except Exception as e:
            logger.error(f"Failed to get agent status: {e}")
            return {"error": str(e)}
    
    def _generate_next_steps(self, eligibility_result, service_type: str) -> List[str]:
        """Generate next steps based on eligibility results."""
        next_steps = []
        
        if eligibility_result.eligible:
            next_steps.extend([
                f"Gather required documents for {service_type} application",
                "Complete the application form with accurate information",
                "Submit application to the appropriate government office",
                "Set up deadline reminders for important dates"
            ])
        else:
            next_steps.extend([
                "Review eligibility requirements and address any gaps",
                "Contact local government office for personalized assistance",
                "Consider alternative services or programs that may be available"
            ])
        
        # Add specific required actions from eligibility check
        next_steps.extend(eligibility_result.required_actions)
        
        return next_steps
    
    def _start_reminder_loop(self):
        """Start the deadline reminder loop in the background."""
        try:
            # Start the reminder loop as a background task
            asyncio.create_task(self.deadline_reminder_agent.start_reminder_loop())
            logger.info("Deadline reminder loop started")
        except Exception as e:
            logger.error(f"Failed to start reminder loop: {e}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def shutdown(self):
        """Shutdown the orchestrator and all agents."""
        try:
            self.deadline_reminder_agent.stop_reminder_loop()
            logger.info("Agent orchestrator shutdown completed")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")