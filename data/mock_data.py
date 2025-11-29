from typing import Dict, List, Any

# Service eligibility rules - these are simplified for demo
SERVICE_RULES = {
    "unemployment": {
        "max_income": 50000,
        "must_be_employed": False,
        "work_history_months": 12,
        "min_age": 18
    },
    "healthcare": {
        "income_limit": 30000,
        "min_age": 0,
        "citizenship_required": False
    },
    "housing": {
        "income_threshold": 40000,
        "family_multiplier": 0.3,  # TODO: verify this calculation
        "age_min": 18
    },
    "education": {
        "max_age": 65,
        "income_cap": 60000,
        "must_be_enrolled": True
    },
    "disability": {
        "requires_disability": True,
        "income_limit": 35000
    },
    "veterans": {
        "veteran_status_required": True,
        "acceptable_discharge": ["honorable", "general"]
    }
}

# Sample government offices for testing
GOVERNMENT_OFFICES = [
    {
        "name": "District Collector Office",
        "address": "Collectorate Complex, MG Road, Mumbai, Maharashtra 400001",
        "phone": "+91-22-2266-7890",
        "hours": "Monday-Friday 10am-5pm",
        "services": ["unemployment", "healthcare", "housing"]
    },
    {
        "name": "ESI Regional Office",
        "address": "ESI Building, Sector 15, Noida, UP 201301",
        "phone": "+91-120-2345-678",
        "hours": "Mon-Fri 9:30-5:30",
        "services": ["veterans", "disability", "healthcare"]
    },
    {
        "name": "Public Health Centre",
        "address": "Civil Lines, Near Railway Station, Delhi 110054",
        "phone": "+91-11-2876-5432",
        "hours": "M-F 8am-6pm, Sat 9am-2pm",
        "services": ["healthcare", "disability"]
    },
    {
        "name": "Housing Board Office",
        "address": "Vikas Bhawan, Sector 17, Chandigarh 160017",
        "phone": "+91-172-270-1234",
        "hours": "Mon-Thu 9-5, Fri 9-4",
        "services": ["housing"]
    },
    {
        "name": "Education Department",
        "address": "Shiksha Sadan, Bandra East, Mumbai 400051",
        "phone": "+91-22-2654-3210",
        "hours": "Weekdays 10-5",
        "services": ["education"]
    },
    {
        "name": "Tehsil Office",
        "address": "Main Bazaar, Gurgaon, Haryana 122001",
        "phone": "+91-124-234-5678",
        "hours": "Mon-Sat 10am-4pm",
        "services": ["unemployment", "housing"]
    }
]

# Form field definitions
FORM_TEMPLATES = {
    "unemployment": {
        "name": "UI Benefits Application",
        "fields": [
            {"name": "full_name", "type": "text", "required": True, "description": "Legal name"},
            {"name": "ssn", "type": "text", "required": True, "description": "SSN"},
            {"name": "dob", "type": "date", "required": True, "description": "Birth date"},
            {"name": "address", "type": "text", "required": True, "description": "Mailing address"},
            {"name": "phone", "type": "text", "required": True, "description": "Phone number"},
            {"name": "last_employer", "type": "text", "required": True, "description": "Previous employer"},
            {"name": "end_date", "type": "date", "required": True, "description": "Last work day"},
            {"name": "separation_reason", "type": "select", "required": True, "description": "Why job ended"}
        ]
    },
    "healthcare": {
        "name": "Health Coverage App",
        "fields": [
            {"name": "name", "type": "text", "required": True, "description": "Your name"},
            {"name": "birthdate", "type": "date", "required": True, "description": "When born"},
            {"name": "household_count", "type": "number", "required": True, "description": "People in home"},
            {"name": "yearly_income", "type": "number", "required": True, "description": "Income per year"},
            {"name": "insurance_status", "type": "select", "required": True, "description": "Current coverage"}
        ]
    }
}

# Document requirements by service type
DOCUMENT_REQUIREMENTS = {
    "unemployment": [
        {"name": "Photo ID", "required": True, "alternatives": ["Driver License", "Passport", "State ID"]},
        {"name": "Social Security Card", "required": True, "alternatives": ["W-2", "Paystub with SSN"]},
        {"name": "Work History", "required": True, "alternatives": ["W-2 forms", "Pay stubs", "Employment letter"]},
        {"name": "Banking Info", "required": True, "alternatives": ["Void check", "Bank statement"]}
    ],
    "healthcare": [
        {"name": "ID Document", "required": True, "alternatives": ["DL", "Passport"]},
        {"name": "Income Proof", "required": True, "alternatives": ["Tax return", "Paystubs", "Bank records"]},
        {"name": "Address Proof", "required": True, "alternatives": ["Utility bill", "Lease", "Mortgage docs"]}
    ]
}

# TODO: add more service types later
# NOTE: these are just for demo purposes, real requirements vary by state