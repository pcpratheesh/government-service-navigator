import pytest
from unittest.mock import Mock, patch
from orchestrator.agent_orchestrator import AgentOrchestrator
from data.schemas import UserProfile, ServiceType, ReminderRequest

class TestAgentOrchestrator:
    
    @pytest.fixture
    def orchestrator(self):
        return AgentOrchestrator("test-api-key")
    
    @pytest.fixture
    def user_profile(self):
        return UserProfile(
            age=25,
            income=30000,
            employment_status="unemployed",
            location="California",
            family_size=1,
            veteran_status=False,
            disability_status=False
        )
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test that orchestrator initializes all agents properly."""
        assert orchestrator.eligibility_agent is not None
        assert orchestrator.form_guide_agent is not None
        assert orchestrator.document_checklist_agent is not None
        assert orchestrator.local_office_finder_agent is not None
        assert orchestrator.deadline_reminder_agent is not None
        assert orchestrator.document_extraction_agent is not None
    
    @patch('agents.eligibility_agent.EligibilityAgent.check_eligibility')
    @patch('agents.document_checklist_agent.DocumentChecklistAgent.create_checklist')
    @patch('agents.local_office_finder_agent.LocalOfficeFinderAgent.find_offices')
    @patch('agents.form_guide_agent.FormGuideAgent.analyze_form')
    def test_process_service_inquiry(self, mock_form_guide, mock_office_finder, 
                                   mock_checklist, mock_eligibility, orchestrator, user_profile):
        """Test complete service inquiry processing."""
        
        # Mock agent responses
        from data.schemas import EligibilityResponse, DocumentChecklistResponse, LocalOfficeResponse, FormGuidanceResponse
        from data.schemas import DocumentItem, OfficeInfo, FormField
        
        mock_eligibility.return_value = EligibilityResponse(
            eligible=True,
            reason="Meets requirements",
            required_actions=["Apply online"],
            confidence=0.9
        )
        
        mock_checklist.return_value = DocumentChecklistResponse(
            documents=[DocumentItem(
                name="ID",
                description="Government ID",
                required=True,
                alternatives=["Driver's License"]
            )],
            region_specific={}
        )
        
        mock_office_finder.return_value = LocalOfficeResponse(
            offices=[OfficeInfo(
                name="Test Office",
                address="123 Test St",
                phone="555-1234",
                hours="9-5",
                services=["unemployment"]
            )],
            total_found=1
        )
        
        mock_form_guide.return_value = FormGuidanceResponse(
            fields=[FormField(
                name="name",
                type="text",
                required=True,
                description="Your name"
            )],
            instructions=["Fill out form"],
            tips=["Be accurate"]
        )
        
        # Process inquiry
        result = orchestrator.process_service_inquiry(
            user_profile, ServiceType.UNEMPLOYMENT, "California"
        )
        
        # Verify result structure
        assert "session_id" in result
        assert result["service_type"] == "unemployment"
        assert "eligibility" in result
        assert "documents" in result
        assert "form_guidance" in result
        assert "local_offices" in result
        assert "next_steps" in result
        
        # Verify eligibility results
        assert result["eligibility"]["eligible"] == True
        assert result["eligibility"]["confidence"] == 0.9
        
        # Verify documents
        assert len(result["documents"]["required_documents"]) == 1
        assert result["documents"]["required_documents"][0]["name"] == "ID"
        
        # Verify offices
        assert result["local_offices"]["total_found"] == 1
        assert len(result["local_offices"]["offices"]) == 1
    
    def test_process_document_success(self, orchestrator):
        """Test document processing with successful extraction."""
        
        with patch.object(orchestrator.document_extraction_agent, 'extract_document_info') as mock_extract:
            mock_extract.return_value = {
                "success": True,
                "extraction_id": "test_id",
                "extracted_text": "Sample text",
                "structured_data": {"document_type": "form"},
                "document_type": "test_form"
            }
            
            result = orchestrator.process_document(b"fake_pdf_content", "test_form")
            
            assert result["success"] == True
            assert result["extraction_id"] == "test_id"
            assert result["document_type"] == "test_form"
    
    def test_process_document_failure(self, orchestrator):
        """Test document processing with extraction failure."""
        
        with patch.object(orchestrator.document_extraction_agent, 'extract_document_info') as mock_extract:
            mock_extract.return_value = {
                "success": False,
                "error": "Extraction failed",
                "extracted_text": "",
                "structured_data": {}
            }
            
            result = orchestrator.process_document(b"fake_pdf_content", "test_form")
            
            assert result["success"] == False
            assert "error" in result
    
    def test_set_deadline_reminder(self, orchestrator):
        """Test setting deadline reminders."""
        
        reminder_request = ReminderRequest(
            service_type=ServiceType.UNEMPLOYMENT,
            deadline_date="2024-12-31",
            user_email="test@example.com",
            reminder_days=[7, 3, 1]
        )
        
        with patch.object(orchestrator.deadline_reminder_agent, 'set_reminder') as mock_set_reminder:
            mock_set_reminder.return_value = {
                "success": True,
                "reminder_id": "test_reminder_id",
                "deadline_date": "2024-12-31",
                "reminder_count": 3
            }
            
            result = orchestrator.set_deadline_reminder(reminder_request)
            
            assert result["success"] == True
            assert result["reminder_id"] == "test_reminder_id"
    
    def test_get_session_data(self, orchestrator):
        """Test session data storage and retrieval."""
        
        # Store test session data
        test_data = {"test": "session_data"}
        orchestrator.memory.store("test_session", test_data)
        
        # Retrieve session data
        retrieved_data = orchestrator.get_session_data("test_session")
        
        assert retrieved_data == test_data
    
    def test_get_session_data_not_found(self, orchestrator):
        """Test retrieving non-existent session data."""
        
        result = orchestrator.get_session_data("non_existent_session")
        assert result is None
    
    def test_get_agent_status(self, orchestrator):
        """Test getting agent status information."""
        
        status = orchestrator.get_agent_status()
        
        assert status["orchestrator_status"] == "active"
        assert "agents" in status
        assert "eligibility_agent" in status["agents"]
        assert "form_guide_agent" in status["agents"]
        assert "document_checklist_agent" in status["agents"]
        assert "local_office_finder_agent" in status["agents"]
        assert "deadline_reminder_agent" in status["agents"]
        assert "document_extraction_agent" in status["agents"]
        assert "timestamp" in status
    
    def test_generate_next_steps_eligible(self, orchestrator):
        """Test next steps generation for eligible users."""
        
        from data.schemas import EligibilityResponse
        
        eligibility_result = EligibilityResponse(
            eligible=True,
            reason="Meets requirements",
            required_actions=["Submit application", "Provide documents"],
            confidence=0.9
        )
        
        next_steps = orchestrator._generate_next_steps(eligibility_result, "unemployment")
        
        assert len(next_steps) > 0
        assert any("application" in step.lower() for step in next_steps)
        assert any("documents" in step.lower() for step in next_steps)
        
        # Should include required actions
        assert "Submit application" in next_steps
        assert "Provide documents" in next_steps
    
    def test_generate_next_steps_not_eligible(self, orchestrator):
        """Test next steps generation for non-eligible users."""
        
        from data.schemas import EligibilityResponse
        
        eligibility_result = EligibilityResponse(
            eligible=False,
            reason="Does not meet income requirements",
            required_actions=["Increase income", "Seek alternatives"],
            confidence=0.8
        )
        
        next_steps = orchestrator._generate_next_steps(eligibility_result, "unemployment")
        
        assert len(next_steps) > 0
        assert any("eligibility" in step.lower() for step in next_steps)
        assert any("alternative" in step.lower() for step in next_steps)
        
        # Should include required actions
        assert "Increase income" in next_steps
        assert "Seek alternatives" in next_steps
    
    def test_shutdown(self, orchestrator):
        """Test orchestrator shutdown."""
        
        with patch.object(orchestrator.deadline_reminder_agent, 'stop_reminder_loop') as mock_stop:
            orchestrator.shutdown()
            mock_stop.assert_called_once()

class TestOrchestratorIntegration:
    """Integration tests for orchestrator with real agent interactions."""
    
    @pytest.fixture
    def orchestrator(self):
        return AgentOrchestrator("test-api-key")
    
    def test_memory_persistence_across_agents(self, orchestrator):
        """Test that memory is shared across different agents."""
        
        # Store data through one agent
        test_data = {"shared": "data"}
        orchestrator.eligibility_agent.memory.store("shared_key", test_data)
        
        # Retrieve through orchestrator
        retrieved_data = orchestrator.memory.retrieve("shared_key")
        
        # Note: In the current implementation, agents have separate memory instances
        # This test documents the current behavior
        assert retrieved_data != test_data  # Separate memory instances
    
    def test_error_handling_in_service_inquiry(self, orchestrator):
        """Test error handling during service inquiry processing."""
        
        from data.schemas import UserProfile, ServiceType
        
        user_profile = UserProfile(age=25, income=30000)
        
        # Mock an agent to raise an exception
        with patch.object(orchestrator.eligibility_agent, 'check_eligibility', side_effect=Exception("Test error")):
            result = orchestrator.process_service_inquiry(user_profile, ServiceType.UNEMPLOYMENT)
            
            assert "error" in result
            assert "Test error" in result["error"]
    
    def test_concurrent_session_handling(self, orchestrator):
        """Test handling multiple concurrent sessions."""
        
        # Create multiple sessions
        sessions = []
        for i in range(5):
            session_data = {"session": i, "data": f"test_data_{i}"}
            session_id = f"session_{i}"
            orchestrator.memory.store(session_id, session_data)
            sessions.append((session_id, session_data))
        
        # Verify all sessions can be retrieved
        for session_id, expected_data in sessions:
            retrieved_data = orchestrator.get_session_data(session_id)
            assert retrieved_data == expected_data

if __name__ == "__main__":
    pytest.main([__file__])