import os
import logging
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
from orchestrator.agent_orchestrator import AgentOrchestrator
from data.schemas import UserProfile, ServiceType, ReminderRequest
import json

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__, template_folder='web/templates', static_folder='web/static')
CORS(app)

# Initialize orchestrator
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    raise ValueError("GOOGLE_API_KEY environment variable is required")

orchestrator = AgentOrchestrator(api_key)

@app.route('/')
def index():
    """Serve the main web interface."""
    return render_template('index.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "agents": orchestrator.get_agent_status()
    })

@app.route('/api/check-eligibility', methods=['POST'])
def check_eligibility():
    """Check eligibility for a government service."""
    try:
        data = request.get_json()
        
        # Parse user profile
        user_profile = UserProfile(**data.get('user_profile', {}))
        service_type = ServiceType(data.get('service_type'))
        location = data.get('location')
        
        # Process through orchestrator
        result = orchestrator.process_service_inquiry(user_profile, service_type, location)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Eligibility check failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/form-guidance', methods=['POST'])
def form_guidance():
    """Get form completion guidance."""
    try:
        data = request.get_json()
        form_text = data.get('form_text', '')
        service_type = data.get('service_type')
        
        guidance = orchestrator.form_guide_agent.analyze_form(form_text, service_type)
        
        return jsonify({
            "fields": [field.dict() for field in guidance.fields],
            "instructions": guidance.instructions,
            "tips": guidance.tips
        })
        
    except Exception as e:
        logger.error(f"Form guidance failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/document-checklist', methods=['POST'])
def document_checklist():
    """Get document checklist for a service."""
    try:
        data = request.get_json()
        service_type = data.get('service_type')
        user_profile = data.get('user_profile', {})
        region = data.get('region')
        
        checklist = orchestrator.document_checklist_agent.create_checklist(
            service_type, user_profile, region
        )
        
        return jsonify({
            "documents": [doc.dict() for doc in checklist.documents],
            "region_specific": checklist.region_specific
        })
        
    except Exception as e:
        logger.error(f"Document checklist failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/find-offices', methods=['POST'])
def find_offices():
    """Find local government offices."""
    try:
        data = request.get_json()
        location = data.get('location')
        service_type = data.get('service_type')
        max_results = data.get('max_results', 10)
        
        offices = orchestrator.local_office_finder_agent.find_offices(
            location, service_type, max_results
        )
        
        return jsonify({
            "offices": [office.dict() for office in offices.offices],
            "total_found": offices.total_found
        })
        
    except Exception as e:
        logger.error(f"Office search failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/extract-document', methods=['POST'])
def extract_document():
    """Extract information from PDF document."""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        document_type = request.form.get('document_type')
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({"error": "Only PDF files are supported"}), 400
        
        pdf_content = file.read()
        result = orchestrator.process_document(pdf_content, document_type)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Document extraction failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/set-reminder', methods=['POST'])
def set_reminder():
    """Set a deadline reminder."""
    try:
        data = request.get_json()
        
        reminder_request = ReminderRequest(
            service_type=ServiceType(data.get('service_type')),
            deadline_date=data.get('deadline_date'),
            user_email=data.get('user_email'),
            reminder_days=data.get('reminder_days', [7, 3, 1])
        )
        
        result = orchestrator.set_deadline_reminder(reminder_request)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Set reminder failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/reminders', methods=['GET'])
def list_reminders():
    """List active reminders."""
    try:
        user_email = request.args.get('user_email')
        reminders = orchestrator.deadline_reminder_agent.list_active_reminders(user_email)
        
        return jsonify({"reminders": reminders})
        
    except Exception as e:
        logger.error(f"List reminders failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/reminders/<reminder_id>', methods=['DELETE'])
def cancel_reminder(reminder_id):
    """Cancel a reminder."""
    try:
        result = orchestrator.deadline_reminder_agent.cancel_reminder(reminder_id)
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Cancel reminder failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/session/<session_id>')
def get_session(session_id):
    """Get session data."""
    try:
        session_data = orchestrator.get_session_data(session_id)
        if session_data:
            return jsonify(session_data)
        else:
            return jsonify({"error": "Session not found"}), 404
            
    except Exception as e:
        logger.error(f"Get session failed: {e}")
        return jsonify({"error": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting Government Service Navigator on port {port}")
    
    try:
        app.run(host='0.0.0.0', port=port, debug=debug)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        orchestrator.shutdown()
    except Exception as e:
        logger.error(f"Application error: {e}")
        orchestrator.shutdown()