# Government Service Navigator (GSN)

A multi-agent system that helps citizens navigate government services using Gemini models.

## 🎯 Overview

GSN is an intelligent assistant that:
- Determines eligibility for government services
- Guides users through form completion
- Extracts information from documents
- Finds local government offices
- Sends deadline reminders
- Provides document checklists

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI        │    │   Orchestrator  │    │   Agents        │
│   (Flask)       │◄──►│   (Multi-Agent) │◄──►│   (Specialized) │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Tools & APIs  │
                       │   (PDF, Search) │
                       └─────────────────┘
```

### Multi-Agent System
- **EligibilityAgent**: Determines service eligibility
- **FormGuideAgent**: Provides form completion guidance
- **DocumentChecklistAgent**: Creates document requirements
- **LocalOfficeFinderAgent**: Locates government offices
- **DeadlineReminderAgent**: Manages deadline notifications
- **DocumentExtractionAgent**: Processes PDF documents

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Gemini API key

### Setup

1. **Clone and install**:
```bash
git clone <repository>
cd government-service-navigator
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your Google API key
export GOOGLE_API_KEY="your-gemini-api-key"
```

3. **Run**:
```bash
python3 app.py
```

4. **Access**: Open http://localhost:8080

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📊 API Endpoints

- `POST /api/check-eligibility` - Check service eligibility
- `POST /api/form-guidance` - Get form completion help
- `POST /api/document-checklist` - Generate document requirements
- `POST /api/find-offices` - Locate government offices
- `POST /api/extract-document` - Extract text from PDFs
- `POST /api/set-reminder` - Set deadline reminders

## 📁 Project Structure

```
government-service-navigator/
├── agents/                 # Agent implementations
├── tools/                  # Tool implementations
├── orchestrator/          # Agent orchestration
├── web/                   # Web UI components
├── tests/                 # Test suite
├── data/                  # Mock data and schemas
├── requirements.txt       # Python dependencies
├── app.py               # Main application
└── README.md           # This file
```

## 🎥 Demo Workflow

1. User submits service inquiry
2. EligibilityAgent determines qualification
3. FormGuideAgent provides step-by-step instructions
4. DocumentChecklistAgent lists required documents
5. LocalOfficeFinderAgent finds nearby offices
6. DeadlineReminderAgent schedules notifications