import pytest
import asyncio
from unittest.mock import Mock, patch
from agents.eligibility_agent import EligibilityAgent
from agents.form_guide_agent import FormGuideAgent
from agents.document_checklist_agent import DocumentChecklistAgent
from agents.local_office_finder_agent import LocalOfficeFinderAgent
from agents.deadline_reminder_agent import DeadlineReminderAgent
from agents.document_extraction_agent import DocumentExtractionAgent
from data.schemas import UserProfile, ServiceType, ReminderRequest

class TestEligibilityAgent:
    
    @pytest.fixture
    def agent(self):
        return EligibilityAgent("test-api-key")
    
    @pytest.fixture
    def user_profile(self):
        return UserProfile(
            age=30,
            income=35000,
            employment_status="unemployed",
            location="California",
            family_size=2,
            veteran_status=False,
            disability_status=False
        )
    
    def test_eligibility_agent_initialization(self, agent):
        assert agent.name == "EligibilityAgent"
        assert agent.description == "Determines eligibility for government services"
    
    @patch('google.generativeai.GenerativeModel')
    def test_check_eligibility_eligible(self, mock_model, agent, user_profile):
        # Mock Gemini response
        mock_response = Mock()
        mock_response.text = '''
        {
            "eligible": true,
            "reason": "Meets income and employment requirements",
            "required_actions": ["Apply online", "Gather documents"],
            "confidence": 0.85
        }
        '''
        mock_model.return_value.generate_content.return_value = mock_response
        
        result = agent.check_eligibility(user_profile, ServiceType.UNEMPLOYMENT)
        
        assert result.eligible == True
        assert result.confidence == 0.85
        assert len(result.required_actions) == 2
    
    @patch('google.generativeai.GenerativeModel')
    def test_check_eligibility_not_eligible(self, mock_model, agent, user_profile):
        # Mock Gemini response for not eligible
        mock_response = Mock()
        mock_response.text = '''
        {
            "eligible": false,
            "reason": "Income exceeds threshold",
            "required_actions": ["Seek alternative programs"],
            "confidence": 0.90
        }
        '''
        mock_model.return_value.generate_content.return_value = mock_response
        
        result = agent.check_eligibility(user_profile, ServiceType.HEALTHCARE)
        
        assert result.eligible == False
        assert result.confidence == 0.90
        assert "alternative programs" in result.required_actions[0]

class TestFormGuideAgent:
    
    @pytest.fixture
    def agent(self):
        return FormGuideAgent("test-api-key")
    
    def test_form_guide_agent_initialization(self, agent):
        assert agent.name == "FormGuideAgent"
        assert agent.description == "Provides step-by-step form completion guidance"
    
    @patch('google.generativeai.GenerativeModel')
    def test_analyze_form(self, mock_model, agent):
        mock_response = Mock()
        mock_response.text = '''
        {
            "fields": [
                {
                    "name": "full_name",
                    "type": "text",
                    "required": true,
                    "description": "Your full legal name"
                }
            ],
            "instructions": ["Fill out personal information first"],
            "tips": ["Use your legal name as it appears on ID"]
        }
        '''
        mock_model.return_value.generate_content.return_value = mock_response
        
        result = agent.analyze_form("Sample form text", "unemployment")
        
        assert len(result.fields) == 1
        assert result.fields[0].name == "full_name"
        assert result.fields[0].required == True
        assert len(result.instructions) == 1
        assert len(result.tips) == 1

class TestDocumentChecklistAgent:
    
    @pytest.fixture
    def agent(self):
        return DocumentChecklistAgent("test-api-key")
    
    def test_document_checklist_agent_initialization(self, agent):
        assert agent.name == "DocumentChecklistAgent"
        assert agent.description == "Creates comprehensive document checklists for government services"
    
    @patch('google.generativeai.GenerativeModel')
    def test_create_checklist(self, mock_model, agent):
        mock_response = Mock()
        mock_response.text = '''
        {
            "documents": [
                {
                    "name": "Government ID",
                    "description": "Valid photo identification",
                    "required": true,
                    "alternatives": ["Driver's License", "Passport"]
                }
            ],
            "region_specific": {
                "California": ["State ID requirement"]
            }
        }
        '''
        mock_model.return_value.generate_content.return_value = mock_response
        
        result = agent.create_checklist("unemployment", {}, "California")
        
        assert len(result.documents) == 1
        assert result.documents[0].name == "Government ID"
        assert result.documents[0].required == True
        assert "California" in result.region_specific

class TestLocalOfficeFinderAgent:
    
    @pytest.fixture
    def agent(self):
        return LocalOfficeFinderAgent("test-api-key")
    
    def test_local_office_finder_agent_initialization(self, agent):
        assert agent.name == "LocalOfficeFinderAgent"
        assert agent.description == "Finds local government offices and service locations"
    
    def test_find_offices(self, agent):
        result = agent.find_offices("California", "unemployment", 5)
        
        assert result.total_found >= 0
        assert len(result.offices) <= 5
        
        if result.offices:
            office = result.offices[0]
            assert hasattr(office, 'name')
            assert hasattr(office, 'address')
            assert hasattr(office, 'phone')

class TestDeadlineReminderAgent:
    
    @pytest.fixture
    def agent(self):
        return DeadlineReminderAgent("test-api-key")
    
    @pytest.fixture
    def reminder_request(self):
        return ReminderRequest(
            service_type=ServiceType.UNEMPLOYMENT,
            deadline_date="2024-12-31",
            user_email="test@example.com",
            reminder_days=[7, 3, 1]
        )
    
    def test_deadline_reminder_agent_initialization(self, agent):
        assert agent.name == "DeadlineReminderAgent"
        assert agent.description == "Manages deadline reminders and notifications for government services"
        assert agent.is_running == False
    
    def test_set_reminder(self, agent, reminder_request):
        result = agent.set_reminder(reminder_request)
        
        assert result["success"] == True
        assert "reminder_id" in result
        assert result["deadline_date"] == "2024-12-31"
        assert len(agent.active_reminders) == 1
    
    def test_cancel_reminder(self, agent, reminder_request):
        # First set a reminder
        set_result = agent.set_reminder(reminder_request)
        reminder_id = set_result["reminder_id"]
        
        # Then cancel it
        cancel_result = agent.cancel_reminder(reminder_id)
        
        assert cancel_result["success"] == True
        assert len(agent.active_reminders) == 0
    
    def test_list_active_reminders(self, agent, reminder_request):
        # Set a reminder
        agent.set_reminder(reminder_request)
        
        # List reminders
        reminders = agent.list_active_reminders("test@example.com")
        
        assert len(reminders) == 1
        assert reminders[0]["user_email"] == "test@example.com"
        assert reminders[0]["service_type"] == "unemployment"

class TestDocumentExtractionAgent:
    
    @pytest.fixture
    def agent(self):
        return DocumentExtractionAgent("test-api-key")
    
    def test_document_extraction_agent_initialization(self, agent):
        assert agent.name == "DocumentExtractionAgent"
        assert agent.description == "Extracts and processes information from PDF documents"
    
    def test_extract_document_info_no_content(self, agent):
        # Test with empty PDF content
        result = agent.extract_document_info(b"", "test_document")
        
        assert result["success"] == False
        assert "error" in result
        assert result["extracted_text"] == ""
    
    @patch('tools.pdf_tool.PDFExtractionTool.extract_text')
    @patch('google.generativeai.GenerativeModel')
    def test_extract_document_info_success(self, mock_model, mock_pdf_tool, agent):
        # Mock PDF extraction
        mock_pdf_tool.return_value = "Sample extracted text from PDF"
        
        # Mock Gemini response
        mock_response = Mock()
        mock_response.text = '''
        {
            "document_type": "government_form",
            "summary": "Application form",
            "key_information": {
                "dates": ["2024-01-01"],
                "names": ["John Doe"],
                "addresses": ["123 Main St"],
                "phone_numbers": ["555-1234"],
                "government_info": ["Form 123"]
            },
            "main_content": "Application for benefits",
            "action_items": ["Submit by deadline"],
            "confidence": 0.8
        }
        '''
        mock_model.return_value.generate_content.return_value = mock_response
        
        result = agent.extract_document_info(b"fake_pdf_content", "government_form")
        
        assert result["success"] == True
        assert "extraction_id" in result
        assert result["document_type"] == "government_form"
        assert "structured_data" in result

# Integration tests
class TestAgentIntegration:
    
    def test_agent_memory_integration(self):
        """Test that agents can store and retrieve data from memory."""
        agent = EligibilityAgent("test-api-key")
        
        # Store test data
        test_data = {"test": "data"}
        agent.memory.store("test_key", test_data)
        
        # Retrieve test data
        retrieved_data = agent.memory.retrieve("test_key")
        assert retrieved_data == test_data
    
    @pytest.mark.asyncio
    async def test_deadline_reminder_loop(self):
        """Test the deadline reminder loop functionality."""
        agent = DeadlineReminderAgent("test-api-key")
        
        # Start the loop
        loop_task = asyncio.create_task(agent.start_reminder_loop())
        
        # Let it run briefly
        await asyncio.sleep(0.1)
        
        # Stop the loop
        agent.stop_reminder_loop()
        
        # Wait for the task to complete
        await asyncio.sleep(0.1)
        loop_task.cancel()
        
        assert agent.is_running == False

if __name__ == "__main__":
    pytest.main([__file__])