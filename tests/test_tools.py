import pytest
from unittest.mock import Mock, patch, mock_open
from tools.pdf_tool import PDFExtractionTool
from tools.search_tool import SearchTool
from tools.gov_api_tool import GovernmentAPITool

class TestPDFExtractionTool:
    
    @pytest.fixture
    def pdf_tool(self):
        return PDFExtractionTool()
    
    def test_pdf_tool_initialization(self, pdf_tool):
        assert pdf_tool.name == "pdf_extraction_tool"
        assert pdf_tool.description == "Extracts text content from PDF documents"
    
    @patch('PyPDF2.PdfReader')
    def test_extract_text_success(self, mock_pdf_reader, pdf_tool):
        # Mock PDF reader and pages
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample PDF text content"
        
        mock_reader_instance = Mock()
        mock_reader_instance.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader_instance
        
        # Test extraction
        result = pdf_tool.extract_text(b"fake_pdf_content")
        
        assert result is not None
        assert "Sample PDF text content" in result
        assert "--- Page 1 ---" in result
    
    @patch('PyPDF2.PdfReader')
    def test_extract_text_multiple_pages(self, mock_pdf_reader, pdf_tool):
        # Mock multiple pages
        mock_page1 = Mock()
        mock_page1.extract_text.return_value = "Page 1 content"
        
        mock_page2 = Mock()
        mock_page2.extract_text.return_value = "Page 2 content"
        
        mock_reader_instance = Mock()
        mock_reader_instance.pages = [mock_page1, mock_page2]
        mock_pdf_reader.return_value = mock_reader_instance
        
        result = pdf_tool.extract_text(b"fake_pdf_content")
        
        assert "Page 1 content" in result
        assert "Page 2 content" in result
        assert "--- Page 1 ---" in result
        assert "--- Page 2 ---" in result
    
    @patch('PyPDF2.PdfReader')
    def test_extract_text_empty_pages(self, mock_pdf_reader, pdf_tool):
        # Mock pages with empty content
        mock_page = Mock()
        mock_page.extract_text.return_value = ""
        
        mock_reader_instance = Mock()
        mock_reader_instance.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader_instance
        
        result = pdf_tool.extract_text(b"fake_pdf_content")
        
        assert result is None
    
    @patch('PyPDF2.PdfReader')
    def test_extract_text_pdf_error(self, mock_pdf_reader, pdf_tool):
        # Mock PDF reader to raise exception
        mock_pdf_reader.side_effect = Exception("PDF parsing error")
        
        result = pdf_tool.extract_text(b"fake_pdf_content")
        
        assert result is None
    
    @patch('builtins.open', new_callable=mock_open, read_data=b"fake_pdf_content")
    @patch('tools.pdf_tool.PDFExtractionTool.extract_text')
    def test_extract_from_file_success(self, mock_extract_text, mock_file, pdf_tool):
        mock_extract_text.return_value = "Extracted text"
        
        result = pdf_tool.extract_from_file("test.pdf")
        
        assert result == "Extracted text"
        mock_file.assert_called_once_with("test.pdf", 'rb')
        mock_extract_text.assert_called_once_with(b"fake_pdf_content")
    
    @patch('builtins.open', side_effect=FileNotFoundError("File not found"))
    def test_extract_from_file_not_found(self, mock_file, pdf_tool):
        result = pdf_tool.extract_from_file("nonexistent.pdf")
        
        assert result is None

class TestSearchTool:
    
    @pytest.fixture
    def search_tool(self):
        return SearchTool()
    
    def test_search_tool_initialization(self, search_tool):
        assert search_tool.name == "search_tool"
        assert search_tool.description == "Searches for government offices and services"
    
    def test_search_offices_by_location(self, search_tool):
        result = search_tool.search_offices("California")
        
        assert isinstance(result, list)
        # Should find offices in California
        if result:
            assert any("CA" in office["address"] for office in result)
    
    def test_search_offices_by_service_type(self, search_tool):
        result = search_tool.search_offices("California", "unemployment")
        
        assert isinstance(result, list)
        # Should find offices that provide unemployment services
        if result:
            assert all("unemployment" in office["services"] for office in result)
    
    def test_search_offices_no_matches(self, search_tool):
        result = search_tool.search_offices("NonexistentCity")
        
        assert isinstance(result, list)
        assert len(result) == 0
    
    def test_search_services(self, search_tool):
        result = search_tool.search_services("unemployment")
        
        assert isinstance(result, list)
        assert "unemployment" in result
    
    def test_search_services_partial_match(self, search_tool):
        result = search_tool.search_services("health")
        
        assert isinstance(result, list)
        assert "healthcare" in result
    
    def test_search_services_no_matches(self, search_tool):
        result = search_tool.search_services("nonexistentservice")
        
        assert isinstance(result, list)
        assert len(result) == 0
    
    def test_get_office_details_found(self, search_tool):
        result = search_tool.get_office_details("Downtown")
        
        if result:  # If office is found
            assert "name" in result
            assert "address" in result
            assert "phone" in result
            assert "hours" in result
            assert "services" in result
    
    def test_get_office_details_not_found(self, search_tool):
        result = search_tool.get_office_details("NonexistentOffice")
        
        assert result is None

class TestGovernmentAPITool:
    
    @pytest.fixture
    def gov_api_tool(self):
        return GovernmentAPITool()
    
    def test_gov_api_tool_initialization(self, gov_api_tool):
        assert gov_api_tool.name == "government_api_tool"
        assert gov_api_tool.description == "Interfaces with government APIs for service information"
    
    def test_get_service_rules_existing_service(self, gov_api_tool):
        result = gov_api_tool.get_service_rules("unemployment")
        
        assert result is not None
        assert isinstance(result, dict)
        assert "income_threshold" in result
        assert "employment_required" in result
    
    def test_get_service_rules_nonexistent_service(self, gov_api_tool):
        result = gov_api_tool.get_service_rules("nonexistent_service")
        
        assert result is None
    
    def test_get_document_requirements_existing_service(self, gov_api_tool):
        result = gov_api_tool.get_document_requirements("unemployment")
        
        assert isinstance(result, list)
        assert len(result) > 0
        
        # Check document structure
        if result:
            doc = result[0]
            assert "name" in doc
            assert "required" in doc
            assert "alternatives" in doc
    
    def test_get_document_requirements_with_region(self, gov_api_tool):
        result = gov_api_tool.get_document_requirements("unemployment", "california")
        
        assert isinstance(result, list)
        # Should include region-specific requirements
        california_docs = [doc for doc in result if "California" in doc.get("name", "")]
        assert len(california_docs) > 0
    
    def test_get_document_requirements_nonexistent_service(self, gov_api_tool):
        result = gov_api_tool.get_document_requirements("nonexistent_service")
        
        assert isinstance(result, list)
        assert len(result) == 0
    
    def test_validate_application_valid(self, gov_api_tool):
        application_data = {
            "income": 25000,
            "age": 30,
            "employment_status": "unemployed"
        }
        
        result = gov_api_tool.validate_application("unemployment", application_data)
        
        assert isinstance(result, dict)
        assert "valid" in result
        assert "errors" in result
        assert "warnings" in result
        assert "service_type" in result
        assert result["service_type"] == "unemployment"
    
    def test_validate_application_income_warning(self, gov_api_tool):
        application_data = {
            "income": 60000,  # High income
            "age": 30
        }
        
        result = gov_api_tool.validate_application("unemployment", application_data)
        
        assert result["valid"] == True  # No hard errors
        assert len(result["warnings"]) > 0  # Should have income warning
    
    def test_validate_application_age_error(self, gov_api_tool):
        application_data = {
            "income": 25000,
            "age": 15  # Below minimum age
        }
        
        result = gov_api_tool.validate_application("unemployment", application_data)
        
        assert result["valid"] == False
        assert len(result["errors"]) > 0
        assert any("age" in error.lower() for error in result["errors"])
    
    def test_validate_application_nonexistent_service(self, gov_api_tool):
        application_data = {"income": 25000}
        
        result = gov_api_tool.validate_application("nonexistent_service", application_data)
        
        assert result["valid"] == False
        assert len(result["errors"]) > 0
        assert "Service type not found" in result["errors"]

class TestToolsIntegration:
    """Integration tests for tools working together."""
    
    def test_pdf_to_search_workflow(self):
        """Test workflow from PDF extraction to office search."""
        pdf_tool = PDFExtractionTool()
        search_tool = SearchTool()
        
        # Mock PDF extraction
        with patch.object(pdf_tool, 'extract_text', return_value="California unemployment application"):
            extracted_text = pdf_tool.extract_text(b"fake_pdf")
            
            # Use extracted location for office search
            if "California" in extracted_text:
                offices = search_tool.search_offices("California", "unemployment")
                assert isinstance(offices, list)
    
    def test_gov_api_to_search_integration(self):
        """Test integration between government API and search tools."""
        gov_api = GovernmentAPITool()
        search_tool = SearchTool()
        
        # Get service rules
        rules = gov_api.get_service_rules("unemployment")
        assert rules is not None
        
        # Search for offices that provide this service
        offices = search_tool.search_offices("California", "unemployment")
        assert isinstance(offices, list)
        
        # Verify offices provide the service
        if offices:
            assert all("unemployment" in office["services"] for office in offices)
    
    def test_error_handling_across_tools(self):
        """Test error handling when tools fail."""
        pdf_tool = PDFExtractionTool()
        search_tool = SearchTool()
        gov_api = GovernmentAPITool()
        
        # Test PDF tool with invalid content
        result = pdf_tool.extract_text(b"invalid_pdf_content")
        assert result is None
        
        # Test search tool with empty query
        offices = search_tool.search_offices("")
        assert isinstance(offices, list)
        
        # Test gov API with invalid service
        rules = gov_api.get_service_rules("")
        assert rules is None

if __name__ == "__main__":
    pytest.main([__file__])