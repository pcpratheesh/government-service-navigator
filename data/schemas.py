from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class ServiceType(str, Enum):
    UNEMPLOYMENT = "unemployment"
    HEALTHCARE = "healthcare"
    HOUSING = "housing"
    EDUCATION = "education"
    DISABILITY = "disability"
    VETERANS = "veterans"

class EligibilityResponse(BaseModel):
    eligible: bool = Field(description="Whether the user is eligible for the service")
    reason: str = Field(description="Explanation of eligibility decision")
    required_actions: List[str] = Field(description="Actions needed to apply or qualify")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score of the decision")

class FormField(BaseModel):
    name: str = Field(description="Field name")
    type: str = Field(description="Field type (text, number, date, etc.)")
    required: bool = Field(description="Whether field is required")
    description: str = Field(description="Field description")

class FormGuidanceResponse(BaseModel):
    fields: List[FormField] = Field(description="Form fields identified")
    instructions: List[str] = Field(description="Step-by-step completion instructions")
    tips: List[str] = Field(description="Helpful tips for form completion")

class DocumentItem(BaseModel):
    name: str = Field(description="Document name")
    description: str = Field(description="Document description")
    required: bool = Field(description="Whether document is required")
    alternatives: List[str] = Field(default=[], description="Alternative documents")

class DocumentChecklistResponse(BaseModel):
    documents: List[DocumentItem] = Field(description="Required documents")
    region_specific: Dict[str, List[str]] = Field(default={}, description="Region-specific requirements")

class OfficeInfo(BaseModel):
    name: str = Field(description="Office name")
    address: str = Field(description="Office address")
    phone: str = Field(description="Phone number")
    hours: str = Field(description="Operating hours")
    services: List[str] = Field(description="Available services")

class LocalOfficeResponse(BaseModel):
    offices: List[OfficeInfo] = Field(description="List of local offices")
    total_found: int = Field(description="Total number of offices found")

class ReminderRequest(BaseModel):
    service_type: ServiceType = Field(description="Type of government service")
    deadline_date: str = Field(description="Deadline date (YYYY-MM-DD)")
    user_email: str = Field(description="User email for notifications")
    reminder_days: List[int] = Field(default=[7, 3, 1], description="Days before deadline to send reminders")

class UserProfile(BaseModel):
    age: Optional[int] = None
    income: Optional[float] = None
    employment_status: Optional[str] = None
    location: Optional[str] = None
    family_size: Optional[int] = None
    veteran_status: Optional[bool] = None
    disability_status: Optional[bool] = None